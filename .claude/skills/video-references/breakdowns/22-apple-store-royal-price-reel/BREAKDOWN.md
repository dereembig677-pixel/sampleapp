# Ref 22: Apple Store Royal price reel, frame-accurate breakdown

Analysis of the **finished reference only**. No new footage was edited.

| | |
|---|---|
| Source | Google Drive folder `1yc7MrYcca_aFNG8Z6rxRl3gf7oXOJC99`, the only file in it |
| Filename (verified) | `applestoreroyal_20261218_132255667.mp4` (5,561,333 bytes, the same size as Drive reports) |
| SHA-256 | `cf72d1e8797270c674786bf02f890bdceb27b957771f79edce96b142bfcf2531` |
| Video | H.264 High, yuv420p, **720 × 1280**, **30 fps CFR** (r = avg = 30/1), **841 frames**, **28.033 s** |
| Audio | HE-AAC, 44.1 kHz, stereo, 28.117 s, ≈57 kb/s |
| Loudness | **−14.1 LUFS integrated**, LRA 2.8 LU. No silence ≥ 0.25 s below −35 dB anywhere |
| Saved copy | `../../references/22-apple-store-royal-price-reel.mp4` (+ `.sheet.jpg`) |

**How it was inspected**
1. With audio: the whole file was transcribed with Whisper large-v3 (fa) with word timestamps, and the loudness, silence, transient and spectrogram data were measured.
2. Frame by frame: all 841 frames were extracted. The per-frame scene score and mean luma were logged. Every change was viewed frame by frame at full resolution (strips around each flash, glyph build, caption swap, calendar entry and CTA).
3. Layer extents were measured with colour masks (blue, red, cyan, green) and gridded frames. Camera scale was measured with ORB features and a RANSAC similarity fit on background-only regions.

Timecodes are `s.ms` and frames `fN` (0-based, 30 fps). Coordinates are **% of frame** (x from the left, y from the top) with a ±1–2 % tolerance. Whisper word times are accurate to about ±3 frames.

> **Legend.** **Proven** = directly visible or measured in the frames or audio.
> **Reconstruction** = my best guess at *how* it was made. It is not proven.
> No font names, plugins or sound libraries are claimed anywhere.

Deliverable images in this folder:
- `contact-sheet-timestamped.jpg`: the whole reel every 10 frames, with timecode, frame number, shot colour band and flash frames outlined in red.
- `keyframes-annotated.jpg`: 12 keyframes with measured layer boxes.
- `flash-transitions-frame-by-frame.jpg`: 3 of the 5 flashes, every frame.

---

## 1. Spoken track (with audio, normal speed)

ASR was corrected **only** where on-screen text proves the wording (ASR heard "مولدتست" where the screen shows "مهلت تست", and "میدن" where it shows "میدم").

| time | spoken (ASR + on-screen verification) | confidence |
|---|---|---|
| 0.00–2.68 | ۵۰۰ میلیونه، ولی قسطیش میشه ۸۰۰ میلیون(ه) | high |
| 2.68–5.74 | ۳۰۰ میلیونه، ولی قسطیش میشه ۴۵۰ میلیون(ه) | high |
| 5.74–8.64 | ۲۰۰ میلیونه، ولی قسطیش میشه ۳۰۰ میلیون(ه) | high |
| 8.64–11.18 | اگه تو هم مثل من زورت میاد پول سودی بدی | high (on-screen) |
| 11.18–17.06 | بیا همین امروز گوشیتو به بهترین قیمت میخرم و هر مدل آیفونی که بخوای بهت میدم با یک ماه مهلت تست | high (on-screen) |
| 17.06–21.92 | یعنی یک ماه برو باهاش کار کن، هر عیب و ایرادی داشت بیا یه دونه دیگه‌شو بهت میدم | high (on-screen) |
| 21.92–27.54 | آدرس مجموعه و لیست موجودی آیفون‌های کارکرده‌مون رو اگه می‌خوای، این پایین … عدد یک رو کامنت کن | **medium**: the middle words are not on screen and the ASR is unclear around 25.9–26.6 s |

