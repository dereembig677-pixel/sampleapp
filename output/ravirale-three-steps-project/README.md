# ravirale – three steps before going viral (10.24 s, 1080×1920, 30 fps)
v4 (current) = v3 + head tracking: OpenCV face tracking -> head box incl. hood per frame; every title block rides
≥30 px above the tracked head (checked on all 308 frames: nothing touches the head/face). Medium/close shots framed
lower for headroom; phone card moved/narrowed; handle pill lowered. Original audio only.
v3 (current) = v1 style (refs 22–23, white + gold #F2B544) with corrections: nothing over the speaker's face
(graphics checked per frame, light leak masked off the face), Instagram safe zone (text in x 60–900, y 250–1420),
original audio only (stream-copied, bit-identical; no music/SFX), and the missing 9–10 s line «باید انجامش بدی».
1. `python3 extract_card.py page.mp4 card` → cropped story frames for the phone card.
1b. `python3 track_head.py raw.mp4 face.json && python3 head_out.py face.json composite.py head.json` → per-frame head box.
2. `node render_gfx.js gfx 0 307` → transparent graphics frames (fonts in ../fonts, see FONTS.txt).
3. `python3 composite.py raw.mp4 gfx video_noaudio.mp4` → camera moves, lens intro, arch ring, whip, light leak, dim, graphics.
4. `ffmpeg -i video_noaudio.mp4 -i raw.mp4 -map 0:v -map 1:a -c copy -movflags +faststart out.mp4`
