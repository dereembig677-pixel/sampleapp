#!/bin/bash
# grid.sh VIDEO OUT.jpg WIDTH COLS t1 t2 ...  full frames at given times tiled
V=$1; O=$2; W=$3; C=$4; shift 4
tmp=$(mktemp -d); i=0
for t in "$@"; do ffmpeg -v error -y -ss $t -i "$V" -frames:v 1 -vf "scale=$W:-2,drawtext=text='$t':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6" $tmp/$(printf %03d $i).png; i=$((i+1)); done
n=$i; r=$(( (n+C-1)/C ))
ffmpeg -v error -y -i $tmp/%03d.png -vf "tile=${C}x${r}" -frames:v 1 "$O"; rm -r $tmp
