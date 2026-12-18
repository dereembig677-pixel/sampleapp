import sys, os, numpy as np, cv2
S='/tmp/claude-0/s/212185641138/scratchpad/'; C=S+'client/'; E=S+'edit/'
FPS=30; N=689
def ease(p): p=min(max(p,0),1); return 1-2**(-10*p) if p<1 else 1
def punch(t):
    s=1.0
    for t0,t1,amt,out in [(6.52,9.46,.12,0),(13.85,15.59,.12,8),(18.75,19.63,.08,8)]:
        if t0<=t<t1: s=1+amt*ease((t-t0)/(17/FPS))
        elif out and t1<=t<t1+out/FPS: s=1+amt*(1-ease((t-t1)/(out/FPS)))
    return s
ANCH={0:(540,760)}
def anchor(t): return (560,700) if t<12.28 else ((700,760) if t<17.55 else (620,760))
PEAKS=[3.40,9.46,12.28,17.55]
PROF={-4:.12,-3:.3,-2:.55,-1:.82,0:.88,1:.55,2:.28,3:.1}
def flash(i):
    for pk in PEAKS:
        d=i-round(pk*FPS)
        if d in PROF: return PROF[d]
    return 0
def rd(p,flag=cv2.IMREAD_UNCHANGED):
    return cv2.imread(p,flag) if os.path.exists(p) else None
def matte(i):
    ms=[rd(f'{C}m30/{j:04d}.png',0) for j in (i-1,i,i+1) if 0<=j<N]
    ms=[m for m in ms if m is not None]
    return np.median(np.stack(ms),0).astype(np.float32)/255 if len(ms)>1 else ms[0].astype(np.float32)/255
def over(dst,rgba):
    a=rgba[...,3:4].astype(np.float32)/255
    return dst*(1-a)+rgba[...,:3].astype(np.float32)*a
def frame(i):
    t=i/FPS
    img=cv2.imread(f'{C}f30/{i:04d}.jpg').astype(np.float32)
    b=rd(f'{E}b/{i:04d}.png')
    if b is not None:
        m=matte(i)[...,None]
        a=b[...,3:4].astype(np.float32)/255*(1-m)
        img=img*(1-a)+b[...,:3].astype(np.float32)*a
    s=punch(t)
    if s>1.0005:
        ax,ay=anchor(t); M=np.float32([[s,0,ax*(1-s)],[0,s,ay*(1-s)]])
        img=cv2.warpAffine(img,M,(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    f=rd(f'{E}f/{i:04d}.png')
    if f is not None: img=over(img,f)
    k=flash(i)
    if k:
        g=cv2.GaussianBlur(img,(0,0),6*k)
        img=g*(1-k*.85)+np.float32([240,250,255])*k*.85
    return np.clip(img,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='test':
        os.makedirs(E+'test',exist_ok=True)
        for i in map(int,sys.argv[2].split(',')): cv2.imwrite(f'{E}test/{i:04d}.jpg',frame(i))
    else:
        out=sys.stdout.buffer
        for i in range(N): out.write(frame(i).tobytes())
