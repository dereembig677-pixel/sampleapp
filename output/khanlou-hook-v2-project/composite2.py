import cv2,numpy as np,os,sys
from multiprocessing import Pool
FPS=30; N=156; OUT='out2'; os.makedirs(OUT,exist_ok=True)
def eo(p): return 1 if p>=1 else 1-2**(-10*p)
def co(p): return 1-(1-min(1,p))**3
def eio(p): return 4*p**3 if p<.5 else 1-(-2*p+2)**3/2
cl=lambda v,a=0,b=1:max(a,min(b,v))
# (t, scale, cx, cy, ease)  -- fly-in hook, push, (hidden reframe under the UI panel), slow push, reframe for card, gentle pull
K=[(0.00,1.62,565,700,'io'),(0.42,1.24,565,800,'co'),(1.12,1.29,565,792,'io'),(1.13,1.55,565,690,'io'),
   (2.12,1.55,565,690,'io'),(3.20,1.62,565,688,'io'),(3.50,1.40,565,686,'eo'),(4.70,1.43,565,686,'io'),(5.20,1.36,565,710,'io')]
def cam(t):
    for a,b in zip(K,K[1:]):
        if t<=b[0]:
            p=cl((t-a[0])/(b[0]-a[0])); e=eo(p) if b[4]=='eo' else (co(p) if b[4]=='co' else eio(p))
            s,cx,cy=[a[i]+(b[i]-a[i])*e for i in (1,2,3)]; break
    else: s,cx,cy=K[-1][1:4]
    return s,cl(cx,540/s,1080-540/s),cl(cy,960/s,1920-960/s)
def M(t):
    s,cx,cy=cam(t); return np.float32([[s,0,540-cx*s],[0,s,960-cy*s]])
def warp(img,t):
    s0=cam(t)[0]; s1=cam(t-1/FPS)[0]
    if abs(s0-s1)<0.01 or abs(s0-s1)>0.2: return cv2.warpAffine(img,M(t),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    n=6; return sum(cv2.warpAffine(img,M(t-k/n/FPS*0.6),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).astype(np.float32) for k in range(n))/n
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32); R2=((xx-540)/600)**2+((yy-940)/1000)**2
VIG=(1-0.30*np.clip(R2,0,1.8)**1.2)[...,None].astype(np.float32)
def grade(bgr):   # warm, slightly moodier base (reference: warm-dark), skin protected
    x=bgr/255.0 if bgr.dtype!=np.float32 else bgr/255.0
    x=x.astype(np.float32)*0.97
    x=x-0.16*x**4                                  # roll off the white wall
    x=x+0.20*(x-0.5)*(1-np.abs(2*x-1))             # contrast
    l=(0.114*x[...,0]+0.587*x[...,1]+0.299*x[...,2])[...,None]
    x=x+((1-l)**2)*np.float32([-0.018,0.002,0.026])   # warm walnut shadows (BGR)
    x=x*(1-0.10*l**2)+0.10*l**2*np.float32([0.80,0.91,0.99])  # cream/amber highlights
    g=(0.114*x[...,0]+0.587*x[...,1]+0.299*x[...,2])[...,None]; x=g+(x-g)*1.05
    return np.clip(x,0,1)
def ld(p,flag=cv2.IMREAD_UNCHANGED): return cv2.imread(p,flag)
def over(dst,rgba):
    a=rgba[...,3:4].astype(np.float32)/255; return dst*(1-a)+rgba[...,:3].astype(np.float32)/255*a
WX,WY,WW,WH=80+30,290+196,920-60,600-226
def broll(t):
    if t<3.88: f='brf/a_%03d.png'%min(30,max(1,int((t-3.2)*FPS)+8)); z=1+0.05*(t-3.2)/0.7
    else: f='brf/b_%03d.png'%min(39,max(1,int((t-3.88)*FPS)+1)); z=1+0.05*(t-3.88)
    im=cv2.imread(f); h,w=im.shape[:2]; sc=max(WW/w,WH/h)*z
    im=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); y0=(im.shape[0]-WH)//2; x0=(im.shape[1]-WW)//2
    im=grade(im[y0:y0+WH,x0:x0+WW].astype(np.float32))
    # 4-frame crossfade at the swap
    if 3.82<=t<3.88:
        a=(t-3.82)/0.06; b=cv2.imread('brf/b_001.png'); b=cv2.resize(b,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
        y0=(b.shape[0]-WH)//2; x0=(b.shape[1]-WW)//2; im=im*(1-a)+grade(b[y0:y0+WH,x0:x0+WW].astype(np.float32))*a
    out=np.zeros((1920,1080,3),np.float32); out[WY:WY+WH,WX:WX+WW]=im; return out
def frame(i):
    t=i/FPS
    base=grade(warp(ld('src/%04d.png'%(i+1),cv2.IMREAD_COLOR),t))*VIG
    g=ld('g2/glass_%04d.png'%i)[...,3].astype(np.float32)/255
    if g.max()>0:
        fr=cv2.GaussianBlur(base,(0,0),26)*0.48+np.float32([0.035,0.045,0.06])
        sh=np.roll(cv2.GaussianBlur(g,(0,0),30),24,0)*0.45; base=base*(1-sh[...,None])
        base=base*(1-g[...,None])+fr*g[...,None]
        wv=ld('g2/win_%04d.png'%i)[...,3].astype(np.float32)/255
        if wv.max()>0: base=base*(1-wv[...,None])+broll(t)*wv[...,None]
    base=over(base,ld('g2/front_%04d.png'%i))
    base=np.clip(base+np.random.default_rng(i).normal(0,0.010,(1920,1080,1)).astype(np.float32),0,1)
    cv2.imwrite(f'{OUT}/{i:04d}.png',(base*255+0.5).astype(np.uint8))
if __name__=='__main__':
    ids=[int(a) for a in sys.argv[1:]] or list(range(N))
    with Pool(4) as p: p.map(frame,ids)
