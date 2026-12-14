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
- **Text colours: white and yellow only** (yellow `#FFD60A`). No neon, no red/green/cyan text.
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

## 22–25 - "Neon glow" Persian talking-head series (NOT Joseph style)
720×1280, 30 fps, Persian, one creator, four reels in one style. The user asked to learn this style as a
style of its own: **do not mix it with, or call it, the Joseph style.**

| ref | file | length | story |
|---|---|---|---|
| 22 | `22-persian-neon-glow-brand-3-steps.mp4` | 42.8 s | from filmmaker to brands: 3 numbered steps (content → professional → connections), ends on a profile-card CTA |
| 23 | `23-persian-neon-glow-wrong-place-consistency.mp4` | 73.5 s | "consistency in the wrong place = failure": brick-wall metaphor, ✗/✓ list, a 1-month day-off offer, error-rate ending |
| 24 | `24-persian-neon-glow-camera-mistakes-hook.mp4` | 23.8 s | "before buying a camera": 3 mistakes, ends on a "comment the word ‹camera›" keyword CTA |
| 25 | `25-persian-neon-glow-percent-ladder-checklist.mp4` | 68.7 s | a 30% → 20% → 10% → 3% → 1% ladder of who succeeds, then a 4-item checklist offer + profile CTA |

### Look and set
- One locked-off A-roll per video (a chair or sofa, black T-shirt, deep **cyan-blue** back wall, a warm bulb
  practical top-left). Dark, contrasty grade with skin kept warm, and a vignette. Every variety beat is a
  **digital punch-in** (≈100 → 115 → 130 %) at the start of a new line, never a second camera.
- The speaker's **black T-shirt is the graphics canvas**: all text and UI sit at chest height,
  y ≈ 45–60 % of frame, centred. Nothing goes in the lower third.
- Big **background graphics live behind the head** in the blue wall area (top right): a huge chrome/neon
  step number "1 / 2 / 3" framed by a glowing arc (22), a big gold italic "30% / 20% / 10% / 3% / 1%" in a
  dark rounded plate (25), a neon clipboard, a "100%" in red neon, "SUCCESS" in gold serif. They change on
  each chapter and stay until the next one, so the background tells the viewer where they are.

### Typography (the core of the style)
- Heavy Persian sans (Peyda/Yekan-Bakh-ExtraBlack-like) for the key line, regular weight for the line above.
  A stack is usually: **small white kicker** → **big glowing keyword line** → small grey/white tail line.
- **Colour = meaning, with a glow**: red neon for wrong/danger/failure ("تو جای اشتباه", "علت اصلی"),
  cyan/blue for right/correct ("درست"), yellow/gold for the important positive keyword, green only for ✓
  and growth icons, white for everything else. Each coloured word has a soft outer glow of its own colour
  (bloom, ~15–25 px) and often a darker inner stroke.
- **Kashida stretch** (ـــ) inside keywords for rhythm and emphasis: "قـــرار نیست", "میخـــوام", "آنالیـــز",
  "اگـــر بدونی", "کـــارمیکنه".
- **English ghost word** in a thin script/italic (Garamond-italic or handwriting) laid behind or under the
  Persian keyword in red, low opacity: "successful", "Very important", "Brand", "idea", "ERROR RATE",
  "camera" (outlined), "CHECK LIST". It's a texture, never something to read.
- Highlight bars: a short red or dark rounded rectangle behind a subline ("با برند های کوچیک دیگه!",
  "و پولی نداشتن برای خریدلنز").
- **Pills / chips**: small rounded pills for keywords and options (blue gradient "استمرار / تلاش", dark
  outlined "باکیفیت / بااستمرار", gold-text "جدید / بروز / ترند"). They pop in one after the other.

### Text motion
- Words build **one by one in sync with speech** (the line grows as he speaks), each word a 3–5-frame
  blur + scale-from-~90 % + fade-in. The keyword line lands last, bigger, with a glow flare that settles.
- A new line pushes the old stack **up and smaller** (the previous line becomes the kicker) instead of
  replacing it: the text block keeps growing to 3–5 lines, then is cleared all at once on the next idea.
