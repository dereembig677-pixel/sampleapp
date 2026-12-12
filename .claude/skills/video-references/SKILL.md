---
name: video-references
description: The user's saved reference videos for short-form editing style (vertical reels/Shorts), with breakdowns of each one and the user's standing style preferences. Use whenever editing a talking-head reel, YouTube Short, Instagram reel or Persian/Farsi short video for this user, or when they say "like the reference", "use my reference style", or ask for subtitles, motion graphics or B-roll in their style.
---

# Video style references

**Standing rule:** every new reference video the user gives must be saved here (see `CLAUDE.md` at the
repo root for the steps: numbered copy + contact sheet in `references/`, a breakdown section below, new
preferences added, commit and push).

Reference videos live in `references/` (each with a `.sheet.jpg` contact sheet, 2 frames/s).
Watch the relevant one (contact sheet + a few full-res frames) before designing an edit.
**Take inspiration, don't copy** — the user explicitly asked for this.

## The user's standing preferences (learned from feedback)
- **Text colours: white is the primary colour; the second (accent) colour is taken from the video itself**
  (sample a tone in the footage and use it at full brightness - e.g. the accounting reel: wood/skin hue 22° ->
  orange `#F2803C`, light `#FFA463`). This replaced the older "white + yellow only" rule (Dec 2026).
  Still no neon-green/red/cyan text.
  **Exception - Joseph editing style:** text is **white + blue** (blue highlights), not yellow.
- **Respect the YouTube Shorts safe zone** (1080×1920): keep all text inside x 60–900, y 250–1420
  (clear of the header, right-hand action buttons, and the title/description area at the bottom).
- **Motion must look professional, not template-like**: blur-to-sharp reveals, expo ease-out,
  directional motion blur on moving elements. No springy/bouncy overshoot, no camera shake,
  no gimmick widgets (crack lines, X stamps, padlocks, power meters, thermometers, badges).
- **Subtitles must be exactly in sync.** For Persian, Whisper word timestamps are not accurate enough:
  transcribe with Whisper large-v3 (with a domain vocabulary `initial_prompt`), correct the text by
  context, then CTC force-align with `jonatasgrosman/wav2vec2-large-xlsr-53-persian`. Split subtitle
  lines by meaning (2–4 words), hide them during pauses.
- Listen to what the user literally asks for: "بکس/box" in a mechanic context = socket wrench, not boxing.
  Ask or check context before picking a pun-based interpretation. Car names/labels: use what the user says.
- Persian text: correct RTL, ZWNJ (half-space), Persian digits. User-provided fonts: Peyda (ExtraBold) for
  main text, Morabba (UltraLight) for light secondary text — fonts are licensed, never commit them.
- Never use Gemini / Nano Banana for any asset.
- B-roll can be shown as **small illustrated icons on the same screen** (icon badges next to the words) instead of cutaways.
- Always clean the voice: highpass 70 Hz + RNNoise (`arnndn`, model bd.rnnn from github.com/richardpl/arnndn-models, mix 0.85).
- Long static shots get slight zoom punch-ins (~1.1x on sentence breaks, anchored on the head) + a slow 2-3 % push.
- **Nothing may cover the speaker's head or face** (no numbers, dials, rings, words or cards on the head,
  and nothing on the chin/neck - keep ~60 px clear below the chin). It looks amateurish. Place graphics on
  the wall beside/above the head or on the chest/legs, and check it per shot with the person matte
  (see `output/accounting-roles-project/headcheck.py`: flags frames where the front layer touches the head band).
- Clean up leftover transitions baked into the raw footage (light leaks, glow jump cuts, dissolves):
  hold a clean frame and cover the switch with the style's own transition.

## 01-red-kinetic-talking-head.mp4 (9.7 s, 720×1280, English)
Talking head on a light grey seamless studio, one locked-off take; all variety comes from digital
zooms and motion graphics, a new graphic beat roughly every 1.5 s.
- Type hierarchy: small italic kicker line → huge extra-bold italic keyword (red gradient) → small tail word.
- Keyword text sits **behind the speaker's head** (matte), other words in front of the body.
- Motifs repeated as a system: red pixel squares, halftone dot rings, red pill labels, rounded photo
  cards with a red stroke; transitions: glowing light streak, zoom-blur exit, white flash, 1–2 frame
  inverted glitch flash.
- Keyword appears 2–6 frames *before* it is spoken. Music bed with heavy sub-bass, ~-14 LUFS.
- Weak points to avoid: broken first frame, typos, no CTA, abrupt ending.

## 02-persian-pill-subtitles-split-card.mp4 (90 s, 720×1280, Persian)
Persian talking head on a dark red-curtain set — **the user's preferred motion/subtitle feel**.
- Subtitles: short phrase (2–4 words) in a **dark rounded pill**, small white text, placed on the chest
  area mid-frame; blur-in reveal, quick and calm.
