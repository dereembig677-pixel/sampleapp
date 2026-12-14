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
- Joseph style is opt-in only: when the user says "don't use Joseph", use the non-Joseph references
  (01, 02, 22–24) and the white + yellow rules above.
- **Exception - accent colours from the footage:** when the user asks for text/motion colours to follow the
  video's palette (e.g. the Topface reel), sample the accent from the set/products instead of yellow.
  Never change the footage's own colour or light in that case.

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

## 22-arabic-red-set-glass-pill-agency-ad.mp4 - NOT Joseph style (11.8 s, 720×1280, 30 fps, Iraqi Arabic)
A tight 12-second agency ad ("Magic Frame": "Doctor, don't worry about content, filming, promotion -
we handle your social media, you focus on your patients - message us now"). One talking head on a stool,
red studio with window-blind light shadows, a palm on the right; **three framings** (wide 0–3.8 s,
medium close-up 3.8–8.1 s, wide 8.1–11.8 s), all digital punch-ins on the same take.
- **Storytelling:** problem/audience → relief → offer → benefit → CTA in 5 spoken lines, ~2.3 s each.
  Opens straight on the target word "دكتور" (calls out the viewer), ends on "راسلنا هسه" + a chat icon.
  One caption line per spoken line; each scene keeps its text on screen until the next cut.
- **Caption system (two tiers, centred on the chest, y ≈ 0.43–0.55 of the frame height):**
  small regular white line (setup) + big **extra-bold white keyword** under it (payoff), tight leading.
  Keywords use **kashida stretching** (ماجيـــك فريـــم، السوشيـــال ميديـــا، راسلنـــا) so they're wide
  and heavy. Small line sits above the keyword, both centred.
- **Glass pills:** keywords that are a "list" or the "label" go in a **frosted glass pill** (dark
  translucent fill, thin light rim, outer glow), with a small line icon to the side:
  دكتور = **orange-gradient text** + stethoscope icon + orange icon motifs coming out of the pill's corners;
  المحتوى / التصوير / الترويج = three pills stacked at the **top of the frame** (above the head), each with
  an icon, popping one per spoken word; مراجعيك / عيادتك = two small pills stacked under the line,
  with peach-orange text.
- **Text motion:** every element **arrives blue/cool-tinted and blurred, then settles to its final colour**
  (a blue light sweep runs through the pill/word, ~6–8 frames), soft fade + blur-in, no bounce.
  Small lines reveal word by word in speaking order (right-to-left). Keyword comes in ~1–2 frames after the
  small line finishes. Exits: none - text holds until the hard cut.
- **Icon rows:** "السوشيال ميديا" gets a row of 5 glowing app icons (Facebook, TikTok, Instagram,
  YouTube, Snapchat) under the keyword, popping in one by one (~2 frames apart) with a glow.
  The CTA gets one round chat-bubble icon under "راسلنا هسه".
- **3D motion graphics:** glossy pink/coral 3D blobs (rounded puzzle-piece / star shapes) float in the
  corners - bottom-left, top-right, behind the speaker - slowly drifting and rotating; in the close-up
  a large soft-edged one sits behind his shoulder. Same colour family as the set, so it reads as one world.
- **Transitions:** hard cut + **scale punch-in with heavy blur that clears in ~5 frames** (cut at 3.83 s),
  hard cut to the wide with a slight blur-in (8.1 s). A warm orange light leak/flare streaks across the
  frame during the first frames after the cut.
- **Grade:** saturated red background, skin kept natural, blacks deep; slight vignette; light shadows on the
  wall add depth. Text shadows are soft and dark so white stays readable on red.
- **Sound:** continuous upbeat music bed under the voice, no silences; integrated -14.5 LUFS.
- **Weak points:** the top pills sit over the head/hairline and partly in the Shorts header zone;
  small lines are thin and small for phone viewing; some pills overlap the face/collar; the cool-blue
  reveal tint clashes slightly with the red/orange set; whole ad has no breathing room (wall-to-wall text).
- **Take from it:** short line + huge stretched keyword, glass pill with icon for labels/lists, blur-and-tint
  settle reveal, icon rows for platforms, 3D blobs in the brand colour, punch-in cuts every ~4 s, CTA icon.

## 23-arabic-teal-studio-neon-search-card.mp4 - NOT Joseph style (22.5 s, 720×1280, 30 fps, Levantine Arabic)
Agency promo (Epopée, personal branding for doctors). Woman in a cream suit in a teal/cyan seamless studio,
desk with stethoscope and camera. Wide and medium shots of one take, a cut every 2–2.5 s
(cuts at 4.9, 6.7, 9.0, 11.5, 13.5, 15.5, 21.6 s). Measured -14.4 LUFS.
- **Accent colour = the set's colour** (cyan/teal). Text: white + cyan only, plus one orange element at the end.
- **Neon keyword:** keyword (المريض, خبرتـــك, هاد المحتوى) in cyan with a glowing outline/soft glow, at head or chest
  height; a thin **glowing hexagon outline** draws itself behind the speaker's head and later fades.
- **Two-tier lines:** big neon keyword + small white line under it; sometimes the small line sits on a
  **solid cyan highlight bar** (text knocked out on a bar), revealed left→right.
- **UI mock-ups from the script:** a white rounded card with "لحتى يعرف | شو تعريف السكري" (bold dark text, light
  top line, small cyan "?" badge on the top edge); a **Google search bar card** where the query types itself and a
  **magnifier** slides across it.
- **Ghost typography:** huge outlined number "100" (thin stroke, low opacity) behind a neon word; giant outlined
  "personal brand" words placed **behind the speaker's head** (matte) at the brand moment.
- **Kashida stretching** on keywords (خبرتـــــك، بيبنـــي عليـــه) to make them wide and calm.
- **Wipes:** a **white disc rises from the bottom** carrying a two-tier line (circle wipe); a **curved teal wave
  panel** sweeps in from the side and becomes the brand card (ÉPOPÉE + small Arabic line under it).
- **End:** orange Instagram-handle pill shaped like a speech bubble (icon + epopee.ae).
- **Motion:** blur-in / fade, slow scale settles, word-by-word reveals, typing; no bounce. Plain beats (no
  graphics) between designed ones give breathing room.
- **Weak points:** some neon text on the light-grey part of the wall has low contrast; the hexagon reads as a
  generic template; Latin "personal brand" ghost text is hard to read.

## 24-arabic-warm-lounge-orange-pills-arc.mp4 - NOT Joseph style (17.3 s, 720×1280, 30 fps, Levantine Arabic)
Same agency, a different look: woman in black on a cream armchair, dark warm lounge, plants, warm practicals.
Cuts at 4.9, 10.5, 13.4 s, plus punch-ins. Measured -14.5 LUFS.
- **Accent colour = the set's warm lamp light** (orange gradient `#F7B27A`→`#E8743B`), with white and dark text.
- **Counter title:** "بعد 20 سنة" - the big number counts up in orange gradient with a glow; a small two-line
  label beside it; **thin concentric circle rings** expand behind it.
- **White pill + icon badge:** "الطب" in a white rounded pill with dark heavy text and a small orange circle
  badge (+ icon) on the top edge. A second, two-tier white pill: bold dark title + light grey small line.
- **B-roll collage:** a faded mosaic of thumbnails fills the top half behind the title (screen-like overlay).
- **Vertical words** (معلومات، مدرسة) rotated 90° in frosted-glass rounded tiles along the left/right edges,
  sliding in.
- **Weight contrast:** a huge **thin/light** word (طريقـــة, kashida) with a small **bold** line under it.
- **Arc text + rising semicircle:** an orange semicircle rises from the bottom with a white book icon; the line
  "ما بتنعطى بالكتب" is set along its arc and rotates in.
- **Decoration:** thin light circle outlines drifting in the corners; soft vignette from the set itself.
- **End:** orange Instagram-handle pill (same as ref 23) under a heavy title "لاسم" with a small line.
- **Weak points:** the collage top half is busy and dims the speaker; vertical text is slow to read;
  arc text is cropped by the frame edge.

**Shared system of 22–24 (one agency's house style):** the accent colour is always sampled from the set;
one keyword per beat in a two-tier lockup (big + small, heavy vs light); kashida on keywords; pills/cards with
an icon; one ghost/outline element behind the speaker; circle/curve wipes; an orange CTA pill at the end.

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
