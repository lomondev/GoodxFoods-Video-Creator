---
name: cartoon-story-context
description: Series bible and episode brief for the Stick Lao channel (default cartoon story profile). Holds the channel context, audience, tone, world, cast references with identity marks, locations, story bank and the per-episode brief to fill. Read it with defaults/cartoon-story-default.md before writing any episode.
---

# Context: Stick Lao channel

> สรุปสั้น: ไฟล์นี้คือ "บริบท" ของช่อง Stick Lao ทั้งโทนเรื่อง ตัวละคร ฉาก กติกาวัฒนธรรม และแบบฟอร์ม brief ต่อตอน. ค่าในไฟล์เป็นค่าเริ่มต้นที่แก้ได้; ตัวละครและฉากด้านล่างเป็นชุดตัวอย่าง ให้เปลี่ยนเป็นของจริงของช่องได้เลย แล้วใช้ handle เดิมทุกตอน.

Edit this file once per series. Every episode reads it. When a line here conflicts with the user's message, the user wins and this file is updated.

## 1. Channel and audience

```text
CHANNEL: Stick Lao
PROJECT: lomondev video creator
LOOK: 2D cartoon, semi-realistic human proportions, flat colour with one soft cel shadow (Stick Lao house style)
CHANNEL VOICE: warm, funny, a little cheeky; never mean
AUDIENCE: Lao families, kids 6 to 12 with parents watching
PLATFORMS: Facebook Reels, TikTok, YouTube Shorts (9:16)
EPISODE LENGTH: 90 s default, 120 s for bigger stories
LANGUAGE: Lao (ພາສາລາວ). Spoken script spells numbers and dates in words.
CAPTIONS: Lao, added in post, two lines max, about 30 characters per line
OUTRO: last 4 s, held final pose; post adds the Stick Lao name and a Lao follow call
VOICE: Lao, generated in LaoVoice Studio
      https://aistudio.google.com/apps/4d4aaa7c-f927-471b-b8c7-215c3fd62819?showPreview=true&showAssistant=true
```

## 2. Tone rules

- Comedy first, heart second, lesson third.
- Problems are everyday and small: a lost buffalo, a broken bicycle, too much sticky rice, a phone game before homework.
- Antagonist force is a situation (weather, time, a misunderstanding), not a villain.
- Adults are kind even when strict. Nobody is humiliated.
- No violence, injury, fear, romance, gambling, alcohol, politics or religion as a gag.
- The moral is shown in action and stated at most once, in the landing segment.

## 3. World

Default setting: a small rice-farming village near Vientiane, with day trips to a town market. Specific details allowed by default:

- sticky rice in a woven bamboo basket (ກະຕິບເຂົ້າໜຽວ)
- wooden stilt house with stairs and space underneath
- green rice paddies, dirt road, coconut and banana trees
- women's sinh skirt with a patterned hem, men's simple short-sleeve shirts
- motorbikes, bicycles, a tuk-tuk at the market
- water buffalo, chickens, a village dog

Do not add temples, monks, flags, uniforms, official buildings or ceremonies unless the user asks and describes them.

## 4. Series cast (starter set, replace with the real cast)

Preview: `defaults/stick-lao-characters-v2.png`. Each character has a canonical handle, two identity marks (one silhouette element, one signature colour item) and a fixed outfit. No two characters share an identity mark.

```text
@Noy: Lao boy, about 9, slim and quick, the shortest of the cast (about five heads tall).
      Face: round, warm tan skin, dark eyes, cheeky wide grin.
      Hair: short black spiky hair.
      Identity mark, silhouette: wide flat woven straw hat with a low crown, worn pushed back.
      Identity mark, colour: small red-and-cream checked pha khao ma scarf knotted at the neck.
      Outfit: white T-shirt, dark green shorts, black rubber sandals.
      Signature gesture: pushes the hat brim up with one finger when he gets an idea.
      Wants: to do grown-up jobs alone. Wrong about: thinking fast is the same as good.

@Kataiy: Lao girl, about 10, Noy's cousin, a head taller than Noy.
       Face: oval, warm tan skin, rosy cheeks, confident half smile.
       Hair: black, one high ponytail.
       Identity mark, silhouette: the high ponytail with a small red hair tie.
       Identity mark, colour: sky-blue sinh skirt with a cream woven zigzag band at the hem.
       Outfit: cream short-sleeve blouse, brown sandals.
       Signature gesture: hands on hips, head tilted.
       Wants: things done properly. Wrong about: thinking rules fix everything.

@GrandmaKham: elderly Lao woman, small, slightly bent forward, lively.
              Face: round, tan, smile lines, eyes that close when she laughs.
              Hair: light grey, neat bun.
              Identity mark, silhouette: grey bun with a wooden hairpin, and a simple wooden walking stick.
              Identity mark, colour: purple shawl draped over the left shoulder.
              Outfit: white blouse, dark brown sinh with a gold patterned hem, brown slippers.
              Signature gesture: taps her walking stick twice before giving advice.
              Role: gentle mentor; always knows, never lectures.

@Khuay: grey water buffalo, big, slow, secretly clever.
        Look: same 2D cartoon style, grey body with a slightly darker belly shadow, pale grey muzzle, half-closed knowing eyes.
        Identity mark, silhouette: viewer-left horn bends down and curls toward the cheek; viewer-right horn curves up.
        Identity mark, colour: small orange cloth tied on the up-curving horn.
        Signature gesture: one slow blink at the camera after a gag.
        Never speaks; reacts with expression and SFX only.
```

