"""Compositor for the Raviral reel (neon-glow style, refs 22-25).
Base footage is never colour-graded: only geometric zooms, blur, cards and overlays.
usage: python3 composite.py preview t1 t2 ...   -> prev_comp/*.jpg
       python3 composite.py render out.mp4      -> full render (needs ov/ overlay frames)
"""
import sys, os, subprocess, numpy as np, cv2, math

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, '..', 'raw')
SRC = os.path.join(RAW, 'raw.mp4')
MASK = os.path.join(ROOT, '..', 'mask')
import json
SPAL = json.load(open(os.path.join(ROOT,'studio_pal.json'))) if os.path.exists(os.path.join(ROOT,'studio_pal.json')) else {'bg':'#0B1450','a':'#FF8A94','b':'#FFB547','c':'#78ACFC','ink':'#0B1450','txt':'#FFF4E6'}
def hexbgr(h):
    n=int(h[1:],16); return np.array([n&255,(n>>8)&255,n>>16],np.float32)

W, H, FPS = 1080, 1920, 30
NFR = 1584

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def e_out(p): return 1 - (1 - p) ** 3
def e_io(p): return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2
def e_expo(p): return 1.0 if p >= 1 else 1 - 2 ** (-10 * p)
def lerp(a, b, p): return a + (b - a) * p

# ---- shots (frame index where a shot starts) ----
CUTS = [0, 135, 273, 896, 1053, 1148, 1305, 1440, NFR]
SHOT = ['pink', 'teal', 'studio', 'sofa', 'team', 'chair', 'purple', 'blue']
FACE = {'pink': (530, 560), 'teal': (530, 555), 'sofa': (640, 450), 'chair': (560, 505),
        'purple': (500, 790), 'blue': (480, 630)}

def shot_of(i):
    for k in range(len(SHOT)):
        if CUTS[k] <= i < CUTS[k + 1]: return k
    return len(SHOT) - 1

# zoom keyframes per shot: list of (t, scale); smooth (ease in-out) between them
ZK = {
    'pink':   [(0, 1.0), (1.9, 1.035), (2.0, 1.035), (2.4, 1.10), (4.5, 1.12)],
    'teal':   [(4.5, 1.0), (7.1, 1.035), (7.15, 1.035), (7.6, 1.12), (9.1, 1.14)],
    'sofa':   [(29.87, 1.10), (30.6, 1.0), (32.0, 1.01), (32.5, 1.10), (35.1, 1.12)],
    'chair':  [(38.27, 1.0), (40.1, 1.03), (40.55, 1.12), (43.5, 1.14)],
    'purple': [(43.5, 1.12), (44.3, 1.0), (46.35, 1.02), (46.8, 1.10), (48.0, 1.12)],
    'blue':   [(48.0, 1.0), (50.0, 1.02), (50.6, 1.08), (52.9, 1.10)],
}
def zoom_at(name, t):
    k = ZK[name]
    if t <= k[0][0]: return k[0][1]
    for (t0, s0), (t1, s1) in zip(k, k[1:]):
        if t0 <= t <= t1:
            p = (t - t0) / (t1 - t0) if t1 > t0 else 1
            # long holds = gentle linear drift, short moves = eased
            return lerp(s0, s1, e_io(p) if (t1 - t0) < 1.2 else p)
    return k[-1][1]

