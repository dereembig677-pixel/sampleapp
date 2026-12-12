# Landscape (1920x1080) preview of the first ~12.4 s in the style of reference 22.
# usage: python3 land.py sprites   -> sprites_l.json (then: node sprite.js sprites_l.json with SPRITE_DIR)
#        python3 land.py test t...  -> stills
#        python3 land.py render     -> land_video.mp4 (no audio)
import cv2, numpy as np, json, sys, os, math, subprocess
cv2.setNumThreads(2)
W = json.load(open("words.json", encoding="utf8"))
OW, OH, FPS = 1920, 1080, 60
END = 12.40
OR = "#EE7A3C"          # website orange from the video
BOXC = "rgba(22,16,13,.88)"
SH = "0 3px 10px rgba(0,0,0,.45)"
CSH = "0 4px 14px rgba(0,0,0,.75), 0 0 3px rgba(0,0,0,.6), 0 0 22px rgba(238,122,60,.35)"

def wt(word, after=0.0):
    return [x for x in W if x["w"] == word and x["s"] >= after][0]["s"]
w = lambda s, a=0: wt(s, a) - 0.03

GR, SP = [], []
def group(gid, html, times, x, y, end, anchor="r", anim="ref", exit="smear", css=""):
    n = len(times)
    for k in range(n):
        h = html
        for j in range(n):
            vis = "visible" if j == k else "hidden"
            h = h.replace(f"<p{j}>", f'<span style="visibility:{vis}">').replace(f"</p{j}>", "</span>")
        SP.append(dict(id=f"L{gid}_{k}", html=h, css=css))
    GR.append(dict(id=f"L{gid}", n=n, t=times, x=x, y=y, end=end, anchor=anchor, anim=anim, exit=exit))

def F(font, size, color=OR, sh=SH):
    return f"font-family:{font};font-size:{size}px;color:{color};text-shadow:{sh}"

class Block:
    """lines of words on dark bars; each bar is its own part (appears with its first word)."""
    def __init__(self): self.lines, self.times = [], []
    def line(self, words):           # words: list of (text, font, size, t)
        self.lines.append(words)
    def build(self):
        html, times, k = "", [], 0
        for words in self.lines:
            bar_k = k; k += 1; times.append(words[0][3] - 0.02)
            txt = " ".join(f'<span style="{F(f, s)}">{t}</span>' for t, f, s, _ in words)
            ghost = " ".join(f'<span style="font-family:{f};font-size:{s}px;color:transparent">{t}</span>' for t, f, s, _ in words)
            parts = []
            for t, f, s, tt in words:
                parts.append(f'<p{k}><span style="{F(f, s)}">{t}</span></p{k}>'); times.append(tt); k += 1
            html += (f'<div style="display:grid;justify-items:end;margin-bottom:10px">'
                     f'<div style="grid-area:1/1"><p{bar_k}><span style="display:inline-block;background:{BOXC};'
                     f'border-radius:16px;padding:0 26px 10px">{ghost}</span></p{bar_k}></div>'
                     f'<div style="grid-area:1/1;padding:0 26px 10px">{" ".join(parts)}</div></div>')
        return html, times

BLOCK = "#c{text-align:right;line-height:1.12}"
# 1) greeting, beside his head (reference: title built word by word, mixed sizes, dark bars)
b = Block()
b.line([("درود", "MBlack", 140, w("درود")), ("بر", "MBlack", 80, w("بر")), ("شما", "MBlack", 80, w("شما"))])
b.line([("عزیزان", "MBlack", 116, w("عزیزان"))])
b.line([("امیدوارم", "MBold", 58, w("امیدوارم")), ("هر", "MBold", 58, w("هر")), ("کجا", "MBold", 58, w("کجا")),
        ("که", "MBold", 58, w("که")), ("هستید", "MBold", 58, w("هستید"))])
b.line([("سالم", "MBold", 58, w("سالم")), ("و", "MBold", 58, w("و")), ("تندرست", "MBlack", 82, w("تندرست")),
        ("باشید", "MBold", 58, w("باشید"))])
h, t = b.build(); group("greet", h, t, 790, 150, 4.10, anchor="r", css=BLOCK)

# 2) name split around the head, reads right-to-left: «بنده فرزام | عابدینی هستم»
b = Block(); b.line([("بنده", "MBold", 62, w("بنده")), ("فرزام", "MBlack", 150, w("فرزام"))])
h, t = b.build(); group("farzam", h, t, 1290, 205, 8.50, anchor="l", css=BLOCK)
b = Block(); b.line([("عابدینی", "MBlack", 150, w("عابدینی")), ("هستم", "MBold", 62, w("هستم"))])
h, t = b.build(); group("abedini", h, t, 800, 205, 8.50, anchor="r", css=BLOCK)

