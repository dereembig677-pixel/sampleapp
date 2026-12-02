Joseph-style edit of the MediaKey hiring clip (15.5 s).
Render: node render.js frames; python3 composite.py raw.mp4 frames video_noaudio.mp4; python3 sound.py raw.mp4 mix.f32 (then loudnorm I=-14 TP=-1.5) and mux.
Fonts: Inter Display (system), Instrument Serif Italic (OFL, download to ../fonts/IS.ttf; not committed).
SFX and music are synthesised in sound.py (no third-party audio).
