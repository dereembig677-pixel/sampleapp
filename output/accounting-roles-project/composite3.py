# usage: composite.py <work dir> <gfx dir> <out.mp4> <from> <to> [frames list]
import sys, os, subprocess, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from zoom import M
WD, G, OUT, F0, F1 = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
ONLY = set(map(int, sys.argv[6].split(','))) if len(sys.argv) > 6 else None
W, H, FPS = 1080, 1920, 30
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.18 * np.clip(((xx - W/2)/(W*0.62))**2 + ((yy - H/2)/(H*0.58))**2, 0, 1)**1.4)[..., None]
x = np.arange(256)/255.0
LUT = (np.interp(x, [0, .2, .5, .8, 1], [.02, .19, .5, .80, .96])*255).astype(np.uint8)
def grade(f):  # gentle contrast, tame the neon green a little
    f = cv2.LUT(f, LUT); hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32)
    green = np.exp(-((hsv[..., 0]-60)/18)**2); hsv[..., 1] *= 1 - 0.16*green
    return cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)
def rd(p, flag=cv2.IMREAD_UNCHANGED): return cv2.imread(p, flag) if os.path.exists(p) else None
cap = cv2.VideoCapture(f'{WD}/base.mov'); cap.set(cv2.CAP_PROP_POS_FRAMES, F0)
# hide the dissolve baked into the raw (frames 1066-1072): hold the last clean frame of each shot
REMAP = {146: 145, **{n: 145 for n in (147, 148)}, **{n: 154 for n in range(149, 154)},          # raw orange light leak 4.87-5.10
         **{n: 549 for n in (550, 551, 552)}, **{n: 558 for n in range(553, 558)},                  # raw cyan glow jump cut 18.33-18.57
         **{n: 1065 for n in range(1066, 1069)}, **{n: 1073 for n in range(1069, 1073)}}          # raw dissolve 35.5
INVERT = {147, 148, 552, 553, 1068, 1069, 1357, 1358}   # 2-frame cool negative flash on the cut (reference 23)
cap2 = cv2.VideoCapture(f'{WD}/base.mov')
def src_at(n):
    cap2.set(cv2.CAP_PROP_POS_FRAMES, n); return cap2.read()[1]
enc = None if ONLY else subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
for n in range(F0, F1):
    ok, src = cap.read()
    if not ok: break
    if ONLY and n not in ONLY: continue
    if n in REMAP: src = src_at(REMAP[n])
    Mz = M(n / FPS); src = cv2.warpAffine(src, Mz, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    fr = grade(src).astype(np.float32)
    m = rd(f'{G}/mask/{n:04d}.png')
    if m is not None:
        a = m[..., 3:4].astype(np.float32)/255
        fr = fr*(1-a) + cv2.GaussianBlur(fr, (0, 0), 24)*a
    bk = rd(f'{G}/back/{n:04d}.png')
    if bk is not None:
        a = bk[..., 3:4].astype(np.float32)/255; comp = fr*(1-a) + bk[..., :3].astype(np.float32)*a
        pm = rd(f'{WD}/mask_u/{n:04d}.png', 0)
        if pm is not None:
            pm = cv2.GaussianBlur(cv2.warpAffine(cv2.resize(pm, (W, H), interpolation=cv2.INTER_LINEAR), Mz, (W, H)).astype(np.float32)/255, (0, 0), 1.5)[..., None]
            fr = comp*(1-pm) + fr*pm
        else: fr = comp
    fr = fr*VIG
    fg = rd(f'{G}/front/{n:04d}.png')
    if fg is not None:
        a = fg[..., 3:4].astype(np.float32)/255; fr = fr*(1-a) + fg[..., :3].astype(np.float32)*a
    if n in INVERT:  # negative with a cool tint
        g = 255 - cv2.cvtColor(np.clip(fr, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
        fr = np.stack([g * 1.0 + 30, g * 0.93 + 18, g * 0.80 + 8], -1)  # cool blue-white negative
    fr = np.clip(fr, 0, 255).astype(np.uint8)
    if ONLY: cv2.imwrite(f'{OUT}/{n:04d}.jpg', fr, [cv2.IMWRITE_JPEG_QUALITY, 90])
    else: enc.stdin.write(fr.tobytes())
if enc: enc.stdin.close(); enc.wait()
print('ok', F0, F1)
