# usage: python3 head_out.py <face.json> <composite.py> <head.json>
# Face box (4K source) -> head box incl. hood, in output coords for every frame via the composite camera; smoothed per shot.
import sys, json, numpy as np
face = json.load(open(sys.argv[1])); src = open(sys.argv[2]).read()
ns = {}; exec(src[:src.index("def render_cam")].replace("raw, gfx, out = sys.argv[1], sys.argv[2], sys.argv[3]", "")
               .replace("preview = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else None", ""), ns)
rows = []
for f in range(308):
    fx, fy, w, h = face[min(f, len(face) - 1)]
    hx0, hy0, hx1, hy1 = fx - 0.5 * w, fy - 0.55 * h, fx + 1.5 * w, fy + 1.15 * h      # hood + face + chin
    z, cx, cy, dx, _ = ns['cam'](f / 30); x0, y0, cw, ch = ns['crop_rect'](z, cx, cy); s = 1080 / cw
    rows.append([(hx0 - x0) * s + dx, (hy0 - y0) * s, (hx1 - x0) * s + dx, (hy1 - y0) * s])
a = np.array(rows)
for lo, hi in [(0, 12), (12, 90), (90, 176), (176, 308)]:        # smooth only inside continuous shots
    seg = a[lo:hi].copy(); k = 9
    for j in range(4):
        pad = np.pad(seg[:, j], k // 2, mode='edge'); a[lo:hi, j] = np.convolve(pad, np.ones(k) / k, mode='valid')
json.dump(a.round(1).tolist(), open(sys.argv[3], 'w'))
for f in (0, 30, 60, 100, 150, 200, 240, 280, 305): print(f, a[f].round())
