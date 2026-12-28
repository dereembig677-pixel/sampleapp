#!/bin/bash
# keys.sh VIDEO START END OUT.jpg [COLS] [WIDTH] [CROP]
# Every frame from START to END (seconds) tiled with frame number + time. CROP optional "w:h:x:y" (source px, 720x1280).
V=$1; S=$2; E=$3; O=$4; C=${5:-6}; W=${6:-240}; CR=${7:-}
N=$(python3 -c "print(round(($E-$S)*30))"); R=$(python3 -c "import math;print(math.ceil($N/$C))")
VF="trim=start=$S:end=$E,setpts=PTS-STARTPTS"; [ -n "$CR" ] && VF="$VF,crop=$CR"
ffmpeg -y -v error -i "$V" -vf "$VF,scale=$W:-2,drawtext=text='f%{eif\:n\:d} %{eif\:($S*30+n)\:d}':x=4:y=4:fontsize=16:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=${C}x${R}" -frames:v 1 "$O"
