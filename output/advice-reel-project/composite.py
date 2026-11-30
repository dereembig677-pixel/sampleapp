# Compositor. usage: python3 composite.py <raw.mp4> <gfx_dir> <out_video.mp4> [frame list for stills]
# env: SR_WEIGHTS=<realesr-general-x4v3.pth> SR_CACHE=<dir>  (Real-ESRGAN detail, blended 70/30 with Lanczos)
# 9:16 reframe of the 16:9 podcast with beat-snapped digital zooms, colour grade, grain, typography on top.
import sys, json, subprocess, numpy as np, cv2, os
RAW, GFX, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
NOGRADE = os.environ.get('NOGRADE') == '1'
STILLS = [int(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
E = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'edl.json')))
FPS, W, H, LEAD = E['fps'], 1080, 1920, 2 / E['fps']
clamp = lambda v, a=0, b=1: max(a, min(b, v)); lin = lambda t, a, b: clamp((t - a) / (b - a))
expoOut = lambda p: 1 if p >= 1 else 1 - 2 ** (-10 * p); sIO = lambda p: p * p * (3 - 2 * p)
wd, ev = E['words'], E['events']

PHOTO_CUT = 6606.767
def punch(t, name):
    """beat-snapped punch-ins: the zoom lands on the beat (expo ease-out over 0.3 s), no overshoot"""
    return sum(a * expoOut(lin(t, b, b + 0.30)) for b, a in E['punches'].get(name, []))
def camera(seg, t, ts):
    """returns (zoom, crop centre x, anchor) for output time t / source time ts"""
    p = lin(t, seg['t0'], seg['t0'] + seg['n'] / FPS); n = seg['name']
    if n == 'question': return 1.0 + 0.045 * sIO(p), seg['cx'], seg['anchor']
    if n == 'answer':   return 1.0 + 0.015 * p + punch(t, n), seg['cx'], seg['anchor']
    if n == 'laugh':    return 1.06 + 0.02 * p, seg['cx'], seg['anchor']
    if n == 'source':
        if ts >= PHOTO_CUT: return 1.05 + 0.05 * sIO(lin(t, ev['photo_cut'], seg['t0'] + seg['n'] / FPS)), 1110, (1110, 360)
        return 1.0 + 0.02 * p, seg['cx'], seg['anchor']
    if n == 'sticks':   return 1.12 + 0.02 * p + punch(t, n), seg['cx'], seg['anchor']
    if n == 'reaction': return 1.04 + 0.03 * sIO(p), seg['cx'], seg['anchor']
    return 1.0, 960, (960, 540)

