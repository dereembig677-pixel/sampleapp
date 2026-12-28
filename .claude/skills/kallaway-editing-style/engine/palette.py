#!/usr/bin/env python3
"""Palette from the footage or a brand colour. palette.py speaker.mp4 out.json [--brand "#2F6BFF"] [--swatch out.png]
Finds the strongest non-skin accent in the frame (shirt, lamp, background, window) and derives: vibrant (accent), rich (dark text/pills on
light grounds), special (bright word on dark footage), grad, light (dull white ground), dark (dull black ground)."""
import argparse, json, subprocess, colorsys, io
import numpy as np
from PIL import Image, ImageDraw
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--brand'); ap.add_argument('--swatch'); a = ap.parse_args()
hx = lambda h, s, v: '#%02X%02X%02X' % tuple(round(c * 255) for c in colorsys.hsv_to_rgb(h % 1, min(1, s), min(1, v)))
found = []
if a.brand: r, g, b = [int(a.brand.lstrip('#')[i:i+2], 16) / 255 for i in (0, 2, 4)]; h, s, v = colorsys.rgb_to_hsv(r, g, b)
else:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.src, '-vf', 'fps=1,scale=96:-2', '-frames:v', '12', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout
    px = np.concatenate([np.asarray(Image.open(io.BytesIO(b'\x89PNG' + c)).convert('RGB')).reshape(-1, 3) for c in raw.split(b'\x89PNG')[1:]]) / 255
    mx, mn = px.max(1), px.min(1); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0); hue = np.array([colorsys.rgb_to_hsv(*p)[0] for p in px])
    ok = (mx > .16) & (sat > .22); skin = (hue > .0) & (hue < .11) & (sat > .22) & (sat < .62) & (mx > .42)
    best = None
    for use in (ok & ~skin, ok):  # if nothing but warm tones is left, warm tones are the palette
        if use.mean() < .02: continue
        H, ed = np.histogram(hue[use], bins=24, range=(0, 1), weights=(sat * np.sqrt(mx))[use]); top = np.argsort(H)[::-1][:3]
        found = [hx((k + .5) / 24, .7, .8) for k in top if H[k] > 0]; k = top[0]; sel = use & (hue >= ed[k]) & (hue <= ed[k+1]); h, s, v = float(np.median(hue[sel])), float(np.percentile(sat[sel], 80)), float(np.percentile(mx[sel], 80)); break
    else: h, s, v = .6, .8, .95
warm = h < .17 or h > .93
P = {'vibrant': hx(h, max(.62, min(.86, s * 1.25)), max(.72, min(.95, v * 1.25))), 'rich': hx(h, .78 if warm else .85, .46 if warm else .45), 'special': hx(h + (.035 if warm else 0), .45 if warm else .42, .98), 'light': hx(h, .045, .965), 'dark': hx(h, .28, .075)}
P['grad'] = [hx(h + (.05 if warm else 0), .30, .98), P['special']]
if a.brand: P['vibrant'] = a.brand.upper()
json.dump({'palette': P, 'candidates': found}, open(a.out, 'w'), indent=1); print(json.dumps(P), 'candidates', found)
if a.swatch:
    im = Image.new('RGB', (1000, 220)); d = ImageDraw.Draw(im)
    for i, k in enumerate(('light', 'dark', 'rich', 'vibrant', 'special')): d.rectangle([i * 200, 0, i * 200 + 200, 220], fill=P[k]); d.text((i * 200 + 12, 12), f'{k}\n{P[k]}', fill='#fff' if k in ('dark', 'rich') else '#000')
    im.save(a.swatch)
