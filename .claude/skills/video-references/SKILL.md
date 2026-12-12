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
- **16:9 YouTube videos stay 16:9** (keep the source size; don't reframe to vertical unless asked).
- **Natural footage:** no colour grading, no light/contrast/"clarity"/sharpen adjustments, no tinted
  background glows unless the user asks. Edit minimally.
- **Minimal subtitles (ref 23 photo):** every spoken phrase, small (≈40 px at 1080p), white Morabba Medium,
  on a small dark translucent rounded box (rgba(0,0,0,.55), radius ≈10), bottom centre (y ≈ 848 of 1080),
  whole phrase at once with a 0.1 s fade/6 px rise. Text colour for graphics: take it from the video's
  own palette (Farzam video: website orange #EE7A3C).
- **Graphics palette = 80% harmony / 20% contrast with the footage** so it doesn't tire the eye: most
  graphics in the video's own colours (Farzam: orange #EE7A3C, gold #E3A24F, cream, charcoal), about a fifth
  in a complementary contrast colour (deep blue #2F62B5 / #4C86E0), with soft glows (not neon).
- **Look on request** (retouch / grade / sharpen): subtle and natural, colour neutral-to-slightly-cool
  (the user found warm too warm); crop out walls/bezels so only the monitor + speaker show.
- Keyword icon tray: top-centre, ~110 px tiles (not a small corner stack). Music audible but soft
  (~18–20 LU under the voice). Deliver big files as H.265 CRF 20 (≈ 33% smaller, same quality).
- Don't "correct" numbers the speaker says by guessing — show what the transcript says or ask.
- Keyword icons: glossy app-icon tiles (black wavy top, gradient body) pop in when the word is said, then
  shrink into a corner tray; at the call-to-action the footage fades into a motion-graphic page that
  gathers them with Telegram/website cards. Names lists (e.g. top-ranked students) as pop-up chips.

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

## 22-persian-purple-neon-two-speaker-kinetic.mp4 - NOT Joseph style (49 s, 352×624 IG download, 25 fps, Persian)
Persian dialogue reel ("why do some videos go viral?") cut between **two speakers on the same bar set**
(man in black suit at the counter, woman in a white hat). The user explicitly said: don't apply Joseph's
style to this one. (Ignore the small top-right Instagram icon + handle: download watermark.)
- **Look/grade:** warm amber bar + strong **purple/violet practicals** (neon "EXIT" sign), deep blacks;
  the woman's shots are pushed more purple from 26 s. A diamond-pattern counter front gives a dark lower band.
- **Cut rhythm:** speaker change every ~4–9 s (7.2, 12.8, 17.0, 22.4, 26.3, 35.6 s), framing alternates
  wide → medium → close; digital punch-in on the same take at 40 s.
- **Font:** Persian = a square, blocky geometric display face with rounded corners (Morabba Heavy/Black look);
  Latin ("20 K", "UPLOAD", handle) = tall condensed caps (Bebas Neue look).
- **Text style:** white only, two treatments: (1) plain white with soft dark shadow; (2) white with a
  **purple outer glow** (neon) when the line sits over purple light. Hook title on a **dark brown
  highlight box** per line (0–1 s and 36–40 s, "marker" bars behind each line).
- **Kinetic type block (main signature):** the top title is built **word by word, right-to-left**, into a
  justified stack where word sizes vary to fill the block ("چرا" huge, others smaller; keyword like
  «سناریو» bigger); a thin line icon (typewriter) is set **inline between words**. Block sits above the
  head, 3 lines, then holds for the whole shot.
- **Chest captions:** punchline in big two-line glow text over the chest («ویو هاش فرق داره؟»), blur-in.
  Single English power word ("UPLOAD") blurs in from soft to sharp in front of the body.
- **Graphics persist across cuts:** neon IG icons + «پیج نوشیدنی» + "20 K" labels stay in the exact same
  screen position when the edit cuts from her to him and back, so the cut feels like one continuous graphic.
- **Hand-driven motion:** the "20 K" label travels from its icon down to her raised finger, then to centre
  chest and scales up with glow while small lines «یه چیزی دیدن / دوست داشتن» type in above/below. An IG
  glyph pops out of his hand, then a white **brush stroke draws on/off** following his gesture (3–6 s);
  a white **line-drawn paper plane** appears between his hands at 38 s.
- **Rotoscope / depth:** IG post screenshots and stats cards appear **behind the speaker** (masked
  person in front, 2–6 s); the neon "EXIT" stays behind the title text.
- **B-roll insert (22.4–26.3 s):** stock clips graded **sepia/brown monochrome** with grain, scratches,
  horizontal film lines and vignette; big white centred subtitle («مثلا یه تبلیغ خاص» → «یه کمپین خاص» →
  «یا یک ویدیو بخصوص») with an outlined rounded-square "ویدیو" icon popping under it.
- **Transitions:** mostly hard cuts; a white 3D paper-cut letter shape flies in as a wipe at 6.3 s;
  **zoom/whip blur with double image** at 35.6 s; title exits with horizontal motion smear at 40 s.
- **Outro / CTA (43–49 s):** glowing "@HANDLE" with IG icon blurs in at chest, then the picture dims to
  ~25 %, a centred IG icon turns from white to the coloured gradient logo and back, small handle under it.
- **Sound:** -14.5 LUFS integrated; voice-led, phrase gaps fall near silence (no loud music bed).
- **Weak points:** low-res copy; title blocks with many sizes get busy and sit close to the top safe-zone
  edge; the 3D trophy/logo prop on the counter is distracting; purple glow conflicts with this user's
  white+yellow preference unless the set itself is purple.

## 23-arabic-cyan-glow-hexagon-search-card-minimal.mp4 (22.5 s, 720×1280, Arabic) - MINIMAL style
Studio talking head (white suit, cyan seamless, desk with stethoscope/camera); colours of all graphics are
taken from the set (cyan + white). Cuts at 4.9, 6.7, 9.0, 11.5, 13.5, 15.5, 21.6 s (alternating wide/medium).
The user's preferred example of a calm, minimal edit. `...subtitle-example.png` is the user's screenshot of
the subtitle look they want (16:9 Farzam channel video, glossy app-icon tiles «پایه9»/«تاپایه12»).
- **Glow text:** heavy Arabic sans, pale fill + cyan outer glow, appears by an RTL write-on / soft fade,
  key word large with a smaller line under it.
- **Line hexagon** drawn around the head (behind the speaker), thin glowing stroke, slow drift.
- **Glossy white search card / pill** (Google-style search box, rounded 30 px, soft glow) with a round
  badge ("?") overlapping its top edge; text types in.
- **Highlight bar:** a white box wipes in right-to-left, then turns into a cyan gradient bar with white text.
- **Giant outlined number** ("100") behind the speaker (rotoscoped), glass-like fill; glow word in front.
- Frosted-glass arch panel with text inside; frosted circle/curve shapes as transitions (wipe across cut).
- Lower-right brand strip ("ÉPOPÉE" + light Arabic line), ghost outlined word ("personal brand") behind
  the head; ends with an orange Instagram handle pill.
- Motion: soft expo ease-out, blur-to-sharp, no bounce; one graphic per sentence, the rest is clean footage.
- Weak points: some graphics sit over the face area; glow text gets busy over bright backgrounds.
