# usage: composite.py <base 1080x1920 30fps video> <gfx dir> <out.mp4 (video only)> <f0> <f1>
# Only geometry (zoom / punch-in) is applied to the footage: no colour or light changes.
import sys, subprocess, cv2, numpy as np
SRC, G, OUT, F0, F1 = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
MT = sys.argv[6] if len(sys.argv) > 6 else None  # person matte dir (for text behind the speaker)
FPS, W, H = 30, 1080, 1920
clamp = lambda v, a=0, b=1: max(a, min(b, v)); lin = lambda t, a, b: clamp((t - a) / (b - a))
expoOut = lambda p: 1 if p >= 1 else 1 - 2 ** (-10 * p); sIO = lambda p: p * p * (3 - 2 * p)
# Output timeline (frames @30): source 27.0-32.0 s (hand close-up) is B-roll over 21.0-26.0 s; source 26.867-32.0 is
# removed together with the hand-test rest (to 35.467), so after output frame 806 the ending plays source frame + 258.
SHOTS = [  # (output start frame, source offset in frames, camera kind)
    (0, 0, 'push'), (92, 0, 'punch'), (427, 0, 'punch'), (630, 180, 'broll'), (780, 0, 'punch'), (806, 258, 'wipe'), (99999, 0, '')]
CUTS = [s[0] / FPS for s in SHOTS]
def transform(img, z, c):
    M = np.float32([[z, 0, c[0] - c[0] * z], [0, z, c[1] - c[1] * z]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def zoomblur(img, amt, c, n=8):
    if amt < 0.004: return img
    acc = np.zeros(img.shape, np.float32)
    for i in range(n): acc += transform(img, 1 + amt * i / (n - 1), c).astype(np.float32)
    return (acc / n).astype(np.uint8)
def cam(t):
    # returns zoom, centre, zoom-blur amount
    k = max(i for i, c in enumerate(CUTS) if c <= t + 1e-6); tt = t - CUTS[k]; dur = CUTS[k + 1] - CUTS[k]; kind = SHOTS[k][2]
    if kind == 'push': return 1.0 + 0.045 * sIO(lin(tt, 0, dur)), (480, 900), 0
    if kind == 'wipe': return 1.0 + 0.04 * sIO(lin(tt, 0.3, dur)), (540, 820), 0   # ending: circle wipe in, slow push
    if kind == 'broll':  # B-roll: punch-in then a slow push towards the hand
        return 1.0 + 0.10 * (1 - expoOut(lin(tt, 0, 0.45))) + 0.07 * sIO(lin(tt, 0.45, dur)), (560, 880), 0.06 * (1 - expoOut(lin(tt, 0, 0.3)))
    # punch-in transition: starts 12 % in, settles with expo ease-out, then a slow drift
    z = 1.0 + 0.12 * (1 - expoOut(lin(tt, 0, 0.45))) + 0.035 * sIO(lin(tt, 0.45, dur))
    return z, (540, 820), 0.07 * (1 - expoOut(lin(tt, 0, 0.30)))
def src_frame(f):
    k = max(i for i, s in enumerate(SHOTS) if s[0] <= f); return f + SHOTS[k][1]
last = None
cap = cv2.VideoCapture(SRC); pos = -1; cur = None
def read(i):
    global pos, cur
    if i != pos + 1: cap.set(cv2.CAP_PROP_POS_FRAMES, i)
    ok, fr = cap.read(); pos = i; return ok, fr
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
for f in range(F0, F1):
    ok, fr = read(src_frame(f))
    if not ok: break
    t = f / FPS; z, c, zb = cam(t)
    n = f'{f:05d}'
    b = cv2.imread(f'{G}/b_{n}.png', cv2.IMREAD_UNCHANGED)
    if b is not None and b[..., 3].max() > 0 and MT:   # behind-the-speaker layer, composited before the camera move
        pm = cv2.imread(f'{MT}/{n}.png', 0)
        ba = b[..., 3:4].astype(np.float32) / 255
        if pm is not None: ba = ba * (1 - cv2.GaussianBlur(pm, (0, 0), 1.5)[..., None].astype(np.float32) / 255)
        fr = (fr * (1 - ba) + b[..., :3] * ba).astype(np.uint8)
    fr = transform(fr, z, c); fr = zoomblur(fr, zb, c)
    # circle wipe into the hand-test shot (ref 23): new shot grows in a circle from the bottom, thin white rim
    WC = CUTS[5]
    if WC - 0.5 / FPS <= t < WC + 0.45 and last is not None:
        r = int(expoOut(lin(t, WC, WC + 0.45)) * 2300); m = np.zeros((H, W), np.uint8); cv2.circle(m, (540, 1980), r, 255, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 2)[..., None].astype(np.float32) / 255
        fr = (last * (1 - m) + fr * m).astype(np.uint8); cv2.circle(fr, (540, 1980), r, (250, 250, 255), 5, cv2.LINE_AA)
    elif t < WC: last = fr.copy()
    m = cv2.imread(f'{G}/m_{n}.png', cv2.IMREAD_UNCHANGED)
    if m is not None and m[..., 3].max() > 0:   # frosted-glass backdrop blur under the panels
        a = (m[..., 3:4].astype(np.float32) / 255)
        fr = (fr * (1 - a) + cv2.GaussianBlur(fr, (0, 0), 16) * a).astype(np.uint8)
    g = cv2.imread(f'{G}/c_{n}.png', cv2.IMREAD_UNCHANGED)
    if g is not None:
        a = g[..., 3:4].astype(np.float32) / 255
        fr = (fr * (1 - a) + g[..., :3] * a).astype(np.uint8)
    enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait()
