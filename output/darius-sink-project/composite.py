# Composite the reference-22 style edit from edl.json.
# usage: python composite.py <first_out_frame> <last_out_frame> <out.mp4>
# Per frame: graded plate -> yellow flood (behind subject) -> gfx/back -> subject (refined matte, light wrap)
#            -> gfx/front -> travelling yellow outline -> flashes -> grain.
import sys, os, json, subprocess, numpy as np, cv2

FPS = 30
W, H = 1080, 1920
SRC_W, SRC_H = 1296, 2304            # extracted frames are 1.2x the output size
NSRC = len([f for f in os.listdir('frames') if f.endswith('.jpg')])

EDL = json.load(open('edl.json'))
o = 0.0
for s in EDL['segments']:
    s['out'] = o; s['dur'] = s['end'] - s['src']; o += s['dur']
OUT_DUR = o
NOUT = int(round(OUT_DUR * FPS))

SEGS = EDL['segments']
for k, s in enumerate(SEGS):
    s['vstart'] = s['out'] - s.get('vlead', 0)                                   # picture cut (output time)
    s['v0'] = s['src'] - s.get('vlead', 0)                                       # picture range (source time)
    s['v1'] = s['end'] - (SEGS[k + 1].get('vlead', 0) if k + 1 < len(SEGS) else 0)

def seg_at_out(t):
    cur = SEGS[0]
    for s in SEGS:
        if t >= s['vstart'] - 1e-6: cur = s
        else: break
    return cur

def src_time(t):
    s = seg_at_out(t)
    return s['src'] + (t - s['out']), s

def out_time(ts):
    for s in SEGS:
        if s['v0'] - 1e-6 <= ts < s['v1']:
            return s['out'] + ts - s['src']
    return None

# ---------- matte: temporal smoothing + guided-filter edge refinement ----------
_mc = {}
def raw_matte(i):
    i = int(np.clip(i, 0, NSRC - 1))
    if i not in _mc:
        m = cv2.imread('matte_raw/%04d.png' % i, 0)
        _mc[i] = (m.astype(np.float32) / 255) if m is not None else np.zeros((SRC_H, SRC_W), np.float32)
        if len(_mc) > 8: _mc.pop(next(iter(_mc)))
    return _mc[i]

def src_matte(i):
    return 0.25 * raw_matte(i - 1) + 0.5 * raw_matte(i) + 0.25 * raw_matte(i + 1)

def guided(I, p, r=10, eps=4e-3):
    # fast guided filter (He et al.) at half resolution
    h, w = I.shape
    Is = cv2.resize(I, (w // 2, h // 2), interpolation=cv2.INTER_AREA); ps = cv2.resize(p, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    k = (r, r)
    mI = cv2.boxFilter(Is, -1, k); mp = cv2.boxFilter(ps, -1, k)
    cIp = cv2.boxFilter(Is * ps, -1, k) - mI * mp; vI = cv2.boxFilter(Is * Is, -1, k) - mI * mI
    a = cIp / (vI + eps); b = mp - a * mI
    a = cv2.resize(cv2.boxFilter(a, -1, k), (w, h)); b = cv2.resize(cv2.boxFilter(b, -1, k), (w, h))
    return np.clip(a * I + b, 0, 1)

# ---------- camera ----------
def zoom_params(t, s):
    z0, z1 = s['zoom']; p = min(1, max(0, (t - s['out']) / max(s['dur'], 1e-6)))
    pe = p * p * (3 - 2 * p) * 0.3 + p * 0.7          # gentle, nearly linear push
    return z0 + (z1 - z0) * pe, s['center'][0], s['center'][1]

def crop_matrix(z, cx, cy):
    cw, ch = SRC_W / z, SRC_H / z
    x0 = float(np.clip(cx * SRC_W - cw / 2, 0, SRC_W - cw)); y0 = float(np.clip(cy * SRC_H - ch / 2, 0, SRC_H - ch))
    return np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])

def crop(img, M, interp=cv2.INTER_AREA):
    if M[0, 0] > 0.84: interp = cv2.INTER_CUBIC
    return cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT)

# ---------- grade: warm amber, gentle S-curve, lifted blacks, vignette ----------
def make_lut():
    x = np.arange(256) / 255.0
    s = x + 0.24 * np.sin(2 * np.pi * x) * (x * (1 - x))
    s = 0.03 + 0.97 * s
    r = s * 1.05 + 0.012; g = s * 1.00 + 0.004; b = s * 0.86
    return [(np.clip(c, 0, 1) * 255).astype(np.uint8) for c in (b, g, r)]
LUT = make_lut()
_vy, _vx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.26 * np.clip((((_vx - W / 2) / (W * 0.75)) ** 2 + ((_vy - H / 2) / (H * 0.7)) ** 2), 0, 1)).astype(np.float32)[..., None]

def grade(img):
    out = cv2.merge([cv2.LUT(c, l) for c, l in zip(cv2.split(img), LUT)])
    hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.06, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32) * VIG

# ---------- yellow flood behind the subject (pixel blocks grow in from the right) ----------
_r = np.random.default_rng(3)
BLK = 72
GX, GY = W // BLK + 1, H // BLK + 1
ORDER = (0.65 * (1 - np.arange(GX)[None, :] / GX) + 0.35 * _r.random((GY, GX))).astype(np.float32)
def flood_mask(t, t0, dur, y_full, y_end):
    p = (t - t0) / dur
    if p <= 0: return None
    cells = (ORDER < min(p, 1.2) * 1.05).astype(np.float32)
    m = cv2.resize(cells, (GX * BLK, GY * BLK), interpolation=cv2.INTER_NEAREST)[:H, :W]
    m = cv2.GaussianBlur(m, (0, 0), 3)
    fade = np.clip((y_end - np.arange(H)) / (y_end - y_full), 0, 1).astype(np.float32)[:, None]
    return m * fade
