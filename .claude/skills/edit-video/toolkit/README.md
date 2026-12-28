# Toolkit: Persian talking-head reel with designed motion graphics
Working code from the Dehnaad payroll reel (reference-22 style, v2). Copy it into a scratch work folder and
adapt the paths (`S=` / `W=` at the top of each file, the `@font-face` urls in gfx.html), the times and the texts.

| file | what it does |
|---|---|
| `align.py` | Persian CTC forced alignment (wav2vec2-large-xlsr-53-persian, hand-written Viterbi; no torchaudio needed) → word times. `python3 align.py audio16k.wav segs.json words.json`, no path editing needed |
| `refscan.py` | analyse a reference: frames, overview, strips around cuts, spectrogram, loudness, `strip` (zoom on an event), `fit` (spring or ease?). Usage in its header |
| `safecheck.py` | QC: solid text outside the safe zone, on transparent PNG frames; exit code 1 on a real violation |
| `mkmatte.py` | rembg `u2net_human_seg` person matte for chosen frame ranges → `mattes/mNNNNN.png` |
| `gfx.html` | canvas renderer, `render(t, pass)` with passes `behind` / `mask` / `front`; all elements of the playbook (kashida draw, sparkle sticker, glitch word, brand sticker, 3D keyword, glass cards, torn strip, marker strike, CTA badge, RTL word-by-word subtitles) |
| `rgfx.js` | Playwright: `node rgfx.js startFrame endFrame outroot` → `gfx/ gfxB/ gfxM/` PNG sequences (run 4 in parallel) |
| `comp.py` | OpenCV compositor: zooms, blur, colour worlds, bottom gradient, behind layer + matte, glass frosting, front layer, transitions (light leak, glitch, to-white, whip, RGB split + liquid, bloom, fog); `python3 -I comp.py x t1 t2…` renders stills only |
| `audio.py` | voice + quiet synthesized pad bed (no SFX); then `loudnorm=I=-14:TP=-1.5,volume=1.6dB,alimiter=limit=0.84` |
| `facecheck.py` | QC: front-layer graphics over the face (Haar box refined by the person matte) |

Fonts (Morabba, Peyda) are licensed and supplied by the user: never commit them.
See `../persian-motion-playbook.md` for the recipes, measured values and lessons.
