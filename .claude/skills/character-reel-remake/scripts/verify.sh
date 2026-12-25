#!/bin/bash
# verify.sh out.mp4 : format, untouched audio, contact sheets (check_sheet.jpg + check_ref.jpg with the reference above each frame)
cd "$(dirname "$0")"; V="$1"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -of csv=p=0 "$V"
a=$(ffmpeg -v error -i "$V" -map 0:a -c copy -f md5 -); b=$(ffmpeg -v error -i ref/ref.mp4 -map 0:a -c copy -f md5 -); [ "$a" = "$b" ] && echo "audio identical to the reference" || echo "AUDIO DIFFERS $a $b"
ffmpeg -v error -y -i "$V" -vf "select='not(mod(n,10))',scale=270:-1,tile=9x3" -frames:v 1 check_sheet.jpg
python3 qa.py check_ref.jpg 220 9 "[12,20,40,61,66,80,95,99,106,120,130,138,150,159,165,168,180,188,200,206,212,220,226,235]"
