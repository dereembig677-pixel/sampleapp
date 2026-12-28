---
name: edit-video
description: Full professional short-form video editing workflow for this user (YouTube Shorts / Instagram reels, Persian or English). Activates and orchestrates all installed video skills. Use when the user types /edit-video, or asks to edit / ادیت a video, make a Short or reel, add subtitles, B-roll, motion graphics or sound design.
---

# /edit-video — orchestrates every video skill
## MASTER WORKFLOW (user's permanent rules; they win over everything below and over other skills' defaults)
Priority: latest user/client words > named style > this block > the rest. Applies to every video edit, any language, no command needed.
1. **Skills**: before starting, survey all installed editing skills, read the relevant SKILL.md files and combine their best techniques. Missing skill: say so honestly, never pretend.
2. **Named style = exclusive**: use only that look, no other style unless authorised; technical skills (render, transcript, mask, sound, QC) are fine. Style already named: skip the Joseph question.
3. **Analyse first**: watch ALL raw footage with audio, and references in full. Know dialogue, story, audience, tone, product, purpose. Fix the creative direction, then edit.
4. **Craft**: visual hook, purposeful pacing; fitting text animation, motion graphics, transitions, zooms, camera moves, B-roll, masks, grading, 3D. Make original assets when needed.
One palette, clear hierarchy, max 2 font families. Complexity fits subject and client; no generic AI look or needless effects. Keep key dialogue and product details.
Never cover face or product. Accurate captions, Persian RTL, safe zones, smooth curves.
5. **Sound design is ON by default** (replaces every older "no SFX unless asked" rule; user says no SFX = none). Use the sound skills plus `~/Documents/SFX-archive`
(compilations: cut out single hits, sync them to the frame). New files: drive.google.com/drive/folders/1Nrmz_YDTXLYiAp1PYQN_4-aqByUREhdH
Licensed or original music, clear voice, balanced mix. Never reuse audio/footage of references.
6. **QC**: review the whole finished video: captions, animation, masks, sync, pacing, colour, framing, continuity. Fix defects, leave approved parts alone.
7. **Deliver** a high-quality MP4 AND an editable project ZIP. Never stop at a plan when the assets exist: finish the edit.


**First, before anything else, ask the user (in their language):** «می‌خوای با سبک ادیت جوزپ ادیت بزنم یا نه؟»
("Do you want this edit in the Joseph editing style?"). Ask every time, even if they chose it before.
Yes → load `joseph-editing-style` and follow it. No → use their standing style from `video-references`.

Arguments (optional): the user's brief, timeline notes, fonts, references.

**Also read `persian-motion-playbook.md`** (in this folder) before any Persian talking-head edit or any edit
with designed motion graphics: the user's feedback rules, Persian type tricks, the element catalogue with exact
recipes, the behind-subject / glass layer pipeline and the QC that catches real bugs. Working code: `toolkit/`.

## Hard rules from the user's feedback
- **Nothing over the face** - no text, sticker, scribble or badge. Run `toolkit/facecheck.py` on every render.
- **No sound effects unless the user asks** (or the chosen style needs them - then ask). Voice + quiet music bed. [SFX rule replaced by MASTER WORKFLOW 5]
- **Research the effect online before building it**, compare the edit side by side with the reference, cite sources.
- **Watch your own render** (4 fps sheets of the whole video + full-res crops of each designed moment) and fix
  bugs before delivering.
