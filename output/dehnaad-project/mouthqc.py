# QC: fails if any front-layer graphic (alpha > 25) covers the mouth box (+60 px) on any frame.
# usage (in the project dir): python3 mouthqc.py  -> prints the number of bad frames and lists them
import sys, json, os, cv2, numpy as np
sys.path.insert(0, '.')
import importlib.util
spec = importlib.util.spec_from_file_location('c', 'composite.py')
src = open('composite.py').read().split("if __name__")[0]
sys.argv=['x','gfx','comp','0','1']; g = {}; exec(compile(src, 'composite.py', 'exec'), g)
F = json.load(open('faces.json')); PC = g['PC']
bad = []
for n in range(1186):
    t = n / 30; s = g['shot'](t)
    f = F[n]; m = f['mouth'] if isinstance(f, dict) else None
    if m is None: continue
    x, y, w, h = m
    if s[6] == 'page':
        z = PC['scale']; c = PC['anchor']; to = PC['to']
    elif s[6] == 'leak': continue
    else:
        z, c = g['zoom'](s, t); to = c
    pts = np.array([[x, y], [x + w, y + h]], float)
    pts = (pts - c) * z + to
    pad = 60
    x0, y0 = int(max(0, pts[0][0] - pad)), int(max(0, pts[0][1] - pad))
    x1, y1 = int(min(1080, pts[1][0] + pad)), int(min(1920, pts[1][1] + pad))
    p = f'gfx/front/{n:05d}.png'
    if not os.path.exists(p): continue
    a = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if a.shape[1] != 1080: a = cv2.resize(a, (1080, 1920))
    al = a[y0:y1, x0:x1, 3]
    cov = (al > 25).mean() if al.size else 0
    if cov > 0.005: bad.append((n, round(t, 2), round(float(cov), 3), (x0, y0, x1, y1)))
print(len(bad)); [print(b) for b in bad]
