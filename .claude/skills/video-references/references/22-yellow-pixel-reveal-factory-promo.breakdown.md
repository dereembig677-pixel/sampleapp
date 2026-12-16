# 22 - Yellow pixel-reveal factory promo: editing style breakdown

Source: `22-yellow-pixel-reveal-factory-promo.mp4` (13.04 s, 720×1280, 25 fps, AAC stereo).
**This is a standalone style.** It is not Joseph's style and must not be mixed with any other reference.

**Scope.** The file is an editor's "Before / After" showcase. A 3D hand holds a phone over a navy-to-violet
gradient, with a "Before" thumbnail at top-left and an "After / تدوین ریلز" title above. **Only the edited
video playing on the phone screen is analysed here.** On the 720×1280 canvas the screen covers roughly
x 258–600, y 348–1020. The mockup, the hand and the "Before" panel are ignored.

**What the evidence is.** I stepped through all 326 frames of the screen area at 25 fps, using sheets cut
every 2 frames and every frame. I also took high-resolution stills, a spectrogram and band-split onset
detection.

- Times are in seconds from the start of the file. One frame is 0.04 s.
- **[O]** means I saw it directly in the frames or measured it.
- **[I]** means my interpretation of how it was built. It is not confirmed.
- The screen is a small, compressed picture inside a mockup, so colours and fine text are approximate.

---

## 1. Overall visual identity and editing philosophy

- **[O]** This is a Persian business/product promo for a plastic-bag factory. The brand is "BARMAN" with
  "پلاست" ("Plast") above it. One presenter in a striped sweater talks to camera, standing in the
  factory or office.
- **[O]** One accent colour runs through the whole video: **saturated yellow**, measured at about
  `#F0D200` (RGB 239, 211, 0). It sits on white, black and the warm amber footage. The only exception
  is a small red "SALE" sticker.
- **[O]** The video uses one graphic per message. Every few seconds the frame shows exactly one
  keyword about a selling point:
  - فروش چکی: sale by cheque
  - ارسال رایگان: free shipping
  - IRAN: nationwide
  - صدور فاکتور رسمی: official invoice
  - مجموعه BARMAN پلاست: the company
  - محصولات + 3 product cards
  - فریزر: freezer bags

  The video is a list of USPs, and each USP gets its own short graphic moment.
- **[O]** Three signature devices:
  1. A **glowing yellow 8-bit pixel blob** that breaks up into pixels and leaves a word or image behind.
  2. **White flash cuts**, sometimes with a white silhouette of the subject.
  3. **Huge Latin words behind the subject** (subject masked in front), in extruded yellow 3D type.
- **[I]** The philosophy is "retail energy, premium finish". Effects are bright and fast (flashes, pixel
  bursts, glow), but the type is tidy, sits in one place (the chest) and uses one colour.

## 2. Typography and colour system

