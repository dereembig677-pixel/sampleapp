# composite.py RAW.mp4 OVDIR TRACK.json MATTEDIR OUT.mp4 [F0 F1 | --frames a,b,c --jpg DIR]
# env CTA=cta.mp4: the CTA clip is appended after frame 716 (+ an 18-frame hold on its last frame)
# Per output frame (1080x1920, 30 fps):
#   plate (read at 1620x2880 from the 4K source) -> digital zoom/settle -> grade
#   -> 'behind' text (tracked: anchor coords -> track -> zoom) under the subject matte
#   -> 'plate' text (zoom only) -> magnifier content -> 'front' HUD -> light-leak flashes
import sys, os, json, subprocess, numpy as np, cv2

RAW, OV, TRACK, MD, OUT = sys.argv[1:6]
args = sys.argv[6:]
FRAMES = None; JPG = None
if args and args[0] == '--frames':
    FRAMES = [int(x) for x in args[1].split(',')]; JPG = args[3] if len(args) > 3 else None
F0, F1 = (int(args[0]), int(args[1])) if args and args[0] != '--frames' else (0, 903)
if FRAMES: F0, F1 = min(FRAMES), max(FRAMES)
W, H, SW, SH, K = 1080, 1920, 1620, 2880, 1.5
CUT1, CUT2, CUT3, LAST = 266, 425, 579, 716
CUT4, END = 717, 903          # CTA clip 717–885, hold 886–903

def eo(x): x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def kf(f, keys, ease=eo):
    if f <= keys[0][0]: return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1: return v0 + (v1 - v0) * ease((f - f0) / (f1 - f0))
    return keys[-1][1]
lin = lambda x: min(max(x, 0.0), 1.0)

# ---------- digital camera (scale about frame centre + vertical offset) ----------
def zoom(f):
    if f < CUT1: return 1.0, 0.0
    if f < CUT2:   # Style C flash-1 settle: 145 % -> 118 (+13) -> 106 (+23) -> 100 (+33), ease-out; then a push-in
        if f <= CUT1 + 33:
            z = kf(f, [(CUT1, 1.45), (CUT1 + 13, 1.18), (CUT1 + 23, 1.06), (CUT1 + 33, 1.0)])
            oy = kf(f, [(CUT1, -60), (CUT1 + 33, 0)])
            return z, oy
        return kf(f, [(330, 1.0), (380, 1.08), (400, 1.06)]), 0.0
    if f < CUT3:   # slow linear push ~6.5 % across the close-up section
        return 1.0 + 0.065 * lin((f - CUT2) / (CUT3 - 1 - CUT2)), 0.0
    # final section: gentle push, then ~7.5 % linear zoom-out over the last 1.8 s
    if f >= CUT4:   # CTA: short settle into the cut (125 -> 108 -> 102 -> 100 %), then a slow push through the hold
        if f <= CUT4 + 24: return kf(f, [(CUT4, 1.25), (CUT4 + 8, 1.08), (CUT4 + 16, 1.02), (CUT4 + 24, 1.0)]), 0.0
        return 1.0 + 0.06 * lin((f - CUT4 - 24) / (END - CUT4 - 24)), 0.0
    if f < 662: return 1.06 + 0.015 * lin((f - CUT3) / (661 - CUT3)), 0.0
    return 1.075 - 0.075 * lin((f - 662) / (LAST - 662)), 0.0

def A_of(f):   # plate-1080 coords -> output coords
    z, oy = zoom(f)
    return np.array([[z, 0, 540 * (1 - z)], [0, z, 960 * (1 - z) + oy], [0, 0, 1]], np.float64)

# ---------- grade (clean: gentle S-curve, highlight roll-off, +8 % saturation, slight warmth, light vignette) ----------
xs = np.array([0, .05, .2, .5, .78, .93, 1.0]); ys = np.array([0, .03, .175, .5, .8, .915, .965])
try:
    from scipy.interpolate import PchipInterpolator
    curve = PchipInterpolator(xs, ys)(np.linspace(0, 1, 256))
except Exception:
    curve = np.interp(np.linspace(0, 1, 256), xs, ys)