Key word onsets (s): ۵۰۰ 0.00 · ولی 0.98 · ۸۰۰ 1.84 · ۳۰۰ 2.68 · ولی 3.66 · ۴۵۰ 4.48 · ۲۰۰ 5.74 · ولی 6.80 · ۳۰۰ 7.66 · اگه 8.64 · بیا 11.18 · یعنی 17.06 · هر 19.28 · بیا 20.50 · آدرس 21.92 · لیست 23.20 · عدد 26.64.

**Audio bed (proven):** there is continuous low-frequency energy under the voice and no gaps, so a music or ambience bed is present.
**Not proven:** no tempo could be confirmed (the high-frequency transients are irregular and follow speech consonants). No whoosh, riser or hit can be separated from the voice at the flash points. A broadband swell sits just before two of the flash peaks, but it overlaps speech onsets.

---

## 2. Shot list and camera

| shot | frames | time | content | camera (measured) |
|---|---|---|---|---|
| **A1** | f0–f83 | 0.000–2.767 | Medium-wide at the phone-case wall under the backlit "HARMAN / APPLE" sign; display table of boxed iPhones in the foreground; speaker holds an orange phone | Static to f33, then **scale 1.000 → 1.150 between f33 and f50** (1.026 @f36, 1.089 @f42, 1.143 @f48, 1.150 @f54), then holds. Starts about 4 frames after "ولی" |
| **A2** | f84–f177 | 2.800–5.900 | Same setup, another take, silver phone | Static to about f115, then **1.000 → 1.146 between f115 and f135**, then holds. Starts about 5 frames after "ولی" |
| **A3** | f178–f264 | 5.933–8.800 | Same setup, black phone | **No punch-in** (1.000–1.006) |
| **B** | f265–f521 | 8.833–17.367 | Medium shot, store interior ("ROYAL" wall), iPhone boxes in the foreground | Handheld. Background scale drifts 1.00 → 0.97. Framing changes come from the **speaker moving**, not from a zoom |
| **C** | f522–f663 | 17.400–22.100 | Starts as a tight chest-and-face crop, then opens out; the "APPLE" sign enters at the top by about f612 | **Pull-back: scale 1.00 → 0.82 between f528 and f576** (relative), then handheld drift |
| **D** | f664–f840 | 22.133–28.000 | Exterior of the storefront: wide shot, speaker standing on artificial grass | **Physical forward move with an arc to the right**: scale 1.00 → 1.20 by f718. A side wall is revealed around f744 (parallax, so a real camera move and not a digital zoom). Ends on a medium close-up |

Reconstruction: the A1/A2 punch-ins are digital scale keyframes on a precomp that holds the footage **and** the text. The blue numerals' width grows ×1.155, which matches the footage, so text and plate scale together. The curve looks like an ease-in-out of about 17 frames, with most of the change in the middle 8 frames.

---

## 3. Flash transitions (5)

Mean luma (Y, 0–255) per frame. Normal picture ≈ 100–115.

| # | frames (first → last affected) | ramp up | peak | picture cut (new shot first visible) | ramp down | sentence onset → cut |
|---|---|---|---|---|---|---|
| F1 | f80 → f88 | f80 130 · f81 172 · f82 211 | **f83 229** | f83 → **f84** | f85 217 · f86 175 · f87 132 · f88 116 | "۳۰۰" 2.68 s → 2.80 s (+4 f) |
| F2 | f175 → f183 | f175 132 · f176 174 · f177 213 | **f178 230** | about f177/178 | f180 218 · f181 178 · f182 134 · f183 116 | "۲۰۰" 5.74 → 5.93 (+6 f) |
| F3 | f263 → f269 | f263 145 · f264 200 | **f265 208** | f264 → **f265** | f267 179 · f268 132 · f269 105 | "اگه" 8.64 → 8.83 (+6 f) |
| F4 | f519 → f527 | f519 118 · f520 152 · f521 188 | **f522 204** | about f521/522 | f524 186 · f525 148 · f526 115 · f527 102 | "یعنی" 17.06 → 17.37 (+9 f) |
| F5 | f661 → f669 | f661 130 · f662 170 | **f663 210** | f663 → **f664** | f664 192 · f666 178 · f667 147 · f668 113 · f669 100 | "آدرس" 21.92 → 22.13 (+6 f) |

