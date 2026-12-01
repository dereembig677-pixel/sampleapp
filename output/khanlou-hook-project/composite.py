import cv2,numpy as np,os,sys
from multiprocessing import Pool
FPS=30; N=156; OUT='out'; os.makedirs(OUT,exist_ok=True)
def eo(p): return 1 if p>=1 else 1-2**(-10*p)
def eio(p): return 4*p**3 if p<.5 else 1-(-2*p+2)**3/2
cl=lambda v,a=0,b=1:max(a,min(b,v))
# camera keys: (t, scale, cx, cy, ease-to-this-key)
K=[(0.00,1.16,565,840,'io'),(1.04,1.24,565,800,'io'),(1.32,1.46,565,668,'eo'),(2.14,1.50,565,662,'io'),
   (2.34,1.62,565,650,'eo'),(3.18,1.70,565,646,'io'),(3.44,1.46,565,668,'eo'),(4.78,1.53,565,662,'io'),(5.20,1.40,565,700,'io')]
def cam(t):
    for a,b in zip(K,K[1:]):
        if t<=b[0]:
            p=cl((t-a[0])/(b[0]-a[0])); e=eo(p) if b[4]=='eo' else eio(p)
            s,cx,cy=[a[i]+(b[i]-a[i])*e for i in (1,2,3)]; break
    else: s,cx,cy=K[-1][1:4]
    cy=cl(cy,960/s,1920-960/s); cx=cl(cx,540/s,1080-540/s); return s,cx,cy
def M(t):
    s,cx,cy=cam(t); return np.float32([[s,0,540-cx*s],[0,s,960-cy*s]])
def warp(img,t,sub=1,interp=cv2.INTER_CUBIC):
    if sub==1: return cv2.warpAffine(img,M(t),(1080,1920),flags=interp,borderMode=cv2.BORDER_REFLECT)
    acc=None
    for k in range(sub):
        w=cv2.warpAffine(img,M(t-(k/sub)*(1/FPS)*0.5),(1080,1920),flags=interp,borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        acc=w if acc is None else acc+w
    return acc/sub
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32); R2=((xx-540)/620)**2+((yy-900)/1050)**2
VIG=(1-0.20*np.clip(R2,0,1.6)**1.3)[...,None].astype(np.float32)
def grade(bgr):  # float 0..1 BGR -> graded; warm cream highlights, walnut shadows (palette of the room)
    x=bgr.astype(np.float32)/255 if bgr.dtype==np.uint8 else bgr/255
    x=x-0.10*x**4                                # roll off the bright white wall
    l=(0.114*x[...,0]+0.587*x[...,1]+0.299*x[...,2])[...,None]
    x=x+0.16*(x-0.5)*(1-np.abs(2*x-1))           # gentle S-curve
    sh=(1-l)**2; hi=l**2
    x=x+sh*np.float32([-0.012,0.004,0.022])      # walnut shadows (B,G,R)
    x=x*(1-0.10*hi)+0.10*hi*np.float32([0.84,0.92,0.98])  # cream highlights
    g=(0.114*x[...,0]+0.587*x[...,1]+0.299*x[...,2])[...,None]; x=g+(x-g)*1.06
    return np.clip(x,0,1)
def rrmask(w,h,r):
    m=np.zeros((h,w),np.uint8); cv2.rectangle(m,(r,0),(w-r,h),255,-1); cv2.rectangle(m,(0,r),(w,h-r),255,-1)
    for c in [(r,r),(w-r,r),(r,h-r),(w-r,h-r)]: cv2.circle(m,c,r,255,-1,cv2.LINE_AA)
    return m.astype(np.float32)/255
CX,CY,CW,CH,CR=90,270,900,540,40; CM=rrmask(CW,CH,CR)
def over(dst,rgba_u8):
    a=rgba_u8[...,3:4].astype(np.float32)/255; c=rgba_u8[...,:3].astype(np.float32)/255
    return dst*(1-a)+c*a
