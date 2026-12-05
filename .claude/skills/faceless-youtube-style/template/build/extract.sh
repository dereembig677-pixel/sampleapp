#!/bin/bash
# extract frames: id -> project/clips/id/NNNN.jpg (max 8 s, 30 fps)
cd /tmp/claude-0/s/848648207003/scratchpad
for f in assets/video/*.mp4; do id=$(basename $f .mp4); o=project/clips/$id; [ -f $o/0001.jpg ] && continue; mkdir -p $o
  w=$(ffprobe -v error -select_streams v -show_entries stream=width,height -of csv=p=0 $f); W=${w%,*}; H=${w#*,}
  if [ $W -gt $H ]; then sc="scale=1280:-2"; else sc="scale=720:-2"; fi
  ss=0.5; ffmpeg -loglevel error -ss $ss -t 8 -i $f -vf "fps=30,$sc" -q:v 4 $o/%04d.jpg
  echo "$id $(ls $o | wc -l)"; done
