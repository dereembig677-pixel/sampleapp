# Final compositor: hook zoom from the 4K source, per-clip grade, zoom-blur cuts, vignette, graphics overlay.
# Writes raw frames to ffmpeg (video only); audio is muxed afterwards.
import subprocess, numpy as np, cv2, os, sys, math
P = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
SRC1 = "/home/user/drive/صحنه اول .MP4"

SEGS = [  # id, output start frame, frames
    ("01", 0, 186), ("02", 186, 42), ("03", 228, 42), ("04", 270, 42), ("05", 312, 30), ("06", 342, 48),
    ("07", 390, 90), ("08", 480, 105), ("09", 585, 45), ("10", 630, 105), ("11", 735, 150), ("12", 885, 285)]
TOTAL = 1170
BIG_CUTS = [44, 86, 186, 390, 480, 585, 630, 735, 885]   # zoom-blur transitions
# spring B-roll cut into the hook on «نرم‌ترین فنرهای» (frames 44–85)
HOOK_BROLL = [(44, 65, 'b1'), (65, 86, 'b2')]
TR = 4                                             # frames each side

def read_frames(cmd, w, h):
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    n = w * h * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.wait()

# ---------- hook: virtual camera on the 4K source ----------
def ease(t): return 0.5 - 0.5 * math.cos(math.pi * min(max(t, 0), 1))
def expo_out(t): t = min(max(t, 0), 1); return 1 - 2 ** (-10 * t) if t < 1 else 1
def hook_cam(t):  # t = output seconds -> (zoom, cx, cy) in source fractions
    if t < 3.2:   z = 1.0 + 0.45 * ease(t / 3.2); cx = 0.60 + 0.02 * (t / 3.2); cy = 0.46
    elif t < 4.45:
        u = (t - 3.2) / 1.25; z = 1.45 + 0.15 * u; cx = 0.62 + 0.15 * u; cy = 0.46
    elif t < 5.0:
        u = expo_out((t - 4.45) / 0.55); z = 1.6 - 0.6 * u; cx = 0.77 + (0.5 - 0.77) * u; cy = 0.46 + 0.04 * u
    else: z, cx, cy = 1.0, 0.5, 0.5
    return z, cx, cy

def hook_frames():
    cmd = ["ffmpeg", "-v", "error", "-ss", "7.3", "-t", "6.2", "-i", SRC1, "-vf", "fps=30",
           "-frames:v", "186", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    for i, f in enumerate(read_frames(cmd, 2160, 3840)):
        z, cx, cy = hook_cam(i / FPS)
        cw, ch = 2160 / z, 3840 / z
        x0 = min(max(cx * 2160 - cw / 2, 0), 2160 - cw); y0 = min(max(cy * 3840 - ch / 2, 0), 3840 - ch)
        M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
        yield cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_AREA if z < 1.9 else cv2.INTER_CUBIC)

def seg_frames(sid):
    cmd = ["ffmpeg", "-v", "error", "-i", f"{P}/segs/{sid}.mov", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    yield from read_frames(cmd, W, H)

# ---------- grade ----------
x = np.arange(256) / 255.0
s_curve = x + 0.22 * (x * x * (3 - 2 * x) - x)            # gentle S-curve
LUT = np.clip(s_curve * 255, 0, 255).astype(np.uint8)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r2 = ((xx - W / 2) / (W / 2)) ** 2 * 0.6 + ((yy - H / 2) / (H / 2)) ** 2 * 0.6
VIG = (1 - 0.20 * np.clip(r2, 0, 1.4))[..., None].astype(np.float32)
WB = {}  # per-clip gray-world white balance (50 % strength)

def grade(f, sid, first):
    if sid not in WB:
        m = first.reshape(-1, 3).mean(0); g = m.mean() / m
        strength = 0.8 if sid == "09" else 0.35          # the cabin clip has a strong blue cast
        WB[sid] = (1 + (g - 1) * strength).astype(np.float32)
    o = f.astype(np.float32) * WB[sid]
    o = np.clip(o, 0, 255).astype(np.uint8)
    o = cv2.LUT(o, LUT)
    hsv = cv2.cvtColor(o, cv2.COLOR_RGB2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.08, 0, 255)
    o = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
    return np.clip(o * VIG, 0, 255).astype(np.uint8)

def zoom_blur(f, amount):
    """radial zoom blur + push, amount 0..1"""
    if amount <= 0: return f
    acc = np.zeros_like(f, dtype=np.float32); k = 6
    for j in range(k):
        s = 1 + amount * 0.10 * (1 + j / k)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
        acc += cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    out = acc / k
    out = out * (1 + 0.12 * amount)                        # small exposure lift at the cut
    return np.clip(out, 0, 255).astype(np.uint8)

def cut_amount(gi):
    best = 0
    for c in BIG_CUTS:
        d = gi - c                                          # frames relative to the cut (0 = first frame of new clip)
        if -TR <= d < 0:  best = max(best, ((d + TR + 1) / TR) ** 2)
        elif 0 <= d < TR: best = max(best, ((TR - d) / TR) ** 2)
    return min(best, 1)

# ---------- graphics ----------
BLANK = os.path.getsize(f"{P}/blank.png")
def overlay(f, gi):
    if os.environ.get("NOGFX"): return f
    fn = f"{P}/gfx/{gi:05d}.png"
    if os.path.getsize(fn) == BLANK: return f
    g = cv2.imread(fn, cv2.IMREAD_UNCHANGED)
    if g is None or g[..., 3].max() == 0: return f
    rgb = cv2.cvtColor(g[..., :3], cv2.COLOR_BGR2RGB).astype(np.float32); a = g[..., 3:4].astype(np.float32) / 255
    return np.clip(f * (1 - a) + rgb * a, 0, 255).astype(np.uint8)

# ---------- run ----------
out = sys.argv[1]
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30",
                        "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "17M", "-bufsize", "34M",
                        "-pix_fmt", "yuv420p", "-profile:v", "high", out], stdin=subprocess.PIPE)
gi = 0
for sid, start, n in SEGS:
    src = hook_frames() if sid == "01" else seg_frames(sid)
    first = None
    broll = {}
    if sid == "01":
        for a, b, bid in HOOK_BROLL:
            fr = list(seg_frames(bid))
            for j in range(a, b): broll[j] = (bid, fr[min(j - a, len(fr) - 1)])
    bfirst = {}
    for k, f in enumerate(src):
        if k >= n: break
        if first is None: first = f
        if k in broll:
            bid, bf = broll[k]; bfirst.setdefault(bid, bf)
            o = grade(bf, bid, bfirst[bid])
        else:
            o = grade(f, sid, first)
        o = zoom_blur(o, cut_amount(gi))
        o = overlay(o, gi)
        enc.stdin.write(o.tobytes()); gi += 1
    while gi < start + n:                                   # pad if a segment came up short
        enc.stdin.write(o.tobytes()); gi += 1
    print(sid, gi, flush=True)
enc.stdin.close(); enc.wait()
print("frames", gi)
