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
- **Use the Instagram Reels safe zone as the criterion** (user, Dec 2026; replaces the YouTube rule): on 1080×1920 keep all text and key graphics inside x 60–940, y 220–1500 (top 220 px = Reels header, bottom 420 px = caption/username/audio, right 140 px = like/comment/share column). Check every QC still against this box.
- **Retention density, but no clutter** (user, Dec 2026): "a bit more crowded" means meaningful extras only - an icon/sticker tied to a key word, a clock ring for a time claim, an active ending (CTA + labelled example comments) that runs to the last frame. The user REJECTED as unnecessary: top progress bar/timeline, spark bursts, ambient bokeh particles, decorative mini-chart stickers, and sound effects (pops/ticks/dings/whooshes/impacts) - keep the mix to voice + music only unless asked. Never cut the ending short.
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
- When the user says **"Don't use Joseph"** for a reference, analyse and apply it as its own style - do not
  mix in Joseph rules. For before/after showcase videos, study **only the AFTER (edited) card**.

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

## 22-persian-neon-blue-glow-explainer.mp4 - NOT Joseph style (51 s, 720×1280, Persian)
**Full frame-by-frame reverse-engineering + 28 reusable rules: the `neon-glow-style` skill**
([SKILL.md](../neon-glow-style/SKILL.md), [breakdown.md](../neon-glow-style/breakdown.md)). The summary below is the first pass.
A before/after showcase post (white→purple gradient frame, B&W "BEFORE" card, colour "AFTER" card,
editor tag pill). **Only the AFTER card is the reference** - a cropped copy is saved as
`22-….after-crop.mp4` (400×732). Persian woman, black T-shirt, seated in front of a window with blurred
palms/cars; a service pitch for a business app ("365": products, services, a business, online presence).
One continuous take, no cuts: variety comes from digital punch-ins every ~3–6 s (medium ↔ close,
a big close-up at the closing line ~46.7 s) and from a graphic on nearly every sentence. -14.1 LUFS.

**Colour/look:** colour-graded footage kept natural and slightly cool; the whole graphics system is
**electric blue neon** (`#2F6BFF`-ish core, cyan-white inner highlight, wide soft blue bloom) + white.
Black T-shirt is used as the "screen": almost all graphics sit on the chest, y ≈ 45–75 % of frame,
never over the face.

**Text tiers (3 kinds, chosen by line importance):**
1. *Plain subtitle* - small white bold Persian sans, single line, 2–4 words, on the chest; often with a
   thin dark translucent **glass pill** behind it (rounded, light top-edge highlight). Reveal: word by
   word / right-to-left wipe with slight blur; a light **sheen sweep** crosses the pill once.
2. *Neon keyword block* - the key word huge (2–3× subtitle) in a heavy display Persian font with a
   **neon-tube outline + blue glow**, kashida-stretched letters (راه حـــل, جمـــع), with small white words
   stacked around it in an interlock (small kicker above, small tail below: «یجا / جمع / شده»,
   «با / هزینه / خیلی کمتر از / اجاره مغازه», «حضورتو / آنلاین / کنی»). Reveal: glow flicker-on,
   blur→sharp, letters drawn in; exit: dissolve to blue haze/blur (not a hard cut).
3. *Glowing-underline line* - a white phrase with a second line written in blue glowing script beneath it,
   sometimes **curved along an arc** under the chin («که با قابلیت های / هوش مصنوعی»).

**Motion graphics (each one illustrates the exact sentence):**
- *Stacked checklist pills* (8–14 s): problems listed one by one - each glass pill + small 3D-blue icon
  (gears, worker, shop, handshake) flies in from lower-left with motion blur and tilt, then snaps into a
  neat right-aligned stack; when the list is done the whole stack **shatters/flashes out** and the big
  **"365"** neon number takes its place.
- *Neon number* "365" in outlined serif with glow, the following word written over it.
- *Triangle diagram* (20–23 s): "365" in the centre, white lines draw themselves to three corners,
  labels (محصول / خدمات / کسبوکار) with small 3D icons pop in per spoken word.
- *Numbered option circles* 1–6 (glass, green fill on the active one) with a **magnifying glass** that
  slides across and scans them, landing on 6 = "best choice"; green lens flare; dots collapse out.
- *Phone mock-up* (red iPhone with an app UI) slides up from the left edge beside the neon text.
- *Glass bubbles* (40–44 s): three frosted spheres with neon text + blue icon (محصولات و خدمات /
  وبسایت اختصاصی / پیدا کردن مشتری) float in one by one and bob gently; bubbles pop out.

**Transitions between beats:** no hard cuts; graphics hand off with blur-dissolves, glow bursts and
punch-in zooms on the footage timed to the start of a new idea.

**Storytelling:** problem → solution structure. Hook ("now let me tell you…") → "the solution to all
these problems" → list of problems (stacked pills) → one app solves it (365) → what it covers (triangle) →
AI helps you compare options (magnifier) → cheaper than renting a shop → get online (phone) → three
benefits (bubbles) → "you don't need to go anywhere, everything in one place" (close-up close).
Each visual appears on the word it illustrates and stays only while that idea is spoken.

**Sound:** voice up front, light music bed, whooshes/pops on graphic entries; loud master (-14 LUFS).

**Weak points:** blue neon on a black shirt sometimes loses contrast and becomes hard to read at phone
size; curved/arc text and kashida-stretched words are hard to read; neon-only colour (no yellow) and
glow-heavy look conflicts with the user's white+yellow preference - adapt the accent colour if needed;
a few small labels sit low near the bottom UI zone; graphics density is high in the middle third.
