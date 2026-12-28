# Reference 22: "Mahsa media", warm sticker-style Persian talking head: full style breakdown

> **This is an independent editing style.** It has nothing to do with the Joseph editing style.
> Do not mix in Joseph rules, colours, presets or layouts, and do not mix this style into Joseph edits.

- **Source file:** `22-mahsa-media-warm-sticker-persian-talking-head.mp4` (52.66 s, 720×1280, 30 fps, AAC stereo 44.1 kHz)
- **Edited part only:** the source is a portfolio "RAW vs FINAL RESULT" showcase. A blurred black-and-white
  "RAW" card sits behind on the left, the "FINAL RESULT" card sits in front, and a `Mahsa.media_` watermark
  sits under them on a grey-lavender backdrop. **Only the FINAL RESULT card was analysed.** It was cropped out
  as `22-…edited-card-crop.mp4` (476×830 px, which is the 720×1280 source cropped at x 195, y 200).
  The showcase wrapper (cards, labels, watermark, backdrop) is **not** part of the style.
- **Method:** contact sheets at 1, 4, 10 and 15 fps over the whole card; full-resolution stills of every text
  moment; frame-difference and scene-detection passes to find every cut; Whisper word timings (Persian,
  checked against the on-screen text); a spectrogram and band-energy pass to find sound effects.
- **Legend:** **[O]** = directly observed in the frames or audio. **[I]** = my technical interpretation of how
  it was made (tool or technique). When an interpretation is uncertain, it says so.
- Positions are given as **% of the frame** (0 % = left or top), so they carry over to a 1080×1920 delivery.
  Durations are in seconds (s) or frames (f, at 30 fps).

---

## 0. The script (reconstructed from the audio and the on-screen text)

| time | spoken (Persian) | on-screen treatment |
|---|---|---|
| 0.0–1.4 | و این پست خیلی دلیه | Hook headline, kinetic stack |
| 1.4–3.6 | راجع به یکی از خطرناک‌ترین باورهاست | "DANGER" sticker + orange grade |
| 3.6–4.9 | تو آموزش‌های موفقیته | Kinetic stack (white + orange) |
| 5.0–7.4 | ارزش تو به عنوان یک انسان | Standard subtitle |
| 7.4–9.9 | وابسته به کسب دستاوردهای بزرگه!! | Red blurred "danger" scene + headline |
| 9.9–11.6 | واقعاً اینطور نیست!!! | Kinetic stack (cream + red + white) |
| 11.6–21.6 | وقتی بچه بودی… تا زمانی که برسی به یه سنی که بتونی اولین دستاوردتو کسب بکنی، یعنی زندگیت تا اون موقع کاملاً بی‌ارزش بوده و تو آدم بی‌ارزشی بودی؟! | Standard subtitles only (a "breathing" section) |
| 21.6–23.7 | قطعاً رسیدن به یک دستاورد | Standard subtitle |
| 23.8–29.2 | بها میخواد، زمان میخواد، مهارت میخواد، حتی شکست میخواد | Three red diamond stickers + torn-paper strip |
| 29.5–35.6 | پس اینکه تو فقط به واسطه دستاوردهات تعریف میشی؟! بسیار اشتباهه | Subtitles; the last one in red |
| 35.8–39.4 | در تو حس بد ایجاد میکنه، کلاً مانع موفقیته | Subtitles + slow push-in; the last one in gold |
| 39.5–46.7 | تو اول ارزشمندی، بعد مهارت کسب میکنی، در امتدادش میتونی به دستاورد هم برسی | Full-screen 3D B-roll (the voice continues as voice-over) |
| 46.7–52.6 | اگه بیشتر میخوای… «من ارزشمندم» رو کامنت کن… | CTA headline on a close-up |

---

## 1. Overall visual identity and editing philosophy

- **[O]** A single talking head (a man at a garden table, navy T-shirt, notebook in front of him, foliage and red
  posts behind) carries the whole video. The only full-screen B-roll is one 7-second 3D sequence near the end.
- **[O]** Visual variety comes from **five "designed moments"** spread across the video (0–5 s, 7.4–11.6 s,
  23.8–29.2 s, 39.5–46.7 s, 49–52.6 s). Between them are long calm stretches that only have small subtitles.
  The longest calm stretch, 11.6–21.6 s, has no graphics at all.
- **[O]** The look is warm and "editorial": a warm natural grade, a cream/beige fade at the bottom of the frame,
  and accents in orange, coral red and cream. Typography is heavy Persian display type with stretched **kashida**
  strokes (ـــ) used as a graphic line.