**Proven:** each flash is 7–9 frames long with a 2–4 frame ramp up and a 3–5 frame ramp down. The cut is hidden at the brightest frame. The peak is *not* pure white (Y ≈ 204–230). Highlights clip first, scene detail stays faintly visible (the sign and silhouette), and there is a slight warm or cream cast. Every flash sits on a **sentence boundary**: the new sentence's audio starts 4–9 frames *before* the picture cut (a J-cut).
**Reconstruction:** an exposure or brightness ramp (or a screen-blended warm white solid with a soft bloom), centred on the cut, keyed roughly 3 frames up and 4 frames down. It is not a hard white frame.

---

## 4. Text layers

### L1 · Blue numerals (A1–A3)

| | A1 | A2 | A3 |
|---|---|---|---|
| Exact text | `500,000,000` | `300,000,000` | `200,000,000` |
| First visible | f2 | ≤ f88 (shown during the flash tail) | ≤ f184 |
| Settled / readable | f28 | f112 | about f208 |
| Exit | hard, at the cut f83/84 (under F1) | under F2 | under F3 |

- **Position (proven):** settled before the zoom at **x 18–82 %, y 30–36 %**, horizontally centred. After the punch-in it is **x 13.2–86.8 %, y 28.9–35.2 %** (A1) and x 13.6–86.8 % (A2). Cap height ≈ 6 % of frame height.
- **Look (proven):** Western (Latin) digits with comma separators. Heavy, rounded-terminal, slightly condensed sans. The face has a light cyan to sky-blue vertical gradient (lighter at the top). There is a **dark blue extrusion toward the lower left** (about 3–5 px at 720p) and a soft dark shadow. No outline stroke.
- **Motion (proven, f2–f28 and f88–f112):** each glyph, digits *and* commas, animates **independently**. It starts small and above its final slot at scattered heights (up to about 15 % of the frame above the baseline) and **drops straight down** into place, decelerating, over about 6–10 frames. Start offsets are staggered by about 1–2 frames in a **non-sequential order** (zeros in the middle and right often land before the leading digit). No visible overshoot or bounce. The extrusion becomes obvious as each glyph lands.
- **Layer order (proven):** in front of the background and **behind the speaker**. The head covers the bottom of the central digits after the punch-in (f40, f60, f72).
- **Audio sync:** the build starts on the spoken first number (A1 f2 against "۵۰۰" at 0.00 s) and is readable about 0.9 s after it.
- **Reconstruction:** a per-character animator (position Y offset + scale from about 40 %) with a randomised range selector and an ease-out (about cubic-out), on a 3D-extruded text layer. A rotoscoped matte of the speaker sits above it.

### L2 · White line under the blue numerals ("…میلیونه")

- **Text:** A1 `پانصد میلیونه`, A2 `سیصد میلیونه`, A3 `دویست میلیونه`. Proven are the visible parts (`پـ…میلیونه`, `سیصد مـ…لیونه`, `دویست …ونه`). The middle is always hidden by the head, and the full wording follows the audio.
- **Position:** x ≈ 16–84 %, y ≈ 35.5–39 %, directly under the numerals and spanning their width.
- **Look:** white, medium-weight Persian sans, with a **long stretched kashida stroke** that fills the gap so the line matches the width of the number. Subtle shadow, no outline.
- **Motion:** reveals **right → left** (RTL). The kashida stroke grows leftward (f2 → about f20) and the last word appears around f16–20.
- **Layer:** **behind the head** (proven: the head cuts the stroke in every beat).

### L3 · Red numerals ("behind the speaker")

| | A1 | A2 | A3 |
|---|---|---|---|
| Exact text | `800,000,000` | `450,000,000` | `300,000,000` |
| First visible | f50–52 | about f136 | about f230–232 |
| Settled | f68 | about f152–160 | about f248 |
| Exit | under F1 | under F2 | under F3 |
| Spoken number | 1.84 s (f55) | 4.48 s (f134) | 7.66 s (f230) |

