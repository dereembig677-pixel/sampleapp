# Dehnaad reel compositor. usage: composite.py <gfx dir> <out dir> <f0> <f1>
# Layers per frame: A-roll (zoomed + graded) or motion-graphics page with the speaker cut out on it,
# then 'back' graphics behind the speaker (matte), the speaker, then 'front' graphics; transitions on top.
import sys, os, json, cv2, numpy as np
# colour grade removed at the user's request (grade.py kept for reference)
G, O, F0, F1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
os.makedirs(O, exist_ok=True)
CFG = json.load(open('shots.json')); SHOTS = CFG['shots']; PC = CFG['page_cutout']
FPS, W, H, DUR = 30, 1080, 1920, CFG['duration']
clamp = lambda x, a=0, b=1: max(a, min(b, x)); lin = lambda t, a, b: clamp((t - a) / (b - a))
sIO = lambda p: p * p * (3 - 2 * p)
expoOut = lambda p: 1 if p >= 1 else 1 - 2 ** (-10 * p)
expoIn = lambda p: 0 if p <= 0 else 2 ** (10 * p - 10)
expoInOut = lambda p: 0 if p <= 0 else 1 if p >= 1 else (2 ** (20 * p - 10) / 2 if p < 0.5 else (2 - 2 ** (-20 * p + 10)) / 2)

cap = cv2.VideoCapture('clean.mp4')   # raw.mp4 lightly denoised + debanded (see README step in quality notes); NRAW = int(cap.get(7)); _cache = {}
def raw(n):
    n = int(clamp(n, 0, NRAW - 1))
    if n not in _cache:
        if len(_cache) > 6: _cache.pop(next(iter(_cache)))
        cap.set(cv2.CAP_PROP_POS_FRAMES, n); ok, f = cap.read(); _cache[n] = f
    return _cache[n]
def mask(n):
    for k in (n, n - 1, n + 1, n - 2, n + 2):
        p = f'mask/{int(clamp(k, 0, NRAW - 1)):05d}.png'
        if os.path.exists(p): return cv2.resize(cv2.imread(p, 0), (W, H), interpolation=cv2.INTER_CUBIC)
    raise FileNotFoundError(n)
def affine(img, z, c, to=None, interp=cv2.INTER_LANCZOS4, border=cv2.BORDER_REFLECT):
    to = to or c
    M = np.float32([[z, 0, to[0] - c[0] * z], [0, z, to[1] - c[1] * z]])
    return cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=border)
def shot(t):
    for s in SHOTS:
        if s[0] <= t < s[1]: return s
    return SHOTS[-1]
def zoom(s, t): return s[2] + (s[3] - s[2]) * sIO(lin(t, s[0], min(s[1], s[0] + 3.0))), (s[4], s[5])
def zoomblur(img, amt, c=(540, 960), n=7):
    if amt < 0.004: return img
    acc = np.zeros(img.shape, np.float32)
    for i in range(n): acc += affine(img, 1 + amt * i / (n - 1), c).astype(np.float32)
    return acc / n
def lay(path):
    if not os.path.exists(path): return None
    g = cv2.imread(path, cv2.IMREAD_UNCHANGED).astype(np.float32); return g[..., :3], g[..., 3:4] / 255
def over(base, l):
    if l is None: return base
    rgb, a = l; return base * (1 - a) + rgb * a
def soft(m): return cv2.GaussianBlur(np.clip((m.astype(np.float32) / 255 - 0.35) / 0.4, 0, 1), (0, 0), 1.5)[..., None]

def sharpen(img, amount=0.7, sigma=1.1, thr=1.5):
    """detail-only unsharp mask on the footage (graphics are drawn on top afterwards, so they stay clean)"""
    d = img - cv2.GaussianBlur(img, (0, 0), sigma)
    return np.clip(img + amount * d * (np.abs(d) > thr), 0, 255)

def aroll(n, t, s, z=None, c=None, src=None):
    """reframed speaker shot (ungraded) with back/front graphics of frame n"""
    zz, cc = zoom(s, t)
    z = z or zz; c = c or cc; src = n if src is None else src
    fr = sharpen(affine(raw(src), z, c).astype(np.float32))  # no colour grade (user request)
    back = lay(f'{G}/back/{n:05d}.png')
    if back is not None:
        m = soft(affine(mask(src), z, c, interp=cv2.INTER_LINEAR))
        fr = over(fr, back) * (1 - m) + fr * m
    return over(fr, lay(f'{G}/front/{n:05d}.png'))