- **[O]** Nearly every camera or framing change is **hidden inside a stylised transition** (light leak, glitch,
  glow flash, fog, blur-to-white, chromatic split). Plain hard cuts barely appear. The frame-difference pass
  found no visible jump cut between transitions; one pause was removed with a morph cut (see §5).
- **[I]** The philosophy: *calm baseline, loud punctuation.* Each emotional beat of the script (danger, a false
  belief, the counter-argument, the list of costs, the positive reframe, the CTA) gets its own art-directed
  moment, and the explanation in between is left almost bare so the punctuation lands.
- **[O]** Each designed moment uses a **different graphic language**: a sparkle sticker, a red monochrome
  blur, kinetic stacks, glossy diamond stickers, torn paper, a 3D render. They are tied together by the warm
  palette and the same Persian display font, not by repeating one motif.

## 2. Typography and colour system

### 2.1 Fonts
- **[O] Display/headline:** a heavy geometric Persian sans with very low contrast, rounded terminals and long
  kashida extensions (پسـت, وابـسـتـه, اینطـور, ارزشـمندم). Used at 3 weights in one stack: **Black/Heavy** for
  keywords, **Regular** for connector words, and an **oversized Light weight** for the pronoun «تو».
  **[I]** It looks like Morabba, Peyda Black or Kalameh Black. The exact family cannot be confirmed from video.
- **[O] Subtitle:** a clean Persian UI sans (regular to medium weight), small, with no outline.
  **[I]** IRANYekan, Vazirmatn or Dana class.
- **[O] Latin accent:** «DANGER» in a bold **italic** condensed sans, all caps, orange.
- **[O] 3D scene text:** the same heavy Persian sans, rendered as off-white embossed or extruded letters with
  a soft cast shadow.

### 2.2 Colours (sampled or eyeballed from compressed video, so treat them as ≈)
| role | colour | where |
|---|---|---|
| Primary accent: orange | ≈ `#F07A3C` → `#F5A35E` (vertical gradient, darker at the bottom) | «خیلی دلیه», «موفقیته» |
| "Danger" orange (saturated) | ≈ `#F97C17` | «DANGER», the sparkle star |
| Coral/red accent | ≈ `#E0553F` (text) / `#CE5443` (diamond body) | «اینطور», «من ارزشمندم», diamond stickers |
| Deep alarm red | ≈ `#A41812` overlay, `#B8322A` text | the red monochrome scene, the «بسیار اشتباهه» subtitle |
| Cream / beige | ≈ `#DCC7AE` text, `#FFCEB1` paper tag | «واقعاً», the DANGER tag, the bottom fade, the 3D scene |
| Gold | ≈ `#D4A75A` | the «کلاً مانع موفقیته» subtitle, the 3D star and ribbon edges |
| Rust / torn paper | ≈ `#935229` | the «حتی شکست» strip |
| White | `#FFFFFF` at about 90 % | connector words, subtitles |
| Subtitle box | black at about 45–55 % opacity, soft feathered ends | every standard subtitle |

- **[O] Colour logic:** orange means attention or hook. Coral/red means contradiction or the key claim
  («اینطور نیست», the diamonds, the CTA). Deep red means a negative emotion (the belief that is "dangerous" or
  "wrong"). Gold means a mild warning or value. Cream is the brand-neutral base.
- **[O] Bottom gradient:** a cream/beige vertical fade covers the bottom ≈ 22 % of the frame (from ≈ 78 % to
  100 %, transparent to about 85 % opaque) for 0–46.7 s. On the final close-up (46.8 s onward) it changes to a
  **dark navy/black** fade. That change shows the gradient belongs to the edit, not to the showcase card.
  **[I]** It is a gradient solid layer, set to Normal or Screen blending, colour-matched to the shot.

### 2.3 Layout of text
- **[O]** Headline stacks sit **on the chest** at x ≈ 15–85 %, y ≈ 55–75 %, overlapping the T-shirt, and never
  cover the face. They are right-aligned as an RTL block, and lines **overlap vertically** (leading ≈ 0.7–0.8):
  the second line tucks under the first line's descenders, and kashida strokes interlock with the line above.
- **[O]** Standard subtitles are a single line, centred, at y ≈ 70 % (chest), cap height ≈ 2 % of the frame
  height (≈ 40–44 px at 1080×1920).
- **[O]** Sticker graphics live in the **top third** (y ≈ 5–35 %), above or beside the head, so they never fight
  the face.

## 3. Text animation techniques

### 3.1 Standard subtitle ("box first, words fill in")
**[O]** At 15.85–16.6 s and 33.2–35.1 s:
1. The previous line's words fade out in ≈ 2–3 f. **The dark box stays on screen.**
2. The box resizes to the new line's width (or is already that width), at about 50 % black with feathered ends.
3. Words appear **one at a time, right to left, synced to speech**. Each word goes from 0 to 100 % opacity in
   ≈ 3–4 f with a slight blur-to-sharp.
