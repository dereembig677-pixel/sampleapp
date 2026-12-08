Persian podcast reel rebuilt as footage + SaaS/UI motion graphics (1080x1920, 30 fps, 72.95 s).
Font: Vazirmatn (Farsi-digits build, OFL licence, fonts/OFL.txt) - one family, Light/Medium/Bold/ExtraBold/Black.
Colours: near-black UI, white + yellow #FFD60A only.
Pipeline: transcribe.py (Whisper large-v3) -> align.py (wav2vec2 Persian CTC) -> phrases.json/.js
 -> extract footage frames: ffmpeg -i in.mp4 -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.6" -q:v 3 ff/%05d.jpg
 -> node render.js frames 30 2189 - <i> 4  (4 workers) -> python3 mix.py -> ffmpeg encode.
Music: Mixkit "Digital Clouds" (Mixkit free licence). SFX: ghost-editor library.
