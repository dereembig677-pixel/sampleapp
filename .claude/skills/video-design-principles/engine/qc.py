#!/usr/bin/env python3
"""Technical + layout QC of a render. qc.py out.mp4 [--spec spec.json] [--sheet sheet.jpg] [--json qc.json] [--draft]
Reads out.boxes.json/out.cues.json written by render.js. PASS here does not replace looking at the contact sheet and the 4 fps strips."""
import argparse, json, re, subprocess, os, io
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('--spec'); ap.add_argument('--sheet'); ap.add_argument('--json'); ap.add_argument('--draft', action='store_true'); ap.add_argument('--max-gap', type=float, default=3.5); a = ap.parse_args()
sh = lambda *c: subprocess.run(c, capture_output=True, text=True); R = []; add = lambda n, ok, d='': R.append((n, ok, d)); stem = a.src.rsplit('.', 1)[0]
p = json.loads(sh('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', a.src).stdout); v = next(s for s in p['streams'] if s['codec_type'] == 'video'); au = [s for s in p['streams'] if s['codec_type'] == 'audio']; dur = float(p['format']['duration'])
add('1080x1920', (v['width'], v['height']) == (1080, 1920), f"{v['width']}x{v['height']}"); add('30 fps', v['r_frame_rate'] == '30/1', v['r_frame_rate']); add('h264 yuv420p', v['codec_name'] == 'h264' and v['pix_fmt'] == 'yuv420p', v['pix_fmt'])
if au:
    e = sh('ffmpeg', '-hide_banner', '-i', a.src, '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr; I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1]); add('loudness -14 +/-1 LUFS', abs(I + 14) <= 1, f'{I} LUFS'); add('true peak <= -1 dB', TP <= -1, f'{TP} dB')
    add('audio length', abs(float(au[0].get('duration', dur)) - float(v.get('duration', dur))) < .12, f"a {float(au[0].get('duration', dur)):.2f} v {float(v.get('duration', dur)):.2f}")
else: add('has audio', a.draft, 'no audio stream')
e = sh('ffmpeg', '-hide_banner', '-i', a.src, '-an', '-vf', 'blackdetect=d=0.08:pix_th=0.04,freezedetect=n=0.0004:d=1.2', '-f', 'null', '-').stderr; bl = re.findall(r'black_start:([\d.]+)', e); fz = re.findall(r'freeze_start: ([\d.]+)', e); add('no black frames', not bl, ', '.join(bl)); add('no frozen picture > 1.2 s', not fz, ', '.join(f'{float(x):.1f}s' for x in fz))
bf = stem + '.boxes.json'
if os.path.exists(bf):
    B = json.load(open(bf)); once = {}
    for f in B:
        for b in f['boxes']: once.setdefault((b.get('text'), b['x'], b['y']), 0); once[(b.get('text'), b['x'], b['y'])] += 1
    out, small, clash, warn = {}, {}, {}, {}
    for f in B:
        T = [b for b in f['boxes'] if b['kind'] == 'text' and b['w'] > 0]
        for b in T:
            k = b['text']
            if once[(k, b['x'], b['y'])] < 2: continue  # still moving
            if b['role'] not in ('label', 'title') and (b['x'] < 58 or b['x'] + b['w'] > 962 or b['y'] < 200 or b['y'] + b['h'] > 1450): out.setdefault(k, (f['t'], b['x'], b['x'] + b['w'], b['y'], b['y'] + b['h']))
            if b['role'] == 'label' and (b['x'] < 20 or b['x'] + b['w'] > 1060 or b['y'] + b['h'] > 1840): warn.setdefault(k, f['t'])
            if b['role'] not in ('label', 'title') and b['x'] + b['w'] > 902: warn.setdefault(k + ' (right of x=900)', f['t'])
            if b['size'] < 26: small.setdefault(k, b['size'])
        for i, b in enumerate(T):
            for c in T[i+1:]:
                ox = min(b['x'] + b['w'], c['x'] + c['w']) - max(b['x'], c['x']); oy = min(b['y'] + b['h'], c['y'] + c['h']) - max(b['y'], c['y'])
                if ox > 8 and oy > .38 * min(b['h'], c['h']) and b['text'] != c['text']: clash.setdefault((b['text'], c['text']), f['t'])
    add('captions in safe zone', not out, '; '.join(f"'{k}' @{t[0]} x{t[1]}-{t[2]} y{t[3]}-{t[4]}" for k, t in list(out.items())[:5])); add('text >= 26 px', not small, str(list(small.items())[:4]) if small else ''); add('no text overlaps', not clash, '; '.join(f'{k} @{t}' for k, t in list(clash.items())[:5])); add('edge warnings', None if warn else True, ', '.join(f'{k} @{t}' for k, t in list(warn.items())[:6]))
    # faces: detect in the render itself, only where a speaker scene is on
    try:
        import cv2; from faces import faces; cap = cv2.VideoCapture(a.src); hits = {}; seen = 0
        for f in B[::3]:
            cap.set(cv2.CAP_PROP_POS_FRAMES, round(f['t'] * 30)); ok, im = cap.read()
            if not ok: continue
            fc = [q[:4] for q in faces(im, 405, .75) if q[2] > 150]; seen += bool(len(fc))
            for q in fc:
                x0, y0, w, h = q; y1 = y0 + h * 1.02
                for b in f['boxes']:
                    if b['kind'] in ('text', 'card') and b.get('w', 0) > 0 and b.get('w') < 1000:
                        ox = min(b['x'] + b['w'], x0 + w * .9) - max(b['x'], x0 + w * .1); oy = min(b['y'] + b['h'], y1) - max(b['y'], y0)
                        if ox > 20 and oy > 14 and b['kind'] == 'text': hits.setdefault(b['text'], (f['t'], round(oy)))
        add('nothing on the face', not hits, f"face seen in {seen} checks" + ('; ' + '; '.join(f"'{k}' @{t[0]} by {t[1]}px" for k, t in list(hits.items())[:5]) if hits else ''))
    except ImportError: add('nothing on the face', None, 'opencv missing: check by eye')
cf = stem + '.cues.json'
if os.path.exists(cf):
    c = sorted({0, dur, *[x['t'] for x in json.load(open(cf))]} | ({s['t0'] for s in json.load(open(a.spec))['scenes'] if 't0' in s} if a.spec else set())); g = [(round(y - x, 2), round(x, 2)) for x, y in zip(c, c[1:])]; m = max(g); add(f'new visual at least every {a.max_gap} s', m[0] <= a.max_gap, f'longest gap {m[0]} s from {m[1]} s')
if a.sheet: n = int(dur * 2); sh('ffmpeg', '-v', 'error', '-y', '-i', a.src, '-vf', f"fps=2,scale=216:-2,drawtext=text='%{{pts\\:hms}}':x=4:y=4:fontsize=15:fontcolor=yellow:box=1:boxcolor=black@0.7,tile=10x{-(-n // 10)}", '-frames:v', '1', '-q:v', '3', a.sheet)
for n, ok, d in R: print(f"{'PASS' if ok else 'WARN' if ok is None else 'FAIL'}  {n}{'  | ' + str(d) if d else ''}")
bad = sum(ok is False for _, ok, _ in R); print(f'{len(R) - bad}/{len(R)} ok')
if a.json: json.dump([{'check': n, 'ok': ok, 'detail': str(d)} for n, ok, d in R], open(a.json, 'w'), indent=1)
raise SystemExit(bool(bad))
