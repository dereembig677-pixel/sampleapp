---
name: powerpoint-expert
description: The user's PowerPoint playbook — researched presentation-design rules plus how to build Persian (RTL) .pptx decks that look designed, not generated. Use for any PowerPoint, slide deck, پاورپوینت or ارائه request, together with the pptx skill (file mechanics) and graphic-design-principles (visual rules).
---

# PowerPoint expert (پاورپوینت حرفه‌ای)

Load order for a deck: this skill → `anthropic-skills:pptx` (pptxgenjs gotchas, validate, render QA) →
`graphic-design-principles` (checklist). Worked example: `presentations/perspective/build.js`.

## 1. Research-backed rules (gathered from the web)
- **One idea per slide.** If it needs two ideas, it needs two slides. (Lumen Learning, *Public Speaking*, ch. 13)
- **Assertion-evidence:** the title is a full claim ("Distant objects turn bluer"), the body is
  visual evidence (diagram, chart, image), not bullets. (Michael Alley; Harvard Catalyst slide guide)
- **Start on paper** (Garr Reynolds, Nancy Duarte): outline the story and sketch slides before opening software.
- **10-20-30** (Guy Kawasaki, pitch decks): ~10 slides, ≤20 minutes, body text ≥30 pt. A heuristic for pitches;
  for teaching decks use ~1.5–2 min per slide and body text ≥14–16 pt.
- **Word budget:** roughly 6×6 (six lines × six words) for live talks; pre-reads may carry more text.
- **White space and repetition:** same title position, fonts, colours and spacing on every slide of a type.
- No rule fits every talk: decide audience, goal (decide / teach / persuade) and live vs. pre-read first.

## 2. Structure
Cover (dark) → what/why → sections (with sections in the file) → application / so-what → closing message (dark)
→ sources. Dark–light–dark "sandwich". Speaker notes on every slide, in the deck's language.

## 3. Persian / RTL specifics
- Every text: `rtlMode: true, lang: "fa-IR", align: "right"`; also on layout placeholders and when filling them.
- Reading path starts top-right: put title and text on the right, the visual on the left; timelines and
  step sequences run right → left (step 1 on the right).
- Persian digits (۱۲۳) in text; correct ZWNJ (نیم‌فاصله): «می‌شود»، «نقطه‌ی»، «سه‌نقطه‌ای».
- Never add letter-spacing to Persian. Line spacing ~1.25× on slides (more for long paragraphs).
- English source lists: separate text box with `lang: "en-US"`, left-aligned.
- **User's fonts (standing preference): headings in Morabba (Bold; cover in "Morabba Black"), body in Peyda.**
  The user uploads the .ttf files; install them to `~/.fonts` + `fc-cache -f` for QA. Do not commit the font
  files (commercial licences). PowerPoint family names: "Morabba", "Morabba Black", "Peyda", "Peyda Med".
- Fallback fonts: **Vazirmatn** (free, Google Fonts / `npm i vazirmatn`); install it locally for rendering QA
  (`cp node_modules/vazirmatn/fonts/ttf/Vazirmatn-{Regular,Bold}.ttf ~/.fonts && fc-cache -f`).
  Tell the user to install it on the presenting machine, or swap the theme fonts (one place) for
  Peyda / IRANSans / Tahoma. Ask the user about fonts at the end, not the start.

## 4. Visual system
- Theme first (pptxgenjs structured deck: theme, `defineSlideMaster` layouts, placeholders, sections,
  `applyTheme` after writing). Run `applyTheme` with `NODE_PATH=<your node_modules>`.
- Topic-specific palette, 60-30-10: one dominant (dark), supporting tints, one sharp accent used sparingly
  for the focal point (e.g. the vanishing point dot in the perspective deck).
- One recurring motif across the deck; numbered circles / icons in circles for lists.
- Diagrams drawn natively (lines, `CUSTOM_GEOMETRY` polygons) so they stay editable and crisp.
- Vary layouts: two-column, timeline, 3-up comparison, process steps, 2×2 cards, icon grid, comparison rows.
- Never: accent lines under titles, edge stripes on cards, plain title+bullets slides, centred body text.

## 5. QA before delivery
`validate.py` → render to PDF/JPG → look at every slide (overflow, overlaps, number circles colliding with
wrapped titles, icons overlapping text) → fix in the generator → re-render → run the graphic-design checklist.

## 6. "3D" decks (real 3D renders)
Worked example: `presentations/perspective-3d/` (18 slides).
- Build the scenes in three.js (`scenes.js`: rounded boxes, soft shadows, RoomEnvironment light, fog for depth),
  bundle with esbuild and render to PNG in headless Chromium (`render.js`, flags
  `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`). ~1.5 s per 1200×1000 image.
- Render each scene in the deck palette, on the slide's light/dark background colour, so images sit seamlessly.
- Use them as full-bleed half-slide images (`sizing: cover`) and as framed figures; keep cameras level when
  the slide explains the horizon (horizon = image centre, so native overlay lines line up exactly).
- Add depth to native shapes with soft outer shadows on cards (opacity ~0.16, blur 14, offset 4).
- Bullets in RTL text render on the wrong side in LibreOffice previews; use plain lines or numbered badges.
- Leave a presenter name / class line on the cover for the user to fill in.
