#!/usr/bin/env python3
"""assemble_storybook.py EP_DIR FONTS_DIR OUT.mp4 [--captions] [--no-music] [--music=nithan|molam] [--sounds=DIR]

Stick Lao storybook assembly.
Inputs in EP_DIR:
  episode.json   beats[].narration, beats[].scenes[].share
  timing.json    {"beats":[{"start":s,"dur":s}, ...]}  (cue start/dur inside voice.wav)
  voice.wav      LaoVoice master timeline
  scene1.mp4 ... sceneN.mp4   Flow clips, one per scene in reading order
  music.mp3|music.wav         optional override; otherwise episode.json "music" (a file from the
                              sound kit), otherwise the synthesised Stick Lao theme
  sounds/                     per-episode sound files (Pixabay downloads); --sounds=DIR adds the
                              house kit as a fallback folder
Sound design in episode.json (all optional):
  "music":  {"file": "storytelling-folk.mp3", "gain": 0.20, "offset": 0}
  "sfx":    [{"file": "soft-chime.mp3", "at": "moral" | "start" | "end_card" | <seconds>, "gain": 0.5}]
  scenes[].sound: {"ambience": {"file": "rice-field-birds.mp3", "gain": 0.25},
                   "sfx": [{"file": "whoosh.mp3", "at": 0.0, "gain": 0.4}]}   (at = seconds into the scene)
  sfx items may also carry "dur" (trim, with a 0.15 s fade-out); "at" may be slightly negative
  (e.g. -0.3 for a whoosh that leads into a cut).
  "mix": {"duck_ratio": 4, "duck_threshold": 0.03, "duck_attack": 30, "duck_release": 600,
          "normalize": true}   (normalize = peak-normalise every sound file to -1 dBFS first,
          so gains are comparable across files)
Lesson cards (beats[].cards, burned into the upper third; used by "format": "lesson"):
  {"kind": "good" | "bad" | "question" | "title" | "note", "text": "...", "tag": "Formal", "sub": "...",
   "at": 0.38}   at = fraction of the beat's narration when the card appears; it stays to the beat end
  {"kind": "pair", "formal": "Yes", "informal": "Yeah", "at": 0.2}   one formal/informal row
Music, ambience and sfx share one bed bus that is sidechain-ducked under the narration.
Outputs: OUT.mp4 and OUT.srt (upload the SRT to Facebook/TikTok as captions).
Frames stay text-free; --captions burns Lao captions in as well.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

FPS = 30
LEAD, TAIL = 0.35, 0.55        # silence before / after each narration beat
END_CARD = 3.0                 # held last frame + "Stick Lao" card
MAX_SCENE = 9.8
LAO = re.compile(r"[\u0E80-\u0EFF]")


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def ts_ass(t: float) -> str:
    t = max(0.0, t)
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def ts_srt(t: float) -> str:
    ms = int(round(max(0.0, t) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def sentences(text: str) -> list[str]:
    clean = re.sub(r"<[a-z ]+>", "", text)
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", clean) if p.strip()]
    return parts or [clean.strip()]


def weight(s: str) -> int:
    return max(1, len(LAO.findall(s)))


def main() -> None:
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    burn = "--captions" in sys.argv
    if len(pos) != 3:
        sys.exit(__doc__)
    d, fonts, out = Path(pos[0]), Path(pos[1]), Path(pos[2])
    ep = json.loads((d / "episode.json").read_text(encoding="utf-8"))
    tm = json.loads((d / "timing.json").read_text(encoding="utf-8"))["beats"]
    beats = ep["beats"]
    if len(tm) != len(beats):
        sys.exit(f"timing has {len(tm)} beats, episode has {len(beats)}")
    work = d / "work"
    work.mkdir(exist_ok=True)

    # 1. timeline: beats laid end to end, scenes split by share
    t = 0.0
    scenes: list[dict] = []
    cards: list[dict] = []
    voice: list[dict] = []
    subs: list[tuple[float, float, str]] = []
    for k, (b, c) in enumerate(zip(beats, tm), 1):
        dur = float(c["dur"])
        wav = work / f"beat{k}.wav"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{float(c['start']):.3f}", "-t", f"{dur:.3f}",
             "-i", str(d / "voice.wav"), "-ac", "1", "-ar", "48000", str(wav)])
        length = LEAD + dur + TAIL
        shares = [float(s.get("share", 1)) for s in b["scenes"]]
        acc = t
        for sh in shares:
            sd = length * sh / sum(shares)
            scenes.append({"start": acc, "dur": sd})
            acc += sd
        voice.append({"wav": wav, "at": t + LEAD})
        moral_at = t + LEAD                      # ends up as the start of the last beat (the moral)
        for row, cd in enumerate(b.get("cards", [])):
            cards.append({**cd, "t0": t + LEAD + dur * float(cd.get("at", 0)), "t1": t + length, "row": row, "beat": k})
        parts = sentences(b["narration"])
        tot = sum(weight(p) for p in parts)
        cur = t + LEAD
        for p in parts:
            end = cur + dur * weight(p) / tot
            subs.append((cur, end, p))
            cur = end
        t += length
    scenes[-1]["dur"] += END_CARD
    total = t + END_CARD

    # 2. normalise each scene to its exact frame count (cumulative rounding, no drift)
    lines = []
    for i, s in enumerate(scenes, 1):
        src = d / f"scene{i}.mp4"
        if not src.is_file():
            sys.exit(f"missing {src}")
        if s["dur"] > MAX_SCENE + (END_CARD if i == len(scenes) else 0):
            print(f"WARN scene{i} needs {s['dur']:.2f}s, holding its last frame")
        frames = round((s["start"] + s["dur"]) * FPS) - round(s["start"] * FPS)
        o = work / f"scene{i}.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-an",
             "-vf", f"scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps={FPS},"
                    f"tpad=stop_mode=clone:stop_duration=15,setsar=1",
             "-frames:v", str(frames), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
             "-pix_fmt", "yuv420p", str(o)])
        lines.append(f"file '{o.resolve()}'")
    (work / "concat.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 3. subtitles: SRT always, ASS for end card (+ captions if --captions)
    srt = [f"{n}\n{ts_srt(a)} --> {ts_srt(b)}\n{txt}\n" for n, (a, b, txt) in enumerate(subs, 1)]
    out.with_suffix(".srt").write_text("\n".join(srt), encoding="utf-8")
    ass = ["""[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Noto Sans Lao,40,&H00F2F7FA,&H00FFFFFF,&H00222628,&H64000000,-1,0,0,0,100,100,0,0,1,3,0,2,60,60,170,1
Style: Brand,Noto Sans Lao,70,&H00222628,&H00FFFFFF,&H00D5E8F2,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,40,40,0,1
Style: Outro,Noto Sans Lao,40,&H00222628,&H00FFFFFF,&H00D5E8F2,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,40,40,0,1
Style: CardGood,Noto Sans Lao,40,&H00FFFFFF,&H00FFFFFF,&H00527F5E,&H00527F5E,-1,0,0,0,100,100,0,0,3,14,0,8,56,56,0,1
Style: CardBad,Noto Sans Lao,40,&H00FFFFFF,&H00FFFFFF,&H005B75B5,&H005B75B5,-1,0,0,0,100,100,0,0,3,14,0,8,56,56,0,1
Style: CardQ,Noto Sans Lao,40,&H00FFFFFF,&H00FFFFFF,&H008F7F5F,&H008F7F5F,-1,0,0,0,100,100,0,0,3,14,0,8,56,56,0,1
Style: CardTitle,Noto Sans Lao,48,&H00D5E8F2,&H00FFFFFF,&H0022262B,&H0022262B,-1,0,0,0,100,100,0,0,3,18,0,8,40,40,0,1
Style: CardNote,Noto Sans Lao,40,&H00D5E8F2,&H00FFFFFF,&H0022262B,&H0022262B,-1,0,0,0,100,100,0,0,3,12,0,8,56,56,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
    if burn:
        for a, b, txt in subs:
            ass.append(f"Dialogue: 0,{ts_ass(a)},{ts_ass(b)},Cap,,0,0,0,,{txt}")
    # lesson cards, stacked from the top; rows are per beat
    CARD = {"good": ("CardGood", "\u2713 \u0e84\u0ea7\u0e99\u0ec0\u0ea7\u0ebb\u0ec9\u0eb2"), "bad": ("CardBad", "\u2717 \u0e9a\u0ecd\u0ec8\u0e84\u0ea7\u0e99\u0ec0\u0ea7\u0ebb\u0ec9\u0eb2"),
            "question": ("CardQ", "Q"), "title": ("CardTitle", ""), "note": ("CardNote", "")}
    for cd in cards:
        if cd["kind"] == "note":
            y = 1000                                   # principle banner, lower third, above platform UI
        else:
            y = 120 + sum(1 for c in cards if c is not cd and c.get("beat") == cd.get("beat")
                          and c["kind"] != "note" and c["row"] < cd["row"]) * 150
        a, b2 = ts_ass(cd["t0"]), ts_ass(cd["t1"])
        anim = "\\fad(180,120)\\fscx92\\fscy92\\t(0,180,\\fscx100\\fscy100)"
        if cd["kind"] == "pair":
            ass.append(f"Dialogue: 3,{a},{b2},CardGood,,0,0,0,,{{{anim}\\an8\\pos(200,{y})}}{{\\fs28}}Formal\\N{{\\fs40}}{cd['formal']}")
            ass.append(f"Dialogue: 3,{a},{b2},CardBad,,0,0,0,,{{{anim}\\an8\\pos(520,{y})}}{{\\fs28}}Informal\\N{{\\fs40}}{cd['informal']}")
            continue
        style, label = CARD.get(cd["kind"], CARD["note"])
        head = " \u00b7 ".join(x for x in (label, cd.get("tag", "")) if x)
        body = cd["text"] + (f"\\N{{\\fs30}}{cd['sub']}" if cd.get("sub") else "")
        txt = (f"{{\\fs28}}{head}\\N{{\\r}}" if head else "") + body
        ass.append(f"Dialogue: 3,{a},{b2},{style},,0,0,0,,{{{anim}\\an8\\pos(360,{y})}}{txt}")
    ec = total - END_CARD + 0.2
    ass.append(f"Dialogue: 2,{ts_ass(ec)},{ts_ass(total)},Brand,,0,0,0,,{{\\fad(400,0)\\pos(360,600)}}Stick Lao")
    ass.append(f"Dialogue: 2,{ts_ass(ec)},{ts_ass(total)},Outro,,0,0,0,,{{\\fad(400,0)\\pos(360,690)}}{ep.get('outro', 'ກົດຕິດຕາມ ເພື່ອຟັງນິທານຕອນຕໍ່ໄປ')}")
    (work / "overlay.ass").write_text("\n".join(ass) + "\n", encoding="utf-8")

    # 4. audio: narration + one bed bus (music, ambience, sfx) ducked under it, loudness -14 LUFS
    kit = next((Path(a.split("=", 1)[1]) for a in sys.argv if a.startswith("--sounds=")), None)

    mix = {"duck_ratio": 4.0, "duck_threshold": 0.03, "duck_attack": 30, "duck_release": 600, "normalize": True}
    mix.update(ep.get("mix") or {})
    normed: dict[str, Path] = {}

    def find(name: str) -> Path:
        for base in (d / "sounds", d, kit):
            if base is not None and (base / name).is_file():
                src = base / name
                if not mix["normalize"]:
                    return src
                if name not in normed:
                    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-af", "volumedetect",
                                          "-f", "null", "-"], capture_output=True, text=True).stderr
                    m = re.search(r"max_volume: (-?[0-9.]+) dB", log)
                    gain_db = -1.0 - float(m.group(1)) if m else 0.0
                    o = work / f"norm-{Path(name).stem}.wav"
                    run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af", f"volume={gain_db:.2f}dB",
                         "-ac", "1", "-ar", "48000", str(o)])
                    normed[name] = o
                return normed[name]
        sys.exit(f"sound file not found: {name} (looked in {d / 'sounds'}, {d}, {kit})")

    def fx_chain(fx: dict) -> str:
        c = norm + f",volume={float(fx.get('gain', 0.4))}"
        if fx.get("dur"):
            du = float(fx["dur"])
            c += f",atrim=0:{du:.3f},afade=t=out:st={max(0.0, du - 0.15):.3f}:d=0.15"
        return c

    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(work / "concat.txt")]
    n_in = 1

    def add_input(path: Path, loop: bool = False) -> int:
        nonlocal n_in
        cmd.extend((["-stream_loop", "-1"] if loop else []) + ["-i", str(path)])
        n_in += 1
        return n_in - 1

    fc: list[str] = []
    vlabels = []
    for i, v in enumerate(voice):
        idx = add_input(v["wav"])
        fc.append(f"[{idx}:a]adelay={int(v['at'] * 1000)}:all=1[v{i}]")
        vlabels.append(f"[v{i}]")
    fc.append("".join(vlabels) + f"amix=inputs={len(vlabels)}:normalize=0,"
              f"apad=whole_dur={total:.3f},atrim=0:{total:.3f}[narr]")

    bed: list[str] = []
    norm = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=mono"

    # music: explicit file > episode.json music > synthesised theme
    music = next((p for p in (d / "music.mp3", d / "music.wav") if p.is_file()), None)
    mcfg = ep.get("music") or {}
    music_gain, offset = 0.18, 0.0
    if music is None and mcfg.get("file"):
        music = find(mcfg["file"])
        music_gain, offset = float(mcfg.get("gain", 0.18)), float(mcfg.get("offset", 0))
    if music is None and "--no-music" not in sys.argv:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import stick_lao_theme
        music = work / "theme.wav"
        style = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--music=")),
                     ep.get("music_style", "nithan"))
        if style not in stick_lao_theme.STYLES:
            sys.exit(f"music style must be one of {sorted(stick_lao_theme.STYLES)}")
        stick_lao_theme.write_wav(str(music), stick_lao_theme.render(total, moral_at, style))
        music_gain = 0.36
        print(f"theme: Stick Lao signature theme ({style}), moral drop at {moral_at:.2f}s")
    if music is not None and "--no-music" not in sys.argv:
        idx = add_input(music, loop=True)
        fc.append(f"[{idx}:a]{norm},atrim=start={offset:.3f},asetpts=PTS-STARTPTS,atrim=0:{total:.3f},"
                  f"volume={music_gain},afade=t=in:d=0.8,afade=t=out:st={total - 2.5:.3f}:d=2.5[mus]")
        bed.append("[mus]")

    anchors = {"start": 0.0, "moral": moral_at, "end_card": total - END_CARD}
    flat_scenes = [sc for b in beats for sc in b["scenes"]]
    n_sfx = 0
    for si, (sc, tl) in enumerate(zip(flat_scenes, scenes), 1):
        snd = sc.get("sound") or {}
        amb = snd.get("ambience")
        if amb:
            idx = add_input(find(amb["file"]), loop=True)
            dur = tl["dur"]
            fc.append(f"[{idx}:a]{norm},atrim=0:{dur:.3f},volume={float(amb.get('gain', 0.25))},"
                      f"afade=t=in:d=0.4,afade=t=out:st={max(0.0, dur - 0.4):.3f}:d=0.4,"
                      f"adelay={int(tl['start'] * 1000)}:all=1[amb{si}]")
            bed.append(f"[amb{si}]")
        for fx in snd.get("sfx", []):
            idx = add_input(find(fx["file"]))
            at = max(0.0, tl["start"] + float(fx.get("at", 0)))
            n_sfx += 1
            fc.append(f"[{idx}:a]{fx_chain(fx)},adelay={int(at * 1000)}:all=1[fx{n_sfx}]")
            bed.append(f"[fx{n_sfx}]")
    for fx in ep.get("sfx", []):
        idx = add_input(find(fx["file"]))
        at_raw = fx.get("at", "start")
        at = max(0.0, anchors[at_raw] if isinstance(at_raw, str) else float(at_raw))
        n_sfx += 1
        fc.append(f"[{idx}:a]{fx_chain(fx)},adelay={int(at * 1000)}:all=1[fx{n_sfx}]")
        bed.append(f"[fx{n_sfx}]")

    if bed:
        fc.append("".join(bed) + f"amix=inputs={len(bed)}:normalize=0:duration=longest,"
                  f"apad=whole_dur={total:.3f},atrim=0:{total:.3f}[bed]")
        fc.append("[narr]asplit=2[nmain][nkey]")
        fc.append(f"[bed][nkey]sidechaincompress=threshold={mix['duck_threshold']}:ratio={mix['duck_ratio']}:"
                  f"attack={mix['duck_attack']}:release={mix['duck_release']}[duck]")
        fc.append("[nmain][duck]amix=inputs=2:normalize=0[mix]")
        src = "[mix]"
    else:
        src = "[narr]"
    fc.append(f"{src}loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
    ass_path = str((work / "overlay.ass").resolve()).replace(":", "\\:")
    fc.append(f"[0:v]drawbox=x=0:y=0:w=iw:h=ih:color=0xF2E8D5@0.82:t=fill:enable='gte(t,{ec:.2f})',"
              f"ass={ass_path}:fontsdir={fonts.resolve()}[v]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}",
            "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)]
    run(cmd)
    print(f"wrote {out} ({total:.2f}s, {len(scenes)} scenes, {len(voice)} beats, bed tracks {len(bed)}) and {out.with_suffix('.srt').name}")


if __name__ == "__main__":
    main()
