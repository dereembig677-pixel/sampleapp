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
- **Audio: original recording only by default** — no background music, no sound effects, no processing,
  unless the user asks for them in that edit. Mux the source audio stream-copied and verify it is identical.
- **Nothing may touch the speaker's head or face (hood/hair included)** — text, cards, badges, shadows or
  light effects. Track the head per frame and keep text ≥ 30 px above it (see `edit-video` §3).
- **Every spoken line must have on-screen text** — check the very end of the video too.
- When asked for "white + a colour from the footage", sample the accent from the set (gold `#F2B544` for
  the red/gold set of the ravirale edit). User-provided fonts also include Doran and Hediyeh (licensed).
- Revisions: keep the approved style and change only what the user lists; don't apply long generic briefs
  wholesale.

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

## 22–23 - "Armchair kashida" pair (NOT Joseph style)
The user gave these as a style to learn with the explicit note **"Don't use Joseph"**: when an edit asks
for this style, follow the recipe below and do not mix in `joseph-editing-style` rules.
Two ads cut in the same house style by one studio: a single locked-off 4K-ish talking head of a
presenter in a cream armchair on a dark, warmly lit set, no B-roll cuts at all. All energy comes from
**punch-in reframes + kinetic type + one accent colour**. 25–30 fps, 720×1280, 17–21 s, voice-led,
loud master (peak ≈ 0 dBFS, mean ≈ -16 dB).

### 22-persian-red-neon-kashida-armchair.mp4 (21 s, Persian, male, red accent)
Script (agency pitch): «چرا بعضی برندها در اینستاگرام بیشتر دیده می‌شوند؟ / راز آن فقط محتوای خوب نیست /
بلکه محتوای حرفه‌ای است / هدف ما ساخت یک ویدیو نیست / هدف ما این است که برند شما دیده شود و در ذهن
مخاطب ماندگار بماند / آیا وقت آن نرسیده که برند شما متفاوت دیده شود؟ / پس برای ساخت محتوای اختصاصی
برندتان همین حالا با ما در تماس باشید». Story = hook question → myth-bust (not X, but Y) → promise →
rhetorical question → CTA. One graphic "card" per sentence, nothing left on screen between sentences.
- **Typography system:** one huge keyword per sentence (چرا، محتوا، بلکه، هدف ما، آیا، پس) in heavy
  sans with an exaggerated **kashida stretch** (the word is drawn as two halves joined by a long
  horizontal stroke), next to/under it 2–3 lines of small light text, tightly stacked, right-aligned.
  Keyword colour: **neon red with outer glow** (or white when it's a statement); the small lines white.
  Highlighted single words inside a plain line turn red (e.g. «برند»); one line uses an orange
  highlighter bar that wipes across behind the words (14–15 s).
- **Text motion:** kashida word **grows outward from the join** (stroke extends, letters slide apart)
  while blurring in; small lines type/fade in word by word just after. Exits: the stroke **retracts and
  the word collapses back into a short line**, then a 1–2 frame light-line flick. Text sits beside the
  head (upper third, x right) or across the chest (lower third); it never covers the face.
- **Intro (0–2.7 s):** the frame is wrapped onto a **convex lens / globe** - curved black edges top and
  bottom, a warm orange disc behind the head with a white light ring sweeping around it, «چرا» + «؟»
  in neon. Then the lens flattens out to full frame.
- **Reframes / transitions:** digital punch-in between wide (full body), medium and close every
  sentence; **horizontal whip-pan with strong motion blur** into the next crop (3.0 s, 16.1 s);
  **soft white light-leak wash → B&W profile close-up** for the "our goal is not…" line (6.6–7.4 s),
  with a warm practical bulb flaring top-left; a **pink/magenta→orange light-leak sweep** introducing
  «آیا» (13.4 s); a **gold light streak** curving across the body (4.6–5.1 s).
- **Motion graphics:** thin neon outline **star shapes** (white top-left, orange bottom-right) drifting
  in the corners during the "brand seen" section; thin red dash/line accents next to keywords.
- **Grade:** desaturated, cool-dark greens in the background, warm wood floor; the speaker's skin
  stays natural. B&W only for the single emphasis shot.
- Weak points: red/orange text breaks this user's white+yellow rule (swap the accent to yellow
  `#FFD60A` when adapting); small secondary lines are too thin to read on a phone; last frame is a
  plain cut, no end card/logo.