- **Position:** A1 **x 12.5–87.2 %, y 42–50.3 %** (inside the punch-in). A3 x 17.8–81.9 %, y 43.3–50.7 %. It sits across the speaker's neck and upper chest, about 7 % below the blue line.
- **Look:** saturated red face, darker red extrusion, a **strong red outer glow or bloom** that spills onto the background, and the same digit design as L1.
- **Motion (proven f50–f68):** revealed **right → left**: ones-place zeros appear first (f54–f58), and the left group "800" arrives last with **horizontal motion blur** (f64), so it travels fast from the left. Settles in about 16–18 frames.
- **Layer (proven):** **behind the speaker** for the whole hold. The neck and jacket cover the middle digits, and the glow is also cut by the body.
- **Audio sync (proven):** first visible within ±3 frames of the spoken second number in all three beats.
- **Reconstruction:** a per-character slide-in from the left with motion blur, using a reversed (right-to-left) range order. Glow is a duplicate blurred layer or a glow effect. All of it sits under a person matte.

### L4 · Script line ("ولی قسطیش میشه …")

- **Text:** A1 `ولی قسطیش میشه هشتصد میلیون`, A2 `ولی قسطیش میشه چهارصد و پنجاه میلیون`, A3 `ولی قسطیش میشه سیصد میلیون`. The **number word is red** (هشتصد / چهارصد … / سیصد) and the rest is white.
- **Position:** x ≈ 18–72 %, y ≈ 50–53.5 %, on the chest under the red numerals.
- **Look:** a **calligraphic or handwritten-style connected Persian script** with swashes and a slightly sloped baseline. White plus a red key word, with a thin dark shadow. This is a different family from L1/L2.
- **Motion (proven, A1):** word by word, RTL: f44 `ولی` · f46 `قسطیش` · f48 `میشه` · f52 red number word · f56 `میلیون`. The first word lags the voice by about 15 frames and catches up by the number.
- **Layer:** drawn over the jacket. At f172 the held phone appears to cover part of `… و پنجاه`, so this line *may* also sit under a hand/phone matte (not fully certain).

### L5 · Shot B headline ("اگه تو هم / مثل من")

- **Text:** line 1 `اگه تو هم`, line 2 `مثل من` (with a kashida stroke).
- **First visible:** f265, already complete under the F3 flash (its entry is not observable). Readable at f269.
- **Exit (proven):** f334–f350. Line 1 **un-types from the left end** (f334 `اگه تو`, f338 `اگه ت`, f342 `اگه`, f345 `ا`, gone at f348). Line 2 retracts along its kashida with a **horizontal smear** (f342–f352) and is gone by about f356. The exit starts at about 11.13 s, as the capsule phrase "…سودی بدی" completes.
- **Position:** line 1 x ≈ 40–84 %, y ≈ 40–45.5 %. Line 2 x ≈ 60–78 %, y ≈ 45.5–48 %. Placed on the **white chest panel** of the jacket, right of centre.
- **Look:** black, ultra-heavy Persian display face. Line 2 is about 50 % the size of line 1. The jacket's logo stays **visible through the letters** (f280, f334–342).
- **Layer (proven):** **behind the hand and arm** (f290: the wrist covers the letters).
- **Reconstruction:** reduced opacity or a multiply/darken-type blend (shown by the visible logo) under a person matte. The exit is a reversed typewriter with motion blur on the kashida.

### L6 · Metallic subtitle capsule (shot B)