LUT = np.clip(curve * 255, 0, 255).astype(np.uint8)
LUT_R = np.clip(curve * 255 * 1.018, 0, 255).astype(np.uint8)
LUT_B = np.clip(curve * 255 * 0.975, 0, 255).astype(np.uint8)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.10 * np.clip(((xx - 540) / 620) ** 2 + ((yy - 960) / 1100) ** 2 - 0.35, 0, 1))[..., None].astype(np.float32)
# indoor shots (after CUT1): darker, contrastier, warmer, richer -- closer to the reference indoor look
xs2 = np.array([0, .06, .2, .5, .78, .93, 1.0]); ys2 = np.array([0, .012, .125, .41, .72, .885, .955])
try: curve2 = PchipInterpolator(xs2, ys2)(np.linspace(0, 1, 256))
except Exception: curve2 = np.interp(np.linspace(0, 1, 256), xs2, ys2)
LUT2 = np.clip(curve2 * 255, 0, 255).astype(np.uint8)
LUT2_R = np.clip(curve2 * 255 * 1.045, 0, 255).astype(np.uint8)
LUT2_B = np.clip(curve2 * 255 * 0.93, 0, 255).astype(np.uint8)
VIG2 = (1 - 0.16 * np.clip(((xx - 540) / 620) ** 2 + ((yy - 960) / 1100) ** 2 - 0.30, 0, 1))[..., None].astype(np.float32)
def grade(img, indoor=False):
    lb, lg, lr, sat, vig = (LUT2_B, LUT2, LUT2_R, 1.30, VIG2) if indoor else (LUT_B, LUT, LUT_R, 1.08, VIG)
    b, g, r = cv2.split(img)
    out = cv2.merge([cv2.LUT(b, lb), cv2.LUT(g, lg), cv2.LUT(r, lr)]).astype(np.float32)
    luma = out @ np.array([0.114, 0.587, 0.299], np.float32)
    out = luma[..., None] + (out - luma[..., None]) * sat
    return np.clip(out * vig, 0, 255)

# ---------- layers ----------
def load_rgba(layer, f):
    p = f'{OV}/{layer}/{f:04d}.png'
    if not os.path.exists(p): return None
    o = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32)
    return o
def over(base, rgb, a):   # straight-alpha over
    return base * (1 - a) + rgb * a

TR = json.load(open(TRACK))
def track_M(f):
    for k in ('s1', 's4'):
        T = TR.get(k, {}).get('T', {})
        if str(f) in T: return np.vstack([np.array(T[str(f)], np.float64), [0, 0, 1]])
    return None

