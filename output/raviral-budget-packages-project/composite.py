"""Compositor for the Raviral budget-packages reel (same maximal style as raviral v3).
No colour grade: only geometric zooms, zoom-blur at cuts, and graphics (back layer behind the speaker via matte).
usage: python3 composite.py preview DIR t1 t2 ... | python3 composite.py render out.mp4 DIR
"""
import sys, os, subprocess, numpy as np, cv2
ROOT=os.path.dirname(os.path.abspath(__file__))
SRC=os.path.join(ROOT,'..','raw','src.mp4'); MASK=os.path.join(ROOT,'..','mask')
FACES=np.load(os.path.join(ROOT,'faces.npy'))
W,H,FPS=1080,1920,30
def clamp(x,a=0.0,b=1.0): return max(a,min(b,x))
def e_io(p): return 4*p**3 if p<.5 else 1-(-2*p+2)**3/2
def lerp(a,b,p): return a+(b-a)*p
CUTS=[0,157,303,419,552,10**6]
ZK=[
 [(0,1.0),(0.55,1.0),(0.85,1.09),(2.35,1.10),(2.75,1.02),(5.23,1.06)],
 [(5.23,1.10),(5.6,1.04),(8.5,1.06),(8.8,1.13),(10.1,1.14)],
 [(10.1,1.12),(10.5,1.03),(13.35,1.06),(13.65,1.12),(13.97,1.12)],
 [(13.97,1.12),(14.4,1.03),(17.1,1.06),(17.4,1.12),(18.4,1.13)],
 [(18.4,1.12),(18.8,1.02),(19.8,1.04),(20.1,1.12),(20.9,1.12),(21.3,1.03),(22.5,1.05),(22.8,1.12),(24.1,1.12),(24.6,1.02),(25.5,1.03),(25.8,1.10),(27.4,1.11),(27.9,1.02),(29.3,1.06)],
]
def shot_of(i):
    for k in range(len(CUTS)-1):
        if CUTS[k]<=i<CUTS[k+1]: return k
def zoom_at(k,t):
    z=ZK[k]
    if t<=z[0][0]: return z[0][1]
    for (t0,s0),(t1,s1) in zip(z,z[1:]):
        if t0<=t<=t1:
            p=(t-t0)/(t1-t0) if t1>t0 else 1
            return lerp(s0,s1,e_io(p) if (t1-t0)<1.2 else p)
    return z[-1][1]
def zoom_img(img,s,anchor):
    if abs(s-1)<1e-4: return img
    ax,ay=anchor; tx=ax-s*ax; ty=ay-s*ay
    tx=min(0,max(W-s*W,tx)); ty=min(0,max(H-s*H,ty))
    return cv2.warpAffine(img,np.float32([[s,0,tx],[0,s,ty]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def zoom_blur(img,k,anchor,n=8):
    if k<0.004: return img
    acc=np.zeros(img.shape,np.float32)
    for j in range(n): acc+=zoom_img(img,1+k*j/(n-1),anchor).astype(np.float32)
    return (acc/n).astype(np.uint8)
TRANS=CUTS[1:-1]
def talking(src,i,t):
    k=shot_of(i); face=tuple(FACES[min(i,len(FACES)-1)]); s=zoom_at(k,t)
    img=zoom_img(src,s,face)
    for c in TRANS:
        d=i-c
        if -4<=d<0: img=zoom_blur(img,0.10*((d+5)/4)**2,face)
        elif 0<=d<4: img=zoom_blur(img,0.10*((4-d)/4)**2,face)
    return img
def load_mask(i,t):
    p=os.path.join(MASK,f'{i:05d}.png')
    if not os.path.exists(p): return None
    m=cv2.resize(cv2.imread(p,0),(W,H),interpolation=cv2.INTER_LINEAR)
    m=zoom_img(m,zoom_at(shot_of(i),t),tuple(FACES[min(i,len(FACES)-1)]))
    return cv2.GaussianBlur(m,(0,0),1.5).astype(np.float32)/255
def over(img,ov,keep=None):
    a=ov[...,3:4].astype(np.float32)/255
    if keep is not None: a=a*(1-keep[...,None])
    return (img.astype(np.float32)*(1-a)+ov[...,:3].astype(np.float32)*a).astype(np.uint8)
LEAKS=[(20.30,0,(71,59,255)),(23.52,W,(71,59,255)),(26.68,0,(106,196,247)),(2.54,W,(106,196,247))]
def leaks(img,t):
    L=None
    for t0,x,col in LEAKS:
        a=clamp((t-t0)/0.12)*(1-clamp((t-t0-0.12)/0.5))
        if a<=0: continue
        yy,xx=np.mgrid[0:H:8,0:W:8].astype(np.float32)
        g=np.exp(-(((xx-x)**2)/(2*380**2)+((yy-900)**2)/(2*700**2)))[...,None]*np.array(col,np.float32)*0.8*a
        L=g if L is None else L+g
    if L is None: return img
    l=cv2.resize(L,(W,H),interpolation=cv2.INTER_LINEAR)/255; f=img.astype(np.float32)/255
    return ((1-(1-f)*(1-l))*255).astype(np.uint8)
def compose(src,i,front,back):
    t=i/FPS; img=leaks(talking(src,i,t),t)
    if back is not None: img=over(img,back,load_mask(i,t))
    if front is not None: img=over(img,front)
    return img
def read_frames():
    p=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,bufsize=W*H*3*4)
    i=0
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        yield i,np.frombuffer(b,np.uint8).reshape(H,W,3); i+=1
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='preview':
        D=sys.argv[2]; ts=[float(x) for x in sys.argv[3:]]; os.makedirs(os.path.join(ROOT,'prev_comp'),exist_ok=True)
        want={int(round(t*FPS)):t for t in ts}
        for i,f in read_frames():
            if i in want:
                t=want[i]; rd=lambda L: cv2.imread(os.path.join(ROOT,D,f'{L}_t{t:.2f}.png'),cv2.IMREAD_UNCHANGED)
                cv2.imwrite(os.path.join(ROOT,'prev_comp',f't{t:05.2f}.jpg'),compose(f,i,rd('f'),rd('b')),[cv2.IMWRITE_JPEG_QUALITY,85])
            if i>max(want): break
    else:
        out=sys.argv[2]; D=sys.argv[3]
        enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',SRC,
            '-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-color_primaries','bt709',
            '-color_trc','bt709','-colorspace','bt709','-c:a','copy','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
        for i,f in read_frames():
            rd=lambda L: cv2.imread(os.path.join(ROOT,D,f'{L}_{i:05d}.png'),cv2.IMREAD_UNCHANGED)
            enc.stdin.write(compose(f,i,rd('f'),rd('b')).tobytes())
            if i%100==0: print('frame',i,flush=True)
        enc.stdin.close(); enc.wait()