def zoom_img(img, s, anchor):
    if abs(s - 1) < 1e-4: return img
    ax, ay = anchor
    # keep anchor fixed, clamp so the frame stays covered
    tx = ax - s * ax; ty = ay - s * ay
    tx = min(0, max(W - s * W, tx)); ty = min(0, max(H - s * H, ty))
    M = np.float32([[s, 0, tx], [0, s, ty]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def zoom_blur(img, k, anchor, n=8):
    """radial zoom blur: average of n progressively scaled copies (k = extra scale)"""
    if k < 0.004: return img
    acc = np.zeros(img.shape, np.float32)
    for j in range(n):
        acc += zoom_img(img, 1 + k * j / (n - 1), anchor).astype(np.float32)
    return (acc / n).astype(np.uint8)

def gblur(img, sigma):
    if sigma < 0.5: return img
    # blur on a downscaled copy for speed when sigma is large
    f = 4 if sigma > 8 else 1
    small = cv2.resize(img, (W // f, H // f), interpolation=cv2.INTER_AREA) if f > 1 else img
    small = cv2.GaussianBlur(small, (0, 0), sigma / f)
    return cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR) if f > 1 else small

# ---- rounded card helpers ----
def rr_mask(w, h, r):
    m = np.zeros((h, w), np.uint8)
    cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
    for cx, cy in [(r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)]:
        cv2.circle(m, (cx, cy), r, 255, -1, lineType=cv2.LINE_AA)
    return m

SHADOW_K = 0.6
def paste_card(dst, card, cx, cy, scale=1.0, angle=0.0, alpha=1.0, blur=0.0, radius=34, border=True):
    """card (h,w,3) placed centred at cx,cy with rotation/scale, rounded corners, border, shadow."""
    h, w = card.shape[:2]
    pad = 80
    big = np.zeros((h + 2 * pad, w + 2 * pad, 3), np.uint8); big[pad:pad + h, pad:pad + w] = card
    m = np.zeros((h + 2 * pad, w + 2 * pad), np.uint8); m[pad:pad + h, pad:pad + w] = rr_mask(w, h, radius)
    if border:
        bm = np.zeros_like(m); cv2.rectangle(bm, (pad, pad), (pad + w - 1, pad + h - 1), 255, 3)
        bm = cv2.bitwise_and(bm, cv2.erode(m, None) ^ 0) if False else None
    M = cv2.getRotationMatrix2D(((w + 2 * pad) / 2, (h + 2 * pad) / 2), -angle, scale)
    M[0, 2] += cx - (w + 2 * pad) / 2; M[1, 2] += cy - (h + 2 * pad) / 2
    rc = cv2.warpAffine(big, M, (W, H), flags=cv2.INTER_LINEAR)
    rm = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32) / 255
    # shadow
    sh = cv2.GaussianBlur(cv2.warpAffine(m, M, (W, H)), (0, 0), 28).astype(np.float32) / 255
    sh = np.roll(sh, 18, axis=0)
    out = dst.astype(np.float32) * (1 - SHADOW_K * alpha * sh[..., None])
    if blur > 0.5:
        rc = cv2.GaussianBlur(rc, (0, 0), blur); rm = cv2.GaussianBlur(rm, (0, 0), blur)
    a = (rm * alpha)[..., None]
    out = out * (1 - a) + rc.astype(np.float32) * a
    # thin light border: edge of mask
    edge = cv2.morphologyEx((rm > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)
    if blur > 0.5: edge = cv2.GaussianBlur(edge, (0, 0), blur)
    out = out + (255 - out) * (edge * 0.35 * alpha)[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)

# ---- B-roll card sections ----
BROLL = {'studio': dict(rows=(656, 1263), t0=9.10, t1=9.10 + 188 / 30), 'team': dict(rows=(645, 1255), t0=35.10, t1=38.27)}
CARD = dict(x=40, y=300, w=1000, h=563)

def _white_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - 540) / 900) ** 2 + ((yy - 1250) / 1300) ** 2)
    c0, c1 = hexbgr(SPAL.get('bg2', '#FFFFFF')), hexbgr(SPAL['bg'])
    f = np.clip(d, 0, 1)[..., None]
    return (c0 * (1 - f) + c1 * f).astype(np.uint8)
WHITE_BG = None

