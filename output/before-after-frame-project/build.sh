#!/bin/bash
# Before/after composite. Cut map (found by audio cross-correlation, cut at edit frame 222 = 3.700s):
#   edit 0.000-3.700  <- raw 6.239-9.939
#   edit 3.700-9.868  <- raw 0.023-6.191
RAW=${1:-raw.mp4}; AFTER=${2:-after.mp4}; OUT=${3:-before-after.mp4}
ffmpeg -v error -y -loop 1 -framerate 60 -i bg.png -i "$RAW" -i "$AFTER" -loop 1 -i mask_before.png -loop 1 -i mask_after.png -loop 1 -framerate 60 -i fg.png -filter_complex "
[1:v]split[r1][r2];
[r1]trim=start=6.239:end=9.939,setpts=PTS-STARTPTS[s1];
[r2]trim=start=0.023:end=6.191,setpts=PTS-STARTPTS[s2];
[s1][s2]concat=n=2:v=1:a=0,fps=60,scale=320:569:flags=lanczos,format=yuva420p[b0];[3:v]format=gray[mb];[b0][mb]alphamerge[b];
[2:v]fps=60,scale=556:988:flags=lanczos,format=yuva420p[a0];[4:v]format=gray[ma];[a0][ma]alphamerge[a];
[0:v][b]overlay=110:616:shortest=1[v1];[v1][a]overlay=420:300:shortest=1[v2];[v2][5:v]overlay=0:0:shortest=1,format=yuv420p[v]" \
 -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 17 -profile:v high -r 60 -af volume=-5.2dB -c:a aac -b:a 192k -movflags +faststart -t 9.868 "$OUT"
