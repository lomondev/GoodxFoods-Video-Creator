#!/usr/bin/env python3
"""Lint Lao TTS lines for Gemini TTS before generating audio.

Input: a lines file ("Speaker: text" per line, "---" allowed) or episode.json
(segments[].speaker/.text). Exit code 1 when any ERROR is found.

Rules follow Google's Gemini TTS guidance (the text field is a verbatim
transcript; only listed English vocal tags in angle brackets; no sound-effect
tags) plus Lao-script checks measured on LaoVoice Studio output
(about 7.3 to 10.6 Lao letters per second; a 60-letter line ran 8.2 s).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

ALLOWED_TAGS = {
    "argh", "breath", "heavy breath", "exhales", "cackle", "cheer", "chuckle", "chuckles",
    "cough", "cry", "gasp", "giggle", "groan", "growl", "grunt", "grr", "hiss", "laugh",
    "laughter", "moan", "pant", "pff", "phew", "scream", "shout", "shriek", "sigh", "sighs",
    "sneeze", "snicker", "snort", "sob", "throat-clearing", "tsk", "whimper", "whispers",
    "whispering", "yawn", "short pause", "long pause",
}
SPEAKER = re.compile(r"^\s*([A-Za-z][A-Za-z0-9]*)\s*:\s*(.*?)\s*$")
TAG = re.compile(r"<([^<>]{1,40})>")
LAO_LETTER = re.compile(r"[຀-໿]")
THAI = re.compile(r"[฀-๿]")
LATIN = re.compile(r"[A-Za-z]")
DIGIT = re.compile(r"[0-9໐-໙]")
ZERO_WIDTH = re.compile(r"[​-‍⁠﻿­]")
SYMBOLS = re.compile(r"[%&@#$/\\+=*_~^|\[\]{}()\"“”«»]")
EMOJI = re.compile(r"[\U0001F000-\U0001FAFF☀-➿]")
TONE = "່້໊໋"
ABOVE_VOWEL = "ັິີຶືົໍ"
LAO_REPEAT = "ໆ"   # ໆ
LAO_ELLIPSIS = "ຯ"  # ຯ
TERMINAL = (".", "!", "?", "…")

def load(path: Path) -> list[tuple[str, str]]:
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        return [(s["speaker"], s["text"]) for s in data["segments"]]
    rows = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.strip() == "---":
            continue
        m = SPEAKER.match(raw)
        if not m:
            rows.append(("?", raw))
        else:
            rows.append((m.group(1), m.group(2)))
    return rows

def lint(speaker: str, text: str, max_letters: int, rate: float) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    if speaker == "?":
        out.append(("ERROR", "line must look like 'Speaker: text' with an ASCII PascalCase speaker"))
    if unicodedata.normalize("NFC", text) != text:
        out.append(("ERROR", "text is not Unicode NFC; re-save it normalised"))
    if ZERO_WIDTH.search(text):
        out.append(("ERROR", "zero-width or soft-hyphen characters present; delete them"))
    for tag in TAG.findall(text):
        if tag.strip().lower() not in ALLOWED_TAGS:
            out.append(("ERROR", f"tag <{tag}> is not a Gemini TTS vocal tag; remove it or use a listed one"))
    body = TAG.sub(" ", text)
    if "[" in body or "]" in body:
        out.append(("ERROR", "square-bracket tags are not used by the Gemini API TTS; use <short pause> style tags"))
    if THAI.search(body):
        out.append(("ERROR", "Thai characters found; retype those words in Lao script"))
    if LATIN.search(body):
        out.append(("ERROR", "Latin letters found; write foreign words phonetically in Lao (OK -> ໂອເຄ)"))
    if DIGIT.search(body):
        out.append(("ERROR", "digits found; spell numbers, dates, times and money out in Lao words"))
    if SYMBOLS.search(body):
        out.append(("ERROR", "symbols or brackets found (% & / + = ( ) quotes ...); say them in words or delete"))
    if EMOJI.search(body):
        out.append(("ERROR", "emoji found; delete them"))
    if LAO_ELLIPSIS in body:
        out.append(("ERROR", "ຯ abbreviation mark found; write the full words"))
    for i, ch in enumerate(body[:-1]):
        if ch in TONE and body[i + 1] in ABOVE_VOWEL:
            out.append(("ERROR", f"tone mark typed before an above-vowel near '{body[max(0,i-2):i+3]}'; type vowel first, then tone mark"))
        if ch in TONE and body[i + 1] in TONE:
            out.append(("ERROR", f"two tone marks in a row near '{body[max(0,i-2):i+3]}'"))
    if LAO_REPEAT in body:
        out.append(("WARN", "ໆ repetition mark: usually read correctly, but if the audio skips it, write the word twice"))
    letters = len(LAO_LETTER.findall(body))
    if letters == 0:
        out.append(("ERROR", "no Lao text"))
    est = letters / rate if rate else 0
    if letters > max_letters:
        out.append(("ERROR", f"{letters} Lao letters (~{est:.1f} s); max {max_letters} per 10 s segment; split the line"))
    elif letters > max_letters * 0.85:
        out.append(("WARN", f"{letters} Lao letters (~{est:.1f} s); close to the limit"))
    if not body.rstrip().endswith(TERMINAL):
        out.append(("WARN", "end the line with . ! or ? so the sentence intonation closes"))
    if re.search(r"\s{2,}", text.strip()):
        out.append(("WARN", "double spaces; use one space between phrases"))
    if len(text.encode("utf-8")) > 3800:
        out.append(("ERROR", "line over 3,800 bytes; split it (TTS limit is 4,000 bytes per text)"))
    return out

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", type=Path)
    ap.add_argument("--max-letters", type=int, default=60, help="Lao letters per 10 s segment (default 60, measured worst case about 8.2 s)")
    ap.add_argument("--rate", type=float, default=7.3, help="slowest measured Lao letters per second, used for the estimate (default 7.3)")
    args = ap.parse_args()
    rows = load(args.path)
    errors = 0
    for n, (spk, txt) in enumerate(rows, 1):
        issues = lint(spk, txt, args.max_letters, args.rate)
        letters = len(LAO_LETTER.findall(TAG.sub(" ", txt)))
        status = "OK " if not any(s == "ERROR" for s, _ in issues) else "ERR"
        print(f"[{status}] {n:02d} {spk}: {letters} letters ~{letters/args.rate:.1f}s")
        for sev, msg in issues:
            print(f"       {sev}: {msg}")
            errors += sev == "ERROR"
    print(f"{len(rows)} lines, {errors} errors")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