4. The line holds until the next phrase, then the cycle repeats. Lines are 2–5 words, split by meaning.

**Emphasis variants (same box, same animation):**
- **[O]** A key negative phrase in **deep red** text («بسیار اشتباهه», 34.4–35.6 s). It fades in as a whole
  with blur over ≈ 0.25 s instead of word by word.
- **[O]** A key consequence in **gold** text («کلاً مانع موفقیته», 38.4–39.4 s).
- **[O]** Kashida used as an accent inside a subtitle («تعـریف میشی؟!»).

### 3.2 Kinetic headline stack (the hook, «واقعاً اینطور نیست», the CTA)
**[O]** From 0.0–1.45 s («و این پسـت / خیلی دلیه»):
- 0.10 s: the small connector «و این» fades in (white, regular weight, ≈ 4 f).
- 0.20–0.50 s: «پسـت» appears (white, heavy). Its **kashida stroke draws itself leftwards** like a line
  growing from the letter, ≈ 9 f, ease-out.
- 0.40–0.80 s: «خیلی دلیه» rises in from slightly below with blur, sitting on a **dark translucent strip**
  (≈ 40 % black). Its fill changes colour while it settles: dark red-brown → red → orange gradient over ≈ 10 f.
  **[I]** This is either an animated gradient-fill colour or a glow fading in.
- Hold ≈ 0.5 s. 1.30–1.45 s: everything fades out (≈ 4–5 f) while the orange grade starts (see §4.2).

**[O]** From 10.3–11.6 s («واقعاً / اینطـور / نیست!!!»):
- 10.30 s: «واقعاً» in **cream**, heavy, fade + slight scale-down (≈ 105 → 100 %, ≈ 4 f).
- 10.40 s: «اینطـور» in **coral red**, heavy, enters overlapping the left of «واقعاً». Its kashida underline
  draws right to left (≈ 6 f).
- 10.60 s: «نیست!!!» in white, regular weight, smaller, tucked under.
- 11.50–11.60 s: the whole block fades out in ≈ 3 f and the subtitle box takes over.

**[O]** From 49.2–52.6 s (the CTA, «مَن / ارزشـمندم / کامنت کنید»):
- 49.20 s: «مَن» (coral, with a visible fatha diacritic) fades in on the word «من».
- 49.45 s: «ارزشـمندم» (coral, heavy, the largest text in the video at ≈ 60 % of the frame width) with a kashida.
- 49.70 s: «کامنت کنید» (white, regular weight) below.
- It holds to the end, with no exit animation and no end card.

### 3.3 Glitch / scramble text («تو آموزش‌های موفقیته», 3.7–4.5 s)
- **[O]** 3.70 s: an oversized **light-weight «تو»** appears first. «آموزش» builds letter by letter.
- **[O]** 4.16–4.36 s: the letters of «آموزش های» **jump and offset randomly** for ≈ 6 f (pieces displaced
  horizontally and vertically, partly duplicated), then snap into place.
- **[O]** 4.30–4.45 s: «موفقیته» types on in **orange heavy**, starting from the right.
- **[I]** This is a "text glitch / random character offset" text animator (After Effects: Range Selector with
  Wiggly position and Character Offset), or a preset from a glitch-text pack.

### 3.4 Headline with defocused background («وابـسـتـه», 7.5–9.9 s)
- **[O]** 7.55–7.70 s: «وابـسـتـه» (bright red, heavy, stretched kashidas) reveals **left to right with a smear
  or blur**, about 5 f.
- **[O]** 8.30–9.25 s: the line under it, «به کسب دستاوردهای بزرگه!!», builds **word by word** in white with a
  soft dark drop shadow and **no box**, synced to speech.

### 3.5 Torn-paper label («حتی شکسـت», 27.75–29.2 s)
- **[O]** 27.75–27.95 s: a rust-brown **torn-paper strip** with ragged edges wipes in from right to left
  (≈ 6 f), behind the text, at y ≈ 25–30 %.
- **[O]** 28.0 s: «حتی» (dark, regular weight) appears. 28.1–28.7 s: «شکست» appears and its **kashida extends
  leftwards** into a long black line (≈ 40 % of the frame width) over ≈ 18 f, first as dots and an ellipsis,
  then as a solid stroke.
- **[I]** This is a stroke "write-on" (a trim path, or a masked line reveal). The line growing **visualises the
  "long road" of failure**.

## 4. Motion graphics and visual effects

