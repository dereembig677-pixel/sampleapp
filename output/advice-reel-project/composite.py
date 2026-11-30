# v5 compositor (Glow Text guide). usage: python3 composite.py <raw.mp4> <gfx_dir> <out_video.mp4> [frame list for stills]
# env: SR_WEIGHTS=<realesr-general-x4v3.pth> SR_CACHE=<dir>   (Real-ESRGAN detail, blended 70/30 with Lanczos)
# 30 fps output from 23.976 fps source · inset open · speaker push-ins 103→108 % · photo B-roll darkened + halftone ·
# colour grade · grain · typography layer on top (the Part I card is drawn opaque by gfx.html).
import sys, json, subprocess, numpy as np, cv2, os
RAW, GFX, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
STILLS = [int(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
E = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'edl.json')))
FPS, SFPS, W, H = E['fps'], E['src_fps'], 1080, 1920
clamp = lambda v, a=0, b=1: max(a, min(b, v)); lin = lambda t, a, b: clamp((t - a) / (b - a))
sIO = lambda p: p * p * (3 - 2 * p); easeOut = lambda p: 1 - (1 - p) ** 3

def camera(seg, t):
    """(zoom, crop centre x, anchor). Speakers: barely-there push 103→108 % per sentence; B-roll drift ≤ 2 % (§22.5)."""
    p = lin(t, seg['t0'], seg['t0'] + seg['dur']); n = seg['name']
    if n in ('inset', 'question'):            # one sentence across both segments
        p = lin(t, E['seg_t0']['inset'], E['seg_t0']['card'])
        return 1.03 + 0.05 * sIO(p), seg['cx'], seg['anchor']
    if n == 'photo': return 1.05 + 0.02 * p, seg['cx'], seg['anchor']
    if n == 'laugh': return 1.03 + 0.03 * p, seg['cx'], seg['anchor']
    return 1.03 + 0.05 * sIO(p), seg['cx'], seg['anchor']

SRW, SRC_DIR = os.environ.get('SR_WEIGHTS'), os.environ.get('SR_CACHE')
_up = None
def sr_roi(src, sf, cx):
    global _up
    x0 = int(clamp(cx - 330, 0, 1920 - 660)); path = f'{SRC_DIR}/{sf}_{x0}.jpg'
    if os.path.exists(path): return cv2.imread(path), x0
    if _up is None:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from sr import Upscaler; _up = Upscaler(SRW)
    up = _up(np.ascontiguousarray(src[:, x0:x0 + 660]))
    r2 = cv2.resize(up, (up.shape[1] // 2, up.shape[0] // 2), interpolation=cv2.INTER_AREA)
    cv2.imwrite(path, r2, [cv2.IMWRITE_JPEG_QUALITY, 96]); return r2, x0

def reframe(src, z, cx, A, sf):
    S = 1920 / 1080 * z
    ccx = A[0] + (cx - A[0]) / z; ccy = A[1] + (540 - A[1]) / z
    hw, hh = 540 / S, 960 / S
    ccx = clamp(ccx, hw, 1920 - hw); ccy = clamp(ccy, hh, 1080 - hh)
    M = np.float32([[S, 0, 540 - S * ccx], [0, S, 960 - S * ccy]])
    out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    if SRW and SRC_DIR:
        r2, x0 = sr_roi(src, sf, cx)
        M2 = np.float32([[S / 2, 0, S * (x0 - ccx) + 540], [0, S / 2, 960 - S * ccy]])
        srw = cv2.warpAffine(r2, M2, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        out = cv2.addWeighted(srw, 0.7, out, 0.3, 0)
        b = cv2.GaussianBlur(out, (0, 0), 1.0); return cv2.addWeighted(out, 1.12, b, -0.12, 0)
    b = cv2.GaussianBlur(out, (0, 0), 1.2); return cv2.addWeighted(out, 1.3, b, -0.3, 0)

# ---- colour grade (v2): filmic S-curve, lifted blacks, teal shadows / warm highlights, -16 % saturation ----
def _curve(lift, gain, sh, hi):
    x = np.arange(256, dtype=np.float32) / 255
    s = x * x * (3 - 2 * x); y = 0.40 * x + 0.60 * s
    y = y + sh * (1 - x) ** 2.2 * x * 4 + hi * x ** 2.2 * (1 - x) * 4
    y = lift + (gain - lift) * y; y = np.where(y > 0.85, 0.85 + (y - 0.85) * 0.75, y)
    return np.clip(y * 255 + 0.5, 0, 255).astype(np.uint8)
LUT_B = _curve(0.040, 0.975, +0.075, -0.065); LUT_G = _curve(0.030, 0.985, +0.030, +0.006); LUT_R = _curve(0.020, 0.995, -0.050, +0.055)
def grade(img):
    g = cv2.merge([cv2.LUT(img[..., 0], LUT_B), cv2.LUT(img[..., 1], LUT_G), cv2.LUT(img[..., 2], LUT_R)]).astype(np.float32)
    l = g[..., 0:1] * 0.114 + g[..., 1:2] * 0.587 + g[..., 2:3] * 0.299
    return l + (g - l) * 0.84

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - 540) / 540) ** 2 + ((yy - 900) / 1050) ** 2)
VIG = (1 - 0.22 * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]
GRAD = (1 - 0.38 * np.clip((yy - 950) / 970, 0, 1) ** 1.3)[..., None]
SHADE = (VIG * GRAD).astype(np.float32)
# §23.1 B-roll darkening: about -0.8 stop, radial vignette (feather ~40 % of width) to near-black edges
rv = np.sqrt(((xx - 540) / 620) ** 2 + ((yy - 820) / 1000) ** 2)
BROLL = (0.46 * (1 - 0.85 * np.clip((rv - 0.55) / 0.6, 0, 1) ** 1.4) * (1 - 0.35 * np.clip((yy - 1000) / 900, 0, 1)))[..., None].astype(np.float32)
# §23.2 halftone: uniform dot grid (dot ≈ 7 px, spacing ≈ 14 px at 1080 wide), multiply ~60 %
gx = (xx % 14) - 7; gy = (yy % 14) - 7
DOTS = np.clip(3.9 - np.sqrt(gx * gx + gy * gy), 0, 1)
HALFTONE = (1 - 0.60 * DOTS)[..., None].astype(np.float32)
rng = np.random.default_rng(7)

