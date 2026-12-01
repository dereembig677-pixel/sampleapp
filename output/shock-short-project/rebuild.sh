#!/usr/bin/env bash
# Rebuilds shock-short.mp4 from the raw rushes and the font folder (both from the Google Drive folder).
# usage: bash rebuild.sh <rushes dir containing 1.MP4 and 2.MP4> <fonts dir> [work dir]
# needs: ffmpeg 6+, python3 (opencv-python, numpy), node + playwright (chromium)
# Re-transcribing/re-aligning is optional: data/words.json already holds the corrected, force-aligned words
# (scripts/transcribe.py = Whisper large-v3, scripts/align.py = wav2vec2 Persian CTC alignment).
set -euo pipefail
P=$(cd "$(dirname "$0")" && pwd); R=$(cd "$1" && pwd); FD=$(cd "$2" && pwd); WK=${3:-$P/work}
FPS=59.94005994
mkdir -p "$WK" "$P/fonts"
for f in YekanBakh-Bold.ttf YekanBakh-ExtraBlack.ttf Morabba-Heavy.ttf; do cp "$FD/$f" "$P/fonts/"; done
cd "$WK"
ln -sf "$R/1.MP4" r1.mp4; ln -sf "$R/2.MP4" r2.mp4
for i in 1 2; do [ -f a$i.wav ] || ffmpeg -v error -y -i r$i.mp4 -vn -ac 1 -ar 16000 a$i.wav; done
mkdir -p luts && cp "$P"/luts/*.cube luts/ && cp "$P/data/words.json" words.json

# 1. edit decision list -> graded, frame-accurate base video + denoised voice
python3 -I "$P/scripts/build_base.py"
# 2. slow-motion knob close-up for the B-roll card (motion-interpolated)
ffmpeg -v error -y -ss 54.70 -t 1.70 -i r2.mp4 -vf "lut3d=luts/clip2.cube,setpts=PTS/0.4356,minterpolate=fps=60000/1001:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,format=yuv420p" -an -c:v libx264 -crf 12 -preset fast card_knob.mp4
# 3. subtitle / keyframe data from the aligned words, then the graphics layer (4 workers)
python3 -I "$P/gen_data.py" outwords.json "$P/data.js"
N=$(python3 -c "import json;print(json.load(open('timeline.json'))['frames'])")
for i in 0 1 2 3; do node "$P/render.js" "$WK/gfx" $FPS "$N" - $i 4 & done; wait
# 4. composite (zooms, knob card + match transition, graphics) in 4 segments
Q=$(( (N + 3) / 4 ))
for i in 0 1 2 3; do python3 -I "$P/composite.py" base.mp4 card_knob.mp4 gfx seg$i.mp4 $((i*Q)) $(((i+1)*Q)) & done; wait
printf "file 'seg0.mp4'\nfile 'seg1.mp4'\nfile 'seg2.mp4'\nfile 'seg3.mp4'\n" > seglist.txt
# 5. audio: voice cleanup + ducked music bed, -14 LUFS
D=$(python3 -c "import json;print(json.load(open('timeline.json'))['total'])")
python3 -I "$P/mix.py" base_voice.wav "$P/music/digital-clouds-mixkit-175.mp3" mix.wav "$D"
# 6. delivery encode
ffmpeg -v error -y -f concat -safe 0 -i seglist.txt -i mix.wav -map 0:v -map 1:a -c:v libx264 -profile:v high -level 4.2 \
  -preset slow -crf 16 -maxrate 16M -bufsize 32M -pix_fmt yuv420p -r 60000/1001 -color_primaries bt709 -color_trc bt709 \
  -colorspace bt709 -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart "$P/../shock-short.mp4"
echo "done: $P/../shock-short.mp4"
