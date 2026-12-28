#!/usr/bin/env python3
"""Safe-zone check on transparent overlay PNGs: python3 -I safecheck.py pngdir [fps] [x0 y0 x1 y1]   (default zone 60 250 900 1420 on 1080x1920)
Counts solid text only (alpha > 235), so blur, glow and light spill are ignored. Skips nothing: short overshoots are reported separately."""
import sys, glob, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
fs = sorted(glob.glob(sys.argv[1] + '/*.png')); fps = float(sys.argv[2]) if len(sys.argv) > 2 else 30; z = list(map(int, sys.argv[3:7])) or [60, 250, 900, 1420]; cv2.setNumThreads(1)
def ext(f):
    a = cv2.imread(f, -1)
    if a is None or a.ndim < 3 or a.shape[2] < 4: sys.exit(f'{f}: no alpha channel')
    k = 1080 / a.shape[1]; m = a[..., 3] > 235; x = np.where(m.sum(0) > 2)[0]; y = np.where(m.sum(1) > 2)[0]
    return None if not len(x) or not len(y) else [int(v * k) for v in (x[0], y[0], x[-1], y[-1])]
with ThreadPoolExecutor(4) as ex: E = list(ex.map(ext, fs))
bad = [i for i, e in enumerate(E) if e and (e[0] < z[0] or e[1] < z[1] or e[2] > z[2] or e[3] > z[3])]; runs = []
for i in bad:
    if runs and i - runs[-1][1] == 1: runs[-1][1] = i
    else: runs.append([i, i])
for a, b in runs:
    w = [e for e in E[a:b + 1] if e]; n = b - a + 1; print(f'{"OUT  " if n / fps > .35 else "brief"} {a / fps:.2f}-{(b + 1) / fps:.2f} s  x {min(e[0] for e in w)}-{max(e[2] for e in w)}  y {min(e[1] for e in w)}-{max(e[3] for e in w)}')
hard = sum((b - a + 1) / fps > .35 for a, b in runs); print(f'{len(fs)} frames, {hard} real violation(s), {len(runs) - hard} brief overshoot(s)'); sys.exit(1 if hard else 0)
