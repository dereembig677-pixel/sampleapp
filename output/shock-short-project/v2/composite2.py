# v2 compositor: both clips uncut, line-wipe junction, text-behind-subject (back layer + person matte), front graphics.
# usage: python3 composite2.py <g1.mp4> <g2.mp4> <gfx front dir> <gfx back dir> <matte root> <out.mp4> <frame0> <frame1>
#   matte root holds m1/mask/NNNNN.png, m2/mask/NNNNN.png named by CLIP-2 source frame (540x960 masks)
import sys, os, glob, subprocess, cv2, numpy as np
G1, G2, FR, BK, MR, OUT, A, B = sys.argv[1:7] + [int(sys.argv[7]), int(sys.argv[8])]
FPS, W, H = 60000 / 1001, 1080, 1920
N1, N2, OV = 3159, 7621, 24
TOTAL = N1 + N2 - OV
clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x)); lin = lambda t, a, b: clamp((t - a) / (b - a))
sIO = lambda p: p * p * (3 - 2 * p)
MASKS = {}
for d in glob.glob(os.path.join(MR, 'm*', 'mask')):
    for f in os.listdir(d): MASKS[int(f[:5])] = os.path.join(d, f)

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

def over(fr, png):
    gi = cv2.imread(png, cv2.IMREAD_UNCHANGED)
    if gi is None or not gi[..., 3].any(): return fr
    a = gi[..., 3:4].astype(np.float32) / 255
    return fr.astype(np.float32) * (1 - a) + gi[..., :3].astype(np.float32) * a

def matte(i2):
    m = cv2.imread(MASKS[i2], cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC)
    m = np.clip((m - 0.35) / 0.4, 0, 1)                  # tighten the soft u2net edge
    return cv2.GaussianBlur(m, (0, 0), 2.2)[..., None]   # feather

def main():
    c1, c2 = Clip(G1), Clip(G2)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '60000/1001', '-i', '-',
                            '-c:v', 'libx264', '-crf', '11', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
                            '-color_trc', 'bt709', '-colorspace', 'bt709', OUT], stdin=subprocess.PIPE)
    for n in range(A, min(B, TOTAL)):
        t = n / FPS; i2 = n - (N1 - OV)
        if i2 < 0: fr = c1.frame(n)
        elif n >= N1: fr = c2.frame(i2)
        else:                                           # line wipe: clip 2 revealed from the right
            p = sIO(lin(t, (N1 - OV) / FPS, N1 / FPS)); x = int(round(W * (1 - p)))
            fr = c1.frame(n).copy(); fr[:, x:] = c2.frame(i2)[:, x:]
        fr = fr.astype(np.float32)
        bp = f'{BK}/{n:05d}.png'
        if i2 >= 0 and os.path.exists(bp) and i2 in MASKS:
            m = matte(i2); comp = over(fr, bp); fr = comp * (1 - m) + fr * m
        fp = f'{FR}/{n:05d}.png'
        if os.path.exists(fp): fr = over(fr, fp)
        if t > TOTAL / FPS - 0.5: fr *= 1 - sIO(lin(t, TOTAL / FPS - 0.5, TOTAL / FPS))
        enc.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait(); print('ok', A, B)

if __name__ == '__main__':
    if os.environ.get('STILLS'):                        # preview: STILLS="n1,n2" → JPEGs into OUT dir
        os.makedirs(OUT, exist_ok=True); c1, c2 = Clip(G1), Clip(G2)
        for n in map(int, os.environ['STILLS'].split(',')):
            i2 = n - (N1 - OV); fr = (c1.frame(n) if i2 < 0 else c2.frame(i2)).astype(np.float32)
            bp = f'{BK}/{n:05d}.png'
            if i2 >= 0 and os.path.exists(bp) and i2 in MASKS: m = matte(i2); fr = over(fr, bp) * (1 - m) + fr * m
            fp = f'{FR}/{n:05d}.png'
            if os.path.exists(fp): fr = over(fr, fp)
            cv2.imwrite(f'{OUT}/{n:05d}.jpg', np.clip(fr, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
    else: main()
