Rebuild of reference 22 (light-to-dark empire infographic), 1080x1920, 60 fps (FPS env in render.js), 15.8 s.
figure.png - user-supplied photo, background removed with rembg (isnet-general-use)
gfx.html  - all graphics, deterministic render(t) on a canvas (figure, skyline, wheel, chart all drawn in code)
render.js - node render.js OUTDIR  (env FROM/NF for a frame range) -> PNG frames via Playwright
sound.py  - voice (Demucs-separated from the reference) + synthesized music bed + SFX cue list
Encode: ffmpeg -framerate 30 -i frames/%04d.png -f f32le -ar 48000 -ac 2 -i mix.f32 ... loudnorm I=-14 TP=-1.5
Font: Inter / Inter Display (system, SIL OFL).
