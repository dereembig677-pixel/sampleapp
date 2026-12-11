"""v3 compositor (reference-22 style). NO colour grade, NO relight / vignette / gamma: source colours as shot.
Adds: pink duotone roto hook, zoom-blur out of the hook, background blur for comment cards, floating rounded
video card (PiP), warm light-leak flashes, graphics overlays, short fade-out.
usage: python composite3.py <raw.mp4> <gfxdir> <outdir> <worker> <nworkers>
       python composite3.py <raw.mp4> <prevdir> <outdir> preview <t1> <t2> ...
"""
import sys, os, json, math, subprocess
import numpy as np, cv2

RAW, GFX, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
PREVIEW = sys.argv[4] == 'preview'
W, H, FPS, SW, SH = 1920, 1080, 30, 1080, 608
EDL = json.load(open('edl3.json')); META = json.load(open('meta3.json'))
TOTAL = META['total']; TAIL = 1.2
NF = math.ceil((TOTAL + TAIL) * FPS)
H0, H1 = [round(v * FPS) for v in META['hook']]
LEAK = [round(v * FPS) for v in META['leak']]

def zoom_frame(img, z, cx, cy):
    cw, ch = SW / z, SH / z
    x0 = min(max(cx * SW - cw / 2, 0), SW - cw); y0 = min(max(cy * SH - ch / 2, 0), SH - ch)
    s = W / cw
    return cv2.warpAffine(img, np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def over(base, png):
    a = png[..., 3:4].astype(np.float32) / 255.0
    return base * (1 - a) + png[..., :3].astype(np.float32) * a
def fastblur(img, sigma):
    s = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(s, (0, 0), max(0.1, sigma / 4)), (W, H), interpolation=cv2.INTER_LINEAR)

_rembg = None
def matte(img):
    global _rembg
    from rembg import remove, new_session
    from PIL import Image
    if _rembg is None:
        import onnxruntime as ort
        so = ort.SessionOptions(); so.intra_op_num_threads = 2
        _rembg = new_session('u2net_human_seg', sess_opts=so)
    small = cv2.resize(img, (768, 432))
    m = np.array(remove(Image.fromarray(small[..., ::-1]), session=_rembg, only_mask=True))
    m = cv2.GaussianBlur(cv2.resize(m, (W, H)), (0, 0), 2.0).astype(np.float32) / 255.0
    return m[..., None]

DARK = np.array([58, 0, 64], np.float32); LIGHT = np.array([236, 140, 255], np.float32)   # BGR magenta duotone
def duotone(img):
    L = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    L = np.clip((L - 0.12) * 1.25, 0, 1)[..., None]
    return DARK * (1 - L) + LIGHT * L

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
LEAKMAP = np.exp(-(((xx - 0.18 * W) / (0.55 * W)) ** 2 + ((yy - 0.25 * H) / (0.7 * H)) ** 2))[..., None]
LEAKCOL = np.array([40, 150, 255], np.float32)   # warm orange (BGR)
def leak(img, k):
    l = LEAKMAP * LEAKCOL * k
    return 255 - (255 - img) * (255 - l) / 255

def ramp(t, t0, t1, a=0.25):
    return min(1.0, max(0.0, (t - t0) / a)) * min(1.0, max(0.0, (t1 - t) / a))
def ease(p): p = min(1, max(0, p)); return 1 - math.pow(2, -10 * p) if p < 1 else 1.0

PIPMASK = {}
def pip_card(base, img, t, t0, t1, cx, cy, z):
    bw, bh = 1100, 620
    p_in = ease((t - t0) / 0.35); p_out = min(1, max(0, (t1 - t) / 0.3))
    s = (0.85 + 0.15 * p_in) * (0.92 + 0.08 * p_out); a = min(p_in, p_out)
    if a <= 0: return base
    card = cv2.resize(zoom_frame(img, z, cx, cy), (int(bw * s), int(bh * s)), interpolation=cv2.INTER_AREA).astype(np.float32)
    ch, cw = card.shape[:2]
    key = (cw, ch)
    if key not in PIPMASK:
        m = np.zeros((ch, cw), np.uint8); r = int(36 * s)
        cv2.rectangle(m, (r, 0), (cw - r, ch), 255, -1); cv2.rectangle(m, (0, r), (cw, ch - r), 255, -1)
        for px, py in ((r, r), (cw - r, r), (r, ch - r), (cw - r, ch - r)): cv2.circle(m, (px, py), r, 255, -1, cv2.LINE_AA)
        PIPMASK[key] = cv2.GaussianBlur(m, (0, 0), 0.8).astype(np.float32)[..., None] / 255
    m = PIPMASK[key] * a
    x0, y0 = 960 - cw // 2, 470 - ch // 2
    sh = np.zeros((H, W, 1), np.float32); sh[y0 + 18:y0 + 18 + ch, x0:x0 + cw] = m
    base = base * (1 - 0.55 * cv2.GaussianBlur(sh, (0, 0), 26)[..., None])
    roi = base[y0:y0 + ch, x0:x0 + cw]
    base[y0:y0 + ch, x0:x0 + cw] = roi * (1 - m) + card * m
    return base

def entry_of(f):
    for i, e in enumerate(EDL):
        if round(e['o_in'] * FPS) <= f < round(e['o_out'] * FPS): return i
    return len(EDL) - 1

