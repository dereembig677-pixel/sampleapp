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
  no gimmick widgets (padlocks, power meters, thermometers, badges). Exception the user asked for:
  a word that is being negated («نه خلاصه / نه تفسیر») gets a **red X drawn over it, then it cracks
  diagonally and the halves drift apart and turn grey** - not a strike-through line.
- **Subtitles must be exactly in sync.** For Persian, Whisper word timestamps are not accurate enough:
  transcribe with Whisper large-v3 (with a domain vocabulary `initial_prompt`), correct the text by
  context, then CTC force-align with `jonatasgrosman/wav2vec2-large-xlsr-53-persian`. Split subtitle
  lines by meaning (2–4 words), hide them during pauses.
- Listen to what the user literally asks for: "بکس/box" in a mechanic context = socket wrench, not boxing.
  Ask or check context before picking a pun-based interpretation. Car names/labels: use what the user says.
- Persian text: correct RTL, ZWNJ (half-space), Persian digits. Fonts the user supplies (licensed, never
  commit them; the container is wiped, so ask for them again at the start of an edit if `fonts/` is empty):
  **Peyda** ExtraLight / Light / Medium / Bold / Black for kickers, pills, UI cards and body text, and
  **Morabba** Bold / ExtraBold / Black / Heavy - **Morabba Heavy for the big glowing keywords**. Both support
  kashida. Vazirmatn (free, OFL) only as a stand-in when they are missing, and say so.
- Never use Gemini / Nano Banana for any asset.
- **Never put text or graphics over the speaker's mouth.** Keep every text/graphic ≥ 60 px clear of the
  mouth (detect the face per frame, derive the mouth box, check it in QC on every frame - dark scrims included).
  Text goes in the head-room (may sit behind the head via the matte) or on the chest below the chin.
- **Sound effects and music: use the user's Google Drive library first** -
  https://drive.google.com/drive/folders/1CZNJ5AMNTsUPbCAW0iB2oo9Y5j9d2DCm (`sound/sfx`, `sound/music`; packs such as
  "UI SFX ( CUTFLOW )", "SFX_UI", "Background tracks"). List with the Google Drive connector; download each file with
  `curl -L "https://drive.usercontent.google.com/download?id=<id>&export=download&confirm=t"` (big WAVs don't fit
  through the connector). Measure each sound's onset/peak before placing it. Never commit these files.
- **No colour grade by default.** The user had the grade removed ("remove the colour grading you did"):
  keep the footage's own colours. Clean-up is fine and wanted (denoise, deband, Lanczos scaling,
  detail sharpening) - it changes quality, not colour. Ask before any look/grade.
- **No background music unless the user asks for it.** Use **targeted SFX**: one sound per real on-screen
  event (keyword lands, pill pops, message sent, wrong/right moment, brand turn, checkmarks, typing, send),
  matched in character; nothing on plain hard cuts, no clusters. ~1 cue per second at most.
- **Motion-graphic sections stay on the speaker's own background.** Don't switch to a separate designed
  page. Build a clean plate of her room (speaker removed), shrink the speaker into the lower part of the
  frame with a smooth transform (her room stays put), play the graphics above her, grow her back after.
- **Words behind the head must read clearly**: big (≈190–205 px Morabba Heavy on 1080×1920) and high
  (centre ≈ y 400–415), so most of the word clears the head; kashida run centred behind the head; the light
  kicker line sits above (≈ y 275).
- **Graphics near the head in the hook track the head** (position + scale), so they feel attached to her.
- **Always raise the picture quality** (clean-up pass + maximum-quality frames + ~15 Mbps H.264 High,
  BT.709 tags) - the user's phone footage is low-bitrate.
- Product videos: take the brand accent from the product (logo in the footage or the website); text is
  white + that accent. Show the first ~5 s for approval before editing the rest when the user asks.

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

## 22-arabic-warm-orange-glow-titles-pills.mp4 (17.3 s, 720×1280, 30 fps, Arabic/Levantine)
Female presenter on an armchair in a dark, warm studio (plants, practical lamps, black backdrop), one
locked-off take; every bit of variety comes from **smooth digital reframing + graphics**. A new
graphic beat every ~1.5–2 s, one graphic system on screen at a time (each one clears before the next).
Studied at 30 fps; contact sheet `22-….sheet.jpg`.

**Colour grade.** Warm teal-less "candle-light" look: crushed blacks with lifted shadows to brown
(`#2A1D17`-ish), warm highlights on skin and lamps, low saturation in the background, strong vignette.
Average frame ≈ `#714932` (rgb 113/73/50). Background lamps bloom/glow. One accent colour across all
graphics: **orange gradient** `#E0944E → #F7A561 → #FFB97D` (dark-orange bottom-left, peach top-right).
Ends with a fade to black (~0.5 s).

