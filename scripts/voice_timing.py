#!/usr/bin/env python3
"""Plan Flow segments around an externally recorded voice track.

Audio-first workflow: the finished voice WAV (for example from LaoVoice AI
Studio) is the master clock. This tool finds where each script line is spoken,
packs lines into segments whose lengths the chosen Flow model supports, and
reports, for every segment, the local talk windows the animation must show.

Outputs:
  * a JSON plan (always, to stdout or --json-out)
  * --skeleton FILE   Markdown with one MOUTH TIMELINE per segment, ready to
                      paste into a video prompt
  * --split DIR       one WAV per segment, already padded to the segment length
  * --retimed FILE    one WAV whose timeline matches the concatenated clips

Only the Python standard library is used. Input must be PCM WAV (8, 16 or 32
bit integer). Export from the voice tool as WAV, not MP3.
"""

from __future__ import annotations

import argparse
import array
import json
import math
from pathlib import Path
import re
import sys
import wave

DURATIONS = {
    "omni-flash": [4, 6, 8, 10],
    "veo-3.1-lite": [4, 6, 8],
    "veo-3.1-fast": [4, 6, 8],
    "veo-3.1-quality": [8],
}
FRAME_SECONDS = 0.01
SPEAKER_LINE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9]*)\s*:\s*(.+?)\s*$")


class PlanError(ValueError):
    pass


def read_wav(path: Path) -> tuple[wave._wave_params, bytes]:
    with wave.open(str(path), "rb") as handle:
        params = handle.getparams()
        if params.comptype != "NONE":
            raise PlanError("compressed WAV is not supported; export plain PCM WAV")
        if params.sampwidth not in (1, 2, 4):
            raise PlanError(f"unsupported sample width {params.sampwidth * 8} bit; export 16-bit PCM WAV")
        return params, handle.readframes(params.nframes)


def mono_samples(params: wave._wave_params, raw: bytes) -> list[float]:
    width, channels = params.sampwidth, params.nchannels
    if width == 1:
        values = [b - 128 for b in raw]
        scale = 128.0
    else:
        values = array.array("h" if width == 2 else "i")
        values.frombytes(raw)
        if sys.byteorder == "big":
            values.byteswap()
        scale = float(2 ** (8 * width - 1))
    if channels == 1:
        return [v / scale for v in values]
    return [
        sum(values[i : i + channels]) / (channels * scale)
        for i in range(0, len(values) - channels + 1, channels)
    ]


def frame_levels(samples: list[float], rate: int) -> list[float]:
    hop = max(1, int(rate * FRAME_SECONDS))
    levels = []
    for start in range(0, len(samples), hop):
        chunk = samples[start : start + hop]
        rms = math.sqrt(sum(s * s for s in chunk) / len(chunk)) if chunk else 0.0
        levels.append(20 * math.log10(rms) if rms > 0 else -120.0)
    return levels


def speech_regions(levels: list[float], threshold_db: float, min_silence: float, min_speech: float) -> list[tuple[float, float]]:
    """Return (start, end) seconds of speech, merging gaps shorter than min_silence."""
    peak = max(levels, default=-120.0)
    gate = peak + threshold_db
    regions: list[list[float]] = []
    start = None
    for index, level in enumerate(levels + [-120.0]):
        loud = level >= gate
        if loud and start is None:
            start = index
        elif not loud and start is not None:
            regions.append([start * FRAME_SECONDS, index * FRAME_SECONDS])
            start = None
    merged: list[list[float]] = []
    for region in regions:
        if merged and region[0] - merged[-1][1] < min_silence:
            merged[-1][1] = region[1]
        else:
            merged.append(region)
    return [(round(a, 2), round(b, 2)) for a, b in merged if b - a >= min_speech]


def read_lines(path: Path | None) -> list[dict[str, str]]:
    if path is None:
        return []
    lines, cut_next = [], False
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.strip() == "---":
            cut_next = True
            continue
        match = SPEAKER_LINE.match(raw)
        if not match:
            raise PlanError(f"line must look like 'Speaker: text' or '---': {raw!r}")
        lines.append({"speaker": match.group(1), "text": match.group(2), "cut_before": cut_next})
        cut_next = False
    return lines


