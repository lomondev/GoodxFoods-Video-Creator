#!/usr/bin/env python3
"""flow_shots.py — make every GoodsxFoods review video from Flow clips, shot by shot.

Subcommands
  prep  CLIPS_DIR OUT_DIR [--factor 1.6]
        For every Flow clip <name>.mp4 write OUT_DIR/<name>.slow.mp4 (motion-interpolated
        slow motion, ~9.6 s from a 6 s clip) and OUT_DIR/<name>.slowflip.mp4 (same, mirrored),
        so one 6 s clip can fill 2-4 different shots without looking repeated.
  plan  EDIT_IN EDIT_OUT --clips OUT_DIR
        Shots written as {"t0", "t1", "clip": "<name>"} get "src" and "in" filled:
        1st use = slow from 0 s, 2nd = slowflip from 0 s, 3rd = slow from the tail,
        4th = slowflip from the tail. Fails if a shot is longer than the slowed clip.
  check EDIT_JSON --clips OUT_DIR
        Hard gate: every shot must be a video (.mp4) and in + duration must fit inside it.
        A still image is only allowed when the shot has "product_still": true (real pack photo).

Usage example
  python3 flow_shots.py prep 06-clips work/clips
  python3 flow_shots.py plan edit.plan.json edit.json --clips work/clips
  python3 flow_shots.py check edit.json --clips work/clips
  python3 build_product_review.py work/clips FONTS out.mp4 edit.json
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

MARGIN = 0.05  # seconds kept free at the clip tail


def probe_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    return float(out)


def has_audio(path: Path) -> bool:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(path)],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    return bool(out)


def slow(src: Path, dst: Path, factor: float, flip: bool) -> None:
    vf = (f"setpts={factor}*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,"
          "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280")
    if flip:
        vf += ",hflip"
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vf", vf]
    if has_audio(src):
        cmd += ["-af", f"atempo={1 / factor:.4f}", "-c:a", "aac", "-b:a", "128k"]
    else:
        cmd += ["-an"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", str(dst)]
    subprocess.run(cmd, check=True)


def cmd_prep(a: argparse.Namespace) -> None:
    src_dir, out_dir = Path(a.clips_dir), Path(a.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    clips = sorted(p for p in src_dir.glob("*.mp4") if ".slow" not in p.name)
    if not clips:
        sys.exit(f"no .mp4 clips in {src_dir}")
    for c in clips:
        for flip, tag in ((False, "slow"), (True, "slowflip")):
            dst = out_dir / f"{c.stem}.{tag}.mp4"
            if dst.exists() and dst.stat().st_mtime >= c.stat().st_mtime:
                continue
            slow(c, dst, a.factor, flip)
        print(f"{c.stem}: {probe_duration(out_dir / f'{c.stem}.slow.mp4'):.2f} s")


def cmd_plan(a: argparse.Namespace) -> None:
    ed = json.loads(Path(a.edit_in).read_text(encoding="utf-8"))
    clips = Path(a.clips)
    uses: dict[str, int] = {}
    for s in ed["shots"]:
        if "clip" not in s:
            continue
        name = s["clip"]
        n = uses.get(name, 0)
        uses[name] = n + 1
        variant = "slow" if n % 2 == 0 else "slowflip"
        f = clips / f"{name}.{variant}.mp4"
        if not f.exists():
            sys.exit(f"missing {f}; run prep first")
        dur = round(s["t1"] - s["t0"], 3)
        length = probe_duration(f)
        if dur > length - MARGIN:
            sys.exit(f"shot {s['t0']}-{s['t1']} ({dur} s) longer than {f.name} ({length:.2f} s): split it")
        tail = math.floor((length - MARGIN - dur) * 100) / 100
        s["src"] = f.name
        s["in"] = 0.0 if (n // 2) % 2 == 0 else tail
        s.pop("move", None)
    Path(a.edit_out).write_text(json.dumps(ed, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in sorted(uses.items()):
        print(f"{k}: used {v}x")


def cmd_check(a: argparse.Namespace) -> None:
    ed = json.loads(Path(a.edit_json).read_text(encoding="utf-8"))
    clips = Path(a.clips)
    errors: list[str] = []
    end = 0.0
    for i, s in enumerate(ed["shots"]):
        if abs(s["t0"] - end) > 0.01:
            errors.append(f"shot {i}: gap/overlap at {s['t0']} (previous ended {end})")
        end = s["t1"]
        f = clips / s["src"]
        if f.suffix != ".mp4":
            if not s.get("product_still"):
                errors.append(f"shot {i} ({s['t0']}-{s['t1']}): still image {f.name} - every shot must be a Flow clip")
            continue
        if not f.exists():
            errors.append(f"shot {i}: {f} missing")
            continue
        dur = s["t1"] - s["t0"]
        if s.get("in", 0) + dur > probe_duration(f) - MARGIN + 1e-6:
            errors.append(f"shot {i}: in {s.get('in')} + {dur:.2f} s runs past {f.name}")
    if abs(end - ed["total"]) > 0.01:
        errors.append(f"shots end at {end}, total is {ed['total']}")
    if errors:
        sys.exit("FLOW SHOT CHECK FAILED\n" + "\n".join(errors))
    print(f"ok: {len(ed['shots'])} shots, all Flow video, {ed['total']} s")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    pp = sub.add_parser("prep")
    pp.add_argument("clips_dir")
    pp.add_argument("out_dir")
    pp.add_argument("--factor", type=float, default=1.6)
    pp.set_defaults(fn=cmd_prep)
    pl = sub.add_parser("plan")
    pl.add_argument("edit_in")
    pl.add_argument("edit_out")
    pl.add_argument("--clips", required=True)
    pl.set_defaults(fn=cmd_plan)
    pc = sub.add_parser("check")
    pc.add_argument("edit_json")
    pc.add_argument("--clips", required=True)
    pc.set_defaults(fn=cmd_check)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
