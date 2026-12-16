# My video editing system (custom skills)

Order of use: edit-video (workflow) → video-references (my standing preferences) → graphic-design-principles → a style skill (e.g. joseph-editing-style) → tool skills.



---

# SKILL: edit-video

---
name: edit-video
description: Full professional short-form video editing workflow for this user (YouTube Shorts / Instagram reels, Persian or English). Activates and orchestrates all installed video skills. Use when the user types /edit-video, or asks to edit / ادیت a video, make a Short or reel, add subtitles, B-roll, motion graphics or sound design.
---

# /edit-video — orchestrates every video skill

**First, before anything else, ask the user (in their language):** «می‌خوای با سبک ادیت جوزپ ادیت بزنم یا نه؟»
("Do you want this edit in the Joseph editing style?"). Ask every time, even if they chose it before.
Yes → load `joseph-editing-style` and follow it. No → use their standing style from `video-references`.

Arguments (optional): the user's brief, timeline notes, fonts, references.

## 0. Make sure the tools exist
The cloud container is wiped between sessions. If `~/.claude/skills/ffmpeg-skill` is missing, run
`bash scripts/install-video-skills.sh` first (installs all 15 video repos as skills, yt-dlp, Whisper,
faster-whisper, PyTorch). For Persian subtitle alignment also `pip install transformers rembg onnxruntime`.

## 1. Load the skills, in this order
1. **video-references** — ALWAYS first: the user's saved references and standing style preferences
   (white + yellow text only, YouTube safe zone, professional motion, exact subtitle sync).
2. **graphic-design-principles** — the user's design guide: hierarchy, one focal point, 60-30-10 colour,
   type scale, 8-pt spacing, safe zone, and its pre-delivery checklist (run it in QC).
3. **whisper-transcribe** — speech to text with word timings.
4. **ffmpeg-skill** — probe, cut, loudness, export, checks.
5. Pick the motion / graphics skills that fit the brief:
   - `hyperframes`, `hyperframes-registry` (HTML → video, ready-made blocks),
   - `kinetic-typography`, `caption-animation`, `short-form-video`, `motion-broll`, `explainer-video`,
   - `ghost-editor` (talking-head reels: best takes, pauses, captions, text-behind-subject matte),
   - `shorts` (long video → shorts), `sound-effects`, `soundtrack`, `video-delivery-specs`,
   - `threejs-*` / `3dviz-pro-max` only when 3D is really needed.
   - `voicestudio` for voice-over / narration / dubbing (local TTS; check the model licence first — OmniVoice is non-commercial).
   - `joseph-editing-style` when the user said yes to the Joseph style (or asks for a planning
     document per script line, or a sound cue sheet).
6. If the user gives a reference video: follow CLAUDE.md — save it into `video-references` first.

## 2. Workflow (do the edit, don't just plan it)
1. **Watch first**: probe, contact sheets with timestamps, cut/scene detection, audio loudness and pauses.
2. **Transcript**: Whisper large-v3 with a domain-vocabulary `initial_prompt`; correct the text by context.
   Persian: CTC force-align with `jonatasgrosman/wav2vec2-large-xlsr-53-persian` for exact word times;
   split lines by meaning (2–4 words); hide subtitles during pauses; never translate.
   Leave out words that can't be made out and tell the user which ones.
3. **Edit plan** from the actual content, then follow the user's timeline instructions literally
   (check ambiguous words in context, e.g. «بکس» in a garage = socket, not boxing).
4. **B-roll**: free licensed sources (Mixkit works from this container; Pexels/Pixabay block bots).
   Never Gemini / Nano Banana. Credit sources in `CREDITS.txt`.
5. **Build**: graphics in an HTML canvas page with a deterministic `render(t)`, rendered with Playwright to
   transparent PNGs; composite in Python/OpenCV (zooms, B-roll, VFX, matte); render in parallel workers.
6. **Sound**: speech dominant and clean (limit clipping), light ducked music, sparse SFX on real moments;
   loudness -14 LUFS, true peak ≤ -1 dB.
7. **QC before delivering**: the graphic-design-principles checklist, full contact sheets, black/freeze detection, subtitle sync, Persian RTL/ZWNJ/
   digits, safe zone, audio balance. Fix and re-render.
8. **Deliver**: 1080×1920 H.264 + AAC, < 100 MB if it goes into git; save the render project in
   `output/<name>-project/` (never commit licensed fonts); commit, push, send the file.


---

# SKILL: video-references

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


---

# SKILL: graphic-design-principles