- Opening hook graphics look best **behind the subject** (person matte); list items as **premium elements**
  (e.g. frosted glass), not flat stickers; a strike-through is a **hand-drawn marker**, not a thin line.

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
   - `pixel-square-hook` for square-pixel trails in the hook (approved by the user; colour from the edit's palette).
   - `voicestudio` for voice-over / narration / dubbing (local TTS; check the model licence first — OmniVoice is non-commercial).
   - `joseph-editing-style` when the user said yes to the Joseph style (or asks for a planning
     document per script line, or a sound cue sheet).
6. If the user gives a reference video: follow CLAUDE.md — save it into `video-references` first. Then analyse it with
   `toolkit/refscan.py` and the method in `persian-motion-playbook.md` §8, and measure instead of guessing.

<!-- joseph-8:start -->
## 1b. The 8 Joseph-course skills: choose and combine automatically
Full index: `joseph-8-index.md` in this folder. The question at the top stays first. Then:
- **"Yes, Joseph style"** → `joseph-editing-style` sets the look (white + blue). Add only the layers below, no second style.
- **"No"**, or the user names another look → choose ONE style from the brief, say it in one line, and load it:
  podcast, interview, two speakers, long recording → `premium-podcast-editing` · list or tips reel, face always visible → `viral-instagram-reel-editing` ·
  business, marketing, funnel, numbers → `kallaway-editing-style` · ideas, psychology, quiet → `minimal-talking-head-editing` · one expert, premium set → `premium-talking-head-editing`.
  None fits, or the user wants their usual look → standing style from `video-references`, as before.
- **Layers for every edit**: `short-form-editing-psychology` before the plan (hook, chapters, rests) · `video-design-principles` for layout and as a check of the render ·
  `professional-sound-design` after the picture is approved. It adds effects only if the user agreed; otherwise use its `--no-sfx` mix.
- **Rules of this file win** over the 8 skills: nothing on the face, no unasked effects, safe zone, no bounce, no Gemini. The user's text colours (white + yellow `#FFD60A`; Joseph style white + blue) [SFX rule replaced by MASTER WORKFLOW 5]
  replace a skill's accent unless the user chose that skill's own look: set them in the spec's `palette` (`special`, `vibrant`).
- **Engine**: these skills render with their own `engine/` (canvas + ffmpeg). Use `toolkit/` here for person mattes (behind-subject text), Persian forced alignment and `facecheck.py`;
  HyperFrames, Remotion or Three.js for a shot the engine cannot draw, imported as a clip; `sound-effects` for real recordings (`--library`).
<!-- joseph-8:end -->

<!-- client-reference:start -->
## 1c. Clinic and medical Reels: `client-reference-style`
For clinic or doctor Reels, or «ادیت دکتر», load `client-reference-style` and use only that style (after the question at the top).
The hard rules of this file still win.
<!-- client-reference:end -->

<!-- kadr:start -->
## 1d. Kadr style (سبک کادر): `kadr-glow-style`
Load it, and only it, when the user says «سبک کادر», "Kadr style", "reference 25" or «سبک سؤال و جواب فونت». The style is then named, so skip the Joseph question.
- Fits: question → answer → "but…" → recommendation scripts (comparisons, "which X for Y", tips by a single expert, plain dark clothes).
  If the user has not named a style and the script has this shape, you may suggest it in one line; never apply it unasked.
- Its orange / red / green text and visible overshoot are part of the look and win over white + yellow and "no bounce". Face, safe zone, RTL and sync rules still apply.
- It has its own renderer (`kit/`): do not build it with the Joseph engine.
<!-- kadr:end -->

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
5. **Build**: graphics in an HTML canvas page with a deterministic `render(t, pass)` (behind / mask / front),
   rendered with Playwright to transparent PNGs; person matte with rembg `u2net_human_seg`; composite in
   Python/OpenCV (zooms, B-roll, VFX, matte, glass frosting); render in parallel workers (`toolkit/`).
6. **Sound**: speech dominant and clean (limit clipping), light ducked music ~19 dB under the voice; **no SFX [SFX rule replaced by MASTER WORKFLOW 5]
   unless asked**; loudness -14 LUFS, true peak ≤ -1 dB (limit at 0.84 before AAC).
7. **QC before delivering**: the graphic-design-principles checklist, full contact sheets (4 fps, whole video),
   face-overlap check, `toolkit/safecheck.py` on the text layer, black/freeze detection, subtitle sync, Persian RTL/ZWNJ/digits, text widths measured,
   safe zone, audio balance, no long frozen ending. Fix and re-render.
8. **Deliver**: 1080×1920 H.264 + AAC, < 100 MB if it goes into git; save the render project in
   `output/<name>-project/` (never commit licensed fonts); commit, push, send the file.
