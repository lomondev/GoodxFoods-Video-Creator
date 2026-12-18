---
name: lao-tts-script-rules
description: Rules for writing Lao dialogue that Gemini TTS (LaoVoice Studio) reads correctly, based on Google's Gemini TTS documentation plus measured Lao timing; with the lint command, number and date spelling tables, tag list, style rules and the pronunciation-fix loop. Read before writing any Stick Lao line.
---

# Lao TTS script rules (Gemini TTS / LaoVoice Studio)

> สรุปสั้น: เขียนบทพูดลาวให้ Gemini TTS อ่านถูกทุกคำ: ช่อง text ใส่เฉพาะคำที่จะพูดจริง, ตัวเลขเขียนเป็นคำลาว, คำต่างประเทศเขียนเป็นอักษรลาวตามเสียง, ห้ามมีวงเล็บ/สัญลักษณ์/อีโมจิ/ตัวอักษรไทย, แท็กใช้ได้เฉพาะรายการของ Google แบบภาษาอังกฤษในวงเล็บแหลม <...>, style สั้นและไม่ใส่อายุ/เพศ/ชื่อ/สำเนียง, บรรทัดละไม่เกิน 60 ตัวอักษรลาวต่อท่อน 10 วิ. ก่อนสร้างเสียงทุกครั้งให้รัน `python scripts/lao_tts_lint.py lines.txt` ต้องผ่าน 0 errors.

## 0. Facts this file is built on

- Lao is supported by Gemini TTS (Gemini API language table; Cloud TTS lists `lo-LA` as **Preview**). Preview means quality can change: re-listen after model updates.
- Google: the `text` field is treated **strictly as a verbatim transcript**. Everything in it is spoken.
- Google: style goes in `speech_metadata.style`; most requests need **no style at all**; extra prompt text **increases drift**; do **not** put age, gender, names or permanent accent in style; pick the voice for identity.
- Google: tags are **English words in angle brackets**, a fixed list of human vocalisations and pauses; **no sound-effect tags**; for non-English transcripts keep the tags in English.
- Google: up to 2 speakers per multi-speaker call; LaoVoice Studio sends one call per line, so speaker count is not limited there.
- Limits: 4,000 bytes per text field; about 655 s of audio per call.
- Measured on LaoVoice Studio (EP000, Puck and Kore): 7.3 to 10.6 Lao letters per second; a 60-letter line ran 8.2 s.

## 1. What may appear in a line

A line is `Speaker: text`, one speaker, one line per 10 s segment.

Allowed in `text`:
- Lao letters (U+0E80 to U+0EFF), one space between phrases, and the punctuation `. , ! ? …`
- Gemini vocal tags from section 4, at most two per line

Not allowed (the linter fails the line):
- digits of any kind, Arabic or Lao (`0-9`, `໐-໙`)
- Latin letters (English words, brand names, units)
- Thai letters (they look like Lao but are read as Thai)
- brackets `( ) [ ] { }`, quotes, `% & / + = @ # $ * _ ~ ^ |`, emoji
- the Lao abbreviation mark `ຯ`
- stage directions such as `(ຫົວເລາະ)` or `[laughs]`
- zero-width characters, non-NFC text, a tone mark typed before an above-vowel

## 2. How to write Lao so it is read correctly

1. **Write exactly what should be heard.** If a person would say it, write it; if not, delete it.
2. **Numbers, money, dates, times, percentages: spell them out** (tables in section 6). `25%` -> `ຊາວຫ້າ ເປີເຊັນ`. `10:30` -> `ສິບໂມງເຄິ່ງ`.
3. **Foreign words in Lao script, as pronounced.** `OK` -> `ໂອເຄ`, `TikTok` -> `ຕິກຕອກ`, `Facebook` -> `ເຟສບຸກ`, `AI` -> `ເອໄອ`, `Wi-Fi` -> `ວາຍຟາຍ`. Record every new one in the pronunciation table (section 7).
4. **Acronyms:** write the letters as spoken (`ສ.ປ.ປ ລາວ` -> `ສາທາລະນະລັດ ປະຊາທິປະໄຕ ປະຊາຊົນລາວ` or the spoken short form the channel uses). No dotted abbreviations.
5. **Spaces = breathing points.** Lao has no word spaces; put one space at each phrase break, never inside a word. Too few spaces makes the voice rush; spaces inside words make it stumble.
6. **Close every sentence** with `.`, `!` or `?` so the intonation lands. Questions need `?` (rising tone).
7. **Short, spoken sentences.** One idea per sentence, at most two sentences per line, 60 Lao letters per 10 s segment (WARN above 51). Split long lines into two segments, never speed up the audio.
8. **Particles carry the tone.** Use natural spoken Lao particles (`ເດີ້`, `ເນາະ`, `ແມ່ນບໍ່`, `ໂອ້ຍ`) instead of tags for emotion; Google: the words should match the intended tone.
9. **Correct modern spelling and typing order.** Consonant, then vowel, then tone mark (`ນ້ຳ` = ນ + ້ + ຳ). Use the ligatures `ໜ ໝ ຫຼ` where standard. A wrong order can look right on screen and still be misread.
10. **`ໆ` repetition:** usually fine; if the audio skips the repeat, write the word twice (`ງ່າຍງ່າຍ`).
11. **No reading of names in Latin.** Character names in the text are Lao (`ມ່ອນ`, `ກະຕ່າຍ`); the ASCII handle is only the speaker label.
12. **Captions are separate.** Captions may break lines with `\N`; the TTS text never contains `\N`.

## 3. Style field (speech_metadata.style / LaoVoice "instruction")

