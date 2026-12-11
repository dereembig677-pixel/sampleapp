Persian rebuild of reference 22 (yellow glow-ball / stripes / car logo intro). 1080x1920, 60 fps, 11.07 s.
Layout and timing measured against the reference frame by frame (title box, car pose, roles, cut at 5.1 s).
Edit text in gfx.html -> const TXT. Fonts: Peyda Light/Regular/Bold + Morabba Black (licensed, put the .ttf files in fonts/, not committed) + Noto Nastaliq (OFL).
Car: assets/car.png (cut out from the user-generated assets/car-source.jpg with prep_assets.py, hood crest painted out). Tyre tracks are generated from the car's wheel paths (drawTracks), no image.
Render:  for w in 0 1 2 3 4 5; do node render.js <frames_dir> 60 665 - $w 6 & done; wait
Audio:   the reference video's own soundtrack (song + SFX), timeline matches it 1:1.
         ffmpeg -i <reference.mp4> -vn -c:a pcm_s16le refaudio.wav
Mux:     ffmpeg -framerate 60 -i frames/%05d.png -i refaudio.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -t 11.07 out.mp4
sound.py: earlier synthesised score (not used in the current version).