| Role | Observed look [O] | Position [O] | How it is built [I] |
|---|---|---|---|
| **Main keyword** (فروش, ارسال, صدور, مجموعه, محصولات, فریزر) | Heavy Persian display sans (Black or ExtraBold, geometric, wide). White with a vertical gradient from bright white at the top to light grey at the bottom, so it looks slightly metallic. Soft dark drop shadow or outer glow behind it. | Always on the presenter's **chest**, just below the chin. Centred, or slightly left of centre. Width about 45–60 % of the frame. | A font like Peyda Black, Kalameh Black or Morabba Black. Gradient Overlay white→#C8C8C8. Drop shadow black 50–70 %, large blur. Always **in front of** the subject. |
| **Kicker / qualifier** (رایگان, چکی) | Smaller Persian word in **yellow**, sometimes inside a small yellow pill with black text (چکی). Slight glow. | Above the main word, at its top-right, overlapping the main word's ascenders. | Rounded rectangle, radius about 50 % of its height. Yellow fill, black text. Or yellow text with a yellow outer glow. |
| **Sub-line bar** (به سراسر کشور, فاکتور رسمی, ۱۰۰ گرمی) | A thin **yellow rounded bar** with very small black text. It sits under the main word (ارسال), above it (صدور), or as a tiny tag at the top-right (فریزر). | Under or over the main word. Its width matches the word, or it is shorter. | Shape layer with rounded corners, about 4–5 % of the frame height. Text spaced wide. |
| **Secondary yellow line** (ساده و چسبی) | Medium-weight Persian text in yellow under the main word. | Directly below the main word. | |
| **Latin script accent** ("Products") | Handwritten yellow script with a glow, placed diagonally above محصولات. A white curved swoosh line wraps the left side of the word. | Upper right of the keyword. | A script font (Brush or Signature style) plus a hand-drawn stroke. |
| **Background giant word** (IRAN, BARMAN) | Ultra-condensed Latin caps (Bebas or Anton type). **Yellow with 3D extrusion or bevel**, inner shading and a yellow glow. About 70–90 % of the frame width, letters about 20 % of the frame height. | Upper third, **behind the presenter's head and shoulders**. The subject is matted in front of it. | Roto or AI subject mask on the footage. The text layer sits between the background plate and the subject. Bevel & Emboss or a 3D extrude, plus Glow. |
| **Small label above giant word** (پلاست) | Thin white Persian text with wide letter spacing. | Above the giant word, aligned to its right. | |
| **Product card** | Rounded rectangle with a yellow gradient fill, a white product cutout (plastic bag) and a dark circular number badge (1, 2, 3) on the top-left corner. A dark strip at the bottom holds a white Persian caption, e.g. نایلکس دسته دار. | A row of up to 3 cards on the stomach area under محصولات. Even gaps between them. | One precomp, duplicated, with the image and caption swapped. |
| **Sticker** | Small red "SALE" price tag turned 90°, with white text. | Left edge of فروش. | |

- **Colour palette [O]:**
  - Yellow `#F0D200`, the only accent.
  - White and light-grey gradient for the main text.
  - Black for text inside the yellow bars.
  - Red appears once, on the SALE sticker.
- **Grade [O]:** warm amber and yellow throughout. In the factory shots the highlights push toward yellow
  and cream. Blacks are lifted a little, and the sweater's white stripes glow warm.
  **[I]** The grade is pushed toward the accent colour, so the yellow graphics look native to the footage.
- **Hierarchy [O]:** each beat has one big white word, one small yellow qualifier and an optional small
  yellow bar. There are never two big words on screen at once.

## 3. Text animation techniques

| Technique | Where | Timing [O] | Build [I] |
|---|---|---|---|
| **Pixel-blob reveal**: a yellow 8-bit glowing shape breaks into pixels, and the text is already standing in its place | فروش (0.04–0.60), محصولات (5.72–6.24) | About 0.5 s (12–13 frames). The blob covers the word for 2–3 frames. It then breaks up and drifts **left**, from the right edge toward the left. The trailing pixels thin out to single squares and vanish. | A yellow pixel shape (a hand or thumbs-up icon) with a Mosaic or pixelate effect. Animate a pixel-dissolve or "pixel sort" left, and add Glow. The text sits underneath at 100 % from the first frame. |
| **Blur-fade up + typed kicker** | ارسال + رایگان (1.12–1.90) | The main word fades in through blur over about 5 frames (1.20–1.40). The yellow kicker رایگان is **typed letter by letter** over about 0.6 s (1.12 first glyph, 1.72 complete). | Opacity 0→100 with Gaussian blur 20→0, expo ease-out. A Typewriter preset on the kicker, one letter every 2–3 frames. |
| **Bar wipe + typed sub-line** | Yellow bar under ارسال (1.28–1.52), then به سراسر کشور (1.60–1.92) | The bar **grows from right to left**, the Persian reading direction, over about 6 frames. Its black text is then typed in about 8 frames. | Animate the rounded rectangle's width (Trim or Scale X) from the right anchor, then add a Typewriter. |
| **Low-opacity pre-roll, then bar slides up** | صدور (3.48–3.84) and فاکتور رسمی (3.96–4.16) | The word appears **dim grey and semi-transparent** for about 4 frames. The yellow bar appears **on top of** the word at about 40 % opacity, then **slides up** above it over about 5 frames while the word brightens to full white. The bar's text is typed in about 5 frames. | Position Y keyframe on the bar with an ease-out. The word's opacity goes 40→100 and its brightness rises. |
| **Cut-on text** | مجموعه (4.60) | Already fully visible on the first frame of the new shot, with no animation in. It fades out over about 4 frames (5.00–5.16) while BARMAN builds behind it. | Text starts exactly on the cut point. |
| **Letter-by-letter giant word build** | IRAN (2.76–3.00), BARMAN (4.72–5.24) | One letter every 2–3 frames (0.08–0.12 s), left to right. Each letter **rises or stretches up from the bottom** and fades in with glow, then settles. BARMAN takes about 0.5 s, IRAN about 0.25 s. | Per-character animator: Position Y +40 → 0, Scale Y 140 → 100 %, Opacity 0 → 100, offset 2–3 frames, expo ease-out. |
| **Typed small label** | پلاست over BARMAN (5.24–5.44) | About 5 frames. | Typewriter. |
| **Blur-fade in after image** | فریزر + ساده و چسبی (10.68–10.84) | About 4 frames, after the product image has landed. | |
| **Exit** | All words | Text never animates out on its own. It **disappears with the flash or cut** (0.92, 3.32, 9.84). The one exception is مجموعه, which fades out. | |