Recurring prop:

```text
@RiceBasket: small woven bamboo sticky-rice basket (kratip), warm tan, dark-brown outline, dark carrying string.
```

Rules: at most 3 characters in one shot. Every prompt that shows a character names its handle, both identity marks and the outfit.

## 5. Series locations (starter set)

Softly painted simple backgrounds in the series palette, same outline style as the characters, little detail so the characters read first.

```text
@StiltHouse: wooden Lao stilt house seen from the front yard. Ladder stairs at left,
             open shaded space under the house with a bamboo bench, clay water jar at
             right, banana tree behind the right corner, packed-earth yard in front.
             Morning light from the left.

@RicePaddy: flat green rice paddies to the horizon, a raised earth path running left
            to right across the middle, a small bamboo field hut on stilts at right,
            two coconut trees at far left, a few small white clouds. Bright midday light.

@VillageMarket: small open-air market under one big shade tree. Fruit stall with a
                sky-blue tarp at left, vegetable baskets on woven mats in the centre,
                a parked red tuk-tuk at right. Warm late-afternoon light from the right.
```

Each location keeps its layout and light direction in every episode. A new time of day is a new lighting line, not a new layout.

## 6. Story bank

Offer three of these when the user says "pick one for me". Add new ones as episodes are made.

1. Noy is sent to buy eggs and decides to carry them all at once on his bicycle.
2. Kataiy makes a rule chart for the buffalo; Khuay follows every rule in the wrong way.
3. The rain comes early and the rice must be covered; nobody can find the tarp.
4. Noy hides a broken bowl from Grandma Kham; the hiding causes more mess than the bowl.
5. A phone game versus the evening chores, told as a race.
6. Market day: Noy and Kataiy each think they know the cheapest way to buy fruit.

## 7. Episode brief (fill per episode)

```text
EPISODE: EP001
TITLE (Lao): ...
LENGTH: 90 or 120 seconds
LOGLINE: one sentence: who wants what, what stops them, how it ends
LEAD: @Handle
CAST IN THIS EPISODE: @Handle, @Handle (max 4 in the episode, max 3 per segment)
LOCATIONS: @Handle (max 2)
NEW REFERENCES NEEDED: none, or list with a one-line description
HOOK (first 3 s): ...
RUNNING GAG: set up in seg ..., repeated in seg ..., flipped in seg ...
PLANTED DETAIL: shown in seg ..., pays off in seg ...
LANDING LINE (Lao): ...
MORAL (one sentence, may stay unspoken): ...
STYLE PRESET: A (Stick Lao house style, 2D semi-realistic)
WARDROBE OR STATE CHANGES: e.g. Noy's shirt muddy from seg 5 onward
POST CAPTION: written after the cut with the arnfar-human-voice rules if the user wants it
```

## 8. Voice casting (LaoVoice Studio)

Tool: https://aistudio.google.com/apps/4d4aaa7c-f927-471b-b8c7-215c3fd62819?showPreview=true&showAssistant=true

Pick one voice and one style instruction per character the first time, write the exact voice name next to the handle below, and never change it between episodes.

```text
Narrator: calm, warm storyteller, medium pace         -> LaoVoice Studio voice: (write name once chosen)
Noy: bright young boy, slightly fast, cheeky          -> LaoVoice Studio voice: (write name once chosen)
Kataiy: clear young girl, steady, a bit bossy           -> LaoVoice Studio voice: (write name once chosen)
GrandmaKham: soft older woman, slow, smiling          -> LaoVoice Studio voice: (write name once chosen)
Khuay: no voice; SFX only
```

Generation rules:

- Paste lines one at a time in script order, exactly as in `lines.txt` (Lao script, numbers spelled out in words).
- Keep each line under 9 seconds of speech; split longer lines in the script.
- Join the lines into one track with at least 0.4 s of silence between lines.
- Final file: `voice.wav`, 16-bit PCM WAV, mono. Convert with ffmpeg if the studio exports another format.
- If a name or word is misread, respell it phonetically in Lao in the script and regenerate that line only.
