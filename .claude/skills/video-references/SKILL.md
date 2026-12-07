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
- **Narrated story / history motion graphics** (voice-over driven, no talking head on screen): the user
  wants the **vintage archival collage style of reference 22**, not the Joseph style. In that style the
  text is ink-black / cream + one muted red accent (the reference's own palette) instead of white+yellow.
  Use at most 1-2 fonts. The user generates the photo-real images themselves: give them prompts in one
  fixed style instead of inventing assets.
- **Image-based motion graphics: use a 2.5D camera + null objects + rotoscoping, and verify text
  placement** (user request). Per scene: eased camera move (dolly/pan/slight roll) with the background
  plate far, the rotoscoped subject (rembg `isnet-general-use`, `birefnet-portrait` for people; clean
  plate by inpainting) in the middle and the text group (parented to a null that drifts) in front; text can
  sit *behind* a subject (e.g. a big year behind a person). Run an automated text QC: every text box
  inside the safe zone and not covering the subject matte (see `output/who-owns-you-project/qc.js`).
- **Collage pieces must not feel like a slideshow ("images one after another + zoom + text")** (user
  feedback). Treat scenes as one continuous canvas moved by a camera rig: whip pans with real motion
  blur (and camera roll), paper-tear reveals, polaroid match-cuts that the camera pushes into, push-throughs;
  stamps that slam with camera shake. Put text ON backgrounds: per-word paper scraps, curved 3D paper
  ribbons, dark brush-stroke chevron badges, torn/burnt strips, typed paper slips, red ink stamps, flip-book
  counters, giant words behind the subject. Add rotoscoped real objects that enter with motion blur and
  sway (Pinterest can't be fetched; use the Met Museum Open Access API — CC0 — then rembg). An ink line-art
  (XDoG) version of a subject can draw on before the photo fills in. Engine: `output/who-owns-you-project/index.html` (v4).
- **"$10 edit vs $225 edit" comparison template (ref 23)** — when the user asks to put a finished edit "in this
  template": light-grey studio backdrop, the raw/original video in a small card (front, lower-left, label "$10 edit"),
  the finished edit in a big card (right, label "$225 edit"), both in sync on the edit's audio; bold sans labels
  (Inter Display Bold, tight tracking). Builder: `output/who-owns-you-compare/build.py <raw> <edit> <out>`.
- **Polish checklist for collage reels** (from user feedback on v4→v6): one shared paper texture + grade on
  every image; write text *on* objects in the photo (paper, book page) instead of floating boxes; make people
  alive (head/body split, slow head turn, breathing); no backgrounds behind quote lines; transitions = smooth
  directional blur / zoom blur / real paper tear (never ghost copies); every photo gets depth parallax
  (Depth Anything V2 depth map → WebGL displacement); small life in each image (candle flicker, light beam
  + dust motes, curtain sway, haze, ticking hands, running sand); only ~3 text roles (typewriter narration,
  paper scraps for key phrases, red stamps for numbers/verdicts; plain serif for quotes); hook card on frame 0
  and a seamless loop back to it; real historical prints (public domain) to explain the story; foley for every
  action (tear, pen, stamp, pin, tick).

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

## 23-cheap-vs-pro-edit-comparison-two-cards.mp4 (26 s, 720×1280, English) - "$10 edit vs $225 edit" side-by-side
**Format:** one static layout for the whole video, built to show editing value. Seamless light-grey backdrop
(≈238 grey centre falling to ≈204 at the corners, like a studio sweep). No camera moves, no transitions between layouts.
**Layout (at 720×1280):** big card x 271–658, y 267–956 (9:16, ~8 px corner radius) with "$225 edit" centred above it
(baseline y≈250, ~52 px); small card x 61–312, y 576–1023 (9:16) in front, overlapping the big card's lower-left edge,
"$10 edit" above it (baseline y≈563, ~38 px). Soft drop shadows. Labels: black bold grotesque sans (SF/Inter Display
Bold), tight tracking, lowercase "edit".
**Content:** small card = the raw talking-head take (no captions, no b-roll); big card = the same moment fully edited
(yellow-highlight captions, UI mockups like LinkedIn/iMessage, dark bubbles, b-roll, kinetic words). Both play in sync on
one audio track, so the eye compares them second by second.
**Sound:** the edited version's mix.
**Weak points:** labels never change; the small card can show black when the raw take is cut; tiny text in the big
card is hard to read on a phone.

## 22-vintage-archival-collage-history-story.mp4 (40 s, 720×1280, English) - vintage archival collage
"The zipper was invented in 1851…" - a voice-over history story (no presenter on screen) told as a
**photo-real sepia collage**: every sentence (~2.5 s) is a new tableau. Given by the user as the style for
the "Who Owns You?" (Baldwin IV / Ivan Ilyich) motion graphic. Contact sheet `22-….sheet.jpg`.
- **Look:** AI-generated photo-real scenes and objects in a 19th/early-20th-century archive mood: weathered
  wood desks, green felt, aged cream paper, old books, polaroid/cabinet-card portraits with handwritten
  captions, patent drawings, newspaper clippings pinned with red pushpins and red string, oil lanterns,
  period portraits of people standing at a desk. Warm sepia grade, heavy dark vignette / spotlight pool
  on the subject, light film grain, dust.
- **Typography (2 fonts):** a **typewriter** face (Courier/Special-Elite-like, years and plain lines,
  e.g. "1861", "sound it made.") + a **bold old-style serif** (Bookman/Merriweather-Black-like,
  e.g. "a rubber boot company called", "Still nobody cared."). Colours: ink black, cream, and **one muted
  red** (#A8322D-ish) for the key word/year ("1893", "cared.", "project"). Text sits **on torn paper strips,
  luggage tags, tickets, book pages and badges**, or is printed straight onto the paper/wood.
- **Layout:** one hero object/person per beat, centred; text above it in the top third; frequent overhead
  (top-down desk) shots vs. straight-on portraits.
- **Motion:** slow push-ins; elements slide/drop in with soft blur; words type on letter by letter or pop
  word by word; a hand writes the year on a ticket; book pages flip through years (1861 → 1886 → 1911 → "70"
  on the cover); ink line-drawing (hand holding a bulb) draws itself on; paper strips unroll; a label turns
  into a stamped badge; torn-paper / blur dissolves between tableaux; a ZIP sign swings in. No hard flashes.
- **Sound:** VO dominant (-14 LUFS), soft period music bed, paper/typewriter/whoosh Foley on reveals.
- **Weak points:** some text is small and low-contrast on busy paper; the "World War I" card is washed out;
  a hard sales CTA at the end.