PLATE = cv2.imread('plate.png').astype(np.float32)          # her own room with the speaker removed (plate.py)
def Mz(z, c, to=None):
    to = to or c; return np.float32([[z, 0, to[0] - c[0] * z], [0, z, to[1] - c[1] * z]])
def warp(img, M, interp=cv2.INTER_LANCZOS4, border=cv2.BORDER_CONSTANT):
    return cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=border)
M_PAGE = Mz(PC['scale'], PC['anchor'], PC['to'])
def plate_M(t): return Mz(1.0 + 0.035 * sIO(lin(t, 9.92, 29.75)), (540, 760))   # slow push on the room
def pagecomp(n, t, Ms=None, Mb=None):
    """motion-graphics section on her own room: speaker cut out small (lip-sync kept) + front graphics"""
    Ms = M_PAGE if Ms is None else Ms; Mb = plate_M(t) if Mb is None else Mb
    base = warp(PLATE, Mb, border=cv2.BORDER_REFLECT)
    sub = sharpen(warp(raw(n).astype(np.float32), Ms))
    m = soft(warp(mask(n), Ms, interp=cv2.INTER_LINEAR))
    d = sIO(lin(t, 19.26, 19.5)); rim = cv2.GaussianBlur(m[..., 0], (0, 0), 12)[..., None]
    col = np.array([235, 235, 235], np.float32) * (1 - d) + np.array([105, 236, 3], np.float32) * d
    a = clamp(1 - (Ms[0, 0] - M_PAGE[0, 0]) / 0.4)          # rim only once she is small
    base = base + rim * (1 - m) * col * 0.22 * a
    fr = base * (1 - m) + sub * m
    return over(fr, lay(f'{G}/front/{n:05d}.png'))

def flash(fr):
    inv = 255 - fr; l = inv.mean(2, keepdims=True); inv = l + (inv - l) * 0.25
    return np.clip(inv * np.array([1.06, 1.02, 0.86]) + np.array([26, 18, 0]), 0, 255)

for n in range(F0, F1):
    t = n / FPS
    if t > DUR: break
    s = shot(t); kind = s[6]
    if kind == 'page':
        i = SHOTS.index(s)
        p = expoInOut(lin(t, 9.92, 10.40))                     # in: she shrinks into the corner, room stays
        q = expoInOut(lin(t, 29.40, 29.75))                    # out: she grows back to the next shot
        if p < 1:
            prev = SHOTS[i - 1]; z, c = zoom(prev, prev[1] - 0.001); M1 = Mz(z, c)
            fr = pagecomp(n, t, M1 * (1 - p) + M_PAGE * p, M1 * (1 - p) + plate_M(t) * p)
        elif q > 0:
            nxt = SHOTS[i + 1]; z, c = zoom(nxt, nxt[0]); M2 = Mz(z, c)
            fr = pagecomp(n, t, M_PAGE * (1 - q) + M2 * q, plate_M(t) * (1 - q) + M2 * q)
        else:
            fr = pagecomp(n, t)
        if 19.30 <= t < 19.367: fr = flash(fr)                 # 2-frame negative flash on the Dehnaad turn
    elif kind == 'leak':                                       # cover the raw light leak: freeze + zoom-blur through
        mid = (s[0] + s[1]) / 2
        if t < mid:
            k = expoIn(lin(t, s[0], mid)); prev = SHOTS[SHOTS.index(s) - 1]; z, c = zoom(prev, prev[1] - 0.001)
            fr = zoomblur(aroll(n, t, prev, z=z * (1 + 0.3 * k), c=c, src=963), 0.3 * k)
        else:
            k = 1 - expoOut(lin(t, mid, s[1])); nxt = SHOTS[SHOTS.index(s) + 1]; z, c = zoom(nxt, nxt[0])
            fr = zoomblur(aroll(n, t, nxt, z=z * (1 + 0.3 * k), c=c, src=977), 0.3 * k)
    else:
        fr = aroll(n, t, s)
        if 4.566 <= t < 4.633: fr = flash(fr)
        elif 4.633 <= t < 4.70: fr = fr + (255 - fr) * 0.35 * (1 - lin(t, 4.633, 4.70))
    if t > DUR - 0.36: fr = fr * (1 - sIO(lin(t, DUR - 0.36, DUR)))   # fade to black at the end
    cv2.imwrite(f'{O}/{n:05d}.jpg', np.clip(fr, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 100, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
print('ok', F0, F1)