### 4.1 «DANGER» sparkle sticker (1.5–4.7 s)
- **[O] Build:** a large orange **4-point sparkle star** with thin glowing outline rays (rays reach ≈ 60 % of the
  frame width) + «DANGER» (orange, italic, all caps) + a cream rounded **paper tag** with «خطرناک‌ترین» in small
  dark type + «بـاورها» in large cream heavy type with a dark shadow, stretched by kashida. The whole sticker is
  tilted ≈ −10 to −15°.
- **[O] Entrance (1.50–2.30 s):** first an orange glow and blurred star rays **burst in from the top-left** while
  the whole frame turns orange (1.50–1.95 s). At 2.00 s «DANGER» **slides in from the top-left corner** with
  rotation that settles (≈ −25° → −12°) over ≈ 6 f. The tag pops in at 2.15–2.25 s and «باورها» types in at
  2.5–2.75 s, timed to the word «باورها».
- **[O] Hold:** the sticker **drifts slowly left** (≈ 10 % of the frame width over 1.5 s) and the star rays
  twinkle.
- **[O] Exit (4.30–4.70 s):** it slides off the **left edge** and speeds up as it goes, while the orange grade
  fades back to normal.
- **[I]** The parts were made in After Effects (or as a sticker PNG/MOV), with position, rotation and scale
  keyframes, ease-out in and ease-in out, plus a slow linear drift during the hold.

### 4.2 Orange "danger" grade (1.45–4.7 s)
- **[O]** The whole frame shifts to an orange/amber tint. The highlights and foliage turn orange-red, and the
  tint is strongest at the top-left (where the star is) and weakest at the bottom-right. It ramps in over ≈ 0.4 s
  and out over ≈ 0.4 s.
- **[I]** An orange gradient solid in Overlay or Soft Light blending with an animated opacity, or an animated
  LUT or tint.

### 4.3 Red monochrome blur scene (7.5–9.95 s)
- **[O]** 7.50–8.30 s: **Gaussian blur ramps up** on the footage (0 → strong) and a **slow push-in** starts
  (≈ 100 → 108 % by 9.8 s).
- **[O]** 8.05–8.60 s: a **red tint sweeps down from the top** like a gradient wipe until the frame is a red
  monochrome (≈ `#A41812`), with a faint **scan-line / halftone texture**.
- **[O]** The headline (§3.4) stays sharp on top: sharp text over a blurred background.
- **[I]** Fast Box Blur or Gaussian Blur keyframes + Tint or Fill red in Multiply or Color blending, revealed
  with a Linear Wipe or gradient matte + a scan-line overlay at low opacity.

### 4.4 Red diamond stickers («بها / زمان / مهارت», 23.75–29.2 s)
- **[O] Shape:** a glossy red **4-point concave star / "diamond suit"** with a light-to-dark red gradient, a
  white bevel highlight on the upper-left edges and a soft shadow. Each one is ≈ 20 % of the frame width and
  rotated differently (±10–20°).
- **[O] Word inside:** white heavy Persian text with a **thick black outline** and a drop shadow, partly larger
  than the shape.
- **[O] Sequence:** sticker 1 slides in from the **right edge** at 23.80–24.20 s and its word «بها» pops in at
  ≈ 24.30 s (spoken at 23.84 s). Sticker 2 **drops in from the top edge** with a spin at 24.60–25.00 s and
  slides into the middle slot; «زمان» pops in at ≈ 25.30 s (spoken at 25.02 s). Sticker 3 enters from the
  top-left at 26.25–26.60 s; «مهارت» pops in at ≈ 27.20 s (spoken at 26.50 s).
- **[O]** The final arrangement is a row across the top, read **right to left** (بها | زمان | مهارت), at
  y ≈ 8–18 %. All three stay on screen until the fog transition at 29.2 s.
- **[O]** Words pop in **≈ 0.3–0.7 s after they are spoken**. The shape arrives early and the word confirms it.

### 4.5 3D B-roll sequence (39.75–46.75 s), the only full-screen insert
- **[O] Set:** a cream/beige seamless studio, soft daylight with window-light shadows across the back wall,
  stone-white round podiums, and a **gold-edged ribbon path** that winds upwards in an S-curve.
- **[O] Beat 1, «ارزشمندی» (39.9–42.0 s):** a two-step podium. A **sprout grows** (40.0–41.0 s) next to a glass
  sphere. The 3D text «ارزشمندی» fades in at 40.2 s, on the spoken word.
- **[O] Camera move 1 (42.0–42.9 s):** the camera **cranes up and pans along the ribbon**. The first podium slides
  out at the bottom-left and «ارزشمندی» blurs and fades out (42.0–42.25 s).
