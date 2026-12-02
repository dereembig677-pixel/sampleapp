"""Story-reel engine: face-safe text layout, text-behind-subject, 4 reference styles.
python3 ed/engine.py <ver>    (ver config in ed/versions.py)"""
import json, subprocess, sys, os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
import vision
from versions import VERSIONS

VER = sys.argv[1]; CFG = VERSIONS[VER]; OUT = f"ed/{VER}"
W, H, FPS = 1080, 1920, 30
F = {"serif": "fonts/PlayfairDisplay_nuFvD-vYSZviVYUb_rj3ij__anPXJzDwcbmjWBN2PKfFukDQ.ttf",
     "iserif": "fonts/InstrumentSerif_jizHRFtNs2ka5fXjeivQ4LroWlx-6zATiw.ttf",
     "rserif": "fonts/InstrumentSerif_jizBRFtNs2ka5fXjeivQ4LroWlx-2zI.ttf",
     "sans": "fonts/Inter_UcCO3FwrK3iLTeHuS_nVMrMxCp50SjIw2boKoduKmMEVuDyYMZg.ttf",
     "sansm": "fonts/Inter_UcCO3FwrK3iLTeHuS_nVMrMxCp50SjIw2boKoduKmMEVuI6fMZg.ttf",
     "cond": "fonts/Anton_1Ptgg87LROyAm0K0.ttf",
     "marker": "fonts/PermanentMarker_Fh4uPib9Iyv2ucM6pGQMWimMp004Hao.ttf"}
RED = (224, 21, 27); OFF = (242, 239, 232); WHITE = (255, 255, 255)
COL = {"red": RED, "off": OFF, "white": WHITE}
LOG = {"5e267c51", "bbbfc130", "d8001264", "c1856615", "07679fe6", "8157c55f", "7f8445e3", "52bc1eec", "486da18d", "538aecd8"}
SAFE = (60, 250, 1020, 1420)   # x0,y0,x1,y1 text safe zone

VO = json.load(open(f"{OUT}/vo.json")); DUR = VO["dur"]; WORDS = VO["words"]
def wt(word, after=0.0):
    for w, s, e in WORDS:
        if s >= after - 1e-6 and w.lower().strip(",.?!'").startswith(word.lower()): return s
    raise KeyError((word, after))
def we(word, after=0.0):
    for w, s, e in WORDS:
        if s >= after - 1e-6 and w.lower().strip(",.?!'").startswith(word.lower()): return e
    raise KeyError((word, after))

def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 4
_fc = {}
def font(k, s):
    if (k, s) not in _fc: _fc[(k, s)] = ImageFont.truetype(F[k], s)
    return _fc[(k, s)]

# ---------------------------------------------------------------- text
class Item:
    def __init__(s, text, fk, size, color, t0, dx=0, dy=0, glow=False, shadow=1.0, anim="blur", rot=0, halo=False, maxw=930):
        s.t0, s.dx, s.dy, s.anim = t0, dx, dy, anim
        while font(fk, size).getlength(text) > maxw and size > 20: size = int(size * 0.94)   # shrink to fit the safe zone
        f = font(fk, size); col = COL.get(color, color) if isinstance(color, str) else color
        pad = int(size * 0.6) + 20
        bb = f.getbbox(text, anchor="ls"); w = bb[2] - bb[0] + 2 * pad; h = int(size * 1.6) + 2 * pad
        bx, by = pad - bb[0], pad + size * 1.15
        def draw(fill):
            im = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0)); ImageDraw.Draw(im).text((bx, by), text, font=f, fill=fill, anchor="ls"); return im
        out = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
        if shadow > 0:
            out = Image.alpha_composite(out, draw((0, 0, 0, int(min(255, 170 * shadow)))).filter(ImageFilter.GaussianBlur(max(3, size * 0.09))))
        if halo: out = Image.alpha_composite(out, draw((0, 0, 0, 255)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(size * 0.45)))
        if glow: out = Image.alpha_composite(out, draw(col + (110,)).filter(ImageFilter.GaussianBlur(size * 0.18)))
        out = Image.alpha_composite(out, draw(col + (255,)))
        if rot: out = out.rotate(rot, resample=Image.BICUBIC, expand=True)
        a = np.array(out).astype(np.float32) / 255.0
        ys, xs = np.where(a[..., 3] > 0.004); s.img = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        # ink box (text only, for layout)
        ink = np.array(draw(col + (255,)))[..., 3]
        if rot: ink = np.array(Image.fromarray(ink).rotate(rot, expand=True))
        iy, ix = np.where(ink > 10)
        s.iw, s.ih = ix.max() - ix.min(), iy.max() - iy.min()
        s.h, s.w = s.img.shape[:2]