**Camera / zoom.** Single take, cropped at 4–5 scales (wide full-body ↔ medium waist-up ↔ tight
chest-up). Pattern: *hard cut* to a new scale on a new sentence, then a **slow continuous push-in
(~3–6 % over 1.5–2 s, linear/ease-in-out)** while the graphic is on screen; occasionally a slow pull-out.
No whip zooms, no shake. Frame 0 opens tight then cuts wide at 0.1 s (attention hook).

**Typography (all RTL Arabic, rounded geometric sans — e.g. a Peyda/Kalameh-like ExtraBold + Light).**
- *Glow-title system* (used 4×: «بعد 20 سنة», «طريقة … بالتفكير / بالتشخيص», «مواقف / علمتك اشياء»,
  «بيعيش لاسم اونلاين»): one **huge keyword** in extra-bold, either in orange gradient or white, with a
  **soft outer glow/bloom** (like lit neon in the warm room), a long **kashida stretch** (طريقــــة,
  مواقــــف, لاســــم) so the word spans the frame width, plus a small light-weight kicker word above-right
  and a tail word below. Placed in the head-room (y ≈ 120–420 of 1280) or across the chest; the keyword
  sits **behind the speaker's head** (subject matte), the small words in front.
- *Entrance:* letter/word **mask-wipe right→left (reading direction) with blur-to-sharp**, ~8–12 frames,
  expo ease-out; the kashida line "draws" outward. Kicker and tail words follow with a **3–6 frame
  stagger**, small upward drift + fade. Numbers **count/roll up** (2 → 20) inside a thin orange **HUD
  arc/radial dial** that spins in around the head then dissolves.
- *Exit:* quick blur-out + fade (4–6 frames), or the whole layer is wiped by the next transition.

**Pill labels.** White rounded pill (full radius), black extra-bold text, soft drop shadow, a thin
glass/frosted outer ring; an **orange circle icon with a white "+"** perches on top (medical cue for
«الطب»). Entrance: pill **grows horizontally from a small capsule** at the chest (scale-X 0.2→1 with
blur, ~10 frames), text types/wipes in RTL after it. Second variant (≈ 9.3–11.3 s): white speech-bubble
pill «هذا هو المحتوى» with a grey light-weight second line that writes on word by word — a two-tier
subtitle. Third variant: **orange social handle tag** (Instagram glyph + `@handle`) with a little pointer
tail, grows from a thin line at the chest (11.4–13 s).

**Motion graphics.**
- *B-roll mosaic*: 3×3 grid of semi-transparent B-roll tiles (other creators' videos) fades in **behind/
  over the upper half** at ~30–40 % opacity, tiles slowly drift; the speaker stays readable through it.
- *Rounded vertical cards* (tall capsules with glass edge) slide up from the bottom-right and top-left
  corners carrying **vertical text** («معلومات», «مدرسة») — read like stickers on the frame edge, with
  motion blur on entry.
- *Curved text on a semicircle*: big orange gradient half-disc rises from the bottom-left with a line-art
  **book icon** (white stroke) and the sentence «ما بتنعطا بالكتب» running along its arc; the arc
  **rotates** as it enters (≈ 7.3–8.2 s), then sinks out.
- *Thin decorative circles*: hairline (1–2 px, ~40 % white/orange) circle outlines in opposite corners
  drift and rotate slowly during the bubble section — subtle "depth" filler.

**Transitions.** (1) **Negative / inverted flash** 1–2 frames (bright cyan-white inverted image) to end
the busy B-roll section and cut to a tight close-up (≈ 4.9 s, again at 5.1 s). (2) Hard cuts between
crop scales on sentence boundaries. (3) Graphic-to-graphic: old layer blurs out as new one wipes in.

**Sound.** Voice on top, a soft music bed underneath, and an **SFX on every graphic event**: soft
whoosh/swish for wipes and card slides (high-band bursts at 0.45, 0.6, 4.85, 5.6, 10.7, 13.55 s), low
"thump/boom" sub-hits on big title reveals (0.2, 2.6, 7.5–7.6, 9.0, 15.6 s), clicks/pops on pill grow
and counter ticks, a sharp whoosh into the inverted flash. Integrated loudness **-14.5 LUFS**.

**Weak points / don't copy blindly.** Orange text clashes with this user's white+yellow rule (use the
system, swap orange → yellow `#FFD60A`, or keep orange only for shapes/icons if the user agrees);
the 3×3 B-roll grid gets cluttered and lowers face contrast; vertical text on the edge cards is hard to
read and sits outside the Shorts safe zone; the semicircle and edge cards break the y 250–1420 safe zone
too; second-line grey subtitle text is very small for phones; very busy first 5 s.
