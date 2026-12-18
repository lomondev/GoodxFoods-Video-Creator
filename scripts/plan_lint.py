#!/usr/bin/env python3
"""plan_lint.py EP_DIR : structural lint of episode.json before any voice call.

Checks beats/scenes against the Stick Lao storybook format and estimates runtime
from Lao letter counts. Exit code 1 if any ERROR.
"""
import json
import re
import sys
from pathlib import Path

LETTERS_PER_SEC = 9.5          # measured: Charon on LaoVoice Studio reads ~9.5 Lao letters/s (EP002 test), even with a 'slow' style
LEAD, TAIL = 0.35, 0.55        # must match assemble_storybook.py
END_CARD = 3.0
MIN_SCENE, MAX_SCENE = 3.5, 9.8
MAX_FIGURES = 5               # stick figures are generated fresh per episode (episode.json "figures")
MAX_BEATS = 8                  # LaoVoice free tier: 10 TTS cues/day, keep 2 spare for fixes

LAO = re.compile(r"[\u0E80-\u0EFF]")


def letters(text: str) -> int:
    return len(LAO.findall(text))


def main() -> int:
    d = Path(sys.argv[1])
    ep = json.loads((d / "episode.json").read_text(encoding="utf-8"))
    beats = ep.get("beats", [])
    errors: list[str] = []
    warns: list[str] = []

    figures = ep.get("figures", {})
    if len(figures) > MAX_FIGURES:
        errors.append(f"{len(figures)} figures (max {MAX_FIGURES})")
    for h, f in figures.items():
        if not f.get("role") or len(f.get("look", "")) < 40:
            errors.append(f"figure {h}: needs role and a full look line (>= 40 chars)")
    for key in ("ep", "slug", "moral", "post_caption", "beats", "figures"):
        if key not in ep:
            errors.append(f"missing top-level key: {key}")

    if not 6 <= len(beats) <= MAX_BEATS:
        errors.append(f"beats={len(beats)}; need 6..{MAX_BEATS} (1:30 = 6-7, 2:00 = 8)")

    total = 0.0
    scene_no = 0
    for i, b in enumerate(beats, 1):
        text = b.get("narration", "")
        n = letters(text)
        est = n / LETTERS_PER_SEC
        if not 40 <= n <= 110:
            errors.append(f"beat {i}: {n} Lao letters (need 40..110)")
        elif n < 70:
            warns.append(f"beat {i}: {n} Lao letters; under 70 makes the episode run short at ~9.5 letters/s")
        if b.get("voice", "Narrator") != "Narrator":
            errors.append(f"beat {i}: narrator only (no character voices)")
        if re.search(r"[0-9A-Za-z\u0E00-\u0E7F]", re.sub(r"<[a-z ]+>", "", text)):
            errors.append(f"beat {i}: digits/Latin/Thai in narration (spell out, transliterate)")
        scenes = b.get("scenes", [])
        if not 1 <= len(scenes) <= 2:
            errors.append(f"beat {i}: {len(scenes)} scenes (need 1 or 2)")
            continue
        length = LEAD + est + TAIL
        shares = [float(s.get("share", 1)) for s in scenes]
        tot = sum(shares)
        for s, sh in zip(scenes, shares):
            scene_no += 1
            dur = length * sh / tot
            cast = s.get("cast", [])
            bad = [c for c in cast if c not in figures]
            if bad:
                errors.append(f"scene {scene_no}: cast {bad} not defined in figures")
            if len(cast) > 3:
                errors.append(f"scene {scene_no}: {len(cast)} characters (max 3)")
            for k in ("location", "shot", "action"):
                if not s.get(k):
                    errors.append(f"scene {scene_no}: missing {k}")
            if dur > MAX_SCENE:
                warns.append(f"scene {scene_no}: ~{dur:.1f}s > {MAX_SCENE}s, last frame will be held; split the beat or shorten text")
            if dur < MIN_SCENE:
                warns.append(f"scene {scene_no}: ~{dur:.1f}s < {MIN_SCENE}s, feels like a flash; raise its share")
        total += length

    total += END_CARD
    if not 85 <= total <= 125:
        errors.append(f"estimated runtime {total:.0f}s; target 90..120s")

    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"beats={len(beats)} scenes={scene_no} est_runtime={total:.1f}s errors={len(errors)} warnings={len(warns)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
