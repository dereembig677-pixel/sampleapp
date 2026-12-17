# Persian talking-head reels: motion-graphics playbook

What was learned building the Dehnaad payroll reel in the reference-22 style (Dec 2026, two rounds of user
feedback). It covers the build pipeline, every graphic element with its exact recipe, Persian type tricks and
the mistakes to avoid. The working code is in `toolkit/` (see `toolkit/README.md`).

---

## 1. The user's feedback, as rules (most important part)

Round 1 ("compare with the reference, research online before you do it, watch the video"):
- **Research before building.** Look up how the effect is made by editors (After Effects, Alight Motion and
  CapCut tutorials), then build it. Cite the sources in the final reply.
- **Compare side by side with the reference** at matching beats (one comparison sheet, ~15 pairs). Fix
  everything that looks weaker: grainy fog, oversaturated glitch colours, text placed too high, scan lines
  too heavy, faint stickers, text clipped by drift, weak RGB split, a small CTA.

Round 2 (after watching v1):
- **No sound effects** unless the user asks. Voice plus a quiet music bed only.
- **Nothing may cover the face.** Neither text, sticker, glitch scribble nor badge. Run the face-overlap check
  (§6) on every render.
- **The opening graphic goes behind the subject** (person matte), not on top of them.
- **List moments need a creative, premium element.** Flat glossy stickers looked cheap. Frosted glass worked.
- **A strike-through must be graphic**: hand-drawn marker strokes, not a thin straight line.
- **Watch the whole render yourself and fix the bugs** before delivering. Use 4 fps contact sheets for the
  whole video plus full-resolution crops of every designed moment.

---

## 2. Persian typography in a canvas renderer

- `ctx.direction='rtl'`, `textAlign='right'` and the anchor at the right edge. For centred text use
  `textAlign='center'`. Words that build up word by word are laid out from the right edge leftward:
  `x -= width(word) + width(' ')`.
- **Measure before you place.** Morabba is wide. Measured widths:

  | text | font | size | width |
  |---|---|---|---|
  | «حقوق‌های ما» | Morabba Black | 190 | 1069 |
  | «کِی واریز می‌شه؟» | Morabba Black | 96 | 700 |
  | «کلی سؤال» | Morabba Black | 156 | 737 |
  | «اضافه‌کاری» | Peyda Black | 52 | 235 |
  | a 25-character subtitle | Peyda Bold | 50 | ≈ 520 |

  Ascent ≈ 0.74 × size, descent ≈ 0.30 × size. Keep the width ≤ 900 px and the margins ≥ 60 px.
- **Kashida as a motion line.** Insert U+0640 between two joining letters (`'حق'+'ـ'.repeat(n)+'وق'`) and
  animate `n` 0→3 with an ease-out. The word stretches as if drawn. It only works between letters that join
  (not after ا د ذ ر ز ژ و). Every kashida adds ≈ 0.15 × size of width, so re-measure.
- ZWNJ (U+200C) in «می‌شه», «حقوق‌های», «نرم‌افزار». Use Persian digits (۱ ۲ ۴).
- **Peyda's «۰» renders like a Latin "o"** at small sizes, so avoid it in small labels (e.g. "۰۱" index chips).
- Two fonts maximum. The combination that worked: **Morabba** (Light / Bold / ExtraBold / Black) for
  headlines, stickers and the CTA, and **Peyda** (Bold for subtitles, Black for card words).
- A weight contrast inside one stack (Light connector, Black keyword, oversized coloured keyword) gives the
  hierarchy. One coloured keyword per stack.
- Fonts in a Playwright page: an `@font-face` with a `file://` url, plus a hidden `<div>` using each family so
  it loads. Then `await document.fonts.ready`.
- Images drawn on the canvas must be **data URLs**. A `file://` image taints the canvas and `toDataURL` throws.

## 3. Element catalogue (all in `toolkit/gfx.html`)

Every element is a pure function of `t`. The reveal used everywhere is `appear(t,t0,d,rise)`: alpha 0→1,
blur 8→0 px, rise 6–34 px, ease-out cubic, over 0.12–0.25 s. Keywords land 0–2 frames before they are spoken.

