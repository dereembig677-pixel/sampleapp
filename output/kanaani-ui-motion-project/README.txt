Persian podcast reel rebuilt as footage + SaaS/UI motion graphics (1080x1920, 30 fps, 72.95 s).
Font: Vazirmatn (Farsi-digits build, OFL licence, fonts/OFL.txt) - one family, Light/Medium/Bold/ExtraBold/Black.
Colours: near-black UI, white + yellow #FFD60A only.
Pipeline: transcribe.py (Whisper large-v3) -> align.py (wav2vec2 Persian CTC) -> phrases.json/.js
 -> extract footage frames: ffmpeg -i in.mp4 -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.6" -q:v 3 ff/%05d.jpg
 -> node render.js frames 30 2189 - <i> 4  (4 workers) -> python3 mix.py -> ffmpeg encode.
Music: Mixkit "Digital Clouds" (Mixkit free licence). SFX: ghost-editor library.

v2 (kanaani-ui-motion-v2.mp4) - light "stacked cards" style from reference 22:
- gfx2.html: off-white bg, one stage card, navy label pill with gold dot, navy captions with one gold key word.
  Content inside the card enters with push (3D Y-turn), rise (3D X-tilt) or spin (app-icon rotate), footage
  shrinks into padding before leaving, slow drift-zoom on every segment. Render: PAGE=gfx2.html node render.js ...
- Font: Morabba only (licensed, NOT in git): put Morabba-*.ttf in fonts2/ next to gfx2.html.
- SFX: the user's Google Drive library (sound/sfx/SFX_UI and "UI SFX ( CUTFLOW )"): whoosh1, tonal-whoosh,
  zoom-out (transitions: push/rise/spin), pop, click2/4/5, select2, ui6, sharp-hit, text-anim, error-low, unlock.
  Download: https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t

v3 (kanaani-ui-motion-v3-fullscreen.mp4): gfx3.html = v2 made full screen. Full-bleed footage with punch-in zooms,
frosted caption plate that also hides the source's burned-in subtitles, hook headline in the first 3 s.
Render: PAGE=gfx3.html node render.js frames3 30 2189 - <i> 4
Before/after (kanaani-before-after.mp4): ba.html + ba_render.js, reads ff/ (raw) and frames3/ (edit):
node ba_render.js framesBA 30 2189 - <i> 4 ; same audio mix as v2/v3.
