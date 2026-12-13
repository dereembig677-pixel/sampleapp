---
name: edit-video
description: Full professional short-form video editing workflow for this user (YouTube Shorts / Instagram reels, Persian or English). Activates and orchestrates all installed video skills. Use when the user types /edit-video, or asks to edit / ادیت a video, make a Short or reel, add subtitles, B-roll, motion graphics or sound design.
---

# /edit-video — orchestrates every video skill

**First, before anything else, ask the user (in their language):** «می‌خوای با سبک ادیت جوزپ ادیت بزنم یا نه؟»
("Do you want this edit in the Joseph editing style?"). Ask every time, even if they chose it before —
**unless the request itself already answers it** (e.g. "don't use Joseph", "use the style of references 22–23"):
then don't ask again, just follow it.
Yes → load `joseph-editing-style` and follow it. No → use their standing style from `video-references`.

Arguments (optional): the user's brief, timeline notes, fonts, references.

## 0. Make sure the tools exist
The cloud container is wiped between sessions. If `~/.claude/skills/ffmpeg-skill` is missing, run
`bash scripts/install-video-skills.sh` first (installs all 15 video repos as skills, yt-dlp, Whisper,
faster-whisper, PyTorch). For Persian subtitle alignment also `pip install transformers rembg onnxruntime`.
Known limits of this container (Dec 2026): GitHub release downloads are blocked (rembg can't fetch its
models) and models that need `trust_remote_code` (e.g. BiRefNet) are refused — **don't design an edit that
depends on a person matte** unless a matte already works. Hugging Face models without remote code work
(Whisper large-v3, Persian wav2vec2 CTC). OpenCV's bundled Haar face cascade works offline (head tracking).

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
4. **B-roll**: free licensed sources (Mixkit pages now sit behind a Cloudflare challenge; Pexels/Pixabay
   block bots). Use the client's own material first (screen recordings, portfolio) and the licensed
   `~/.claude/skills/ghost-editor/library` (music + SFX with `manifest.json` licences) when audio is wanted.
   Public Google Drive folders: list with `https://drive.google.com/embeddedfolderview?id=<folder>`, download
   with `https://drive.usercontent.google.com/download?id=<file>&export=download&confirm=t`.
   Never Gemini / Nano Banana. Credit sources in `CREDITS.txt`.
5. **Build**: graphics in an HTML canvas page with a deterministic `render(t)`, rendered with Playwright to
   transparent PNGs; composite in Python/OpenCV (zooms, B-roll, VFX, matte); render in parallel workers.
6. **Sound — default is the ORIGINAL AUDIO ONLY.** No background music, no SFX, no whooshes, no processing
   unless the user explicitly asks for them in this edit (this user rejected added music/SFX). Mux the
   source audio untouched: `ffmpeg -i video.mp4 -i raw.mp4 -map 0:v -map 1:a -c copy -movflags +faststart out.mp4`
   — **no `-shortest`** (it drops the last audio packet) — and verify with `-map 0:a -c copy -f md5 -` that
   the output audio hash equals the source. Only when music/SFX are requested: speech dominant, light
   ducked music, sparse SFX on real moments, -14 LUFS, true peak ≤ -1 dB.
7. **QC before delivering**: the graphic-design-principles checklist, full contact sheets, black/freeze detection, subtitle sync, Persian RTL/ZWNJ/
   digits, safe zone, audio balance. **Automated per-frame checks on the graphics layer** (alpha > ~30):
   (a) nothing inside the tracked head box (see §3) — include soft shadows, glows, cards and light effects;
   (b) all text inside the safe zone; (c) every spoken line has on-screen text. Then look at full-size
   frames at every moment the user is likely to check. Fix and re-render.
8. **Deliver**: 1080×1920 H.264 + AAC, < 100 MB if it goes into git; save the render project in
   `output/<name>-project/` (never commit licensed fonts); commit, push, send the file.

## 3. Lessons from client revisions (keep applying these)
- **Nothing on the speaker's head or face — the hood/hair/hat counts, not just the face.** A fixed estimate
  of where the head is fails (people lean, the camera reframes). Do it properly:
  1. Track the face per output frame (OpenCV `haarcascade_frontalface_default.xml` on half-res frames,
     ROI around the speaker, reject jumps, 7-frame smoothing).
  2. Head box = face box expanded: top `y − 0.55·h` (hood), x `−0.5·w … +1.5·w`, bottom `y + 1.15·h` (chin).
     Calibrate once by drawing it on 2 frames.
  3. Map it through the same camera transform as the composite → output coords; smooth only inside a
     continuous shot (never across cuts/whips).
  4. **Text blocks track the head**: each title group is translated so its bottom sits ≥ 30 px above the head
     top (follows her smoothly), clamped to the safe zone; scale it down only if it can't fit.
  5. If there is not enough headroom, **reframe** (crop the medium/close shot lower, anchor a push-in to the
     top edge) instead of cramming text. Side elements (phone cards) go fully left/right of the head box
     *including their shadow*, and enter after the camera move has settled.
  6. Light leaks/flashes: multiply them by a soft mask so they don't wash over the face.
- **Every spoken line needs on-screen text**, including the last line before the end (the user caught a
  missing 9–10 s line). In the keyword/kashida style a "small line" next to the big word is enough; it does
  not have to become full subtitles.
- **Revisions = minimal corrections to the approved style.** When the user pastes a long generic "master
  revision" brief and then says "forget it, keep the previous style, just fix X", restore the previous
  version from git (`git show <commit>:path`) and change only X. Keep each version as `-vN.mp4`.
- **Uncertain words**: if Whisper runs disagree, greedy-decode the segment with the Persian wav2vec2 CTC model
  as a tie-breaker, pick the reading that fits the grammar (e.g. singular «بفرست» → «بدی»), and tell the user.
- **Kashida display words (refs 22–23)**: render the word with ~40 tatweels on an offscreen canvas, find the
  longest run of identical columns (the stroke), then draw left part + 1-px stroke column stretched to any
  width + right part → perfectly smooth stretch/retract animation. Only between letters that join.
- **Fonts**: Doran's Latin glyphs are a serif; Morabba's Latin is a clean sans — use Morabba for handles/URLs.
  When the user asks for "white + a colour from the video palette", sample the set (e.g. gold arch → `#F2B544`).