- **Position (proven, constant):** **x ≈ 30–70 %, y ≈ 52–56 %** (centre x 50, y 54), over the zipper and sternum, well below the face. Length ≈ 40 % of frame width, height ≈ 3.5–4 %. It does not track the speaker.
- **Look:** a pill with a dark, smoky, translucent interior, a **bright chrome rim** (white to grey gradient, thicker at the rounded ends) and an inner glossy highlight. Text is white, medium-bold Persian sans, ≈ 2.3 % of frame height, right-aligned inside the pill (RTL start).
- **Per-phrase behaviour (proven):**
  1. Between phrases the pill empties and a **white teardrop-shaped specular streak** sweeps through it (bulb on the left, tapering right) for about 4–7 frames: f346, f381, f430, f465, f493.
  2. Words then appear **one at a time**. Each new word first shows **below the line at partial opacity** and rises into place in about 4–6 frames (f353 `همین`, f395 `قیمت`, f402 `میخرم`, f472 `میدم`, f507 `مهلت`).
  3. On the first phrase the first word `زورت` shows (f297) **before** the pill outline draws (f304).
- **Layer (proven):** **on top** of the speaker. The pill rim draws over the hand at f451 and f500.
- **Phrases:**

| # | frames (sweep → last frame) | exact text | spoken |
|---|---|---|---|
| 1 | f297 → f342 | `زورت میاد پول سودی بدی` | 9.74–11.1 s |
| 2 | f346 → f380 | `بیا همین امروز گوشیتو` | 11.18–12.5 |
| 3 | f381 → f429 | `به بهترین قیمت میخرم` | 12.60–14.0 |
| 4 | f430 → f464 | `هر مدل آیفونی که بخوای` | 14.14–15.4 |
| 5 | f465 → f492 | `بهت میدم با یک` | 15.50–16.3 |
| 6 | f493 → f521 (exits under F4) | `ماه مهلت تست` | 16.34–17.0 |

- **Sync:** each word lands 0–10 frames after it is spoken.
- **Reconstruction:** a vector pill with gradient strokes plus an animated specular gradient that sweeps on each phrase change. Words use a per-word "rise + fade" animator (Y offset about +1 line, opacity about 40 → 100 %, ease-out).

### L7 · Shot C captions (two lines, tracked)

| # | frames | line 1 (large) | line 2 (small) | accent (cyan) |
|---|---|---|---|---|
| 1 | f522 → f577 | `یعنی یک ماه` | `برو باهاش کار کن` | `یک ماه` |
| 2 | f578 → f616 | `هر عیب و ایرادی` | `داشت` + long kashida bar | none |
| 3 | f617 → f663 | `بیا یک دونه دیگشو` | `بهت میدم` + kashida bar | `یک دونه دیگشو` |

- **Position:** about y 47–56 % (line 1 ≈ 47–52 %, line 2 ≈ 52–56 %). x moves between ≈ 26–61 % (f545), 33–77 % (f582) and 43–79 % (f650). The block **follows the speaker's chest** as they move (f527 → f560 → f612 → f616).
- **Look:** white, ultra-heavy Persian display with a **hard dark drop shadow offset down-right** (about 3–4 px at 720p). The accent words are light cyan-blue. Line 2 is about 60 % the size of line 1, and its kashida stroke is extended into a long white bar (an underline).
- **Motion (proven):** **hard swaps**. A full phrase appears on a single frame (f577 → f578 and f616 → f617). No in or out animation.
- **Sync:** phrase 2 at f578 against "هر" at 19.28 s (frame-accurate). Phrase 3 at f617 against "بیا" at 20.50 s (+2 frames).
- **Layer:** in front of the body.
- **Reconstruction:** position-only tracking (null parented to a chest track point). No scale tracking.

### L8 · Calendar graphic (shot C)

- **Content:** a tear-off desk calendar with a maroon header, two binder rings, and a white page reading `MARCH` over a date. The date reads `27` at f650–f660, but the first digit is partly hidden. Low confidence on the first digit.
- **First visible:** **f557** (rises in from the lower edge of its area). **Pages flip** from f559 to about f590 (white pages curl over at f564–f588). Then it holds until F5 (f661).
- **Position:** f582 x ≈ 70–100 %, y ≈ 25–47 %. f650 x ≈ 51–91 %, y ≈ 31–56 %. It moves with the camera pull-back.
- **Layer (proven):** **behind the speaker's head and shoulder** and **behind the raised hand** (f557–561).
- **Sync:** it appears during "برو باهاش کار کن" (about 18.6 s), illustrating "یک ماه".