- **[O]** Most text is on screen at full strength within **0.2–0.5 s** of its trigger, then **holds
  still** until the next cut. There is no floating or drifting while it holds.
- **[O]** Emphasis comes from **contrast of size and colour**: a big white word, a small yellow qualifier
  and a yellow bar. It does not come from shake, pop or overshoot. No bounce was seen.

## 4. Motion graphics and visual effects

1. **Yellow pixel blob** [O]
   - A glowing, 8-bit, chunky-pixel yellow shape. It looks like a "like / thumbs-up" hand icon.
   - It appears with a bright bloom and breaks apart to the **left**.
   - Variant at 10.32–10.68: a yellow pixel block **enters from the right edge of the frame**. It is first a
     thin sliver, then a block, then it pulls left and turns into the product photo (a white freezer bag).
   - In all three uses it **marks where the next element will appear**, then turns into that element.
2. **Animated subject outline** [O]
   - A thin yellow stroke **traces part of the presenter's silhouette** and travels along it.
   - 0.08–0.28: from the lower right of the body. 0.40–0.64: around the head. 9.96–10.28: around the
     raised hand and arm. Each pass fades out in about 0.5 s.
   - **[I]** Built as a stroke on the subject mask with Trim Paths (start and end animated), plus a slight glow.
3. **Background yellow flood** [O]
   - 2.20–2.56: yellow rectangles grow **behind** the subject, starting on the right side. Within about
     9 frames the whole background is tinted yellow. The presenter stays untouched in front.
   - **[I]** Done with a subject matte, a yellow solid on Overlay or Screen behind the subject, and an
     animated pixel or rectangle mask.
4. **Map line draw** [O]
   - 2.60–2.76: a thin white outline of Iran's map **draws itself** behind the subject in about 4 frames,
     starting on the right.
   - The IRAN letters then rise in front of the map but behind the subject.
   - **[I]** Trim Paths 0→100 % on a map vector.
5. **Paper / invoice prop** [O]
   - 3.80–4.20: a white A4 sheet, tilted about 10°, comes in **out of focus**. It goes from a large blurry
     white shape to sharp in about 10 frames and settles **behind the head**. It then drifts and rotates a
     little through 4.56.
   - **[I]** A rack-focus style entrance: blur 40→0 and scale 120→100 %. It sits behind the subject matte.
6. **Product cards** [O]
   - Card 1 grows out of the pixel blob (5.96–6.16, about 5 frames, fade + scale).
   - Card 2 (7.52–7.76) and card 3 (9.16–9.36) **slide in from the right** while fading in and
     sharpening, then lock into the row. That takes about 5–6 frames each, with no overshoot.
   - Earlier cards stay where they are.
