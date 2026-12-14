# usage: composite.py <src 4K mp4> <masks.npy> <gfx dir> <out dir> <f0> <f1>
import sys, os, json, subprocess, cv2, numpy as np
SRC, MK, G, O = sys.argv[1:5]; F0, F1 = int(sys.argv[5]), int(sys.argv[6]); os.makedirs(O, exist_ok=True)
FPS, W, H, SW, SH = 30, 1080, 1920, 2160, 3840
C1, C2, P1, C3, P2, P3 = 3.26, 5.995, 8.06, 12.36, 14.19, 16.76
INVERT = {242, 244}
cl = lambda x, a=0, b=1: max(a, min(b, x)); lin = lambda t, a, b: cl((t - a) / (b - a)); eo = lambda p: 1 if p >= 1 else 1 - 2 ** (-10 * p)
M = np.load(MK); N = len(M)
# --- person tracking from the matte (1080 space), smoothed inside each shot ---
top = np.zeros(N); cxs = np.zeros(N)
for i in range(N):
    ys, xs = np.where(M[i] > 128); top[i] = ys.min() * 3; cxs[i] = np.median(xs) * 3
def smooth(a, i0, i1, k=25):
    seg = a[i0:i1]; pad = np.pad(seg, k // 2, mode='edge'); return np.convolve(pad, np.ones(k) / k, 'valid')
bot = np.array([np.where(M[i] > 128)[0].max() * 3 for i in range(N)], float)
TR = {}
for a, b in [(0, C1), (C1, C2), (C2, P1), (P1, C3), (C3, P2), (P2, P3), (P3, 99)]:
    i0, i1 = int(round(a * FPS)), min(int(round(b * FPS)), N)
    TR[(a, b)] = (i0, smooth(top, i0, i1), smooth(cxs, i0, i1), smooth(bot, i0, i1))
eio = lambda p: 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2
def ramp(t, *keys):  # keys: (t0, t1, z0, z1), ... eased between, held outside
    z = keys[0][2]
    for a, b, z0, z1 in keys:
        if t >= a: z = z0 + (z1 - z0) * eio(lin(t, a, b))
    return z
def trk(seg, i):
    i0, tp, cx, bt = TR[seg]; k = min(max(i - i0, 0), len(tp) - 1); return tp[k], cx[k], bt[k]
def about(z, ax, ay):  # zoom about anchor point (stays fixed on screen)
    return z, ax + (540 - ax) / z, ay + (960 - ay) / z
def cam(t, i):
    if t < C1:
        tp, cx, bt = trk((0, C1), i); z = (1 + 0.16 * (1 - eo(lin(t, 0, 0.2)))) * ramp(t, (0.9, 2.9, 1.0, 1.30))
        return about(z, cx, tp - 40)
    if t < C2:
        tp, cx, bt = trk((C1, C2), i); return about(ramp(t, (5.05, 5.45, 1.0, 1.2)), cx, tp - 40)
    if t < P1:
        tp, cx, bt = trk((C2, P1), i); return about(ramp(t, (6.0, 6.45, 1.22, 1.0), (6.62, 6.95, 1.0, 1.15)), cx, tp - 40)
    for (a, b), keys, target in [((P1, C3), ((10.25, 10.6, 1.45, 1.62), (11.0, 11.4, 1.62, 1.45)), .245),
                                 ((P2, P3), ((15.55, 15.95, 2.0, 1.75),), .27)]:
        if a <= t < b:
            tp, cx, bt = trk((a, b), i); z = ramp(t, *keys); return z, cx, tp + (0.5 - target) * (H / z)
    if t < P2:
        tp, cx, bt = trk((C3, P2), i); return about(ramp(t, (12.5, 14.1, 1.0, 1.2)), cx, (tp + bt) / 2)
    tp, cx, bt = trk((P3, 99), i); return about(ramp(t, (16.76, 17.3, 1.22, 1.0), (20.3, 20.7, 1.0, 1.15)), cx, tp - 60)
def box(z, cx, cy):
    w, h = W / z, H / z; cx = cl(cx, w / 2, W - w / 2); cy = cl(cy, h / 2, H - h / 2); return cx - w / 2, cy - h / 2, w, h
# --- grade: warm, low-key (towards the reference's amber studio look), highlights rolled off ---
x = np.arange(256) / 255.0
curve = np.interp(x, [0, .2, .5, .75, .9, 1], [.015, .16, .43, .68, .80, .87])
LUT = (np.stack([np.clip(curve * .90, 0, 1), np.clip(curve * .985, 0, 1), np.clip(curve * 1.045, 0, 1)], 1) * 255).astype(np.uint8).reshape(256, 1, 3)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.30 * np.clip(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .6)) ** 2, 0, 1) ** 1.4)[..., None]
rng = np.random.default_rng(3)
def grade(img):
    g = cv2.LUT(img, LUT); hsv = cv2.cvtColor(g, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= .86
    return cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)
