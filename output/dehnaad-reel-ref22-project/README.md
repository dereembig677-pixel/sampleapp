# Dehnaad payroll reel - reference-22 style
Output: `output/dehnaad-reel-ref22-style.mp4` (1080x1920, 30 fps, 37.9 s, H.264 + AAC, -14.3 LUFS, -1.3 dBTP).
Pipeline: `align.py` (CTC word alignment) -> `subs.json` -> `gfx.html` render(t) via `rgfx.js` (Playwright, transparent PNGs)
-> `comp.py` (footage ops, transitions, bottom gradient, graphics) -> `audio.py` (voice + pad bed + SFX) -> ffmpeg mux.
Raw footage, the screen recording and the logo are not committed (they live in the user's Drive folder).
`compare-with-reference.jpg`: reference frame vs this edit, beat by beat.
