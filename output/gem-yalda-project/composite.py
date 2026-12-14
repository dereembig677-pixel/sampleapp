# usage: composite.py <src 4K mp4> <masks.npy> <gfx dir> <out dir> <f0> <f1>
import sys, os, json, subprocess, cv2, numpy as np
SRC, MK, G, O = sys.argv[1:5]; F0, F1 = int(sys.argv[5]), int(sys.argv[6]); os.makedirs(O, exist_ok=True)
FPS, W, H, SW, SH = 30, 1080, 1920, 2160, 3840
C1, C2, P1, C3, P2, P3 = 3.26, 5.995, 8.06, 12.36, 14.19, 16.76
NSRC = 642   # source frames; later frames hold the last one (1 s end hold)
INVERT = {242, 244}
cl = lambda x, a=0, b=1: max(a, min(b, x)); lin = lambda t, a, b: cl((t - a) / (b - a)); eo = lambda p: 1 if p >= 1 else 1 - 2 ** (-10 * p)
M = np.load(MK); N = len(M)
# --- person tracking from the matte (1080 space), smoothed inside each shot ---
top = np.zeros(N); cxs = np.zeros(N)
for i in range(N):
    ys, xs = np.where(M[i] > 128); top[i] = ys.min() * 3; cxs[i] = np.median(xs) * 3