7. **Camera moves** (all digital) [O]
   - 1.56: a **punch-in** of about 115 % between two frames. It is a cut zoom, not animated.
   - 2.48: a **punch-out** back to the wide framing.
   - 4.60–5.68: a slow **zoom-out** on the factory wide shot, from about 115 % to 100 %, which shows the
     presenter's full body.
   - 3.36–4.56: a gentle push-in.
   - None of the moves shake.
8. **Glow / bloom** [O]: every yellow element glows. The white main words have a soft dark halo, not a glow.
9. **Depth layering** [O], from back to front:
   1. Background plate
   2. Yellow flood, map, giant word or paper
   3. **Subject**
   4. Main keyword and cards
   5. Pixel blob and flashes

## 5. Transitions and cutting techniques

| Time | Type [O] | Details |
|---|---|---|
| 0.00 | **Open on a white flash** | 0.00 is pure white (1 frame). At 0.04 a **white glowing silhouette of the subject** shows over a washed-out image. 0.08 is normal. At 0.12 the silhouette flashes again (a second flicker). Normal from 0.16. So the flash flickers twice, white then silhouette, over 4 frames. |
| 0.92 | **White flash jump cut** | 1 frame pure white, then 2 frames with about 50 % white over the new shot, back to normal at 1.04. It hides a jump cut within the same setup. فروش leaves with the flash. |
| 1.56 | **Punch-in cut** | A zoom jump to about 115 % on the same take, with no effect. |
| 2.48 | **Punch-out cut** | Back to the wide framing, starting the IRAN beat. |
| 3.32 | **Silhouette flash** | 1 frame: the subject as a **solid glowing white silhouette** over a pale background. Then a hard cut to a tighter take (3.36). |
| 4.60 | **Hard cut** | Straight cut to a new location (factory, green machinery, medium-wide), with the text already on. |
| 5.72 | **Hard cut** | Cut to the roll-machine shot. The pixel blob is on screen from the very first frame and hides the cut. |
| 9.84 | **White flash + frame-expand reveal** | 9.84 is pure white. At 9.88 the screen is grey with a **small letterbox strip** of the new shot, washed white. From 9.92 to 10.32 that **image rectangle expands** inside black surrounds until it fills the screen, about 10 frames, ease-out. It looks like the shot "unfolds" out of a card. |
| ~12.52 | Possible small jump cut | The head position jumps between 12.48 and 12.52. It could be natural movement, so this is **not confirmed**. |

- **[O]** The video has 6 distinct shots/takes in 13 s, so the **average shot is about 2.2 s**. A new graphic
  event lands every **0.6–1.6 s**.
- **[O]** White flashes are only used when the video jumps to a **new USP block**. Plain hard cuts are used for
  location changes, where the new graphic carries the cut.

## 6. Sound design

- **[O]** The audio is a **music bed** with a steady backbeat.
  - A broadband snare or clap hits every **1.62 s**: 0.84, 2.46, 4.08, 5.70, 7.34, 8.96, 10.58, 12.20.
    That is about 74 BPM with the snare on 2 and 4, which also reads as a 148 BPM half-time trap feel.
  - Kick or sub hits fall at 0.04, 1.46, 2.06, 3.28, 5.10, 5.32, 5.92, 6.52, 8.56, 9.78, 11.80 and 12.40.
- **[O]** No speech could be made out. Whisper gave only nonsense. The presenter's lips move, so
  **[I]** this showcase probably plays music only and the original voice-over was removed or ducked out.
  Because of that, I could not check whether the text lands on spoken words.
- **[O]** No separate whooshes, risers or clicks could be separated from the music. The flashes line up with
  low hits: 0.04 (start), 3.28 → 3.32 and 9.78 → 9.84.