---
name: graphic-design-principles
description: Graphic design principles field guide (from the user's Persian PDF) — elements, core principles, Gestalt, colour, typography, grid/layout and a pre-delivery checklist — plus how to apply them to vertical video, motion graphics, subtitles, thumbnails, posters, slides and UI. Use whenever designing or reviewing anything visual for this user: video titles/overlays, subtitle styling, thumbnails, cards, layouts, colour palettes, type choices, or when asked to "make it look professional / better designed".
---

# Graphic design principles (اصول طراحی گرافیک)

Source: the user's guide, kept at `references/graphic-design-principles-fa.pdf` (13 pages). Read it again
when you need the visual examples. **These are guidelines, not laws: learn them, then break them knowingly.**

## 1. Basic elements (عناصر پایه)
- **Line (خط):** guides the eye, separates sections, gives a feeling of motion or calm.
- **Shape (شکل):** geometric (circle, square, triangle) feels ordered; free/organic feels natural and friendly.
- **Value & colour (ارزش و رنگ):** lightness/darkness matters more than hue. If a design doesn't read in
  black-and-white, its colour version won't either.
- **Texture (بافت):** noise, paper, pattern add depth but must never hurt legibility.
- **Size (اندازه):** bigger = more visual weight, seen first.
- **Type & image (تایپ و تصویر):** the two carriers of the message; how text sits with an image
  (beside, over, inside) sets the tone.

## 2. Core principles (اصول اصلی)
- **Alignment (همترازی):** every element aligns to an imaginary line with another element. If something feels
  "off", check alignment first.
- **Contrast (کنتراست):** in colour, size, weight, shape, light/dark. Make differences decisive: two things are
  either the same or clearly different. Contrast brings both legibility and attention.
- **Balance (تعادل):** symmetric = formal and calm; asymmetric = dynamic and modern. One big element can be
  balanced by several small ones or one saturated colour.
- **Hierarchy (سلسله‌مراتب بصری):** the viewer must know what to read first, second, third. Tools: size, weight,
  colour, position, spacing. Squint test: what you still see with half-closed eyes is the most important element.
- **Emphasis / focal point (تأکید و نقطه‌ی کانونی):** every design has one star — isolate it by colour, size or
  space. If everything is important, nothing is.
- **Proximity (نزدیکی):** related things close, unrelated things apart. A heading sits closer to its own text
  than to the previous section.
- **Repetition & consistency (تکرار و ثبات):** repeat colours, fonts, spacing and forms; it builds identity and is
  essential across multi-page / multi-scene work.
- **Rhythm (ریتم):** regular, varied (progressive) or free spacing patterns. Like music — breaking the rhythm at
  one point creates emphasis.
- **Movement (حرکت):** the path the eye travels. Persian reads top-right, a mirrored Z (Latin starts left).
  Put the call-to-action at the end of that path. Guide lines and people's gaze direction carry the eye.
- **Proportion & scale (تناسب و مقیاس):** relative sizes show importance. Fixed ratios (golden ratio 1:1.618) and
  scales feel harmonious; a sharp scale jump creates drama.
- **White space (فضای سفید):** empty space has weight; it gives breathing room, focus, and a premium feel.
  Not every corner has to be filled.
- **Unity & variety (وحدت و تنوع):** parts must feel like one family, with just enough variety to avoid monotony.
- **Simplicity / economy (سادگی):** remove anything that doesn't help the message. Less is more; a design is done
  when nothing is left to take away.
- **Function (کارکرد و هدف):** design is visual problem-solving. Before starting, define the audience, the main
  message, and what the viewer should do next.

## 3. Gestalt (اصول گشتالت)
- **Figure-ground:** the brain separates subject from background (negative-space logos, e.g. the FedEx arrow).
- **Closure:** the brain completes incomplete shapes — great for minimal logos.
- **Similarity:** same colour/shape/size reads as one group (all links one colour, all buttons one shape).
- **Continuity:** the eye follows smooth paths; points on one line read as a group.
- **Symmetry & Prägnanz:** symmetric elements read as a unit; the brain picks the simplest interpretation.
- **Common fate:** things moving in the same direction read as a group even when apart — key in motion
  graphics and UI animation.
- **Common region:** elements inside one frame/background read as a group, stronger than proximity (cards).

## 4. Colour (رنگ)
Choose the palette by rule before starting, not by taste on the fly.
- **Schemes:** complementary (opposite on the wheel, max contrast); analogous (neighbours, calm and harmonious);
  triadic (three evenly spaced, lively); split-complementary; monochrome (shades of one hue — safest start).
- **60-30-10 rule:** 60 % dominant (usually neutral), 30 % second colour, 10 % accent for buttons and key
  points. An overused accent stops being an accent. 2–3 main colours are enough; tint the greys toward the
  main colour.
- **Accessibility (WCAG):** normal text ≥ 4.5:1 contrast, large text ≥ 3:1. Never carry meaning by colour alone
  (e.g. red/green); add an icon or text.
- **Itten's seven contrasts:** hue, light-dark (strongest for legibility), cold-warm (warm advances, cold
  recedes), complementary, simultaneous, saturation, extension (area ratio).
