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

## 3. Lessons from past edits (apply every time)
From the MAHLIN clothing reel (Dec 2026); the full project is in `output/mahlin-clothing-project/`.
**Getting the files**
- Drive links: list a folder with the Google Drive connector, then download each file with
  `https://drive.usercontent.google.com/download?id=ID&export=download&confirm=t`.
- GitHub raw is blocked (403) from this container; npm, PyPI and Hugging Face work. Get fonts and models from those.
  A file of a few hundred bytes is an error page: check file sizes before using anything you downloaded.

**Raw phone footage**
- 4K HEVC 60 fps is often stored sideways. Check the rotation, then make one working file first
  (`transpose=…,scale=1080:1920,fps=30`) and build everything on that.
- The music is often baked into the voice track. You can't duck it, so keep SFX quiet and mix around it.

**Tracking text to the head**
- MediaPipe's `solutions` module is gone. Use YuNet face detection (HF `opencv/face_detection_yunet`) and the
  MODNet ONNX person matte (HF `Xenova/modnet`).
- Smooth the face track per shot and reset it at every cut. Apply the same camera transform (punch-in or zoom)
  to the track that you apply to the footage, so elements stay on the head.

**Graphics**
- In `render(t, layer)`, every draw helper must check its layer. Otherwise graphics are drawn twice
  (back + front + glass).
- After rendering, check every text on full-resolution stills:
  - Light or yellow text over light clothing needs a tinted glass card behind it.
  - Make each line shrink to fit a maximum width; long Persian CTA lines overflow at headline size.
  - Keep logos and wordmarks off the speaker's clothes.
- Palette, story-based motifs and sparse SFX are standing preferences: see `video-references`.
  These were the main fixes the user asked for (tech motifs on a clothing story, too many SFX after 10 s,
  colours that didn't match the footage).
- Transitions on human or fashion stories: a warm light leak or a soft blur, not a glitch.

**Transcript**
- The user corrects Persian ASR words after the first delivery: dialect words (e.g. «قدر»), dropped
  words («ضمانتم») and brand names («ماهلین»).
- Ask for the spelling of brand names up front. With the first delivery, list every word you are not sure of
  with its timestamp. Re-align (CTC) after every text correction.

**Render**
- Compositing in one Python process takes about 6 min for 39 s. Split it into 4 chunk workers and concatenate.

## 4. Before/after promo (offer after a finished edit)
The user wants these to promote their editing service; the template is in `output/mahlin-before-after-project/`.

**Layout** (light background, from the user's sample)
- Small «قبل» card (the raw cut, synced to the edit's timeline) on the left, behind.
- Big «بعد» card (the finished edit) on the right.
- Dark pill labels with a gold dot above each card.
- Call to action below: «"ادیت" رو کامنت کنید / تا ادیت ویدیوتون رو سفارش بدید», with «ادیت» in the accent colour.

**Colours** come from the video: background, ink and accent are sampled from the footage.

**Pipeline**
- `overlay.html` + `render_overlay.js` render bg.png plus the fg intro frames (0–2 s).
- `composite_ba.py` composites `before.mov after.mp4 overlay_dir out.mp4`:
  - cards with rounded corners, a cream border and soft shadows;
  - intro: each card slides up, scales .96→1 and goes from blurred to sharp;
  - audio is taken from the edit.
- Both sources must be 1080×1920 at 30 fps with the same length.
