# usage: composite.py <build dir> <broll mp4> <out dir> [start end]
import sys, os, cv2, numpy as np
D, BR, O = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(O, exist_ok=True)
N, FPS, W, H = 168, 30, 1080, 1920
F0, F1 = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, N)
clamp = lambda x, a=0, b=1: max(a, min(b, x)); lin = lambda t, a, b: clamp((t - a) / (b - a))
expoOut = lambda p: 1 if p >= 1 else 1 - 2 ** (-10 * p); expoIn = lambda p: 0 if p <= 0 else 2 ** (10 * p - 10)
# ---- colour grade: soft warm look, highlights compressed (bright white walls), lifted blacks ----
x = np.arange(256) / 255.0
curve = np.interp(x, [0, .25, .5, .75, .92, 1], [.025, .225, .5, .755, .875, .925])
LUT = np.stack([np.clip(curve * 0.955, 0, 1), np.clip(curve * 1.0, 0, 1), np.clip(curve * 1.03, 0, 1)], 1)  # B,G,R
LUT = (LUT * 255).astype(np.uint8).reshape(256, 1, 3)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.16 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.58)) ** 2, 0, 1) ** 1.3)[..., None]
rng = np.random.default_rng(7)
def grade(img, sat=0.93):
    g = cv2.LUT(img, LUT)
    hsv = cv2.cvtColor(g, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= sat
    return cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)
def finish(f):
    f = f.astype(np.float32) * VIG + rng.normal(0, 2.2, (H, W, 1)).astype(np.float32)
    return np.clip(f, 0, 255)
# ---- camera: scale s about source anchor A placed at output point O ----
def cam(t):
    if t < 1.96: return 1.10 + 0.12 * (t / 1.96), (560, 980), (540, 960)
    if t < 3.22:
        p = expoOut(lin(t, 1.96, 2.24)); s = 1.22 + (1.85 - 1.22) * p + 0.07 * lin(t, 2.24, 3.22)
        A = (560 + 15 * p, 980 - 240 * p); Oo = (540, 960 - 60 * p)
        if t > 3.08: s *= 1 + 0.22 * expoIn(lin(t, 3.08, 3.22))
        return s, A, Oo
    return 1.20 + 0.07 * lin(t, 4.40, 5.6), (560, 1000), (540, 1040)
def warp(img, s, A, Oo, interp=cv2.INTER_LINEAR):
    M = np.float32([[s, 0, Oo[0] - A[0] * s], [0, s, Oo[1] - A[1] * s]])
    return cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT)
def zoomblur(img, amt, c=(540, 900), n=7):
    if amt < 0.004: return img
    acc = np.zeros(img.shape, np.float32)
    for i in range(n): acc += warp(img, 1 + amt * i / (n - 1), c, c).astype(np.float32)
    return (acc / n).astype(np.uint8)
def rounded_mask(w, h, r):
    m = np.zeros((h, w), np.uint8); cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
    for px, py in [(r, r), (w - r, r), (r, h - r), (w - r, h - r)]: cv2.circle(m, (px, py), r, 255, -1)
    return cv2.GaussianBlur(m, (0, 0), 1.0).astype(np.float32)[..., None] / 255
cap = cv2.VideoCapture(BR); bfps = cap.get(5)
def broll_at(t):
    cap.set(1, int((2.0 + (t - 3.12)) * bfps)); ok, f = cap.read(); return f
def cover(f, w=W, h=H):
    fh, fw = f.shape[:2]; s = max(w / fw, h / fh); r = cv2.resize(f, (int(fw * s + .5), int(fh * s + .5)))
    y0, x0 = (r.shape[0] - h) // 2, (r.shape[1] - w) // 2; return r[y0:y0 + h, x0:x0 + w]