- **Psychology:** blue = trust, red = excitement/urgency, green = nature/growth, black = luxury — but meaning
  depends on the audience's culture.

## 5. Typography (تایپوگرافی)
Typography sets most of a design's personality.
- **Type scale:** don't pick sizes at random; use one ratio (e.g. ×1.25 or ×1.333) and only those steps
  (e.g. 16 → 20 → 25 → 31 → 39 px).
- **Spacing:** Persian line height ≈ 1.8–2 × font size; 45–75 characters per line. Don't add letter-spacing
  (tracking) to Persian — it breaks the joins; use kashida only carefully.
- **Key rules:** at most 2–3 fonts per design; build hierarchy with weights (Regular, Bold, Black), not new
  fonts; serif + sans-serif pairs contrast well; display/decorative fonts only for titles, long text always in
  a readable font; watch big word gaps in justified Persian; in bilingual designs match Persian and Latin fonts
  in weight and x-height; fix widows/orphans (a single word on the last line).
- **Legibility always beats beauty.**

## 6. Grid & layout (گرید و چیدمان)
- **12-column grid:** divisible by 2, 3, 4, 6; place elements on column edges. Break the grid deliberately,
  only when the rest is orderly.
- **Rule of thirds:** two horizontal + two vertical lines; put the subject on an intersection for a dynamic
  (not static-centred) composition.
- **8-pt spacing:** all gaps and margins multiples of 8 (or 4); keep outer margins constant.
- **Reading patterns:** F-pattern for text-heavy pages (mirrored in Persian); Z-pattern for posters and sparse
  layouts; top of page = the most important message without scrolling; check responsive layouts on mobile;
  **safe zone: keep important text away from the edges of posts and stories.**

## 7. Pre-delivery checklist (چک‌لیست قبل از تحویل)
- [ ] I know the main message and audience, and the design says exactly that.
- [ ] There is one clear focal point.
- [ ] Hierarchy passes the squint test.
- [ ] Every element aligns with something.
- [ ] Related items are together, unrelated ones apart.
- [ ] Enough white space; not cluttered.
- [ ] At most 2–3 fonts and a limited palette.
- [ ] Text/background contrast is sufficient.
- [ ] Spacing, colours and styles are consistent throughout.
- [ ] Everything unnecessary has been removed.
- [ ] Size, resolution and format are right for the final medium.
- [ ] Spelling and half-spaces (نیم‌فاصله / ZWNJ) are checked.

## 8. Applying this to video & motion graphics (how I use it for this user)
- **One focal point per beat:** each subtitle line / title card has one star word (the user's style: active
  or key word in yellow, everything else white — that *is* the 10 % accent of a 60-30-10 scheme).
- **Palette:** footage is the 60 %, dark translucent pills/cards the 30 %, yellow the 10 % accent. Don't add
  more accent colours.
- **Type:** one display font (Peyda) + one light font (Morabba) at most; sizes from one scale
  (e.g. title 124 → 99 → 79 → subtitle 63 → label 50 px ≈ ×1.25). Hierarchy by weight and size.
- **Safe zone & alignment:** text inside the Shorts safe zone (x 60–900, y 250–1420), centred on a shared axis;
  margins on an 8-px grid.
- **Proximity & common region:** labels belong inside or right next to the card/B-roll they describe.
- **Common fate & continuity:** elements that belong together enter/exit with the same direction and easing;
  motion paths are smooth curves.
- **Rhythm:** keep a steady beat of visual changes; break it deliberately on the punchline.
- **White space & simplicity:** don't fill every second or corner with effects; remove anything that doesn't
  serve the story.
- **Contrast & legibility:** text over busy footage gets a dark pill or shadow; verify ≥ 4.5:1 for small text.
- **Persian:** RTL reading path (top-right first, CTA at the end of the path), correct ZWNJ, no letter-spacing.
- Run the checklist in section 7 as part of video QC before delivering.


---

# SKILL: joseph-editing-style

---
name: joseph-editing-style
description: Rulebook for the Joseph editing style (سبک ادیت جوزپ) - the "clean, premium, simple" blue short-form reel style (five keys - captions, rhombus chapter listicles, script-triggered UI pop-ups and counters, speaker+text+visual hooks, full-screen animations) and its human-plans / AI-executes production workflow. Use when the user chooses the Joseph style / سبک جوزپ, asks for "premium reel", "the blue style", "the five keys", "like reference 03", or wants a planning document / sound cue sheet for a talking-head reel.
---

# Joseph editing style (سبک ادیت جوزپ) - rulebook

