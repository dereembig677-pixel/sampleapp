"""Story-reel render: python3 render.py v30|v15  (run from scratchpad root)"""
import json, subprocess, sys, os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

VER = sys.argv[1]
W, H, FPS = 1080, 1920, 30
OUT = f"ed/{VER}"
FONTS = "fonts"
F_SERIF = f"{FONTS}/PlayfairDisplay_nuFvD-vYSZviVYUb_rj3ij__anPXJzDwcbmjWBN2PKfFukDQ.ttf"   # 800
F_SERIF_I = f"{FONTS}/InstrumentSerif_jizHRFtNs2ka5fXjeivQ4LroWlx-6zATiw.ttf"              # italic
F_SANS = f"{FONTS}/Inter_UcCO3FwrK3iLTeHuS_nVMrMxCp50SjIw2boKoduKmMEVuDyYMZg.ttf"          # 800
F_COND = f"{FONTS}/Anton_1Ptgg87LROyAm0K0.ttf"
RED = (224, 21, 27); OFF = (242, 239, 232); WHITE = (255, 255, 255)
LOG = {"5e267c51", "bbbfc130", "d8001264", "c1856615"}  # flat S-Log-looking clips

def src(i):
    for d in ("dl/raw/hi4k", "dl/raw/hi"):
        for f in os.listdir(d):
            if f.startswith(i) and f.endswith(".mp4"): return f"{d}/{f}"
    raise FileNotFoundError(i)

# ---------------- edit decision list (out_start, out_end, clip, in_point, crop_cx, zoom_dir) ----
if VER == "v30":
    EDL = [
        (0.00, 1.04, "5e267c51", 24.0, .47, 1), (1.04, 1.78, "0848e30b", 63.0, .30, 1),
        (1.78, 2.88, "6fded0a6", 2.4, .42, -1), (2.88, 3.18, "792553ac", 11.0, .22, 1),
        (3.18, 4.80, "83f5c3ff", 0.10, .43, 1), (4.80, 5.96, "d22ac556", 11.0, .5, 1),
        (5.96, 6.96, "06623218", 9.0, .5, -1), (6.96, 8.76, "bbbfc130", 6.0, .56, 1),
        (8.76, 9.80, "d8001264", 20.0, .50, -1), (9.80, 11.62, "c1856615", 25.5, .62, 1),
        (11.62, 12.58, "06edf686", 0.3, .5, 1), (12.58, 15.48, "00882c5a", 22.0, .55, -1),
        (15.48, 17.84, "2c86a559", 1.3, .45, 1), (17.84, 19.88, "141ab623", 4.0, .50, 1),
        (19.88, 20.92, "51638f6f", 1.0, .25, -1), (20.92, 22.32, "716d1270", 0.2, .42, 1),
        (22.32, 23.18, "6fded0a6", 13.2, .55, 1),
        # montage on "and I want to make these videos so f*cking good"
        (23.18, 23.66, "5e267c51", 60.6, .45, 2), (23.66, 24.08, "0848e30b", 21.0, .40, 2),
        (24.08, 24.42, "00882c5a", 44.0, .40, 2), (24.42, 24.88, "bbbfc130", 29.7, .40, 2),
        (24.88, 25.42, "d8001264", 59.8, .55, 2), (25.42, 26.24, "792553ac", 43.9, .55, 2),
        (26.24, 28.39, "6fded0a6", 15.8, .55, 1),
    ]
    WHIPS = [4.80, 23.18]; MUSIC_OFF = 6.82
