# Compositor: graded base edit + motivated digital zooms + knob B-roll card (with card->fullscreen match
# transition) + transparent graphics overlay. Streams frames to x264.
# usage: python3 composite.py <base.mp4> <card_knob.mp4> <gfx dir> <out.mp4> <frame0> <frame1>
import sys, os, subprocess, cv2, numpy as np
BASE, CARDV, G, OUT, F0, F1 = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
FPS, W, H = 60000 / 1001, 1080, 1920
clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x)); lin = lambda t, a, b: clamp((t - a) / (b - a))
expoOut = lambda p: 1 if p >= 1 else 1 - 2 ** (-10 * p); expoIn = lambda p: 0 if p <= 0 else 2 ** (10 * p - 10)
sIO = lambda p: p * p * (3 - 2 * p)
TOTAL = None

class Clip:
    def __init__(s, path): s.cap = cv2.VideoCapture(path); s.n = int(s.cap.get(7)); s.pos = -1; s.last = None
    def frame(s, i):
        i = int(clamp(i, 0, s.n - 1))
        if i == s.pos: return s.last
        if i < s.pos or i > s.pos + 30: s.cap.set(1, i); s.pos = i - 1
        while s.pos < i:
            ok, f = s.cap.read(); s.pos += 1
            if ok: s.last = f
        return s.last

# --- camera moves: (t0, t1, z0, z1, cx, cy, ease) — each is motivated by the content -------------
Z = [(0.00, 5.54, 1.00, 1.07, 620, 820, sIO),        # hook: slow push while the prices pile up
     (5.54, 7.99, 1.10, 1.03, 560, 900, expoOut),    # "repairs cost a fortune": punch in, settle
     (7.99, 9.89, 1.03, 1.07, 540, 900, sIO),        # montage: gentle drift per item
     (9.89, 12.51, 1.03, 1.07, 540, 900, sIO),
     (12.51, 13.53, 1.06, 1.06, 540, 900, sIO),
     (13.53, 14.46, 1.08, 1.08, 390, 600, sIO),      # "instead of these..."
     (14.46, 15.10, 1.16, 1.00, 390, 600, expoOut),  # "...get THIS": pull back to reveal the hero shock
     (15.10, 16.08, 1.00, 1.00, 390, 600, sIO),
     (16.08, 22.76, 1.00, 1.07, 420, 820, sIO),      # development story: one long slow push across the cuts
     (22.76, 23.97, 1.10, 1.12, 540, 900, sIO),      # "completely Iranian": punch
     (23.97, 28.50, 1.00, 1.00, 540, 960, sIO),      # under the knob card
     (28.50, 29.28, 1.00, 1.04, 540, 1300, sIO),     # 8 settings
     (29.28, 32.33, 1.00, 1.06, 560, 760, sIO),      # nitrogen
     (32.33, 35.15, 1.04, 1.00, 540, 900, sIO),
     (35.15, 37.50, 1.00, 1.09, 560, 700, sIO),      # "that part stays with us": slow push on the faces
     (37.50, 99.0, 1.07, 1.00, 420, 640, None)]      # CTA: breathe out
def zoom(t):
    for t0, t1, z0, z1, cx, cy, e in Z:
        if t0 <= t < t1:
            p = expoOut(lin(t, t0, t0 + 1.6)) if e is None else e(lin(t, t0, t1))
            return z0 + (z1 - z0) * p, (cx, cy)
    return 1.0, (540, 960)
