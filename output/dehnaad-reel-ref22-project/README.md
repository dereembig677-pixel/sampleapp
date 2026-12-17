# Dehnaad payroll reel - reference-22 style (v2)
Output: `output/dehnaad-reel-ref22-style.mp4` (1080x1920, 30 fps, 37.4 s, H.264 + AAC, -14.3 LUFS, -1.4 dBTP).

Pipeline:
1. `align.py` (CTC word alignment) -> `words.json` / `subs.json`
2. `mkmatte.py` - person matte (rembg u2net_human_seg) for the frames that have graphics behind the subject
3. `gfx.html` `render(t, pass)` via `rgfx.js` (Playwright) -> three transparent PNG passes:
   `gfxB/` behind the person, `gfxM/` glass-card mask, `gfx/` front (text, labels, subtitles)
4. `comp.py` - footage ops, colour worlds, bottom gradient -> behind layer -> person matte back on top
   -> frosted glass inside the mask -> front layer -> transitions
5. `audio.py` - voice + quiet synthesized pad bed (no sound effects) -> loudnorm -14 LUFS -> ffmpeg mux
6. `facecheck.py` - QC: front-layer graphics over the face (Haar box, refined with the person matte)

v2 corrections: no SFX; 19-23 s keywords are frosted-glass cards; headline at 1 s sits behind the head;
sparkle stickers go behind the person and their labels stay off the face; 33 s strike is a two-stroke marker;
end-month and CTA stacks lowered below the chin; Peyda replaces Vazirmatn.

Raw footage, the screen recording, the logo and the fonts are not committed.
`compare-with-reference.jpg`: reference frame vs v1, beat by beat. `v1-vs-v2-corrections.jpg`: the corrections.