- **[O] Beat 2, «مهارت» (42.6–44.0 s):** a podium with a **stack of books**. «مهارت» fades in above it.
- **[O] Camera move 2 (44.0–45.4 s):** the camera rises along the S-ribbon to the top.
- **[O] Beat 3, «دستاورد» (45.5–46.5 s):** a top podium with a banner. «دستاورد» appears at 45.5 s, then a
  **gold 3D star rises and pops up** inside a gold laurel ring (45.7–46.1 s).
- **[O]** The narration continues over the scene and each keyword lands exactly as its text appears. The
  scene is a **literal staircase metaphor**: worth → skill → achievement.
- **[I]** It is a pre-rendered 3D animation (Cinema 4D or Blender with Redshift- or Octane-style soft
  lighting) or a generated video clip. The Persian words are probably composited afterwards as 3D-looking
  layers (bevel + drop shadow), keyed to the camera moves.

### 4.6 Zoom and punch-in
- **[O]** 7.5–9.8 s: a slow push-in during the red scene (≈ +8 %).
- **[O]** 27.55–27.90 s: a **fast zoom-in of ≈ 115 %** (≈ 10 f, ease-out) on «حتی شکست», with a warm/yellow
  grade boost on the background (28.0–28.6 s). It holds until the fog transition.
- **[O]** 37.30–38.40 s: a smooth **push-in of ≈ 110–112 %** (≈ 8 f in), held while he says «در تو حس بد ایجاد
  میکنه» with a gesture, and eased back (≈ 4 f) at 38.4 s just before «کلاً».
- **[O]** The framing also changes between segments by **re-cropping** behind transitions: medium (0–10 s),
  slightly wider (10–21.6 s, the stone pillar is visible), medium (22–29 s), wider (29.5–39.5 s), and a
  **tight close-up** (46.8–52.6 s).
- **[I]** All of these are digital scales of one high-resolution take. There is no second camera.

## 5. Transitions and cutting techniques

| # | time | type | how it looks | duration | what it hides |
|---|---|---|---|---|---|
| T1 | 1.45–1.95 | **Grade wash** | the hook text fades out while the orange tint floods in from the top-left | ≈ 15 f | changes the scene's mood, not the shot |
| T2 | 4.00–4.20 | **Morph cut** | **[O]** the mouth and face warp and stretch for ≈ 5 f. **[I]** These are morph-cut artefacts from removing a pause | ≈ 6 f | a jump cut |
| T3 | 5.03–5.27 | **Light-leak flash** | dark red/orange tint (5.03 s) → white-yellow burn (5.10 s) → warm orange (5.17 s) → clean (5.30 s) | ≈ 8 f | a cut to the next take |
| T4 | 9.80–10.07 | **Doodle + glitch** | a white hand-drawn **zigzag scribble** flashes top-left (9.83 s, 1–2 f) → an orange **halftone/line burst** top-right (9.90 s) → 2–3 f of a **cyan/blue inverted frame with horizontal scan lines and coloured pen strokes** (9.97–10.03 s) → hard in on a wider shot | ≈ 8 f | a cut from the red blur scene to a clean wide shot |
| T5 | 21.53–22.15 | **Glow bloom + defocus pull** | a white radial glow blooms out of the face/chest (21.53–21.70 s) to a full white frame (21.70 s); the next shot comes in **blurred and scaled ≈ 120 %** and settles to sharp at 100 % (21.76–22.15 s) | ≈ 18 f | a cut and reframe |
| T6 | 29.20–29.53 | **Fog/smoke dissolve** | white haze rises from the bottom and the edges, the stickers dissolve into it, and the wider shot clears out of the fog | ≈ 10 f | a cut and reframe |
| T7 | 39.45–40.00 | **Blur → overexposed white → 3D** | heavy blur on the speaker (39.5–39.6 s), a cross-dissolve to a blown-out white frame, and the 3D scene "exposes down" (39.75–40.0 s) | ≈ 16 f | entering the B-roll |
| T8 | 46.50–47.00 | **Chromatic split + liquid warp** | RGB channels split on the 3D scene (46.5–46.66 s), a liquid/displacement warp (46.73 s), a cut to a close-up that still has the RGB split and blur, and they decay to clean over ≈ 7 f | ≈ 15 f | leaving the B-roll |

- **[O]** Every transition is **short (6–18 f)**, and **each one is different**. No transition type repeats.
- **[O]** Transitions sit **at sentence boundaries**, usually on the first syllable of the next sentence
  (T4 lands just before «واقعاً», T5 on «قطعاً», T6 on «پس», T8 on «اگه»).
- **[O]** The **brightness direction alternates**: flash to white (T3, T5, T6, T7) vs. dark or saturated (T4, T8).