- Layout changes: B-roll shown in a **rounded card at the top** with thin light border and a small pill
  label (view count) at its bottom-left; the speaker stays visible below. Cards slide with motion blur.
- Title moments: heavy Persian bold text revealed word by word with blur, layered over photo-cutout
  collages; collage photos fly in with blur/glow and settle with a slow float.
- Overall: clean, restrained, every effect serves the story.

## 03-blue-premium-reel-five-keys.mp4 - Joseph editing style (53 s, 1080×1920 upscaled crop, English)
The finished "Getting Hired" reel from Joseph's tutorial "How to Edit Premium Instagram Reels Using
ONLY Claude" (cropped out of the 16:9 video, 15:49–16:42). Also saved: the whole tutorial
`03-…tutorial-720p.mp4` (18:22) + its English `.srt`. Full rulebook distilled into the
**`joseph-editing-style`** skill ("سبک ادیت جوزپ") (with the source PDF breakdown) - read that for exact values.
- Format: dark moody A-roll (slatted wall, plant, blue/purple practicals) alternating ~50/50 with
  full-screen blue scenes (`#609FE3` top → `#2976C7` bottom, diagonal light streaks, faint grid).
- Captions: centred at y ≈ 1180, two fonts (geometric sans + Garamond italic for one special word),
  small regular + bold key phrase, tight leading; word-by-word pop+fade+blur (~6 frames per word);
  the lower 40 % of the A-roll is progressively blurred/darkened behind them.
- Chapters: cyan-blue rhombus (`#1B8EC4`→`#23A1D2`, thin light stroke, white number), 1-2-3 pop in a
  row at y ≈ 1425 with a 5-frame stagger, re-used with the chapter title.
- UI pop-ups triggered by the script: Stripe "+$1,500.00" frosted notification, Instagram profile,
  blueprint-grid bar chart, quote card with cut-out portrait, orbiting user icons, recap chips +
  stacked message notifications.
- Transitions: out-of-screen zoom into a rounded card on blue and pans between cards with arrows;
  white flash → B&W tight close-up for the "problem" line; showcase cards above the speaker's head.
- Sound: an SFX on nearly every visual event (164 cues in 51 s), music drop on chapter 1, music
  17–22 dB under the voice. Measured loudness of this copy: -16.5 LUFS.
- Weak points: springy overshoot and green/blue text clash with this user's white+yellow / no-bounce
  preferences; text sometimes small for phone viewing; very dense SFX can feel busy; ends abruptly
  with no CTA.

## 04–21 - Joseph's 18 reference reels (Joseph editing style)
720×1280, 30 fps, 43–122 s each, English talking-head promos and explainers by the creator of reference 03.
Studied frame by frame per the PDF method. Full per-video breakdowns, timelines, measured values and weak
points are in `joseph-editing-style/breakdowns/`; every animation is in `joseph-editing-style/lookbook/`.
The combined rules are in `joseph-editing-style/SKILL.md` section 9. Headline findings:
- The accent colour follows the set lighting (red, green, purple or blue); money is always green.
- Two caption tiers: designed interlock blocks on key lines, plain hard-cut captions elsewhere;
  centred at y≈1000–1120.
- Plain ease-out grows from the mic or hand, no overshoot. Full-screen share is 0–30 %.

