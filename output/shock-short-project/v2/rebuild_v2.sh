#!/usr/bin/env bash
# Rebuilds shock-short-v2.mp4 (uncut, full graphics) from the raw rushes + fonts in the Google Drive folder.
# usage: bash rebuild_v2.sh <rushes dir with 1.MP4 2.MP4> <fonts dir> [work dir]
# needs: ffmpeg 6+, python3 (opencv-contrib, numpy, torch, transformers, demucs, faster-whisper, rembg, mediapipe), node + playwright
# data/ already holds the corrected aligned words, face boxes and tracks, so steps marked (optional) can be skipped.
set -euo pipefail
V=$(cd "$(dirname "$0")" && pwd); P=$(dirname "$V"); R=$(cd "$1" && pwd); FD=$(cd "$2" && pwd); WK=${3:-$V/work}
FPS=59.94005994; TOTAL=10756
mkdir -p "$WK" "$P/fonts"; for f in YekanBakh-Bold.ttf YekanBakh-ExtraBlack.ttf Morabba-Heavy.ttf; do cp "$FD/$f" "$P/fonts/"; done
cd "$WK"; ln -sf "$R/1.MP4" r1.mp4; ln -sf "$R/2.MP4" r2.mp4
# 1. graded masters (per-clip LUTs)
for i in 1 2; do [ -f g$i.mp4 ] || ffmpeg -v error -y -i r$i.mp4 -vf "lut3d=$P/luts/clip$i.cube,format=yuv420p" -an -c:v libx264 -crf 10 -preset fast -g 30 g$i.mp4; done
# 2. voice separation (demucs) — used for the mix (and for transcription/alignment)
for i in 1 2; do [ -f full$i.wav ] || ffmpeg -v error -y -i r$i.mp4 -vn -ac 2 -ar 44100 full$i.wav; done
[ -d sep/htdemucs/full2 ] || python3 -m demucs --two-stems=vocals -n htdemucs -d cpu -o sep full1.wav full2.wav
# (optional) python3 -I "$V/transcribe_vocals.py" voc1.wav voc2.wav ; python3 -I "$V/align.py" "$V/transcript.json" voc1.wav voc2.wav "$V/data/words.json"
# (optional) python3 -I "$V/faces.py" blaze_face_short_range.tflite r1.mp4 "$V/data/faces1.json"  (same for clip 2)
# (optional) python3 -I "$V/track.py" r1.mp4 r2.mp4 "$V/data/tracks.json"
# 3. person mattes for the two text-behind-subject windows (clip-2 44.40 s / 108.30 s)
mkdir -p mat/m1/src mat/m2/src
[ "$(ls mat/m1/src | wc -l)" -gt 0 ] || ffmpeg -v error -y -ss 44.40 -t 4.0 -i r2.mp4 -vf "lut3d=$P/luts/clip2.cube,scale=540:960" -start_number 2661 mat/m1/src/%05d.png
[ "$(ls mat/m2/src | wc -l)" -gt 0 ] || ffmpeg -v error -y -ss 108.30 -t 2.2 -i r2.mp4 -vf "lut3d=$P/luts/clip2.cube,scale=540:960" -start_number 6491 mat/m2/src/%05d.png
for m in m1 m2; do python3 -I "$V/matte.py" "$WK/mat/$m" u2net_human_seg mask 999 & done; wait
# 4. graphics data, then front (all frames) and back (matte windows) layers
python3 -I "$V/gen2.py" "$V/data/words.json" "$V/data/faces1.json" "$V/data/faces2.json" "$V/data/tracks.json" "$V/data2.js"
BL=$(python3 -c "print(','.join(map(str,list(range(5796,6037))+list(range(9626,9758)))))")
node "$V/render2.js" "$WK/gb" $FPS 0 "$BL" 0 1 back &
for i in 0 1 2 3; do node "$V/render2.js" "$WK/gf" $FPS $TOTAL - $i 4 front & done; wait
# 5. composite in 4 segments
Q=2689; for i in 0 1 2 3; do python3 -I "$V/composite2.py" g1.mp4 g2.mp4 gf gb mat seg$i.mp4 $((i*Q)) $(((i+1)*Q)) & done; wait
printf "file 'seg0.mp4'\nfile 'seg1.mp4'\nfile 'seg2.mp4'\nfile 'seg3.mp4'\n" > seglist.txt
# 6. audio + delivery encode
python3 -I "$V/mix2.py" sep/htdemucs "$P/music/atoms-in-peace-mixkit-107.mp3" mix2.wav
ffmpeg -v error -y -f concat -safe 0 -i seglist.txt -i mix2.wav -map 0:v -map 1:a -af apad -t 179.446 -c:v libx264 -profile:v high \
  -level 4.2 -preset slow -crf 17 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -r 60000/1001 -color_primaries bt709 -color_trc bt709 \
  -colorspace bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$P/../shock-short-v2.mp4"
echo "done: $P/../shock-short-v2.mp4"