## 6. Sound design

- **[O] Voice:** dominant and clean, at a median of ≈ −20 dBFS RMS and peaks of ≈ −10 dBFS. Pauses are
  removed, so the speech is continuous.
- **[O] Music bed (likely):** the noise floor never drops below ≈ −32 to −38 dBFS, even between words, and the
  spectrogram shows **sustained tonal lines** under the voice for most of the video (clearly at 21–23 s and
  48–50 s). **[I]** A soft, low-level music bed sits ≈ 15–20 dB under the voice. Its genre can't be identified
  from the mix, and no obvious beat pulse is visible, so the edits are **not** cut on a beat grid.
- **[O] Impacts (high confidence):**
  - **9.80–10.05 s:** the strongest event in the file. A **sub-bass boom** (+32 dB above the 20–70 Hz median)
    with a sharp broadband **click/crackle** at 9.80 s. It lands exactly on the doodle/glitch transition T4.
  - **27.75–27.95 s:** a second **sub-bass hit** (+26 dB) on the punch-in and torn-paper strip «حتی شکست»,
    followed at ≈ 28.2 s by a short **high-frequency noise burst**. **[I]** That burst is a paper rip or scratch
    for the torn strip.
- **[O] Medium-confidence accents** (broadband high-frequency streaks that are not speech sibilants):
  - ≈ 1.9 s: a whoosh/swish on the DANGER sticker entrance.
  - ≈ 4.95–5.05 s: a whoosh/flash on the light-leak transition T3.
  - ≈ 40.5 s: a soft low swell when the 3D scene opens.
  - ≈ 44.4–46.4 s: a high shimmer on the camera rise and the star pop.
- **[O]** No risers before transitions could be identified, and there are no audible pops for each subtitle word.
  The subtitles are silent.
- **[I] The SFX rule:** only the **two biggest structural beats** get heavy impacts (the "it's not like that!"
  reversal and the "even failure" climax of the list). Other graphics get at most a light whoosh. The sound
  design is sparse on purpose.

## 7. Editing rhythm and storytelling

- **[O] Density map:**
  - 0–5 s: dense, with 4 graphic events in 5 s (the hook).
  - 5–7.4 s: calm.
  - 7.4–11.6 s: dense (the problem, then the reversal).
  - 11.6–21.6 s: **10 s with subtitles only**.
  - 21.6–23.7 s: calm.
  - 23.8–29.2 s: dense (the list).
  - 29.5–37.3 s: calm, with only a red subtitle.
  - 37.3–39.4 s: a push-in and a gold subtitle.
  - 39.5–46.7 s: full B-roll (the solution).
  - 46.8–49 s: calm.
  - 49–52.6 s: the CTA headline.
- **[O]** A designed moment starts on average every **≈ 9–10 s**. Small changes (a subtitle line, a zoom) happen
  every ≈ 1.5–2.5 s.
- **[O] Story mapping:** hook → **danger** (orange) → the false belief shown as **pain** (red blur) →
  **reversal** (sharp, clean, wider shot, cream/red stack) → a story/argument told **quietly** → the cost list
  **visualised one item at a time** (stickers) → the negative effect (red/gold subtitles and a push-in) → the
  **solution as a metaphor** (3D staircase) → a **close, intimate CTA**.
- **[O] Emphasis hierarchy:** (1) colour change of the whole frame, (2) a sticker or graphic object,
  (3) a kinetic headline, (4) a coloured subtitle, (5) a plain subtitle.
- **[O] Contrast tricks:** a blurred red world vs. a sharp clean world. Heavy keyword vs. light pronoun.
  A long subtitle-only stretch vs. dense graphic bursts. A wide shot for an argument vs. a close-up for the
  personal ask.
- **[O] Timing to speech:** headline and subtitle words appear on, or up to 0.3 s after, the spoken word.
  Sticker shapes arrive **0.4 s before** their word and the word confirms it inside. The 3D keywords land on the
  spoken keyword to within about 1–3 f.

## 8. Chronological timeline (FINAL RESULT card only)

