# usage: composite.py <gfx dir> <out dir> <f0> <f1>
import sys, os, cv2, numpy as np
G,O,F0,F1=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.makedirs(O,exist_ok=True)
FPS,W,H,DUR=30,1080,1920,34.97
A='assets/'
clamp=lambda x,a=0,b=1:max(a,min(b,x)); lin=lambda t,a,b:clamp((t-a)/(b-a))
expoOut=lambda p:1 if p>=1 else 1-2**(-10*p); sIO=lambda p:p*p*(3-2*p)
class Clip:
    def __init__(s,p): s.cap=cv2.VideoCapture(p); s.fps=s.cap.get(5); s.n=int(s.cap.get(7)); s.pos=-1; s.last=None
    def at(s,t):
        i=int(clamp(round(t*s.fps),0,s.n-1))
        if i==s.pos: return s.last
        if i<s.pos or i>s.pos+40: s.cap.set(1,i); s.pos=i-1
        while s.pos<i:
            ok,f=s.cap.read(); s.pos+=1
            if ok: s.last=f
        return s.last
def sharpen(f,a=0.4):
    b=cv2.GaussianBlur(f,(0,0),1.4); return cv2.addWeighted(f,1+a,b,-a,0)
def cover(f,w=W,h=H,cx=0.5,cy=0.5,z=1.0):
    fh,fw=f.shape[:2]; s=max(w/fw,h/fh)*z
    r=cv2.resize(f,(int(fw*s+.5),int(fh*s+.5)),interpolation=cv2.INTER_LANCZOS4 if s>1 else cv2.INTER_AREA)
    x=int(clamp(r.shape[1]*cx-w/2,0,r.shape[1]-w)); y=int(clamp(r.shape[0]*cy-h/2,0,r.shape[0]-h)); return r[y:y+h,x:x+w]
IMG={}
def img(n):
    if n not in IMG: IMG[n]=cv2.imread(A+n)
    return IMG[n]
CL={}
def clip(n):
    if n not in CL: CL[n]=Clip(A+n)
    return CL[n]
def rounded_mask(w,h,r):
    m=np.zeros((h,w),np.uint8); cv2.rectangle(m,(r,0),(w-r,h),255,-1); cv2.rectangle(m,(0,r),(w,h-r),255,-1)
    for x,y in [(r,r),(w-r,r),(r,h-r),(w-r,h-r)]: cv2.circle(m,(x,y),r,255,-1,cv2.LINE_AA)
    return cv2.GaussianBlur(m,(3,3),0).astype(np.float32)[...,None]/255
def paste_card(bg,card,x,y,r=34,alpha=1.0,border=True):
    h,w=card.shape[:2]; m=rounded_mask(w,h,r)*alpha
    # shadow
    sh=np.zeros(bg.shape[:2],np.float32); sh[y+18:y+18+h,x:x+w]=m[...,0]; sh=cv2.GaussianBlur(sh,(0,0),26)*0.55
    bg=(bg.astype(np.float32)*(1-sh[...,None])).astype(np.float32)
    roi=bg[y:y+h,x:x+w]; bg[y:y+h,x:x+w]=roi*(1-m)+card.astype(np.float32)*m
    if border:
        bm=np.zeros((h,w),np.uint8); cv2.rectangle(bm,(0,0),(w-1,h-1),0,-1)
        ring=rounded_mask(w,h,r)[...,0]-np.pad(rounded_mask(w-6,h-6,r-3)[...,0],3)
        ring=np.clip(ring,0,1)[...,None]*0.35*alpha; bg[y:y+h,x:x+w]=bg[y:y+h,x:x+w]*(1-ring)+255*ring
    return np.clip(bg,0,255).astype(np.uint8)
def blurbg(f,dark=0.45):
    b=cv2.GaussianBlur(cv2.resize(cover(f),(270,480)),(0,0),9); b=cv2.resize(b,(W,H)); return (b*dark).astype(np.uint8)
def kb(n,u,z0,z1,cx0=.5,cy0=.5,cx1=.5,cy1=.5):
    e=sIO(u); return cover(img(n),cx=cx0+(cx1-cx0)*e,cy=cy0+(cy1-cy0)*e,z=z0+(z1-z0)*e)
def vclip(n,src,u_t,z0=1.0,z1=1.08,cx=.5,cy=.5,sh=0.0):
    f=clip(n).at(src); f=cover(f,cx=cx,cy=cy,z=z0+(z1-z0)*u_t)
    return sharpen(f,sh) if sh else f
# ---- shots: (start, end, fn(local t, dur)) ----
def keynote(src0):
    def f(lt,d):
        fr=clip('keynote.mp4').at(src0+lt); bg=blurbg(fr,0.42)
        cw=840; ch=int(cw*fr.shape[0]/fr.shape[1]); z=1+0.05*lt/d
        card=cover(fr,cw,ch,z=1.04*z); card=sharpen(card,0.5)
        return paste_card(bg,card,60,640)
    return f
