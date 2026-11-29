#!/bin/bash
# usage: cut.sh "id|src|in|dur|speed|zoom"
IFS='|' read id src in dur sp zm <<< "$1"
P=/home/user/sampleapp/output/hilux-springs-project
out=$(python3 -c "print(round($dur/$sp,3))"); N=$(python3 -c "print(int(round($out*30)))")
case $zm in
 push) Z="zoompan=z='1+0.07*on/$N':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30," ;;
 pull) Z="zoompan=z='1.08-0.08*on/$N':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30," ;;
 *) Z="" ;;
esac
ffmpeg -v error -y -ss $in -t $dur -i "/home/user/drive/$src" -map 0:v:0 -map 0:a:0 \
 -vf "setpts=PTS/$sp,scale=1080:1920:flags=lanczos,fps=30,${Z}eq=contrast=1.06:saturation=1.12,format=yuv420p" \
 -af "atempo=$sp,aresample=48000" -frames:v $N -c:v libx264 -crf 16 -preset fast -c:a pcm_s16le -ar 48000 -ac 2 $P/segs/$id.mov
echo "$id done $(ffprobe -v error -show_entries format=duration -of csv=p=0 $P/segs/$id.mov)"