### 23-arabic-orange-glow-kashida-armchair.mp4 (17 s, Arabic (Gulf/Levantine), female, orange accent)
Script (personal-brand content offer): «بعد 20 سنة بالطب / إنت ما عندك بس معلومات / عندك مدرسة / طريقة
بالتشخيص، طريقة بالتفكير / ومواقف علّمتك أشياء ما بتنعطى بالكتب / هذا هو المحتوى يلي لازم الناس تعرفك
فيه / تواصل معنا / خلّي خبرتك لاسم بيعيش أونلاين». Story = credential → reframe (you have a school,
not info) → list of 3 → contrast with books → "this is the content" → CTA → payoff line.
- **Typography system:** same kashida-stretch display word (طريقة، مواقف، لاسم، خبرتك), here **white
  or orange with a soft warm glow**, small bold sub-words stacked above/below it (بالتشخيص / بالتفكير
  appear one after another as the list is spoken). Big **number "20"** in orange counts/scales in next to
  «بعد / سنة», with a **radial dial / arc gauge** drawn around the head that sweeps in and vanishes.
- **Pill system:** white rounded pill with black bold text («الطب», «هذا هو المحتوى»), drop shadow,
  small orange **+ (medical cross) badge** popping on top; the pill stretches open horizontally from a
  dot, then a smaller grey second line types in under it. CTA = small **orange pill with the Instagram
  icon + handle** at chest height, popping in and out.
- **Vertical side words:** «مدرسة» and «معلومات» rotated 90°, huge, sliding up the left/right edges in
  glass panels, while **a collage of photo cards (clinic, colleagues, articles) fades in behind the
  speaker** as a blurred, low-opacity wall (2–5 s) - context B-roll without cutting away.
- **Big shape wipe:** an **orange half-disc rises from the bottom** carrying a white line-icon (book
  that opens) and the phrase «ما بتنعطى بالكتب» **curved along the arc**, rotating as it rises
  (9.2–10.4 s), then sinks out.
- **Transitions:** 1–2 frame **colour-invert / overexposed cyan flash** as a hard accent (5.0 s);
  instant punch from medium to wide (7.8 s) and back; thin white **outline circles** drift slowly in
  the corners as ambient decoration; the end **dims the whole frame to near black** on the final line.
- **Grade:** warm brown/amber, crushed blacks, practical lamps glowing; the orange accent is picked
  from the set's warm light so graphics feel lit by the room.
- Weak points: orange accent again conflicts with the white+yellow rule (use yellow); the curved arc text
  is hard to read while rotating; a lot of tiny secondary Arabic text.

### What to take from 22–23 (house recipe)
1. One static A-roll + 3 crop sizes (wide/medium/close) - change crop on every sentence; whip-pan with
   motion blur or light-leak wash as the only "cuts".
2. **One display word per sentence with kashida stretch** (Persian/Arabic only - the stroke grows out,
   then retracts to exit) + 1–3 small supporting lines. Clear screen between sentences.
3. One accent colour taken from the set lighting, used for the keyword glow, highlighter bars, pills and
   shapes; everything else white. (For this user: accent = yellow.)
4. Recurring light objects: soft glow on keywords (keep it a subtle warm glow - the user said no neon), light streaks, light leaks, thin outline shapes
   (stars, circles, dial arcs). Calm ambient drift, no bounce.
5. Hook graphic in the first frame (lens-warp + light ring, or number + dial); payoff/CTA as a small
   pill; fade or dim at the end.
