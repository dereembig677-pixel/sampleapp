"""Composite the final picture: grade + relight + zooms + roto + transitions + graphics overlays.
usage: python composite.py <raw.mp4> <gfxdir> <outdir> <worker> <nworkers>
"""
import sys, os, json, math, subprocess
import numpy as np, cv2

RAW, GFX, OUT, WI, WN = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
W, H, FPS, SW, SH = 1920, 1080, 30, 1080, 608
EDL = json.load(open('edl.json')); META = json.load(open('meta.json'))
TOTAL = META['total']; END_HOLD = 3.5
NF = math.ceil((TOTAL + END_HOLD) * FPS)
TRANS = [round(t * FPS) for t in META['trans']]
FACE_RAW = META['face_raw']

GRADE = ("eq=contrast=1.08:saturation=1.15:gamma=0.98,"
         "colorbalance=rs=-0.03:bs=0.035:rh=0.025:gh=0.008:bh=-0.03,"
         "curves=all='0/0.015 0.25/0.24 0.5/0.5 0.8/0.81 1/0.965'")

def decode(t0, n):
    """decode n frames starting at source time t0, graded, native size, BGR"""
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', RAW, '-frames:v', str(n), '-vf', f'fps={FPS},{GRADE}',
           '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    p = subprocess.run(cmd, stdout=subprocess.PIPE, check=True)
    a = np.frombuffer(p.stdout, np.uint8)
    k = a.size // (SW * SH * 3)
    fr = a[:k * SW * SH * 3].reshape(k, SH, SW, 3)
    if k < n: fr = np.concatenate([fr, np.repeat(fr[-1:], n - k, 0)])
    return fr.copy()

# lighting maps
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r_v = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = (1 - 0.16 * np.clip((r_v - 0.55) / 0.9, 0, 1) ** 1.6).astype(np.float32)
def face_map(cx, cy):
    r = ((xx - cx * W) / (0.24 * W)) ** 2 + ((yy - cy * H) / (0.30 * H)) ** 2
    return (VIG * (1 + 0.11 * np.exp(-r))).astype(np.float32)
FACE_MAPS = {}

def lut_gamma(g):
    return np.clip(((np.arange(256) / 255.0) ** g) * 255, 0, 255).astype(np.uint8)
LUTS = {round(g, 2): lut_gamma(g) for g in np.arange(0.60, 1.001, 0.01)}

def ease_io(p): return p * p * (3 - 2 * p)

def zoom_frame(img, z, cx, cy):
    cw, ch = SW / z, SH / z
    x0 = min(max(cx * SW - cw / 2, 0), SW - cw); y0 = min(max(cy * SH - ch / 2, 0), SH - ch)
    s = W / cw
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def over(base, png):
    a = png[..., 3:4].astype(np.float32) / 255.0
    return (base.astype(np.float32) * (1 - a) + png[..., :3].astype(np.float32) * a)

_rembg = None
def matte(img):
    global _rembg
    if _rembg is None:
        import onnxruntime as ort
        from rembg import new_session
        so = ort.SessionOptions(); so.intra_op_num_threads = 1
        _rembg = new_session('u2net_human_seg', sess_opts=so)
    from rembg import remove
    from PIL import Image
    small = cv2.resize(img, (768, 432))
    m = np.array(remove(Image.fromarray(small[..., ::-1]), session=_rembg, only_mask=True))
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    m = cv2.GaussianBlur(m, (0, 0), 2.5).astype(np.float32) / 255.0
    return m[..., None]

def gfx(layer, f):
    p = f'{GFX}/{layer}/{f:05d}.png'
    return cv2.imread(p, cv2.IMREAD_UNCHANGED) if os.path.exists(p) else None

# ---- split work: contiguous EDL entries balanced by duration
spans = []
for i, e in enumerate(EDL):
    a, b = round(e['o_in'] * FPS), round(e['o_out'] * FPS)
    spans.append((i, a, b))
