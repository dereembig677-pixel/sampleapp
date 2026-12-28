#!/usr/bin/env bash
# Self-test: checks tools, then renders 3 seconds of the example with a generated stand-in for the speaker. About 40 s.
set -e; H="$(cd "$(dirname "$0")/.." && pwd)"; W="$(mktemp -d)"; trap 'rm -r "$W"' EXIT; cd "$W"
for t in node ffmpeg python3; do command -v $t >/dev/null || { echo "missing $t"; exit 1; }; done
python3 -c "import numpy, scipy, PIL, cv2"
cp "$H"/examples/psychology.spec.json "$H"/examples/psychology.words.json .; cp "$H"/examples/psychology.voice.m4a . 
python3 - <<'P'
import json, subprocess
s = json.load(open('psychology.spec.json')); s['footage'] = s.get('footage') or {}
for i, k in enumerate(s['footage']):
    subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'gradients=s=1080x1920:d=9:r=30:c0=0x3a2a20:c1=0x8a6a50:seed={i+1}','-pix_fmt','yuv420p','-preset','ultrafast',k+'.mp4'], check=True); s['footage'][k] = {'file': k+'.mp4', 'local': True, 'loop': True}
json.dump(s, open('t.spec.json','w'))
P
node "$H"/engine/render.js t.spec.json out/t.mp4 --from 0 --to 3 --workers 1 >/dev/null
python3 "$H"/engine/sfx.py sheet out/t.cues.json out/cues.md >/dev/null
ffmpeg -v error -y -i psychology.voice.m4a -t 3 v.wav; python3 "$H"/engine/sfx.py mix v.wav out/t.cues.json mix.wav --music synth >/dev/null
ffmpeg -v error -y -i out/t.mp4 -i mix.wav -t 3 -c:v copy -c:a aac out/final.mp4
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 out/final.mp4); python3 -c "assert 2.8 < $D < 3.3, $D"
python3 "$H"/tools/retention.py psychology.words.json plan.json | grep -q "hook ends"; python3 "$H"/engine/plan.py psychology.words.json plan.html --suggest plan.json >/dev/null; grep -q "Copy plan" plan.html
echo "PASS short-form-editing-psychology"