else:
    EDL = [
        (0.00, 1.04, "5e267c51", 24.0, .47, 1), (1.04, 1.78, "0848e30b", 63.0, .30, 1),
        (1.78, 2.92, "6fded0a6", 2.4, .42, -1), (2.92, 3.16, "792553ac", 11.0, .22, 1),
        (3.16, 4.70, "83f5c3ff", 0.10, .43, 1), (4.70, 6.08, "2c86a559", 1.3, .45, 1),
        (6.08, 9.10, "141ab623", 3.0, .50, 1),
        (9.10, 9.58, "5e267c51", 60.6, .45, 2), (9.58, 9.98, "0848e30b", 21.0, .40, 2),
        (9.98, 10.32, "00882c5a", 44.0, .40, 2), (10.32, 10.76, "bbbfc130", 29.7, .40, 2),
        (10.76, 11.30, "d8001264", 59.8, .55, 2), (11.30, 12.16, "792553ac", 43.9, .55, 2),
        (12.16, 14.30, "6fded0a6", 15.8, .55, 1),
    ]
    WHIPS = [9.10]; MUSIC_OFF = 20.9

VO = json.load(open(f"{OUT}/vo.json")); DUR = VO["dur"]; WORDS = VO["words"]
def wt(word, after=0.0):
    for w, s, e in WORDS:
        if s >= after - 1e-6 and w.lower().strip(",.?!").startswith(word.lower()): return s
    raise KeyError(word)

# ---------------- text system ----------------
def ease(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 4
_fc = {}
def font(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]

class Txt:
    """one word/line element: appears at t0 (blur-in 5 frames), gone at t1"""
    def __init__(s, text, fp, size, color, x, y, t0, t1, anchor="mm", shadow=True, glow=False, track=0):
        s.t0, s.t1 = t0, t1
        f = font(fp, size)
        pad = 60
        bb = f.getbbox(text, anchor="ls")
        w = bb[2] - bb[0] + track * len(text) + 2 * pad; h = size * 2 + 2 * pad
        im = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        bx, by = pad - bb[0], pad + size * 1.25
        def draw(dd, fill):
            if track == 0: dd.text((bx, by), text, font=f, fill=fill, anchor="ls")
            else:
                cx = bx
                for ch in text:
                    dd.text((cx, by), ch, font=f, fill=fill, anchor="ls"); cx += f.getlength(ch) + track
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); draw(ImageDraw.Draw(lay), color + (255,))
        out = Image.new("RGBA", im.size, (0, 0, 0, 0))
        if shadow:
            sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); draw(ImageDraw.Draw(sh), (0, 0, 0, 200 if (color == RED or size >= 140) else 160))
            out = Image.alpha_composite(out, sh.filter(ImageFilter.GaussianBlur(size * 0.10)))
        if glow:
            g = Image.new("RGBA", im.size, (0, 0, 0, 0)); draw(ImageDraw.Draw(g), color + (120,))
            out = Image.alpha_composite(out, g.filter(ImageFilter.GaussianBlur(size * 0.18)))
        out = Image.alpha_composite(out, lay)
        a = np.array(out).astype(np.float32) / 255.0
        # trim to content
        ys, xs = np.where(a[..., 3] > 0.003); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        # ink box of the text itself for anchoring
        s.img = a; s.h, s.w = a.shape[:2]
        if anchor == "mm": s.x, s.y = x - s.w / 2, y - s.h / 2
        elif anchor == "lm": s.x, s.y = x, y - s.h / 2
        elif anchor == "rm": s.x, s.y = x - s.w, y - s.h / 2
    def render(s, frame, t):
        if t < s.t0 or t >= s.t1: return
        p = ease((t - s.t0) / 0.17)
        img = s.img
        if p < 1:
            k = int((1 - p) * 14) | 1
            if k > 1: img = cv2.GaussianBlur(img, (k * 2 + 1, k * 2 + 1), 0)
            sc = 1.06 - 0.06 * p
            img = cv2.resize(img, None, fx=sc, fy=sc, interpolation=cv2.INTER_LINEAR)
        hh, ww = img.shape[:2]
        x0 = int(round(s.x + (s.w - ww) / 2)); y0 = int(round(s.y + (s.h - hh) / 2))
        alpha = img[..., 3:4] * p
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + ww), min(H, y0 + hh)
        if xb <= xa or yb <= ya: return
        sub = img[ya - y0:yb - y0, xa - x0:xb - x0]; al = alpha[ya - y0:yb - y0, xa - x0:xb - x0]
        fr = frame[ya:yb, xa:xb]
        fr[:] = fr * (1 - al) + sub[..., :3][..., ::-1] * 255 * al