- Graphic moments compared with the snare [O]:

  | Snare | What happens on screen |
  |---|---|
  | 0.84 | 0.92 flash (+2 frames) |
  | 2.46 | 2.48 punch-out + yellow flood |
  | 4.08 | Paper sharpens |
  | 5.70 | 5.72 cut + pixel blob |
  | 7.34 | Card 2 enters at 7.52 |
  | 8.96 | Card 3 at 9.16 |
  | 10.58 | Pixel block becomes the bag image |

  **[I]** Big events are **cut to the snare grid**: on it or up to 2–5 frames after it. The flashes sit on kicks.
- **[I]** For a version with voice-over, follow the same pattern: a short "pixel / glitch" tick under each
  pixel reveal, a soft impact or camera-flash sound on the white flashes, and a light whoosh under card slides.

## 7. Editing rhythm and storytelling approach

- **[O]** The structure is a **feature list**:
  1. Hook / USP 1: فروش چکی (0–0.9)
  2. USP 2: ارسال رایگان, then the IRAN reinforcement (0.9–3.3)
  3. USP 3: صدور فاکتور رسمی (3.3–4.6)
  4. Brand reveal: مجموعه BARMAN پلاست, with the scene moving to the factory (4.6–5.7)
  5. Product catalogue: 3 cards built one by one (5.7–9.8)
  6. Product detail: فریزر, ساده و چسبی (9.8–13)
- **[O]** Each block has **two stages**. First the keyword lands on the chest. Then a second, bigger layer
  adds context (IRAN behind, the paper behind, BARMAN behind, extra cards). Attention is renewed **inside**
  each block, not only at cuts.
- **[O]** Locations go from **office/shop (claims) to factory (proof)**. The brand name appears right at the
  moment of the location change.
- **[I]** To keep attention, the video alternates bright, busy frames (flash, pixel burst, yellow flood) with
  frames where the text just holds. Holds last 0.5–1.5 s. Nothing stays static for longer than about 1.6 s.

## 8. Chronological timeline (edited part only)

| Time (s) | On screen | Animation / effect | Transition |
|---|---|---|---|
| 0.00–0.16 | White → silhouette → shot A (MCU, warm blurred office) | Double-flicker white flash | Open |
| 0.04–0.60 | Yellow pixel thumbs-up on the chest becomes **فروش** + yellow pill **چکی** + red SALE tag | Pixel dissolve leftward, about 0.5 s | |
| 0.08–0.64 | Yellow stroke travels around the body, then the head | Trim-path outline | |
| 0.64–0.88 | Hold | | |
| 0.92–1.04 | | | **White flash** (1 frame white + 2 frames 50 %), jump cut |
| 1.12–1.72 | **رایگان** typed in yellow | Typewriter | |
| 1.20–1.40 | **ارسال** in white | Blur-fade in | |
| 1.28–1.52 | Yellow bar | Grows right to left | |
| 1.56 | | | **Punch-in** of about 115 % |
| 1.60–1.92 | **به سراسر کشور** typed in black on the bar | Typewriter | |
| 2.20–2.56 | Background turns yellow behind the subject | Pixel or rectangle flood behind the matte | **Punch-out** at 2.48 |
| 2.60–2.76 | Iran map outline | Line draw | |
| 2.76–3.00 | **IRAN**, giant 3D yellow, behind the subject | Letters rise one by one | |
| 3.00–3.28 | Hold of the full composition | | |
| 3.32 | | | **White-silhouette flash** → tighter shot B |
| 3.48–3.84 | **صدور** goes from dim to white. The yellow bar slides up over it | Opacity + position | |
| 3.80–4.20 | Invoice paper behind the head | Defocus to sharp, tilted | |
| 3.96–4.16 | **فاکتور رسمی** typed in the bar | Typewriter | |
| 4.60 | Factory medium-wide, **مجموعه** on | Slow zoom-out starts | **Hard cut** |
| 4.72–5.24 | **BARMAN**, giant 3D yellow, behind the subject | Letter stagger of 2–3 frames | |
| 5.00–5.16 | مجموعه fades out | | |
| 5.24–5.44 | **پلاست** typed above BARMAN | | |
| 5.72 | Roll-machine shot, pixel blob | | **Hard cut** |
| 5.72–6.24 | Blob becomes **محصولات** + white swoosh + yellow "Products" script | Pixel dissolve | |
| 5.96–6.16 | **Card 1** (bag, badge 1, caption) | Grows out of the blob | |
| 7.52–7.76 | **Card 2** | Slides in from the right + fade, no overshoot | |
| 9.16–9.36 | **Card 3** | Same | |
| 9.84 | | | **White flash** |
| 9.88–10.32 | Shot E grows from a letterboxed strip to full screen | Frame-expand reveal, plus a yellow outline on the arm (9.96–10.28) | |
| 10.32–10.68 | Yellow pixel block enters from the right edge and becomes the **freezer-bag photo** | Pixel reveal | |
| 10.68–10.84 | **فریزر** + tag **۱۰۰ گرمی** + yellow **ساده و چسبی** | Blur-fade in | |
| 10.84–13.04 | Hold to the end. Possible jump cut at about 12.52 | | End (no outro inside the screen) |

