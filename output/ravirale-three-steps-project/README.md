# ravirale – three steps before going viral (10.2 s, 1080×1920, 30 fps)
Style: references 22–23 ("armchair kashida", NOT Joseph). Palette: white + gold `#F2B544` (from the gold arch in the set).
1. `python3 extract_card.py page.mp4 card` → cropped story frames for the phone card.
2. `node render_gfx.js gfx 0 307` → transparent graphics frames.
3. `python3 composite.py raw.mp4 gfx video_noaudio.mp4` → camera moves, lens intro, arch ring, whip, light leak, dim, graphics.
4. `python3 audio.py raw.mp4 <ghost-editor/library> mix.wav` → voice + ducked music + SFX at -14 LUFS.
5. `ffmpeg -i video_noaudio.mp4 -i mix.wav -c:v copy -c:a aac -b:a 192k -shortest out.mp4`
