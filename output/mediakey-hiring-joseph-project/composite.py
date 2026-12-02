import subprocess, numpy as np, cv2, sys, os
src, ovd, out = sys.argv[1], sys.argv[2], sys.argv[3]
W,H,FPS=1080,1920,30
def eo(p): p=min(max(p,0),1); return 1-(1-p)**3
def framing(t):
    if t<6.32: s,cy=1.35,711; s*=1+0.15*(1-eo(t/0.2))
    elif t<12.36: s,cy=1.48,600
    else: s,cy=1.35,711; s*=1+0.08*(1-eo((t-12.36)/(8/30)))
    cy=max(cy,960/s); return s,cy
dec=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-',
    '-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
n=0
while True:
    buf=dec.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    f=np.frombuffer(buf,np.uint8).reshape(H,W,3); t=n/FPS
    s,cy=framing(t); cw,ch=W/s,H/s
    M=np.float32([[s,0,-(540-cw/2)*s],[0,s,-(cy-ch/2)*s]])
    g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
    p=os.path.join(ovd,f'{min(n,467):04d}.png')
    o=cv2.imread(p,cv2.IMREAD_UNCHANGED)
    if o is not None:
        o=cv2.cvtColor(o,cv2.COLOR_BGRA2RGBA).astype(np.float32); a=o[...,3:]/255
        g=(g.astype(np.float32)*(1-a)+o[...,:3]*a).astype(np.uint8)
    enc.stdin.write(g.tobytes()); n+=1
enc.stdin.close(); enc.wait(); print('frames',n)