T = []
CAP_Y = 1250
def row(items, cx, y, t1, gap=-34, glow=False):
    objs = [Txt(tx, fp, sz, col, 0, y + dy, t0, t1, anchor="lm", glow=glow) for tx, fp, sz, col, t0, dy in items]
    tot = sum(o.w for o in objs) + gap * (len(objs) - 1) - 60 * 0; x = cx - tot / 2
    for o in objs: o.x = x; x += o.w + gap
    return objs
def cap(text, a_word, b_time, after=0.0, color=WHITE):
    t0 = wt(a_word, after) - 0.03
    for o in T:   # previous caption at the same spot ends when this one starts
        if getattr(o, "cap", False) and o.t0 < t0 < o.t1: o.t1 = t0
    o = Txt(text, F_SANS, 60, color, W / 2, CAP_Y, t0, b_time); o.cap = True; T.append(o)

if VER == "v30":
    # HOOK (ref 03/04 mixed type, word-on-word)
    T += row([("Alex", F_SERIF, 132, OFF, 0.0, 0), ("Hormozi", F_SERIF, 132, OFF, wt("Hormozi") - 0.03, 0)], 540, 520, 2.86, glow=True) + [
          Txt("just", F_SANS, 64, WHITE, 245, 705, wt("just") - 0.03, 2.86),
          Txt("COPIED", F_COND, 205, RED, 600, 700, wt("copied") - 0.03, 2.86),
          Txt("the video I worked on", F_SANS, 60, WHITE, 540, 860, wt("the") - 0.03, 2.86)]
    cap("which is", "which", 3.18)
    T += [Txt("absolutely", F_SANS, 60, WHITE, 540, 1150, wt("absolutely") - 0.03, 4.80),
          Txt("insane.", F_SERIF_I, 210, RED, 540, 1290, wt("insane") - 0.03, 4.80, glow=False)]
    a = wt("Around")
    e6 = wt("I", 5.7) - 0.03
    T += row([("6", F_SERIF, 330, OFF, wt("six") - 0.03, 0), ("months", F_SANS, 100, WHITE, wt("months") - 0.03, -40)], 540, 1150, e6, glow=True)
    T += [Txt("ago", F_SANS, 70, WHITE, 735, 1225, wt("ago") - 0.03, e6)]
    cap("I flew to the UK", "I", 6.96, after=5.7)
    cap("to help produce", "to", wt("Shark") - 0.02, after=6.7)
    T += [Txt("Shark Tank", F_SERIF, 150, RED, 540, 1180, wt("Shark") - 0.03, 9.80, glow=False),
          Txt("but for online entrepreneurs.", F_SANS, 54, WHITE, 540, 1320, wt("but", 8.5) - 0.03, 9.80)]
    cap("and that video pulled", "And", wt("100") - 0.02, after=9.5)
    T += [Txt("100,000", F_COND, 260, WHITE, 540, 1150, wt("100") - 0.03, 12.58),
          Txt("views on YouTube", F_SANS, 60, WHITE, 540, 1320, wt("views") - 0.03, 12.58)]
    cap("on a channel with", "on", wt("5", 13) - 0.02, after=12.5)
    T += [Txt("5,000", F_SERIF, 230, OFF, 540, 1140, wt("5", 13) - 0.03, 15.48, glow=True),
          Txt("subscribers.", F_SANS, 64, WHITE, 540, 1300, wt("subscribers") - 0.03, 15.48)]
    cap("it's really crazy", "It's", wt("seeing") - 0.02, after=15)
    cap("seeing one of", "seeing", wt("the", 16.6) - 0.02, after=15)
    cap("the greats", "the", wt("in", 17) - 0.02, after=16.6)
    cap("in the industry", "in", wt("copying") - 0.02, after=17)
    T += [Txt("copying", F_SERIF_I, 190, RED, 540, 1150, wt("copying") - 0.03, 19.88),
          Txt("our style and format.", F_SANS, 60, WHITE, 540, 1310, wt("our", 18) - 0.03, 19.88)]
    cap("but I came into this life", "But", 20.92, after=19.5)
    T += [Txt("to be a", F_SANS, 58, WHITE, 540, 1030, wt("to", 20.8) - 0.03, 23.18),
          Txt("trendsetter,", F_SERIF, 150, OFF, 540, 1160, wt("trendsetter") - 0.03, 23.18, glow=True),
          Txt("not a trend follower.", F_SANS, 58, WHITE, 540, 1300, wt("not", 21.5) - 0.03, 23.18)]
    tail_t = 23.0