class Block:
    """items positioned relative to (cx, cy); cy chosen by face-avoid layout"""
    def __init__(s, items, t1, y=1250, x=540, mode="front", zone=None, out="cut"):
        s.items, s.t1, s.y_pref, s.x, s.mode, s.zone, s.out = items, t1, y, x, mode, zone, out
        s.t0 = min(i.t0 for i in items); s.y = y
    def bbox(s, y, x=None):
        x = s.x if x is None else x
        xs0 = [x + i.dx - i.iw / 2 for i in s.items]; xs1 = [x + i.dx + i.iw / 2 for i in s.items]
        ys0 = [y + i.dy - i.ih / 2 for i in s.items]; ys1 = [y + i.dy + i.ih / 2 for i in s.items]
        return min(xs0) - 18, min(ys0) - 18, max(xs1) + 18, max(ys1) + 18

def row(parts, gap=22):
    """[(text,fk,size,color,t0,kw)] -> Items laid out left->right centred on 0, baseline-ish aligned"""
    its = [Item(t, fk, sz, c, t0, **kw) for t, fk, sz, c, t0, kw in parts]
    tot = sum(i.iw for i in its) + gap * (len(its) - 1); x = -tot / 2
    for i in its: i.dx += x + i.iw / 2; x += i.iw + gap
    return its

def render_item(frame, it, cx, cy, t, t1, matte=None):
    if t < it.t0 or t >= t1: return
    p = ease((t - it.t0) / (0.17 if it.anim != "fade" else 0.25))
    img = it.img
    if it.anim == "blur" and p < 1:
        k = int((1 - p) * 14) | 1
        if k > 1: img = cv2.GaussianBlur(img, (k * 2 + 1, k * 2 + 1), 0)
        sc = 1.06 - 0.06 * p; img = cv2.resize(img, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
    elif it.anim == "pop" and p < 1:
        sc = 1.18 - 0.18 * p; img = cv2.resize(img, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
    elif it.anim == "cut": p = 1.0
    hh, ww = img.shape[:2]
    x0 = int(round(cx + it.dx - ww / 2)); y0 = int(round(cy + it.dy - hh / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + ww), min(H, y0 + hh)
    if xb <= xa or yb <= ya: return
    sub = img[ya - y0:yb - y0, xa - x0:xb - x0]; al = sub[..., 3:4] * p
    if matte is not None: al = al * (1 - matte[ya:yb, xa:xb, None])
    fr = frame[ya:yb, xa:xb]; fr[:] = fr * (1 - al) + sub[..., :3][..., ::-1] * 255 * al

# ---------------------------------------------------------------- picture
def src(i):
    for d in ("dl/raw/hi4k", "dl/raw/hi"):
        for f in sorted(os.listdir(d)):
            if f.startswith(i) and f.endswith(".mp4"): return f"{d}/{f}"
    raise FileNotFoundError(i)
_dims = {}
def read_clip(clip, t_in, dur, cx, scale=1.0):
    p = src(clip)
    if p not in _dims:
        _dims[p] = tuple(map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
            "stream=width,height:stream_side_data=rotation", "-of", "csv=p=0", p]).decode().split("\n")[0].split(",")[:2]))
    w0, h0 = _dims[p]
    BW, BH = int(W * 1.12 * scale) // 2 * 2, int(H * 1.12 * scale) // 2 * 2
    if w0 > h0:
        cw = int(h0 * 9 / 16) // 2 * 2; x = int(min(max(cx * w0 - cw / 2, 0), w0 - cw))
        vf = f"crop={cw}:{h0}:{x}:0,scale={BW}:{BH}:flags=lanczos,fps={FPS}"
    else:
        vf = f"scale={BW}:{BH}:flags=lanczos,fps={FPS}"
    n = int(round(dur * FPS)) + 2
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(t_in), "-i", p, "-vf", vf, "-frames:v", str(n),
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, BH, BW, 3)
    if len(fr) == 0: raise RuntimeError(f"no frames {clip} @ {t_in}")
    if len(fr) < n: fr = np.concatenate([fr, np.repeat(fr[-1:], n - len(fr), 0)])
    return fr