def compare(lt,d):
    t=31.3+lt; bg=(kb('marble.jpg',lt/d,1.15,1.05)*0.38).astype(np.uint8)
    for name,x,ta,cxi in [('hands_pro.jpg',520,31.40,0.5),('blue_iphone.jpg',70,32.70,0.5)]:
        k=expoOut(lin(t,ta-0.15,ta+0.35))
        if k<=0: continue
        cw,ch=370,600; z=1.0+0.06*lin(t,ta,DUR)
        card=cover(img(name),cw,ch,cx=cxi,cy=0.5,z=z)
        if k<1: card=cv2.GaussianBlur(card,(0,0),0.1+(1-k)*14)
        yoff=int((1-k)*40); bg=paste_card(bg,card,x,500+yoff,r=30,alpha=k)
    return bg
SH=[(0.00,3.32,lambda lt,d: vclip('hero.mp4',2.99+lt*0.875,lt/d,1.02,1.10,sh=0.35)),
    (3.32,5.40,keynote(0.4)),
    (5.40,6.95,keynote(31.05)),
    (6.95,8.05,lambda lt,d: kb('rose_iphone.png',lt/d,1.12,1.0,.5,.45,.5,.5)),
    (8.05,10.0,lambda lt,d: vclip('bowl.mp4',0.0+lt,lt/d,1.0,1.10)),
    (10.0,12.45,lambda lt,d: vclip('factory.mp4',15.2+lt,lt/d,1.0,1.08,sh=0.6)),
    (12.45,14.45,lambda lt,d: kb('gold_hands.jpg',lt/d,1.0,1.12,.5,.5,.5,.52)),
    (14.45,16.45,lambda lt,d: kb('ceramic_waves.jpg',lt/d,1.18,1.04,.45,.5,.55,.5)),
    (16.45,19.05,lambda lt,d: kb('hammer.jpg',lt/d,1.0,1.12,.5,.5,.5,.45)),
    (19.05,20.95,lambda lt,d: vclip('shaping.mp4',1.1+lt,lt/d,1.0,1.06)),
    (20.95,22.65,lambda lt,d: vclip('shatter.mp4',1.58+lt*0.8,lt/d,1.0,1.08)),
    (22.65,24.0,lambda lt,d: kb('cracked.jpg',lt/d,1.12,1.0)),
    (24.0,27.1,lambda lt,d: vclip('exploded.mp4',0.0+lt*0.95,lt/d,1.0,1.06)),
    (27.1,29.35,lambda lt,d: vclip('money.mp4',0.2+lt,lt/d,1.0,1.08)),
    (29.35,31.3,lambda lt,d: kb('white_hands.jpg',lt/d,1.0,1.1,.5,.5,.5,.45)),
    (31.3,DUR,compare)]
CUTS=[s[0] for s in SH[1:]]
def shot_frame(t):
    for a,b,fn in SH:
        if a<=t<b or (b==DUR and t>=a): return fn(t-a,b-a)
    return SH[-1][2](t-SH[-1][0],DUR-SH[-1][0])
def zoomblur(img,amt,n=7):
    if amt<0.004: return img
    acc=np.zeros(img.shape,np.float32)
    for i in range(n):
        z=1+amt*i/(n-1); M=np.float32([[z,0,540-540*z],[0,z,960-960*z]])
        acc+=cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    return (acc/n).astype(np.uint8)
TD=0.14
def frame(t):
    f=shot_frame(t)
    for c in CUTS:
        if c-TD<=t<c+TD:
            p=(t-(c-TD))/(2*TD)
            amt=0.16*(1-abs(2*p-1))
            f=zoomblur(f,amt)
            if abs(t-c)<1/FPS: pass
    return f
# grading overlays: top/bottom gradient for text, vignette
yy=np.linspace(0,1,H)[:,None]
GRAD=np.clip(1-0.55*np.clip((0.42-yy)/0.42,0,1)**1.3-0.45*np.clip((yy-0.62)/0.38,0,1)**1.4,0,1)
xx=np.linspace(-1,1,W)[None,:]; VIG=1-0.18*np.clip((xx**2+(np.linspace(-1,1,H)[:,None])**2-0.4),0,2)
SHADE=(GRAD*VIG).astype(np.float32)[...,None]
rng=np.random.default_rng(1)
for fi in range(F0,F1):
    t=fi/FPS; f=frame(t).astype(np.float32)*SHADE
    if t<0.25: f*=expoOut(t/0.25)
    g=cv2.imread(f'{G}/{fi:05d}.png',cv2.IMREAD_UNCHANGED)
    if g is not None:
        a=g[...,3:4].astype(np.float32)/255; f=f*(1-a)+g[...,:3].astype(np.float32)*a
    f+=rng.normal(0,1.4,(H//2,W//2,1)).repeat(2,0).repeat(2,1)
    cv2.imwrite(f'{O}/{fi:05d}.jpg',np.clip(f,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
