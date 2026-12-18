Pipeline (1080x1920, 30 fps):
1. matte.py   - rembg u2net_human_seg person mattes for every frame (f30 -> m30).
2. overlay.py - builds overlay.html: all graphics + deterministic render(t, layer) ('b' behind people, 'f' front).
3. shoot.js   - Playwright renders transparent PNG layers per frame (needs the fonts in scratchpad/fonts).
4. comp.py    - footage -> behind text (masked by 3-frame median matte) -> punch-ins -> front graphics -> exposure flashes; piped to ffmpeg.
Audio: voice + Mixkit #644 bed sidechain-ducked + synthesized whooshes 0.3 s before flash peaks; loudnorm -14 LUFS, limiter (TP -2 dB).
Flash peaks: 3.40 / 9.46 / 12.28 / 17.55 s. Punch-ins: 6.52 (x1.12), 13.85 (x1.12), 18.75 (x1.08).
