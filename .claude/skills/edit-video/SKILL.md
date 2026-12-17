---
name: edit-video
description: Full professional short-form video editing workflow for this user (YouTube Shorts / Instagram reels, Persian or English). Activates and orchestrates all installed video skills. Use when the user types /edit-video, or asks to edit / ادیت a video, make a Short or reel, add subtitles, B-roll, motion graphics or sound design.
---

# /edit-video — orchestrates every video skill

**First, before anything else, ask the user (in their language):** «می‌خوای با سبک ادیت جوزپ ادیت بزنم یا نه؟»
("Do you want this edit in the Joseph editing style?"). Ask every time, even if they chose it before.
Yes → load `joseph-editing-style` and follow it. No → use their standing style from `video-references`.

Arguments (optional): the user's brief, timeline notes, fonts, references.

**Also read `persian-motion-playbook.md`** (in this folder) before any Persian talking-head edit or any edit
with designed motion graphics: the user's feedback rules, Persian type tricks, the element catalogue with exact
recipes, the behind-subject / glass layer pipeline and the QC that catches real bugs. Working code: `toolkit/`.

## Hard rules from the user's feedback
- **Nothing over the face** - no text, sticker, scribble or badge. Run `toolkit/facecheck.py` on every render.
- **No sound effects and no background music unless the user asks** (or the chosen style needs them - then ask).
  Default audio = the original voice, loudness-normalised.
- **Keep the footage's original colour and light** - no grade, vignette, colour wash or gradient over the video unless
  asked; even a reference's "look" is applied to the graphics, not the footage. Check text contrast on the bright original.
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
5. **Build**: graphics in an HTML canvas page with a deterministic `render(t, pass)` (behind / mask / front),
   rendered with Playwright to transparent PNGs; person matte with rembg `u2net_human_seg`; composite in
   Python/OpenCV (zooms, B-roll, VFX, matte, glass frosting); render in parallel workers (`toolkit/`).
6. **Sound**: speech dominant and clean (limit clipping), no music bed unless asked; **no SFX
   unless asked**; loudness -14 LUFS, true peak ≤ -1 dB (limit at 0.84 before AAC).
7. **QC before delivering**: the graphic-design-principles checklist, full contact sheets (4 fps, whole video),
   face-overlap check, black/freeze detection, subtitle sync, Persian RTL/ZWNJ/digits, text widths measured,
   safe zone, audio balance, no long frozen ending. Fix and re-render.
8. **Deliver**: 1080×1920 H.264 + AAC, < 100 MB if it goes into git; save the render project in
   `output/<name>-project/` (never commit licensed fonts); commit, push, send the file.
