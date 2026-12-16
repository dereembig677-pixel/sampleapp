# Composite the reference-22 style edit.
# usage: python composite.py <first_out_frame> <last_out_frame> <out.mp4>
# Layers per frame: graded plate -> yellow flood (behind subject) -> gfx/back -> subject (matte) -> gfx/front
#                   -> travelling yellow outline -> flashes.
import sys, os, json, subprocess, numpy as np, cv2

FPS = 30
W, H = 1080, 1920
SRC_W, SRC_H = 1296, 2304          # extracted frames are 1.2x the output size

EDL = json.load(open('edl.json'))   # output segments -> source frames, zooms, flashes, outline passes

def seg_at(t):
    for s in EDL['segments']:
        if s['out'] <= t < s['out'] + s['dur'] + 1e-6:
            return s
    return EDL['segments'][-1]

def src_index(t):
    s = seg_at(t)
    return int(round((s['src'] + (t - s['out'])) * FPS)), s

# ---------- matte (temporally smoothed) ----------
_mc = {}
def raw_matte(i):
    if i not in _mc:
        m = cv2.imread('matte_raw/%04d.png' % i, 0)
        if m is None:
            m = np.zeros((SRC_H, SRC_W), np.uint8)
        _mc[i] = m.astype(np.float32) / 255
        if len(_mc) > 12:
            _mc.pop(next(iter(_mc)))
    return _mc[i]

def matte(i):
    m = 0.25 * raw_matte(max(i - 1, 0)) + 0.5 * raw_matte(i) + 0.25 * raw_matte(i + 1)
    m = cv2.GaussianBlur(m, (0, 0), 1.6)
    return np.clip((m - 0.15) / 0.7, 0, 1)

# ---------- camera ----------
def zoom_params(t, s):
    z0, z1 = s.get('zoom', [1.0, 1.0])
    p = (t - s['out']) / max(s['dur'], 1e-6)
    z = z0 + (z1 - z0) * p
    cx, cy = s.get('center', [0.5, 0.45])
    return z, cx, cy

def crop(img, z, cx, cy, interp=cv2.INTER_AREA):
    h, w = img.shape[:2]
    cw, ch = w / z, h / z
    x0 = np.clip(cx * w - cw / 2, 0, w - cw); y0 = np.clip(cy * h - ch / 2, 0, h - ch)
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return cv2.warpAffine(img, M, (W, H), flags=interp if z <= 1.2 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

# ---------- grade: warm amber, gentle S-curve, lifted blacks ----------
def make_lut():
    x = np.arange(256) / 255.0
    s = x + 0.10 * np.sin(2 * np.pi * x) * (x * (1 - x)) * 4 * 0.6   # mild S
    s = 0.03 + 0.97 * s
    r = np.clip(s * 1.05 + 0.012, 0, 1); g = np.clip(s * 1.00 + 0.004, 0, 1); b = np.clip(s * 0.86, 0, 1)
    return [(np.clip(c, 0, 1) * 255).astype(np.uint8) for c in (b, g, r)]
LUT = make_lut()
_vy, _vx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.28 * np.clip((((_vx - W / 2) / (W * 0.75)) ** 2 + ((_vy - H / 2) / (H * 0.7)) ** 2), 0, 1)).astype(np.float32)[..., None]

def grade(img):
    out = cv2.merge([cv2.LUT(c, l) for c, l in zip(cv2.split(img), LUT)])
    hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.08, 0, 255)
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32) * VIG

# ---------- yellow flood behind the subject (pixel blocks grow in from the right) ----------
rng = np.random.default_rng(3)
BLK = 72
GX, GY = W // BLK + 1, H // BLK + 1
ORDER = np.zeros((GY, GX), np.float32)
for gy in range(GY):
    for gx in range(GX):
        ORDER[gy, gx] = 0.65 * (1 - gx / GX) + 0.35 * rng.random()   # right side first
def flood_mask(t, t0, dur, y_full, y_end):
    p = np.clip((t - t0) / dur, 0, 1.2)
    if p <= 0: return None
    cells = (ORDER < p * 1.05).astype(np.float32)
    m = cv2.resize(cells, (GX * BLK, GY * BLK), interpolation=cv2.INTER_NEAREST)[:H, :W]
    m = cv2.GaussianBlur(m, (0, 0), 3)
    fade = np.clip((y_end - np.arange(H)) / (y_end - y_full), 0, 1).astype(np.float32)[:, None]
    return m * fade
def flood_tint(img):
    lum = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    lum = 0.25 + 0.75 * lum
    yel = np.array([0, 212, 255], np.float32)                    # BGR of #FFD400
    return (lum[..., None] ** 0.9) * yel * 1.0 + (1 - lum[..., None]) * np.array([0, 30, 60], np.float32)