def source_frames(seg):
    """yield (source frame index, image) for each 30 fps output frame of the segment"""
    want = [round((seg['vsrc'] + k / FPS) * SFPS) for k in range(seg['n'])]
    first, last = want[0], want[-1]
    cmd = ['ffmpeg', '-v', 'error', '-ss', f"{first / SFPS:.6f}", '-i', RAW, '-frames:v', str(last - first + 1),
           '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE); cur, img = first - 1, None
    for wf in want:
        while cur < wf:
            buf = p.stdout.read(1920 * 1080 * 3)
            if len(buf) < 1920 * 1080 * 3: break
            img = np.frombuffer(buf, np.uint8).reshape(1080, 1920, 3); cur += 1
        yield wf, img
    p.stdout.close(); p.wait()

def overlay(img, f):
    g = cv2.imread(f'{GFX}/{f:05d}.png', cv2.IMREAD_UNCHANGED)
    out = img.astype(np.float32)
    if g is not None:
        a = g[..., 3:4].astype(np.float32) / 255; out = out * (1 - a) + g[..., :3].astype(np.float32) * a
    out += rng.normal(0, 2.6, (H, W, 1)).astype(np.float32)     # grain 2–3 % (also de-bands the card gradient, §4)
    return np.clip(out, 0, 255).astype(np.uint8)

def inset(img, t):
    """§23.3 inset open: centred rectangle at 62 % width on white, ease-out to full-bleed over 0.8 s, soft shadow"""
    p = easeOut(lin(t, 0, 0.8))
    if p >= 1: return img
    k = 0.62 + 0.38 * p; w, h = int(W * k), int(H * k)
    small = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    canvas = np.full((H, W, 3), 255, np.float32)
    x0, y0 = (W - w) // 2, (H - h) // 2
    sh = np.zeros((H, W), np.float32); sh[y0 + 6:y0 + h + 6, x0:x0 + w] = 1
    sh = cv2.GaussianBlur(sh, (0, 0), 18)[..., None] * 0.25 * (1 - p)
    canvas = canvas * (1 - sh)
    canvas[y0:y0 + h, x0:x0 + w] = small
    return canvas.astype(np.uint8)

enc = None
if not STILLS:
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
else: os.makedirs(OUT + '_stills', exist_ok=True)
for seg in E['segs']:
    fr_ = range(seg['f0'], seg['f0'] + seg['n'])
    if STILLS and not any(f in fr_ for f in STILLS): continue
    it = source_frames(seg) if seg['kind'] == 'src' else ((None, None) for _ in fr_)
    for f, (sf, src) in zip(fr_, it):
        if STILLS and f not in STILLS: continue
        t = f / FPS
        if src is None: img = np.zeros((H, W, 3), np.uint8)          # card (gfx draws the stage) / black end
        else:
            z, cx, A = camera(seg, t)
            g = grade(reframe(src, z, cx, A, sf))
            g = g * (BROLL * HALFTONE) if seg['name'] == 'photo' else g * SHADE
            img = np.clip(g, 0, 255).astype(np.uint8)
        out = overlay(img, f)
        if t < 0.8: out = inset(out, t)
        if seg['kind'] == 'black': out = np.zeros((H, W, 3), np.uint8)   # true black end
        if STILLS: cv2.imwrite(f'{OUT}_stills/{f:05d}.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 90])
        else: enc.stdin.write(out.tobytes())
if enc: enc.stdin.close(); enc.wait()
print('done')