| time (s) | on screen | animation / effect | sound |
|---|---|---|---|
| 0.00–0.10 | Medium shot, garden; cream bottom fade | — (clean first frame) | voice starts |
| 0.10–0.80 | «و این / پسـت / خیلی دلیه» right-aligned on the chest | connector fades in; kashida line draws; orange line rises with blur and its colour shifts on a dark strip | — |
| 0.80–1.30 | hold | — | — |
| 1.30–1.95 | text fades out; the frame floods orange from the top-left; blurred star rays | grade wash (T1) | whoosh? ≈ 1.9 |
| 2.00–2.75 | DANGER sparkle sticker builds top-left | slide + rotation settle; tag pop; «باورها» types on | — |
| 2.75–4.30 | sticker drifts left; «تو» (light) and «آموزش» build | slow linear drift; letter build | — |
| 4.00–4.20 | face warps for a few frames | morph cut (T2) | — |
| 4.16–4.45 | «آموزش های» glitches into place; «موفقیته» orange types on | random character offset; typewriter | — |
| 4.30–4.70 | sticker exits the left edge; grade back to normal | ease-in slide-out | — |
| 4.70–5.00 | hold of «تو آموزش‌های موفقیته» | — | — |
| 5.03–5.30 | red-orange tint → white burn → warm | light-leak flash (T3), hidden cut | whoosh? ≈ 5.0 |
| 5.30–7.45 | subtitle «ارزش تو به عنوان یک انسان» | box, then word-by-word fill | — |
| 7.50–8.30 | «وابـسـتـه» red heavy; footage blurs and pushes in | blur-smear text reveal; blur ramp; push-in | — |
| 8.05–8.60 | red sweeps down the frame → red monochrome + scan lines | gradient wipe of the tint | — |
| 8.30–9.25 | «به کسب دستاوردهای بزرگه!!» word by word, white with a shadow | word reveal | — |
| 9.80–10.07 | scribble → halftone burst → blue inverted scan-line frame → cut | doodle/glitch transition (T4) | **sub-boom + click** |
| 10.07–10.30 | wider clean shot | — | — |
| 10.30–10.70 | «واقعاً» cream, «اینطـور» red with kashida, «نیست!!!» white | staggered fade/scale; line draw | — |
| 10.70–11.50 | hold | — | — |
| 11.50–11.60 | stack fades out | — | — |
| 11.60–21.50 | subtitles only: «وقتی بچه بودی …» → «و تو آدم بی‌ارزشی بودی؟!» | box + word fill, line after line | music bed |
| 21.53–22.15 | white glow blooms from the chest → white → blurred 120 % shot settles | glow bloom + defocus pull (T5) | — |
| 22.15–23.70 | subtitle «قطعاً رسیدن به یک دستاورد» | box + word fill | — |
| 23.80–24.30 | diamond 1 slides in from the right; «بها» pops inside | slide + rotation; pop | — |
| 24.60–25.30 | diamond 2 drops in from the top and spins to the middle; «زمان» | — | — |
| 26.25–27.20 | diamond 3 enters top-left; «مهارت» | — | — |
| 27.55–27.95 | fast zoom ≈ 115 %; background warms; torn-paper strip wipes in | punch-in; paper wipe | **sub-boom** |
| 28.00–28.70 | «حتی» then «شکست» with a kashida line growing leftwards | stroke write-on | paper rip? ≈ 28.2 |
| 28.70–29.20 | hold of everything | — | — |
| 29.20–29.53 | white fog swallows the frame and stickers; wider shot clears | fog dissolve (T6) | — |
| 29.53–33.20 | subtitle «توفقط به واسطه دستاوردهات» | box + word fill | — |
| 33.20–34.40 | «تعـریف میشی؟!» | box + word fill; kashida accent | — |
| 34.40–35.60 | «بسیار اشتباهه» in **deep red** | whole-line blur-in | — |
| 35.80–37.30 | «در تو حس بد ایجاد میکنه» | box + word fill | — |
| 37.30–38.40 | smooth push-in ≈ 110 % | scale ease-in/out | — |
| 38.40–39.40 | «کلاً مانع موفقیته» in **gold** | word fill | — |
| 39.45–40.00 | speaker blurs → blown-out white → 3D studio | T7 | — |
| 40.00–41.90 | sprout grows; «ارزشمندی» 3D text | growth anim; text fade | soft swell ≈ 40.5 |
| 42.00–42.90 | camera cranes up along the ribbon; first text fades | 3D camera move | — |
| 42.60–44.00 | books podium; «مهارت» | text fade | — |
| 44.00–45.40 | camera rises along the S-ribbon | 3D camera move | shimmer |
| 45.50–46.50 | «دستاورد» banner; gold star pops up in a laurel ring | pop-up | shimmer |
| 46.50–47.00 | RGB split → liquid warp → close-up with decaying RGB split | chromatic transition (T8) | hit? ≈ 46.96 |
| 47.00–49.20 | tight close-up, **dark** bottom fade, no text | — | — |
| 49.20–49.80 | «مَن» → «ارزشـمندم» (coral) → «کامنت کنید» (white) | staggered fade/scale; kashida | — |
| 49.80–52.66 | hold to the end; no outro | — | voice ends ≈ 52.1 |

