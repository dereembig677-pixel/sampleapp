#!/bin/bash
# new_project.sh <empty project dir> [fa|en] [reference.mp4]   builds a ready-to-render copy of the reel
set -e; K="$(cd "$(dirname "$0")/.." && pwd)"; P="$1"; L="${2:-fa}"; REF="${3:-$K/references/reference-reel/reference.mp4}"
[ -n "$P" ] || { echo "usage: new_project.sh dir [fa|en] [ref.mp4]"; exit 1; }
[ -e "$P/scene" ] && { echo "$P already holds a project"; exit 1; }
mkdir -p "$P"/{scene/a,scene/fonts,ref/f,gen,character}; cp "$K"/scripts/*.{py,js,sh} "$P/"; rm "$P/new_project.sh"
cp "$K"/assets/template/{index.html,scene.js} "$K"/assets/lang/$L/* "$P/scene/"; cp "$K"/assets/template/{moss.png,money.png,moss_r.txt} "$P/scene/a/"; cp "$K"/assets/character/* "$P/character/"
cp "$REF" "$P/ref/ref.mp4"; cd "$P"
python3 -m venv --system-site-packages venv && venv/bin/pip -q install opencv-python-headless numpy pillow &
ffmpeg -v error -y -i ref/ref.mp4 ref/f/%03d.png & bash get_fonts.sh $L & wait
venv/bin/python build_character.py; venv/bin/python pack_assets.py; ls scene/fonts; echo "ready: cd $P && bash render.sh && venv/bin/python -W ignore composite.py && bash mux.sh out.mp4 && bash verify.sh out.mp4"
