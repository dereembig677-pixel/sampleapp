# Reference 22 - full breakdown (AFTER card only)

Times are seconds in the AFTER-card timeline (= the source video timeline), 30 fps, so 1 frame = 0.033 s.
**[O]** = directly observed in frames or measured. **[I]** = interpretation of how it was most likely
built (tool, technique). Anything not marked is observed.

## 0. How this was measured
- The AFTER card was cropped (400×732 px) and read frame by frame at 30 fps around every event, plus
  contact sheets at 4 fps for the whole 51 s.
- **Zoom:** face width tracked per frame with a face detector. Base framing is about 145 px face width
  (37 % of card width). Punch-ins are about 185–192 px (×1.28), with one at about 168 px (×1.16) and one snap at 199 px (×1.37).
- **Graphic on/off:** saturated-blue pixel count (neon) and white-pixel count in the chest zone, per frame.
- **Flashes:** per-frame mean luma. White frames at 4.43 (1 frame, luma 239) and 23.67–23.77 (3 frames, luma 200→254).
- **Colour:** median pixel values of neon cores and halos.
- **Audio:** EBU R128 loudness, band energy, onset/flux peaks, a periodicity of low-band thumps, and a Whisper transcript.
- **Scene cuts:** none detected (scene-change threshold 0.2). The whole AFTER card is one take.

## 1. Overall visual identity and editing philosophy
- [O] One locked-off medium shot of a seated speaker (black T-shirt, headband) in front of a bright window with
  blurred palms and parked cars. Natural, slightly cool grade, shallow depth of field. No B-roll and no
  full-screen graphics.
- [O] Nearly every sentence has its own graphic, and each graphic literally illustrates the words: "solution",
  a list of problems, "365", a triangle of product/services/business, choices 1–6 with a magnifier, a phone
  for "online", bubbles for benefits.
- [O] The black T-shirt is the canvas. Graphics live on the chest and never cover the face.
- [O] Graphics are layered **behind the speaker's hands**: fingers pass in front of "365" (15.45), and a hand covers part
  of «هزینه» (36.3). [I] The person or hands were rotoscoped (AI roto, e.g. CapCut/AE Roto Brush) and
  put on top of the graphics layer.
- [I] Philosophy: "the speaker is a presenter in front of a holographic screen". Production value comes from
  glow, glass and 3D icons, and pacing comes from punch-ins and graphic swaps instead of cuts.

## 2. Typography and colour system
| element | look [O] | measured colour [O] |
|---|---|---|
| Plain subtitle | bold Persian sans (Yekan/Vazir-like) [I], white, small soft dark shadow, 1 line of 2–5 words | `#FFFFFF` |
| Arc subtitle | the same text bent on an arc that follows the neckline, tilted with the lean | white |
| Glass pill | rounded capsule, dark warm grey ~60–70 % opacity, lighter top edge (bevel), thin light rim; white text | approx `#3A3632` body [I] |
| Neon keyword | heavy display Persian (Lalezar/Kalameh-Black-like) [I], blue tube with a white-hot inner line and wide bloom; kashida-stretched | core `#4F80F8`–`#4E9BFE`, halo `#06136D`–`#1D3565` |
| Neon number | "365" in an outlined high-contrast serif (Didot/Bodoni outline) [I], double/inline stroke, blue glow | core `#597EF6` |
| Small labels | white with a soft blue outer glow (محصول, خدمات, کسبوکار) | white + blue glow |
| Numbered circles | dark glass disc, white ring, serif numerals; "active" disc filled green | green accent |
| 3D icons | glossy, clay-style blue icons (gears, worker, shop, handshake+shield, globe, people, boxes); one orange box stack, one gold chart | blue, orange, gold |

- [O] Size hierarchy (relative to card height): subtitle ≈ 2.2 %, pill text ≈ 2.4 %, neon keyword ≈ 7–9 %,
  neon "365" ≈ 9 %, small companion words ≈ 3 %.
- [O] Emphasis techniques: (1) the neon tier itself; (2) kashida stretching (راه حـــل, جمـــع, هزینـــه);
  (3) a scale contrast of 3–4× between the neon word and its white companions; (4) an over-bright first frame
  when the neon ignites; (5) a punch-in started on the same word.