Source: reference `03` in the `video-references` skill (the finished reel
`references/03-blue-premium-reel-five-keys.mp4`, the full tutorial
`references/03-blue-premium-reel-five-keys.tutorial-720p.mp4`, its subtitles `.srt`), and the written
breakdown `source-breakdown.pdf` in this folder. Values marked **[rule]** were shown on screen in the
creator's own rulebook; **[measured]** were measured from the frames in this session; the rest are from
the narration.

**Sources now:** reference 03 (the tutorial + its finished reel) **and Joseph's 18 reference reels**
(references 04–21): per-video breakdowns in `breakdowns/`, every animation in `lookbook/` (index:
`lookbook/INDEX.md`, 446 files), transcripts and study sheets in `training/`. **Section 9 overrides
sections 1–8 wherever they differ** (1–8 came from one reel; 9 from all 18).

**Before every edit the user is asked whether to use this style** (see CLAUDE.md). If yes, apply it.
**User decision (text colour):** in this style, text is **white, with blue for highlighted / script
words** (blue `#317CFD`-ish, matched to the graphics). Not yellow. Graphics use the same blue accent by
default so text and graphics match; only follow the set's light colour if the user asks. Money may still
turn green. Joseph mostly uses plain ease-out with no overshoot, which matches the user's no-bounce rule.

## 0. Core idea
**The human plans the edit, the AI executes it.** The plan says *what* to show on each line; this skill
says *how it looks*. Never decide on your own what goes on screen when a plan exists. When no plan
exists, build the planning document (section 6) and let the user fill it before building.

## 1. Motion [rule]
- Every move is slow-fast-slow, about 1.5 s: `cubic-bezier(0.7, 0, 0.3, 1)` over 45 frames at 30 fps.
  Remotion: `Easing.bezier(0.7, 0, 0.3, 1)`. "Nothing fast, nothing rigid, nothing the viewer can't follow."
- Sequential reveals, one element then the next, never everything at once.
- **Pops are faster than moves** [measured]: a word or icon goes from about 30–90 % scale, opacity 0 and
  ~10 px blur to sharp in about **5–6 frames**; each next item starts **5–7 frames** later.
- Pattern break for a "problem/tension" line: white flash (1–2 frames) → snap to a tight close-up,
  **full black and white**, nose centred, reverb on the voice; back to colour on the next chapter.

## 2. Captions (Key 1)
- Frame split into thirds; speaker's eyes on the upper-third line. Captions centred horizontally,
  first line at **y ≈ 1180** on 1080×1920 [measured], "a good distance under the mouth".
- **Lower 40 % of the A-roll is progressively blurred and darkened** [measured] (hands and mic go soft)
  so the caption sits on a calm zone. It is a soft gradient, not a box.
- One to two lines, few words. Tight line spacing: the second row tucks right under the first [rule].
- Two fonts. Sans (Creato Display) for about 90 % of words; script/serif italic (Apple Garamond Italic)
  only for the one special word per line, consistent through the whole video [rule].
  Licensed/unavailable here → substitutes: a clean geometric grotesque (e.g. Outfit, Urbanist, Inter
  Display) and EB Garamond Italic / Cormorant Garamond Italic. Never commit font files.
- Sizes [rule]: regular ≈ 48 px, bold ≈ 66–73 px. Mix in one block: small regular connecting words
  + bold key phrase ("as a video **editor**", "The problem is **90%** of editors / **give up** after the second").
- Layout order: place the special word(s) first, find the gaps, fill with sans → interlocking two-line block.
- Reveal: word by word in sync with the voice; **pop + fade + blur**. Words not spoken yet may sit as
  faint ghosts (≈20 % opacity, blurred) before they light up [measured].

## 3. Chapter rhombus listicles (Key 2)
- Rhombus (square at 45°), slight blue gradient, thin light stroke just outside the fill, white bold number.
  Fill [measured] ≈ `#1B8EC4` → `#23A1D2`; stroke ≈ 2 px, white at ~60 %. Size ≈ 120 px tall.
- Intro: all chapters shown in a row under the caption (centre y ≈ 1425) [measured], popping 1-2-3
  with a 5-frame stagger and a small overshoot.
- Re-use when each chapter starts: rhombus + chapter title beside/under it ("Become a viral editor").
  A faint outlined "Step 1" ghost word may sit behind the rhombus.