SRW, SRC_DIR = os.environ.get('SR_WEIGHTS'), os.environ.get('SR_CACHE')
_up = None
def sr_roi(src, sf, cx):
    """Real-ESRGAN x4 of a 660 px wide full-height strip around the crop, stored at x2. Cached per source frame."""
    global _up
    x0 = int(clamp(cx - 330, 0, 1920 - 660)); path = f'{SRC_DIR}/{sf}_{x0}.jpg'
    if os.path.exists(path): return cv2.imread(path), x0
    if _up is None:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from sr import Upscaler; _up = Upscaler(SRW)
    up = _up(np.ascontiguousarray(src[:, x0:x0 + 660]))
    r2 = cv2.resize(up, (up.shape[1] // 2, up.shape[0] // 2), interpolation=cv2.INTER_AREA)
    cv2.imwrite(path, r2, [cv2.IMWRITE_JPEG_QUALITY, 96]); return r2, x0

def reframe(src, z, cx, A, sf=None):
    S = 1920 / 1080 * z
    ccx = A[0] + (cx - A[0]) / z; ccy = A[1] + (540 - A[1]) / z
    hw, hh = 540 / S, 960 / S
    ccx = clamp(ccx, hw, 1920 - hw); ccy = clamp(ccy, hh, 1080 - hh)
    M = np.float32([[S, 0, 540 - S * ccx], [0, S, 960 - S * ccy]])
    out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    if SRW and SRC_DIR and sf is not None:
        r2, x0 = sr_roi(src, sf, cx)
        M2 = np.float32([[S / 2, 0, S * (x0 - ccx) + 540], [0, S / 2, 960 - S * ccy]])
        srw = cv2.warpAffine(r2, M2, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        out = cv2.addWeighted(srw, 0.7, out, 0.3, 0)
        b = cv2.GaussianBlur(out, (0, 0), 1.0); return cv2.addWeighted(out, 1.12, b, -0.12, 0)
    b = cv2.GaussianBlur(out, (0, 0), 1.2); return cv2.addWeighted(out, 1.3, b, -0.3, 0)


# ---- colour grade: filmic S-curve + lifted blacks + teal shadows / warm highlights + soft highlight roll-off ----
def _curve(lift, gain, sh, hi):
    x = np.arange(256, dtype=np.float32) / 255
    s = x * x * (3 - 2 * x)                       # S-curve
    y = 0.40 * x + 0.60 * s                       # contrast amount
    y = y + sh * (1 - x) ** 2.2 * x * 4 + hi * x ** 2.2 * (1 - x) * 4   # tint shadows / highlights, ends pinned
    y = lift + (gain - lift) * y                  # lifted black, rolled-off white
    y = np.where(y > 0.85, 0.85 + (y - 0.85) * 0.75, y)   # highlight shoulder
    return np.clip(y * 255 + 0.5, 0, 255).astype(np.uint8)
LUT_B = _curve(0.040, 0.975, +0.075, -0.065)    # blue up in shadows, down in highlights (teal / warm)
LUT_G = _curve(0.030, 0.985, +0.030, +0.006)
LUT_R = _curve(0.020, 0.995, -0.050, +0.055)
def grade(img):
    if NOGRADE: return img.astype(np.float32)
    g = cv2.merge([cv2.LUT(img[..., 0], LUT_B), cv2.LUT(img[..., 1], LUT_G), cv2.LUT(img[..., 2], LUT_R)]).astype(np.float32)
    l = g[..., 0:1] * 0.114 + g[..., 1:2] * 0.587 + g[..., 2:3] * 0.299
    return l + (g - l) * 0.84                      # 16% less saturation

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - 540) / 540) ** 2 + ((yy - 900) / 1050) ** 2)
VIG = (1 - 0.22 * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]
GRAD = (1 - 0.40 * np.clip((yy - 950) / 970, 0, 1) ** 1.3)[..., None]   # darker bottom for text legibility
SHADE = (VIG * GRAD).astype(np.float32)
# the Talese photo has a light striped shirt: deeper bottom gradient so the name keeps contrast
PHOTO_SHADE = (SHADE * (1 - 0.45 * np.clip((yy - 1000) / 520, 0, 1) ** 1.1)[..., None]).astype(np.float32)
rng = np.random.default_rng(7)

def frames(seg):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f"{seg['src_f0'] / FPS:.6f}", '-i', RAW, '-frames:v', str(seg['n']),
           '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    for _ in range(seg['n']):
        buf = p.stdout.read(1920 * 1080 * 3)
        if len(buf) < 1920 * 1080 * 3: break
        yield np.frombuffer(buf, np.uint8).reshape(1080, 1920, 3)
    p.stdout.close(); p.wait()

def finish(img, f):
    t = f / FPS
    g = cv2.imread(f'{GFX}/{f:05d}.png', cv2.IMREAD_UNCHANGED)
    out = img.astype(np.float32)
    if g is not None:
        a = g[..., 3:4].astype(np.float32) / 255; out = out * (1 - a) + g[..., :3].astype(np.float32) * a
    out += rng.normal(0, 2.6, (H, W, 1)).astype(np.float32)   # fine grain, same on all channels
    return np.clip(out, 0, 255).astype(np.uint8)

enc = None
if not STILLS:
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                            '-r', '24000/1001', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16',
                            '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
os.makedirs(OUT + '_stills', exist_ok=True) if STILLS else None
for seg in E['segs']:
    rng_f = range(seg['f0'], seg['f0'] + seg['n'])
    if STILLS and not any(f in rng_f for f in STILLS): continue
    if seg['kind'] == 'card':
        src_iter = (None for _ in rng_f)
    else:
        src_iter = frames(seg)
    for f, src in zip(rng_f, src_iter):
        if STILLS and f not in STILLS: continue
        t = f / FPS
        if src is None: img = np.zeros((H, W, 3), np.uint8)
        else:
            ts = seg['src_in'] + (f - seg['f0']) / FPS
            z, cx, A = camera(seg, t, ts)
            sf = seg['src_f0'] + (f - seg['f0'])
            img = (grade(reframe(src, z, cx, A, sf)) * (PHOTO_SHADE if ts >= PHOTO_CUT else SHADE)).astype(np.uint8)
        out = finish(img, f)
        if STILLS: cv2.imwrite(f'{OUT}_stills/{f:05d}.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 88])
        else: enc.stdin.write(out.tobytes())
if enc: enc.stdin.close(); enc.wait()
print('done')
