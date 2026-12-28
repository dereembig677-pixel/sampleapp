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
- **Pixel-square hook effect** (approved look, motif of ref 01): chains of small square blocks run from point A
  to point B like a comet; each square starts turning pale the moment it lands (no hold), domino order, fast and
  smooth. Values: 60 px cells, 60 fps, A to B 0.42 s, appear 0.035 s, fade 0.36 s. **Colour always follows the
  edit's palette**, never fixed red. Skill: `pixel-square-hook`. Never over the face or text.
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
  Also supplied later: Morabba Light/Bold/ExtraBold/Black/Heavy and Peyda Bold/Black (headlines in Morabba,
  subtitles in Peyda Bold, card words in Peyda Black). At most two font families per video.
- **Nothing may cover the speaker's face** (text, stickers, scribbles, badges). Put hook graphics *behind*
  the subject with a person matte; keep labels on clear wall beside the head; run the face-overlap check.
- **No sound effects unless asked** - the user removed all SFX from the Dehnaad reel. Voice + quiet bed. [SFX rule replaced by MASTER WORKFLOW 5]
- List / keyword moments: premium, creative elements (frosted glass cards worked); flat glossy stickers
  looked cheap. Strike-throughs: hand-drawn marker strokes, not a thin line.
- Before building an effect: research it online, compare the edit with the reference side by side, and
  watch the finished render yourself to find bugs. Details: `edit-video/persian-motion-playbook.md`.
- Never use Gemini / Nano Banana for any asset.
- **Independent styles stay independent.** When the user marks a reference as its own style (e.g. ref 22,
  "Mahsa media"), apply only that reference's rules - never blend in Joseph's style, rules, presets or
  references, and never blend it into Joseph edits. A reference-specific palette (e.g. ref 22's orange/red)
  applies only when the user picks that style.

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

## 22-mahsa-media-warm-sticker-persian-talking-head.mp4 - independent style (52.7 s, 720×1280, Persian)
**Not Joseph - never mix the two.** A portfolio "RAW vs FINAL RESULT" showcase; only the FINAL RESULT card
is the edit (cropped copy: `22-…edited-card-crop.mp4`). Full frame-by-frame analysis, colour values, timeline
and 21 reusable rules: [`references/22-…breakdown.md`](references/22-mahsa-media-warm-sticker-persian-talking-head.breakdown.md).
- One garden talking-head take, re-cropped (medium / wider / tight CTA close-up); every reframe hidden in a
  6–18 f transition, each one a different type (light leak, doodle+glitch, glow bloom + defocus pull, fog,
  blur→white→3D, RGB split + liquid warp).
- Calm baseline (small white subtitles in a 50 % black feathered box, words fill right-to-left) punctuated by
  ~5 designed moments, one per script beat: orange "DANGER" sparkle sticker + orange grade wash; red
  monochrome blur + push-in for the false belief; cream/red kinetic stack for the reversal; glossy red diamond
  stickers for a spoken list + torn-paper strip; a cream 3D staircase metaphor B-roll; coral CTA headline.
- Type: heavy Persian display sans, 3 weights in one stack (Heavy keyword, Regular connector, oversized Light
  «تو»), **kashida strokes animated as drawing lines**; warm palette (orange, coral red, deep red, gold, cream).
- Sound: quiet music bed, only two sub-bass impacts (the reversal and the list climax), light whooshes.
- Weak points: visible morph-cut warp in the hook, some sticker words land 0.5–0.7 s late, a 10 s graphics-free
  stretch.
- **Applied** in the Dehnaad payroll reel (`output/dehnaad-reel-ref22-project/`). The user's corrections to this
  style: drop the SFX; replace the glossy diamonds with frosted-glass cards; put the opening headline and the
  sparkle stars behind the speaker; keep every label off the face; draw the strike-through as a two-stroke marker.


## 23-24 Shiraz shop reels
Rules: `shiraz-mobile-store-edit` skill

## 25-kadr-persian-spring-glow-font-qa.mp4 - Kadr style, independent (37.5 s, 720×1280, 25 fps, Persian)
**Not Joseph, not Neon Glow - never mix.** Full rulebook + working kit: **`kadr-glow-style`** skill («سبک کادر»); timeline and measurements in its `breakdown.md`.
Q&A reel: which font suits which kind of page. 4 s hook skit → 4 rounds of question / known answer / flaw / recommendation → comment CTA.
- Picture: teal low-key set, bottom fades to black. Question = tight and ~50 % exposure; answer = wider and full exposure.
- Layout: 2-3 line glowing block on the dark hoodie, light spill on the chest, text in front of the hands, never on the face.
- Typography: light white line + Black orange keyword; red = flaw; each font name is set in its own font; kashida on short words.
- Badges: green app icon = common choice, orange-brown = recommendation; white line icon on questions.
- Subtitles: designed blocks only, word by word RTL, hard-cut off; coloured words ~1 frame before the voice.
- Motion: one spring everywhere, 2.0 Hz / decay 3.0 per s (measured).
- Transitions: negative flash into questions, exposure pop or glitch into answers, vertical impact smear on recommendations, light leak on hook and CTA.
- Sound: bass bed from the first question, digital glitch hits on cuts and impacts, -14.1 LUFS.
- Weak points: «بین» typo, missing half-spaces, text to x≈980, white text over hands, strobing opening, clipping at +1.0 dBTP, abrupt end.
