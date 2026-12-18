#!/usr/bin/env python3
"""build_product_review.py SRC_DIR FONTS OUT.mp4 [EDIT.json] — GoodsxFoods hybrid review: Flow clips + product still + Tukta voice + Lao captions + source cards."""
import json, subprocess, sys
from pathlib import Path

src, fonts, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
ed = json.loads(Path(sys.argv[4] if len(sys.argv) > 4 else src / "edit.json").read_text(encoding="utf-8"))
work = out.parent / "work"; work.mkdir(parents=True, exist_ok=True)
W, H, FPS = 720, 1280, 30

def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)

parts: list[Path] = []
for i, s in enumerate(ed["shots"]):
    dur = round(s["t1"] - s["t0"], 3)
    o = work / f"shot{i:02d}.mp4"
    f = src / s["src"]
    if f.suffix == ".mp4":
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(s["in"]), "-i", str(f), "-an",
             "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},tpad=stop_mode=clone:stop_duration=3",
             "-t", str(dur), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(o)])
    else:
        n = int(round(dur * FPS))
        z = f"1+0.10*on/{n}" if s["move"] == "in" else f"1.10-0.10*on/{n}"
        run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(f),
             "-vf", f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
                    f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}",
             "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(o)])
    parts.append(o)

(work / "concat.txt").write_text("".join(f"file '{p.resolve()}'\n" for p in parts))

