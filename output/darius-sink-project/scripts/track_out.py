# Map the SUS304 engraving track (source frames, 1296x2304 coords) into output frames for gfx.html.
import json, sys, numpy as np
sys.path.insert(0, '.')
import composite as C
src = {int(k): v for k, v in json.load(open('track_src.json')).items()}
# 16.27-16.33 s: the template match jitters (finger over the digits); use the phase-correlation camera path there
src.update({488: [816.3, 998.8, 1], 489: [819.9, 998.1, 1], 490: [824.4, 994.4, 1]})
src = {k: v for k, v in src.items() if k <= 496}       # lost after 16.53 s; the box is gone by then
ks = sorted(src)
xs = np.array([src[k][0] for k in ks], float); ys = np.array([src[k][1] for k in ks], float)
# light smoothing (3-tap) to remove template-match jitter
sx = np.convolve(np.pad(xs, 1, mode='edge'), [0.25, 0.5, 0.25], 'valid'); sy = np.convolve(np.pad(ys, 1, mode='edge'), [0.25, 0.5, 0.25], 'valid')
S = {k: (sx[i], sy[i]) for i, k in enumerate(ks)}
out = {}
for n in range(C.NOUT):
    t = n / C.FPS
    ts, s = C.src_time(t)
    if not (15.08 <= ts < 16.75): continue
    si = int(round(ts * C.FPS))
    if si not in S: continue
    z, cx, cy = C.zoom_params(t, s)
    M = C.crop_matrix(z, cx, cy)
    px, py = S[si][0] - 228, S[si][1] + 102
    ox = M[0, 0] * px + M[0, 2]; oy = M[1, 1] * py + M[1, 2]
    sc = M[0, 0]
    out[str(n)] = [round(float(ox), 1), round(float(oy), 1), -0.576, round(float(727 * sc), 1), round(float(150 * sc), 1)]
json.dump(out, open('track_out.json', 'w'))
k = sorted(out, key=int); print(len(out), k[0], k[-1], out[k[0]], out[k[-1]])