CW, CH = 960, 540; CM = rounded_mask(CW, CH, 40); CMB = rounded_mask(CW + 12, CH + 12, 46)
def broll_frame(t):
    f = grade(broll_at(t), sat=0.88)
    bg = cv2.GaussianBlur(cover(f), (0, 0), 34).astype(np.float32) * 0.80 + np.array([10, 14, 22], np.float32)
    p = expoOut(lin(t, 3.18, 3.55)); q = expoIn(lin(t, 4.34, 4.52))
    sc = (0.90 + 0.10 * p) * (1 + 0.06 * q); cw, ch = int(CW * sc), int(CH * sc)
    card = cv2.resize(f, (cw, ch), interpolation=cv2.INTER_AREA).astype(np.float32)
    x0, y0 = W // 2 - cw // 2, 900 - ch // 2
    sh = np.zeros((H, W), np.float32); sh[y0 + 22:y0 + ch + 22, x0 + 10:x0 + cw - 10] = 1; sh = cv2.GaussianBlur(sh, (0, 0), 30)[..., None]
    out = bg * (1 - 0.45 * sh)
    bm = cv2.resize(CMB, (cw + 12, ch + 12))[..., None]; reg = out[y0 - 6:y0 + ch + 6, x0 - 6:x0 + cw + 6]
    out[y0 - 6:y0 + ch + 6, x0 - 6:x0 + cw + 6] = reg * (1 - bm) + np.array([232, 241, 246], np.float32) * bm
    m = cv2.resize(CM, (cw, ch))[..., None]; reg = out[y0:y0 + ch, x0:x0 + cw]; out[y0:y0 + ch, x0:x0 + cw] = reg * (1 - m) + card * m
    out = np.clip(out, 0, 255).astype(np.uint8)
    blur = (1 - p) * 10 + q * 12
    if blur > 0.5:
        k = cv2.GaussianBlur(out, (0, 0), blur); a = (1 - p) * 0.6 + q * 0.6; out = cv2.addWeighted(out, 1 - min(a, 1), k, min(a, 1), 0)
    return out, p, q
for n in range(F0, min(F1, N)):
    t = n / FPS
    src = grade(cv2.imread(f'{D}/src/{n + 1:04d}.png'))
    s, A, Oo = cam(t); frame = warp(src, s, A, Oo)
    if 1.96 <= t < 2.24: frame = zoomblur(frame, 0.10 * (1 - expoOut(lin(t, 1.96, 2.24))), (540, 900))
    if 3.08 <= t < 3.22: frame = zoomblur(frame, 0.22 * lin(t, 3.08, 3.22), (540, 900))
    fr = frame.astype(np.float32)
    # title behind the subject
    bk = cv2.imread(f'{D}/gfx/back/{n:04d}.png', cv2.IMREAD_UNCHANGED)
    if bk is not None and bk[..., 3].max() > 0:
        a = bk[..., 3:4].astype(np.float32) / 255; comp = fr * (1 - a) + bk[..., :3].astype(np.float32) * a
        mp = f'{D}/mask_u/{n + 1:04d}.png'
        if os.path.exists(mp):
            m = warp(cv2.imread(mp, 0), s, A, Oo).astype(np.float32)[..., None] / 255
            m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]; fr = comp * (1 - m) + fr * m
        else: fr = comp
    # B-roll beat
    if 3.12 <= t < 4.56:
        bf, p, q = broll_frame(t)
        mix = expoOut(lin(t, 3.12, 3.26)) * (1 - expoIn(lin(t, 4.40, 4.56)))
        fr = fr * (1 - mix) + bf.astype(np.float32) * mix
    if 4.48 <= t < 4.75:  # focus pull back onto the speaker
        k = 1 - expoOut(lin(t, 4.48, 4.75)); fr = cv2.GaussianBlur(fr, (0, 0), 0.5 + 8 * k) if k > 0.05 else fr
    fr = finish(fr)
    fg = cv2.imread(f'{D}/gfx/front/{n:04d}.png', cv2.IMREAD_UNCHANGED)
    if fg is not None:
        a = fg[..., 3:4].astype(np.float32) / 255; fr = fr * (1 - a) + fg[..., :3].astype(np.float32) * a
    cv2.imwrite(f'{O}/{n:04d}.png', np.clip(fr, 0, 255).astype(np.uint8))
print('ok', F0, F1)
