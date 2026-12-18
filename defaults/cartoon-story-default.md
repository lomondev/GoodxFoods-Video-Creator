---
name: cartoon-story-default
description: Default production profile and step-by-step instruction for 90-second or 120-second Stick Lao channel episodes (2D cartoon stories with semi-realistic human characters, Lao voice from LaoVoice Studio) in Google Flow. Load it whenever the user asks for a cartoon, animated story, ກາຕູນ, การ์ตูน or "make an episode" without giving a full production profile. It pre-answers the orchestrator intake so only the story idea and length need asking.
---

# Default: Stick Lao episode (1:30 or 2:00)

> สรุปสั้น: ค่าเริ่มต้นของช่อง Stick Lao: การ์ตูน 2D ตัวละครสัดส่วนใกล้มนุษย์จริง (ไม่สมจริง 100%) เรื่องละ 1 นาที 30 วิ หรือ 2 นาที. ถามผู้ใช้แค่ "ไอเดียเรื่อง" กับ "ความยาว 90 หรือ 120 วิ" ที่เหลือใช้ค่าในไฟล์นี้ทั้งหมด. เสียงพากย์ภาษาลาวทำใน LaoVoice Studio ก่อน แล้วค่อยตัดภาพให้ตรงเสียง. ทุกขั้นมีจุดอนุมัติก่อนใช้เครดิต.

Read with this file: `defaults/cartoon-story-context.md` (series bible and episode brief), `core/flow-orchestrator.md`, `core/flow-voice-sync.md`, `formats/flow-stick-animation.md`, `formats/flow-2d-animation.md`, `reference/TEMPLATES.md`.

Voice tool: LaoVoice Studio, the user's own Google AI Studio app:
https://aistudio.google.com/apps/4d4aaa7c-f927-471b-b8c7-215c3fd62819?showPreview=true&showAssistant=true

## 1. Pre-filled production profile

Paste this block at the top of every episode. It satisfies the orchestrator intake gate. Change a line only when the user says so.

```text
SURFACE: Google Flow
MODEL: Gemini Omni Flash
MODE: References to Video
SEGMENT LENGTH: 10 seconds nominal; voice-synced segments take 4, 6, 8 or 10 seconds from scripts/voice_timing.py
ASPECT RATIO: 9:16 vertical
CHANNEL: Stick Lao
FORMAT: narrative 2D cartoon short, one complete story per episode
VISUAL TREATMENT: Stick Lao house style (2D cartoon, semi-realistic proportions, preset A in section 3)
RUNTIME: 90 seconds or 120 seconds (user picks; default 90)
DELIVERY: Facebook Reels, TikTok, YouTube Shorts
LANGUAGE: Lao voice; Lao captions; Thai or English only on request
AUDIO POLICY: voice-first. Narration and dialogue generated in LaoVoice Studio. Flow audio is discarded. Music and SFX added in post.
TEXT POLICY: NO TEXT IN THE IMAGE. Captions, titles, speech bubbles and outro added in post.
BEAT MODE: exact (one beat per second)
AUDIENCE: family, all ages; nothing violent, scary or adult
```

Why these defaults:

- Omni Flash 10 s segments give the fewest segments per minute and accept 4, 6 and 8 s for short voice lines. Veo 3.1 caps at 8 s and its references mode is 8 s only.
- Flow cannot speak Lao reliably and cannot lip-sync to uploaded audio, so the voice is the master clock.
- 2D with semi-realistic proportions reads as human but stays clearly drawn, which keeps Flow away from realistic-person refusals. Lip-sync is window-level, so talking shots stay medium or wide; no mouth close-ups.
- Generated lettering in Lao script is unreliable, so no text is ever generated.

If the user asks for 16:9 (YouTube long-form), change only `ASPECT RATIO` and the `[RATIO]` in the style line. Everything else holds.

## 2. Intake: ask only what is missing

Ask at most these, in one message, and only if not already given:

