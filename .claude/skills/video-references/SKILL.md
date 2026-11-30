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
- **One or two fonts at most** per video. For English podcast reels the proven pair is a heavy condensed CAPS
  grotesk (Barlow Condensed ExtraBold) + a serif italic (Newsreader / Libre Baskerville Italic) — see refs 03, 07–09.
- **Black text card**: words arrive one by one, first faded (grey), then turn white when spoken — never all at once.
- **Colour grade every edit** (filmic contrast, teal shadows / warm highlights, slightly lower saturation; skin natural).
- **Music**: when the user supplies a song, use only instrumental parts (or separate the vocals with Demucs
  htdemucs); put the drop / strongest downbeat on the punchline.
- **Strong hook**: open on the question itself with text already on frame 0; the answer within ~4 s.
- As a "super professional editor": study the references' text entry, text animation, text style and font use in
  detail before building, and write the analysis down (example: `output/advice-reel-project/STYLE.md`).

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

## 03–09: one podcast moment, seven editors (English, Instagram)
Six of these cut the **same** moment from the user's podcast raw (host: "What's the best piece of advice you've ever
received?" → guest: "Don't chase p\*ssy."), so they compare text treatments over identical footage. 05 is a
different video by the same school. Full analysis + the rules applied: `output/advice-reel-project/STYLE.md`.

- **03-mixed-serif-sans-stack-texture-fill** (16:9, 12.9 s): stack top-right — thin serif italic kicker → huge
  geometric caps → bold lowercase → serif italic "of" → caps with video-texture fill. Answer in pink caps. Logo card.
  Weak: faint first frame, colour fill a bit gimmicky.
- **04-minimal-small-subtitle-logo-outro** (9:16 letterbox, 9.5 s): tiny centred lowercase subtitles only. Weakest —
  no hook graphics. Logo end card.
- **05-vertical-ugc-word-captions-ui-broll** (9:16 full bleed, 55 s): 1–2 words at a time, white bold sans in the
  centre, numbers in green with a counter, emoji/logo stickers, UI screen B-roll; a cut every 1–3 s.
- **06-plain-lowercase-subtitles-whip-transition** (16:9, 14 s): plain small subtitles, one whip-pan blur between speakers.
- **07-condensed-caps-black-card-stack** (16:9, 14.7 s): condensed caps slide up into place with a small serif
  kicker; **hard cut to a black card** where the coming words wait in grey and turn white as spoken (pattern interrupt
  in the first 3 s). Ends on unrelated B-roll.
- **08-heavy-stack-serif-italic-accent** (16:9, 8.9 s) — **best hook**: huge heavy sans stacked in the space beside
  the head, each new line overlapping the one above with a soft shadow; "advice" switches to a big serif italic;
  answer "DON'T / CHASE / P\*SSY" in condensed caps. Words appear on the syllable with a 3–5 frame pop. Logo card.
- **09-split-word-captions-serif-punchline** (9:16 letterbox, 9.9 s): small bold words placed left/right of the
  speaker; the emotional word ("advice", "p\*ssy.") becomes a large serif italic. Logo card.

Shared rules: two fonts with two jobs (caps = meaning words; serif italic = small connectors / big emotional word);
white text, one accent colour at most; words enter exactly on the spoken syllable; tight overlapping stacks; no text
on reaction shots; text hard-cuts with the picture; censor in text, not audio.
