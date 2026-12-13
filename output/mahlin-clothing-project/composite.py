# usage: composite.py <work.mov> <gfx dir> <matte dir> <track.json> <out.mp4> <f0> <f1>
# Per frame: punch-in camera -> grade -> frosted blur under glass panels -> "behind" layer masked by the
# speaker matte -> front layer -> glitch flash / fade. Writes an intermediate H.264 chunk (video only).
import sys, os, json, subprocess, cv2, numpy as np
SRC, G, M, TRK, OUT, F0, F1 = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], int(sys.argv[6]), int(sys.argv[7])
W, H, FPS = 1080, 1920, 30
cams = json.load(open(TRK))["cam"]
clamp = lambda x, a=0, b=1: max(a, min(b, x)); lin = lambda t, a, b: clamp((t - a) / (b - a))
# gentle grade: slight contrast, highlights rolled off (white store lighting), a touch warm
x = np.arange(256) / 255.0
curve = np.interp(x, [0, .2, .5, .8, .95, 1], [.02, .185, .5, .81, .925, .955])
LUT = (np.stack([curve * .985, curve, np.clip(curve * 1.02, 0, 1)], 1) * 255).astype(np.uint8).reshape(256, 1, 3)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.18 * np.clip(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .6)) ** 2, 0, 1) ** 1.4)[..., None]
rng = np.random.default_rng(3)
def warp(img, c, interp=cv2.INTER_LINEAR):
    s, ax, ay, ox, oy = c
    Mx = np.float32([[s, 0, ox - ax * s], [0, s, oy - ay * s]])
    return cv2.warpAffine(img, Mx, (img.shape[1], img.shape[0]), flags=interp, borderMode=cv2.BORDER_REFLECT)
def rgba(path):
    if not os.path.exists(path): return None
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED); return im[..., :3].astype(np.float32), im[..., 3:4].astype(np.float32) / 255
GLITCH = {1093: 1.0, 1094: 0.8, 1096: 0.6}  # frames right at the cut into the brand shot
cap = cv2.VideoCapture(SRC); cap.set(cv2.CAP_PROP_POS_FRAMES, F0)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "13", "-preset", "medium", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
for n in range(F0, F1):
    ok, src = cap.read()
    if not ok: break
    t = n / FPS; c = cams[min(n, len(cams) - 1)]
    f = cv2.LUT(warp(src, c), LUT).astype(np.float32)
    # frosted glass: blur + lift what sits under glass panels
    g = rgba(f"{G}/glass/{n:04d}.png")
    if g is not None:
        a = g[1]; fb = cv2.GaussianBlur(f, (0, 0), 24) * 0.92 + 14
        f = f * (1 - a) + fb * a
    # behind-the-speaker layer, cut out by the person matte
    b = rgba(f"{G}/back/{n:04d}.png")
    if b is not None:
        comp = f * (1 - b[1]) + b[0] * b[1]
        mp = f"{M}/{n:05d}.png"
        if os.path.exists(mp):
            m = cv2.resize(cv2.imread(mp, 0), (W, H), interpolation=cv2.INTER_LINEAR)
            m = cv2.GaussianBlur(warp(m, c), (0, 0), 1.5).astype(np.float32)[..., None] / 255
            m = np.clip((m - .08) / .84, 0, 1)
            f = comp * (1 - m) + f * m
        else: f = comp
    f = f * VIG + rng.normal(0, 1.8, (H, W, 1)).astype(np.float32)
    fr = rgba(f"{G}/front/{n:04d}.png")
    if fr is not None: f = f * (1 - fr[1]) + fr[0] * fr[1]
    if n in GLITCH:  # colour-inverted flash with RGB split (reference 22's punch before the brand)
        k = GLITCH[n]; inv = 255 - np.clip(f, 0, 255); inv = inv[..., [1, 2, 0]] * .5 + inv * .5
        sh = int(18 * k); inv[..., 0] = np.roll(inv[..., 0], sh, 1); inv[..., 2] = np.roll(inv[..., 2], -sh, 1)
        f = f * (1 - k) + inv * k
    fade = lin(t, 38.62, 39.0)
    if fade > 0: f = f * (1 - fade)
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print("ok", F0, F1)
