"""v2 compositor: grade + light + slow zooms + glass blur + graphics + TV glitch / smooth transitions + letterbox.
usage: python composite.py <raw.mp4> <gfxdir> <outdir> <worker> <nworkers>
       python composite.py <raw.mp4> <prevdir> <outdir> preview <t1> <t2> ...   (single frames, gfx from preview.js)
"""
import sys, os, json, math, subprocess
import numpy as np, cv2

RAW, GFX, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PREVIEW = sys.argv[4] == 'preview'
W, H, FPS, SW, SH = 1920, 1080, 30, 1080, 608
EDL = json.load(open('edl.json')); META = json.load(open('meta.json'))
TOTAL = META['total']; END_HOLD = 3.5
NF = math.ceil((TOTAL + END_HOLD) * FPS)
GLITCH = [round(t * FPS) for t in META['glitch']]
SMOOTH = [round(t * FPS) for t in META['smooth']]
FACE_RAW = META['face_raw']; LB0, LB1 = META['letterbox']

GRADE = ("eq=contrast=1.08:saturation=1.12:gamma=0.98,"
         "colorbalance=rs=-0.03:bs=0.035:rh=0.025:gh=0.008:bh=-0.03,"
         "curves=all='0/0.015 0.25/0.24 0.5/0.5 0.8/0.81 1/0.965'")
# cinematic intro: softer contrast roll-off, teal shadows / warm highlights, a touch less saturation
GRADE_CINE = ("eq=contrast=1.06:saturation=0.98:gamma=0.97,"
              "colorbalance=rs=-0.06:gs=0.0:bs=0.06:rm=0.01:bm=-0.01:rh=0.05:gh=0.015:bh=-0.05,"
              "curves=all='0/0.035 0.2/0.19 0.5/0.5 0.82/0.84 1/0.95'")

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r_v = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = (1 - 0.16 * np.clip((r_v - 0.55) / 0.9, 0, 1) ** 1.6).astype(np.float32)
VIG_C = (1 - 0.30 * np.clip((r_v - 0.45) / 0.9, 0, 1) ** 1.4).astype(np.float32)   # stronger for the intro
def face_map(cx, cy, vig):
    r = ((xx - cx * W) / (0.24 * W)) ** 2 + ((yy - cy * H) / (0.30 * H)) ** 2
    return (vig * (1 + 0.11 * np.exp(-r))).astype(np.float32)
MAPS = {}
LUTS = {round(g, 2): np.clip(((np.arange(256) / 255.0) ** g) * 255, 0, 255).astype(np.uint8) for g in np.arange(0.60, 1.001, 0.01)}
def smooth(p): p = min(1, max(0, p)); return p * p * (3 - 2 * p)

def zoom_at(e, rt):
    k = e['zk']
    if len(k) == 1 or rt <= k[0][0]: return k[0][1]
    for (t0, z0), (t1, z1) in zip(k, k[1:]):
        if rt <= t1: return z0 + (z1 - z0) * smooth((rt - t0) / (t1 - t0))
    return k[-1][1]

def zoom_frame(img, z, cx, cy):
    cw, ch = SW / z, SH / z
    x0 = min(max(cx * SW - cw / 2, 0), SW - cw); y0 = min(max(cy * SH - ch / 2, 0), SH - ch)
    s = W / cw
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

def over(base, png):
    a = png[..., 3:4].astype(np.float32) / 255.0
    return base * (1 - a) + png[..., :3].astype(np.float32) * a

def frosted(base):
    s = cv2.resize(base, (480, 270), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), 7)
    s = cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR)
    return s * 0.80 + 8

RNG = np.random.default_rng(7)
GRAIN = [RNG.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(8)]

