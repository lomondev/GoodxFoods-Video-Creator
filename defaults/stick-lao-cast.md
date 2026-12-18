---
name: stick-lao-cast
description: Stick Lao full cast v1 in the clothed-stick style (man, woman, child, elder, dog, cat, buffalo, butterfly, bird) with fixed descriptions, identity marks and per-character image prompts for nano-banana-pro or Google Flow. Read before drawing or animating any Stick Lao character.
---

# Stick Lao: full cast v1 (clothed-stick style)

> สรุปสั้น: ตัวละครทั้งหมด 9 ตัวของช่อง Stick Lao ในสไตล์หัวกลมขาว แขนขาเส้นเล็ก ใส่เสื้อผ้าจริง. ภาพพรีวิว: `defaults/stick-lao-cast-v1.png`. ชื่อเป็นชื่อชั่วคราว เปลี่ยนได้; เปลี่ยนแล้วต้องใช้ handle ใหม่ทุกไฟล์.

Preview: `defaults/stick-lao-cast-v1.png`. Male lead turnaround: `defaults/stick-lao-stickboy-v1.png` (@Mon turnaround and expressions).

## Style line (repeat unchanged in every prompt)

```text
Clothed stick-figure cartoon: plain white perfectly round heads and thin white
limbs with uniform black outlines, small round white hands, black dot eyes,
simple black line eyebrows and mouths, no nose, no ears on people; real
clothes drawn as simple flat-colour shapes with black outlines; animals drawn
in the same flat style with the same black outline and dot eyes; one flat
darker tone on folds at most, no gradients, no texture, flat light-cream
background. Not 3D, not realistic, no anatomy, no fingers.
```

## Cast

Each character: canonical handle, fixed look, two identity marks. Do not change colours or marks between episodes.

```text
@Mon (ມ່ອນ), man, young adult. Tallest human; head about one quarter of height.
  Marks: solid red baseball cap with darker red curved brim, no logo; oversized plain black T-shirt.
  Outfit: blue denim shorts with lighter rolled cuffs, chunky white sneakers with grey soles.
  Face default: one-sided smirk. Signature: hands in pockets; waves with one hand.

@Kataiy (ກະຕ່າຍ), woman, young adult, same height as @Mon.
  Marks: long straight black hair to the shoulders with a side-swept fringe and a small red flower clip;
         sky-blue ankle-length sinh with a cream woven zigzag hem and a thin gold waist band.
  Outfit: cream short-sleeve fitted blouse, brown flat sandals.
  Face default: gentle smile, small pink cheeks. Signature: one hand on hip.

@Noy (ນ້ອຍ), child, boy about 8, about two thirds of @Mon's height, head relatively larger.
  Marks: three thin black hair strands sticking up from the top of the head; bright yellow T-shirt.
  Outfit: green shorts, red sneakers with white soles.
  Face default: big open grin. Signature: one arm raised, pointing or waving excitedly.

@GrandmaKham (ແມ່ຕູ້ຄຳ), elder woman, a little shorter than @Kataiy.
  Marks: light-grey hair with a small bun and a wooden hairpin, round black glasses;
         purple shawl over the left shoulder with short fringe.
  Outfit: white long-sleeve blouse, dark brown ankle-length sinh with a gold patterned hem,
          brown slippers, wooden walking stick in the right hand.
  Face default: closed happy eyes behind the glasses, warm smile. Signature: taps the stick twice.

@Daeng (ແດງ), dog, medium size, reddish-tan.
  Marks: floppy dark-brown ears; blue collar with a small yellow tag.
  Look: cream muzzle and belly patch, thin legs, tail curled up.

@Som (ສົ້ມ), cat, orange tabby, usually sitting.
  Marks: darker orange stripes on head and sides; red collar with a small yellow bell.
  Look: cream chest, green eyes with slit pupils, pink inner ears, whiskers, tail curled up.

@Khuay (ຄວາຍ), water buffalo, grey, largest character.
  Marks: viewer-left horn bends down and curls toward the cheek, viewer-right horn curves up;
         small orange cloth tied on the up-curving horn.
  Look: pale grey muzzle, half-closed calm eyes, thick legs with dark hooves. Never speaks.

@Kaew (ແກ້ວ), butterfly, small, always flying.
  Marks: sky-blue upper wings with white spots and dark-blue edges; yellow lower wings.
  Look: black body, tiny white round head with dot eyes and a smile, curled antennae.

@Nok (ນົກ), bird, small round songbird.
  Marks: round green body with a yellow belly; orange beak and thin orange legs.
  Look: darker green wing and tail, white eye ring with a black dot eye, tiny head tuft.
```

