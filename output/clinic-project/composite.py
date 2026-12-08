# Composite the reel: grade -> framing (zoom about a point) -> rotoscoped back layer -> graphics.
# python3 composite.py <timeline.json> <rawdir> <gfxdir> <out.mp4> [--preview n1,n2,...]
import json, subprocess, sys, os
import numpy as np, cv2

tl_path, rawdir, gfx, out = sys.argv[1:5]
preview = None
if '--preview' in sys.argv:
    preview = [int(x) for x in sys.argv[sys.argv.index('--preview') + 1].split(',')]
D = json.load(open(tl_path)); FPS = D['fps']; N = round(D['total'] * FPS); W, H = 1080, 1920

# colour grade per clip: gentle S-curve, a touch more contrast/saturation, warm the cooler clip 2,
# soft vignette. Clip 1 is already warm.
# warm "cream & mocha" look: S-curve, warm mids/highlights, slightly lifted warm blacks, richer skin.
BASE = ("curves=r='0/0.035 0.25/0.26 0.5/0.53 0.75/0.79 1/1':g='0/0.025 0.25/0.235 0.5/0.5 0.75/0.765 1/0.975'"
        ":b='0/0.03 0.25/0.21 0.5/0.455 0.75/0.72 1/0.93',"
        "eq=contrast=1.07:saturation=1.13:gamma=0.98,vignette=angle=0.38")
GRADE = {"1": "colorbalance=rh=-0.015:bh=0.01," + BASE,
         "2": "colorbalance=rm=0.03:gm=0.0:bm=-0.02:rh=0.01:bh=-0.015," + BASE}

def glow(img):
    """soft highlight bloom - gives skin and the cream wall a gentle glow"""
    f = img.astype(np.float32) / 255.0
    hi = np.clip((f - 0.62) / 0.38, 0, 1)
    b = cv2.GaussianBlur(hi, (0, 0), 18)
    return np.clip((f + 0.16 * b * (1 - f)) * 255, 0, 255).astype(np.uint8)

def framing(t):
    k = D['cam']
    if t <= k[0][0]: return k[0][1], k[0][2], k[0][3]
    for a, b in zip(k, k[1:]):
        if a[0] <= t < b[0]:
            p = (t - a[0]) / max(1e-6, b[0] - a[0]); p = p * p * (3 - 2 * p)
            return tuple(a[i] + (b[i] - a[i]) * p for i in (1, 2, 3))
    return k[-1][1], k[-1][2], k[-1][3]

def zoom(img, z, cx, cy):
    if abs(z - 1) < 1e-4: return img
    M = np.float32([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def load_rgba(p):
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if im is None: return None
    return cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA)

def over(base, rgba, mask=None):
    a = rgba[..., 3:4].astype(np.float32) / 255.0
    if mask is not None: a = a * (1 - mask[..., None])
    return (base.astype(np.float32) * (1 - a) + rgba[..., :3].astype(np.float32) * a).astype(np.uint8)

_sess = None
def person_matte(rgb):
    global _sess
    from rembg import new_session, remove
    from PIL import Image
    if _sess is None: _sess = new_session('u2net_human_seg')
    small = Image.fromarray(cv2.resize(rgb, (540, 960), interpolation=cv2.INTER_AREA))
    m = np.array(remove(small, session=_sess, only_mask=True)).astype(np.float32) / 255.0
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(np.clip((m - 0.35) / 0.4, 0, 1), (0, 0), 1.6)

def frames():
    """yield (n, rgb) for every output frame, decoding each segment with its grade."""
    n = 0
    for s in D['segs']:
        cnt = round((s['out'] - s['in']) * FPS)
        cmd = ['ffmpeg', '-v', 'error', '-ss', f"{s['in']:.3f}", '-i', os.path.join(rawdir, s['clip'] + '.mp4'),
               '-frames:v', str(cnt), '-vf', GRADE[s['clip']] + ',format=rgb24', '-f', 'rawvideo', '-']
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        for _ in range(cnt):
            buf = p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3: break
            yield n, np.frombuffer(buf, np.uint8).reshape(H, W, 3); n += 1
        p.stdout.close(); p.wait()
    last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    while n < N:                       # tail: hold the last frame, the camera keeps moving
        yield n, last; n += 1

def compose(n, rgb):
    t = n / FPS
    img = glow(rgb)
    src = load_rgba(os.path.join(gfx, 'src', f'{n:05d}.png'))
    if src is not None: img = over(img, src)
    img = zoom(img, *framing(t))
    back = load_rgba(os.path.join(gfx, 'back', f'{n:05d}.png'))
    if back is not None: img = over(img, back, person_matte(img))
    front = load_rgba(os.path.join(gfx, 'front', f'{n:05d}.png'))
    if front is not None: img = over(img, front)
    return img

if preview:
    want = set(preview)
    for n, rgb in frames():
        if n in want:
            cv2.imwrite(f"{out}_{n:05d}.jpg", cv2.cvtColor(compose(n, rgb), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
        if n > max(want): break
    sys.exit()

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
for n, rgb in frames():
    enc.stdin.write(compose(n, rgb).tobytes())
    if n % 150 == 0: print('frame', n, '/', N, flush=True)
enc.stdin.close(); enc.wait()
