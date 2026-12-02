#!/bin/bash
# lb.sh NN KK slug BEST START END [COLS] [W] [CROP]  -> lookbook still + keys sheet
D=/tmp/claude-0/-home-user-sampleapp/30798340-a375-5643-b87f-08ff7774e538/scratchpad/joseph
NN=$1; KK=$2; S=$3; B=$4; ST=$5; EN=$6; C=${7:-8}; W=${8:-200}; CR=${9:-}
O=$D/out/$NN/lookbook; mkdir -p $O
ffmpeg -v error -y -ss $B -i $D/src/$NN.mp4 -frames:v 1 -vf scale=540:-2 -q:v 3 $O/$NN-$KK-$S.jpg
bash $D/tools/keys.sh $D/src/$NN.mp4 $ST $EN $O/$NN-$KK-$S.keys.jpg $C $W $CR
