"""Reframe the 4K raw (person-tracked crop + punch-in zoom system) and composite the neon graphics.
usage: python3 composite.py raw.mp4 track.json gfx_dir out_video.mp4 [t_end]
Writes video only (audio is mixed separately in mix_audio.py)."""
import sys, json, subprocess, numpy as np, cv2
from scipy.ndimage import gaussian_filter1d, median_filter

RAW, TRACK, GFX, OUT = sys.argv[1:5]
T_END = float(sys.argv[5]) if len(sys.argv) > 5 else 23.2
FPS = 30; W, H = 1080, 1920; SW, SH = 2160, 3840; PX = 6.0   # proxy(360x640) -> source scale
N = int(round(T_END * FPS))

# ---- shots (output frame indices); the raw has a baked dissolve at 7.50-7.77 -> boundary 229 (hidden by a flash)
SHOTS = [(0, 98), (98, 229), (229, 323), (323, 493), (493, 10_000)]
tr = json.load(open(TRACK))
top = np.array([r['top'] if r else np.nan for r in tr], float)
bot = np.array([r['bot'] if r else np.nan for r in tr], float)
hx = np.array([r['hx'] if r else np.nan for r in tr], float)

TARGET_H = 2000.0          # person height (head top -> feet) in output px (knee-up framing)
S_MAX = 2.0                # never upscale the 4K source more than 2x
HEAD_Y, PERSON_X = 300.0, 500.0
S_MIN = (W / SW) * 1.12    # never show the full width: small base push-in

s_arr = np.zeros(len(tr)); cx = np.zeros(len(tr)); ty = np.zeros(len(tr))
for a, b in SHOTS:
    b = min(b, len(tr)); sl = slice(a, b)
    t_ = median_filter(top[sl], 9, mode='nearest'); b_ = median_filter(bot[sl], 9, mode='nearest'); x_ = median_filter(hx[sl], 9, mode='nearest')
    hgt = (b_ - t_) * PX
    feet = b_ < 630
    s = np.where(feet, TARGET_H / np.maximum(hgt, 1), S_MIN)
    s = np.maximum(s, S_MIN)
    s = gaussian_filter1d(s, 14, mode='nearest')
    s_arr[sl] = s
    cx[sl] = gaussian_filter1d(x_ * PX, 6, mode='nearest')
    ty[sl] = gaussian_filter1d(t_ * PX, 6, mode='nearest')

# ---- punch-in zoom system (multiplier on the base framing), anchored on the face
def eo(p): p = min(max(p, 0), 1); return 1 - (1 - p) ** 3
def ramp(t, t0, frames, a, b): return a + (b - a) * eo((t - t0) * FPS / frames)
def zoom(t):
    if t < 0.40: return ramp(t, 0, 12, 1.28, 1.0)
    if 5.05 <= t < 7.633: return ramp(t, 5.05, 12, 1.0, 1.28)
    if 9.27 <= t < 10.767: return ramp(t, 9.27, 9, 1.0, 1.28)
    if 12.86 <= t < 13.30: return ramp(t, 12.86, 10, 1.0, 1.20)
    if 13.30 <= t < 13.90: return ramp(t, 13.30, 15, 1.20, 1.0)
    if 15.62 <= t < 16.433: return ramp(t, 15.62, 9, 1.0, 1.28)
    if t >= 21.80: return ramp(t, 21.80 + 1 / FPS, 15, 1.42, 1.25)   # snap zoom then ease out, held to the end
    return 1.0
SNAP_BLUR = {int(round(21.80 * FPS))}

# ---- light grade: slightly cool, a touch of contrast
lut = np.clip(((np.arange(256) / 255.0 - .5) * 1.06 + .5) * 255, 0, 255).astype(np.uint8)
def grade(img):
    img = cv2.LUT(img, lut).astype(np.float32)
    img[..., 0] *= 1.03; img[..., 2] *= 0.985
    return np.clip(img, 0, 255).astype(np.uint8)

dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', RAW, '-vf', 'fps=30', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                       stdout=subprocess.PIPE, bufsize=SW * SH * 3)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
shift_prev = 0.0
for i in range(N):
    buf = dec.stdout.read(SW * SH * 3)
    if len(buf) < SW * SH * 3: break
    src = np.frombuffer(buf, np.uint8).reshape(SH, SW, 3)
    t = i / FPS; k = min(i, len(tr) - 1)
    s0 = min(s_arr[k], S_MAX / 1.0); z = zoom(t); s = min(s0 * z, S_MAX)
    # base crop: head top -> HEAD_Y, person -> PERSON_X ; zoom anchored at the face point
    ax_src, ay_src = cx[k], ty[k] + 0.07 * (TARGET_H / s0)   # face point ~ just below the head top
    ax_out, ay_out = PERSON_X, HEAD_Y + 0.07 * TARGET_H
    x0 = ax_src - ax_out / s; y0 = ay_src - ay_out / s
    x0 = min(max(x0, 0), SW - W / s); y0 = min(max(y0, 0), SH - H / s)
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    frame = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    if i in SNAP_BLUR:   # motion-blurred snap frame
        acc = np.zeros_like(frame, np.float32)
        for zz in np.linspace(1.0, 1.42, 6):
            ss = s0 * zz; xx = min(max(ax_src - ax_out / ss, 0), SW - W / ss); yy = min(max(ay_src - ay_out / ss, 0), SH - H / ss)
            acc += cv2.warpAffine(src, np.float32([[ss, 0, -xx * ss], [0, ss, -yy * ss]]), (W, H), flags=cv2.INTER_AREA)
        frame = (acc / 6).astype(np.uint8)
    if s > 1.3:  # gentle unsharp on upscaled frames
        bl = cv2.GaussianBlur(frame, (0, 0), 1.2); frame = cv2.addWeighted(frame, 1.35, bl, -0.35, 0)
    frame = grade(frame)
    # where the person actually is in the output (graphics follow the chest a little)
    px_out = (cx[k] - x0) * s
    shift = float(np.clip(px_out - PERSON_X, -90, 60)); shift = shift_prev + (shift - shift_prev) * 0.25; shift_prev = shift
    g = cv2.imread(f'{GFX}/{i:04d}.png', cv2.IMREAD_UNCHANGED)
    if g is not None:
        if abs(shift) > 0.5:
            g = cv2.warpAffine(g, np.float32([[1, 0, shift], [0, 1, 0]]), (W, H), borderValue=(0, 0, 0, 0))
        a = g[..., 3:4].astype(np.float32) / 255.0
        frame = (g[..., :3].astype(np.float32) * a + frame.astype(np.float32) * (1 - a)).astype(np.uint8)
    enc.stdin.write(frame.tobytes())
    if i % 60 == 0: print(f'{t:5.1f}s  s={s0:.2f} z={z:.2f}', flush=True)
enc.stdin.close(); enc.wait(); dec.kill()
print('done', i + 1, 'frames')
