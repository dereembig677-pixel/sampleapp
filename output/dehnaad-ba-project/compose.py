# Before/after template: raw footage (before, small card) and the user's edit (after, big card), frame-synced.
# usage: compose.py <f0> <f1>  -> frames/NNNNN.jpg
import sys, os, cv2, numpy as np
F0, F1 = int(sys.argv[1]), int(sys.argv[2]); os.makedirs('frames', exist_ok=True)
BG = cv2.imread('bg.png').astype(np.float32)
SH = cv2.imread('shadow.png', cv2.IMREAD_UNCHANGED).astype(np.float32); SHa = SH[..., 3:] / 255
BEFORE = (110, 610, 323, 575, 26); AFTER = (420, 300, 555, 987, 30)
def rmask(w, h, r, ss=4):
    m = np.zeros((h * ss, w * ss), np.uint8); R = r * ss
    cv2.rectangle(m, (R, 0), (w * ss - R, h * ss), 255, -1); cv2.rectangle(m, (0, R), (w * ss, h * ss - R), 255, -1)
    for cx, cy in ((R, R), (w * ss - R, R), (R, h * ss - R), (w * ss - R, h * ss - R)): cv2.circle(m, (cx, cy), R, 255, -1)
    return (cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255)[..., None]
MB, MA = rmask(*BEFORE[2:4], BEFORE[4]), rmask(*AFTER[2:4], AFTER[4])
def fit(f, w, h):   # cover-fit 9:16 source into the card
    sh, sw = f.shape[:2]; s = max(w / sw, h / sh); nw, nh = round(sw * s), round(sh * s)
    g = cv2.resize(f, (nw, nh), interpolation=cv2.INTER_AREA); x, y = (nw - w) // 2, (nh - h) // 2
    return g[y:y + h, x:x + w].astype(np.float32)
def put(fr, img, box, m):
    x, y, w, h, _ = box; fr[y:y + h, x:x + w] = fr[y:y + h, x:x + w] * (1 - m) + img * m
cb, ca = cv2.VideoCapture('raw.mp4'), cv2.VideoCapture(os.environ.get('AFTER', '../dehnaad-reel-v5-music.mp4'))
cb.set(cv2.CAP_PROP_POS_FRAMES, F0); ca.set(cv2.CAP_PROP_POS_FRAMES, F0)
lastb = None
for n in range(F0, F1):
    oka, a = ca.read()
    if not oka: break
    okb, b = cb.read(); b = b if okb else lastb; lastb = b
    fr = BG.copy()
    put(fr, fit(b, *BEFORE[2:4]), BEFORE, MB)
    fr = fr * (1 - SHa) + SH[..., :3] * SHa           # after-card shadow falls on the before card too
    put(fr, fit(a, *AFTER[2:4]), AFTER, MA)
    cv2.imwrite(f'frames/{n:05d}.jpg', np.clip(fr, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 100, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
print('ok', F0, F1)
