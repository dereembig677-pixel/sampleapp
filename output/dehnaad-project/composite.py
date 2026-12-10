# Dehnaad reel compositor. usage: composite.py <gfx dir> <out dir> <f0> <f1>
import sys, os, cv2, numpy as np
from grade import grade
G, O, F0, F1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
os.makedirs(O, exist_ok=True)
FPS, W, H = 30, 1080, 1920
clamp = lambda x, a=0, b=1: max(a, min(b, x)); lin = lambda t, a, b: clamp((t - a) / (b - a))
sIO = lambda p: p * p * (3 - 2 * p)
expoOut = lambda p: 1 if p >= 1 else 1 - 2 ** (-10 * p)

cap = cv2.VideoCapture('raw.mp4')
def transform(img, z, c, interp=cv2.INTER_CUBIC):
    M = np.float32([[z, 0, c[0] - c[0] * z], [0, z, c[1] - c[1] * z]])
    return cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT)

# shots: (t0, t1, z0, z1, centre) — hard cut between shots, slow eased push inside each shot
SHOTS = [(0.00, 0.40, 1.30, 1.27, (580, 640)),     # hook: tight on the face
         (0.40, 2.90, 1.06, 1.13, (560, 760)),     # medium, push-in under the title + pill
         (2.90, 4.633, 1.24, 1.31, (580, 700)),    # tight, "this post is for you"
         (4.633, 99, 1.00, 1.03, (540, 900))]      # wide, next sentence
def zoom(t):
    for t0, t1, z0, z1, c in SHOTS:
        if t0 <= t < t1: return z0 + (z1 - z0) * sIO(lin(t, t0, min(t1, t0 + 3.0))), c
def lay(path):
    if not os.path.exists(path): return None
    g = cv2.imread(path, cv2.IMREAD_UNCHANGED).astype(np.float32)
    return g[..., :3], g[..., 3:4] / 255
def over(base, l):
    if l is None: return base
    rgb, a = l; return base * (1 - a) + rgb * a

cap.set(cv2.CAP_PROP_POS_FRAMES, F0)
for n in range(F0, F1):
    t = n / FPS
    ok, raw = cap.read()
    if not ok: break
    z, c = zoom(t)
    frame = grade(transform(raw, z, c)).astype(np.float32)
    back = lay(f'{G}/back/{n:05d}.png')
    if back is not None and back[1].max() > 0.002:
        mp = f'mask/{n:05d}.png' if os.path.exists(f'mask/{n:05d}.png') else f'mask/{n - 1:05d}.png'
        m = cv2.resize(cv2.imread(mp, 0), (W, H), interpolation=cv2.INTER_CUBIC)
        m = transform(m, z, c, cv2.INTER_LINEAR).astype(np.float32) / 255
        m = cv2.GaussianBlur(np.clip((m - 0.35) / 0.4, 0, 1), (0, 0), 1.5)[..., None]
        frame = over(frame, back) * (1 - m) + frame * m
    frame = over(frame, lay(f'{G}/front/{n:05d}.png'))
    # inverted flash transition (2 frames) into the wide shot, like the reference
    if 4.566 <= t < 4.633:
        inv = 255 - frame; l = inv.mean(2, keepdims=True); inv = l + (inv - l) * 0.25   # mostly desaturated negative
        frame = np.clip(inv * np.array([1.06, 1.02, 0.86]) + np.array([26, 18, 0]), 0, 255)  # BGR: cyan-white tint
    elif 4.633 <= t < 4.70:
        frame = frame + (255 - frame) * 0.35 * (1 - lin(t, 4.633, 4.70))
    cv2.imwrite(f'{O}/{n:05d}.jpg', np.clip(frame, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
print('ok', F0, F1)
