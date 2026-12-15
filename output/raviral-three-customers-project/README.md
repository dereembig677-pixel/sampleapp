# Raviral – "three customer types" reel (neon-glow style, refs 22–25)

- `aligned.json` – CTC-aligned word timings (wav2vec2-large-xlsr-53-persian), from `align.py`.
- `overlay.html` – all graphics, `render(t)` draws one frame on a 1080×1920 canvas.
- `rend.js` – renders overlay frames with Playwright: `node rend.js ov 0 1584`.
- `composite.py` – zooms, studio/team cards, viral showcase, police lights, transitions; `python3 composite.py render out.mp4`.

Needs (not committed): `fonts/` (Morabba, DoranNoEn, Hediyeh – licensed) next to `overlay.html`,
and `../raw/` with `raw.mp4`, `raw.wav`, `viral2.mp4`, `viral3.mp4` (from the Google Drive folder).
No colour grading, no music, no SFX: the original audio is copied unchanged.