| element | recipe | timing |
|---|---|---|
| **Headline behind the head** | Morabba Black 172 px, centred x 540, baseline ≈ 70–90 px *below* the head top, so the head covers the lower middle of the word while the ascenders stay readable. It rises 110 px from behind the head with a 12→0 blur, and the kashida grows. Drawn in the *behind* pass. | 0.02–1.75 s |
| **Question strip** | Text on a black 42 % rounded strip. Its colour animates from dark rust to the orange gradient. It sits on the chest, centred under the headline. | 0.66 s in |
| **Sparkle sticker** | A 4-point concave star (quadratic curves, R 300), radial orange fill, thin bright outline, twinkling long rays. Scale 0.25→1 with expo ease and a little rotation. The star is in the *behind* pass. A cream tag pill plus a 2-line label sit in the front pass on the clear wall beside the head. Slow drift up (5 px/s), never toward the face; exit sideways with ease-in. | ≈ 4 s |
| **Glitch word** | 5 horizontal slices, each offset by a random x (±23 px) per frame, plus a 50 % orange ghost. Settles after 0.23 s. | 1 word |
| **Wipe-in keyword** | A clip rect grows right→left over 0.32 s, with a blurred ghost copy at the leading edge (smear). | — |
| **Brand sticker** | A star (behind the person), a tag pill «نرم‌افزار…», a white logo disc that spins in (rotation −1.6→0, expo), and the brand name with a kashida draw. | ≈ 3 s |
| **3D keyword** | 7 stacked copies offset by (1.2, 1.6) px in darker tones, then the cream gradient face on top with a big soft shadow. | — |
| **Frosted-glass cards** (list items) | Rounded 292×172 px, radius 40, slight tilts (±0.03–0.05 rad), in a row near the top over a dark scrim. *Behind pass*: two coral/orange radial blobs orbiting slowly, clipped to the card + 10 px, a faint 18 px blurred spill outside, and a soft offset shadow. *Mask pass*: the card shape in white. *Compositor*: inside the mask, Gaussian σ 22, saturation × 1.35, `× 0.84 + 255 × 0.14`. *Front pass*: top sheen gradient, a 2.6 px rim light (white 95 % top-left → 10 % bottom-right), an inner hairline, a diagonal light sweep 0.55 s after landing, and the word in Peyda Black. Entry: a flip (scaleX 0→1) plus a 110 px rise and a 12→0 blur over 0.5 s. The word pops 0.44 s later. | stagger on the spoken words |
| **Torn-paper strip** | A ragged polygon (28 points, ±7 px jitter on both edges) in rust `#93522A` at 94 %. Grows from the right. Fibre/grain specks clipped inside. Tilted −0.035 rad. Cream text on it. | — |
| **Marker strike-through** | Two strokes drawn right→left over the word. Stroke 1: 34 px. Stroke 2: 18 px, crossing at an angle, 0.2 s later. Steady width with round caps, rough edges (±5 % jitter per sample), a slight bow, and 4 dry-bristle gaps knocked out only in the last third. Three drops flick off the end. Cream `#FFF4E8` with a soft dark shadow. Then the word dims to 70 %. | ≈ 0.45 s |
| **CTA badge** | A coral gradient circle (r 98) with a white highlight arc and a big «۱». Scales 0.5→1 with rotation −0.6→0 and expo ease. | — |
| **Subtitles** | Peyda Bold 50 px, centred at y 1330, on a feathered black 55 % box (horizontal alpha ramps at both ends). Words fill right→left, each with `appear` 0.12 s. Lines are 2–4 words split by meaning. Emphasis lines use gold `#F2C46D` with a whole-line reveal. | CTC word times |

## 4. Transitions and colour worlds (in `toolkit/comp.py`)
- **Orange "danger" wash**: channel multiply (0.55, 0.82, 1.12) and lift, strongest top-left, plus a glow.
- **Red monochrome sweep**: luma → red, revealed top→bottom with a 220 px soft edge. Scan lines at only 6 %,
  14 px blur on the footage, slow push-in.
- **Light leak**: a screen blend of a moving warm colour, radial from the right, over 0.34 s, timed on a pause.
- **Glitch to a new shot**: an RGB shift plus slice offsets for 0.15 s, then a 3-frame pale inverted frame. Mix
  it towards cream; saturated cyan looked cheap. No bottom gradient on that flash.
- **To white**: the footage blurs (σ 20), goes to white, then the next clip exposes down.
- **Vertical whip** between app clips: two frames stacked, slid, with a vertical box blur of 90 px × sin(πp).
- **RGB split + liquid warp**: channel roll up to 40–46 px plus a sine remap.
- **Glow bloom**: a radial screen blend from the chest, to white, then cut.
- **Fog dissolve**: a fog texture from three noise octaves (90/220/520 px), Gaussian σ 40, drifting upward.
  Use a slice taller than the frame, never `vstack(fog, fog)`, which leaves a seam.
- **Punch-in zooms** on beats (1.0→1.10–1.20, ease-out over 0.3 s) and slow push-ins for emotional lines.
- **Bottom gradient** sampled from the footage palette (peach → terracotta over the lower 26 %, alpha ≤ 0.9).
  Use navy over app screens.