spans[-1] = (spans[-1][0], spans[-1][1], NF)  # last entry also renders the end hold
tot = sum(b - a for _, a, b in spans); per = tot / WN
groups = [[] for _ in range(WN)]; acc = 0
for s in spans:
    g = min(WN - 1, int(acc / per)); groups[g].append(s); acc += s[2] - s[1]
mine = groups[WI]
if not mine: sys.exit(0)

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                        '-threads', '2', f'{OUT}/part_{WI:02d}.mp4'], stdin=subprocess.PIPE)
last_base = None; done = 0
for idx, fa, fb in mine:
    e = EDL[idx]
    seg_frames = round(e['o_out'] * FPS) - fa
    src = decode(e['v_in'], max(1, seg_frames))
    # B-roll inserts (promise segment): replace 0.65 s windows with frames from elsewhere
    if e['tag'] == 'promise':
        ins = [(47.15, 112.0), (47.80, 516.0), (48.45, 268.2), (49.10, 236.5)]
        for rt, s0 in ins:
            k0 = round((rt - e['v_in']) * FPS); n = round(0.65 * FPS)
            if 0 <= k0 < seg_frames:
                src[k0:k0 + n] = decode(s0, n)[:max(0, min(n, seg_frames - k0))]
    ema = None
    z0, z1, cx, cy = e['zoom']
    for f in range(fa, fb):
        k = f - fa
        if k < seg_frames:
            img = src[k]
            raw_t = e['v_in'] + k / FPS
            p = ease_io(k / max(1, seg_frames - 1))
            z = z0 + (z1 - z0) * p
            fr = zoom_frame(img, z, cx, cy)
            # adaptive lighting for dark shots (pedal cam / footwell)
            L = float(cv2.resize(img, (64, 36)).mean())
            ema = L if ema is None else ema * 0.85 + L * 0.15
            g = 1.0 - 0.36 * min(1.0, max(0.0, (78 - ema) / 45))
            if g < 0.995: fr = cv2.LUT(fr, LUTS[round(max(0.6, g), 2)])
            is_face = e['kind'] == 'face' and any(a <= raw_t < b for a, b in FACE_RAW) and not (
                e['tag'] == 'promise' and any(rt <= raw_t < rt + 0.65 for rt in (47.15, 47.80, 48.45, 49.10)))
            if is_face:
                key = (cx, cy)
                if key not in FACE_MAPS: FACE_MAPS[key] = face_map(cx, cy)
                base = fr.astype(np.float32) * FACE_MAPS[key][..., None]
            else:
                base = fr.astype(np.float32) * VIG[..., None]
            last_base = base
        else:
            # end hold: last frame, progressively blurred and darker
            q = min(1.0, (f - fa - seg_frames) / 18)
            base = cv2.GaussianBlur(last_base, (0, 0), 1 + 14 * q) * (1 - 0.25 * q)
        # glitch / RGB-split transition around chapter cuts
        for T in TRANS:
            d = f - T
            if -2 <= d <= 6:
                amt = int(22 * (1 - abs(d) / 7))
                if amt > 0:
                    b = base.copy()
                    b[..., 2] = np.roll(base[..., 2], amt, axis=1)
                    b[..., 0] = np.roll(base[..., 0], -amt, axis=1)
                    if d in (0, 1):  # slice displacement
                        rng = np.random.default_rng(f)
                        for _ in range(6):
                            y0 = int(rng.integers(0, H - 60)); hh = int(rng.integers(10, 60)); dx = int(rng.integers(-60, 60))
                            b[y0:y0 + hh] = np.roll(b[y0:y0 + hh], dx, axis=1)
                    base = b * (1.0 + 0.08 * (1 - abs(d) / 7))
        out = base
        back = gfx('back', f)
        if back is not None:
            m = matte(np.clip(base, 0, 255).astype(np.uint8))
            out = over(out, back) * (1 - m) + base * m
        front = gfx('front', f)
        if front is not None: out = over(out, front)
        enc.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes())
        done += 1
        if done % 600 == 0: print(f'worker {WI}: {done} frames', flush=True)
enc.stdin.close(); enc.wait()
print(f'worker {WI} done {done}')
