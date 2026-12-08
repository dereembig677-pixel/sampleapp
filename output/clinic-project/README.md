# Clinic reel (Azerbaijani Turkish -> Persian subtitles)

Output: `../clinic-reel-fa.mp4` (1080x1920, 30 fps, 48.9 s, H.264 + AAC, -14 LUFS / -1.5 dBTP).
Style: Joseph structure + Arabic-Reels text ideas; white text + one caramel accent taken from the
footage (cream walls, mocha uniform). Fonts: Morabba Regular / SemiBold (user-supplied, not committed).

Pipeline (raw files, fonts and sounds downloaded from the user's Drive into a scratch folder):
1. `python3 build_data.py` -> `timeline.json` (cuts, framings, subtitle timing, graphic cues).
   Subtitle timing = the user's Persian lines placed on Whisper large-v3 word times of the Azerbaijani speech.
2. `node render_gfx.js timeline.json <fontdir> gfx 0 1468 1` -> transparent PNG overlays
   (`graphics.html`, deterministic `render(t)`; `back/` = word behind the head).
3. `python3 composite.py timeline.json <rawdir> gfx video.mp4` -> grade, zoom framings,
   rembg (u2net_human_seg) rotoscope matte, overlays.
4. `python3 mix_audio.py timeline.json <rawdir> <snddir> mix.wav` -> voice cleanup, ducked music, SFX, loudnorm.
5. `ffmpeg -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k out.mp4`

Sound (from the user's Drive "0-asits/sound"): music "Made for you - STRLGHT" (Epidemic Sound, from 36.72 s
so the drop lands on the first word); SFX from the SFX_UI folder (ui-pop-up, Text Animation, sharp hit,
sci-fi click, sub drop, ui-sounds-pack).
