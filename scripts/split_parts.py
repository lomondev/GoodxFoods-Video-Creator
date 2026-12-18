#!/usr/bin/env python3
"""split_parts.py EP_DIR PARTS_JSON

LaoVoice packs several beats into one cue (beats joined with " <long pause> ") to save the
free daily TTS quota. This splits each part back into beats and writes EP_DIR/timing.json.

PARTS_JSON: [{"start": 0.4, "dur": 31.93, "beats": 4}, {"start": 32.51, "dur": 29.27, "beats": 4}]
(start/dur = the cue's returned startSec/actualDuration; beats = how many beats the cue holds,
in episode order).

Method: estimate each boundary from Lao letter counts, snap it to the nearest silence
(ffmpeg silencedetect, -38 dB, >= 0.3 s) at least 3 s from the neighbours, then pad every beat
0.10 s before and 0.15 s after so no syllable is clipped. Prints the boundaries for review.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

PAD_BEFORE, PAD_AFTER = 0.10, 0.15
LAO = re.compile(r"[຀-໿]")


def silences(wav: Path) -> list[tuple[float, float]]:
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af",
                          "silencedetect=noise=-38dB:d=0.3", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    vals = [float(v) for v in re.findall(r"silence_(?:start|end): ([0-9.]+)", log)]
    return list(zip(vals[0::2], vals[1::2]))


def main() -> None:
    d = Path(sys.argv[1])
    parts = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    beats = json.loads((d / "episode.json").read_text(encoding="utf-8"))["beats"]
    if sum(p["beats"] for p in parts) != len(beats):
        sys.exit(f"parts hold {sum(p['beats'] for p in parts)} beats, episode has {len(beats)}")
    sil = silences(d / "voice.wav")
    out: list[dict] = []
    i = 0
    for p in parts:
        p0, p1 = float(p["start"]), float(p["start"]) + float(p["dur"])
        ls = [max(1, len(LAO.findall(b["narration"]))) for b in beats[i:i + p["beats"]]]
        tot, acc, cur = sum(ls), 0, p0
        for j in range(p["beats"]):
            if j == p["beats"] - 1:
                end, nxt = p1, None
            else:
                acc += ls[j]
                est = p0 + (p1 - p0) * acc / tot
                cands = [s for s in sil if cur + 3 < (s[0] + s[1]) / 2 < p1 - 3]
                if not cands:
                    sys.exit(f"no silence near beat {i + j + 1}/{i + j + 2} boundary (est {est:.2f}s)")
                s = min(cands, key=lambda s: abs((s[0] + s[1]) / 2 - est))
                print(f"beat {i + j + 1}|{i + j + 2}: estimate {est:.2f}s -> silence {s[0]:.2f}-{s[1]:.2f}s")
                end, nxt = s[0], s[1]
            st = max(0.0, cur - PAD_BEFORE)
            out.append({"start": round(st, 3), "dur": round(end + PAD_AFTER - st, 3)})
            if nxt is not None:
                cur = nxt
        i += p["beats"]
    (d / "timing.json").write_text(json.dumps({"beats": out}), encoding="utf-8")
    print("timing.json:", out)


if __name__ == "__main__":
    main()