def zoom_crop(img, z, dx, OW, OH):
    h, w = img.shape[:2]; cw, ch = w / 1.12 / z, h / 1.12 / z
    x = (w - cw) / 2 + dx * (w / 1.12 / W); y = (h - ch) / 2
    M = np.float32([[OW / cw, 0, -x * OW / cw], [0, OH / ch, -y * OH / ch]])
    return cv2.warpAffine(img, M, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def grade(img, clip, look):
    f = img.astype(np.float32) / 255.0
    if clip in LOG:
        f = np.clip((f - 0.10) / 0.78, 0, 1); f = f * f * (3 - 2 * f) * 0.55 + f * 0.45
        g = f.mean(2, keepdims=True); f = np.clip(g + (f - g) * 1.45, 0, 1)
    else:
        f = np.clip((f - 0.02) / 0.97, 0, 1); f = f * f * (3 - 2 * f) * 0.25 + f * 0.75
    g = f.mean(2, keepdims=True)
    if look == "warm":      # ref03/04: natural, slightly warm
        f = np.clip(g + (f - g) * 1.06, 0, 1); f[..., 2] += 0.02 * (f[..., 2] - 0.3); f[..., 0] -= 0.015 * (f[..., 0] - 0.5)
    elif look == "sepia":   # ref05: desaturated warm film
        s = np.clip(g + (f - g) * 0.22, 0, 1); f = s * np.array([0.86, 0.97, 1.06], np.float32)
        f = 0.04 + f * 0.92
    elif look == "teal":    # ref06: filmic teal-green, lifted blacks, soft highlights
        f = np.clip(g + (f - g) * 0.85, 0, 1)
        f = f * np.array([0.98, 1.02, 0.93], np.float32) + np.array([0.035, 0.03, 0.0], np.float32) * (1 - f)
        f = np.clip(f, 0, 1); f = 0.05 + 0.90 * (1 - (1 - f) ** 1.15)
    return np.clip(f, 0, 1)

def frames_iter(scale, with_meta=False):
    """yields (frame_index, t, bgr uint8 OWxOH, clip)"""
    OW, OH = int(W * scale), int(H * scale); NF = int(math.ceil(DUR * FPS))
    for (a, b, clip, tin, cx, zd) in CFG["edl"]:
        fr = read_clip(clip, tin, b - a + 0.1, cx, scale)
        n0, n1 = int(round(a * FPS)), min(NF, int(round(b * FPS)))
        for k, f in enumerate(range(n0, n1)):
            t = f / FPS; p = (f - n0) / max(1, n1 - n0 - 1)
            z = 1 + 0.09 * ease(p * 1.4) if zd == 2 else (1 + 0.05 * ease(p) if zd == 1 else 1.05 - 0.04 * ease(p))
            dx = 0; blur = 0
            for wtm in CFG.get("whips", []):
                d = (t - wtm) * FPS
                if -3 <= d < 0: blur = (d + 4) / 4; dx = -blur * 160; z *= 1 + 0.08 * blur
                elif 0 <= d < 3: blur = 1 - d / 3; dx = blur * 160; z *= 1 + 0.08 * blur
            img = zoom_crop(fr[min(k, len(fr) - 1)], z, dx, OW, OH)
            if blur > 0:
                L = max(3, int((8 + 90 * blur) * scale)); ker = np.full((1, L), 1 / L, np.float32); img = cv2.filter2D(img, -1, ker)
            yield f, t, img, clip

# ---------------------------------------------------------------- pass 1: faces
fc_path = f"{OUT}/faces.json"
if not os.path.exists(fc_path) or os.path.getmtime(fc_path) < os.path.getmtime("ed/versions.py"):
    faces = {}
    for f, t, img, clip in frames_iter(0.5):
        if f % 2 == 0: faces[f] = [[v * 2 for v in b] for b in vision.faces(img)]
    json.dump(faces, open(fc_path, "w")); print("faces done", flush=True)
FACES = {int(k): v for k, v in json.load(open(fc_path)).items()}
def faces_at(f): return FACES.get(f - f % 2, [])

# ---------------------------------------------------------------- layout
BLOCKS = CFG["text"](globals())
def overlap(a, b):
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
def face_cost(bl, p, ta=None, tb=None):
    ta = bl.t0 if ta is None else ta; tb = bl.t1 if tb is None else tb
    x, y = p; bb = bl.bbox(y, x); area = max(1, (bb[2] - bb[0]) * (bb[3] - bb[1])); worst = 0
    for f in range(int(ta * FPS), int(min(tb, DUR) * FPS), 2):
        for fb in faces_at(f): worst = max(worst, overlap(bb, fb) / area)
    return worst
CUTS = sorted({e[0] for e in CFG["edl"]} | {e[1] for e in CFG["edl"]})
placed = []   # (ta, tb, bbox)
for bl in BLOCKS:
    lo, hi = bl.zone or (SAFE[1], SAFE[3])
    bnd = [bl.t0] + [c for c in CUTS if bl.t0 + 0.005 < c < bl.t1 - 0.05] + [min(bl.t1, DUR)]
    segs = []; prev = None
    for ta, tb in zip(bnd[:-1], bnd[1:]):
        pref = prev if prev is not None else (bl.x, bl.y_pref)
        pts = [(x, y) for y in range(int(lo), int(hi) + 1, 10) for x in (540, 420, 660, 320, 760)]
        cands = sorted(pts, key=lambda p: abs(p[1] - pref[1]) + 0.8 * abs(p[0] - pref[0]) + 0.3 * abs(p[1] - bl.y_pref))
        def free(p):
            bb = bl.bbox(p[1], p[0])
            if bb[1] < SAFE[1] - 30 or bb[3] > SAFE[3] + 30 or bb[0] < SAFE[0] - 20 or bb[2] > SAFE[2] + 20: return False
            return not any(pa < tb - 0.06 and ta < pb - 0.06 and overlap(bb, pbb) > 0 for pa, pb, pbb in placed)
        best = None; mode = bl.mode
        if bl.mode == "behind":
            for p in cands[:60]:
                if free(p) and face_cost(bl, p, ta, tb) <= 0.12: best = p; break
        if best is None:
            mode = "front"
            for p in cands:
                if free(p) and face_cost(bl, p, ta, tb) == 0: best = p; break
        if best is None:
            best = min([p for p in cands if free(p)] or cands, key=lambda p: face_cost(bl, p, ta, tb)); mode = "behind"
        segs.append((ta, tb, best, mode)); placed.append((ta, tb, bl.bbox(best[1], best[0]))); prev = best
        print(f"block {bl.items[0].t0:5.2f} seg {ta:5.2f}-{tb:5.2f} {mode:6s} xy={best} pref={bl.y_pref} cost={face_cost(bl, best, ta, tb):.2f}", flush=True)
    bl.segs = segs
def seg_at(bl, t):
    for ta, tb, y, m in bl.segs:
        if ta <= t < tb: return y, m
    ta, tb, y, m = bl.segs[-1]; return y, m

# ---------------------------------------------------------------- pass 2: render
rng = np.random.default_rng(7); grain = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(8)]
yy, xx = np.mgrid[0:H, 0:W]
vig = np.clip(1 - 0.28 * (((xx - W / 2) / (W / 2)) ** 2 * 0.6 + ((yy - H / 2) / (H / 2)) ** 2 * 0.8), 0, 1)[..., None].astype(np.float32)
frame_mask = None
if CFG.get("filmframe"):   # ref05 projector frame: rounded rect, soft dark edge
    m = np.zeros((H, W), np.float32); r = 70; mx, my = 46, 150
    cv2.rectangle(m, (mx + r, my), (W - mx - r, H - my), 1, -1); cv2.rectangle(m, (mx, my + r), (W - mx, H - my - r), 1, -1)
    for cx_, cy_ in ((mx + r, my + r), (W - mx - r, my + r), (mx + r, H - my - r), (W - mx - r, H - my - r)): cv2.circle(m, (cx_, cy_), r, 1, -1)
    frame_mask = cv2.GaussianBlur(m, (0, 0), 18)[..., None]
    inner = cv2.GaussianBlur(m, (0, 0), 60)[..., None]; frame_mask = frame_mask * (0.55 + 0.45 * inner)
bars = CFG.get("letterbox", 0)
enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", f"{OUT}/video.mp4"], stdin=subprocess.PIPE)

for f, t, img, clip in frames_iter(1.0):
    g = grade(img, clip, CFG["look"])
    gn = cv2.resize(grain[f % 8], (W, H))[..., None]
    g = np.clip(g * vig + gn * CFG.get("grain", 0.018), 0, 1) * 255.0
    matte = None
    if any(b.t0 <= t < b.t1 and seg_at(b, t)[1] == "behind" for b in BLOCKS):
        matte = vision.head_matte(img)
    for bl in BLOCKS:
        if bl.t0 <= t < bl.t1:
            (x, y), m = seg_at(bl, t)
            for it in bl.items: render_item(g, it, x, y, t, bl.t1, matte if m == "behind" else None)
    if frame_mask is not None: g = g * frame_mask + 8 * (1 - frame_mask)
    if bars: g[:bars] = 0; g[H - bars:] = 0
    enc.stdin.write(np.clip(g, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print("done", VER)
