# summary slide: blurred, darkened frame of the last shot + rendered cards (gfx dir: frames 9000+k, t = 100 + k/30)
import sys, subprocess, cv2, numpy as np
WD, G, OUT, NF = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); W, H = 1080, 1920
cap = cv2.VideoCapture(f'{WD}/base.mov'); cap.set(cv2.CAP_PROP_POS_FRAMES, 1533); bg = cap.read()[1].astype(np.float32)
bg = cv2.GaussianBlur(bg, (0, 0), 34) * 0.42 + np.array([18, 22, 30], np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); bg *= (1 - 0.35 * np.clip(((xx-W/2)/(W*0.6))**2 + ((yy-H/2)/(H*0.6))**2, 0, 1))[..., None]
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
for k in range(NF):
    fr = bg.copy(); n = 9000 + k
    m = cv2.imread(f'{G}/mask/{n:04d}.png', cv2.IMREAD_UNCHANGED)
    if m is not None: a = m[..., 3:4].astype(np.float32)/255; fr = fr*(1-a) + (cv2.GaussianBlur(fr, (0, 0), 10)*0.85 + 12)*a
    fg = cv2.imread(f'{G}/front/{n:04d}.png', cv2.IMREAD_UNCHANGED)
    if fg is not None: a = fg[..., 3:4].astype(np.float32)/255; fr = fr*(1-a) + fg[..., :3].astype(np.float32)*a
    enc.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); print('slide ok')