## 3. Text animation techniques
| technique | how [O] | duration [O] | how it's made [I] |
|---|---|---|---|
| Word/letter write-on | text appears right→left in reading order, a word or a few letters at a time, each new piece slightly blurred | 1–2 frames per letter (25.80–26.07: «خیلی راحت» ≈ 9 frames) | text animator, "typewriter" by character + blur on new characters |
| Pill after text | text writes on first, then the grey pill grows behind it | pill 2–4 frames after the text (31.53→31.67) | pill = shape layer, scale-X from the centre, ease-out |
| Pill sheen | one white specular streak sweeps across the pill | 6–9 frames (7.60–7.70, 9.43–9.70) | gradient-wipe / "shine" effect on a pill matte |
| Neon ignition | letters first appear unlit (grey or dark blue, 14.20–14.27, one digit per frame), then light up: first lit frame over-bright and oversized, settles | unlit 2–4 frames → peak 1–2 frames → settle (14.30–14.43) | glow (2–3 stacked glows, inner white) with keyframed intensity, + scale 110–130 %→100 % |
| Neon burst-in | big word appears at ≈ 130 % with heavy bloom, snaps to 100 % next frame | 2 frames (2.67→2.70; 37.37→37.43) | scale overshoot keyframes + glow-intensity spike |
| Kashida draw-on | stretched stroke "grows" from right to left | ~8 frames («حـــل» 1.20–1.47) | linear wipe / trim-path on the letter stroke |
| Neon power-down | the old neon word loses its glow and turns into a dark unlit tube, then stays as a blurred ghost behind the next word | 3–4 frames (2.43–2.53) | glow → 0, saturation down, Gaussian blur on |
| Flicker | the glow dips, then flashes once during the hold | 1–3 frames (15.10–15.23) | glow-intensity wiggle |
| Slide-in kicker | «باورت» slides from top-left toward the head with motion blur | ~8 frames (3.30–3.57) | position keyframes, ease-out + motion blur |
| Side slide | «حضورتو» enters from the left frame edge | ~3 frames (38.33–38.40) | position + motion blur |
| Arc text | the line sits on a curved path along the neckline and follows the speaker's lean | holds 0.5–1.8 s | text on a path; [I] path keyed or tracked to the shoulders |
| Particle exit | arc lines break into glitter drifting up-left | ~4 frames (47.57–47.70) | particle-dissolve preset |
| Hard off | most text leaves in 1 frame on the first syllable of the next line | 1 frame | cut on the layer |

## 4. Motion graphics and visual effects
1. **Stacked problem pills (4.47–14.10)** [O]: four pills (قطعات خودرو / تعمیرکار متخصص / راه اندازی کسبوکار /
   هزینه اجاره), each with a 3D icon overlapping the right end. Each one flies in from the bottom-left, tilted
   about –15°, motion-blurred, and lands in about 5 frames (4.47–4.63). It lands low, then glides up about 1 s
   with a slow ease to dock under the previous pill (8.5–9.7), forming a right-aligned stack with ~4 px gaps.
   Exit: the whole stack swipes off-screen left with white smear streaks (13.80–14.07, 8 frames), followed by
   2 frames of clean plate.
2. **"365" (14.20–16.27)** [O]: digits type in unlit, then ignite. Fingers pass in front. «یه» writes on at the
   right (15.23), and «اپ جامع» is overlaid later (16.0).
3. **AI line (16.30–19.8)** [O]: white arc subtitle with a neon arc line under it («هوش مصنوعی» at 17.13, «راحت پیدا کنید» at 19.53)
   bursting in (17.13, 19.53).
4. **Triangle diagram (20.53–23.67)** [O]: a blurred "365" pre-appears during the punch-in (20.53). The zoom resets
   (20.63) and "365" pulls focus from blurred to sharp (~15 frames), then ignites (21.23). A white line draws
   diagonally (20.67–21.2). The orange box icon pops (20.70, ~3 frames), and «محصول» writes on (20.8–21.0).
   The diagram then re-frames: the line pivots to become the right side, the base line draws right→left
   (21.47–21.8), the worker icon pops (21.73), and «خدمات» writes on (21.87–22.1). The apex label «کسبوکار» comes
   in with a gold chart icon, and the finished triangle shrinks and centres (≈ 22.4–23.5). [I] It was built in
   one pre-comp with trim-path strokes and a 2D camera/scale move.