def assign_lines(regions: list[tuple[float, float]], lines: list[dict[str, str]]) -> list[dict[str, object]]:
    """Split speech into exactly len(lines) utterances at the longest silences."""
    if not lines:
        return [{"speaker": "Speaker", "text": "", "start": a, "end": b} for a, b in regions]
    if len(regions) < len(lines):
        raise PlanError(
            f"found {len(regions)} speech regions but the script has {len(lines)} lines; "
            "leave a clear pause (about 0.4 s) between lines in the voice tool, or lower --min-silence"
        )
    gaps = sorted(range(len(regions) - 1), key=lambda i: regions[i + 1][0] - regions[i][1], reverse=True)
    cuts = sorted(gaps[: len(lines) - 1])
    utterances, first = [], 0
    for line, cut in zip(lines, cuts + [len(regions) - 1]):
        utterances.append({**line, "start": regions[first][0], "end": regions[cut][1]})
        first = cut + 1
    return utterances


def smallest_fit(length: float, allowed: list[int]) -> int | None:
    return next((d for d in allowed if d >= length), None)


def plan_segments(utterances: list[dict[str, object]], allowed: list[int], lead: float, tail: float) -> list[dict[str, object]]:
    """Greedily pack whole utterances into segments of allowed lengths."""
    longest = max(allowed)
    segments, index = [], 0
    while index < len(utterances):
        group = [utterances[index]]
        while index + len(group) < len(utterances):
            following = utterances[index + len(group)]
            if following.get("cut_before"):
                break
            candidate = group + [following]
            span = lead + (candidate[-1]["end"] - candidate[0]["start"]) + tail
            if span > longest:
                break
            group = candidate
        span = lead + (group[-1]["end"] - group[0]["start"]) + tail
        duration = smallest_fit(span, allowed)
        if duration is None:
            raise PlanError(
                f"line {index + 1} ({group[0]['speaker']}) runs {span:.1f} s with padding; "
                f"the longest allowed segment is {longest} s. Split the line in the script."
            )
        origin = group[0]["start"] - lead
        windows = [
            {
                "speaker": u["speaker"],
                "text": u.get("text", ""),
                "start": round(u["start"] - origin, 2),
                "end": round(u["end"] - origin, 2),
            }
            for u in group
        ]
        segments.append(
            {
                "segment": len(segments) + 1,
                "duration": duration,
                "source_start": round(max(origin, 0.0), 2),
                "source_end": round(group[-1]["end"] + tail, 2),
                "pad_before": round(max(-origin, 0.0), 2),
                "talk_windows": windows,
            }
        )
        index += len(group)
    timeline = 0
    for segment in segments:
        segment["timeline_start"] = timeline
        timeline += segment["duration"]
    return segments


def mouth_timeline(segment: dict[str, object]) -> str:
    parts = [
        f"[{w['start']:.1f}-{w['end']:.1f}s] @{w['speaker']} talks"
        for w in segment["talk_windows"]
    ]
    return "; ".join(parts) + "; at every other moment all mouths stay closed."


def write_skeleton(path: Path, plan: dict[str, object]) -> None:
    out = ["<!-- validate:ignore-file -->", "# Voice-synced segment skeleton", ""]
    out.append(f"Voice: {plan['voice']}  |  model: {plan['model']}  |  total {plan['total_seconds']} s")
    out.append("")
    for segment in plan["segments"]:
        out.append(f"## Segment {segment['segment']} ({segment['duration']} s, timeline {segment['timeline_start']} s)")
        out.append("")
        for w in segment["talk_windows"]:
            out.append(f"- {w['start']:.1f}-{w['end']:.1f}s  {w['speaker']}: {w['text']}")
        out.append("")
        out.append("Paste into the video prompt:")
        out.append("")
        out.append("```text")
        out.append("MOUTH TIMELINE: " + mouth_timeline(segment))
        out.append("```")
        out.append("")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def slice_frames(raw: bytes, params: wave._wave_params, start: float, end: float) -> bytes:
    frame_bytes = params.sampwidth * params.nchannels
    a = max(0, int(round(start * params.framerate)))
    b = min(params.nframes, int(round(end * params.framerate)))
    return raw[a * frame_bytes : b * frame_bytes]