## 4. Script-triggered UI pop-ups (Key 3)
| Trigger in the script | Design | Animation |
|---|---|---|
| Comparison / before–after | Rounded UI left, rounded UI right, clean thin arrow between, short label on each | Left pops (scale bounce), its text writes out, arrow draws, right pops |
| Software, app, payment, event | Notification card: frosted dark glass, rounded, app logo left, title + subline, value right (e.g. Stripe "+$1,500.00" in green, "Succeeded" chip) | Card bounces in under the caption, lines write out one after another; leaves by sliding down + fading |
| Timer, percentage, count | Circular ring: grey track, accent ring with glow, number centred, minimal text to the right | Track draws, then the accent ring draws fast-then-slow; text pops word by word |
| Several items | Frosted square panel, title, one row per item | Panel pops, items appear in sequence |
| Steps / progress | Outline shapes with accent glow, empty inside | Strokes scale-in, then each one fills and glows in turn |
Rounded corners everywhere, frosted glass, thin light strokes, soft accent glow, minimal icons.

## 5. Hooks (Key 4)
- **Speaker** eyes on the upper-third line. **Text**: what makes the viewer want to watch? Emphasise
  exactly that word (script font or bold). **Visual**: show what proves it (money → payment
  notification; "quick" → timer; "style" → pop the style up under/behind the speaker; "beginners" →
  show what a beginner makes).
- Caption must be up by frame ~5.

## 6. Full-screen animations (Key 5) - about half of the edit
- **Background** [measured]: saturated blue, lighter at the top `#609FE3` → `#2976C7` at the bottom,
  soft diagonal light streaks, a very faint grid, occasional big soft arc. Dark variant: navy/black
  `#010109`–`#0B1426` with vertical light-streak "curtain".
- **Full-screen text**: one flat colour, text in the opposite colour, single words at reading pace,
  bold sans centred ≈ 110 px ("above", "make", "clients"), or a short sentence with one script word.
- **Full-screen scene**: one UI fills the scene (Instagram profile, chat box, an edit); secondary
  elements slide in beside it.
- **Quote card**: big quote marks, quote in white sans with one script word, "— Name" attribution,
  cut-out portrait on the right fading out at the bottom.
- **Chart**: blueprint grid panel with corner crosshairs and small mono labels ("SHEET 01 · …"),
  white glowing rounded bars, a red bar for the bad value.
- **Listicle**: vertical timeline/slider; rhombus slides up from the bottom to centre, title writes out,
  then subtitle, then the faded icon.
- **Out-of-screen zoom**: A-roll shrinks into a rounded card, other cards (edits) slide in beside it on
  blue; text above ("Don't want to hire / **average editors**"); pan right along an arrow to the next
  card ("Raw footage" → "Viral *edit*"); blur, then snap back to a closer A-roll angle.
- **Recap**: chips with icon + label ("Viral editor · Your brand · Clients = kings") light up one by
  one, message notifications stack under them.
- Alternate A-roll and full-screen; showcase cards may also hang above the speaker's head in A-roll.

## 7. Production workflow
1. Raw cut: word-level transcript; cut silences and bad takes tight.
2. **Planning document** (HTML): one row per script line - left: the line, its segment, a play button;
   right: an empty notes box "what should I animate or create on this line?" and four recommended
   designs (A recommended, B–D alternatives) with a thumbnail, a one-line description and a tick box.
3. The user fills the notes (this is the crucial human step). Wait for it.
4. Build each scene from the plan, using this rulebook for the look.
5. First draft → user gives timestamped numbered notes → apply all in one pass → merge every new
   preference into this rulebook (and into the standing preferences in `video-references`).
6. Sound: a cue sheet (TIME · ON SCREEN · SOUND EFFECT · LEVEL). Practically every visual event gets
   a sound: pops = dull "swallow" pop (-6 dB), UI = soft UI notification/select (-9/-10 dB),
   money = cash register (-6), snaps/zooms = airy whoosh (-9…-11), slide-ups = soft long wind (-15),
   flash = camera shutter (-8). Instrumental music 17–22 dB under the voice, **drop lands on chapter 1**.
   Their mix target was -18.3 LUFS / -1.4 dBTP; for this user deliver at -14 LUFS, true peak ≤ -1 dB.

## 8. Pre-delivery checks for this style
Two fonts only · one accent colour · one easing curve · every visual triggered by a script line ·
no two things popping at once · captions never over the face · rounded corners on every card ·
full-screen ≈ 50 % of runtime · B&W pattern break only on a problem line · SFX on every pop/land/snap.

## 9. Findings from the 18 reference reels (override 1–8 where they differ)
Values marked ~ were read from 1 fps sheets (videos 04, 06, 10–18) and are approximate.

**Colour**
- **The accent colour follows the set lighting.** Red set → red rhombi, borders and glows (01); neon green
  `#2CF40C` (02); purple `#914CD1` / `#D498FB` (03, 18); blue `#2898C8`–`#317CFD` (most). Money and prices
  turn green `#2DD36F` with a glow. The overlay colour spills onto the A-roll (e.g. purple on the hoodie).
