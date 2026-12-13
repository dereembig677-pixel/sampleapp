# Composite: 4K raw -> camera crops + lens intro + arch ring + whip + light leak + dim, then graphics layer on top.
# usage: python3 composite.py <raw.mp4> <gfx_dir> <out.mp4 | preview_dir> [frames "a,b,c" for preview]
import sys, os, math, subprocess, numpy as np, cv2
SRC_W, SRC_H, OW, OH, FPS = 2160, 3840, 1080, 1920, 30
raw, gfx, out = sys.argv[1], sys.argv[2], sys.argv[3]
preview = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
NFR = 307

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def expo_out(x): x = clamp(x); return 1 if x >= 1 else 1 - 2 ** (-10 * x)
def expo_in(x): x = clamp(x); return 0 if x <= 0 else 2 ** (10 * (x - 1))
def ease_io(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x + 2) ** 3 / 2
def lerp(a, b, p): return a + (b - a) * p

WIDE = (1.0, 1080, 1920); MED = (1.25, 864, 2152); CLOSE = (1.75, 1020, 1834)

def cam(t):
    """returns (zoom, centre x, centre y, horizontal whip offset in output px, whip blur px)"""
    if t < 0.35:
        return (1 + 0.02 * t / 0.35, 1080, 1920, 0, 0)
    if t < 0.80:                                   # hook -> medium (speaker right, phones left)
        p = ease_io((t - 0.35) / 0.45)
        return (lerp(1.02, MED[0], p), lerp(1080, MED[1], p), lerp(1920, MED[2], p), 0, 0)
    if t < 3.0:
        z = MED[0] + 0.04 * ease_io((t - 0.8) / 2.15)
        w = expo_in((t - 2.88) / 0.12) if t > 2.88 else 0
        return (z, MED[1], MED[2], -w * 420, w * 140)
    if t < 5.87:                                   # whip arrives in the close-up
        z = CLOSE[0] + 0.07 * ease_io((t - 3.0) / 2.87)
        w = 1 - expo_out((t - 3.0) / 0.16)
        return (z, CLOSE[1], CLOSE[2], w * 420, w * 140)
    if t < 7.30:                                   # zoom transition (settles) into medium for the services column
        z = 1.33 - 0.08 * expo_out((t - 5.87) / 0.5) + 0.02 * ease_io((t - 6.2) / 1.1)
        return (z, MED[1], MED[2], 0, 0)
    if t < 7.85:                                   # ease to the centred wide for the ending
        p = ease_io((t - 7.30) / 0.55)
        return (lerp(1.27, 1.0, p), lerp(MED[1], 1080, p), lerp(MED[2], 1920, p), 0, 0)
    p = ease_io((t - 7.85) / 2.39)
    return (1.0 + 0.06 * p, lerp(1080, 1030, p), lerp(1920, 1890, p), 0, 0)

def crop_rect(z, cx, cy):
    cw, ch = SRC_W / z, SRC_H / z
    x0 = clamp(cx - cw / 2, 0, SRC_W - cw); y0 = clamp(cy - ch / 2, 0, SRC_H - ch)
    return x0, y0, cw, ch

def render_cam(fr, t):
    z, cx, cy, dx, blur = cam(t)
    x0, y0, cw, ch = crop_rect(z, cx, cy)
    s = OW / cw
    M = np.float32([[s, 0, -x0 * s + dx], [0, s, -y0 * s]])
    img = cv2.warpAffine(fr, M, (OW, OH), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return img, (x0, y0, s, dx), blur

def motion_blur_h(img, k):
    k = int(k) | 1
    if k < 3: return img
    ker = np.ones((1, k), np.float32) / k
    return cv2.filter2D(img, -1, ker)

# arch light ring (semicircle of the gold arch, source coords)
ARCH_C, ARCH_R = (436, 1136), 436
def arch_ring(img, t, tf):
    if t < 0.05 or t > 1.35: return img
    head = expo_out((t - 0.05) / 0.7); fade = 1 - clamp((t - 0.85) / 0.5)
    x0, y0, s, dx = tf
    a0 = 0.0; a1 = math.pi * head                       # from right side, over the top, to the left
    pts = []
    for a in np.linspace(a0, a1, 160):
        sx, sy = ARCH_C[0] + ARCH_R * math.cos(a) * 1.02, ARCH_C[1] - ARCH_R * math.sin(a) * 1.02
        pts.append([(sx - x0) * s + dx, (sy - y0) * s])
    pts = np.int32(pts)
    lay = np.zeros_like(img, dtype=np.float32)
    cv2.polylines(lay, [pts], False, (255, 255, 255), 4, cv2.LINE_AA)
    glow = cv2.GaussianBlur(lay, (0, 0), 14) * 2.2
    hx, hy = pts[-1]; cv2.circle(lay, (int(hx), int(hy)), 10, (255, 250, 235), -1, cv2.LINE_AA)
    lay = (cv2.GaussianBlur(lay, (0, 0), 1.2) + glow * 0.6) * 0.8
    return np.clip(img.astype(np.float32) + lay * fade, 0, 255).astype(np.uint8)

# lens warp intro (barrel with black outside), strength -> 0 by 0.6 s
yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32)
RX, RY = (xx - OW / 2) / 1000.0, (yy - OH / 2) / 1000.0
R2 = RX * RX + RY * RY
def lens(img, t):
    k = 0.30 * (1 - expo_out(t / 0.6))
    if k < 0.003: return img
    f = 1 + k * R2
    mx = OW / 2 + RX * 1000 * f; my = OH / 2 + RY * 1000 * f
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

