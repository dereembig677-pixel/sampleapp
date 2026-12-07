set -e
cd /tmp/claude-0/s/894793936732/scratchpad/proj
N=$(python3 -c "import json;print(int(json.load(open('edl.json'))['total']*30))")
for i in 0 1 2 3; do node render.js gfx 30 $N - $i 4 & done; wait; echo GFX_DONE
Q=$(( (N+3)/4 ))
for i in 0 1 2 3; do python3 -I composite.py gfx frames $((i*Q)) $(((i+1)*Q)) & done; wait; echo COMP_DONE
ffmpeg -v error -y -framerate 30 -i frames/%05d.jpg -i mix.wav -map 0:v -map 1:a -af volume=0.9dB -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -profile:v high -movflags +faststart -c:a aac -b:a 192k -shortest out.mp4
echo ENC_DONE