- Full-screen backgrounds: cream `#FEFEFA` with a faint 100 px grid (most common), blue ray-gradient
  ~`#2E6FD8`→`#3C86F0`, white card walls, and cream with an orange asterisk for Claude-UI scenes.

**Captions (two tiers)**
- **Designed interlock blocks only on hook and key lines:** bold ≈95–110 px, small connectors 40–48 px,
  and a big script word ≈110–140 px that may overlap the bold. Script fonts vary: formal copperplate,
  swash italic, bold-italic serif.
- **Everywhere else: plain 1–3-word captions**, semibold ≈60–90 px, centred, hard-cut, almost no animation.
- Caption centre **y ≈ 1000–1120** (not 1180). The hook block is sometimes at the top of the frame (07).
- Word reveal: **fade + blur in 3–4 f, no scale.** Key words wait as a ~50 % ghost, then light up.
  Script words may reveal with a left-to-right per-letter blur wipe paced to the speech.
- When a card takes the caption zone, the caption moves above it (small, ~44 px) or is hidden.
- The lower-40 % blur band is **not** universal (absent in 01): use it only over busy A-roll.
- Giant rotoscoped word behind the speaker's head ("Free", "Don't post it"), 5 f blur-in (06, 07).

**Motion**
- Grows are a plain ease-out of 10–20 f from 5–10 % scale, **no overshoot**. Fades 6–11 f.
  Graphics land on their word (−3…+1 f). Pops in the 03 reel are the exception.
- **Cards grow out of the mic or the hand** (12–15 f), not in place.
- Counters ease out over 30–38 f ($1,200→$299; $174,525→$282,000), then go green with a glow.
  An in-place number swap of ~6 f also appears.
- Opening: a 1.15→1.0 zoom-out settle in 6 f on frame 0. Jump cuts between 2–3 framings every 5–10 s.

**Graphic catalogue (pick by script trigger)**
- Chapters: rhombus row 1-2-3, a chapter rhombus + per-character title (left of centre), a circle tracker
  pill (outlined circles fill white), STEP 1/2/3 rhombi on the A-roll, a 4-tile numbered stage tracker
  (15 f wipe), or script "First / Second / Third" in place of rhombi.
- Proof: Stripe/payment cards, X/community posts with a glow border, a profile card, a DM chat with a
  typed bubble, an avatar chip to introduce a person, a Reels phone mockup with notification toasts.
- Money and time: price card with the old price struck through → new price in green + confetti; income
  counter with proof cards sliding under it; a 60 s countdown ring running through the video (red then
  white); a calendar pop; a blurred locked card that unblurs.
- Explaining: an icon chip per spoken word; an icon-rhombus trio; a 3-segment bar filling 60/30/10 on each
  number; colour swatches with a cursor; a slider with cursor drag; a % shrink with dashed outline +
  confetti; bar rows; a branch diagram that draws its lines; a rebuilt Claude UI (prompt typed with a
  cursor, file chips, PDF drop, tilted card stack with a counter); a product carousel with arrows and a
  clicking cursor; an app-icon dock that collapses and swaps.
- Emphasis: a hand-drawn red ellipse or scribble around "never" / "forever" / dates (~8 f draw-on);
  single-word full-screen flashes; chrome 3D title text with a flare; a white long-shadow counter.
- CTA: a dark comment box with the keyword typed in and a send button.

**Transitions**
- White circle iris (3 f), then a 10 f de-blur in; whip-pan card swap with motion blur (10 f); rack-focus
  cut-ins; a split screen where the A-roll slides down and a white card grows from the seam; rhombus
  roll-wipe exit; cards slide out right; two-card groups split left/right; B&W desaturation (8 f) for
  the self-doubt / problem line (no flash needed).

**Mix of scenes**
- Full-screen share varies by topic: **0 % (01, 03) to ~30 % (05)**, not a fixed 50 %. Talking-head
  promos stay mostly A-roll with cards; listicles and explainers use more full-screens.

**Recurring weak points to avoid**
- Static plain captions on most of the runtime next to designed blocks (reads as unfinished).
- Proof cards or screen recordings held too long or unreadable (6–8 s).
- Graphics firing 1 s+ before their word.
- Three different card languages in one video.
- No caption on the final CTA.
- Ghost words on dark clothing turning muddy.


---

# SKILL: voicestudio

---
name: voicestudio
description: Generate local speech with saved or designed voices, transcribe audio, and automate dubbing or narration workflows through VoiceStudio's REST API or MCP server. Use when the user wants to work with VoiceStudio audio or connect it to an agent or automation.
---

# VoiceStudio

Use the user's running [VoiceStudio](https://github.com/debpalash/VoiceStudio) backend. Prefer local processing; cloud translation, model downloads, remote-backend connections, and external integrations require the user's choice. Installed models can run offline; do not promise that every configured workflow is offline.