## 9. Reusable rules to reproduce this style

**Structure**
1. Use one talking-head take, re-cropped. Medium for the hook, wider for the argument, tight close-up for
   the CTA. Change the framing **only inside a transition**.
2. Plan **4–6 designed moments** for a 45–60 s reel, one for each script beat (hook/danger, false belief,
   reversal, list, solution, CTA). Leave at least one **8–10 s stretch with only subtitles**.
3. Give **each designed moment its own graphic language** (a sticker, a colour-world shift, kinetic type,
   a 3D insert). Never repeat the same transition type in one video.
4. Use one full-screen B-roll at most: a **metaphor** (a staircase, a path, growth) in a clean cream 3D studio,
   with its keywords landing on the voice-over words. Use about 7 s, at roughly 75–85 % of the runtime.
5. End on the CTA headline over a close-up, held to the last frame, with no outro card.

**Typography**
6. Headlines use one heavy Persian display sans in three weights: **Heavy** for the keyword, **Regular** for
   connectors, and an **oversized Light** for a pronoun such as «تو».
7. Use **kashida as a graphic line**: stretch one word per headline and animate the stroke drawing out from the
   letter (6–18 f, ease-out). The longest line goes on the most emotional word.
8. Right-align stacks on the chest (y 55–75 %), with overlapping leading (0.7–0.8) and interlocking lines.
   Never cover the face.
9. Standard subtitles go in a **50 % black feathered box** at y ≈ 70 %, small (≈ 42 px at 1080 width), white.
   Show the box first, then words fill right to left on speech (3–4 f fades each); cut out the old words in
   2–3 f.
10. Emphasis subtitles keep the same box but change the **text colour**: deep red for "wrong/bad" and gold
    for "consequence/value". These fade in as a whole line with blur.

**Colour**
11. The palette is cream/beige as the base; orange for attention, coral red for claim/contradiction, deep
    red for negative emotion, gold for value, and white for neutral text. Do not use cool colours (blue
    appears only for 2–3 f in a glitch).
12. Warm natural grade. Add a cream gradient over the bottom ≈ 22 % (it turns dark on the close-up CTA
    shot).
13. A negative or dangerous idea **recolours the whole frame**: an orange wash for "danger", and a red
    monochrome with blur and a slow push-in for "pain". Return to a clean frame on the reversal.

**Graphics**
14. Stickers go in the **top third**. They enter from a frame edge with a rotation that settles (ease-out, 5–8 f),
    drift slowly while they hold, and leave through an edge (ease-in). For list items, one sticker per item,
    arranged right to left; the **shape arrives ≈ 0.4 s before the spoken word** and the word pops in on or
    just after it.
15. Glossy sticker objects have a gradient body, a white bevel highlight and a drop shadow. Words inside are
    white with a thick black outline.
16. Tactile accents include a torn-paper strip, a hand-drawn scribble, a halftone burst and a paper tag. Use
    them for 1–2 f flashes or as label backgrounds.

**Motion and transitions**
17. Transitions last 6–18 f at sentence starts. Choose from: light-leak flash, doodle + glitch (inverted
    scan-line frame), glow bloom + defocus pull (in at 120 % → 100 %), fog dissolve, blur → white → insert, and
    RGB split + liquid warp. Alternate bright and dark ones.
18. Zooms are sparse and purposeful: a slow push (+8 %) under the "pain" moment, a fast punch-in (≈ 115 %,
    10 f) on the climax word, and a soft push-in (≈ 110 %) on an emotional gesture, eased back before the
    next phrase.
19. Hide removed pauses with morph cuts. Accept brief warping rather than showing visible jump cuts.

**Sound**
20. Use a quiet music bed ≈ 15–20 dB under the voice, with no beat-driven cutting.
21. Use only **two heavy sub-bass impacts** per video: on the main reversal and on the climax of the list.
    Add a light whoosh on sticker entrances and flash transitions, and a texture sound (paper rip) on
    tactile graphics. Subtitles make no sound.

## 10. Weak points (avoid these when reproducing)
- The morph-cut warp at 4.0–4.2 s is visibly ugly (the mouth stretches) and lands on screen during the hook.
- The 3D text in the B-roll fades in late relative to the camera move («مهارت» appears ≈ 0.5 s after it is
  spoken).
- Sticker words in the diamond list pop in up to 0.7 s after they are spoken («مهارت»), which feels slightly
  behind.
- The 10 s subtitle-only stretch (11.6–21.6 s) is long for short-form. A single small accent there would help
  retention without breaking the calm.
- The glitch transition T4 briefly introduces cyan/blue, which is the only cool colour in an otherwise warm
  palette.
