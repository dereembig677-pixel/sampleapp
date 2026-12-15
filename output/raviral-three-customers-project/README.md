# Raviral – "three customer types" reel (neon-glow style, refs 22–25)

- `aligned.json` – CTC-aligned word timings (wav2vec2-large-xlsr-53-persian), from `align.py`.
- `overlay.html` – all graphics, `render(t)` draws one frame on a 1080×1920 canvas.
- `rend.js` – renders overlay frames with Playwright: `node rend.js ov 0 1584`.
- `composite.py` – zooms, studio/team cards, viral showcase, police lights, transitions; `python3 composite.py render out.mp4`.

Needs (not committed): `fonts/` (Morabba, DoranNoEn, Hediyeh – licensed) next to `overlay.html`,
and `../raw/` with `raw.mp4`, `raw.wav`, `viral2.mp4`, `viral3.mp4` (from the Google Drive folder).
No colour grading, no music, no SFX: the original audio is copied unchanged.

## v2 – maximal (output/raviral-three-customers-v2-maximal.mp4)
- Two fonts only: Morabba (all weights) + DoranNoEn. Palette sampled from the sets (coral, sky, electric blue, violet, amber, cream, navy).
- `seg.py` – person matte per talking-head frame (rembg u2net_human_seg) → `../mask/`, used to put words/numbers behind the speaker.
- `overlay2.html` renders two layers (`render(t,'back')` behind the speaker, `render(t,'front')`); `rend2.js` writes `ov2/b_*.png` + `ov2/f_*.png`.
- Studio/team pages use the palette of `studio-palette-reference.png` (`studio_pal.json`): off-white glow, white disc + thin ring dial.
- `hand3.png` – the user's hand sticker (cut out from yellow); `hand3.js` is generated from it (base64) for the canvas.
- `python3 composite2.py render out.mp4 ov2`

## v3 (output/raviral-three-customers-v3.mp4, 38.3 s)
- Studio tour compressed from 20.8 s to 6.27 s: five rooms (source frames 285/429/597/675/804, ~1.25 s each, 6-frame crossfades). Everything after moves 14.5 s earlier; audio cut the same way.
- Studio/team pages: palette from the studio footage (slate teal, wine, beige) + coral accent (`studio_pal.json`).
- CTA block lowered/zoom capped so nothing covers the face.
- `node rend3.js ov3 0 1149` (output-frame -> logical-time map), then `python3 composite3.py render3 out.mp4`.
