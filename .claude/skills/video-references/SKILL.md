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

## 22-persian-neon-glow-captions-blue-studio.mp4 (73 s, 720×1280, 30 fps, Persian) - NOT Joseph style
Persian motivational talking head ("success = consistent *correct* action, analyse it day by day").
One locked-off medium shot: speaker in black tee on a gaming chair, saturated blue back wall, one warm
globe practical top-left, dark foreground. **No B-roll, no full-screen scenes**: 100 % of the storytelling
is captions + small icons + background glows layered on the A-roll. The user explicitly asked to learn
it without Joseph.
- **Caption system (the core of the style):** centred block on the chest, y ≈ 520–720 of 1280
  (≈ 800–1100 on 1080×1920). 2–3 tiers per beat:
  1. small white setup line (regular/bold sans, soft white glow);
  2. **big extra-bold key line in neon red `#FF2A3A` (danger, mistake, failure) or neon cyan `#2EC8FF`
     (correct, solution)** with a strong outer glow of the same colour + slight dark shadow;
  3. small white/grey tail line, sometimes a handwritten script word underneath (English "successful",
     Persian handwritten note in green neon = advice/positive).
  Lines stack and accumulate during a sentence (up to 4 lines), then the whole block clears on the
  next idea. Kashida stretch (ـــ) used for emphasis: «میخــوام», «تــلاش», «آنالیـــز», «بـــه ایـــن سادگی».
- **Text motion:** word-by-word reveal right-to-left, each word fades in from ~0 with a light blur and
  a 2–3 frame white glow bloom (≈ 3–4 frames per word). Emphasis words get a **horizontal motion-blur /
  chromatic smear glitch** (2–4 frames) as they lock in. Exits: hard cut or quick blur-out. No bounce.
- **Pills / chips:** glossy rounded pills (blue gradient, white text) for key nouns («استمرار», «تلاش»);
  an outlined **glass pill draws its stroke first, then fills with red text** («بنانو، سیگاری انتخاب کن»);
  checklist chips: dark glass pill + red ✕ / green ✓ badge («آنالیز کردن ✕», «استمرار داشتن ✓»).
- **Icons & mini-graphics (≈ 1 every 3–5 s, all small, under/beside the text):** blue brick rows that
  stack up for "building a wall"; 3D emoji-style icons (thumbs up/down, map pin, sun, calendar whose
  days get ticked, walking-man / treadmill in a glass pill, row of orange app-style task icons popping
  in one by one, a hand cursor clicking a glossy blue button); a glass progress bar whose fill runs red
  under a walking figure.
- **Background-layer graphics (behind the speaker, on the blue wall):** huge neon outline words/numbers
  drawn as signage behind the head — red «100%», gold «SUCCESS», red «ERROR RATE» (outline font with
  glow, behind the person = speaker matte); pixel-grid colour glows that wash in (red for bad, green for
  good, yellow for "success"); a tall rounded side card «درصد خطا» that slides in from the left
  edge red then **flips to green**.
- **Transitions / effects:** full-frame **yellow light-leak / flash** (≈ 6 frames) at section changes
  (4.2 s, ~53 s, ~63 s); opening is a 2-frame inverted/white flash into the hook; digital punch-ins and
  a **zoom-blur whip** on an energetic gesture (≈ 9.8 s); occasional brief darken + vignette to refocus.
  Scene-change detector finds cuts every 3–10 s (jump cuts hidden by zooms/flashes).
- **Storytelling:** hook question (“I want to know who said effort/consistency = success?”) →
  myth-bust (“doing the right thing in the wrong place / wrong thing in the right place → 100 %
  failure”) → analogy (wall + bricks: look at the structure, analyse each row) → business application
  (analyse ✕ vs keep going ✓) → offer/advice (every 1 month, take a full day off, focus 100 %, review
  everything you did) → payoff ("success happens overnight, but you don't know how many mornings
  came before that night") → closing ("to me you must be like that builder — bring your error rate
  down"). Colour = meaning: red = wrong, cyan/green = right, yellow = success/energy.
- **Sound:** music bed + whooshes/pops on graphic beats; integrated loudness ≈ **-14.1 LUFS**.
- **Weak points:** red/cyan/green neon text breaks this user's white+yellow rule (translate to white +
  yellow `#FFD60A` key lines if reused, keep red only for ✕ badges); some captions overlap hands or sit
  slightly low for the Shorts safe zone; very glowy/thin script text is hard to read on phone; glitch
  smear and pixel-grid washes can feel template-like if overused; ends on a caption with no clear CTA.
- **What to take:** tiered accumulating captions on the chest, kashida emphasis, colour-coded meaning,
  glass pills that draw on, small 3D icons synced to nouns, giant neon keyword *behind* the speaker,
  light-leak flash between sections — a full style built with zero B-roll.
