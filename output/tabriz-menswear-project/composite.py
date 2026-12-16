# Composite the Tabriz menswear hook.  usage: python composite.py <first> <last> <out.mp4|out.png>
# plate (virtual camera with motion blur, luxury grade) -> gfx/back behind the people (matte) -> gfx/front
# -> lookbook flashes -> grain.
import sys, os, subprocess, numpy as np, cv2
import cam
W, H, FPS = 1080, 1920, 30

def M_of(t):
    z, x0, y0 = cam.matrix(*cam.cam(t))
    return np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])

_fc, _mc = {}, {}
def src(i):
    if i not in _fc:
        _fc[i] = cv2.imread('frames/%04d.jpg' % i).astype(np.float32)
        if len(_fc) > 6: _fc.pop(next(iter(_fc)))
    return _fc[i]
def raw_matte(i):
    i = int(np.clip(i, 0, cam.NSRC - 1))
    if i not in _mc:
        _mc[i] = cv2.imread('matte_raw/%04d.png' % i, 0).astype(np.float32) / 255
        if len(_mc) > 6: _mc.pop(next(iter(_mc)))
    return _mc[i]
def matte_src(i): return 0.25 * raw_matte(i - 1) + 0.5 * raw_matte(i) + 0.25 * raw_matte(i + 1)

def warp(img, M, interp=cv2.INTER_CUBIC):
    return cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT)

def guided(I, p, r=10, eps=3e-3):
    h, w = I.shape; Is = cv2.resize(I, (w // 2, h // 2), interpolation=cv2.INTER_AREA); ps = cv2.resize(p, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    k = (r, r); mI = cv2.boxFilter(Is, -1, k); mp = cv2.boxFilter(ps, -1, k)
    a = (cv2.boxFilter(Is * ps, -1, k) - mI * mp) / (cv2.boxFilter(Is * Is, -1, k) - mI * mI + eps); b = mp - a * mI
    return np.clip(cv2.resize(cv2.boxFilter(a, -1, k), (w, h)) * I + cv2.resize(cv2.boxFilter(b, -1, k), (w, h)), 0, 1)

# luxury grade: deeper contrast, cool shadows / warm highlights, slightly muted colour, soft vignette
x = np.arange(256) / 255.0
S = np.clip(x + 0.30 * np.sin(2 * np.pi * x) * x * (1 - x) * 1.2, 0, 1); S = 0.025 + 0.965 * S
sh = (1 - x) ** 2; hi = x ** 2
LUT = [(np.clip(S + 0.035 * sh - 0.02 * hi, 0, 1) * 255).astype(np.uint8),   # B
       (np.clip(S + 0.010 * sh + 0.004 * hi, 0, 1) * 255).astype(np.uint8),  # G
       (np.clip(S - 0.015 * sh + 0.03 * hi, 0, 1) * 255).astype(np.uint8)]   # R
_vy, _vx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.30 * np.clip(((_vx - W / 2) / (W * 0.78)) ** 2 + ((_vy - H / 2) / (H * 0.72)) ** 2, 0, 1)).astype(np.float32)[..., None]
def grade(img):
    return img          # the user wants the original colours: no LUT, no saturation change, no vignette
    u = np.clip(img, 0, 255).astype(np.uint8)
    out = cv2.merge([cv2.LUT(c, l) for c, l in zip(cv2.split(u), LUT)]).astype(np.float32)
    g = cv2.cvtColor(out.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]
    out = g + (out - g) * 0.88
    return out * VIG

def over(canvas, rgba):
    if rgba is None: return canvas
    a = rgba[..., 3:4].astype(np.float32) / 255
    if a.max() == 0: return canvas
    return canvas * (1 - a) + rgba[..., :3].astype(np.float32) * a
def gfx(layer, n):
    p = f'gfx/{layer}/{n:04d}.png'
    return cv2.imread(p, cv2.IMREAD_UNCHANGED) if os.path.exists(p) else None

FLASH = [(1.10, 0.75), (3.09, 0.38)]          # lookbook "camera flash" on the punch-in and the pull-back

def frame(n):
    t = n / FPS; si = cam.src_frame(t); img = src(si)
    # camera motion blur: average sub-frame crops while the camera is moving fast
    moving = 1.08 <= t < 1.40 or 3.07 <= t < 3.46
    ts = [t + (k + 0.5) / 6 * 0.5 / FPS - 0.25 / FPS for k in range(6)] if moving else [t]
    plate = sum(warp(img, M_of(s)) for s in ts) / len(ts)
    M = M_of(t); z = M[0, 0]
    if z > 1.25:                                   # restore crispness on the punch-in (source is 1080p)
        bl = cv2.GaussianBlur(plate, (0, 0), 1.2); plate = plate + (plate - bl) * 0.55
    plate = grade(plate)
    m = warp(matte_src(si), M, cv2.INTER_LINEAR)
    gray = cv2.cvtColor(np.clip(plate, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    m = np.clip((guided(gray, m) - 0.08) / 0.84, 0, 1)
    back = gfx('back', n)
    out = plate
    if back is not None and back[..., 3].max() > 0:
        bg = over(plate, back); m3 = m[..., None]; out = bg * (1 - m3) + plate * m3
    out = over(out, gfx('front', n))
    for ft, s in FLASH:
        k = (t - ft) * FPS
        if -0.5 <= k < 4.5:
            w = s * [1.0, 0.55, 0.3, 0.14, 0.05][int(round(k))]
            out = out * (1 - w) + 255 * w
    g = np.random.default_rng(n).normal(0, 3.0, (H // 2, W // 2)).astype(np.float32)
    out = out + cv2.resize(g, (W, H))[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    a, b, dst = int(sys.argv[1]), min(int(sys.argv[2]), cam.NOUT - 1), sys.argv[3]
    if dst.endswith('.png'): cv2.imwrite(dst, frame(a)); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    for n in range(a, b + 1): ff.stdin.write(frame(n).tobytes())
    ff.stdin.close(); ff.wait()