- Exits: quick blur-out or a **motion-blurred whip** sideways together with the camera punch; the
  "hard reset" between sections is a full-frame flash.
- Glitch accents on negative words: RGB-split / scan-line jitter for 2–4 frames on red neon words.

### Motion graphics (UI elements that come and go)
Every concrete noun in the script gets a small graphic **under the text block**, popping in on the word:
- Numbered **circles 3-2-1** (gold neon ring, white number) and a **dark glass bar with 4-3-2-1 yellow
  squares** (checklist), built right-to-left (Persian order) with a stagger of ~4 frames.
- Neon line icons in rounded glass tiles: eye, graph-up, graduation cap, people, calendar, film strip,
  brain, walking man, location pin. Green = good/growth, red = problem, orange = neutral.
- ✗/✓ list: dark glass pills with a red ✗ or green ✓ chip on the right side; a "مثلا:" list with green
  ✓ boxes joined by a thin bracket line drawn on.
- Diagrams: person ⟶ dashed line ⟶ Apple logo (with a red ✗ on the line) for "you can't reach a big brand
  directly"; a **dashed progress line** under a walking-man icon that fills red; a timeline line with a
  start/end pin that a green ✓ walks along; a calendar whose day gets ticked.
- 3D emoji/props that fly in from the sides at head height: cameras, alarm clock, Instagram logo,
  chrome "!" and "?" marks, thumbs up / thumbs down, a burning fire, a sun, a location pin, a blue brick wall.
- **Profile-card CTA**: a dark Instagram-style profile card (avatar, name, posts/followers/following,
  Follow + Message buttons) rises from the hands at the end, and a hand cursor taps a button.
- Graphics often appear to come **out of the speaker's hands** (start small at the hand position and grow
  to their place), so the gesture "hands it" to the viewer.

### Transitions
- Full-frame **colour flash** (pale yellow, white, or red-tint), 2–4 frames, at the chapter changes.
- **Pixel/mosaic wipe** (green or blue squares) across the background on a new step.
- **Zoom-blur / whip** with heavy motion blur for 3–5 frames, combined with a punch-in.
- **Negative/inverted** frame (cyan-white negative) for 1–3 frames as a hit, often with a flash.
- Hook-to-body switch in 24: a black-and-white halftone hook shot, a red-tinted zoom-blur "START" frame,
  then the colour main shot — the colour coming back marks the start of the real content.
- Coloured light leaks/glows that sweep in from a side (green, red, magenta) on emotional words.

### Storytelling structure
1. **Hook in the first 2–3 s** with the promise or the pain, written big: "اگه قبل خرید دوربینت…",
   "میخوام بدونم کی گفته…", "از فیلم بردار به برند…".
2. **Numbered body** (3 steps / 4 items / a percentage ladder). The number lives large in the
   background while the steps are explained, so the viewer always knows how far along they are.
3. Each step: statement → example ("مثلا:") → a short visual list or icon row → a punchline line
   in red or yellow.
4. A **twist or reframe** near the end ("علت اصلی…", "ولی نمیدونی تا اون شب…").
5. **CTA**: a profile card or "comment the word X" with a small pill label. The ending is quick; the last
   frame still holds the CTA.

### Pace and sound
- A new visual event every ~0.7–1.5 s; text is on screen almost all the time.
- Integrated loudness of every one: **-14.1 to -14.3 LUFS** (the Instagram/Shorts target). Voice-led.
  Treat each pop, flash and whip as a cue for an SFX (whoosh, pop, glitch, ding) like in the other refs.

### Weak points / what not to copy blindly
- **Colour conflict with the user's standing rule** (text white + yellow only): this style uses red, cyan
  and green text. Use it only if the user asks for this style; otherwise keep its layout and motion but
  map red → white with a dark highlight bar, cyan → yellow.
- Too many elements at once at times (5 lines + pills + icons + a background number); the lower text lines
  get small (≈ 22 px on 720 wide) and hard to read on a phone.
- Overlapping ghost English words sometimes make the Persian keyword harder to read.
- Some emoji/3D props (thumbs, fire, alarm clock) feel template-like next to the clean neon UI.
- Hard cuts at the very end of 22/23 without an outro beat.