## Connect and discover

The default backend is `http://localhost:3900`; honor the user's configured address. Electron's renderer and development proxy are separate services, not the public backend API.

1. Check `GET /health`.
2. Discover the running version's contracts with `GET /openapi.json`, and voices/engines with `GET /v1/audio/voices`. Do not invent profile IDs or infer installed models from a catalog listing.
3. If unavailable, launch the installed app. For an existing source checkout, follow its Electron README (`bun install`, `bun run setup:api`, then `bun run dev` from the repository root). Do not install a second backend or overwrite an existing checkout.
4. Local configurations may permit unauthenticated calls; protected deployments require the configured credentials. Treat 401/403 as authentication failures, not permission to disable auth. Never print tokens or use a placeholder key as if it were a real credential.

## Generate speech

Save this JSON to `speech-request.json`, replacing `voice` with a discovered profile ID when the user selected a voice:

```json
{"model":"tts-1","voice":"alloy","input":"Every voice has a story. Let's tell yours.","response_format":"wav"}
```

```sh
curl --fail-with-body --show-error http://localhost:3900/v1/audio/speech \
  -H 'Content-Type: application/json' --data-binary @speech-request.json \
  --output speech.wav
```

`tts-1` and `tts-1-hd` are aliases, not quality guarantees. OpenAI voice names are compatibility aliases, not those providers' actual voices. Prefer a discovered saved voice for repeatable narration. Check the installed engine's language and voice-design capabilities before promising a result.

Check the HTTP status and decode/probe the output before calling it audio: an error response can be written to the output path. Report the saved path and actual duration/format. Never fabricate a successful generation, transcript, or job completion.

## Transcribe

```sh
curl --fail-with-body --show-error http://localhost:3900/v1/audio/transcriptions \
  -F file=@clip.wav -F model=whisper-1 -F response_format=verbose_json
```

Use `json` or `text` for plain transcripts, `verbose_json` for timestamps, and `srt`/`vtt` for subtitles when supported by the running schema. Check transcription-model readiness before long recordings; explain a missing model and obtain download authorization rather than silently installing it.

## Cloning, design, dubbing, and longer workflows

Use the installed OpenAPI schema to discover profile creation, reference uploads, generation, dubbing, and long-form job operations. Their native endpoints are broader than the OpenAI compatibility API and evolve independently.

- Clone only voices the user is authorized to use. Preserve reference files and existing profiles.
- For design, capture the requested tone, delivery, language, and sample text; check engine support.
- For dubbing, retain original media, speaker assignments, segment timing, and background-audio intent. Translation completion is not rendered-dub completion.
- For asynchronous work, use returned job IDs and documented progress/status endpoints. Inspect terminal errors; avoid blindly resubmitting timed-out generation.
- Return usable files and honest limitations, including missing models or unavailable capabilities.

## MCP and automation