| ref | file | breakdown |
|---|---|---|
| 04 | `04-joseph-red-set-three-things-captions.mp4` | [breakdown](../joseph-editing-style/breakdowns/01-red-set-three-things-captions.md) |
| 05 | `05-joseph-green-set-viral-editor-steps.mp4` | [breakdown](../joseph-editing-style/breakdowns/02-green-set-viral-editor-steps.md) |
| 06 | `06-joseph-purple-student-success-story.mp4` | [breakdown](../joseph-editing-style/breakdowns/03-purple-student-success-story.md) |
| 07 | `07-joseph-blue-set-ai-replace-editors.mp4` | [breakdown](../joseph-editing-style/breakdowns/04-blue-set-ai-replace-editors.md) |
| 08 | `08-joseph-cream-split-circle-tracker.mp4` | [breakdown](../joseph-editing-style/breakdowns/05-cream-split-circle-tracker.md) |
| 09 | `09-joseph-blue-set-personal-branding.mp4` | [breakdown](../joseph-editing-style/breakdowns/06-blue-set-personal-branding.md) |
| 10 | `10-joseph-blue-set-3k-case-study.mp4` | [breakdown](../joseph-editing-style/breakdowns/07-blue-set-3k-case-study.md) |
| 11 | `11-joseph-blue-set-design-in-60s.mp4` | [breakdown](../joseph-editing-style/breakdowns/08-blue-set-design-in-60s.md) |
| 12 | `12-joseph-green-price-lifetime-offer.mp4` | [breakdown](../joseph-editing-style/breakdowns/09-green-price-lifetime-offer.md) |
| 13 | `13-joseph-blue-set-zahir-story.mp4` | [breakdown](../joseph-editing-style/breakdowns/10-blue-set-zahir-story.md) |
| 14 | `14-joseph-blue-set-three-reasons-282k.mp4` | [breakdown](../joseph-editing-style/breakdowns/11-blue-set-three-reasons-282k.md) |
| 15 | `15-joseph-blue-gradient-personal-branding.mp4` | [breakdown](../joseph-editing-style/breakdowns/12-blue-gradient-personal-branding.md) |
| 16 | `16-joseph-blue-claude-skill-training.mp4` | [breakdown](../joseph-editing-style/breakdowns/13-blue-claude-skill-training.md) |
| 17 | `17-joseph-blue-video-engineering-thesis.mp4` | [breakdown](../joseph-editing-style/breakdowns/14-blue-video-engineering-thesis.md) |
| 18 | `18-joseph-ultimate-editors-closing-offer.mp4` | [breakdown](../joseph-editing-style/breakdowns/15-ultimate-editors-closing-offer.md) |
| 19 | `19-joseph-claude-replicates-my-style.mp4` | [breakdown](../joseph-editing-style/breakdowns/16-claude-replicates-my-style.md) |
| 20 | `20-joseph-282k-secret-program-offer.mp4` | [breakdown](../joseph-editing-style/breakdowns/17-282k-secret-program-offer.md) |
| 21 | `21-joseph-purple-set-guarantee-plan.mp4` | [breakdown](../joseph-editing-style/breakdowns/18-purple-set-guarantee-plan.md) |

## 22-arabic-cyan-studio-personal-brand-graphics.mp4 - NOT Joseph style (22.5 s, 720×1280, 30 fps, Arabic/Levantine)
A clinic/personal-branding promo for "ÉPOPÉE". The user asked to learn this one as its **own style, separate
from Joseph** (do not mix the Joseph rulebook into it). One speaker in a cream suit, standing in front of a
cyan-to-white gradient studio wall (key light leaves a white hot spot top-right), desk with a stethoscope,
white coat and camera. All the energy comes from the graphics, a new one every 1.5–2.5 s.

**Format and cutting**
- Two camera sizes cut hard on sentence breaks: **medium shot** (waist up, head at y≈20 %) and **wide shot**
  (full body, light stand visible). It alternates M → W → M → W about every 2–4 s
  (0–4.7 M, 4.7–6.9 W, 6.9–8.8 M, 8.8–11.8 W, 11.8–13.4 M, 13.4–16.2 W, 16.2–20.3 M, 20.3–end W).
  No zoom transitions, no flashes: the size change *is* the transition, and each new shot brings a new graphic.
- Measured loudness -14.4 LUFS; light music bed under the voice, soft whoosh/pop on each graphic.

**Colour and type**
- One accent colour taken from the set: **cyan `#2EC4E6`-ish with a soft cyan outer glow**; white; dark
  navy-grey for text on white cards. One off-palette accent at the very end only (orange Instagram pill).
- Arabic headline: heavy rounded sans, cyan fill + glow, ~10 % of frame width per word, centred on the chest
  (y≈48–52 %). Secondary line: thin/light Arabic, white, ~⅓ the size, directly under or over it.
- Kashida (tatweel) stretching used as a design device: «بالتعامـــل», «عليـــه», «خبرتـــك».
- Latin brand word "ÉPOPÉE": large thin-medium geometric sans, white, wide tracking, bottom third.
- Huge **outlined/embossed 3D background words** ("100", "personal brand") in pale cyan glass, placed
  **behind the speaker** (she is matted in front), so the text depth reads in layers.

**Text motion (all calm, no bounce)**
- Headline word: types on letter by letter with blur, right-to-left (RTL) (≈2 frames/letter), glow settles in.
- Secondary text: **typewriter with a blinking cursor bar** («اذا بدك تبني اسم|», «لحتى يعرف|»).
- **Highlight bar reveal**: a white rectangle wipes across under the headline, then turns into a cyan bar
  with white text inside («بيبحث عنه», «اللي لازم تقدمه»), like a marker highlight.
- **White rounded pill card** pops up under the keyword with a small cyan "?" badge on its top edge;
  small grey line + bold dark line inside (Q&A / definition feel).
- Exits: fade + slight blur; most graphics are cleared on the next cut instead of animated out.

**Motion graphics / effects**
- **Hexagon frame**: a thin white-cyan glowing hexagon outline draws around the speaker's head, scales up
  slightly, then dissolves into dotted lines / tech nodes, fading after ~1 s (0.2–1.8 s, again at 5.0 s).