def flood_tint(img):
    lum = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    lum = (0.25 + 0.75 * lum)[..., None]
    return (lum ** 0.9) * np.array([0, 212, 255], np.float32) + (1 - lum) * np.array([0, 30, 60], np.float32)

# ---------- travelling outline along the subject's head and shoulders ----------
def outline(canvas, m, p, alpha):
    if alpha <= 0: return canvas
    cnts, _ = cv2.findContours((m > 0.5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cnts: return canvas
    c = max(cnts, key=cv2.contourArea)[:, 0, :]
    keep = c[:, 1] < H * 0.55
    if keep.sum() < 50: return canvas
    k0 = int(np.argmax(~keep)) if (~keep).any() else 0
    c = np.roll(c, -k0, axis=0); c = c[c[:, 1] < H * 0.55]
    n = len(c); L = int(n * 0.28); head = int(p * n * 0.75)
    pts = c[[(head - k) % n for k in range(L)]]
    gaps = np.where(np.abs(np.diff(pts.astype(np.int32), axis=0)).max(1) > 4)[0] + 1
    runs = [r for r in np.split(pts, gaps) if len(r) > 8]
    layer = np.zeros((H, W), np.float32)
    cv2.polylines(layer, [r.reshape(-1, 1, 2).astype(np.int32) for r in runs], False, 1.0, 5, cv2.LINE_AA)
    a = np.clip(layer + cv2.GaussianBlur(layer, (0, 0), 9) * 1.6, 0, 1)[..., None] * alpha
    return canvas * (1 - a) + np.array([40, 215, 255], np.float32) * a

def over(canvas, rgba):
    if rgba is None: return canvas
    a = rgba[..., 3:4].astype(np.float32) / 255
    if a.max() == 0: return canvas
    return canvas * (1 - a) + rgba[..., :3].astype(np.float32) * a

def load_gfx(layer, n):
    p = f'gfx/{layer}/{n:04d}.png'
    return cv2.imread(p, cv2.IMREAD_UNCHANGED) if os.path.exists(p) else None

FLASHES = [(out_time(f['src']), f['kind']) for f in EDL['flashes']]

def frame(n):
    t = n / FPS
    ts, s = src_time(t)
    si = int(round(ts * FPS)); si = min(si, NSRC - 1)
    img = cv2.imread('frames/%04d.jpg' % si)
    M = crop_matrix(*zoom_params(t, s))
    raw = crop(img, M)
    plate = grade(raw)
    m = crop(src_matte(si), M, cv2.INTER_LINEAR)
    gray = cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    m = guided(gray, m)
    m = np.clip((m - 0.08) / 0.84, 0, 1)
    bg = plate.copy(); behind = False
    for f in EDL['floods']:
        if f['src0'] <= ts < f['src1']:
            fm = flood_mask(ts, f['src0'], f['dur'], f['y_full'] * H, f['y_end'] * H)
            if fm is not None:
                fm = fm[..., None] * 0.92
                bg = bg * (1 - fm) + flood_tint(plate) * fm; behind = True
    back = load_gfx('back', n)
    if back is not None and back[..., 3].max() > 0:
        bg = over(bg, back); behind = True
    m3 = m[..., None]
    out = bg * (1 - m3) + plate * m3
    if behind:   # light wrap: let the yellow background bleed slightly onto the subject's edge
        edge = np.clip((m - cv2.GaussianBlur(m, (0, 0), 7)) * 2.5, 0, 1)[..., None]
        out = out + (cv2.GaussianBlur(bg, (0, 0), 10) - out) * edge * 0.45
    out = over(out, load_gfx('front', n))
    for oo in EDL['outlines']:
        if oo['src0'] <= ts < oo['src1']:
            p = (ts - oo['src0']) / (oo['src1'] - oo['src0'])
            out = outline(out, m, p, min(1, p / 0.15) * min(1, (1 - p) / 0.3))
    for ft, kind in FLASHES:
        if ft is None: continue
        k = int(round((t - ft) * FPS))
        if kind == 'white':
            w = {0: 1.0, 1: 0.55, 2: 0.3}.get(k, 0)
            if w: out = out * (1 - w) + 255 * w
        elif kind == 'sil' and k == 0:
            mm = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
            out = (out * 0.25 + 255 * 0.75) * (1 - mm) + 255 * mm
        elif kind == 'flicker':
            if k == 0: out = np.full_like(out, 255)
            elif k in (1, 3):
                st = 0.8 if k == 1 else 0.6
                mm = np.clip(cv2.GaussianBlur(m, (0, 0), 14) * 1.6, 0, 1)[..., None]
                wash = out * (1 - st) + 255 * st
                out = np.minimum(wash * (1 - mm) + (wash + 255 * mm * 0.5) * mm, 255)
    # fine film grain (luma only), fixed per frame
    g = np.random.default_rng(n).normal(0, 3.2, (H // 2, W // 2)).astype(np.float32)
    out = out + cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    a, b, dst = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    b = min(b, NOUT - 1)
    if dst.endswith('.png'):          # single still for checking
        cv2.imwrite(dst, frame(a)); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    for n in range(a, b + 1):
        ff.stdin.write(frame(n).tobytes())
        if n % 60 == 0: print(n, flush=True)
    ff.stdin.close(); ff.wait()