5. **Numbered choices (≈ 26.9–31.5)** [O]: circles 1–6 pop in left→right (each grows from a dot, 2-frame stagger),
   while a green active fill runs 4→5→6. The neon line «گزینه های مختلف رو بررسی کنی» types above. A magnifying
   glass enters and slides along the row to rest on 6 (≈ 29.4–29.7), and «با هم مقایسه کنی» swaps in above. A soft
   **green lens-flare blob** drifts down over the row (29.80–30.5), and «بهترین انتخاب…» types below in neon.
   Exit: the circles collapse into dots, staggered left→right (31.33–31.47), then vanish.
6. **Phone (38.47–39.87)** [O]: a red smartphone mock-up with an app UI slides in from the left edge in ~5 frames,
   beside «حضورتو / آنلاین (neon) / کنی».
7. **Benefit bubbles (40.00–45.83)** [O]: three frosted glass spheres with neon text and a 3D icon, entering from
   the right (40.00), the left (42.03) and the lower right (43.53). Each takes ~6 frames, leads with a bright
   glow and settles with a slight overshoot-free ease. They bob gently while holding. All three are cut off at 45.87.
8. **Glow/haze** [O]: around the neon blocks the shirt picks up a blue haze (spill), and the ghosted unlit
   keywords sit behind it.
