# Whip transitions applied to rendered frames: radial zoom blur + lens chromatic aberration,
# fast accelerate-out (5 frames) and decelerate-in (7 frames), like the reference's RGB-split whips.
# usage: python3 post_transitions.py <inDir> <outDir>
import sys, os, json, shutil, math
import numpy as np, cv2
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
k = json.load(open("keys.json")); K, S = k["K"], k["S"]
# scene cuts that get a whip, with the focal point to zoom into (out) and out of (in)
B = [(S["C"], (600,540), (960,420)), (S["D"], (960,420), (960,540)), (S["E"], (600,540), (960,380)),
     (K["pay"], (960,540), (960,420))]
SOFT = [S["F"]]   # footage -> white world: soft blur + light dissolve instead of a whip
OUT, IN = 5, 7
H, W = 1080, 1920; C = (W/2, H/2)
def scale_about(img, s, cx=C[0], cy=C[1]):
    M = np.float32([[s, 0, cx - s*cx], [0, s, cy - s*cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def whip(img, zoom, blur, ca, c):
    cx, cy = c
    out = scale_about(img.astype(np.float32), zoom, cx, cy)
    spread = 0.16 * blur
    for k in range(3):           # smooth radial zoom blur: 3 passes x 8 copies (= 512 samples)
        acc = np.zeros_like(out); n = 8; sp = spread / (4 ** k)
        for i in range(n): acc += scale_about(out, 1 + sp * i / (n - 1), cx, cy)
        out = acc / n
    if ca > 0.001:               # lens CA: red scaled out, blue scaled in -> orange/cyan fringes
        b, g, r = cv2.split(out)
        r = scale_about(r, 1 + 0.012 * ca, cx, cy); b = scale_about(b, 1 - 0.012 * ca, cx, cy)
        out = cv2.merge([b, g, r])
    return np.clip(out, 0, 255).astype(np.uint8)
eo = lambda p: 1 - (1 - p) ** 3
fx = {}
for b, co, ci in B:
    f0 = round(b * 25)
    for i in range(OUT):                     # frames before the cut, accelerating
        p = ((i + 1) / OUT) ** 2
        fx[f0 - OUT + i] = (1 + 0.32 * p, p, p, co)
    for i in range(IN):                      # frames after the cut, decelerating
        q = 1 - eo((i + 1) / (IN + 1))
        fx[f0 + i] = (1 + 0.18 * q, 0.8 * q, q, ci)
WH = np.array([247, 246, 245], np.float32)   # white-world tone (BGR)
soft = {}
for b in SOFT:
    f0 = round(b * 25); NO, NI = 9, 9
    for i in range(NO):   # before the cut: blur up and wash toward white
        p = (i + 1) / NO; p = p * p * (3 - 2 * p)
        soft[f0 - NO + i] = (14 * p, 0.82 * p, 1 + 0.04 * p)
    for i in range(NI):   # after the cut: start soft and bright, settle
        q = 1 - (i + 1) / (NI + 1); q = q * q * (3 - 2 * q)
        soft[f0 + i] = (10 * q, 0.45 * q, 1 + 0.03 * q)
def softfx(img, blur, wash, zoom):
    out = scale_about(img.astype(np.float32), zoom)
    if blur > 0.3: out = cv2.GaussianBlur(out, (0, 0), blur)
    out = out * (1 - wash) + WH * wash
    return np.clip(out, 0, 255).astype(np.uint8)
files = sorted(f for f in os.listdir(src) if f.endswith(".jpg"))
for f in files:
    n = int(f[:-4]); s, d = os.path.join(src, f), os.path.join(dst, f)
    if n in soft:
        cv2.imwrite(d, softfx(cv2.imread(s), *soft[n]), [cv2.IMWRITE_JPEG_QUALITY, 93])
    elif n in fx:
        cv2.imwrite(d, whip(cv2.imread(s), *fx[n]), [cv2.IMWRITE_JPEG_QUALITY, 93])
    else:
        if os.path.exists(d) or os.path.islink(d): os.remove(d)
        os.link(s, d) if os.stat(src).st_dev == os.stat(dst).st_dev else shutil.copy(s, d)
print(len(fx) + len(soft), "frames processed")