The running backend mounts an MCP endpoint at `http://localhost:3900/mcp`. Use the client's supported HTTP transport and discover its tools at runtime. Reuse an existing connection rather than spawning another service. For stdio-only clients, consult the project's [MCP guide](https://github.com/debpalash/VoiceStudio/blob/main/docs/mcp.md) for its shim.

For n8n, calling agents, containers, or other hosts, make the backend address reachable from that environment: container `localhost` refers to the container. Keep authentication and explicit remote-routing choices intact. An integration-directory listing does not mean the integration is connected.

On errors, read the response body, distinguish unavailable backend, missing model, unsupported capability, authentication, and busy hardware. Fix the reported condition; do not switch to a hosted provider or download a model without authorization.

## Desktop workflows and readiness

The Electron app includes voice cloning and design, saved profiles and gallery,
stories/audiobooks, dubbing projects, transcription, tools, and integrations.
Prefer its existing project and voice identifiers over creating duplicates.
For desktop automation, inspect the actual UI and current Settings shortcuts;
do not assume shortcut bindings or microphone permissions are the same on every host.

Before dictation, verify an installed speech-to-text model and a working input
device. Distinguish recording, paused recording, transcription processing, and
completed text. Copying a transcript and inserting it into another app are different
operations; confirm the intended target before typing and preserve clipboard content
where supported. Never report text delivered just because transcription completed.

For dubbing, inspect missing/failed segments and timing overflow before export.
Preserve music and non-speech audio when requested; do not silently replace the
whole soundtrack. Preserve the source and make the output a separate artifact.
Translation style prompts belong to the selected translation operation, and remote
agent translation requires the user's configured provider choice.

Use the integrations directory as discovery and setup guidance, not proof of a
working connector. Verify actual credentials, endpoint reachability, and supported
operations before describing a connection as ready. Container deployments need
persistent data volumes and a backend URL reachable by the calling client.

## Running it in this cloud container (notes for this user)
- Not installed by the environment setup script (heavy). Install in a session when needed:
  `git clone --depth 1 https://github.com/debpalash/VoiceStudio.git /opt/voicestudio && cd /opt/voicestudio &&
  PATH=/root/.bun/bin:/root/.local/bin:$PATH OMNIVOICE_ANALYTICS_DISABLED=1 bun run setup:api` (CPU PyTorch, ~10 min).
- Start the headless backend: `cd /opt/voicestudio && OMNIVOICE_ANALYTICS_DISABLED=1 nohup .venv/bin/python -m uvicorn
  backend.main:app --host 127.0.0.1 --port 3900 &`, then poll `GET /health` until `"status":"ok"`.
- No GPU here: generation runs on CPU and is slow.
- Licences: the default `k2-fsa/OmniVoice` weights are **CC-BY-NC (non-commercial)**. Tell the user before using
  it for commercial/client work, and ask before downloading any model (state size + licence).
- Voice cloning only with the voice owner's consent.


---

# SKILL: whisper-transcribe

---
name: whisper-transcribe
description: Speech recognition / transcription / translation of audio or video with OpenAI Whisper (CLI `whisper`) or faster-whisper (Python, word timestamps). Use when the user wants a transcript, SRT/VTT subtitles, word-level timings for captions, or language detection.
---
# Whisper (source: github.com/openai/whisper; installed: openai-whisper + faster-whisper, CPU)

- CLI: `whisper input.mp4 --model small --output_format srt --output_dir out/` (add `--language fa`, `--task translate`, `--word_timestamps True`)
- Word timings (faster, CPU): 
  ```python
  from faster_whisper import WhisperModel
  m = WhisperModel("small", compute_type="int8")
  segs, info = m.transcribe("in.mp4", word_timestamps=True)
  ```
Models download on first use (openaipublic.azureedge.net for whisper, huggingface.co for faster-whisper); these hosts must be allowed by the network policy. No GPU here, so prefer tiny/base/small.


---

# SKILL: yt-dlp

---
name: yt-dlp
description: Download video/audio, subtitles, thumbnails and metadata from YouTube and ~1800 other sites with the installed yt-dlp CLI. Use when the user gives a video URL to fetch, wants audio extracted, a clip section, subtitles, or a reference video pulled from a link.
---
# yt-dlp (source: github.com/yt-dlp/yt-dlp, installed via pip)

- Best MP4: `yt-dlp -f "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b" -o "%(title)s.%(ext)s" URL`
- Audio only: `yt-dlp -x --audio-format mp3 URL`
- Section: `yt-dlp --download-sections "*00:01:00-00:01:30" URL`
- Subtitles: `yt-dlp --write-auto-subs --sub-langs en --skip-download URL`
- Info only: `yt-dlp -J URL` / `--simulate --print title`
Only download content the user has rights to use. Network policy must allow the site's hosts.


---

# SKILL: motionclone

---
name: motionclone
description: MotionClone (training-free motion cloning for controllable video generation, text-to-video / image-to-video guided by a reference video's motion). Use when the user asks to transfer/clone motion from a reference video to new generated content.
---
# MotionClone (source: github.com/LPengYang/MotionClone, code at /opt/claude-video-repos/LPengYang_MotionClone)

Research code based on AnimateDiff + Stable Diffusion 1.5. Requirements (see its README / environment.yaml):
an NVIDIA GPU with lots of VRAM, the conda env from environment.yaml, and SD1.5 / AnimateDiff motion-module / SparseCtrl weights from Hugging Face placed under `models/`.
Run: `python t2v_video_sample.py --inference_config configs/t2v_camera.yaml --examples configs/t2v_camera.jsonl` (or `i2v_video_sample.py`).
This container has no GPU, so tell the user it cannot run here. Use it on a GPU machine. For CPU-only motion work, use the code-driven motion skills instead.


---

# SKILL: awesome-claude-video-skills

---
name: awesome-claude-video-skills
description: Curated index of Claude video/motion skills (from zhuyansen/awesome-claude-video-skills). Use when the user asks which video skill to use, wants to find or install another video/animation skill, or compare options.
---
# Awesome Claude video skills (index)

`skills.json` in this folder is the full catalogue (name, repo, description, stars). Search it, e.g.
`grep -n -i caption <skill-dir>/skills.json` (top-level keys: generated, source, kinds, skills; open it to see the structure).
To install a listed skill: clone its repo and copy the folder that contains SKILL.md into ~/.claude/skills/<name>/.
Full README: /opt/claude-video-repos/zhuyansen_awesome-claude-video-skills/README.md