def over(base, png):
    a = png[..., 3:4].astype(np.float32) / 255; return base * (1 - a) + png[..., :3].astype(np.float32) * a
def rmask(g):
    m = np.zeros((H, W), np.uint8)
    for r in g:
        x, y, w, h, rad = [int(round(r[k])) for k in 'xywhr']
        cv2.rectangle(m, (x + rad, y), (x + w - rad, y + h), 255, -1); cv2.rectangle(m, (x, y + rad), (x + w, y + h - rad), 255, -1)
        for px, py in [(x + rad, y + rad), (x + w - rad, y + rad), (x + rad, y + h - rad), (x + w - rad, y + h - rad)]: cv2.circle(m, (px, py), rad, 255, -1)
    return m.astype(np.float32)[..., None] / 255 * (g[0]['a'] if g else 1)
cmd = ['ffmpeg', '-v', 'error', '-ss', f'{F0 / FPS:.4f}', '-i', SRC, '-vf', 'fps=30', '-frames:v', str(F1 - F0), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
pr = subprocess.Popen(cmd, stdout=subprocess.PIPE)
for i in range(F0, F1):
    raw = pr.stdout.read(SW * SH * 3)
    if len(raw) < SW * SH * 3: break
    src = np.frombuffer(raw, np.uint8).reshape(SH, SW, 3); t = i / FPS
    z, cx, cy = cam(t, i); bx, by, bw, bh = box(z, cx, cy)
    fr = cv2.resize(src[int(by * 2):int((by + bh) * 2), int(bx * 2):int((bx + bw) * 2)], (W, H), interpolation=cv2.INTER_AREA)
    fr = fr.astype(np.float32)               # footage colour left exactly as shot
    mk = M[min(i, N - 1)].astype(np.float32)
    mk = cv2.resize(mk[int(by / 3):int((by + bh) / 3), int(bx / 3):int((bx + bw) / 3)], (W, H), interpolation=cv2.INTER_CUBIC)
    mk = cv2.GaussianBlur(np.clip((mk - 60) / 140, 0, 1), (0, 0), 1.6)[..., None]
    nm = f'{i:04d}'; back = cv2.imread(f'{G}/back/{nm}.png', cv2.IMREAD_UNCHANGED); front = cv2.imread(f'{G}/front/{nm}.png', cv2.IMREAD_UNCHANGED)
    gl = json.load(open(f'{G}/glass/{nm}.json'))
    out = fr.copy()
    if gl:
        gm = rmask(gl); bl = cv2.GaussianBlur(fr, (0, 0), 22) * 0.9 + 14
        out = out * (1 - gm) + bl * gm
    out = over(out, back)
    out = out * (1 - mk) + fr * mk            # person stays in front of the 'back' layer
    out = over(out, front)
    out = np.clip(out, 0, 255).astype(np.uint8)   # no vignette / grain
    if i in INVERT: out = 255 - out
    cv2.imwrite(f'{O}/{nm}.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 95])
pr.kill()
