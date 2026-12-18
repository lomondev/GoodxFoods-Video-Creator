---
name: product-review-default
description: Default production profile for GoodsxFoods 9:16 product review videos (hybrid style C). Real product photo for every shot where the label shows; Google Flow video only for motion beats (pour, cook, sizzle, plate, origin). Load when the user asks for a product review, product video, รีวิวสินค้า or ລີວິວສິນຄ້າ for a GoodsxFoods item.
---

# Default: GoodsxFoods product review (style C, hybrid)

> สรุปสั้น: วิดีโอรีวิวสินค้า 9:16. ช็อตไหนเห็นฉลาก ใช้รูปจริงขยับกล้องใน post. ช็อตไหนต้องเคลื่อนไหว (เท, ผัด, ทอด, จัดจาน, แหล่งที่มา) ให้ Flow เจนก่อน แล้วค่อยเลือกตัดมาใช้เฉพาะช่วงที่อยากสื่อเป็นวิดีโอ. ข้อมูลสุขภาพใช้เฉพาะที่มีแหล่งอ้างอิง. ทุกขั้นมีจุดอนุมัติก่อนใช้เครดิต.

Read with this file: `formats/flow-ads.md`, `core/flow-voice-sync.md`, `core/flow-asset-manager.md`, `reference/TEMPLATES.md`, `defaults/lao-tts-script-rules.md`, and the Project instructions (16-section product output, accuracy rules).

## 1. Production profile

```text
SURFACE: Google Flow
MODEL: Gemini Omni Flash
MODE: References to Video (product + dish references); Text to Video for origin b-roll
SEGMENT LENGTH: 4, 6, 8 or 10 seconds, taken from scripts/voice_timing.py
ASPECT RATIO: 9:16 vertical
CHANNEL: GoodsxFoods
FORMAT: product review + one recipe demo
VISUAL TREATMENT: hybrid. Real product photo for label shots, Flow video for motion beats
RUNTIME: 60 seconds or 90 seconds (default 60)
DELIVERY: Facebook Reels, TikTok, Instagram Reels, product page
LANGUAGE: Lao voice and captions; Thai or English captions on request
AUDIO POLICY: voice-first. Lao voiceover from LaoVoice Studio. Flow audio discarded. Music and SFX in post.
VOICE: LaoVoice Studio preset ນາງ ຕຸກຕາ (Tukta), category ໄວລຸ້ນຍິງ (Youth Female). Fixed for every product video.
TEXT POLICY: NO TEXT IN GENERATED VIDEO. Captions, price card, claims source line, CTA added in post.
PRESENTER: none on camera. Voiceover only (Flow cannot lip-sync uploaded Lao audio).
```

## 1a. Voice

Voice tool: LaoVoice Studio (Google AI Studio app):
https://aistudio.google.com/apps/4d4aaa7c-f927-471b-b8c7-215c3fd62819?showPreview=true&showAssistant=true

- Voice: **ນາງ ຕຸກຕາ (Tukta)**, ໄວລຸ້ນຍິງ (Youth Female). Use it for every line of every product video; never switch voice mid-video or between products.
- One narrator only. In `lines.txt` the speaker is `Tukta` for every row.
- Tone: warm, friendly, clear, like a young shop host explaining a product she trusts. Not shouting, not hard-sell.
- Export, convert to PCM WAV if needed, and save as `03-voice/voice.wav`:

```bash
ffmpeg -i voice-from-studio.mp3 -ac 1 -ar 24000 -c:a pcm_s16le products/<SKU>-<slug>/03-voice/voice.wav
```

- Misread words (brand names, Extra Virgin, numbers): fix by respelling in the script and regenerating that line, never by editing the waveform.

## 2. The split rule: photo or Flow video

Decide per beat, in this order:

| Beat shows | Source | Why |
|---|---|---|
| Front label, brand name, grade, size, price | **REAL PHOTO** with post motion (push-in, slide, parallax, light sweep) | Flow garbles label text; label must be exact |
| Bottle or pack as a shape, label turned away or out of focus | Flow video allowed, product reference attached | Shape and colour render fine; text never readable |
| Pouring, drizzling, frying, sizzling, mixing, plating, steam, bite | **FLOW VIDEO** | This is what video is for |
| Origin and process (grove, harvest, cold press, factory) | Flow video, generic, labelled "typical process" in caption if not brand-verified | Never imply it is the brand's own facility |
| Nutrition or claim card | Post graphic over photo or slow b-roll | Numbers must be exact and sourced |
| CTA, price, shop info | Post graphic over real photo | Exact text |

Generate every Flow beat first, then pick only the moments that earn motion. A beat may fall back to a still (photo or Nano Banana frame) if the clip is weak; video is never mandatory for a beat.

Hard rules for Flow prompts:
- The product reference is `@Product`. State in every prompt: match `@Product` shape, cap and colour exactly; label faces away from camera or is out of focus; no readable text, logos or numbers anywhere.
- No hands of a real identifiable person, no faces close-up. Hands only, neutral.
- Food must look edible and correctly cooked for the method shown.

