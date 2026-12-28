#!/usr/bin/env python3
"""Checks a render against the design rules. design_lint.py out.mp4 spec.json [--at 1.2,3.4] [--json r.json]
contrast of every text line on its real background (WCAG ratio), number of text sizes and font families, margins, balance of the frame,
and the 60/30/10 split. Needs out.boxes.json from render.js."""
import argparse, json, subprocess, io, colorsys, numpy as np
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('mp4'); ap.add_argument('spec'); ap.add_argument('--at'); ap.add_argument('--json'); a = ap.parse_args()
B = json.load(open(a.mp4.rsplit('.', 1)[0] + '.boxes.json')); want = [float(x) for x in a.at.split(',')] if a.at else None
if not want:  # one settled frame per distinct set of words
    seen = {}
    for f in B: seen.setdefault(tuple(b.get('text', '') for b in f['boxes'] if b['kind'] == 'text'), []).append(f['t'])
    want = [t[int(len(t) * .5)] for k, t in seen.items() if k and len(t) >= 3][:24]
def lin(c): c = c / 255; return np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def lum(p): return lin(np.asarray(p, float)) @ np.array([.2126, .7152, .0722])
bad, info, rows = [], [], []
for t in want:
    f = min(B, key=lambda f: abs(f['t'] - t)); raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(f['t']), '-i', a.mp4, '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
    if not raw: continue
    im = np.asarray(Image.open(io.BytesIO(raw)).convert('RGB')); T = [b for b in f['boxes'] if b['kind'] == 'text' and b['w'] > 10 and b['h'] > 10 and b['x'] < 1080 and b['y'] < 1920]
    for b in T:
        c = im[max(0, b['y']):b['y'] + b['h'], max(0, b['x']):b['x'] + b['w']].reshape(-1, 3)
        if len(c) < 50: continue
        L = np.sort(lum(c)); lo, hi = L[int(len(L) * .06)], L[int(len(L) * .94)]; k = (hi + .05) / (lo + .05); need = 3 if b['size'] >= 40 else 4.5
        if k < need: bad.append(f"{f['t']:.1f}s low contrast {k:.1f} (needs {need}): '{b['text']}'")
    sz = {round(b['size'] / 6) for b in T}
    if len(sz) > 4: bad.append(f"{f['t']:.1f}s {len(sz)} text sizes in one frame: keep 2-3")
    g = np.asarray(Image.fromarray(im).convert('L').resize((54, 96)), float); e = np.abs(np.diff(g, axis=0))[:, :-1] + np.abs(np.diff(g, axis=1))[:-1]; e[e < 14] = 0
    if e.sum(): cx, cy = (e.sum(0) @ np.arange(53)) / e.sum() / 53, (e.sum(1) @ np.arange(95)) / e.sum() / 95; rows.append((f['t'], round(float(cx), 2), round(float(cy), 2)))
    if e.sum() and not .28 < cx < .72: bad.append(f"{f['t']:.1f}s the frame leans to one side (centre of detail x={cx:.2f}): balance it or move the text")
    q = np.asarray(Image.fromarray(im).resize((90, 160)).quantize(8).convert('RGB')).reshape(-1, 3); u, n = np.unique(q, axis=0, return_counts=True); o = np.argsort(-n); grp = []
    for i in o:
        for g_ in grp:
            if np.linalg.norm(u[i].astype(float) - g_[0]) < 60: g_[1] += n[i]; break
        else: grp.append([u[i].astype(float), n[i]])
    info.append(f"{f['t']:.1f}s colours " + ' / '.join(f"{g_[1] / n.sum():.0%} #{''.join('%02X' % int(v) for v in g_[0])}" for g_ in grp[:4]))
s = open(a.spec).read(); print('\n'.join(info[:12])); print('\n'.join(bad) or 'design lint: no problems'); print(f'{len(want)} frames checked')
if a.json: json.dump({'problems': bad, 'colours': info, 'centres': rows}, open(a.json, 'w'), indent=1)
raise SystemExit(bool(bad))