def broll_frame(src, name, t):
    global WHITE_BG
    if WHITE_BG is None: WHITE_BG = _white_bg()
    b = BROLL[name]; r0, r1 = b['rows']
    crop = src[r0:r1]  # horizontal footage
    # background: clean off-white radial glow, palette of the user's reference photo
    bg = WHITE_BG.copy()
    # card content: slow push-in over the whole section
    p = clamp((t - b['t0']) / (b['t1'] - b['t0']))
    s = 1.0 + 0.07 * p
    ch, cw = crop.shape[:2]
    zw, zh = int(cw / s), int(ch / s); zx, zy = (cw - zw) // 2, (ch - zh) // 2
    card = cv2.resize(crop[zy:zy + zh, zx:zx + zw], (CARD['w'], CARD['h']), interpolation=cv2.INTER_AREA)
    # entry / exit motion
    ein = e_expo(clamp((t - b['t0']) / 0.5)); eex = e_io(clamp((t - (b['t1'] - 0.27)) / 0.27))
    scale = lerp(1.14, 1.0, ein) * lerp(1.0, 1.10, eex)
    blur = (1 - ein) * 16 + eex * 16
    alpha = clamp(ein * 1.6) * (1 - eex * 0.6)
    cx, cy = CARD['x'] + CARD['w'] / 2, CARD['y'] + CARD['h'] / 2
    global SHADOW_K
    SHADOW_K = 0.5
    out = paste_card(bg, card, cx, cy, scale, 0, alpha, blur, radius=36)
    SHADOW_K = 0.6
    return out

# ---- viral showcase (third customer) ----
VIRAL = [  # (file, src start, card centre, size w, angle, appear t)
    ('viral2.mp4', 4.9, (262, 1035), 330, -8.0, 41.22),
    ('viral3.mp4', 0.3, (818, 1035), 330, 8.0, 41.32),
    ('viral2.mp4', 37.4, (540, 1005), 400, 0.0, 41.44),
]
SHOW0, SHOW1 = 41.15, 43.5
_vcache = {}
def viral_frame(k, t):
    f, s0, c, w, ang, ta = VIRAL[k]
    h = int(w * 16 / 9)
    if k not in _vcache:
        dur = SHOW1 - ta + 0.2
        cmd = ['ffmpeg', '-v', 'error', '-ss', str(s0), '-t', f'{dur:.2f}', '-i', os.path.join(RAW, f),
               '-vf', f'fps=30,scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
        data = subprocess.run(cmd, capture_output=True).stdout
        _vcache[k] = np.frombuffer(data, np.uint8).reshape(-1, h, w, 3)
    arr = _vcache[k]
    i = int(clamp((t - ta) * 30, 0, len(arr) - 1))
    return arr[i]

def showcase(base, t):
    pb = e_io(clamp((t - SHOW0) / 0.45))
    if pb <= 0: return base
    img = gblur(base, 22 * pb)
    img = (img.astype(np.float32) * lerp(1, 0.45, pb)).astype(np.uint8)
    ex = e_io(clamp((t - 43.22) / 0.26))
    for k in range(3):
        f, s0, c, w, ang, ta = VIRAL[k]
        p = clamp((t - ta) / 0.55)
        if p <= 0: continue
        e = e_expo(p)
        fr = viral_frame(k, t)
        cx = c[0]; cy = c[1] + (1 - e) * 260 - ex * 60
        img = paste_card(img, fr, cx, cy, lerp(0.85, 1, e) * lerp(1, 0.9, ex), ang * e, clamp(p * 2) * (1 - ex), (1 - e) * 14 + ex * 14, radius=30)
    return img

# ---- police light wash (intro) ----
def police(img, t):
    a = clamp((t - 0.25) / 0.3) * (1 - clamp((t - 1.85) / 0.35))
    if a <= 0: return img
    ph = (math.sin(t * 2 * math.pi * 3.2) + 1) / 2
    yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
    def glow(cx, cy, r): return np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))
    gl = glow(0, 300, 520); gr = glow(W, 300, 520)
    red = np.array([58, 43, 255], np.float32); blue = np.array([255, 123, 47], np.float32)
    L = (gl[..., None] * red * ph + gr[..., None] * blue * (1 - ph)) * 0.95 * a
    L = cv2.resize(L, (W, H), interpolation=cv2.INTER_LINEAR)
    f = img.astype(np.float32) / 255; l = L / 255
    out = 1 - (1 - f) * (1 - l)  # screen blend (light added, not a grade)
    return (out * 255).astype(np.uint8)