# ---------- travelling outline along the subject's silhouette ----------
def outline(canvas, m, p, alpha):
    if alpha <= 0: return canvas
    cnts, _ = cv2.findContours((m > 0.5).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cnts: return canvas
    c = max(cnts, key=cv2.contourArea)[:, 0, :]
    if len(c) < 50: return canvas
    keep = c[:, 1] < H * 0.55                                    # head and shoulders only (never the faucet/sink)
    if keep.sum() < 50: return canvas
    k0 = int(np.argmax(~keep)) if (~keep).any() else 0            # rotate so the kept run is contiguous
    c = np.roll(c, -k0, axis=0); c = c[c[:, 1] < H * 0.55]
    n = len(c)
    start = 0
    L = int(n * 0.28)
    head = int(start + p * n * 0.75)
    idx = [(head - k) % n for k in range(L)]
    pts = c[idx]
    layer = np.zeros((H, W), np.float32)
    # split where the filtered contour jumps, so no straight line is drawn across the body
    gaps = np.where(np.abs(np.diff(pts.astype(np.int32), axis=0)).max(1) > 4)[0] + 1
    runs = [r for r in np.split(pts, gaps) if len(r) > 8]
    cv2.polylines(layer, [r.reshape(-1, 1, 2).astype(np.int32) for r in runs], False, 1.0, 5, cv2.LINE_AA)
    taper = np.zeros((H, W), np.float32)
    glow = cv2.GaussianBlur(layer, (0, 0), 9) * 1.6
    a = np.clip(layer + glow, 0, 1)[..., None] * alpha
    yel = np.array([40, 215, 255], np.float32)
    return canvas * (1 - a) + yel * a

def over(canvas, rgba):
    if rgba is None: return canvas
    a = rgba[..., 3:4].astype(np.float32) / 255
    return canvas * (1 - a) + rgba[..., :3].astype(np.float32) * a

def load_gfx(layer, n):
    p = f'gfx/{layer}/{n:04d}.png'
    return cv2.imread(p, cv2.IMREAD_UNCHANGED) if os.path.exists(p) else None

def frame(n):
    t = n / FPS
    si, s = src_index(t)
    img = cv2.imread('frames/%04d.jpg' % si)
    z, cx, cy = zoom_params(t, s)
    plate = grade(crop(img, z, cx, cy))
    m = crop(matte(si), z, cx, cy, cv2.INTER_LINEAR)
    bg = plate.copy()
    for f in EDL.get('floods', []):
        if f['t0'] <= t < f['t1']:
            fm = flood_mask(t, f['t0'], f['dur'], f['y_full'] * H, f['y_end'] * H)
            if fm is not None:
                bg = bg * (1 - fm[..., None] * 0.92) + flood_tint(plate) * fm[..., None] * 0.92
    bg = over(bg, load_gfx('back', n))
    out = bg * (1 - m[..., None]) + plate * m[..., None]
    out = over(out, load_gfx('front', n))
    for o in EDL.get('outlines', []):
        if o['t0'] <= t < o['t1']:
            p = (t - o['t0']) / (o['t1'] - o['t0'])
            a = min(1, p / 0.15) * min(1, (1 - p) / 0.3)
            out = outline(out, m, p, a)
    # flashes: list of [time, kind] ; kinds: white (1 frame 100% + 2 frames 55/35%), sil (subject silhouette), flicker
    for fl in EDL.get('flashes', []):
        k = int(round((t - fl['t']) * FPS))
        if fl['kind'] == 'white':
            w = {0: 1.0, 1: 0.55, 2: 0.32}.get(k, 0)
            out = out * (1 - w) + 255 * w
        elif fl['kind'] == 'sil' and k in (0,):
            mm = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
            wash = out * 0.25 + 255 * 0.75
            out = wash * (1 - mm) + 255 * mm
        elif fl['kind'] == 'flicker':
            if k == 0: out = np.full_like(out, 255)
            elif k in (1, 3):
                st = 0.8 if k == 1 else 0.6
                mm = np.clip(cv2.GaussianBlur(m, (0, 0), 14) * 1.6, 0, 1)[..., None]
                wash = out * (1 - st) + 255 * st
                out = wash * (1 - mm) + (out * (1 - st) + 255 * st + 255 * mm * 0.5) * mm
                out = np.minimum(out, 255)
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    a, b, dst = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    for n in range(a, b + 1):
        ff.stdin.write(frame(n).tobytes())
        if n % 30 == 0: print(n, flush=True)
    ff.stdin.close(); ff.wait()
