import cv2, numpy as np, json, subprocess, sys, os
FPS = 30; W, H = 1080, 1920; SW, SH = 1440, 2560
ZB, CUT, FL, END = 3.5, 6.5, 10.45, 15.367
cams = json.load(open("cam.json")); N = len(cams)
only = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
out_path = sys.argv[1]

def eo(p): p = min(max(p, 0), 1); return 1 - (1 - p) ** 3
def clamp(v, a=0, b=1): return min(max(v, a), b)

def cam_warp(img, c, extra=1.0, dx=0.0, interp=cv2.INTER_LINEAR):
    s = c["z"] * extra * W / SW
    M = np.float32([[s, 0, W / 2 - c["cx"] * SW * s + dx], [0, s, H / 2 - c["cy"] * SH * s]])
    return cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT)

# grade LUT: gentle S-curve, teal shadows, warm highlights, slightly darker
x = np.arange(256) / 255.0
s_curve = np.clip(x + 0.10 * np.sin((x - 0.5) * np.pi) * 0.9, 0, 1) ** 1.12
lutB = np.clip((s_curve + 0.045 * (1 - x) ** 2 - 0.02 * x ** 2) * 0.93, 0, 1)
lutG = np.clip((s_curve + 0.02 * (1 - x) ** 2) * 0.93, 0, 1)
lutR = np.clip((s_curve - 0.03 * (1 - x) ** 2 + 0.035 * x ** 2) * 0.93, 0, 1)
LUT = np.stack([lutB, lutG, lutR], -1)
LUT8 = (LUT * 255).astype(np.uint8).reshape(256, 1, 3)
yy, xx = np.mgrid[0:H, 0:W]
r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.47) / (H * 0.62)) ** 2)
VIG = (1 - 0.42 * np.clip(r - 0.35, 0, 1) ** 1.4)[..., None].astype(np.float32)

def grade(img):
    return (cv2.LUT(img, LUT8).astype(np.float32) * VIG)

def hblur(img, k):
    k = int(k)
    if k < 3: return img
    return cv2.blur(img, (k, 1))

def radial(img, amount, n=7):
    if amount < 0.005: return img
    acc = np.zeros_like(img, dtype=np.float32)
    for j in range(n):
        s = 1 + amount * j / (n - 1)
        M = cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, s)
        acc += cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return acc / n

def intro_warp(img, t):
    p = eo(t / 0.5)
    if p >= 1: return img
    k = 0.80 + 0.20 * p; bend = (1 - p) * 0.22
    mx, my = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    nx = (mx - W / 2) / (W / 2)
    # page curl: rows bend down toward the edges, frame shrinks
    sx = (mx - W / 2) / k + W / 2
    sy = (my - H / 2 - bend * H * 0.25 * (nx ** 2) + bend * H * 0.06) / k + H / 2
    out = cv2.remap(img, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return out

def load_rgba(p):
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if im is None: return None
    a = im[..., 3:4].astype(np.float32) / 255.0
    return im[..., :3].astype(np.float32), a

frames = sorted(os.listdir("frames"))
idx = only if only else range(N)
if not only:
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-i", "speech_norm.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow",
                           "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out_path],
                          stdin=subprocess.PIPE)
for i in idx:
    t = i / FPS; c = cams[i]
    src = cv2.imread("frames/" + frames[i])
    m = cv2.imread("masks/" + frames[i].replace(".jpg", ".png"), 0)
    m = cv2.resize(m, (SW, SH), interpolation=cv2.INTER_LINEAR)
    extra, dx, hb, rad = 1.0, 0.0, 0, 0.0
    # zoom-through at ZB
    if ZB - 0.14 <= t < ZB: q = (t - (ZB - 0.14)) / 0.14; extra = 1 + 0.25 * q ** 2; rad = 0.18 * q
    elif ZB <= t < ZB + 0.14: q = (t - ZB) / 0.14; extra = 1.12 - 0.12 * eo(q); rad = 0.14 * (1 - q)
    # whip pan at CUT
    if CUT - 0.14 <= t < CUT: q = (t - (CUT - 0.14)) / 0.14; dx = -q ** 2 * 520; hb = 160 * q
    elif CUT <= t < CUT + 0.14: q = (t - CUT) / 0.14; dx = (1 - eo(q)) * 520; hb = 160 * (1 - q)
    base = cam_warp(src, c, extra, dx)
    mm = cam_warp(m, c, extra, dx).astype(np.float32) / 255.0
    mm = cv2.GaussianBlur(mm, (0, 0), 2.0)[..., None]
    img = grade(base)
    L = load_rgba(f"layers/behind_{i:04d}.png")
    if L is not None:
        col, a = L; a = a * (1 - mm); img = img * (1 - a) + col * a
    L = load_rgba(f"layers/front_{i:04d}.png")
    if L is not None:
        col, a = L; img = img * (1 - a) + col * a
    if hb: img = hblur(img, hb)
    if rad: img = radial(img, rad)
    if t < 0.5: img = intro_warp(img, t)
    # magenta light-leak flash at FL
    if FL - 0.18 <= t < FL + 0.3:
        q = (t - (FL - 0.18)) / 0.48; a = np.sin(np.pi * q) ** 1.5
        gx = (xx / W - (1.4 - 1.8 * q))
        leak = np.exp(-(gx * 2.2) ** 2)[..., None].astype(np.float32)
        colr = np.array([235, 60, 255], np.float32)  # BGR magenta-pink
        img = img + leak * colr * a * 0.95 + 255 * a * 0.18 * leak
    if t > END - 0.27: img *= clamp((END - t) / 0.27 + 0.05)
    img = np.clip(img, 0, 255).astype(np.uint8)
    if only: cv2.imwrite(f"{out_path}_{i:04d}.jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 90])
    else: ff.stdin.write(img.tobytes())
if not only:
    ff.stdin.close(); ff.wait()