# ---- transitions at talking-head cuts ----
TRANS = [135, 273, 896, 1053, 1148, 1305, 1440]

def talking(src, i, t):
    k = shot_of(i); name = SHOT[k]
    face = FACE[name]
    s = zoom_at(name, t)
    img = zoom_img(src, s, face)
    # zoom blur around cuts (outgoing 4 frames, incoming 4 frames)
    for c in TRANS:
        d = i - c
        if -4 <= d < 0: img = zoom_blur(img, 0.10 * ((d + 5) / 4) ** 2, face)
        elif 0 <= d < 4: img = zoom_blur(img, 0.10 * ((4 - d) / 4) ** 2, face)
    return img

def load_mask(i, t):
    p = os.path.join(MASK, f'{i:05d}.png')
    if not os.path.exists(p): return None
    m = cv2.resize(cv2.imread(p, 0), (W, H), interpolation=cv2.INTER_LINEAR)
    name = SHOT[shot_of(i)]
    m = zoom_img(m, zoom_at(name, t), FACE[name])
    return cv2.GaussianBlur(m, (0, 0), 1.5).astype(np.float32) / 255

def over(img, ov, keep=None):
    a = ov[..., 3:4].astype(np.float32) / 255
    if keep is not None: a = a * (1 - keep[..., None])
    return (img.astype(np.float32) * (1 - a) + ov[..., :3].astype(np.float32) * a).astype(np.uint8)

def compose2(src, i, front, back):
    t = i / FPS
    name = SHOT[shot_of(i)]
    img = compose(src, i, None)
    if back is not None:
        keep = None
        if name not in BROLL:
            keep = load_mask(i, t)
            if keep is not None and name == 'chair':
                keep = keep * (1 - e_io(clamp((t - SHOW0) / 0.45)))
        img = over(img, back, keep)
    if front is not None: img = over(img, front)
    return img

def compose(src, i, ov=None):
    t = i / FPS
    name = SHOT[shot_of(i)]
    if name in BROLL:
        img = broll_frame(src, name, t)
        # zoom blur into the incoming card's first frames is handled by the card entry
    else:
        img = talking(src, i, t)
        if name == 'pink': img = police(img, t)
        if name == 'chair': img = showcase(img, t)
    if ov is not None:
        a = ov[..., 3:4].astype(np.float32) / 255
        img = (img.astype(np.float32) * (1 - a) + ov[..., :3].astype(np.float32) * a).astype(np.uint8)
    return img

def read_frames(start=0):
    cmd = ['ffmpeg', '-v', 'error', '-i', SRC, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=W * H * 3 * 4)
    i = 0
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield i, np.frombuffer(b, np.uint8).reshape(H, W, 3)
        i += 1

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'preview':
        ts = [float(x) for x in sys.argv[2:]]
        os.makedirs(os.path.join(ROOT, 'prev_comp'), exist_ok=True)
        want = {int(round(t * FPS)): t for t in ts}
        for i, f in read_frames():
            if i in want:
                t = want[i]
                rd = lambda L: cv2.imread(os.path.join(ROOT, 'prev2', f'{L}_t{t:.2f}.png'), cv2.IMREAD_UNCHANGED)
                cv2.imwrite(os.path.join(ROOT, 'prev_comp', f't{t:05.2f}.jpg'), compose2(f, i, rd('f'), rd('b')), [cv2.IMWRITE_JPEG_QUALITY, 88])
            if i > max(want): break
    elif mode == 'render':
        out = sys.argv[2]
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30',
                                '-i', '-', '-i', SRC, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
                                '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                                '-c:a', 'copy', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
        D = sys.argv[3] if len(sys.argv) > 3 else 'ov2'
        for i, f in read_frames():
            fr = cv2.imread(os.path.join(ROOT, D, f'f_{i:05d}.png'), cv2.IMREAD_UNCHANGED)
            bk = cv2.imread(os.path.join(ROOT, D, f'b_{i:05d}.png'), cv2.IMREAD_UNCHANGED)
            enc.stdin.write(compose2(f, i, fr, bk).tobytes())
            if i % 100 == 0: print('frame', i, flush=True)
        enc.stdin.close(); enc.wait()


