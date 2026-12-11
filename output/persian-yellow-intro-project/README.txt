Persian rebuild of reference 22 (yellow glow-ball / stripes / car logo intro). 1080x1920, 30 fps, 11.07 s.
Edit text in gfx.html -> const TXT (name, script word, role lines, sentences).
Render:  for w in 0 1 2 3 4 5; do node render.js <frames_dir> 30 333 - $w 6 & done; wait
Sound:   python3 sound.py raw.wav  (fully synthesised), then
         ffmpeg -i raw.wav -af "acompressor=threshold=-24dB:ratio=4:attack=3:release=100,volume=13dB,alimiter=limit=0.72:level=false" mix.wav
Mux:     ffmpeg -framerate 30 -i frames/%05d.png -i mix.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -t 11.07 out.mp4