# light leak (gold + magenta) around the 5.85 cut
small = np.mgrid[0:192, 0:108].astype(np.float32)
def leak(img, t):
    p = (t - 5.70) / 0.36
    if p <= 0 or p >= 1: return img
    inten = math.sin(math.pi * p) ** 2
    ys, xs = small
    # diagonal warm band sweeping right -> left
    pos = 160 - 260 * p
    d = (xs + ys * 0.35 - pos - 30)
    band = np.exp(-(d / 34.0) ** 2)[..., None]
    out = band * np.array((68, 170, 242), np.float32)            # gold (BGR)
    out = cv2.resize(out, (OW, OH), interpolation=cv2.INTER_CUBIC)
    res = img.astype(np.float32) * (1 + 0.06 * inten) + out * 0.30 * inten
    return np.clip(res, 0, 255).astype(np.uint8)

VIG = (1 - 0.22 * np.clip(((xx - OW/2) / (OW*0.62)) ** 2 + ((yy - OH/2) / (OH*0.62)) ** 2, 0, 1))[..., None].astype(np.float32)

def finish(img, t):
    img = (img.astype(np.float32) * VIG)
    return np.clip(img, 0, 255).astype(np.uint8)

def over(img, f):
    pth = os.path.join(gfx, f'{f:04d}.png')
    if not os.path.exists(pth): return img
    g = cv2.imread(pth, cv2.IMREAD_UNCHANGED)
    a = g[..., 3:4].astype(np.float32) / 255
    return (img.astype(np.float32) * (1 - a) + g[..., :3].astype(np.float32) * a).astype(np.uint8)

dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', raw, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, bufsize=10**8)
enc = None
if preview is None:
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
else:
    os.makedirs(out, exist_ok=True)
fsz = SRC_W * SRC_H * 3; si = 0
for f in range(NFR):
    # source is 60 fps: output frame f uses source frame 2f
    while si <= 2 * f:
        buf = dec.stdout.read(fsz); si += 1
        if len(buf) < fsz: break
    if len(buf) < fsz: break
    if preview is not None and f not in preview: continue
    fr = np.frombuffer(buf, np.uint8).reshape(SRC_H, SRC_W, 3)
    t = f / FPS
    img, tf, blur = render_cam(fr, t)
    if 0.35 < t < 0.80 or 7.30 < t < 7.85:   # camera-move motion blur: average neighbouring camera positions
        acc = img.astype(np.float32)
        for dt in (-1 / 90, 1 / 90):
            acc += render_cam(fr, t + dt)[0]
        img = (acc / 3).astype(np.uint8)
    if blur > 2: img = motion_blur_h(img, blur)
    img = arch_ring(img, t, tf)
    img = lens(img, t)
    img = leak(img, t)
    img = finish(img, t)
    img = over(img, f)
    if enc: enc.stdin.write(img.tobytes())
    else: cv2.imwrite(os.path.join(out, f'{f:04d}.jpg'), img, [cv2.IMWRITE_JPEG_QUALITY, 90])
    if f % 30 == 0: print('frame', f, flush=True)
if enc: enc.stdin.close(); enc.wait()
dec.kill()