### L9 · Storefront type, cyan ("آدرس مجموعه")

- **First visible:** about f668. It **writes on right → left**, letter by letter (f676 `آدرس م`), and is complete by about f690.
- **Position:** f700 x 53–96 %, y 27–35 % (**baseline tilted up to the right**, following the façade's perspective). f762 x 32–98 %, y 26–32 %. f812 x 10–100 %, y 13–25 %. It grows about 2.5× and is cropped by the frame edges as the camera approaches.
- **Look:** light cyan face, deeper blue extrusion (3D) and a soft glow. Later it is **defocused to match the background's depth of field** (f800–f840).
- **Layer (proven):** in the scene, **behind the speaker's head** (f806–f840).
- **Sync:** "آدرس مجموعه" is spoken at 21.92–22.5 s. The type starts about 10 frames later.
- **Reconstruction:** 3D or planar camera-tracked text on the façade plane, with matched blur and a person matte.

### L10 · Storefront type, green ("لیست موجودی / آیفون ها")

- **First visible:** f702. Complete about f720–744. Holds to the end.
- **Position:** f744 x 12.5–46 %, y 36.6–44 %. f812 x 0–32 %, y 27–42 % (exits off the left edge as the camera moves in).
- **Look:** two lines of neon lime-green type with a glow and a darker green extrusion. It sits on the glass and façade below L9.
- **Sync:** "لیست موجودی…" is spoken at 23.20 s. The type starts at 23.40 s (+6 frames).
- **Layer:** never overlaps the speaker, so its order relative to the matte is not proven.

### L11 · CTA ("عدد 1 رو کامنت کن" / "Comment the number 1")

- **First visible:** **f786** (26.20 s). Complete by about f806–812. It holds to the last frame (f840) with no exit.
- **Position:** Persian line x ≈ 23–78 %, **y ≈ 65.5–69.5 %**. English line x ≈ 27–74 %, **y ≈ 70–72.5 %**. Centred, at hand level below the chest.
- **Look:** the Persian line is white ultra-heavy display with grey bevel or gradient shading (a 3D look). The digit `1` is a **blue slanted bar-like glyph**. The English line is a rounded bold Latin with a cyan → blue gradient and wide tracking.
- **Motion (proven):** each glyph arrives with a **3D tumble** (rotated or skewed, then flattening), staggered. The build starts from the **end of each sentence**: the Persian line from the left (`کن` first, `عدد` last) and the English line from the right (`1` first, `Comment` last).
- **Layer (proven):** **behind the hands**. Fingers overlap the letters at f793–f799.
- **Sync:** the CTA starts about 13 frames **before** "عدد یک…" is spoken (26.64 s) and is complete as the phrase ends (27.16 s).

---

## 5. Layer stack as observed (top → bottom)

1. Flash (exposure ramp at the cuts)
2. Chrome capsule (shot B) and shot C captions: **above** the person
3. Script line (L4): above the jacket (possibly under the hand/phone)
4. **Person matte** (the speaker, including their hands, arm and phone)
5. Blue numerals, white "…میلیونه" line, red numerals with glow, headline (B), calendar (C), storefront type (D), CTA (D): **behind** the person
6. Footage (scaled by the punch-ins in A1/A2)

---

## 6. Weak points (to avoid or fix in our version)

- The numerals span x 13–87 %. On 1080 × 1920 that is 140–940 px, which crosses the right-hand safe bound (900 px) used by the Shorts/Reels buttons.
- The red numerals behind the neck lose their middle digits for the whole hold. They are readable only because the viewer has just heard the number.
- The headline's see-through letters (jacket logo visible) reduce contrast.
- Four type looks (heavy digits, white sans, calligraphic script, chrome-capsule sans) plus a separate Latin face is more than two families.
- The colours (cyan, red, neon green) conflict with this user's standing white + yellow rule (see the playbook).
- The CTA builds before it is spoken, and the first capsule word appears before its pill does. These are small sync inconsistencies.
