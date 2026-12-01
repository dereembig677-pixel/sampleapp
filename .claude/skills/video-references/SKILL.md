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
- When the user supplies a reference package, follow its SKILL.md (here: `reference-led-visual-motion-editor`)
  but verify every visual detail against the reference video itself; the video wins over the text.
- Separate a reference's reusable rules from its one-off assets; adapt roles, never copy logos/identities.
- Prefer fewer, stronger motion events (one primary event at a time) over constant decoration.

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

## 03-warm-talking-head-yellow-ui-motion.mp4 (39.6 s, 1276×720 16:9, 29.97 fps, Arabic, -14 LUFS)
Delivered with the `reference-led-visual-motion-editor` skill package (SKILL.md + 119-page PDF).
Warm, dark talking head (amber lamp, cream outfit) alternating with short full-frame dark UI interludes.
- **Palette**: warm dark base, ONE loud accent (saturated yellow), white type. A blue badge only once.
- **Hook (0–4.8 s)**: low-angle handheld fly-in; white words arc in around her hand; small white micro-label
  «سر نجاح» above a huge yellow heavy keyword «BRAND» wrapped in a **design-tool selection box** (thin white
  lines + square handles) that draws on; at ~2.9 s a thick 3D yellow **ribbon** sweeps in from the right with
  motion blur, in front of the speaker but behind the text, and stays as a curve.
- **Subtitles**: heavy bold white Arabic, no box, soft shadow, centered lower third, phrase-based (2–5 words),
  **hard cuts** between phrases (no animation). They stay on top of UI interludes too.
- **Connector label** (7.8–8.9 s): yellow dot pops → thin line draws diagonally up → rule → name types on
  letter by letter (yellow name, small grey role). ~1 s total, small and quiet.
- **Glass card** (12.4–17 s): a 4-point white **glint star** flies in, then a frosted translucent card unfolds
  from the left edge (portrait, name, role, small copy, fine icons); face stays clear.
- **Dark UI interlude** (17.9–24 s): single avatar circle on near-black → expands into a pill with circles →
  tilts in 3D into a device card → flips into a dark 3D card «PERSONAL BRAND» with a small rising graph.
- **Badge reveal** (31.8–35.4 s): blue badge drops in with 3D tilt, then a heavy extruded white word slides in;
  the whole full-frame graphic then **shrinks into a rounded card and slides down**, revealing the speaker.
- **Persistent mark**: tiny yellow 4-point star top-right through the talking-head parts (brand-specific).
- **Easing**: clean expo/cubic ease-out entrances (8–14 f), ease-in exits, no bounce on captions.
- **Sound**: short broadband clicks/taps on text appearances, whooshes on ribbon/transitions, quiet bed
  (pause floor ≈ -42 dB), ends on a logo sting.
- Reference-specific (do not copy): star mark, compass logo, blue verification badge, Elon Musk / profile data,
  «PERSONAL BRAND» text, the exact ribbon shape.