## 9. Reusable rules to reproduce this style

**Look**
1. Grade the footage warm amber and yellow, with highlights cream-yellow. Use one accent, saturated yellow
   `#F0D200`–`#FFD400`, with white text and black-on-yellow labels. A single red sticker is the only other
   colour allowed.
2. Main keyword: a heavy Persian display font in white with a white→light-grey vertical gradient and a large
   soft dark shadow. Put it on the presenter's chest, about 50 % of the frame wide, in front of the subject.
3. Every keyword gets one small yellow companion: a typed kicker word, a yellow pill, or a thin yellow
   rounded bar with tiny black text.
4. On reinforcement beats, put a **giant Latin word in condensed 3D-extruded yellow behind the subject**
   (subject matte). Optionally add a thin white line drawing behind it (a map, an outline).

**Motion**
5. A word is fully on screen within 0.2–0.5 s and then holds perfectly still. Use expo ease-out. No bounce,
   no shake, no floating while it holds.
6. Reveal methods to choose from:
   - Pixel-blob dissolve (about 0.5 s, pixels drift left)
   - Blur-fade (4–5 frames)
   - Typewriter for small text (2–3 frames per letter)
   - Bar wipe from the right (about 6 frames)
   - Giant-word letter stagger (2–3 frames per letter, each rising from below)
7. Text does not animate out. It leaves with the flash or cut that starts the next block.
8. Build lists one item at a time: each new card slides in from the right with a fade over 5–6 frames, and
   earlier items stay put.
9. Run a yellow trim-path stroke along part of the subject's outline when a block opens. Let it travel about
   0.5 s, then fade.
10. Use digital punch-ins and outs of about 115 % as cuts, plus slow zoom-outs on wide establishing shots.
    No camera shake.

**Cutting**
11. Each USP is its own block of about 1.5–3 s. Within each block, first land the keyword, then add a second
    context layer about 1 s later.
12. Separate USP blocks with white flashes:
    - 1 frame pure white plus 2 frames at about 50 % white, or
    - 1 frame of the white subject silhouette, or
    - a white flash, then the new shot expanding from a letterboxed strip over about 10 frames.

    Use plain hard cuts for location changes. There, the new graphic must already be on the first frame.
13. Aim for an average shot of about 2 s and a new visual event every 0.6–1.6 s.

**Sound**
14. Use a music bed with a clear backbeat (about 74 / 148 BPM). Put big events (flashes, cuts, giant words,
    pixel reveals) on the snare or kick, or up to 5 frames after it.
15. If there is voice-over, start each keyword 0–3 frames before the word is spoken. Add a pixel or glitch
    tick under pixel reveals and a camera-flash or impact sound under white flashes.

**Avoid (weak points seen)**
- Text inside the phone mockup is very small. For a real 1080×1920 deliverable, scale the kicker and bar
  text up so they stay readable (bar text should be at least about 34 px high).
- The pixel blob covers the presenter's hands and chest for about 0.3 s. Keep it short.
- The ending holds about 2 s with no new event. Add a CTA or logo end-card.