def tv_glitch(img, d, f):
    """multi-colour analogue TV glitch, d = frames from the cut (-4..6)"""
    k = max(0.0, 1 - abs(d - 0.5) / 5.5)
    if k <= 0: return img
    rng = np.random.default_rng(f * 7 + 3)
    out = img.copy()
    a = int(34 * k)
    out[..., 2] = np.roll(img[..., 2], a, axis=1)                 # R right
    out[..., 1] = np.roll(img[..., 1], -a // 2, axis=0)           # G up
    out[..., 0] = np.roll(img[..., 0], -a, axis=1)                # B left
    for _ in range(int(4 + 8 * k)):                               # torn horizontal slices
        y0 = int(rng.integers(0, H - 80)); hh = int(rng.integers(6, 80)); dx = int(rng.integers(-140, 140) * k)
        out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], dx, axis=1)
    cols = np.array([[255, 0, 255], [255, 255, 0], [0, 255, 0], [0, 0, 255], [0, 255, 255], [255, 0, 0]], np.float32)  # BGR
    for _ in range(int(2 + 5 * k)):                               # colour bands (magenta/cyan/green/yellow...)
        y0 = int(rng.integers(0, H - 40)); hh = int(rng.integers(4, 40))
        out[y0:y0 + hh] = out[y0:y0 + hh] * (1 - 0.45 * k) + cols[rng.integers(0, 6)] * 0.45 * k
    if abs(d) <= 1:                                               # SMPTE-like colour bars flash on the cut frame
        bars = np.zeros((H, W, 3), np.float32); bw = W // 7
        for i, c in enumerate([[192, 192, 192], [0, 192, 192], [192, 192, 0], [0, 192, 0], [192, 0, 192], [0, 0, 192], [192, 0, 0]]):
            bars[:, i * bw:(i + 1) * bw] = c
        out = out * 0.72 + bars * 0.28
    out[::3] *= 1 - 0.25 * k                                      # scanlines
    noise = np.repeat(np.repeat(GRAIN[f % 8], 2, 0), 2, 1)[..., None]
    return out + noise * 18 * k

def smooth_trans(img, d):
    k = max(0.0, 1 - abs(d) / 9.0) ** 2
    if k <= 0.01: return img
    z = 1 + 0.05 * k
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
    img = cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    s = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), 0.1 + 7 * k)
    return cv2.resize(s, (W, H)) * (1 + 0.10 * k)

def letterbox(img, f):
    t = f / FPS
    if t > LB1 + 0.8: return img
    p = 1.0 if t < LB1 else 1 - (1 - math.pow(2, -10 * (t - LB1) / 0.8))
    h = int(round(124 * p))
    if h > 0: img[:h] = 0; img[H - h:] = 0
    return img

def entry_of(f):
    for i, e in enumerate(EDL):
        if round(e['o_in'] * FPS) <= f < round(e['o_out'] * FPS): return i
    return len(EDL) - 1

def process(f, img, e, state, gfx):
    """img: graded native-size source frame (or None for the end hold)"""
    if img is not None:
        raw_t = e['v_in'] + (f - round(e['o_in'] * FPS)) / FPS
        cine = e['look'] == 'cine'
        fr = zoom_frame(img, zoom_at(e, raw_t), e['cx'], e['cy'])
        L = float(cv2.resize(img, (64, 36)).mean())
        state['ema'] = L if state.get('ema') is None else state['ema'] * 0.85 + L * 0.15
        g = 1.0 - 0.36 * min(1.0, max(0.0, (78 - state['ema']) / 45))
        if g < 0.995: fr = cv2.LUT(fr, LUTS[round(max(0.6, g), 2)])
        vig = VIG_C if cine else VIG
        if e['kind'] == 'face' or any(a <= raw_t < b for a, b in FACE_RAW):
            fc = (e['cx'], e['cy']) if e['kind'] == 'face' else (0.5, 0.45)
            if any(a <= raw_t < b for a, b in FACE_RAW):
                key = (fc, cine)
                if key not in MAPS: MAPS[key] = face_map(*fc, vig)
                base = fr.astype(np.float32) * MAPS[key][..., None]
            else: base = fr.astype(np.float32) * vig[..., None]
        else:
            base = fr.astype(np.float32) * vig[..., None]
        if cine:
            gr = np.repeat(np.repeat(GRAIN[f % 8], 2, 0), 2, 1)
            base = base + gr[..., None] * 3.2
        state['last'] = base
    else:
        q = min(1.0, (f - round(TOTAL * FPS)) / 18)
        base = cv2.GaussianBlur(state['last'], (0, 0), 1 + 14 * q) * (1 - 0.3 * q)
    for T in SMOOTH:
        if -9 <= f - T <= 9: base = smooth_trans(base, f - T)
    if f < 12: base = base * (f / 12)                                # fade in from black
    out = base
    gm = gfx('glass', f)
    if gm is not None and gm[..., 3].any():
        m = gm[..., 3:4].astype(np.float32) / 255.0
        out = out * (1 - m) + frosted(out) * m
    fr_ = gfx('front', f)
    if fr_ is not None: out = over(out, fr_)
    for T in GLITCH:
        if -4 <= f - T <= 6: out = tv_glitch(out, f - T, f)
    out = letterbox(out, f)
    return np.clip(out, 0, 255).astype(np.uint8)