def card(t):
    # returns (img float, alpha, yoffset, blur) or None
    if t<3.24 or t>4.95: return None
    pi=eo(cl((t-3.24)/0.30)); po=cl((t-4.72)/0.22)**3
    if t<3.90: f='brf/a_%03d.png'%min(30,max(1,int((t-3.20)*FPS)+8)); zt=(t-3.2)/0.7
    else: f='brf/b_%03d.png'%min(39,max(1,int((t-3.90)*FPS)+1)); zt=(t-3.9)/1.0
    im=cv2.imread(f); z=1.0+0.06*zt
    h,w=im.shape[:2]; sc=max(CW/w,CH/h)*z; im=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    y0=(im.shape[0]-CH)//2; x0=(im.shape[1]-CW)//2; im=grade(im[y0:y0+CH,x0:x0+CW])
    fl=max(0,1-abs(t-3.90)/0.07)                 # warm cream flash on the swap
    im=im*(1-fl*0.85)+fl*0.85*np.float32([0.80,0.92,0.98])
    return im,pi*(1-po),-(1-pi)*160-po*520,(1-pi)*20+po*30
rng=np.random.default_rng(7)
def frame(i):
    t=i/FPS; src=cv2.imread('src/%04d.png'%(i+1))
    s0=cam(t)[0]; s1=cam(t-1/FPS)[0]; sub=4 if abs(s0-s1)>0.012 else 1
    base=grade(warp(src,t,sub))
    mf='mat/%04d.png'%(i+1); dim=eo(cl((t-2.16)/0.20))*(1-cl((t-3.04)/0.18))
    back=cv2.imread('gf/back_%04d.png'%i,cv2.IMREAD_UNCHANGED)
    if os.path.exists(mf) and (dim>0 or back[...,3].max()>0):
        m=warp(cv2.imread(mf,0),t,1,cv2.INTER_LINEAR).astype(np.float32)[...,None]/255
        m=cv2.GaussianBlur(m,(0,0),1.2)[...,None]
        bg=base*(1-0.62*dim)+dim*0.62*np.float32([0.08,0.11,0.16])*base   # walnut spotlight dim of background
        bg=over(bg,back); base=bg*(1-m)+base*m
    base=base*VIG
    c=card(t)
    if c:
        im,a,dy,bl=c; dy=int(dy); y=CY+dy
        lay=np.zeros_like(base); al=np.zeros((1920,1080),np.float32)
        y0,y1=max(0,y),min(1920,y+CH)
        if y1>y0:
            lay[y0:y1,CX:CX+CW]=im[y0-y:y1-y]; al[y0:y1,CX:CX+CW]=CM[y0-y:y1-y]*a
            sh=cv2.GaussianBlur(al,(0,0),28); sh=np.roll(sh,22,0)*0.45; base=base*(1-sh[...,None])
            brd=np.zeros((1920,1080),np.float32); cv2.rectangle(brd,(0,0),(1,1),0)
            e=np.zeros((CH,CW),np.uint8); cv2.rectangle(e,(0,0),(CW-1,CH-1),255,4); e=(e.astype(np.float32)/255)*CM
            ring=CM-cv2.erode(CM,np.ones((5,5),np.uint8))
            if bl>0.5:
                k=int(bl)*2+1; lay=cv2.GaussianBlur(lay,(1,k),0); al=cv2.GaussianBlur(al,(1,k),0)
            base=base*(1-al[...,None])+lay*al[...,None]
            rr=np.zeros((1920,1080),np.float32); rr[y0:y1,CX:CX+CW]=ring[y0-y:y1-y]*a*0.7
            base=base*(1-rr[...,None])+rr[...,None]*np.float32([0.66,0.86,0.96])
    base=over(base,cv2.imread('gf/front_%04d.png'%i,cv2.IMREAD_UNCHANGED))
    n=np.random.default_rng(i).normal(0,0.012,(1920,1080,1)).astype(np.float32)
    base=np.clip(base+n,0,1)
    cv2.imwrite(f'{OUT}/{i:04d}.png',(base*255+0.5).astype(np.uint8))
if __name__=='__main__':
    ids=[int(a) for a in sys.argv[1:]] or list(range(N))
    with Pool(4) as p: p.map(frame,ids)