_mcache = {}
def matte(f, plate1080):
    p = f'{MD}/{f:04d}.png'
    if not os.path.exists(p): return None
    m = cv2.imread(p, 0).astype(np.float32) / 255
    # edge refinement: guided filter with the frame as guide, then a 1 px choke so no background ring cuts the text
    guide = cv2.cvtColor(plate1080.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    try:
        m = cv2.ximgproc.guidedFilter(guide, m, 6, 1e-3)
    except Exception:
        m = cv2.GaussianBlur(m, (0, 0), 1.2)
    m = np.clip((m - 0.5) * 1.6 + 0.5, 0, 1)
    m = cv2.erode(m, np.ones((3, 3), np.uint8))
    return cv2.GaussianBlur(m, (0, 0), 0.8)

LENS = json.load(open(f'{OV}/lens.json')) if os.path.exists(f'{OV}/lens.json') else {}

# ---------- flashes (light leak + exposure), cut frame = 0 ----------
FLASH = {
    CUT1: dict(src=(1250, 760), keys={-2: (0.6, 0.6), -1: (1.0, 4.0), 0: (0.85, 0.9), 1: (0.7, 0.4), 2: (0.35, 0.1), 3: (0.0, 0.0)}),
    CUT2: dict(src=(-150, 250), keys={-2: (0.45, 0.4), -1: (1.0, 3.5), 0: (0.8, 0.8), 1: (0.55, 0.3), 2: (0.3, 0.1), 3: (0.1, 0.0), 4: (0.0, 0.0)}),
    CUT3: dict(src=(1250, 500), keys={-2: (0.5, 0.5), -1: (1.0, 3.5), 0: (0.45, 0.3), 1: (0.0, 0.0)}),
    CUT4: dict(src=(-150, 400), keys={-2: (0.5, 0.5), -1: (1.0, 3.8), 0: (0.7, 0.6), 1: (0.35, 0.15), 2: (0.0, 0.0)}),
    # flash pops on the spoken word «سینک» (f62 «سینکتو», f122, f863), timed to the word start, softer than the cut flashes
    62: dict(src=(1250, 760), keys={-1: (0.35, 0.4), 0: (0.75, 1.4), 1: (0.4, 0.5), 2: (0.15, 0.1), 3: (0.0, 0.0)}),
    122: dict(src=(-150, 300), keys={-1: (0.35, 0.4), 0: (0.75, 1.4), 1: (0.4, 0.5), 2: (0.15, 0.1), 3: (0.0, 0.0)}),
    863: dict(src=(540, -250), keys={-1: (0.35, 0.4), 0: (0.75, 1.4), 1: (0.4, 0.5), 2: (0.15, 0.1), 3: (0.0, 0.0)}),
}
LEAK = {}
for c, d in FLASH.items():
    sx, sy = d['src']
    r = np.sqrt((xx - sx) ** 2 + (yy - sy) ** 2)
    shape = np.clip(1.25 - r / 1500, 0, 1) ** 1.4
    col = np.array([215, 238, 255], np.float32)          # warm white (BGR)
    LEAK[c] = (shape[..., None] * col).astype(np.float32)
def flash(img, f):
    for c, d in FLASH.items():
        rel = f - c
        if rel in d['keys']:
            leak, ev = d['keys'][rel]
            if ev > 0: img = 255 * (1 - np.exp(-(img / 255) * (2 ** ev) * 1.2)) / (1 - np.exp(-1.2))   # soft-clipped exposure lift
            if leak > 0:
                L = np.clip(LEAK[c] * leak + 255 * max(0, leak - 0.9) / 0.1 * 0.9, 0, 255)
                img = 255 - (255 - img) * (255 - L) / 255                                            # screen blend
            return np.clip(img, 0, 255)
    return img

# ---------- main loop ----------
CTA = os.environ.get('CTA')
if CTA:
    fc = (f'[0:v]fps=30,scale={SW}:{SH}:flags=lanczos,setsar=1,trim=end_frame={CUT4},setpts=PTS-STARTPTS[a];'
          f'[1:v]fps=30,scale={SW}:{SH}:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop={END - 885},setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]')
    cmd = ['ffmpeg', '-v', 'error', '-i', RAW, '-i', CTA, '-filter_complex', fc, '-map', '[v]', '-frames:v', str(F1 + 1),
           '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
else:
    cmd = ['ffmpeg', '-v', 'error', '-i', RAW, '-vf', f'fps=30,scale={SW}:{SH}:flags=lanczos', '-frames:v', str(F1 + 1),
           '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
src = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=SW * SH * 3 * 2)
enc = None
if not FRAMES:
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                            '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
                            '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                            '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for f in range(0, F1 + 1):          # decode from frame 0 so frame numbers are exact (trim after fps is unreliable)
    buf = src.stdout.read(SW * SH * 3)
    if len(buf) < SW * SH * 3: print('short read at', f); break
    if f < F0 or (FRAMES and f not in FRAMES): continue
    s = np.frombuffer(buf, np.uint8).reshape(SH, SW, 3)
    A = A_of(f); z = A[0, 0]
    # plate: pre-filter for the downscale, then one affine warp (source 1620 px -> output)
    sig = 0.42 * np.sqrt(max((K / z) ** 2 - 1, 0))
    sb = cv2.GaussianBlur(s, (0, 0), sig) if sig > 0.15 else s
    Ms = (A @ np.diag([1 / K, 1 / K, 1]))[:2]
    plate = cv2.warpAffine(sb, Ms, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    img = grade(plate, indoor=f >= CUT1)
    graded_plate = img.copy()
    # tracked text behind the subject
    bh = load_rgba('behind', f); Mt = track_M(f)
    if bh is not None and Mt is not None:
        Mb = (A @ Mt)[:2]
        bw = cv2.warpAffine(bh, Mb, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        a = bw[..., 3:] / 255
        plate1080 = cv2.resize(s, (W, H), interpolation=cv2.INTER_AREA)
        m = matte(f, plate1080)
        if m is not None:
            mz = cv2.warpAffine(m, A[:2], (W, H), flags=cv2.INTER_LINEAR)
            a = a * (1 - mz[..., None])
        img = over(img, bw[..., :3], a)
    # text that lives inside the plate pre-comp (moves with the digital zoom)
    pl = load_rgba('plate', f)
    if pl is not None:
        pw = cv2.warpAffine(pl, A[:2], (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        img = over(img, pw[..., :3], pw[..., 3:] / 255)
    # magnifier: 2.3x of the graded plate inside the ring
    L = LENS.get(str(f))
    if L:
        k = 2.3; cx, cy, r, la = L['cx'], L['cy'], L['r'], L['a']
        Mm = np.array([[k, 0, cx * (1 - k)], [0, k, cy * (1 - k)]], np.float64)
        mag = cv2.warpAffine(graded_plate, Mm, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        mag = np.clip((mag - 128) * 1.12 + 128 + 6, 0, 255)            # a touch of local contrast so the emboss reads
        circ = np.clip(r - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) + 0.5, 0, 1)[..., None] * la
        img = over(img, mag, circ)
    fr = load_rgba('front', f)
    if fr is not None: img = over(img, fr[..., :3], fr[..., 3:] / 255)
    img = flash(img, f)
    out = np.clip(img + 0.5, 0, 255).astype(np.uint8)
    if FRAMES:
        cv2.imwrite(f'{JPG}/{f:04d}.jpg', out, [cv2.IMWRITE_JPEG_QUALITY, 92])
    else:
        enc.stdin.write(out.tobytes())
    if f % 60 == 0: print('frame', f, flush=True)
src.stdout.close(); src.wait()
if enc: enc.stdin.close(); enc.wait()
