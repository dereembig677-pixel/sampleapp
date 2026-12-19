---
name: video-references
description: The user's saved reference videos for short-form editing style (vertical reels/Shorts), with breakdowns of each one and the user's standing style preferences. Use whenever editing a talking-head reel, YouTube Short, Instagram reel or Persian/Farsi short video for this user, or when they say "like the reference", "use my reference style", or ask for subtitles, motion graphics or B-roll in their style.
---

# Video style references

**Standing rule:** every new reference video the user gives must be saved here (see `CLAUDE.md` at the
repo root for the steps: numbered copy + contact sheet in `references/`, a breakdown section below, new
preferences added, commit and push).

Reference videos live in `references/` (each with a `.sheet.jpg` contact sheet, 2 frames/s).
Persian editing playbooks with frame-by-frame analysis and rebuild recipes live in `playbook/`
(currently `Editing-Reference-Playbook-FA.md` for references 22–24, with an attachable checklist in section ۶).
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

## 22–24 - Apple-store reseller reels (Styles A, B, C) + Persian playbook
Three edited Persian talking-head reels from one Shiraz iPhone shop (720×1280, 30 fps, 26–28 s, −14 LUFS,
100 % A-roll, Instagram downloads `applestoreroyal_20261218_*.mp4`). None is a Before/After. The user said
"two" references but the Drive folder held three, so all three were studied. Full frame-by-frame analysis,
three rebuild recipes per style, comparison, reusable-vs-one-off rules and a task checklist are in
**`playbook/Editing-Reference-Playbook-FA.md`** (Persian). Annotated frames are in `playbook/frames/A|B|C/`,
and the frame-by-frame sheets are in `playbook/keys/A|B|C/`. **Read the playbook before using any of these styles.**

Shared family traits:
- Few cuts (4–6 shots) but a graphic event every 1–2 s.
- One big keyword or number per section, entering on the spoken word and held until the transition.
- A literal 3D prop for every number or time phrase (a flip calendar in all three).
- At least one layer behind the speaker (roto).
- Word-by-word white captions with one accent word; they rise 8–15 px and fade in over 3–4 f.
- Dark ~85–90 BPM beat 15–18 dB under the voice.
- Abrupt ending.

Shared weak points: tiny captions (22–32 px), safe-zone violations, broken Persian text animation and ZWNJ, several caption systems in one video, and 3-frame judder (likely a 50→30 fps conversion).

- **22 `22-applestore-price-hook-behind-subject.mp4` (Style A)**
  - Hook: three cash→instalment price pairs. Blue rounded ultra-bold digits drop in behind the head, then red glowing digits pop in right to left.
  - Camera: a 100→113 % push-in on «ولی» (but).
  - Transitions: an ~8 f white exposure flash in each speech pause, 5 times in total.
  - Captions: a liquid-glass pill; later bold captions are tracked to the chest, and the speaker's hand passes in front of them. The hook caption uses a Difference blend.
  - Ending: the address is 3D-tracked on the shop facade during a real camera walk-in.
  - Weak points: 8 type styles, a CTA that reveals left to right, and no SFX.
- **23 `23-applestore-typed-keyword-props-behind-subject.mp4` (Style B)**
  - Hook: dry voice with no music for 3.45 s. Red condensed-Didone `SHIRAZ` is typed letter by letter on the spoken word.
  - Keywords: `APPLE` is typed in blue with a red brush-script `royal` write-on. Keywords stay in front of the speaker.
  - 3D props sit behind the speaker: a calendar on "one month", a stopwatch on "24 hours", and money rain behind both the speaker and the counter.
  - Camera: only real moves, no digital zoom.
  - Transitions: all three cuts are 5–7 f zoom-blurs on the music kick, and the beat drops on the first cut.
  - Weak points: five caption looks and no SFX.
- **24 `24-applestore-street-walkin-tracked-3d-keywords.mp4` (Style C)**
  - Hook: a gimbal walk-in from the street with a lower-third block: `SHIRAZ` built letter by letter, a spinning 3D iPhone and a red caption pill.
  - Keywords: blue and gold extruded 3D words ("ولی اینجا", `Down Payment`, close-up `SHIRAZ`) are world-tracked and sit behind the speaker.
  - Transitions: light-leak flash cuts on sentence breaks. The first lands on the music drop at 9.33 s, followed by a 145→100 % settle zoom.
  - Sound: about 12–14 likely whoosh or pop SFX.
  - Weak points: captions 5–14 f late; the Persian pill builds last word first with unjoined letters; the "Down Payment" headline contradicts the "no down payment" message.
- **Conflicts with the standing preferences above:** these reels use red, green and blue text and literal widgets (calendar, stopwatch, money). Treat them as deliberate exceptions and ask before using them.
- **Used for:** `output/sink-box-styleC.mp4` (2026-12-19). Style C was the main style, with no Joseph style. The user chose **the reference palette (blue / gold / dark red)** for that edit. This is a **project-specific exception**, not a new standing preference: keep asking per project. Fonts were Yekan Bakh FaNum + Morabba. The build project and side-by-side QC sheets are in `output/sink-box-styleC-project/`.
  - Persian adaptations that worked:
    - Letter-pop runs on clusters split only at non-joining letters (e.g. «خط | و | خش»), so no letter ever shows unjoined.
    - Captions are pre-laid out, so the line never shifts as words appear.
    - Captions are 46–58 px.
