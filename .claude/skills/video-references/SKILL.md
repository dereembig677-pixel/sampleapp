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
- **Long-form YouTube tutorials (16:9)** (driving-tutorial brief, Dec 2026): the first 30 s (hook) matter most;
  no full Reels-style subtitles. Intro text = **thrown texts** that fly up from the bottom, hang, and fall back down,
  white / yellow with a stroke, only where needed. After the intro: copyright-free memes/reactions (Noto animated
  emoji, CC BY 4.0), SFX on real moments, background music only where it helps (hook, montages, outro), motion
  graphics / diagrams where they make the lesson clearer, colour grade + relight (lift dark shots), roto where useful,
  a tasteful **futuristic** feel (HUD brackets, scan lines, glitch only on chapter cuts). Do not use the Joseph style
  unless asked.
- **Feedback on the long-form v1 (Dec 2026) - do this from the start next time:**
  - Keep the intro in the **speaker's own order** (no reordered hook montage), with a **cinematic** treatment:
    letterbox, slow push-in, filmic grade.
  - **No jump cuts or punch-in zooms** inside an explanation, and never cut mid-sentence.
  - **Not crowded:** few texts, few motion graphics.
    - No Noto/"Android" emoji.
    - No pedal (brake/clutch/gas) HUD.
    - No title sting.
  - Text animation uses the **kinetic-typography** skill: smooth per-word thrown text, some **pop-up** texts.
  - Text boxes are **clean glass UI**: frosted blur of the video, light tint, hairline edge. No dark pills.
  - Explanatory motion graphics go **full-screen on the user's light background**:
    `radial-gradient(circle at 50% 40%, #F8F6F5 0%, #F0EFEB 100%)`.
    - Palette there: ink text `#1C1C1E`, muted `#7A766F`, white cards with soft shadows, yellow `#FFD60A` accent.
    - Never a dark "blueprint/robotic" palette.
    - When the speaker mentions viewer comments, rebuild an **accurate YouTube comments UI** there.
  - Chapter titles must look premium. Look at Pinterest-style references first, e.g. a glass card with a
    per-word mask reveal.
  - Transitions:
    - **multi-colour TV glitch** only at real section changes;
    - smooth zoom-blur elsewhere.
  - SFX **soft and carefully chosen**: smooth whooshes and pops, no beeps, error tones or hard hits.
- **Long-form v3 (Dec 2026) - SUPERSEDES the long-form v1 feedback above for these driving tutorials:**
  the user said "completely forget" the earlier edit and gave **reference 22** as the style to follow,
  "especially the first 30 seconds".
  - **No colour grade, no relight, no light/colour adjustment.** Keep the footage as shot.
  - Hook = ref 22 opening: pink duotone blurred push-in, giant kashida-stretched greeting words *behind* the
    rotoscoped speaker (white / white / red, magenta glow), then a zoom-blur flash into the normal shot.
  - Sparse **white bold phrase subtitles with a soft dark shadow**, bottom, slide in with motion blur (no box,
    no glass). Big chest keywords on emphasis. Red is allowed here because the reference uses it.
  - **Punch-in zoom cuts** (wide ↔ close) on the continuous talking-head take are wanted in the intro.
  - Viewer comments = **dark-theme YouTube comment cards** over a heavily blurred speaker (diagonal cascade, then
    single large cards), white flash back to the speaker. Warm orange light-leak flashes on some cuts.
  - Body: sparse white captions on the POV, rounded floating PiP card over a blurred frame for close details,
    a "please stand by" TV card at the POV→talking-head switch, dark YouTube video sheet + subscribe button outro.
  - Continuous soft music bed under everything + short soft SFX.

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

## 22-persian-driving-longform-pink-hook-comments.mp4 (16:9 long-form, Persian) - long-form tutorial style
Screen recording of a Premiere Pro program monitor (cropped to the monitor, 500×280 upscaled) playing the same
instructor's next episode (roundabouts). Also `22-...premiere-timeline.jpg` (the timeline: V1 footage, V2–V5 graphics,
SFX + music tracks). Sheet = first 30 s.
- **Format:** 16:9, talking head in the car (driver seat, camera on the dash) + POV + drone B-roll.
- **First 30 s (the part the user cares about most):**
  - 0–1.3 black → pink/magenta **duotone**, blurred, slow push-in on the car interior.
  - Three giant words appear staggered (~0.1–0.3 s apart), stretched with **kashida (ـــ)** to near full width,
    placed **behind the cut-out speaker** (roto): "دوستــــای" white + magenta glow, "چطــــور" white, "کلــــیپی" red.
  - ~2.2 s: zoom-blur/bright flash into the normal (ungraded) shot. First subtitle slides in with motion blur.
  - **Punch-in cuts** wide ↔ close every ~4 s on one take; chest keywords on emphasis words.
  - When the speaker mentions comments: **four dark YouTube comment cards cascade diagonally** over a heavily blurred
    frame (pop SFX each), then **single big comment cards** (with ⋮ menu) scale in on a dark blur, **white flash** back.
  - Warm orange **light leaks** on a couple of cuts (~13 s, ~27 s).
- **Typography:** bold Persian sans (Peyda-like), white, soft dark drop shadow, bottom-centre, 2–4 word phrases, no box.
- **Body:** POV with sparse white captions only on key phrases; drone B-roll; rounded **PiP card** floating over a
  blurred copy of the frame for details (speedometer etc.); vintage "PLEASE STAND BY" TV card on the scene switch.
- **Outro:** dark YouTube watch-page sheet (title, channel, subscribe), comments page, red subscribe button tap.
- **Sound:** continuous music bed low under the voice; whooshes on transitions, pops on cards, soft hits on keywords.
- **No colour grade**; footage looks as shot.
- **Weak points:** the hook roto has rough edges; a lot of dead air in the POV body with no graphics; light leaks are
  a bit generic. Keep roto clean and do not overuse leaks.