1. Story idea, or "pick one for me" (then offer three loglines from the context file's story bank).
2. Length: 90 or 120 seconds.
3. Moral or punchline the episode must land (optional).
4. Cast: which series characters appear; any new character.

Do not ask about surface, model, mode, ratio, audio or text. They are answered above.

## 3. Style presets

One preset for the whole channel. Repeat its line unchanged in every reference, storyboard and video prompt. For 16:9 reference sheets swap `vertical 9:16` for `widescreen 16:9`.

### Preset A: Stick Lao house style (default): 2D, semi-realistic proportions

```text
2D cartoon animation with semi-realistic human proportions (children about
five heads tall, adults about six): clean dark-brown outlines of even weight,
flat colour fills with one soft cel-shadow tone, natural friendly faces with
simple eyes, small nose and expressive mouth, real hands, warm tan Lao skin
tones, limited palette of rice-paddy green, warm sand, sky blue, terracotta
red, cream and dark brown, softly painted simple backgrounds with little
detail, vertical 9:16. Not 3D, not photorealistic, not chibi, not anime,
no gradients, no texture noise.
```

House rules:

- Every character has a canonical handle and exactly two identity marks (one silhouette element, one signature colour item) plus a fixed outfit. Outfit colours never change unless the episode brief says so.
- Same outline weight and same cel-shadow treatment on every character and prop.
- At most 3 characters in one shot. Talking shots are medium or wide; no mouth close-ups.
- Camera: locked, slow push-in, straight pan or cut. No orbits.
- Preview of the starter cast: `defaults/stick-lao-characters-v2.png`.

### Preset B: stick figure (only on request)

Use `formats/flow-stick-animation.md` unchanged. Cheapest and most consistent; good for quick skits.

### Mouth system

| State | Drawing | When |
|---|---|---|
| closed | relaxed closed mouth | default, every listener, every gap, every `Narrator` window |
| talking | mouth opening and closing several times a second, simple shapes, no teeth detail | only inside the character's talk window |
| smile | closed or open smile | authored reactions only |

Sell speech with the body: head nod, hand gesture, lean toward the listener.

## 4. Runtime arithmetic

Nominal plan at 10 s per segment. The voice planner may split or merge segments; the story beats stay the same.

| Length | Story segments | Outro | Storyboard panels (2x2) | Video generations before retries |
|---|---:|---|---:|---:|
| 90 s | 9 x 10 s | last 4 s of segment 9, overlay in post | 36 | 9 |
| 120 s | 12 x 10 s | last 4 s of segment 12, overlay in post | 48 | 12 |

Plus reference sheets: one per new character, one per new location. Reuse series references across episodes; never regenerate an approved one.

Budget retries at 1.5x the video count. Tell the user to check current Flow credit cost in the interface before generating.

### Speech budget

- Speech fills about 65 to 75 percent of runtime. The rest is gags, reactions, pauses and SFX.
- 90 s episode: about 60 to 65 s of spoken voice. 120 s episode: about 80 to 85 s.
- Per 10 s segment: one or two lines, at most 8 s of speech. A single line may never exceed 9.2 s (planner hard limit).
- Starting estimate for Lao TTS: about 30 to 35 syllables per 10 s segment. The measured voice track is the truth, not this estimate.

## 5. Story structure

Every segment ends on a clear frame that the next segment can open from.

### 90 seconds (9 segments)

| Seg | Time | Job |
|---:|---|---|
| 1 | 0-10 | HOOK. Visual surprise, problem or question in the first 3 s. No slow establishing shot. |
| 2 | 10-20 | WHO AND WANT. Lead and what they want, shown not told. |
| 3 | 20-30 | OBSTACLE. What stands in the way. |
| 4 | 30-40 | TRY 1. First attempt fails, ideally funny. |
| 5 | 40-50 | ESCALATE. Stakes rise; second character pushes back or helps wrongly. |
| 6 | 50-60 | TRY 2 or TWIST. Unexpected turn. Plant the payoff here if not earlier. |
| 7 | 60-70 | LOW POINT or BIG GAG. The moment of highest tension. |
| 8 | 70-80 | PAYOFF. Lead solves it using the planted detail or the lesson. |
| 9 | 80-90 | LANDING. Punchline or warm moral in one line (0-6 s), then a held final pose for the outro overlay (6-10 s). |

### 120 seconds (12 segments)

| Seg | Time | Job |
|---:|---|---|
| 1 | 0-10 | HOOK |
| 2 | 10-20 | WHO AND WANT |
| 3 | 20-30 | WORLD. Setting and supporting character, with a planted detail |
| 4 | 30-40 | OBSTACLE |
| 5 | 40-50 | TRY 1, fails |
| 6 | 50-60 | CONSEQUENCE. Things get worse |
| 7 | 60-70 | MIDPOINT TWIST |
| 8 | 70-80 | TRY 2, fails bigger or comic set piece |
| 9 | 80-90 | LOW POINT. Quiet, honest beat; silence allowed |
| 10 | 90-100 | REALISATION. The planted detail returns |
| 11 | 100-110 | PAYOFF |
| 12 | 110-120 | LANDING. Punchline or moral line, then held pose for the outro overlay |

### Story rules

- One lead, one want, one problem. No subplots.
- Running gag or motif used three times: set up, repeat, flip at the payoff.
- The moral is acted out, not preached. At most one spoken moral line, in the landing.
- Every new idea must be visible. If it only exists in dialogue, cut it or show it.
- At most 3 characters on screen in one segment; at most 2 locations per episode.
- No real people, brands, logos or copyrighted characters.

## 6. Pipeline with approval gates

Stop at every gate and wait for approval. Do not generate references or video before the gate before it is approved.

**Step 1. Brief.** Fill the episode brief from `defaults/cartoon-story-context.md`. Print the production profile block.

**Step 2. Beat sheet.** Segment table from section 5 with: segment, time, job, location handle, cast handles, what we see, final frame.

**Step 3. Script as lines file.** One `Speaker: text` row per spoken line in performance order; `---` forces a cut. Speakers are handle names without `@`. Off-screen narration uses the speaker `Narrator`. Lao text only, numbers spelled out in words.

> GATE 1: user approves beat sheet and script.

**Step 4. Generate and plan the voice.** In LaoVoice Studio (link at the top), generate the lines in script order, each character always on its fixed voice from the context file. Join them into one file with at least 0.4 s of silence between lines and save it as `voice.wav`. The planner accepts only PCM WAV; if the studio gives another format, convert first:

```bash
ffmpeg -i voice-from-studio.mp3 -ac 1 -ar 24000 -c:a pcm_s16le episodes/EP001/voice.wav
```

Listen once for misread Lao words (names, numbers, loanwords). Fix them by respelling in the script and regenerating that line, never by editing the waveform. Then:

```bash
python scripts/voice_timing.py episodes/EP001/voice.wav \
  --lines episodes/EP001/lines.txt --model omni-flash \
  --json-out episodes/EP001/plan.json \
  --skeleton episodes/EP001/mouth-timelines.md \
  --split episodes/EP001/voice-segments \
  --retimed episodes/EP001/voice-retimed.wav
```

Re-map the beat sheet onto the planned segments. If the plan total runs more than 8 s over or under the target length, edit the script and re-record; never speed-change the voice.

> GATE 2: voice locked, segment plan accepted.

**Step 5. References.** Reuse approved series references. For new characters and locations, write reference sheets with `reference/TEMPLATES.md` sections 1 and 2 and the series style line.

> GATE 3: every reference image approved and saved under its `@Handle`.

**Step 6. Storyboards.** One contact sheet per segment via `core/flow-storyboard-director.md` (10 s = 4 panels 2x2; 8 s and 6 s = 3 panels 3x1; 4 s = 2 panels 2x1). Panels sit on the opening state, the start of the first talk window, the key action, and the final handoff frame.

> GATE 4: every storyboard approved; final panels cropped and saved.

**Step 7. Video prompts.** One self-contained prompt per segment using `prompts/voice-synced-video.md`, with the planned duration, the style line, the cast line, one beat per second, the `MOUTH TIMELINE` copied unchanged, the final frame and the silent `AUDIO` block. For `Narrator` windows add: `@Narrator is off-screen voice-over; no on-screen character moves its mouth during @Narrator windows.`

**Step 8. Validate and audit.** For every segment:

```bash
python scripts/validate.py episodes/EP001/video-prompts.md \
  --segment-length 10 --surface flow --model omni-flash \
  --mode references-to-video --beat-mode exact --no-require-audio
```

Use each segment's own length when lengths differ. Then run `core/flow-continuity-auditor.md`.

> GATE 5: audit clean; user starts generation.

**Step 9. Generate and check clips.** Accept a clip only if talking starts and stops within about 0.3 s of its window and only the scheduled speaker's mouth moves. Otherwise regenerate.

**Step 10. Post.** Clips back to back at their `timeline_start`; mute all Flow audio; `voice-retimed.wav` at 0:00; Lao captions from `plan.json` (caption start = `timeline_start` + window start) in Noto Sans Lao or Phetsarath OT; music ducked well under voice; SFX on gags; Stick Lao outro overlay (channel name and follow call in Lao) over the held final pose. Export 1080x1920, 30 fps, H.264, AAC, loudness near -14 LUFS integrated.

## 7. Episode folder

```text
episodes/EP001-short-slug/
  brief.md
  beat-sheet.md
  lines.txt
  voice.wav
  plan.json
  mouth-timelines.md
  voice-segments/
  voice-retimed.wav
  references.md
  storyboard-package.md
  video-prompts.md
  audit.md
  captions.srt
  post-caption.txt
```

## 8. Risks to flag every episode

- Identity drift between segments: attach every on-screen character's reference every time and name its identity marks.
- Style drift toward 3D, anime, chibi or photoreal: the full Stick Lao style line with its negatives goes in every prompt.
- Identity drift (face, hair, outfit colours): attach the approved sheet and name each character's identity marks in every prompt.
- Hands: check fingers in every clip; regenerate on extra or fused fingers.
- Generated text or speech bubbles: the text policy is the first line of every non-storyboard prompt.
- Lip-sync miss over 0.3 s: regenerate, do not stretch audio.
- Total runtime drift after voice planning: fix in the script, not the edit.
- Culture: use only details from the context file or the user; ask before inventing customs, clothing or places.
