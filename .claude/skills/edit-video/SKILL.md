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
   (white + yellow text, or white + the brand accent for product videos; YouTube safe zone, professional
   motion, exact subtitle sync, no grade, no music unless asked, targeted SFX, nothing over the mouth).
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
6. **Sound**: speech dominant and clean (limit clipping); SFX from the user's Google Drive, one per real
   on-screen event; music only if the user asks (then light and ducked); loudness -14 LUFS, true peak ≤ -1 dB.
7. **QC before delivering**: the graphic-design-principles checklist, full contact sheets, black/freeze detection, subtitle sync, Persian RTL/ZWNJ/
   digits, safe zone, audio balance. Fix and re-render.
8. **Deliver**: 1080×1920 H.264 High + AAC (encode command in section 3), < 100 MB if it goes into git; save the render project in
   `output/<name>-project/` (never commit licensed fonts); commit, push, send the file.

## 3. Techniques that worked (reference implementation: `output/dehnaad-project/`)
Reuse these scripts instead of starting from zero: `transcribe.py`, `align.py`, `face.py`, `matte.py`,
`headtrack.py`, `plate.py`, `gfx.html` + `render.js`, `composite.py`, `mix.py`, `mouthqc.py`.

**Pipeline.** `gfx.html` draws three transparent layers per frame with a deterministic `render(t, layer)`:
`back` (behind the speaker, cut by the rembg matte), `front` (over everything), `page` (unused now).
`node render.js gfx 30 <f0> <f1> <workerIndex> <workerCount>`. **workerCount must be ≥ 1** (`0 1` for one
process; `1 0` renders nothing). It deletes stale PNGs for layers that became empty, so re-render a range
after editing instead of wiping everything. `composite.py gfx comp <f0> <f1>` - run 4 in parallel.

**Mouth rule, checked by machine.** `face.py` → `faces.json` (Haar face box per frame; mouth box =
x+0.22w, y+0.62h, 0.56w × 0.34h). `mouthqc.py` maps the mouth box through each frame's shot transform,
pads it 60 px and fails if the front layer covers > 0.5 %. Run it after every composite; fix every frame
it lists. Typical offenders: elements that fly in from below through the face, bubbles that rise, scrims.

**Keyword behind the head.** Kashida word (`'ق'+'ـ'×n+'وانین'`) with the kashida run centred on the head x
(from the face track and the shot zoom), drawn on the back layer so the head covers only the stretch.

**Head-tracked hook graphics** (`headtrack.py`). LK optical flow on features in the head box
(forward-backward check, RANSAC similarity per frame) gives smooth sub-pixel motion but drifts when the
head turns; fuse it with the face detection low-passed (σ≈10 frames) to remove drift, then a light
smoothing. In `gfx.html` the whole layer gets `setTransform(k,0,0,k, hx−rx·k, hy−ry·k)` with
k = headScale(t)/headScale(ref), so at the reference time the layout is exactly the approved one.
Verify by drawing the track on frames (cross must stay on the nose).

**Graphics section on the speaker's own room** (`plate.py`, `pagecomp` in `composite.py`).
Clean plate = per-pixel median of every 12th frame with the dilated person matte masked out (skip
light-leak frames; do the median in 120-row strips, a full stack runs out of memory), holes filled
row-by-row with linear interpolation (wall and sofa are horizontal gradients), feathered blur on the
fill. The speaker is cut out (matte) and placed small at the bottom; transitions blend the 2×3 affine
matrices of the full shot and the small placement (expo in-out, ~0.5 s) for both the speaker and the
plate, so the room never jumps. Bring graphics in only after she has shrunk, take them out before she grows.

**Quality pass** (raw phone footage is ~3 Mbps HEVC):
`ffmpeg -i raw.mp4 -vf "hqdn3d=1.5:1.2:4:3,deband=1thr=0.012:2thr=0.012:3thr=0.012:range=18:blur=1" -fps_mode passthrough -an -c:v libx264 -crf 3 clean.mp4`
→ composite from `clean.mp4` (frame count must match), `INTER_LANCZOS4` for every zoom, detail-only
unsharp on the footage before the graphics (amount 0.7, σ 1.1, threshold 1.5), frames as JPEG q100 4:4:4.
Final encode:
`ffmpeg -framerate 30 -i comp/%05d.jpg -i mix_full.wav -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset veryslow -tune film -crf 13 -profile:v high -level 4.2 -x264-params "aq-mode=3:aq-strength=0.9:deblock=-1,-1" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -shortest -movflags +faststart out.mp4`
(≈15 Mbps, ≈75 MB for 40 s - still under GitHub's 100 MB).

**Negated word** («نه خلاصه»): red X drawn in two quick strokes (0.28 s), then the word cracks along a
slightly sloped line through its centre, halves drift apart (±16/18 px, ±2.5°) and turn grey, white flash
on the crack line; SFX: click on the X, sharp hit on the break.

**Sound** (`mix.py`): every cue is (time, file, gain, max length) with a measured onset per file so the
audible hit lands on the frame; voice chain HP 80 / LP 14k / gentle compressor; `loudnorm I=-14 TP=-1.5`.

**Process lessons.**
- Ask the Joseph-style question, then the brand/accent question; deliver the first ~5 s for approval.
- When a request is ambiguous ("don't go to the next screen"), ask with concrete options - the user's
  answer was narrower than either guess (keep layout, change only the background).
- Read the uploaded footage via a symlink, but if `cv2` suddenly returns empty frames, the upload was being
  restored - just rerun.
- Long renders: run them as background jobs and wait for the notification; commit scripts while waiting.
- Check every change on a few full-size test frames before the full render.
