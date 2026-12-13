# Smooth the face track, then express it in output (post-zoom) coordinates for the graphics page.
import json, sys, numpy as np
from edl import *
raw = json.load(open(sys.argv[1]))
a = np.array([[r[1], r[2], r[4]] for r in raw], float)  # cx, cy, face height
out = a.copy()
# smooth inside each shot only (never across a cut): centred gaussian, sigma 3 frames
for s0, s1 in zip(SHOTS[:-1], SHOTS[1:]):
    i0, i1 = int(round(s0 * FPS)), min(int(round(s1 * FPS)), len(a))
    seg = a[i0:i1]
    k = np.exp(-0.5 * (np.arange(-9, 10) / 3.0) ** 2); k /= k.sum()
    pad = np.pad(seg, ((9, 9), (0, 0)), mode="edge")
    for j in range(3): out[i0:i1, j] = np.convolve(pad[:, j], k, mode="valid")
cams = []
for n in range(N):
    t = n / FPS; c = cam_at(t); p = (t - c[0]) / (c[1] - c[0]); s = c[2] + (c[3] - c[2]) * min(max(p, 0), 1)
    if c[0] > 0 and t - c[0] < 0.4: s *= 1 + 0.035 * (1 - (1 - 2 ** (-10 * (t - c[0]) / 0.4)))
    i0 = int(round(c[0] * FPS)); fx, fy = out[i0, 0], out[i0, 1] - 0.15 * out[i0, 2]
    if c[4] == "center": A, O = (540, 960), (540, 960)
    elif c[4] == "face": A, O = (fx, fy), (fx + (540 - fx) * 0.35, fy + (700 - fy) * 0.25)
    else: A, O = (fx, fy), (400, 640)
    cams.append([s, A[0], A[1], O[0], O[1]])
tr = []
for n in range(N):
    s, ax, ay, ox, oy = cams[n]; cx, cy, fh = out[n]
    tr.append([round(ox + (cx - ax) * s, 1), round(oy + (cy - ay) * s, 1), round(fh * s, 1)])
json.dump({"tr": tr, "cam": [[round(v, 4) for v in c] for c in cams]}, open(sys.argv[2], "w"))
print("ok", len(tr))