else:
    T += row([("Alex", F_SERIF, 132, OFF, 0.0, 0), ("Hormozi", F_SERIF, 132, OFF, wt("Hormozi") - 0.03, 0)], 540, 520, 2.90, glow=True) + [
          Txt("just", F_SANS, 64, WHITE, 245, 705, wt("just") - 0.03, 2.90),
          Txt("COPIED", F_COND, 205, RED, 600, 700, wt("copied") - 0.03, 2.90),
          Txt("the video I worked on", F_SANS, 60, WHITE, 540, 860, wt("the") - 0.03, 2.90)]
    cap("which is", "which", 3.16)
    T += [Txt("absolutely", F_SANS, 60, WHITE, 540, 1150, wt("absolutely") - 0.03, 4.70),
          Txt("insane.", F_SERIF_I, 210, RED, 540, 1290, wt("insane") - 0.03, 4.70)]
    cap("it's really crazy", "It's", wt("seeing") - 0.02, after=4.5)
    cap("seeing one of", "seeing", wt("the", 5.9) - 0.02, after=4.5)
    cap("the greats", "the", wt("in", 6.3) - 0.02, after=5.9)
    cap("in the industry", "in", wt("copying") - 0.02, after=6.3)
    T += [Txt("copying", F_SERIF_I, 190, RED, 540, 1150, wt("copying") - 0.03, 9.10),
          Txt("our style and format.", F_SANS, 60, WHITE, 540, 1310, wt("our", 7) - 0.03, 9.10)]
    tail_t = 9.0
# payoff (both versions)
cap("and I want to make", "And", wt("these", tail_t) - 0.02, after=tail_t)
cap("these videos", "these", wt("so", tail_t) - 0.02, after=tail_t)
T += [Txt("so f*cking good", F_SANS, 66, WHITE, 540, CAP_Y, wt("so", tail_t) - 0.03, wt("that", tail_t) - 0.02)]
nb = wt("nobody", tail_t)
T += [Txt("that", F_SANS, 58, WHITE, 540, 1010, wt("that", tail_t) - 0.03, DUR + 1),
      Txt("nobody", F_SERIF, 150, OFF, 540, 1140, nb - 0.03, DUR + 1, glow=True),
      Txt("can", F_SANS, 66, WHITE, 300, 1290, wt("can", tail_t) - 0.03, DUR + 1),
      Txt("copy", F_SERIF_I, 170, RED, 545, 1280, wt("copy", tail_t) - 0.03, DUR + 1),
      Txt("us.", F_SANS, 66, WHITE, 790, 1290, wt("us", tail_t) - 0.03, DUR + 1)]

# ---------------- picture ----------------
def grade(img, clip):
    f = img.astype(np.float32) / 255.0
    if clip in LOG:   # flat log-ish -> contrast + saturation
        f = np.clip((f - 0.10) / 0.78, 0, 1); f = f * f * (3 - 2 * f) * 0.55 + f * 0.45
        g = f.mean(2, keepdims=True); f = np.clip(g + (f - g) * 1.45, 0, 1)
    else:
        f = np.clip((f - 0.02) / 0.97, 0, 1); f = f * f * (3 - 2 * f) * 0.25 + f * 0.75
        g = f.mean(2, keepdims=True); f = np.clip(g + (f - g) * 1.08, 0, 1)
    # filmic: warm highlights, cool shadows (subtle)
    f[..., 2] = np.clip(f[..., 2] + 0.025 * (f[..., 2] - 0.5), 0, 1)
    f[..., 0] = np.clip(f[..., 0] - 0.015 * (f[..., 0] - 0.5), 0, 1)
    return f

