#!/usr/bin/env python3
"""16:9 (or any) -> 9:16 that keeps the nose on the vertical centre line and the face in the upper half, with slow smooth tracking.
reframe.py in.mp4 out.mp4 [--zoom 1.0] [--face-y 0.36] [--static] [--x 0.5]   writes out.face.json (face box per second in output pixels)
If the face is lost (full profile, mask) pass --static --x <0..1>."""
import argparse, json, subprocess, cv2, numpy as np
from faces import faces
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--zoom', type=float, default=1); ap.add_argument('--face-y', type=float, default=.36); ap.add_argument('--static', action='store_true'); ap.add_argument('--x', type=float); ap.add_argument('--fps', type=int, default=30); a = ap.parse_args()
C = cv2.VideoCapture(a.src); W, H, F = int(C.get(3)), int(C.get(4)), C.get(5)
step, i, D = max(1, round(F / 4)), 0, []
while True:
    ok = C.grab()
    if not ok: break
    if i % step == 0:
        f = faces(C.retrieve()[1])
        if f: D.append((i, *f[0][:4], f[0][5]))
    i += 1
n = i; hit = len(D) / max(1, len(range(0, n, step))); print(f'face found in {hit:.0%} of checks')
cw = min(W, H * 9 / 16) / a.zoom; ch = cw * 16 / 9; cw, ch = min(cw, W), min(ch, H)
if len(D) >= 2:
    d = np.array(D); fx, fy, fw = d[:, 5], d[:, 2] + d[:, 4] / 2, d[:, 3]
    med = np.median(fx); good = np.abs(fx - med) < max(W * .12, 2.5 * np.median(np.abs(fx - med)) + 1); d, fx, fy, fw = d[good], fx[good], fy[good], fw[good]
    t = np.arange(n); X, Y = np.interp(t, d[:, 0], fx), np.interp(t, d[:, 0], fy); s = F * 1.0; k = np.exp(-.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2); k /= k.sum(); sm = lambda v: np.convolve(np.pad(v, len(k) // 2, 'edge'), k, 'valid')[:n]
    X, Y = (sm(X), sm(Y)) if not a.static else (np.full(n, np.median(X)), np.full(n, np.median(Y)))
else: X, Y, fw = np.full(n, W / 2), np.full(n, H * a.face_y), np.array([0])
if a.x is not None: X[:] = a.x * W
x0 = np.clip(X - cw / 2, 0, W - cw); y0 = np.clip(Y - ch * a.face_y, 0, H - ch)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(F), '-i', '-', '-i', a.src, '-map', '0:v', '-map', '1:a?', '-vf', f'fps={a.fps}', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-shortest', a.out], stdin=subprocess.PIPE)
C = cv2.VideoCapture(a.src)
for i in range(n):
    ok, f = C.read()
    if not ok: break
    M = np.float32([[1080 / cw, 0, -x0[i] * 1080 / cw], [0, 1920 / ch, -y0[i] * 1920 / ch]]); p.stdin.write(cv2.warpAffine(f, M, (1080, 1920), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes())
p.stdin.close(); p.wait(); k = 1080 / cw; r = float(np.median(fw)) * k / 2
json.dump([{'t': round(j / F, 2), 'x': int((X[j] - x0[j]) * k - r), 'y': int((Y[j] - y0[j]) * k - r), 'w': int(2 * r), 'h': int(2 * r * 1.15)} for j in range(0, n, max(1, round(F)))], open(a.out.rsplit('.', 1)[0] + '.face.json', 'w')); print(a.out, 'source crop', round(cw), 'px wide', '(soft: upscaled %.1fx)' % k if k > 1.4 else '')
