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
TR = {}
for a, b in [(P1, C3), (P2, P3)]:
    i0, i1 = int(round(a * FPS)), int(round(b * FPS)); TR[(a, b)] = (i0, smooth(top, i0, i1), smooth(cxs, i0, i1))
def cam(t, i):
    if t < C1: return 1 + 0.16 * (1 - eo(lin(t, 0, 0.2))), 540, 960
    for (a, b), z, target in [((P1, C3), 1.45, .245), ((P2, P3), 2.0, .27)]:
        if a <= t < b:
            i0, tp, cx = TR[(a, b)]; k = min(i - i0, len(tp) - 1); h = H / z
            return z, cx[k], tp[k] + (0.5 - target) * h
    return 1.0, 540, 960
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
    fr = grade(fr).astype(np.float32)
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
    out = np.clip(out * VIG + rng.normal(0, 2.0, (H, W, 1)), 0, 255).astype(np.uint8)
    if i in INVERT: out = 255 - out
    cv2.imwrite(f'{O}/{nm}.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 95])
pr.kill()
