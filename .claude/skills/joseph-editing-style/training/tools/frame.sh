#!/bin/bash
# frame.sh VIDEO TIME OUT.(png|jpg)  - one full-res frame
ffmpeg -y -v error -ss "$2" -i "$1" -frames:v 1 -q:v 3 "$3"