## 3. Beat map

### 60 seconds

| # | Time | Job | Source |
|---:|---|---|---|
| 1 | 0-4 | HOOK: the most appetising motion (pour on hot pan, drizzle on salad) | Flow |
| 2 | 4-10 | WHAT IT IS: product hero, name, grade, size, origin | Photo |
| 3 | 10-20 | WHY IT IS GOOD: 2 verified facts max, source line on screen | Photo + Flow b-roll |
| 4 | 20-26 | HOW IT IS MADE: typical process, labelled | Flow |
| 5 | 26-46 | RECIPE DEMO: one dish, 3 to 4 steps | Flow |
| 6 | 46-52 | HOW TO USE AND STORE: heat guidance, storage | Photo + Flow |
| 7 | 52-60 | CTA: price, goodsxfoods.com, wholesale line, follow | Photo + post graphic |

### 90 seconds

Same order. Beat 3 takes up to 3 facts (10-30), beat 5 becomes two dishes or one dish with more steps (36-70), beat 6 adds a "who it is for" line for restaurants and cafés (70-80), CTA 80-90.

## 4. Claims ledger rules (`01-facts.md`)

Every sentence in the script that states a fact maps to one ledger row:

```text
| id | claim (Lao) | claim (EN) | status | source | exact wording limit |
```

- status: `verified-product` (label or manufacturer), `verified-category` (EFSA, US FDA, WHO, systematic review; applies to the product category), `general` (culinary knowledge), `unverified` (cannot be used in the script).
- Health claims use the authorised or qualified wording only. No "cures", "treats", "prevents disease". Category claims are phrased as category facts, never as this brand's proven result unless the brand meets the stated condition.
- Comparisons: factual properties only (fat profile, oxidative stability, smoke point range with source). Never a named competitor or brand.
- Anything a viewer could act on for health ends with a moderation line (part of a balanced diet).

> GATE 1: ledger approved before any script is written.

## 5. Pipeline with gates

Folder per product: `products/<SKU>-<slug>/`

```text
00-input/      product photos, product URL, label photos (front, back, nutrition)
01-facts.md    claims ledger + 16-section product content
02-script.md   beat table + Lao voice lines (lines.txt format) + FB/TikTok captions
03-voice/      voice.wav, plan.json, voice-segments/, voice-retimed.wav
04-refs/       @Product sheet, @Dish stills, cut-out product PNG
05-segments.md Flow prompts per Flow beat, validated
06-clips/      Flow MP4 downloads, picked takes marked
07-final/      final 9:16 MP4, SRT, captions, cover
```

1. **Intake.** Product photo(s), goodsxfoods product URL or SKU, and if possible back label + nutrition panel photos.
2. **Research and ledger.** Read label from photos, search manufacturer and authority sources, fill `01-facts.md`. > GATE 1
3. **Script.** Beat table with source column (Photo / Flow), Lao lines per `defaults/lao-tts-script-rules.md`, numbers spelled out, run `scripts/lao_tts_lint.py`. > GATE 2
4. **Voice.** LaoVoice Studio voice ນາງ ຕຸກຕາ (Tukta), convert to PCM WAV, run `scripts/voice_timing.py --model omni-flash`. > GATE 3
5. **References.** Cut-out product PNG from the real photo, `@Product` reference sheet, dish stills in Nano Banana (0 credits). > GATE 4
6. **Flow prompts.** One prompt per Flow beat, run `scripts/validate.py --no-require-audio`. Report credit estimate. > GATE 5 (credits spent only after this)
7. **Generate and pick.** Generate all Flow beats, keep the best take per beat, mark the in/out seconds to use.
8. **Assemble.** `python3 scripts/build_product_review.py SRC_DIR FONTS_DIR OUT.mp4 edit.json`: photo motion shots, picked clips, voice.wav, music (defaults/sounds/music-bright-acoustic.mp3 at 12%), Lao captions, a source line on every fact card, CTA. AI-illustration note on screen when AI images are used.
9. **Cover (mandatory, every video).** `python3 scripts/make_cover.py cover.json FONT_DIR 07-final/<slug>-cover` -> 1080x1920 PNG/JPG + 4:5 grid crop. Max 3 sourced chips, trust line with real source names, brand, AI note; text inside the 4:5 centre crop; no superlatives or cure words. A video without a cover is not finished. > GATE 6 final review

Reference run: `products/EVOO-pilot-extra-virgin-olive-oil/` (ledger, lines, edit.json, cover.json, final MP4 and cover).

## 6. Credit arithmetic (check the live interface first)

Measured 2026-10-31: 12 credits per 8 s Omni 1.1 Flash 720p Ingredients clip (x1); Nano Banana stills 0 credits; LaoVoice quota 10 calls/day, so group lines into at most 8 cues. A 60 s review typically has 4 to 6 Flow beats, so roughly 50 to 75 credits before retries. Budget retries at 1.5x.