def process(f, img, e, state, gfx):
    t = f / FPS
    if img is not None:
        if e['mode'] == 'hook':
            subj = zoom_frame(img, e['z'], e['cx'], e['cy']).astype(np.float32)
            k = f - H0; zb = 1.45 + 0.35 * max(0, 1 - k / 5)          # entry: pink bg zooms in from closer
            bg = duotone(fastblur(zoom_frame(img, zb, e['cx'], e['cy']).astype(np.float32), 10))
            out = bg
            back = gfx('back', f)
            if back is not None: out = over(out, back)
            m = matte(subj.astype(np.uint8))
            if k < 3: m = m * (k / 3)
            base = out * (1 - m) + subj * m
        else:
            fr = zoom_frame(img, e['z'], e['cx'], e['cy']).astype(np.float32)
            d = f - H1
            if 0 <= d < 8:                                            # zoom-blur out of the hook
                q = (1 - d / 8) ** 2
                M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 + 0.12 * q)
                fr = cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
                fr = fastblur(fr, 0.1 + 26 * q) * (1 + 0.35 * q) + 30 * q
            for t0, t1, dim in META['blur']:
                if t0 - 0.25 <= t <= t1 + 0.25:
                    k = ramp(t, t0 - 0.1, t1 + 0.1, 0.25)
                    if k > 0: fr = fr * (1 - k) + fastblur(fr, 30) * dim * k
            for t0, t1, cx, cy, z in META['pip']:
                if t0 <= t <= t1: fr = pip_card(fr, img, t, t0, t1, cx, cy, z)
            base = fr
        state['last'] = base
    else:
        q = min(1.0, (f - round(TOTAL * FPS)) / (TAIL * FPS))
        base = state['last'] * (1 - q)
    for L in LEAK:
        d = f - L
        if -5 <= d <= 8: base = leak(base, (1 - abs(d - 1) / 7) * 0.85)
    out = base
    fr_ = gfx('front', f)
    if fr_ is not None: out = over(out, fr_)
    if f < 6: out = out * (f / 6)
    return np.clip(out, 0, 255).astype(np.uint8)

def decode_one(rt):
    cmd = ['ffmpeg', '-v', 'error', '-ss', f'{rt:.3f}', '-i', RAW, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    a = np.frombuffer(subprocess.run(cmd, stdout=subprocess.PIPE, check=True).stdout, np.uint8)
    return a[:SW * SH * 3].reshape(SH, SW, 3).copy()

if PREVIEW:
    os.makedirs(OUT, exist_ok=True)
    for ts in sys.argv[5:]:
        t = float(ts); f = round(t * FPS); e = EDL[entry_of(f)]
        img = decode_one(e['v_in'] + t - e['o_in']) if t < TOTAL else None
        st = {'last': zoom_frame(decode_one(EDL[-1]['v_out'] - 0.6), EDL[-1]['z'], EDL[-1]['cx'], EDL[-1]['cy']).astype(np.float32)}
        def gp(layer, ff, ts=ts):
            p = f'{GFX}/{float(ts):.2f}_{layer}.png'
            return cv2.imread(p, cv2.IMREAD_UNCHANGED) if os.path.exists(p) else None
        cv2.imwrite(f'{OUT}/p_{t:07.2f}.jpg', process(f, img, e, st, gp), [cv2.IMWRITE_JPEG_QUALITY, 88])
    sys.exit(0)

WI, WN = int(sys.argv[4]), int(sys.argv[5])
def gfx(layer, f):
    p = f'{GFX}/{layer}/{f:05d}.png'
    return cv2.imread(p, cv2.IMREAD_UNCHANGED) if os.path.exists(p) else None
fa, fb = NF * WI // WN, NF * (WI + 1) // WN
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-threads', '2',
                        f'{OUT}/part_{WI:02d}.mp4'], stdin=subprocess.PIPE)
FSZ = SW * SH * 3; f = fa; state = {}
if fa >= round(TOTAL * FPS):
    e = EDL[-1]; state['last'] = zoom_frame(decode_one(e['v_out'] - 0.6), e['z'], e['cx'], e['cy']).astype(np.float32)
while f < fb:
    e = EDL[entry_of(f)]; e_a, e_b = round(e['o_in'] * FPS), round(e['o_out'] * FPS)
    if f >= e_b and f >= round(TOTAL * FPS):
        enc.stdin.write(process(f, None, e, state, gfx).tobytes()); f += 1; continue
    stop = min(fb, e_b)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f"{e['v_in'] + (f - e_a) / FPS:.3f}", '-i', RAW, '-frames:v', str(stop - f),
                            '-vf', f'fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    last = None
    while f < stop:
        buf = dec.stdout.read(FSZ)
        img = np.frombuffer(buf, np.uint8).reshape(SH, SW, 3) if len(buf) == FSZ else last
        last = img
        enc.stdin.write(process(f, img, e, state, gfx).tobytes()); f += 1
        if (f - fa) % 900 == 0: print(f'worker {WI}: {f - fa}/{fb - fa}', flush=True)
    dec.stdout.close(); dec.wait()
enc.stdin.close(); enc.wait(); print(f'worker {WI} done {fb - fa}')
