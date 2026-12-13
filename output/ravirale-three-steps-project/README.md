# ravirale – three steps before going viral (10.24 s, 1080×1920, 30 fps)
v2 = revision per the client's master brief: original audio only (stream-copied, bit-identical), full synced
subtitles, two font families (Morabba + Doran), two colours (white + gold #F2B544), phone mockups with depth,
service column beside the speaker, warm light sweep, «ویرال» with controlled overshoot + underline, CTA.
1. `python3 extract_card.py page.mp4 card` → cropped story frames per phone example.
2. `node render_gfx.js gfx 0 307` → transparent graphics frames (fonts in ../fonts, see FONTS.txt).
3. `python3 composite.py raw.mp4 gfx video_noaudio.mp4` → camera moves, lens intro, arch ring, whip, light sweep, graphics.
4. `ffmpeg -i video_noaudio.mp4 -i raw.mp4 -map 0:v -map 1:a -c copy -movflags +faststart out.mp4` (original audio untouched).
Subtitle text: Whisper large-v3, checked with Persian wav2vec2 CTC (jonatasgrosman/wav2vec2-large-xlsr-53-persian).