def transform(img, z, c):
    if abs(z - 1) < 1e-4: return img
    M = np.float32([[z, 0, c[0] - c[0] * z], [0, z, c[1] - c[1] * z]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)

# --- knob card ---------------------------------------------------------------------------------
CARD = (90, 280, 900, 560); CARD_T0, CARD_IN, EXP0, EXP1 = 24.735, 0.45, 28.10, 28.50
S0 = 900 / 1080; O0 = (90.0, 280 - S0 * 720)      # card shows source rows 720..1392 of the knob shot
def rmask(x, y, w, h, r):
    m = np.zeros((H, W), np.float32); x, y, w, h, r = [int(round(v)) for v in (x, y, w, h, r)]
    r = max(0, min(r, w // 2, h // 2))
    cv2.rectangle(m, (x + r, y), (x + w - r, y + h), 1, -1); cv2.rectangle(m, (x, y + r), (x + w, y + h - r), 1, -1)
    for cx, cy in [(x + r, y + r), (x + w - r, y + r), (x + r, y + h - r), (x + w - r, y + h - r)]:
        if r > 0: cv2.circle(m, (cx, cy), r, 1, -1, lineType=cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), 0.9)
def vblur(img, k):
    k = int(k) | 1
    if k < 3: return img
    ker = np.zeros((k, k), np.float32); ker[:, k // 2] = 1 / k; return cv2.filter2D(img, -1, ker)
def card(frame, t, cardclip):
    if t < CARD_T0 or t >= EXP1: return frame
    src = cardclip.frame(round((t - CARD_T0) * FPS))
    p = sIO(expoIn(lin(t, EXP0, EXP1)) * 0.5 + lin(t, EXP0, EXP1) * 0.5)    # expansion progress
    s = S0 + (1 - S0) * p; ox = O0[0] * (1 - p); oy = O0[1] * (1 - p)
    x = CARD[0] * (1 - p); w = CARD[2] + (W - CARD[2]) * p; yy = CARD[1] * (1 - p); h = CARD[3] + (H - CARD[3]) * p
    pin = expoOut(lin(t, CARD_T0, CARD_T0 + CARD_IN)); drop = -(CARD[1] + CARD[3] + 60) * (1 - pin)
    vel = abs(-(CARD[1] + CARD[3] + 60) * ((1 - expoOut(lin(t - 1 / FPS, CARD_T0, CARD_T0 + CARD_IN))) - (1 - pin))) if pin < 1 else 0
    M = np.float32([[s, 0, ox], [0, s, oy + drop]])
    layer = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    m = rmask(x, yy + drop, w, h, 40 * (1 - p))
    border = np.clip(m - cv2.erode(m, np.ones((5, 5), np.uint8)), 0, 1) * (1 - p)
    if vel > 4: layer = vblur(layer, min(61, vel * 0.9)); m = vblur(m, min(61, vel * 0.9)); border = vblur(border, min(61, vel * 0.9))
    out = frame.astype(np.float32)
    dim = 0.30 * pin * (1 - p); out *= 1 - dim
    sh = cv2.GaussianBlur(m, (0, 0), 24)[..., None] * 0.5 * (1 - p); out *= 1 - np.roll(sh, 16, axis=0) * (1 - m[..., None])
    out = out * (1 - m[..., None]) + layer * m[..., None]
    out = out * (1 - border[..., None]) + 235 * border[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)

def main():
    base, cardclip = Clip(BASE), Clip(CARDV)
    N = base.n; f1 = min(F1, N); total = N / FPS
    if os.environ.get('STILLS'):          # preview mode: STILLS="f1,f2,..." writes JPEGs into OUT (a directory)
        os.makedirs(OUT, exist_ok=True)
        for n in map(int, os.environ['STILLS'].split(',')):
            t = n / FPS; fr = base.frame(n); z, c = zoom(t); fr = card(transform(fr, z, c), t, cardclip)
            gi = cv2.imread(f'{G}/{n:05d}.png', cv2.IMREAD_UNCHANGED)
            if gi is not None:
                a = gi[..., 3:4].astype(np.float32) / 255
                fr = np.clip(fr.astype(np.float32) * (1 - a) + gi[..., :3].astype(np.float32) * a, 0, 255).astype(np.uint8)
            cv2.imwrite(f'{OUT}/{n:05d}.jpg', fr, [cv2.IMWRITE_JPEG_QUALITY, 92])
        return
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '60000/1001', '-i', '-',
                            '-c:v', 'libx264', '-crf', '11', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
                            '-color_trc', 'bt709', '-colorspace', 'bt709', OUT], stdin=subprocess.PIPE)
    for n in range(F0, f1):
        t = n / FPS
        fr = base.frame(n)
        z, c = zoom(t); fr = transform(fr, z, c)
        fr = card(fr, t, cardclip)
        gp = f'{G}/{n:05d}.png'
        if os.path.exists(gp):
            gi = cv2.imread(gp, cv2.IMREAD_UNCHANGED)
            if gi is not None and gi[..., 3].any():
                a = gi[..., 3:4].astype(np.float32) / 255
                fr = np.clip(fr.astype(np.float32) * (1 - a) + gi[..., :3].astype(np.float32) * a, 0, 255).astype(np.uint8)
        if t > total - 0.32: fr = (fr.astype(np.float32) * (1 - sIO(lin(t, total - 0.32, total)))).astype(np.uint8)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait(); print('ok', F0, f1)
if __name__ == '__main__': main()
