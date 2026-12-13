"""Before/after promo compositor (layout after the user's sample).
python3 composite_ba.py <before.mov> <after.mp4> <overlay_dir> <out.mp4>
Small 'before' card (raw cut) behind on the left, big 'after' card (edited reel) on the right, both in sync,
on bg.png; fg/NNNN.png = pills + CTA (intro 0-2 s, last frame held). Audio = edited reel's audio."""
import sys, subprocess, cv2, numpy as np
BEF, AFT, OV, OUT = sys.argv[1:5]
W, H, FPS = 1080, 1920, 30
BIG = (420, 300, 555, 987)      # x, y, w, h
SMALL = (110, 610, 323, 575)
R_BIG, R_SMALL, BORDER = 26, 20, 5
CREAM = np.array([232, 241, 246], np.float32)  # BGR of #F6F1E8

def rmask(w, h, r):
    m = np.zeros((h, w), np.uint8)
    cv2.rectangle(m, (r, 0), (w - r - 1, h - 1), 255, -1); cv2.rectangle(m, (0, r), (w - 1, h - r - 1), 255, -1)
    for cx, cy in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)): cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return m.astype(np.float32) / 255

def ease(p): p = min(max(p, 0), 1); return 1 - (1 - p) ** 3

bg = cv2.imread(f'{OV}/bg.png').astype(np.float32)
fg = [cv2.imread(f'{OV}/fg/{i:04d}.png', cv2.IMREAD_UNCHANGED) for i in range(61)]
fg = [(f[..., :3].astype(np.float32), f[..., 3:].astype(np.float32) / 255) for f in fg]

def card_layer(frame, box, r, t, t0, crop_mode):
    """returns (rgb, alpha, shadow_alpha) full-canvas float layers for a card at time t."""
    x, y, w, h = box
    p = ease((t - t0) / .6)
    if p <= 0: return None
    # fill the card from the 9:16 source (cover crop; card ratios are ~9:16 too)
    fh, fw = frame.shape[:2]; s = max(w / fw, h / fh)
    img = cv2.resize(frame, (int(fw * s + .5), int(fh * s + .5)), interpolation=cv2.INTER_AREA)
    oy = (img.shape[0] - h) // 2 if crop_mode == 'c' else int((img.shape[0] - h) * .35)
    ox = (img.shape[1] - w) // 2
    img = img[oy:oy + h, ox:ox + w].astype(np.float32)
    # cream border
    m = rmask(w, h, r); inner = np.zeros_like(m)
    inner[BORDER:h - BORDER, BORDER:w - BORDER] = rmask(w - 2 * BORDER, h - 2 * BORDER, max(r - BORDER, 2))
    img = img * inner[..., None] + CREAM * (1 - inner[..., None])
    # intro: slide up 80px, scale .96->1, blur -> sharp, fade
    sc = .96 + .04 * p; dy = (1 - p) * 80
    M = np.float32([[sc, 0, x + w * (1 - sc) / 2], [0, sc, y + h * (1 - sc) / 2 + dy]])
    rgb = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR)
    a = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR) * p
    if p < .98:
        k = int((1 - p) * 30) * 2 + 1; rgb = cv2.GaussianBlur(rgb, (k, k), 0)
    sh = cv2.GaussianBlur(cv2.warpAffine(m, np.float32([[sc, 0, M[0, 2]], [0, sc, M[1, 2] + 22]]), (W, H)), (0, 0), 28) * .38 * p
    return rgb, a, sh

cb, ca = cv2.VideoCapture(BEF), cv2.VideoCapture(AFT)
n = int(ca.get(cv2.CAP_PROP_FRAME_COUNT))
enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', AFT, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT], stdin=subprocess.PIPE)
SHADOW = np.array([43, 47, 58], np.float32)  # INK, BGR
last_b = None
for i in range(n):
    t = i / FPS
    ok, fa = ca.read()
    if not ok: break
    ok, fb = cb.read(); fb = fb if ok else last_b; last_b = fb
    out = bg.copy()
    for frame, box, r, t0, mode in ((fb, SMALL, R_SMALL, .15, 'c'), (fa, BIG, R_BIG, 0, 'c')):  # small first = behind
        L = card_layer(frame, box, r, t, t0, mode)
        if L is None: continue
        rgb, a, sh = L
        out = out * (1 - sh[..., None]) + SHADOW * sh[..., None]
        out = out * (1 - a[..., None]) + rgb * a[..., None]
    frgb, fa_ = fg[min(i, 60)]
    out = out * (1 - fa_) + frgb * fa_
    enc.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes())
    if i % 150 == 0: print(i, n, flush=True)
enc.stdin.close(); enc.wait()