def read_clip(clip, t_in, dur, cx):
    p = src(clip)
    w0, h0 = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                               "stream=width,height", "-of", "csv=p=0", p]).decode().strip().split(","))
    BW, BH = int(W * 1.12) // 2 * 2, int(H * 1.12) // 2 * 2
    if w0 > h0:
        cw = int(h0 * 9 / 16) // 2 * 2; x = int(min(max(cx * w0 - cw / 2, 0), w0 - cw))
        vf = f"crop={cw}:{h0}:{x}:0,scale={BW}:{BH}:flags=lanczos,fps={FPS}"
    else:
        vf = f"scale={BW}:{BH}:flags=lanczos,fps={FPS}"
    n = int(round(dur * FPS)) + 2
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(t_in), "-i", p, "-vf", vf, "-frames:v", str(n),
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, BH, BW, 3)
    if len(fr) < n: fr = np.concatenate([fr, np.repeat(fr[-1:], n - len(fr), 0)])  # hold last frame (short clips)
    return fr

def zoom_crop(img, z, dx=0):
    h, w = img.shape[:2]; cw, ch = W / z * 1.0, H / z * 1.0
    base = w / W  # img is 1.12x
    cw, ch = W * base / z, H * base / z
    x = (w - cw) / 2 + dx; y = (h - ch) / 2
    M = np.float32([[W / cw, 0, -x * W / cw], [0, H / ch, -y * H / ch]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

rng = np.random.default_rng(7)
grain = [(rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)) for _ in range(8)]
yy, xx = np.mgrid[0:H, 0:W]; vig = 1 - 0.28 * (((xx - W / 2) / (W / 2)) ** 2 * 0.6 + ((yy - H / 2) / (H / 2)) ** 2 * 0.8)
vig = np.clip(vig, 0, 1)[..., None].astype(np.float32)

enc = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                        f"{OUT}/video.mp4"], stdin=subprocess.PIPE)
NF = int(math.ceil(DUR * FPS))
fi = 0
for si, (a, b, clip, tin, cx, zd) in enumerate(EDL):
    frames = read_clip(clip, tin, b - a + 0.1, cx)
    n0, n1 = int(round(a * FPS)), min(NF, int(round(b * FPS)))
    for k, f in enumerate(range(n0, n1)):
        t = f / FPS; p = (f - n0) / max(1, n1 - n0 - 1)
        if zd == 2: z = 1.0 + 0.09 * ease(p * 1.4)           # montage punch
        elif zd == 1: z = 1.0 + 0.05 * ease(p)               # slow push in
        else: z = 1.05 - 0.04 * ease(p)                      # gentle pull out
        dx = 0
        # whip transitions: 3 frames out + 3 frames in, horizontal blur + slide
        blur = 0
        for wtm in WHIPS:
            d = (t - wtm) * FPS
            if -3 <= d < 0: blur = (d + 4) / 4; dx = -blur * 160; z *= 1 + 0.08 * blur
            elif 0 <= d < 3: blur = 1 - d / 3; dx = blur * 160; z *= 1 + 0.08 * blur
        img = zoom_crop(frames[min(k, len(frames) - 1)], z, dx)
        if blur > 0:
            L = int(8 + 90 * blur); ker = np.zeros((1, L), np.float32); ker[0] = 1 / L
            img = cv2.filter2D(img, -1, ker)
        g = grade(img, clip)
        gn = cv2.resize(grain[f % 8], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        g = np.clip(g * vig + gn * 0.018, 0, 1) * 255.0
        for tx in T: tx.render(g, t)
        enc.stdin.write(np.clip(g, 0, 255).astype(np.uint8).tobytes())
        fi += 1
    print(f"shot {si} {a:.2f}-{b:.2f} {clip} done", flush=True)
enc.stdin.close(); enc.wait()
print("frames", fi, "expected", NF)
