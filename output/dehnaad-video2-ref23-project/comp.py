"""Compositor for Dehnaad video 2 (reference-23 style).
footage (zoom / blur / colour world) -> bottom gradient (footage palette) -> behind layer -> person matte
-> frosted glass inside the mask -> front layer -> transitions."""
import cv2, numpy as np, subprocess, sys, os, math
S='/tmp/claude-0/s/175998105372/scratchpad/'
W=S+'w3/'; SRC=S+'src2/IMG_2301.MOV'
FPS=30; DUR=33.97; N=int(round(DUR*FPS)); H,Wd=1920,1080
OUT=sys.argv[1] if len(sys.argv)>1 else W+'video_noaudio.mp4'
ONLY=[float(x) for x in sys.argv[2:]]
GR=os.environ.get('GFX',W)

def clamp(v,a=0.,b=1.): return max(a,min(b,v))
def lin(t,a,b): return clamp((t-a)/(b-a))
def eOut(p): return 1-(1-p)**3
def eIn(p): return p**3
def eInOut(p): return 4*p**3 if p<.5 else 1-(-2*p+2)**3/2
def rnd(seed):
    x=math.sin(seed*12.9898+78.233)*43758.5453; return x-math.floor(x)

class Reader:
    def __init__(s,path):
        s.p=subprocess.Popen(['ffmpeg','-v','error','-i',path,'-vf','scale=1080:1920,fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
        s.idx=-1; s.last=None
    def get(s,i):
        while s.idx<i:
            b=s.p.stdout.read(H*Wd*3)
            if len(b)<H*Wd*3: break
            s.last=np.frombuffer(b,np.uint8).reshape(H,Wd,3); s.idx+=1
        return s.last
raw=Reader(SRC)

CEN=(540,720)
def zc(t):
    """zoom and its centre. ref 23 cuts between framings (hard punch-in crops) instead of effects"""
    if t<4.98:  return 1+0.03*eInOut(t/4.98),(540,700)
    if t<7.0:   return 1+0.02*lin(t,5.27,7.0),(400,700)
    if t<9.6:   return 1.0,CEN
    if t<13.39: return 1+0.025*lin(t,9.6,13.39),(520,700)
    if t<16.2:  return 1.15+0.02*lin(t,13.39,16.2),(520,640)     # hard punch-in on «مستقیم»
    if t<20.25: return 1+0.03*lin(t,16.2,20.25),(640,700)
    if t<22.72: return 1.12+0.015*lin(t,20.25,22.72),(420,700)   # hard punch-in on «بدون هزینه»
    if t<24.87: return 1+0.02*lin(t,22.72,24.87),(420,700)
    if t<29.3:  return 1+0.03*lin(t,25.83,29.3),(740,700)
    if t<31.42: return 1+0.02*lin(t,29.53,31.42),(540,700)
    if t<33.07: return 1.08+0.01*lin(t,31.42,33.07),(540,640)    # punch-in on «دهناد»
    return 1.0,CEN
def zoom(t): return zc(t)[0]
def blur(t): return 0

def scale_about(img,z,c=None):
    c=c or CEN
    if abs(z-1)<1e-4: return img
    cx,cy=c; M=np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]])
    return cv2.warpAffine(img,M,(Wd,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def gblur(img,s): return img if s<0.4 else cv2.GaussianBlur(img,(0,0),s)

yy,xx=np.mgrid[0:H,0:Wd].astype(np.float32)
d_tl=np.sqrt(xx**2+yy**2)
mask_tl=np.clip(1.15-d_tl/1900,0.35,1)[...,None]
glow_tl=np.clip(1-d_tl/1100,0,1)[...,None]**2
# bottom gradient in the palette reference's espresso browns
g=np.clip((yy/H-0.74)/0.26,0,1); g=g*g*(3-2*g)
gt=np.array([14,23,36],np.float32); gb=np.array([4,7,11],np.float32)   # espresso #24170E -> #0B0704 (palette ref)
grad_col=gt*(1-g[...,None])+gb*g[...,None]; grad_a=(g**1.2*0.85)[...,None]
rng=np.random.default_rng(3); FH=H+700
fogT=np.zeros((FH,Wd),np.float32)
for sc,wt in [(90,0.35),(220,0.4),(520,0.25)]:
    n=rng.random((FH//sc+3,Wd//sc+3)).astype(np.float32); fogT+=wt*cv2.resize(n,(Wd,FH),interpolation=cv2.INTER_CUBIC)
fogT=cv2.GaussianBlur(fogT,(0,0),40); fogT=(fogT-fogT.min())/(fogT.max()-fogT.min())
scan3=((yy.astype(int)%3)==0).astype(np.float32)[...,None]
radial_right=np.clip(1-np.sqrt((xx-1080)**2+(yy-700)**2)/1500,0,1)[...,None]

def slice_offsets(img,f,n=5,amp=40):
    out=img.copy()
    for i in range(n):
        y0=int(rnd(f*3+i)*H); h=int(30+rnd(f*7+i)*140); dx=int((rnd(f*11+i)-0.5)*2*amp)
        out[y0:y0+h]=np.roll(img[y0:y0+h],dx,axis=1)
    return out
def rgb_shift(img,d):
    d=int(round(d))
    if d==0: return img
    b,g_,r=cv2.split(img); return cv2.merge([np.roll(b,-d,axis=1),g_,np.roll(r,d,axis=1)])
def screen(a,b): return 255-(255-a)*(255-b)/255

vig=np.clip(1-0.42*(((xx-540)/600)**2+((yy-860)/1100)**2),0.45,1)[...,None]
def grade(img,k=1.0):
    """ref-23 look: warm espresso, dense; bright white office walls rolled down to warm beige,
    brown shadows, skin kept warm, strong soft vignette"""
    x=np.clip(img/255,0,1)
    lum=(0.11*x[...,0]+0.59*x[...,1]+0.30*x[...,2])[...,None]
    # highlight roll-off (knee at 0.45) + overall darker
    kl=np.where(lum>0.42,0.42+(lum-0.42)*0.5,lum)
    x=x*(kl/np.maximum(lum,1e-4))*0.83
    x=np.power(x,1.12)
    # warm split: highlights amber, shadows brown; desaturate the cool cyan of the walls
    l2=(0.11*x[...,0]+0.59*x[...,1]+0.30*x[...,2])[...,None]
    x=l2+(x-l2)*0.78
    x=x*np.array([0.66,0.86,1.14],np.float32)
    x=x+(1-l2)**3*np.array([0.01,0.03,0.07],np.float32)
    g_=x*255*vig
    return img+(g_-img)*k
def source(t,f):
    z,cc=zc(t)
    img=raw.get(min(f,N-1)).astype(np.float32)
    img=scale_about(img,z,cc)
    return np.clip(grade(img),0,255)

def post(img,t,f):
    if 24.78<=t<25.95:   # the source's red light leak -> calm dip through espresso dark (ref 23 uses no flashy transitions)
        p=lin(t,24.78,25.95); a=math.sin(math.pi*p)**0.6*0.95
        lum=(0.11*img[...,0]+0.59*img[...,1]+0.30*img[...,2])[...,None]
        flat=lum*np.array([0.55,0.75,1.0],np.float32)*0.5
        img=img*(1-a)+(flat*0.35+np.array([14,23,36],np.float32)*0.65)*a
    return img

def layer(path):
    if not os.path.exists(path): return None,None
    gx=cv2.imread(path,cv2.IMREAD_UNCHANGED); return gx[...,:3].astype(np.float32), gx[...,3:4].astype(np.float32)/255
def person_matte(t,f):
    mp=W+f'mattes/m{f:05d}.png'
    if not os.path.exists(mp): return None
    z,cc=zc(t); m=scale_about(cv2.imread(mp,0).astype(np.float32)/255,z,cc)
    return cv2.GaussianBlur(m,(0,0),max(1.2,blur(t)))[...,None]
def frost(img,Ma):
    ys,xs=np.where(Ma>0.003)
    if not len(ys): return img
    y0=max(0,ys.min()-90); y1=min(H,ys.max()+90); x0=max(0,xs.min()-90); x1=min(Wd,xs.max()+90)
    reg=img[y0:y1,x0:x1]; fr=cv2.GaussianBlur(reg,(0,0),22)
    mean=fr.mean(axis=2,keepdims=True); fr=mean+(fr-mean)*1.35; fr=fr*0.84+255*0.14
    a=Ma[y0:y1,x0:x1,None]; out=img.copy(); out[y0:y1,x0:x1]=reg*(1-a)+fr*a; return out

def frame(f):
    t=f/FPS
    img=source(t,f)
    if t<33.07: img=img*(1-grad_a)+grad_col*grad_a
    bc,ba=layer(GR+f'gfxB/g{f:05d}.png')
    if bc is not None:
        c_=img*(1-ba)+bc*ba; m=person_matte(t,f); img=c_ if m is None else c_*(1-m)+img*m
    mp=GR+f'gfxM/g{f:05d}.png'
    if os.path.exists(mp): img=frost(img,cv2.imread(mp,cv2.IMREAD_UNCHANGED)[...,3].astype(np.float32)/255)
    fc,fa=layer(GR+f'gfx/g{f:05d}.png')
    if fc is not None: img=img*(1-fa)+fc*fa
    return np.clip(post(img,t,f),0,255).astype(np.uint8)

if ONLY:
    want=sorted(int(round(t*FPS)) for t in ONLY); os.makedirs(W+'stills',exist_ok=True)
    for f in range(max(want)+1):
        if f in want: cv2.imwrite(W+f'stills/s{f:05d}.png',frame(f))
        else: raw.get(f)
    sys.exit()
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-',
    '-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
for f in range(N):
    enc.stdin.write(frame(f).tobytes())
    if f%60==0: print(f,flush=True)
enc.stdin.close(); enc.wait()
