# Minimal 16:9 preview: untouched raw frame (no grade, no clarity, no zoom) + overlays.
# usage: python3 comp.py test t...   |   python3 comp.py render wi nw
import cv2, numpy as np, os, sys, math, subprocess
from look import look, crop
cv2.setNumThreads(2)
J = os.path.dirname(os.path.abspath(__file__)); RAW = J + "/../job/raw/raw.mp4"; ML = J + "/../job/mattes_l"
OW, OH, FPS, END = 1920, 1080, 60, 123.66
OV = sys.argv[-1] if len(sys.argv) > 1 else J + "/ov"

def matte(t):
    k = t * 15; k0 = int(k); f = k - k0
    def ld(i):
        while not os.path.exists(f"{ML}/m{i:05d}.png") and i > 0: i -= 1
        return cv2.imread(f"{ML}/m{i:05d}.png", 0).astype(np.float32) / 255
    m = ld(k0) * (1 - f) + ld(k0 + 1) * f
    m = np.clip((m - 0.28) / 0.6, 0, 1)
    b = (m > 0.5).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(b)
    if n > 2:
        keep = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        far = cv2.dilate(((lab > 0) & (lab != keep)).astype(np.float32), np.ones((9, 9), np.uint8))
        m *= (1 - far)
    full = np.zeros((OH, OW), np.float32)
    full[:, 400:1700] = cv2.resize(m, (1300, 1080), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(full, (0, 0), 1.2)

def ov(name, i):
    p = f"{OV}/{name}_{i:05d}.png"
    if not os.path.exists(p): return None
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if im is None: return None
    if im.ndim == 2: im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    if im.shape[2] == 3: im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    if im[..., 3].max() == 0: return None
    im = im.astype(np.float32) / 255; return im[..., :3], im[..., 3:4]

def frame(src, i):
    t = i / FPS
    out = look(src, t)
    b = ov("back", i)
    if b is not None:
        rgb, a = b; a = a * (1 - crop(matte(t)))[..., None]
        out = out * (1 - a) + rgb * a
    f = ov("front", i)
    if f is not None:
        rgb, a = f; out = out * (1 - a) + rgb * a
    fo = (t - (END - 0.35)) / 0.35
    if fo > 0: out *= 1 - min(1, fo)
    return out

def src_frames(i0, n):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{i0 / FPS:.4f}", "-i", RAW, "-vf", f"fps={FPS}",
                          "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    for k in range(n):
        b = p.stdout.read(OW * OH * 3)
        if len(b) < OW * OH * 3: break
        yield i0 + k, np.frombuffer(b, np.uint8).reshape(OH, OW, 3)

if __name__ == "__main__":
    if sys.argv[1] == "test":
        os.makedirs(J + "/test3", exist_ok=True)
        for ts in sys.argv[2:-1]:
            i = round(float(ts) * FPS)
            for i, s in src_frames(i, 1):
                cv2.imwrite(f"{J}/test3/t{float(ts):05.2f}.jpg", (frame(s, i) * 255 + .5).astype(np.uint8))
    else:   # render i0 i1 outfile ovdir
        s0, i1 = int(sys.argv[2]), int(sys.argv[3]); n = i1 - s0
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx265", "-crf", "20", "-preset", "slow", "-x265-params", "log-level=error:pools=2:frame-threads=2", "-tag:v", "hvc1",
                                "-pix_fmt", "yuv420p", sys.argv[4]], stdin=subprocess.PIPE)
        for i, s in src_frames(s0, n):
            enc.stdin.write((frame(s, i) * 255 + 0.5).clip(0, 255).astype(np.uint8).tobytes())
        enc.stdin.close(); enc.wait(); print("done", sys.argv[4])
