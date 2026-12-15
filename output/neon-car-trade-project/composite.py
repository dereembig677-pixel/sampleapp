"""Reframe the 4K raw and composite the neon graphics (v2: 60 fps, stable framing, no grade).
usage: python3 composite.py raw.mp4 track.json gfx_dir out_video.mp4 [t_end]
Writes video only (audio is mixed separately).

Framing rules (after the user's notes on v1):
- one smooth scale curve per shot (no switching between "feet visible" / "feet hidden" modes -> no shake)
- head top always lands at about y=300, so the text band (y 750-1300) sits on the chest, never on the face
- scale is kept low (max 1.5x of the 4K source) and resampled with Lanczos/area -> the footage keeps its original detail
- no colour grade, no sharpening: the image looks like the file the user sent
- full 60 fps like the source
"""
import sys, json, subprocess, numpy as np, cv2
from scipy.ndimage import gaussian_filter1d, median_filter

RAW, TRACK, GFX, OUT = sys.argv[1:5]
T_END = float(sys.argv[5]) if len(sys.argv) > 5 else 24.0
FPS = 60; W, H = 1080, 1920; SW, SH = 2160, 3840; PX = 6.0   # proxy(360x640, 30 fps) -> source scale
N = int(round(T_END * FPS))

# shot boundaries in seconds (measured on the 60 fps raw: frames 196 / 458 (dissolve, hidden by a flash) / 646 / 986)
CUTS = [0.0, 196 / 60, 458 / 60, 646 / 60, 986 / 60, 1e9]
tr = json.load(open(TRACK))                       # 30 fps person track on the proxy
top = np.array([r['top'] if r else np.nan for r in tr], float)
bot = np.array([r['bot'] if r else np.nan for r in tr], float)
hx = np.array([r['hx'] if r else np.nan for r in tr], float)

TARGET_H = 1700.0           # wanted person height (head -> feet) in output px when the feet are visible
S_BASE_MAX = 1.15           # base framing never upscales more than this
S_MAX = 1.5                 # with punch-ins
HEAD_Y, PERSON_X = 300.0, 500.0
S_MIN = (W / SW) * 1.06

def shot_of(t):
    for j in range(len(CUTS) - 1):
        if CUTS[j] <= t < CUTS[j + 1]: return j
    return len(CUTS) - 2

s_arr = np.zeros(len(tr)); cx = np.zeros(len(tr)); ty = np.zeros(len(tr))
for j in range(len(CUTS) - 1):
    a = int(round(CUTS[j] * 30)); b = min(int(round(CUTS[j + 1] * 30)), len(tr))
    if a >= b: continue
    sl = slice(a, b); n = b - a
    t_ = median_filter(top[sl], 15, mode='nearest'); b_ = median_filter(bot[sl], 15, mode='nearest'); x_ = median_filter(hx[sl], 15, mode='nearest')
    ty_ = gaussian_filter1d(t_ * PX, 18, mode='nearest')
    # wanted scale only where the feet are clearly in frame; hold the nearest valid value elsewhere
    feet = b_ < 620
    want = np.full(n, np.nan)
    want[feet] = TARGET_H / np.maximum((b_[feet] - t_[feet]) * PX, 1)
    if np.isnan(want).all(): want[:] = S_MIN
    idx = np.arange(n); ok = ~np.isnan(want)
    want = np.interp(idx, idx[ok], want[ok])
    # smallest scale that still puts the head top at HEAD_Y (the crop can't go below the frame bottom)
    need = (H - HEAD_Y) / np.maximum(SH - ty_, 1)
    s = np.clip(np.maximum(want, need), S_MIN, S_BASE_MAX)
    s = gaussian_filter1d(s, 30, mode='nearest')           # ~1 s smoothing -> reads as a slow camera move
    s = np.maximum(s, gaussian_filter1d(need, 30, mode='nearest'))
    s_arr[sl] = s
    cx[sl] = gaussian_filter1d(x_ * PX, 20, mode='nearest')
    ty[sl] = ty_

def track_at(t):
    """interpolate the 30 fps track at time t without crossing a cut"""
    j = shot_of(t); a = int(round(CUTS[j] * 30)); b = min(int(round(CUTS[j + 1] * 30)), len(tr)) - 1
    k = min(max(t * 30, a), b); k0 = int(np.floor(k)); k1 = min(k0 + 1, b); f = k - k0
    return tuple((1 - f) * arr[k0] + f * arr[k1] for arr in (s_arr, cx, ty))