# ===================== v3: compressed studio tour =====================
CLIP_START = [285, 429, 597, 675, 804]       # source frames: podcast, classic, minimal, warm, table rooms
CLIP_LEN = [38, 37, 38, 37, 38]              # 188 output frames = 6.27 s
XF = 6                                        # crossfade frames between rooms
ST0, ST_N, POST_OFF = 273, 188, 896 - (273 + 188)   # post-studio output frame o -> source o + 435
NOUT = 273 + ST_N + (NFR - 896)

def out_time(o):
    """logical time used by the overlay for output frame o"""
    return o / FPS if o < ST0 + ST_N else (o + POST_OFF) / FPS

def studio_src(k):
    """output studio frame k -> list of (source frame, weight)"""
    ks = np.cumsum([0] + CLIP_LEN)
    j = int(np.searchsorted(ks, k, side='right') - 1); j = min(j, 4)
    a = CLIP_START[j] + (k - ks[j])
    if j < 4 and k >= ks[j + 1] - XF:
        w = e_io((k - (ks[j + 1] - XF) + 1) / (XF + 1))
        b = CLIP_START[j + 1] + (k - ks[j + 1])
        return [(a, 1 - w), (b, w)]
    return [(a, 1.0)]

def needed_studio():
    s = set()
    for k in range(ST_N):
        for f, _ in studio_src(k): s.add(f)
    return s

def render3(out):
    need = needed_studio(); buf = {}
    vtmp = out + '.v.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', vtmp], stdin=subprocess.PIPE)
    def ovl(o):
        rd = lambda L: cv2.imread(os.path.join(ROOT, 'ov3', f'{L}_{o:05d}.png'), cv2.IMREAD_UNCHANGED)
        return rd('f'), rd('b')
    o = 0
    for i, f in read_frames():
        if i < ST0:
            fr, bk = ovl(o); enc.stdin.write(compose2(f, i, fr, bk).tobytes()); o += 1
        elif i < 896:
            if i in need: buf[i] = f.copy()
        else:
            if i == 896:
                for k in range(ST_N):
                    srcs = studio_src(k)
                    img = sum(buf[a].astype(np.float32) * w for a, w in srcs).astype(np.uint8)
                    t = (ST0 + k) / FPS
                    base = broll_frame(img, 'studio', t)
                    fr, bk = ovl(o)
                    if bk is not None: base = over(base, bk)
                    if fr is not None: base = over(base, fr)
                    enc.stdin.write(base.tobytes()); o += 1
                buf.clear()
            fr, bk = ovl(o); enc.stdin.write(compose2(f, i, fr, bk).tobytes()); o += 1
        if o % 100 == 0: print('out frame', o, flush=True)
    enc.stdin.close(); enc.wait()
    # audio: same cut (studio part = first 6.27 s of the studio b-roll), 10 ms fades at the joins
    a1, a2, a3 = ST0 / FPS, (ST0 + ST_N) / FPS, 896 / FPS
    fc = (f"[1:a]atrim=0:{a1},asetpts=N/SR/TB,afade=t=out:st={a1-0.01}:d=0.01[x];"
          f"[1:a]atrim={a1}:{a1 + ST_N/FPS},asetpts=N/SR/TB,afade=t=in:d=0.01,afade=t=out:st={ST_N/FPS-0.01}:d=0.01[y];"
          f"[1:a]atrim={a3},asetpts=N/SR/TB,afade=t=in:d=0.01[z];[x][y][z]concat=n=3:v=0:a=1[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vtmp, '-i', SRC, '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', out], check=True)
    os.remove(vtmp)

if __name__ == '__main__' and sys.argv[1] == 'render3':
    render3(sys.argv[2])