9. **Zoom system** [O] (face width, base ≈ 145 px):
   | time | move | frames | curve |
   |---|---|---|---|
   | 0.00–0.40 | starts ×1.28, eases out to wide | 12 | ease-out (per-frame change 6 %→1 %) |
   | 3.30–3.73 | punch-in to ×1.30 | 13 | ease-out |
   | 4.40 | hard reset to wide (+ white flash 4.43) | 1 | cut |
   | 15.27–15.55 | punch-in ×1.25 | 9 | ease-out |
   | 16.5–16.8 | zoom-out to wide | 8 | ease-in-out |
   | 19.53–19.73 | punch-in ×1.32 | 6 | fast ease-out |
   | 20.63 | hard reset to wide | 1 | cut |
   | 25.9–26.4 | punch-in ×1.16 | ~15 | ease-out |
   | 28.7–29.2 | zoom-out | ~15 | ease |
   | 34.6–35.2 (drift to 35.8) | punch-in ×1.24→1.32 | ~18 + slow drift | ease-out + slow push |
   | 38.45–38.6 | zoom-out to wide | ~5 | fast |
   | 45.87 | **snap** to ×1.37 (motion-blurred frame) then ease-out to ×1.05 by 46.4 | 1 + 15 | cut + ease-out |
   | 49.37–49.60 | final punch-in ×1.25, held to the end | 7 | ease-out |
   - [O] Every punch-in starts on a new idea's first stressed word. Zoom-outs coincide with a new graphic family
     (pills, triangle, circles, phone).
   - [O] The footage moves slightly during the punch-ins (it isn't a pure centre zoom). [I] The anchor point is set on
     the face, so the face rises a little in frame.
10. **Speed ramps / distortion / shake:** [O] none seen.

## 5. Transitions and cuts
- [O] **No real cuts.** The A-roll is continuous; the only "cuts" are zoom resets (4.40, 20.63, 45.87).
- [O] **White flash, 1 frame** (4.43): clears the "solution" block and opens the problem list. [I] A 1-frame
  solid white or an exposure spike on an adjustment layer.
- [O] **White light-wipe, 4 frames** (23.67–23.77): a white flood with a blue-glowing rim enters from the left
  (1 frame), the screen stays fully white for 3 frames, then cuts clean to the wide shot. It ends the
  triangle diagram, the biggest graphic. [I] A light-leak/"flash wipe" transition preset.
- [O] **Graphic-to-graphic hand-offs:** hard swap on the word boundary (most common); power-down to a ghost
  (2.43); swipe-off with streaks (13.8); particle disintegration (47.57); collapse to dots (31.33).
- [O] **Sync:** transitions follow the speech (the start of a new sentence or idea), not the music beat. The
  flashes at 4.43 and 23.67 fall between kick hits (beats ≈ 4.17/4.71 and 23.50/23.86).


## 5b. Speech ↔ graphic sync (measured against Whisper word starts)
| graphic | word (start) | graphic onset | offset |
|---|---|---|---|
| subtitle «حالا اگه…» | حالا 0.00 | 0.07 | +2 fr |
| neon «راه» | راه 1.18 | 1.20 | 0 |
| «یجا» / neon «جمع» | یجا 2.76 / جمع 2.92 | 2.57 / 2.67 | −6 / −8 fr |
| «باورت» + punch-in | باورت 3.38 | 3.30 | −2 fr |
| pill «قطعات خودرو» | sentence start 4.52 (قطعه 5.36) | 4.47 | −2 fr vs sentence, −27 fr vs word |
| pill «تعمیرکار متخصص» | تعمیرکار 7.60 | 7.47 | −4 fr |
| pill «راه اندازی کسبوکار» | کسب‌وکار 10.08 | 9.97 | −3 fr |
| pill «هزینه اجاره» | هزینه 11.90 | ≈11.5 | ≈ −12 fr |
| «365» | 365 14.26 | 14.20 | −2 fr |
| arc «که با قابلیت های» | که 16.44 | 16.30 | −4 fr |
| neon «هوش مصنوعی» | هوش 17.22 | 17.13 | −3 fr |
| cut + «محصول» icon/label | محصول 20.88 | 20.70 / 20.80 | −5 / −2 fr |
| «خدمات» | خدمت 21.82 | 21.73 icon / 21.87 text | −3 / +1 fr |
| light-wipe | به کمک 23.76 | 23.67 | −3 fr |
| «خیلی راحت» | خیلی 25.96 | 25.80 | −5 fr |
| zoom-out + «با هم مقایسه» | با 28.72 | 28.70 | −1 fr |
| green flare + «بهترین» | بهترین 29.84 | 29.80 | −1 fr |
| «از طرف دیگه» | از 31.58 | 31.53 | −2 fr |
| neon «هزینه» / «اجاره مغازه» | 36.00 / 37.30 | 36.03 / 37.37 | +1 / +2 fr |
| «حضورتو» + phone | حضورتو 38.54 | 38.33 / 38.47 | −6 / −2 fr |
| bubbles 1 / 2 / 3 | 39.92 / 42.08 / 43.50 | 40.00 / 42.03 / 43.53 | +2 / −2 / +1 fr |
| snap zoom + «نیازی نیست بری» | 45.96 | 45.87 | −3 fr |
| neon «کلی اپ نصب کنی» | کلی 46.64 | 46.57 | −2 fr |
| «کافیه همین» | 47.86 | 47.70 | −5 fr |
| final line + punch-in | تا 49.54 | 49.27 / 49.37 | −8 / −5 fr |

**Rule derived [O]:** graphics land **0–8 frames before** the word they show (median ≈ −2 to −3 frames) and
are never more than 2 frames late. Builds that start a sentence (the first pill) may appear at the sentence
start, before the actual word. Punch-ins start on the first stressed word or up to 5 frames before it.
The visual edit follows the voice; it isn't cut to the 112 BPM music grid.

## 6. Sound design
- [O] Integrated loudness −14.1 LUFS (loud social master).
- [O] A music bed runs under the whole video: regular low-frequency thumps every **0.537 s (≈ 112 BPM)** from
  0.2 s to the end. [I] A four-on-the-floor kick from a soft corporate/lo-fi bed, mixed well under the voice. There is also a
  steady narrow tone around 1.56 kHz, [I] most likely a sustained synth pad element.
- [O] Low-band energy jumps at 0.0–0.5 s and at 2.5 s (the «جمع» neon burst at 2.67). [I] Soft impacts/booms
  on the opening and on the first big neon word.
- [O] There are short transient spikes at about 4.41 (the white flash) and about 23.66 (the light-wipe). [I] Soft
  "flash/click" accents.
- [O] There are **no clearly identifiable whooshes or risers** for the fly-ins, pills or bubbles. The
  high-frequency peaks found mostly coincide with Persian sibilants. Conclusion: SFX are sparse; the voice and
  the bed carry the audio. (Low confidence on individual SFX. This is from analysis of the audio data, not from
  listening.)

## 7. Editing rhythm and storytelling
- [O] Script (Whisper, corrected by context): «حالا اگه بهت بگم راه حل همه این مشکلات یجا جمع شده، باورت میشه؟
  از پیدا کردن قطعه‌ای که برای ماشینت گیر نمیاد، تعمیرکار متخصصش، یا اصلاً کسی که میخواد کسب‌وکار راه بندازه
  ولی هزینه اولیه برای اجاره مغازه نداره. 365 - یه اپ جامع، که با قابلیت‌های هوش مصنوعی کمکتون میکنه چیزی که
  دنبالش هستین رو راحت پیدا کنید، چه محصول باشه چه خدمت یا حتی کسب‌وکار. به کمک هوش مصنوعی که این اپ داره خیلی
  راحت میتونی گزینه‌های مختلف رو بررسی کنی، با هم مقایسه کنی و بهترین انتخاب رو داشته باشی. از طرف دیگه اگر
  میخوای کسب‌وکار خودتو راه بندازی خیلی راحت میتونی با هزینه خیلی کمتر از اجاره مغازه حضورتو آنلاین کنی، محصولات
  و خدمات خودتو داشته باشی، وبسایت اختصاصی داشته باشی و راحت به کمک ما مشتریاتو پیدا کنی. نیازی نیست بری کلی اپ
  نصب کنی، کافیه همین اپ رو نصب کنی تا همه چیزو یه جا داشته باشی.»
- [O] Structure: hook question → the pain list → product name as the answer (365) → what it does (AI search,
  triangle) → user benefit (compare, best choice) → second audience (business owners) → price contrast
  (cheaper than renting a shop) → benefits (phone, 3 bubbles) → close (one app, everything in one place).
  The clip opens with «حالا…» ("now…") - [I] it is cut from a longer video, so the hook relies on the question.
- [O] Event density: 0–14 s ≈ 1 new visual event every 0.6 s; the middle (20–31 s) is the densest (diagram and
  choices, an event every 0.3–0.5 s); 46–51 s is calm (only text lines and one zoom).
- [O] Graphic lifetime: plain lines 0.5–2 s; neon blocks 1–3 s; built graphics (pills, triangle, circles,
  bubbles) 3–10 s, growing while the speaker enumerates.
- [O] Contrast pattern: graphic-heavy beats alternate with plain white-text beats (e.g. 31.5–35.9 are pill
  subtitles only, then a neon block 36–38.4). [I] This is the "rest" that keeps the neon special.
- [O] The visual hierarchy follows the words: connective speech = small white; list items = pills; the
  key idea = neon; abstract structure = diagram; concrete product = phone mock-up.

## 8. Chronological timeline
| time | on screen [O] | animation / effect [O] |
|---|---|---|
| 0.00–0.40 | wide after an opening punch-in | ×1.28 → ×1.0 ease-out over 12 frames; soft low hit |
| 0.07–1.13 | «حالا اگه بهت بگم» white at the collar | word-by-word write-on, slight blur |
| 1.20–1.47 | neon «راه حـــل» + small glowing «همه این مشکلات…» | «راه» appears, kashida draws on R→L over 8 frames, dots type |
| 2.43–2.53 | «راه حل» dims | neon power-down to a ghost |
| 2.57–2.70 | «یجا» white, neon «جمـــع» huge, «شده» | burst-in (2-frame overshoot), low boom |
| 3.30–3.73 | «باورت / میشه» beside the head | punch-in ×1.30 (13 frames) + slide-in from the top-left |
| 4.40–4.43 | all cleared | zoom reset cut + 1-frame white flash |
| 4.47–4.63 | pill «قطعات خودرو» + gears icon | fly-in from the bottom-left, tilted, motion blur |
| 7.47–7.70 | pill «تعمیرکار متخصص» + worker icon | fly-in; sheen on pill 1 |
| 8.5–9.7 | pill 2 docks under pill 1 | 1 s glide up; sheen on pill 2 (9.43) |
| 9.97–≈11.5 | pill «راه اندازی کسبوکار» + shop icon | fly-in and dock |
| ≈11.5–12.7 | pill «هزینه اجاره» + handshake icon | fly-in and dock |
| 13.80–14.10 | stack leaves | swipe left with white smear, 8 frames |
| 14.20–14.43 | «365» | unlit digits type one per frame → ignition peak → settle |
| 15.10–15.55 | «یه» + 365, fingers in front | flicker; punch-in ×1.25 (9 frames) |
| 16.0–16.27 | «اپ جامع» over 365 | write-on |
| 16.30 | arc «که با قابلیت های» | hard swap; zoom-out 16.5–16.8 |
| 17.13–17.83 | neon arc «هوش مصنوعی» | burst-in, glow hold |
| 17.87–19.5 | arc «کمکتون میکنه», «چیزی که دنبالش هستین رو» | hard swaps, write-on |
| 19.53–20.6 | neon arc line «راحت پیدا کنید» | burst-in; punch-in ×1.32 (6 frames); blurred 365 pre-appears at 20.53 |
| 20.63–21.23 | 365 (blurred→sharp), diagonal line, box icon, «محصول» | zoom reset cut, line draw-on, icon pop, label write-on, 365 ignition |
| 21.47–22.1 | base line, worker icon, «خدمات» | diagram re-frame, line draw R→L, icon pop |
| 22.4–23.6 | full triangle + «کسبوکار» + chart icon | apex pop, scale-down/centre |
| 23.67–23.77 | white | light-wipe from the left + 3 white frames |
| 23.87–25.70 | neon «به کمک هوش مصنوعی» + white «که این اپ داره» | letter write-on with sparkles |
| 25.80–26.4 | «خیلی راحت میتونی» white | letter write-on; punch-in ×1.16 |
| ≈26.9–27.9 | circles 1–6 + neon «گزینه های مختلف رو بررسی کنی» | 2-frame staggered pops, green active fill runs |
| 28.7–29.2 | - | zoom-out (~15 frames) |
| ≈29.3–29.7 | magnifier → 6, neon «با هم مقایسه کنی» | slide along the row |
| 29.80–30.5 | green flare blob, neon «بهترین انتخاب…» | flare drift + write-on |
| 31.33–31.50 | circles → dots → gone; neon off | staggered collapse; hard off |
| 31.53–31.70 | «از طرف دیگه» + pill | write-on, then the pill grows |
| ≈32.4–35.9 | pills «اگر میخوای کسبوکار خودتو» / «راه بندازی» / «خیلی راحت میتونی» | write-on, sheen; punch-in 34.6–35.2 |
| 35.90–37.43 | «با / هزینـــه (neon) / خیلی / کمتر از / اجاره مغازه (neon)» | interlock built word by word; neon burst at 37.37 |
| 38.33–38.63 | «حضورتو» slides in, neon block off, phone slides in, neon «آنلاین», «کنی» | slides, ~5 frames; zoom-out 38.45–38.6 |
| 39.90 | cleared | hard off |
| 40.00–43.73 | bubbles: «محصولات و خدمات», «وبسایت اختصاصی», «پیدا کردن مشتری» | fly-in from alternating edges, bob |
| 45.87–46.4 | close-up, arc «نیازی نیست بری» | snap zoom ×1.37 with a blurred frame → ease-out |
| 46.57–47.57 | neon arc «کلی اپ نصب کنی» under it | burst-in, hold |
| 47.57–47.70 | lines disintegrate | glitter drifting up-left |
| 47.70–49.27 | arc «کافیه همین» + neon arc «اپ رو نصب کنی» (48.27) | write-on, burst |
| 49.27–51.10 | arc «تا همه چیزو یه جا داشته باشی» | swap; final punch-in ×1.25 (49.37–49.60), held to the end, no outro |

## 9. Reusable rules
See [`SKILL.md`](SKILL.md) section 2 (28 rules) and section 3 (weak points to fix).