- **Frosted glass UI card**: a Google search bar slides/fades in with heavy blur → sharp, the query types in,
  then a **magnifying glass** slides across the text (4.7–6.9 s).
- **Glass lens bubble**: a big frosted circle rises from the bottom over the hands, the text inside
  («و طريقتك بالتعامل معها») is revealed line by line through the glass (12.0–13.3 s).
- **Corner shapes**: a pale white circle slides in at the top-right and a glass arc at bottom-left,
  framing the wide shot (13.8–16.2 s).
- **Curved panel split**: a cyan glass panel with a curved S-shaped edge wipes in from the left and frames
  the speaker in the medium shot; the brand name sits on it (16.2–20.3 s). Background words build up behind.
- **Glowing light stick**: a small cyan light streak/sword glows in her hand (a "magic" accent, 18.8–19.5 s).
- **End CTA**: orange rounded pill with Instagram icon + handle "epopee.ae" expands from a small bar at
  chest height, wide shot, holds to the end (20.5 s+), then fade out.

**What to take / weak points**
- Take: one accent colour pulled from the set, glow on the key word only, typewriter + highlight-bar
  reveals, glass (frosted) cards and shapes, big outlined words *behind* the speaker, cutting between two
  shot sizes instead of digital zooms, a CTA pill at the end.
- Weak: cyan text with glow loses contrast on the light parts of the wall (move it or add a soft dark
  backing); some secondary text is very small for phones; the orange CTA breaks the palette; text sits low
  on the chest in wide shots and sometimes crosses the hands. For this user, keep text white + yellow unless
  they ask for this cyan look, and keep everything in the Shorts safe zone.

## 23-arabic-warm-studio-orange-neon-pills.mp4 - NOT Joseph style (17.3 s, 720×1280, 30 fps, Arabic/Levantine)
Same brand family as 22 ("epopee.ae"), but warm: dark brown studio with warm practicals, speaker in black on a
cream armchair. The user chose this one over 22 ("forget that style, apply this one"). Accent = **orange**
(gradient `#F4A06A` → `#E8743A`), white text, warm glow. Measured -14.5 LUFS. Cuts alternate wide ↔ medium
(4.9, 7.5, 10.5, 13.4, 15.5 s); graphics change every 1.5–3 s.

**Graphics vocabulary (what comes and goes)**
- **Counter + radial dial** (0–1.6 s): big number counts up "2 → 20" (bold, orange-white gradient, glow) with
  small stacked words beside it («بعد / سنة»); an orange segmented ring/dial spins in behind it, then shrinks away.
- **White pill + orange badge**: white rounded pill with a heavy dark keyword («الطـــب», kashida), an orange
  circle with a white "+" on its top edge. Pops in with blur→sharp on the speaker's chest; holds 3–4 s.
- **Photo collage behind the speaker** (1.6–4.7 s): a grid of B-roll stills fades in on the wall behind her
  (she is matted in front), slightly blurred and warm-graded.
- **Vertical edge words**: words rotated 90° running along the frame edges («معلومات» up the right edge at the
  bottom, «مدرسة» down the top-left), inside tall frosted-glass rounded rectangles that slide in from the edge.
- **Invert flash transition**: 2 frames of a colour-negative (blue-white) image on the cut (4.87–4.93 s).
- **Thin title with kashida + bracket**: very thin, very wide white Arabic («طريقـــة») beside the head with
  a soft white glow; small bold lines above/below («بالتفكير», «بالتشخيص») and a glowing thin bracket "(".
- **Orange glow headline**: bold orange word with warm glow («مواقـــف») on the chest, small white line under it.
- **Orange semicircle**: a big orange half-disc rises from the bottom edge carrying a white line icon (book);
  white bold text runs **along its curved rim** («ما بتنعطا بالكتب») and slides along the arc.
- **Two-line white subtitle pill**: bold dark top line + small grey second line typed in, on the chest; thin
  white circle outlines (rings) drift in the top-right and bottom-left corners.
- **Orange speech-bubble tag** with a tail: grows from a small bar, then shows the Instagram icon + handle.
- **Neon wall text** at the end: words light up on the back wall like neon signs, letter by letter
  («خبرتـــك» white neon, «لاسم» orange neon, thin outline with strong glow), small white lines around them.

**Motion**: blur→sharp + small scale-up pops, typewriter for small lines, letter-by-letter neon, no bounce.
Sound: soft whooshes and UI pops on each graphic; music bed (the user asked for none in their own edits).
**Weak points**: orange on light skin/cream chair can lose contrast; very small second lines; the rim text
sits in the bottom UI zone of Shorts. For this user keep text in the safe zone.
