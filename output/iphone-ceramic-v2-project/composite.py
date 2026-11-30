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
F3D='../proj3d/frames3d/'
def three(lt,d,t0):
    fi=int(round((t0+lt)*FPS)); f=cv2.imread(F3D+f'{fi:05d}.jpg')
    if f is None:
        for k in range(1,4):
            f=cv2.imread(F3D+f'{fi-k:05d}.jpg')
            if f is not None: break
    return f
def T3(t0): return lambda lt,d: three(lt,d,t0)
def keynote(src0):
    def f(lt,d):
        fr=clip('keynote.mp4').at(src0+lt); bg=blurbg(fr,0.40)
        cw=820; ch=int(cw*fr.shape[0]/fr.shape[1]); z=1+0.05*lt/d
        card=sharpen(cover(fr,cw,ch,z=1.04*z),0.5)
        return paste_card(bg,card,72,600)
    return f
def factory(lt,d):
    fr=clip('factory.mp4').at(15.2+lt); bg=blurbg(fr,0.40)
    cw,ch=560,996; card=sharpen(cover(fr,cw,ch,z=1+0.05*lt/d),0.5)
    return paste_card(bg,card,202,300)
SH=[(0.00,3.40,T3(0.0)),
    (3.40,5.40,keynote(0.4)),
    (5.40,6.95,keynote(31.05)),
    (6.95,8.05,lambda lt,d: kb('white_dark.jpg',lt/d,1.10,1.0,.5,.5,.5,.5)),
    (8.05,10.0,T3(8.05)),
    (10.0,12.45,factory),
    (12.45,14.45,lambda lt,d: kb('white_teal.jpg',lt/d,1.0,1.10,.5,.45,.5,.42)),
    (14.45,16.45,T3(14.45)),
    (16.45,19.05,lambda lt,d: kb('white_closeup.jpg',lt/d,1.0,1.10,.5,.45,.55,.42)),
    (19.05,20.95,lambda lt,d: vclip('shaping.mp4',1.1+lt,lt/d,1.0,1.06)),
    (20.95,22.65,lambda lt,d: vclip('shatter.mp4',1.58+lt*0.8,lt/d,1.0,1.08)),
    (22.65,24.0,lambda lt,d: kb('broken_plate.jpg',lt/d,1.15,1.02)),
    (24.0,27.1,T3(24.0)),
    (27.1,29.35,lambda lt,d: vclip('money.mp4',0.2+lt,lt/d,1.0,1.08)),
    (29.35,31.3,lambda lt,d: kb('white_hands.jpg',lt/d,1.0,1.1,.5,.5,.5,.45)),
    (31.3,DUR,T3(31.3))]
IS3D={0,4,7,12,15}
CUTS=[s[0] for s in SH[1:]]
def grade(f):
    x=f.astype(np.float32)/255; l=x.mean(2,keepdims=True); x=l+(x-l)*0.8
    x=np.clip((x-0.5)*1.08+0.47,0,1); x=x*np.array([1.03,1.0,0.96],np.float32)  # BGR: cool shadows/neutral highlights
    return (np.clip(x,0,1)*255).astype(np.uint8)
def shot_frame(t):
    for k,(a,b,fn) in enumerate(SH):
        if a<=t<b or (b==DUR and t>=a):
            f=fn(t-a,b-a); return f if k in IS3D else grade(f)
    return SH[-1][2](t-SH[-1][0],DUR-SH[-1][0])
def zoomblur(img,amt,n=7):
    if amt<0.004: return img
    acc=np.zeros(img.shape,np.float32)
    for i in range(n):
        z=1+amt*i/(n-1); M=np.float32([[z,0,540-540*z],[0,z,960-960*z]])
        acc+=cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    return (acc/n).astype(np.uint8)
TD=0.14
# per-cut transition: z zoom-blur, w whip (directional blur slide), c hard cut, f short flash
CT={3.40:'z',5.40:'c',6.95:'w',8.05:'z',10.0:'w',12.45:'c',14.45:'z',16.45:'w',19.05:'c',20.95:'f',22.65:'c',24.0:'z',27.1:'w',29.35:'c',31.3:'z'}
def hblur(img,k):
    k=int(k)|1
    if k<3: return img
    ker=np.zeros((k,k),np.float32); ker[k//2,:]=1/k; return cv2.filter2D(img,-1,ker)
def frame(t):
    f=shot_frame(t)
    for c,ty in CT.items():
        if not (c-TD<=t<c+TD): continue
        p=(t-(c-TD))/(2*TD); e=1-abs(2*p-1)
        if ty=='z': f=zoomblur(f,0.16*e)
        elif ty=='w':
            dx=int((1 if t<c else -1)*e*e*260); f=hblur(np.roll(f,dx,axis=1),e*90)
        elif ty=='f' and t>=c: f=cv2.addWeighted(f,1.0,np.full_like(f,255),0.55*(1-lin(t,c,c+0.12)),0)
    return f
# grading overlays: top/bottom gradient for text, vignette
yy=np.linspace(0,1,H)[:,None]
GRAD=np.clip(1-0.5*np.clip((0.40-yy)/0.40,0,1)**1.3-0.35*np.clip((yy-0.62)/0.38,0,1)**1.4,0,1)
xx=np.linspace(-1,1,W)[None,:]; VIG=1-0.18*np.clip((xx**2+(np.linspace(-1,1,H)[:,None])**2-0.4),0,2)
SHADE=(GRAD*VIG).astype(np.float32)[...,None]
rng=np.random.default_rng(1)
for fi in range(F0,F1):
    t=fi/FPS; f=frame(t).astype(np.float32)*SHADE
    if t<0.12: f*=expoOut(t/0.12)
    g=cv2.imread(f'{G}/{fi:05d}.png',cv2.IMREAD_UNCHANGED)
    if g is not None:
        a=g[...,3:4].astype(np.float32)/255; f=f*(1-a)+g[...,:3].astype(np.float32)*a
    f+=rng.normal(0,1.4,(H//2,W//2,1)).repeat(2,0).repeat(2,1)
    cv2.imwrite(f'{O}/{fi:05d}.jpg',np.clip(f,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
