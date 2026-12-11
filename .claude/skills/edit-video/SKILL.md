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
   For code-drawn motion graphics read `references/canvas-motion-pipeline.md` first (accumulated motion
   blur with dense sampling on fast moves and none across cuts, world + camera, Persian text in canvas,
   pixel-bound title fitting, generated tyre tracks, grain, asset prep).
6. **Sound**: speech dominant and clean (limit clipping), light ducked music, sparse SFX on real moments;
   loudness -14 LUFS, true peak ≤ -1 dB.
7. **QC before delivering**: the graphic-design-principles checklist, full contact sheets, black/freeze detection, subtitle sync, Persian RTL/ZWNJ/
   digits, safe zone, audio balance. Fix and re-render.
8. **Deliver**: 1080×1920 H.264 + AAC, < 100 MB if it goes into git; save the render project in
   `output/<name>-project/` (never commit licensed fonts); commit, push, send the file.

## 3. Rebuilding a reference motion graphic ("make it like this video")
The user wants it **as close to the reference as possible**, then improved; not a loose interpretation.
1. Save the reference (CLAUDE.md steps), contact sheet at 10 fps, write the beat map with times.
2. Before the first delivery, compare **side by side at the same timestamps** and match by measurement:
   object positions/angles/sizes as fractions of the frame, title box, text lines, when each move starts
   and settles, cut points, camera moves. Only adapt what the language forces (Persian RTL write-on).
3. Ask early, in one message: the exact licensed font weights needed (the user owns Peyda and Morabba)
   and ready-to-paste **image prompts** for anything photoreal (the user generates them). Meanwhile build
   with placeholders so the next round only swaps assets.
4. Write the on-screen copy as fluent, personal Persian (a small story across the beats), not a literal
   translation; keep the reference's rhythm (short lines, one accent word).
5. Expect several feedback rounds; after each, re-render the whole piece and send it with a short list
   of what changed. Add every new preference to `video-references`.