def silence(params: wave._wave_params, seconds: float) -> bytes:
    frames = max(0, int(round(seconds * params.framerate)))
    zero = b"\x80" if params.sampwidth == 1 else b"\x00"
    return zero * (frames * params.sampwidth * params.nchannels)


def segment_audio(raw: bytes, params: wave._wave_params, segment: dict[str, object]) -> bytes:
    body = silence(params, segment["pad_before"]) + slice_frames(raw, params, segment["source_start"], segment["source_end"])
    target = int(round(segment["duration"] * params.framerate)) * params.sampwidth * params.nchannels
    return (body + silence(params, segment["duration"]))[:target]


def write_wav(path: Path, params: wave._wave_params, data: bytes) -> None:
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(params.nchannels)
        handle.setsampwidth(params.sampwidth)
        handle.setframerate(params.framerate)
        handle.writeframes(data)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("voice", type=Path, help="finished voice track, PCM WAV")
    parser.add_argument(
        "--lines",
        type=Path,
        help="script, one 'Speaker: text' line per spoken line, in order; a line of --- forces a new segment",
    )
    parser.add_argument("--model", choices=sorted(DURATIONS), default="omni-flash")
    parser.add_argument("--lead", type=float, default=0.4, help="seconds of closed mouth before the first line of a segment")
    parser.add_argument("--tail", type=float, default=0.4, help="seconds of closed mouth after the last line of a segment")
    parser.add_argument("--threshold-db", type=float, default=-35.0, help="speech gate relative to the loudest frame")
    parser.add_argument("--min-silence", type=float, default=0.25, help="shorter pauses stay inside one utterance")
    parser.add_argument("--min-speech", type=float, default=0.08)
    parser.add_argument("--json-out", type=Path)
    parser.add_argument("--skeleton", type=Path)
    parser.add_argument("--split", type=Path, help="directory for per-segment WAV files")
    parser.add_argument("--retimed", type=Path, help="single WAV aligned to the concatenated clips")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        params, raw = read_wav(args.voice)
        levels = frame_levels(mono_samples(params, raw), params.framerate)
        regions = speech_regions(levels, args.threshold_db, args.min_silence, args.min_speech)
        if not regions:
            raise PlanError("no speech found; check the file or raise --threshold-db (for example -45)")
        utterances = assign_lines(regions, read_lines(args.lines))
        segments = plan_segments(utterances, DURATIONS[args.model], args.lead, args.tail)
    except (PlanError, wave.Error, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    plan = {
        "voice": args.voice.name,
        "model": args.model,
        "allowed_durations": DURATIONS[args.model],
        "voice_seconds": round(params.nframes / params.framerate, 2),
        "total_seconds": sum(s["duration"] for s in segments),
        "segments": segments,
    }
    for segment in segments:
        segment["mouth_timeline"] = mouth_timeline(segment)

    text = json.dumps(plan, ensure_ascii=False, indent=2)
    if args.json_out:
        args.json_out.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    if args.skeleton:
        write_skeleton(args.skeleton, plan)
    if args.split:
        args.split.mkdir(parents=True, exist_ok=True)
        for segment in segments:
            write_wav(args.split / f"seg-{segment['segment']:02d}.wav", params, segment_audio(raw, params, segment))
    if args.retimed:
        write_wav(args.retimed, params, b"".join(segment_audio(raw, params, s) for s in segments))
    print(
        f"{len(segments)} segments, {plan['total_seconds']} s of video for {plan['voice_seconds']} s of voice",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