# ---- punch-in zoom system (multiplier on the base framing), anchored on the face
def eo(p): p = min(max(p, 0), 1); return 1 - (1 - p) ** 3
def eio(p): p = min(max(p, 0), 1); return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2
def ramp(t, t0, dur, a, b): return a + (b - a) * eo((t - t0) / dur)
def zoom(t):
    if t < 0.40: return ramp(t, 0, 0.40, 1.22, 1.0)
    if 5.05 <= t < 7.633: return ramp(t, 5.05, 0.40, 1.0, 1.22)
    if 9.27 <= t < 10.767: return ramp(t, 9.27, 0.30, 1.0, 1.22)
    if 12.86 <= t < 13.30: return ramp(t, 12.86, 0.33, 1.0, 1.15)
    if 13.30 <= t < 13.90: return 1.15 + (1.0 - 1.15) * eio((t - 13.30) / 0.5)
    if 15.62 <= t < 16.433: return ramp(t, 15.62, 0.30, 1.0, 1.22)
    if t >= 21.80: return ramp(t, 21.80 + 1 / FPS, 0.5, 1.32, 1.18)   # snap zoom then ease out, held to the end
    return 1.0
def drift(t):
    """slow continuous push-in (+4% over each shot) so the picture is never static"""
    j = shot_of(t); a = CUTS[j]; b = min(CUTS[j + 1], T_END)
    return 1 + 0.04 * min(max((t - a) / max(b - a, 1e-3), 0), 1)
SNAP = {int(round(21.80 * FPS)), int(round(21.80 * FPS)) + 1}

def crop(src, s, ax_src, ay_src, ax_out, ay_out):
    x0 = min(max(ax_src - ax_out / s, 0), SW - W / s); y0 = min(max(ay_src - ay_out / s, 0), SH - H / s)
    if s <= 1:   # downscale: cut the region, then area-resample (no aliasing, keeps detail)
        xi, yi = int(np.floor(x0)), int(np.floor(y0)); wi, hi = int(np.ceil(W / s)) + 2, int(np.ceil(H / s)) + 2
        roi = src[yi:min(yi + hi, SH), xi:min(xi + wi, SW)]
        Ms = np.float32([[s, 0, -(x0 - xi) * s], [0, s, -(y0 - yi) * s]])
        return cv2.warpAffine(roi, Ms, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE), x0
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE), x0

if __name__ == '__main__':
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', RAW, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                           stdout=subprocess.PIPE, bufsize=SW * SH * 3)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-tune', 'film', '-pix_fmt', 'yuv420p',
                            '-color_primaries', 'bt470bg', '-color_trc', 'smpte170m', '-colorspace', 'bt470bg', OUT], stdin=subprocess.PIPE)
    shift_prev = None
    for i in range(N):
        buf = dec.stdout.read(SW * SH * 3)
        if len(buf) < SW * SH * 3: break
        src = np.frombuffer(buf, np.uint8).reshape(SH, SW, 3)
        t = i / FPS
        s0, pcx, pty = track_at(t); z = zoom(t) * drift(t); s = min(s0 * z, S_MAX)
        ax_src, ay_src = pcx, pty + 0.07 * (TARGET_H / s0)        # face point, just below the head top
        ax_out, ay_out = PERSON_X, HEAD_Y + 0.07 * TARGET_H
        frame, x0 = crop(src, s, ax_src, ay_src, ax_out, ay_out)
        if i in SNAP:   # motion-blurred snap frames (zoom blur)
            zs = np.linspace(1.0, 1.32, 6) if i == min(SNAP) else np.linspace(1.32, 1.29, 3)
            acc = np.zeros_like(frame, np.float32)
            for zz in zs: acc += crop(src, s0 * zz, ax_src, ay_src, ax_out, ay_out)[0]
            frame = (acc / len(zs)).astype(np.uint8)
        # graphics layer follows the speaker sideways (slowly, clamped so the text stays in the safe zone)
        px_out = (pcx - x0) * s
        shift = float(np.clip(px_out - PERSON_X, -70, 50))
        if shift_prev is None or shot_of(t) != shot_of((i - 1) / FPS): shift_prev = shift
        shift = shift_prev + (shift - shift_prev) * 0.06; shift_prev = shift
        g = cv2.imread(f'{GFX}/{i:04d}.png', cv2.IMREAD_UNCHANGED)
        if g is not None:
            if abs(shift) > 0.25:
                g = cv2.warpAffine(g, np.float32([[1, 0, shift], [0, 1, 0]]), (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
            a = g[..., 3:4].astype(np.float32) / 255.0
            frame = (g[..., :3].astype(np.float32) * a + frame.astype(np.float32) * (1 - a) + 0.5).astype(np.uint8)
        enc.stdin.write(frame.tobytes())
        if i % 120 == 0: print(f'{t:5.1f}s  s0={s0:.2f} z={z:.2f} shift={shift:.0f}', flush=True)
    enc.stdin.close(); enc.wait(); dec.kill()
    print('done', i + 1, 'frames')