- Start empty. Add style only when a line needs a specific delivery.
- One short phrase about delivery or emotion only: `cheerful and quick`, `worried, a little scolding`, `whispered`, `speaking slowly`, `excited`.
- Never in style: age, gender, names, accent, "native Lao", persona descriptions, "keep the same voice". Identity comes from the voice choice (section 5).
- Same character, same voice, same short style across episodes.
- English is fine for style even when the line is Lao.

## 4. Tags (Gemini API spelling: English, angle brackets)

Pauses: `<short pause>`, `<long pause>`
Vocalisations: `<laugh>` `<laughter>` `<chuckle>` `<giggle>` `<sigh>` `<gasp>` `<breath>` `<heavy breath>` `<exhales>` `<cough>` `<sneeze>` `<yawn>` `<groan>` `<grunt>` `<cheer>` `<shout>` `<scream>` `<cry>` `<sob>` `<whimper>` `<tsk>` `<pff>` `<phew>` `<snicker>` `<snort>` `<throat-clearing>` `<whispers>` `<whispering>` `<cackle>` `<argh>` `<growl>` `<grr>` `<hiss>` `<moan>` `<pant>` `<shriek>` `<sighs>` `<chuckles>`

Rules: at most two tags per line; never sound effects (`<applause>`, `<door>`, `<music>`); put tags where the sound happens: `ໂອ້ຍ <sigh> ອີ່ມແລ້ວ.` Square-bracket tags belong to the Cloud TTS console, not the Gemini API used by LaoVoice Studio.

## 5. Voices (fixed per character)

| Handle | Lao | Voice | Google descriptor |
|---|---|---|---|
| Mon | ມ່ອນ | Puck | Upbeat |
| Kataiy | ກະຕ່າຍ | Kore | Firm |
| Noy | ນ້ອຍ | Leda | Youthful |
| GrandmaKham | ແມ່ຕູ້ຄຳ | Sulafat | Warm |
| Narrator | | Charon | Informative |

Two characters in one scene must never share a voice.

## 6. Spelling tables

Numbers: ສູນ 0, ໜຶ່ງ 1, ສອງ 2, ສາມ 3, ສີ່ 4, ຫ້າ 5, ຫົກ 6, ເຈັດ 7, ແປດ 8, ເກົ້າ 9, ສິບ 10, ສິບເອັດ 11, ສິບສອງ 12, ຊາວ 20, ຊາວເອັດ 21, ສາມສິບ 30, ຮ້ອຍ 100, ພັນ 1,000, ໝື່ນ 10,000, ແສນ 100,000, ລ້ານ 1,000,000.
Examples: 125 = ໜຶ່ງຮ້ອຍຊາວຫ້າ; 2026 = ສອງພັນຊາວຫົກ; 50,000 ກີບ = ຫ້າສິບພັນກີບ (or ຫ້າໝື່ນກີບ; pick one per channel and keep it).
Money: `ກີບ`, `ໂດລາ`, `ບາດ`. Percent: `ເປີເຊັນ`. Half: `ເຄິ່ງ`. Quarter: `ໜຶ່ງສ່ວນສີ່`.
Months: ມັງກອນ, ກຸມພາ, ມີນາ, ເມສາ, ພຶດສະພາ, ມິຖຸນາ, ກໍລະກົດ, ສິງຫາ, ກັນຍາ, ຕຸລາ, ພະຈິກ, ທັນວາ.
Date: `ວັນທີ ຊາວຫ້າ ເດືອນ ຕຸລາ`. Time: `ເຈັດໂມງເຊົ້າ`, `ສິບໂມງເຄິ່ງ`, `ສາມໂມງແລງ`.

## 7. Pronunciation fix loop

When a word is misread:
1. Re-spell it the way it sounds in Lao script (split a long compound with one space, or write a loanword phonetically).
2. Regenerate **only that line** (one TTS call), never edit the waveform or speed it up.
3. Add the fix below so every later episode uses it.

| Written meaning | Write it as |
|---|---|
| OK | ໂອເຄ |
| TikTok | ຕິກຕອກ |
| Facebook | ເຟສບຸກ |
| AI | ເອໄອ |
| Stick Lao | ສະຕິກ ລາວ |

## 8. Checklist before any voice generation

1. `python scripts/lao_tts_lint.py <lines.txt or episode.json>` -> `0 errors` (warnings reviewed).
2. Every line: one speaker, one idea, ends with `. ! ?`.
3. Style empty or one short delivery phrase.
4. Voices match section 5; no two speakers share a voice.
5. After generation: every cue `isQuotaFallback: false`; listen once for misread words; fix with section 7.

## 9. Known LaoVoice Studio deviations from Google's guidance (fix in the app)

The app's `/api/tts/generate-timeline` builds the style from `Persona: ... (Age group: ..., Gender: ...)`, a cue note and a master-director line, and its `generateSpeechAudio` adds a long "Vocal Age Profile" sentence for children and elders. Google advises against age, gender and accent in style and warns that extra prompt text increases drift. Until the app is changed, send `instruction` as one short delivery phrase and leave `globalInstruction` empty. Prompt for the app's Gemini assistant:

```text
Update server.ts so it follows Google's Gemini TTS guidance: 1) style sent to the model = only the cue's short delivery phrase (cue.instruction or emotion), no persona, age group, gender, accent, names or master-director text; 2) remove the "Vocal Age Profile" sentences; 3) send the line text unchanged as the verbatim transcript; 4) only fall back to the local synthesizer on HTTP 429, surface every other error, and show a red warning plus block export when any cue has isQuotaFallback true; 5) add voices Leda and Sulafat to the persona list.
```
