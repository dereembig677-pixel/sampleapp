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
8. **Deliver**: vertical reels 1080×1920; a 16:9 source stays 1920×1080 (never reframe unless asked).
   H.264 + AAC, < 100 MB if it goes into git; save the render project in
   `output/<name>-project/` (never commit licensed fonts); commit, push, send the file.

## 3. Lessons learned (Farzam physics intro, 16:9 talking head, Dec 2026)
**Process**
- Always send a **5–10 s preview** first and wait for approval before the full render; the user iterates
  in small rounds (style → palette → look → crop → file size). Keep every step re-renderable.
- **Never "correct" what the speaker says by guessing.** Whisper/CTC heard «چهل و یک» (41); I changed it to
  ۶۱ from a shaky decode and the user had to fix it. Show the transcript's number, or ask.
- Raw footage can already contain baked-in transitions (light-leak / white flashes) — check cuts with
  scene detection and full-res frames before adding zooms or transitions over them.
- Assets the user names (logos, icons) usually live in their Drive folder (`لوگو` subfolder). Use those, not
  web copies; if one is missing (e.g. YouTube), say so and ask them to upload it. PNGs with a black
  rounded-square background: key it out by flood-filling from the corners.

**Look (only when asked; default is natural footage)**
- Retouch = remove only the **mid-frequency band** on a skin mask (YCrCb skin range × person matte):
  `lo = blur(σ3)`, keep `fine = f − blur(σ0.9)`, blend ~0.6. Bilateral filtering looked plastic/posterised.
- Grade: gentle S-curve (0.16), highlight roll-off for bright screens, slight teal shadows, saturation
  +6% with skin excluded. The user found a warm result too warm → keep it **neutral-to-slightly-cool**
  (B ×1.018, R ×0.972). No extra warmth on skin.
- Sharpen **after** any crop/scale, luminance-limited (clip ±0.05) and masked off skin — no halos.
- Show a before/after crop of the face before rendering the full video.
- **Crop** away walls/bezels/margins when the user wants "only the monitor and the speaker": find the
  screen bounds from brightness profiles, crop 16:9 inside them, scale back to 1920×1080; apply the
  same crop to the person matte.

**Graphics**
- Palette **80% harmony / 20% contrast** with the footage (video's own colours + its complement), soft
  glows, not neon. Minimal small subtitles (white on a dark translucent rounded box, bottom centre).
- Keyword icons: glossy app-icon tiles pop in large when the word is said, then shrink into a tray —
  put the tray **top-centre and reasonably big (~110 px at 1080p)**, not a small corner stack.
- Call-to-action ("join the Telegram channel"): fade the footage into a clean motion-graphic page that
  gathers the keyword tiles + Telegram/website cards; social icons (Instagram/Aparat/YouTube) pop as
  they are named. Slide the subtitle lower on that page so nothing overlaps.
- Lists of names (top-ranked students): pop-up chips with a small medal, staggered ~0.1 s, in grids
  beside the speaker. Partner/brand mentions: their logos on white cards, popping as each is named.

**Sound**
- Music the user can actually hear: about **18–20 LU under the voice** (voice −14 LUFS → music ≈ −33 LUFS),
  sidechain-ducked, a little louder on graphic-only pages. −23 dB under a −10 LUFS track was inaudible.
- Pick soft tracks from the user's Drive "Background tracks" folder; measure loudness/LRA first.

**Rendering pipeline (resumable)**
- Overlays: one HTML page with `render(t, layer)` → Playwright screenshots (front layer + a "back" layer
  only where something sits behind the speaker). Composite in Python per 300-frame segment, 4 workers
  (`xargs -P 4`), delete each segment's PNGs after encoding. A segment script that skips finished
  chunks survives container restarts — after a restart (`uptime` ≈ 0 min) just re-run it.
- Full 2 min at 1080p60 with retouch/grade ≈ 25 min on 4 cores.
- **File size:** encode the chunks directly as **H.265 (libx265 CRF 20, preset slow, `-tag:v hvc1`)** —
  same look, ~33% smaller than H.264 CRF 18 (100.7 MB → 67.8 MB for 2:04 at 1080p60). Re-render from
  frames rather than transcoding the finished file (no generation loss). Mention that very old players
  can't open HEVC; offer H.264 "slower" as the compatible alternative.