Scale reference: @Mon = @Kataiy > @GrandmaKham > @Noy. @Khuay is wider than any human is tall. @Kaew and @Nok are about the size of @Noy's head.

## Generate the real sheets with nano-banana-pro

Needs `GEMINI_API_KEY`. One sheet per character, approve, then save under the handle. Pass the preview as the design reference:

```bash
uv run generate_image.py "No text, letters, labels or watermarks anywhere in the image. Character turnaround sheet of @Mon on a plain flat light-cream background: front view with hands in pockets, three-quarter view waving, side view walking right, back view, plus a small strip of four expressions (smirk, grin, talking, surprised). @Mon: [paste the @Mon block]. [paste the style line]. Use the attached image as the design reference; match the man in the red cap exactly." \
  -i defaults/stick-lao-stickboy-v1.png -o refs/Mon.png --aspect-ratio 16:9 --size 2K
```

For every other character, use the same command shape with its block, attach `defaults/stick-lao-cast-v1.png` and name the character to match. Animals: side view, front view, three-quarter view, plus three expressions (calm, happy, surprised).

After all nine are approved, make the lineup with every approved sheet attached (`-i refs/Mon.png -i refs/Kataiy.png ...`, the model accepts several references) and save it as `refs/StickLaoCast.png`.

## Approval checklist (do not paste into the generator)

```text
[ ] Heads perfectly round and white on all people; limbs thin, white, black-outlined.
[ ] Both identity marks visible and in the right colours.
[ ] Outfit colours exactly as listed; no logos or prints.
[ ] Animals use the same outline weight and dot-eye style as the people.
[ ] No fingers, noses or ears on people; no realistic anatomy.
[ ] Flat light-cream background, no text anywhere.
```

## 3D version (cast preview v2)

Preview: `defaults/stick-lao-cast-3d-v2.png` (a real-time 3D blockout made from simple shapes; the generator should push it to finished quality). Same characters, identity marks and colours as above; only the rendering changes.

### 3D style line (replaces the 2D style line when the channel runs in 3D)

```text
Stylised 3D animated toy style: glossy smooth white perfectly round heads, simple
black bead eyes, small black line eyebrows and mouths, no nose, no ears on people;
slim white capsule-shaped arms and legs with small round white hands, no fingers;
clothes as soft matte clay-like shapes in flat solid colours; animals in the same
rounded vinyl-toy style; soft studio lighting from the upper right, gentle rim
light, soft contact shadows, plain warm light-cream background, shallow depth of
field. Not photorealistic, not 2D, not anime, no realistic anatomy, no text.
```

### Copy-paste prompt for Google Flow image (no API key needed) or nano-banana-pro

Attach `defaults/stick-lao-cast-3d-v2.png` as the reference, then:

```text
No text, letters, labels or watermarks anywhere in the image.

Use the attached image as the design reference. Recreate this exact cast as a
polished, finished 3D render, same characters, same colours and same identity
marks, but with smooth high-quality modelling, soft clay and vinyl materials and
cinematic studio lighting.

Cast lineup on a plain warm light-cream background, full body, evenly spaced,
three-quarter front view, soft contact shadows. Top row left to right: @Mon,
@Kataiy, @Noy, @GrandmaKham. Bottom row left to right: @Daeng, @Som, @Khuay,
@Kaew flying, @Nok.

[paste the nine character blocks from the Cast section]

[paste the 3D style line]
```

For single-character turnarounds use the same prompt with one character block and: "front, three-quarter, side and back views plus a small strip of four expressions".
