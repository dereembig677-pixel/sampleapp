# white.py VIDEO y0 y1 [thr] -> per-frame bright-pixel count + bbox (source px) in band y0..y1
import sys,subprocess,numpy as np
v=sys.argv[1]; y0=int(sys.argv[2]); y1=int(sys.argv[3]); thr=int(sys.argv[4]) if len(sys.argv)>4 else 225
p=subprocess.Popen(['ffmpeg','-v','error','-i',v,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
W,H=720,1280; n=0; prev=None
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3)[y0:y1]
    m=(a.min(2)>thr)
    c=int(m.sum())
    if c>30:
        ys,xs=np.nonzero(m); bb=(xs.min(),ys.min()+y0,xs.max(),ys.max()+y0)
    else: bb=None
    print(f"{n:4d} {n/30:6.2f} {c:6d} {bb}")
    n+=1