# 3) chest captions (reference: big two-line caption pops over the body), orange on the dark suit
CAP = "#c{text-align:center;line-height:1.02}"
def cap(gid, lines, end, top=585):
    html, times, k = "", [], 0
    for ln in lines:
        html += "<div>" + " ".join(f'<p{(k := k + 1) - 1}><span style="{F(f, s, OR, CSH)}">{tx}</span></p{k - 1}>'
                                    for tx, f, s, _ in ln) + "</div>"
        times += [tt for *_, tt in ln]
    group(gid, html, times, 1035, top, end, anchor="c", anim="pop", exit="fade", css=CAP)

cap("rank", [[("رتبه", "MBlack", 78, w("رتبه")), ("۶۱", "MBlack", 112, w("چهل")), ("کنکور", "MBlack", 78, w("کنکور"))],
             [("سال", "MBlack", 78, w("سال")), ("۹۹", "MBlack", 112, w("نود")), ("تجربی", "MBlack", 78, w("تجربی"))]], 8.50, top=650)
cap("teach", [[("و", "MBlack", 78, w("و", 8.6)), ("مدرس", "MBlack", 78, w("مدرس")), ("و", "MBlack", 78, w("و", 9.7)),
               ("معلم", "MBlack", 78, w("معلم"))],
              [("درس", "MBlack", 78, w("درس", 10)), ("فیزیک", "MBlack", 108, w("فیزیک", 10.5))]], 11.02, top=640)
cap("med", [[("و", "MBlack", 74, w("و", 11.0)), ("دانشجوی", "MBlack", 74, w("دانشجوی")), ("سال", "MBlack", 74, w("سال", 11.3)),
             ("آخر", "MBlack", 74, w("آخر"))],
            [("پزشکی", "MBlack", 112, w("پزشکی"))]], END + 1, top=640)

ZOOM = [(0.0, 4.15, 1.00, 1.06), (4.15, 8.60, 1.17, 1.23), (8.60, END + 1, 1.08, 1.13)]
ZC = (1035.0, 380.0)
CUTS = [4.15, 8.60]

# ------------------------------------------------------------------ compositor
def ease_out(x):
    x = min(max(x, 0.0), 1.0); return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)
def ease_io(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

_c = {}
def spr(name):
    if name not in _c:
        im = cv2.imread(f"sprites_l/{name}.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
        im[..., :3] *= im[..., 3:4]; _c[name] = im
    return _c[name]

GEO = {}
def geo(g):
    if g["id"] not in GEO:
        al = np.max([spr(f'{g["id"]}_{k}')[..., 3] for k in range(g["n"])], axis=0)
        ys, xs = np.where(al > 0.02)
        GEO[g["id"]] = (xs.min(), xs.max(), ys.min(), ys.max())
    return GEO[g["id"]]

def blit(canvas, layer, ox, oy):
    h, w = layer.shape[:2]
    x0, y0 = max(0, ox), max(0, oy); x1, y1 = min(OW, ox + w), min(OH, oy + h)
    if x1 <= x0 or y1 <= y0: return
    L = layer[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    R = canvas[y0:y1, x0:x1]; R *= (1 - L[..., 3:4]); R += L[..., :3]

def draw(canvas, g, t):
    if t < g["t"][0] - 0.01 or t > g["end"] + 0.3: return
    x0, x1, y0, y1 = geo(g)
    if g["anchor"] == "r": dx = g["x"] - x1
    elif g["anchor"] == "l": dx = g["x"] - x0
    else: dx = g["x"] - (x0 + x1) / 2
    dy = g["y"] - y0
    ex = (t - g["end"]) / 0.22
    for k, tk in enumerate(g["t"]):
        if t < tk: continue
        im = spr(f'{g["id"]}_{k}')
        p = (t - tk)
        if g["anim"] == "ref":       # grey-ish ghost -> white, light blur (reference word build)
            q = ease_out(p / 0.20); a = 0.30 + 0.70 * q; blur = 5 * (1 - q); sc = 1.0
        else:                         # chest pop: fast scale-up, then slow growth
            q = ease_out(p / 0.20); a = min(1, p / 0.08); blur = 7 * (1 - q)
            sc = (0.55 + 0.45 * q) * (1 + 0.035 * min(1, (t - g["t"][0]) / 3.0))
        if ex > 0:
            e = ease_io(ex); a *= (1 - e)
        if a <= 0.003: continue
        layer = im
        h, w = im.shape[:2]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if abs(sc - 1) > 1e-3:
            M = np.float32([[sc, 0, cx - cx * sc], [0, sc, cy - cy * sc]])
            layer = cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_LINEAR)
        if blur > 0.4:
            layer = cv2.GaussianBlur(layer, (0, 0), blur)
        shift = 0
        if ex > 0 and g["exit"] == "smear":
            L = int(2 + 70 * ease_io(ex)); ker = np.ones((1, L), np.float32) / L
            layer = cv2.filter2D(layer, -1, ker); shift = -int(60 * ease_io(ex))
        blit(canvas, layer * a, int(round(dx + shift)), int(round(dy)))

def zoom_at(t):
    for a, b, z0, z1 in ZOOM:
        if a <= t < b: return z0 + (z1 - z0) * ease_io((t - a) / (b - a))
    return 1.0

yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
def radial(cx, cy, r):
    return np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)))[..., None]
