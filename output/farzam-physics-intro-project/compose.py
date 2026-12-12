# usage: compose.py worker_idx n_workers  -> chunks/c{idx}.mp4  (or: compose.py test t1 t2 ... -> stills)
import cv2, numpy as np, json, sys, os, subprocess, math, random
cv2.setNumThreads(1)
TL = json.load(open("timeline.json", encoding="utf8"))
FPS = 30; OW, OH = 1080, 1920
DUR = TL["dur"]; NF = int(DUR * FPS)
CX0, CW = 731, 608                       # source crop (x) used for matte too
S = OW / CW                              # 1.7763
D = 200                                  # vertical offset of the main picture
FX, FY = 540, 780                        # zoom centre (face)
SAFE = (60, 900, 250, 1420)
YEL = np.array([10, 214, 255], np.float32)

def ease_out(x):  # expo
    x = min(max(x, 0.0), 1.0)
    return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)
def ease_in(x):
    x = min(max(x, 0.0), 1.0); return x * x * x

# ---------------------------------------------------------------- sprites + group fitting
_cache = {}
def sprite(name):
    if name not in _cache:
        im = cv2.imread(f"sprites/{name}.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 255.0
        a = im[..., 3:4]; im[..., :3] *= a       # premultiply
        _cache[name] = im
    return _cache[name]

GEOM = {}
for g in TL["groups"]:
    al = None
    for k in range(g["n"]):
        a = sprite(f'{g["id"]}_{k}')[..., 3]
        al = a if al is None else np.maximum(al, a)
    ys, xs = np.where(al > 0.02)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    h, w = al.shape
    sc = min(1.0, (SAFE[1] - SAFE[0] - 10) / (x1 - x0 + 1))
    cx = 480 if (x1 - x0) * sc > 700 else g["x"] * 0 + 480   # safe-zone centre
    # sprite centre placed at (cx, g.y); check vertical bounds of content
    top = g["y"] + (y0 - h / 2) * sc; bot = g["y"] + (y1 - h / 2) * sc
    dy = 0
    if top < SAFE[2] + 5: dy = SAFE[2] + 5 - top
    if bot + dy > SAFE[3] - 5: dy = SAFE[3] - 5 - bot
    GEOM[g["id"]] = (sc, cx, g["y"] + dy, w, h)

def draw_sprite(canvas, im, cx, cy, sc, alpha, blur, dy=0.0, pivot=None):
    """composite premultiplied RGBA `im` scaled by sc around its centre, centred at (cx,cy)."""
    if alpha <= 0.003: return
    h, w = im.shape[:2]
    px, py = pivot if pivot is not None else (w / 2, h / 2)
    # map sprite pixel (u,v) -> canvas: (u - w/2)*sc + cx, with extra scale around pivot handled by caller via sc
    M = np.float32([[sc, 0, cx - w / 2 * sc], [0, sc, cy + dy - h / 2 * sc]])
    if pivot is not None:
        pass
    x0 = int(max(0, math.floor(cx - w / 2 * sc - 40))); x1 = int(min(OW, math.ceil(cx + w / 2 * sc + 40)))
    y0 = int(max(0, math.floor(cy + dy - h / 2 * sc - 40))); y1 = int(min(OH, math.ceil(cy + dy + h / 2 * sc + 40)))
    if x1 <= x0 or y1 <= y0: return
    M[0, 2] -= x0; M[1, 2] -= y0
    layer = cv2.warpAffine(im, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    if blur > 0.4:
        k = int(blur * 2) * 2 + 1
        layer = cv2.GaussianBlur(layer, (k, k), blur)
    layer *= alpha
    reg = canvas[y0:y1, x0:x1]
    reg *= (1 - layer[..., 3:4]); reg += layer[..., :3]

def part_bbox_center(gid, k):
    a = sprite(f"{gid}_{k}")[..., 3]
    ys, xs = np.where(a > 0.02)
    return (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2

PIV = {}
def draw_group(canvas, g, t):
    if t < g["t"][0] - 0.01 or t > g["end"] + 0.3: return
    sc0, cx, cy, w, h = GEOM[g["id"]]
    # exit
    ex = (t - g["end"]) / (0.12 if g["exit"] == "fade" else 0.22)
    ea = 1 - ease_in(ex) if ex > 0 else 1.0
    eblur = 10 * ease_in(ex) if (ex > 0 and g["exit"] != "fade") else 0
    edy = -24 * ease_in(ex) if (ex > 0 and g["exit"] != "fade") else 0
    if ea <= 0: return
    for k, tk in enumerate(g["t"]):
        if t < tk: continue
        im = sprite(f'{g["id"]}_{k}')
        an = g["anim"]
        dur = {"sub": 0.20, "word": 0.30, "pop": 0.26, "slam": 0.34}.get(an, 0.28)
        p = ease_out((t - tk) / dur)
        s_from = {"sub": 0.94, "word": 1.08, "pop": 0.72, "slam": 1.38}.get(an, 1.06)
        b_from = {"sub": 9, "word": 14, "pop": 9, "slam": 22}.get(an, 12)
        rise = 22 if an == "sub" else (14 if an == "word" else 0)
        s = s_from + (1 - s_from) * p
        a = min(1.0, (t - tk) / (dur * 0.55)) * ea
        blur = b_from * (1 - p) + eblur
        # scale around the part's own centre: shift so that the pivot stays put
        key = (g["id"], k)
        if key not in PIV: PIV[key] = part_bbox_center(g["id"], k)
        pvx, pvy = PIV[key]
        sc = sc0 * s
        # canvas position of pivot at final scale
        fx = cx + (pvx - w / 2) * sc0; fy = cy + (pvy - h / 2) * sc0
        ccx = fx - (pvx - w / 2) * sc; ccy = fy - (pvy - h / 2) * sc
        draw_sprite(canvas, im, ccx, ccy, sc, a, blur, dy=rise * (1 - p) + edy)

# ---------------------------------------------------------------- zoom + broll lookups
ZOOM = TL["zoom"]
def zoom_at(t):
    z, zs, ze = 1.0, 0.0, DUR
    for i, (s, v) in enumerate(ZOOM):
        if t >= s:
            z, zs = v, s
            ze = ZOOM[i + 1][0] if i + 1 < len(ZOOM) else DUR
    drift = 1 + 0.03 * min(1.0, (t - zs) / max(ze - zs, 0.5))
    return z * drift

def broll_at(t):
    for a, b, clip, cin in TL["broll"]:
        if a <= t < b: return clip, cin + (t - a), a, b
    return None
def in_range(t):
    for a, b in TL["broll_ranges"]:
        if a <= t < b: return a, b
    return None

_caps = {}
def broll_frame(clip, ct):
    if clip not in _caps: _caps[clip] = cv2.VideoCapture(f"assets/broll/{clip}.mp4")
    cap = _caps[clip]; cap.set(cv2.CAP_PROP_POS_MSEC, ct * 1000); ok, f = cap.read()
    if not ok: cap.set(cv2.CAP_PROP_POS_MSEC, 0); ok, f = cap.read()
    return f

rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 1, (OH // 2, OW // 2)).astype(np.float32) for _ in range(6)]
yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
VIG = 1 - 0.55 * np.clip(((xx - OW / 2) / (OW * 0.62)) ** 2 + ((yy - OH * 0.47) / (OH * 0.62)) ** 2, 0, 1)
VIG = VIG[..., None]
VIG_SOFT = (1 - 0.30 * (1 - VIG[..., 0]) / 0.55)[..., None]
TOPFADE = np.clip((yy - 0) / 1, 0, 1)

def sepia(f, t, local_t, seg_len):
    h, w = f.shape[:2]
    z = 1.0 + 0.06 * local_t / max(seg_len, 1)
    s = OH / h * z
    M = np.float32([[s, 0, OW / 2 - w / 2 * s], [0, s, OH / 2 - h / 2 * s]])
    img = cv2.warpAffine(f, M, (OW, OH), flags=cv2.INTER_LINEAR).astype(np.float32) / 255
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)[..., None]
    g = 0.08 + 0.82 * g
    out = g * np.array([0.62, 0.86, 1.10], np.float32)       # BGR warm brown
    out = out * 0.92 + 0.03
    n = cv2.resize(GRAIN[int(t * FPS) % 6], (OW, OH))[..., None]
    out += n * 0.045
    fr = int(t * FPS)
    r = random.Random(fr)
    if r.random() < 0.35:                                     # scratches
        x = r.randint(80, OW - 80); out[:, x:x + 2] += 0.18
    if r.random() < 0.25:
        y = r.randint(200, OH - 200); out[y:y + 2, :] = out[y:y + 2, :] * 0.6 + 0.25
    out *= VIG
    flick = 1 + 0.03 * math.sin(fr * 1.7) + 0.02 * r.random()
    return np.clip(out * flick, 0, 1)

# ---------------------------------------------------------------- matte
def matte_at(t):
    k = t * 15; k0 = int(k); fr = k - k0
    def ld(i):
        fn = f"mattes/m{i:05d}.png"
        while not os.path.exists(fn) and i > 0: i -= 1; fn = f"mattes/m{i:05d}.png"
        return cv2.imread(fn, 0).astype(np.float32) / 255
    m = ld(k0) * (1 - fr) + ld(k0 + 1) * fr
    m = np.clip((m - 0.28) / 0.6, 0, 1)
    # drop blobs that are not the speaker (e.g. the portrait on the website)
    b = (m > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    if n > 2:
        keep = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        far = ((lab > 0) & (lab != keep)).astype(np.float32)
        far = cv2.dilate(far, np.ones((9, 9), np.uint8))
        m = m * (1 - far)
    # the poster area left of the head (upper-left of the crop) is never the speaker
    m[:250, :60] = 0
    m = cv2.erode(m, np.ones((3, 3), np.uint8))
    return m  # 320x568 for the 608x1080 crop

# ---------------------------------------------------------------- frame
BACK = [g for g in TL["groups"] if g["layer"] == "back"]
FRONT = [g for g in TL["groups"] if g["layer"] == "front"]

def aroll(src, t):
    """src: 1080x608x3 uint8 crop. returns canvas float BGR 0..1"""
    z = zoom_at(t)
    srcf = src.astype(np.float32) / 255
    # main transform: crop px -> canvas
    a = S * z
    M = np.float32([[a, 0, (0 - FX) * z + FX], [0, a, (D - FY) * z + FY]])
    img = cv2.warpAffine(srcf, M, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # region mask of real picture (soft top edge)
    top = (D - FY) * z + FY
    edge = np.clip((yy[:, :1] - top) / 140, 0, 1)[..., None] if top > 0 else 1.0
    # background fill (cover, heavy blur)
    small = cv2.resize(srcf, (152, 270))
    small = cv2.GaussianBlur(small, (0, 0), 6)
    Mb = np.float32([[OW / 152 * 1.02, 0, -OW * 0.01], [0, OH / 270 * 1.02, -OH * 0.01]])
    fill = cv2.warpAffine(small, Mb, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # matte
    m = matte_at(t)
    am = a * CW / 320
    Mm = np.float32([[am, 0, (0 - FX) * z + FX], [0, am, (D - FY) * z + FY]])
    mm = cv2.warpAffine(m, Mm, (OW, OH), flags=cv2.INTER_LINEAR)
    mm = cv2.GaussianBlur(mm, (0, 0), 1.6)[..., None]
    # grade background: dark, desaturated, soft
    bgsoft = cv2.GaussianBlur(img, (0, 0), 3.0)
    gray = bgsoft.mean(axis=2, keepdims=True)
    bg = (bgsoft * 0.55 + gray * 0.45) * 0.30 * np.array([1.06, 0.98, 0.95], np.float32)
    bgfill = fill.mean(axis=2, keepdims=True) * 0.16
    bg = bg * edge + bgfill * (1 - edge)
    bg *= VIG
    # person grade: a touch of contrast + warmth
    per = np.clip((img - 0.5) * 1.06 + 0.5, 0, 1) * np.array([0.98, 1.0, 1.03], np.float32)
    per = per * VIG_SOFT
    return bg, per, mm * edge

def render(t, src):
    br = broll_at(t)
    rngr = in_range(t)
    if br:
        clip, ct, a, b = br
        ra, rb = rngr
        canvas = sepia(broll_frame(clip, ct), t, t - a, b - a)
        # transition in at range start / out handled below
        for gr in BACK: draw_group(canvas, gr, t)
        for gr in FRONT: draw_group(canvas, gr, t)
        p_in = (t - ra) / 0.2
        if p_in < 1:   # zoom-blur in
            s = 1 + 0.12 * (1 - ease_out(p_in))
            M = cv2.getRotationMatrix2D((OW / 2, OH / 2), 0, s)
            canvas = cv2.warpAffine(canvas, M, (OW, OH), borderMode=cv2.BORDER_REFLECT)
            bl = 14 * (1 - ease_out(p_in))
            if bl > 0.5: canvas = cv2.GaussianBlur(canvas, (0, 0), bl)
        return canvas
    bg, per, mm = aroll(src, t)
    canvas = bg.copy()
    for gr in BACK: draw_group(canvas, gr, t)
    canvas = canvas * (1 - mm) + per * mm
    for gr in FRONT: draw_group(canvas, gr, t)
    # back from b-roll: zoom-blur settle
    for a, b in TL["broll_ranges"]:
        if b <= t < b + 0.2:
            p = (t - b) / 0.2
            s = 1 + 0.08 * (1 - ease_out(p))
            M = cv2.getRotationMatrix2D((OW / 2, OH * 0.42), 0, s)
            canvas = cv2.warpAffine(canvas, M, (OW, OH), borderMode=cv2.BORDER_REFLECT)
            bl = 12 * (1 - ease_out(p))
            if bl > 0.5: canvas = cv2.GaussianBlur(canvas, (0, 0), bl)
    return canvas

def finish(canvas, t):
    # outro: dim + blur picture under the end card
    return canvas

def outro_wrap(t, src):
    if t < 119.70:
        return render(t, src)
    # build without outro card, dim, then draw card + subs
    bg, per, mm = aroll(src, t)
    pic = bg * (1 - mm) + per * mm
    p = ease_out((t - 119.70) / 0.6)
    pic = cv2.GaussianBlur(pic, (0, 0), 0.1 + 7 * p) * (1 - 0.62 * p)
    for gr in TL["groups"]:
        if gr["id"] == "outro" or gr["id"].startswith("sub"):
            draw_group(pic, gr, t)
    fo = (t - (DUR - 0.45)) / 0.45
    if fo > 0: pic *= (1 - ease_in(fo))
    return pic

def frames(start_f, n):
    t0 = start_f / FPS
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t0:.4f}", "-i", "raw/raw.mp4", "-vf",
           f"fps={FPS},crop={CW}:1080:{CX0}:0", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    sz = CW * 1080 * 3
    for i in range(n):
        buf = p.stdout.read(sz)
        if len(buf) < sz: break
        yield start_f + i, np.frombuffer(buf, np.uint8).reshape(1080, CW, 3)
    p.stdout.close(); p.wait()

if __name__ == "__main__":
    if sys.argv[1] == "test":
        os.makedirs("test", exist_ok=True)
        for ts in sys.argv[2:]:
            t = float(ts); f = int(round(t * FPS))
            for fi, src in frames(f, 1):
                out = outro_wrap(fi / FPS, src)
                cv2.imwrite(f"test/t{t:07.2f}.jpg", np.clip(out * 255, 0, 255).astype(np.uint8))
        sys.exit()
    wi, nw = int(sys.argv[1]), int(sys.argv[2])
    per_w = math.ceil(NF / nw); s0 = wi * per_w; n = min(per_w, NF - s0)
    os.makedirs("chunks", exist_ok=True)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "6M", "-bufsize", "12M",
                            "-pix_fmt", "yuv420p", f"chunks/c{wi}.mp4"], stdin=subprocess.PIPE)
    for k, (fi, src) in enumerate(frames(s0, n)):
        out = outro_wrap(fi / FPS, src)
        enc.stdin.write(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8).tobytes())
        if k % 150 == 0: print(wi, k, n, flush=True)
    enc.stdin.close(); enc.wait(); print("done", wi)