def smooth(a, i0, i1, k=25):
    seg = a[i0:i1]; pad = np.pad(seg, k // 2, mode='edge'); return np.convolve(pad, np.ones(k) / k, 'valid')
SEGS = [(0, C1), (P1, C3), (C3, P2), (P2, P3), (P3, 99)]
TR = {}
for a, b in SEGS:
    i0, i1 = int(round(a * FPS)), min(int(round(b * FPS)), N); TR[(a, b)] = (i0, smooth(top, i0, i1), smooth(cxs, i0, i1))
def tracked(t, i, seg, z, target):
    i0, tp, cx = TR[seg]; k = min(max(i - i0, 0), len(tp) - 1); return z, cx[k], tp[k] + (0.5 - target) * (H / z)
push = lambda dt: 1 + 0.012 * dt          # slow push-in inside every shot
def cam(t, i):
    if t < C1: return tracked(t, i, (0, C1), (1.7 + 0.28 * (1 - eo(lin(t, 0, .22)))) * push(t), .40)   # hook: punched in, fast zoom-out
    if t < C2: return 1.0 * push(t - C1), 540, 960
    if t < P1: return 1.0 * push(t - C2), 540, 960
    if t < C3: return tracked(t, i, (P1, C3), 1.45 * push(t - P1), .245)
    if t < P2: return tracked(t, i, (C3, P2), 1.0 + 0.30 * (lin(t, C3, P2) ** 1.2), .47)
    if t < P3: return tracked(t, i, (P2, P3), 2.0 * push(t - P2), .27)
    return tracked(t, i, (P3, 99), 1.08 + 0.022 * (t - P3), .29)
# product close-up inserts (live 4K crops, or a still with slow push); drawn behind the person
INS = [  # t0, t1, card x,y,w,h, source rect in 1080-space (x,y,w,h), still time or None
    (-0.1, C1, 70, 860, 320, 400, (250, 600, 170, 212), 2.2),
    (3.30, 5.02, 150, 250, 720, 400, (352, 990, 252, 140), None),
    (17.10, 19.40, 150, 250, 720, 400, (790, 690, 290, 161), 18.9),
]
STILL = {}
def card_mask(w, h, r):
    m = np.zeros((h, w), np.uint8); cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
    for px, py in [(r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)]: cv2.circle(m, (px, py), r, 255, -1)
    return cv2.GaussianBlur(m, (0, 0), 1.0).astype(np.float32)[..., None] / 255
def draw_inserts(out, src, t):
    for t0, t1, x, y, w, h, (sx, sy, sw, sh), still in INS:
        if not (t0 <= t < t1): continue
        p = eo(lin(t, t0, t0 + .45)); q = lin(t, t1 - .2, t1) if t1 != C1 else 0
        a = min(1, p * 1.8) * (1 - q)
        if a <= 0: continue
        if still is not None:
            if still not in STILL:
                STILL[still] = cv2.imread(f"{os.path.dirname(MK)}/still_{still}.png")
            img = STILL[still]; zz = 1 + 0.06 * lin(t, t0, t1)
            cxs_, cys_ = sx + sw / 2, sy + sh / 2; sw2, sh2 = sw / zz, sh / zz; sx2, sy2 = cxs_ - sw2 / 2, cys_ - sh2 / 2
        else:
            img = src; sx2, sy2, sw2, sh2 = sx, sy, sw, sh
        crop = img[int(sy2 * 2):int((sy2 + sh2) * 2), int(sx2 * 2):int((sx2 + sw2) * 2)]
        c = grade(cv2.resize(crop, (w, h), interpolation=cv2.INTER_CUBIC)).astype(np.float32)
        if p < .98 or q > 0: c = cv2.GaussianBlur(c, (0, 0), 1 + 10 * max(1 - p, q))
        yy0 = int(y + (1 - p) * 60 - q * 40)
        cm = card_mask(w, h, 34); bm = card_mask(w + 8, h + 8, 38)
        # soft shadow
        sh_ = np.zeros((H, W), np.float32); y_a, y_b = max(yy0 + 18, 0), min(yy0 + h + 18, H); sh_[y_a:y_b, x + 8:x + w - 8] = 1
        out *= (1 - 0.45 * a * cv2.GaussianBlur(sh_, (0, 0), 26)[..., None])
        ys, ye = max(yy0 - 4, 0), min(yy0 + h + 4, H)
        reg = out[ys:ye, x - 4:x + w + 4]; bmm = bm[(ys - (yy0 - 4)):(ys - (yy0 - 4)) + (ye - ys)] * a
        reg[:] = reg * (1 - bmm) + 240 * bmm                     # light border
        ys2, ye2 = max(yy0, 0), min(yy0 + h, H); o = ys2 - yy0
        reg = out[ys2:ye2, x:x + w]; cmm = cm[o:o + (ye2 - ys2)] * a
        reg[:] = reg * (1 - cmm) + c[o:o + (ye2 - ys2)] * cmm
    return out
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
F0s = min(F0, NSRC - 1)
cmd = ['ffmpeg', '-v', 'error', '-ss', f'{F0s / FPS:.4f}', '-i', SRC, '-vf', 'fps=30', '-frames:v', str(max(1, min(F1, NSRC) - F0s)), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
pr = subprocess.Popen(cmd, stdout=subprocess.PIPE); src = None
for i in range(F0, F1):
    if i < NSRC or src is None:
        raw = pr.stdout.read(SW * SH * 3)
        if len(raw) == SW * SH * 3: src = np.frombuffer(raw, np.uint8).reshape(SH, SW, 3)
    t = i / FPS
    z, cx, cy = cam(t, i); bx, by, bw, bh = box(z, cx, cy)
    fr = cv2.resize(src[int(by * 2):int((by + bh) * 2), int(bx * 2):int((bx + bw) * 2)], (W, H), interpolation=cv2.INTER_AREA)
    fr = grade(fr).astype(np.float32)
    mk = M[min(i, N - 1)].astype(np.float32)
    mk = cv2.resize(mk[int(by / 3):int((by + bh) / 3), int(bx / 3):int((bx + bw) / 3)], (W, H), interpolation=cv2.INTER_CUBIC)
    mk = cv2.GaussianBlur(np.clip((mk - 60) / 140, 0, 1), (0, 0), 1.6)[..., None]
    soft = cv2.GaussianBlur(mk, (0, 0), 7)[..., None]
    L = fr.mean(2, keepdims=True); k = np.clip((L - 160) / 95, 0, 1)
    fr = fr * (0.84 - 0.20 * k) * (1 - soft) + np.clip(fr * 1.04, 0, 255) * soft
    nm = f'{i:04d}'; back = cv2.imread(f'{G}/back/{nm}.png', cv2.IMREAD_UNCHANGED); front = cv2.imread(f'{G}/front/{nm}.png', cv2.IMREAD_UNCHANGED)
    gl = json.load(open(f'{G}/glass/{nm}.json'))
    out = fr.copy()
    if gl:
        gm = rmask(gl); bl = cv2.GaussianBlur(fr, (0, 0), 22) * 0.9 + 14
        out = out * (1 - gm) + bl * gm
    out = draw_inserts(out, src, t)
    out = over(out, back)
    out = out * (1 - mk) + fr * mk            # person stays in front of the 'back' layer
    out = over(out, front)
    out = np.clip(out * VIG + rng.normal(0, 2.0, (H, W, 1)), 0, 255).astype(np.uint8)
    if i in INVERT: out = 255 - out
    cv2.imwrite(f'{O}/{nm}.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 95])
pr.kill()