GLOW = (radial(120, 260, 420) * np.array([1.0, 0.25, 0.62]) * 0.20 +      # violet, left
        radial(1880, 160, 360) * np.array([1.0, 0.30, 0.66]) * 0.16 +     # violet, right
        radial(960, -60, 520) * np.array([0.20, 0.50, 1.0]) * 0.09).astype(np.float32)  # warm top
VIG = (1 - 0.55 * np.clip(((xx - OW * 0.54) / (OW * 0.68)) ** 2 + ((yy - OH * 0.45) / (OH * 0.80)) ** 2, 0, 1))[..., None]

def matte(t):
    k = t * 15; k0 = int(k); f = k - k0
    def ld(i):
        while not os.path.exists(f"mattes_l/m{i:05d}.png") and i > 0: i -= 1
        return cv2.imread(f"mattes_l/m{i:05d}.png", 0).astype(np.float32) / 255
    m = ld(k0) * (1 - f) + ld(k0 + 1) * f
    m = np.clip((m - 0.28) / 0.6, 0, 1)
    b = (m > 0.5).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    if n > 2:
        keep = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        far = cv2.dilate(((lab > 0) & (lab != keep)).astype(np.float32), np.ones((9, 9), np.uint8))
        m *= (1 - far)
    full = np.zeros((OH, OW), np.float32)
    full[:, 400:1700] = cv2.resize(m, (1300, 1080), interpolation=cv2.INTER_LINEAR)
    return full

CLAHE = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8))
def clarity(img8):
    lab = cv2.cvtColor(img8, cv2.COLOR_BGR2LAB)
    l = lab[..., 0]; lab[..., 0] = cv2.addWeighted(l, 0.55, CLAHE.apply(l), 0.45, 0)
    out = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR).astype(np.float32) / 255
    blur = cv2.GaussianBlur(out, (0, 0), 1.3)
    out = out + (out - blur) * 0.75                      # unsharp mask
    blur2 = cv2.GaussianBlur(out, (0, 0), 6)
    return np.clip(out + (out - blur2) * 0.18, 0, 1)      # mild local contrast

def frame(src, t):
    z = zoom_at(t)
    for c in CUTS:
        if c <= t < c + 0.18: z *= 1 + 0.05 * (1 - ease_out((t - c) / 0.18))
    M = np.float32([[z, 0, ZC[0] - ZC[0] * z], [0, z, ZC[1] - ZC[1] * z]])
    img = cv2.warpAffine(src, M, (OW, OH), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    out = clarity(img)
    for g in GR: draw(out, g, t)
    for c in CUTS:
        if c <= t < c + 0.15:
            out = cv2.GaussianBlur(out, (0, 0), 0.1 + 7 * (1 - ease_out((t - c) / 0.15)))
    fo = (t - (END - 0.35)) / 0.35
    if fo > 0: out *= 1 - ease_io(fo)
    return np.clip(out, 0, 1)

def src_frames(t0, n):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.4f}", "-i", "raw/raw.mp4", "-vf", f"fps={FPS}",
                          "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    for i in range(n):
        b = p.stdout.read(OW * OH * 3)
        if len(b) < OW * OH * 3: break
        yield t0 + i / FPS, np.frombuffer(b, np.uint8).reshape(OH, OW, 3)

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "sprites":
        json.dump(SP, open("sprites_l.json", "w"), ensure_ascii=False); print(len(SP))
    elif cmd == "test":
        os.makedirs("test_l2", exist_ok=True)
        for ts in sys.argv[2:]:
            for t, s in src_frames(float(ts), 1):
                cv2.imwrite(f"test_l2/t{float(ts):05.2f}.jpg", (frame(s, t) * 255).astype(np.uint8))
    elif cmd == "render":
        wi, nw = int(sys.argv[2]), int(sys.argv[3])
        NF = int(END * FPS); per = math.ceil(NF / nw); s0 = wi * per; n = min(per, NF - s0)
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "15", "-preset", "medium",
                                "-pix_fmt", "yuv420p", f"land2_c{wi}.mp4"], stdin=subprocess.PIPE)
        for t, s in src_frames(s0 / FPS, n):
            enc.stdin.write((frame(s, t) * 255 + 0.5).clip(0, 255).astype(np.uint8).tobytes())
        enc.stdin.close(); enc.wait(); print("done", wi)