def decode_one(rt, look):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{rt:.3f}', '-i', RAW, '-frames:v', '1', '-vf', GRADE_CINE if look == 'cine' else GRADE,
           '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    a = np.frombuffer(subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout, np.uint8)
    return a[:SW * SH * 3].reshape(SH, SW, 3).copy()

if PREVIEW:
    os.makedirs(OUT, exist_ok=True)
    for ts in sys.argv[5:]:
        t = float(ts); f = round(t * FPS); e = EDL[entry_of(f)]
        rt = e['v_in'] + t - e['o_in']
        img = decode_one(rt, e['look']) if t < TOTAL else None
        st = {}
        if img is None: st['last'] = process(f - 1, decode_one(EDL[-1]['v_out'] - 0.6, 'std'), EDL[-1], {}, lambda l, f: None).astype(np.float32)
        def gp(layer, ff, ts=ts):
            p = f'{GFX}/{float(ts):.2f}_{layer}.png'
            return cv2.imread(p, cv2.IMREAD_UNCHANGED) if os.path.exists(p) else None
        cv2.imwrite(f'{OUT}/p_{float(ts):07.2f}.jpg', process(f, img, e, st, gp), [cv2.IMWRITE_JPEG_QUALITY, 88])
    sys.exit(0)

WI, WN = int(sys.argv[4]), int(sys.argv[5])
def gfx(layer, f):
    p = f'{GFX}/{layer}/{f:05d}.png'
    return cv2.imread(p, cv2.IMREAD_UNCHANGED) if os.path.exists(p) else None

fa, fb = NF * WI // WN, NF * (WI + 1) // WN
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
                        '-threads', '2', f'{OUT}/part_{WI:02d}.mp4'], stdin=subprocess.PIPE)
FSZ = SW * SH * 3
f = fa; state = {}
if fa >= round(TOTAL * FPS):   # this worker starts inside the end hold: prime the last frame
    e = EDL[-1]; state['last'] = process(fa - 1, decode_one(e['v_out'] - 0.6, 'std'), e, {}, lambda l, f: None).astype(np.float32)
while f < fb:
    i = entry_of(f); e = EDL[i]
    e_a, e_b = round(e['o_in'] * FPS), round(e['o_out'] * FPS)
    if f >= e_b:  # end hold
        enc.stdin.write(process(f, None, e, state, gfx).tobytes()); f += 1; continue
    stop = min(fb, e_b)
    t0 = e['v_in'] + (f - e_a) / FPS
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', RAW, '-frames:v', str(stop - f),
                            '-vf', f"fps={FPS},{GRADE_CINE if e['look'] == 'cine' else GRADE}", '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                           stdout=subprocess.PIPE)
    last = None
    while f < stop:
        buf = dec.stdout.read(FSZ)
        img = np.frombuffer(buf, np.uint8).reshape(SH, SW, 3) if len(buf) == FSZ else last
        last = img
        enc.stdin.write(process(f, img, e, state, gfx).tobytes()); f += 1
        if (f - fa) % 900 == 0: print(f'worker {WI}: {f - fa}/{fb - fa}', flush=True)
    dec.stdout.close(); dec.wait()
enc.stdin.close(); enc.wait()
print(f'worker {WI} done {fb - fa}')