def ts(t: float) -> str:
    t = max(0.0, t); h = int(t // 3600); m = int(t % 3600 // 60); sec = t % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Phetsarath OT,50,&H00FFFFFF,&H00FFFFFF,&H00141414,&H96000000,0,0,0,0,100,100,0,0,1,4,1,2,44,44,230,1
Style: Title,Phetsarath OT,54,&H00FFFFFF,&H00FFFFFF,&H00226B3F,&H96000000,0,0,0,0,100,100,0,0,3,16,0,8,40,40,230,1
Style: Card,Phetsarath OT,46,&H0000D7FF,&H00FFFFFF,&H00141414,&H96000000,0,0,0,0,100,100,0,0,3,14,0,8,50,50,360,1
Style: Src,Phetsarath OT,22,&H00F0F0F0,&H00FFFFFF,&H00141414,&H8C000000,0,0,0,0,100,100,0,0,3,6,0,8,40,40,300,1
Style: AI,Phetsarath OT,18,&H00D0D0D0,&H00FFFFFF,&H00141414,&H96000000,0,0,0,0,100,100,0,0,1,2,0,3,24,24,40,1
Style: CTA,Phetsarath OT,58,&H00FFFFFF,&H00FFFFFF,&H00226B3F,&H96000000,0,0,0,0,100,100,0,0,3,18,0,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
total = ed["total"]
cta_t0 = float(ed.get("cta_t0", total - 9.6))
rows = [f"Dialogue: 3,{ts(0)},{ts(3.6)},Title,,0,0,0,,{{\\fad(150,250)}}{ed['hook_title']}",
        f"Dialogue: 0,{ts(0)},{ts(total)},AI,,0,0,0,,{ed['ai_note']}"]
for c in ed["cards"]:
    if c.get("cta") or c["t0"] >= cta_t0:
        rows.append(f"Dialogue: 3,{ts(c['t0'])},{ts(c['t1'])},CTA,,0,0,0,,{{\\fad(250,0)}}{c['text']}")
    elif c["text"]:
        rows.append(f"Dialogue: 2,{ts(c['t0'])},{ts(c['t1'])},Card,,0,0,0,,{{\\fad(200,200)}}{c['text']}")
    rows.append(f"Dialogue: 2,{ts(c['t0'])},{ts(c['t1'])},Src,,0,0,0,,{{\\fad(200,200)}}{c['src']}")
for cue in ed["cues"]:
    caps = cue["caps"]
    if cue.get("splits") and len(cue["splits"]) == len(caps):
        sp = list(cue["splits"]) + [cue["dur"]]
        for x, a, b in zip(caps, sp[:-1], sp[1:]):
            rows.append(f"Dialogue: 1,{ts(cue['start'] + a)},{ts(cue['start'] + b)},Cap,,0,0,0,,{x}")
        continue
    w = [max(1, len(x.replace("\\N", ""))) for x in caps]; tot = sum(w); cur = cue["start"]
    for x, wi in zip(caps, w):
        end = cur + cue["dur"] * wi / tot
        rows.append(f"Dialogue: 1,{ts(cur)},{ts(end)},Cap,,0,0,0,,{x}")
        cur = end
if ed.get("cta_pos") == "top":
    head = head.replace("&H96000000,0,0,0,0,100,100,0,0,3,18,0,5,40,40,0,1", "&H96000000,0,0,0,0,100,100,0,0,3,18,0,8,40,40,375,1")
ass = work / "captions.ass"
ass.write_text(head + "\n".join(rows) + "\n", encoding="utf-8")

# ---- sound design: party-style signature mix ----
# edit.json "sound": {"kit": DIR, "music": FILE, "music_gain": 0.30, "ambience_gain": 0.5, "auto_sfx": true, "sfx": [{"at": s, "file": f, "gain": g}]}
snd = ed.get("sound", {})
edit_path = Path(sys.argv[4]) if len(sys.argv) > 4 else src / "edit.json"
kit = Path(snd.get("kit", src))
if not kit.is_absolute():
    kit = (edit_path.parent / kit).resolve()
music = Path(snd["music"]) if snd.get("music") else src / "music.mp3"
if not music.is_absolute():
    music = kit / music
music_gain = float(snd.get("music_gain", 0.12 if not snd else 0.30))
amb_gain = float(snd.get("ambience_gain", 0.0 if not snd else 0.5))

sfx: list[dict] = list(snd.get("sfx", []))
if snd.get("auto_sfx"):
    sfx.append({"at": 0.0, "file": "sfx-party-popper.mp3", "gain": 0.55})
    sfx.append({"at": 3.6, "file": "sfx-yay.mp3", "gain": 0.30})
    for s_ in ed["shots"][1:]:
        if s_["t0"] < cta_t0 - 0.5:
            sfx.append({"at": max(0.0, s_["t0"] - 0.25), "file": "sfx-whoosh.mp3", "gain": 0.22})
    for c in ed["cards"]:
        if c["t0"] >= cta_t0:
            continue
        sfx.append({"at": c["t0"], "file": "sfx-pop.mp3" if c.get("text") else "sfx-bubble-pop.mp3", "gain": 0.35 if c.get("text") else 0.22})
    sfx.append({"at": cta_t0, "file": "sfx-tada.mp3", "gain": 0.55})
    sfx.append({"at": cta_t0 + 0.9, "file": "sfx-party-horn.mp3", "gain": 0.40})

inputs = ["-f", "concat", "-safe", "0", "-i", str(work / "concat.txt"), "-i", str(src / "voice.wav")]
parts_a = [f"[1:a]apad=whole_dur={total},aresample=48000,asplit=2[vo][sc]"]
labels: list[str] = ["[vo]"]
idx = 2
if music.is_file():
    inputs += ["-stream_loop", "-1", "-i", str(music)]
    parts_a.append(f"[{idx}:a]atrim=0:{total},asetpts=N/SR/TB,volume={music_gain},afade=t=in:d=0.6,"
                   f"afade=t=out:st={total-2.5}:d=2.5,aresample=48000[mraw]")
    parts_a.append("[mraw][sc]sidechaincompress=threshold=0.04:ratio=8:attack=15:release=350:makeup=1[m]")
    labels.append("[m]")
    idx += 1
if amb_gain > 0:
    for i, s_ in enumerate(ed["shots"]):
        f = src / s_["src"]
        if f.suffix != ".mp4":
            continue
        dur = round(s_["t1"] - s_["t0"], 3)
        inputs += ["-i", str(f)]
        ms = int(s_["t0"] * 1000)
        parts_a.append(f"[{idx}:a]atrim=start={s_['in']}:duration={dur},asetpts=N/SR/TB,volume={amb_gain},"
                       f"afade=t=in:d=0.15,afade=t=out:st={max(0.0, dur-0.25)}:d=0.25,aresample=48000,adelay={ms}|{ms}[amb{i}]")
        labels.append(f"[amb{i}]")
        idx += 1
for j, e in enumerate(sfx):
    f = Path(e["file"]);  f = f if f.is_absolute() else kit / f
    if not f.is_file():
        print("skip missing sfx", f); continue
    inputs += ["-i", str(f)]
    ms = int(float(e["at"]) * 1000)
    parts_a.append(f"[{idx}:a]aresample=48000,volume={e.get('gain', 0.3)},adelay={ms}|{ms}[fx{j}]")
    labels.append(f"[fx{j}]")
    idx += 1
if len(labels) == 1:
    parts_a.append(f"[vo]loudnorm=I=-14:TP=-1.5:LRA=11[a]")
else:
    parts_a.append(f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0,"
                   f"atrim=0:{total},loudnorm=I=-14:TP=-1.5:LRA=11[a]")
afilter = ";".join(parts_a)
vf = (f"[0:v]drawbox=x=0:y=0:w=iw:h=ih:color=black@{ed.get('cta_dim', 0.35)}:t=fill:enable='gte(t,{cta_t0})',"
      f"ass={ass.resolve()}:fontsdir={fonts.resolve()}[v]")
run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", f"{vf};{afilter}",
     "-map", "[v]", "-map", "[a]", "-t", str(total), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
     "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])
print("wrote", out)