## 5. Layer order (the "behind the subject" pipeline)
```
footage (zoom/blur/colour world) → bottom gradient
  → BEHIND layer (gfxB) → person matte puts the person back on top
  → glass frosting inside the MASK layer (gfxM)
  → FRONT layer (gfx) → full-frame transitions (post)
```
- The matte comes from `rembg` with **`u2net_human_seg`** (≈ 0.5 s/frame on CPU, clean hair edges).
  `birefnet-portrait` ran out of memory in this container, so don't use it.
- Only compute mattes for frames that have behind-layer content.
- **Apply the same zoom/centre/blur to the matte as to the footage**, then feather it by σ ≥ 1.2.
- The renderer writes the three passes per frame: `render(t,'behind'|'mask'|'front')`. The behind and mask
  passes are rendered only inside their time windows, to save time.

## 6. QC that caught real bugs
- **Face-overlap check** (`toolkit/facecheck.py`): a Haar face box on the raw frame, mapped through the comp
  zoom and expanded (+35 % up for hair, +12 % at the sides and down). Measure the front-layer alpha > 0.25
  inside the box. Where a person matte exists, count only pixels that are on the person. The Haar box
  over-estimates when the speaker leans in, so open every flagged frame at full resolution before moving
  anything. It caught a label on the hair, a CTA line touching the chin, and a strip near the chin.
- **Watch sheets**: `ffmpeg -vf "fps=4,scale=162:288,drawtext=…pts…,tile=10x5"` over the whole video, plus
  full-resolution crops of every designed moment.
- `blackdetect`, `freezedetect`, loudness: −14 LUFS integrated. AAC adds ≈ 0.5 dB of true peak, so limit at
  0.84 to land at ≈ −1.4 dBTP.
- An ending held on a frozen frame for more than ≈ 0.7 s reads as a bug. Keep the hold short and keep a slow
  zoom running.

## 7. Practical notes
- Google Drive files larger than the connector can carry: download them from
  `https://drive.usercontent.google.com/download?id=ID&export=download&confirm=t`.
- `torchaudio` is not installed. The Persian CTC forced alignment is a hand-written Viterbi trellis over the
  wav2vec2 logits (`toolkit/align.py`).
- Screen recordings: crop away the browser chrome, scale to 1080×1920 at 30 fps, and pick 2–4 s segments that
  show the feature being spoken about.
- Render the graphics in 4 parallel Playwright workers. The compositor streams frames from ffmpeg readers
  (≈ 6 min for 37 s). Re-render only the changed frame ranges while iterating.

## 8. Reference-23 element kit (warm studio style): `toolkit/gfx-ref23.html`
- **A new reference replaces the old one.** "Don't use this editing template" sent with a new video means
  "stop using the old reference's template". Study the new video frame by frame and edit in its style.
- **Kashida headline behind the head** (`kashWord`):
  - split the word into a right group, tatweels and a left group, and measure each with `tw`;
  - pick the tatweel count so the head sits inside the kashida and both groups stay visible;
  - reveal with a clip rect that grows outward from the kashida centre, plus blur → sharp;
  - draw in the behind pass (the person matte occludes the kashida).
  - Only in **static** shots. Measure the head span from the matte (`band=m[y0:y1]>128`). In a walking shot it
    swung from x 190 to 830, so the word went in front at chest level instead.
- **Light-weight glow type:** Morabba Light, fill cream `#FFF6EE` → `#FFD3B2`, drawn twice (amber shadow blur 34, then
  a tighter blur 12 at 55 % alpha).
- **White pill** (`pill`):
  - grows from a blurred dot; capsule width animates from h to the full width;
  - fill white → `#EDE7E2`, grey edge, soft shadow;
  - optional grey second line;
  - orange badge (white ring, orange disc, white line icon) on the top edge.
- **Orange tag** (`tagBox`): a thin 8 px bar widens, then grows in height; a small tail underneath; white icon and text.
- **Curved text on an orange semicircle** (`team`):
  - render the RTL string once to an offscreen canvas (shaping stays correct);
  - draw it in 3 px columns, each translated onto the arc and rotated by its angle, with
    angle = rot + (x − w)/R, so the right end of the string leads;
  - increase `rot` over time to rotate clockwise;
  - keep only the angles that fall on screen.
- **Vertical word on glass** (`vGlass`): a capsule in the mask pass (frosted by the compositor) and white text rotated
  −90° in the front pass.
- **Collage behind the speaker:** 3 × 3 panels cut from the video's own B-roll (`crop` + `scale=360:640`, JPG data
  URLs), multiply-tinted sepia (one purple), staggered blur-in, in the behind pass.
- **Cuts instead of effects:** in the compositor, `zc(t)` returns (zoom, centre) per segment; hard punch-ins of
  1.08-1.15 at sentence starts imitate the reference's crop cuts.
