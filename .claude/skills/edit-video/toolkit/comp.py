import cv2, numpy as np, subprocess, sys, os, math
S='/tmp/claude-0/s/175998105372/scratchpad/'
W=S+'work/'; SRC=S+'src/'
FPS=30; DUR=37.4; N=int(round(DUR*FPS)); H,Wd=1920,1080
OUT=sys.argv[1] if len(sys.argv)>1 else W+'video_noaudio.mp4'
ONLY=[float(x) for x in sys.argv[2:]]
GR=os.environ.get('GFX',W)  # root holding gfx/ gfxB/ gfxM/  # optional: render only these times to PNGs

def clamp(v,a=0.,b=1.): return max(a,min(b,v))
def lin(t,a,b): return clamp((t-a)/(b-a))
def eOut(p): return 1-(1-p)**3
def eIn(p): return p**3
def eInOut(p): return 4*p**3 if p<.5 else 1-(-2*p+2)**3/2

class Reader:
    def __init__(s,path,scale_raw=False):
        vf='scale=1080:-2,crop=1080:1920' if scale_raw else 'null'
        s.p=subprocess.Popen(['ffmpeg','-v','error','-i',path,'-vf',vf+',fps=30','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
        s.idx=-1; s.last=None
    def get(s,i):
        while s.idx<i:
            b=s.p.stdout.read(H*Wd*3)
            if len(b)<H*Wd*3: break
            s.last=np.frombuffer(b,np.uint8).reshape(H,Wd,3); s.idx+=1
        return s.last
    def seekget(s,t): return s.get(int(round(t*FPS)))

raw=Reader(SRC+'raw.mp4',True)
apps=[Reader(W+'app0.mp4'),Reader(W+'app1.mp4'),Reader(W+'app2.mp4')]
APP=[(14.50,17.72),(17.72,21.20),(21.20,23.42)]

# shots: (start, centre)
def centre(t):
    if t<10.8: return (560,520)
    if t<29.167: return (510,840)
    if t<33.867: return (580,740)
    return (580,700)
def zoom(t):
    if t<6.55: return 1+0.03*eInOut(t/6.55)
    if t<10.80: return 1.03+0.08*eInOut(lin(t,6.55,10.70))
    if 14.5<=t<23.42:
        for k,(a,b) in enumerate(APP):
            if a<=t<b: return 1+0.035*(t-a)/(b-a)
    if t<27.70: return 1.0
    if t<29.167: return 1+0.10*eOut(lin(t,27.70,27.98))
    if t<31.40: return 1.20-0.20*eOut(lin(t,29.167,29.50))
    if t<33.867: return 1+0.15*eOut(lin(t,31.40,31.73))
    return 1+0.05*lin(t,33.867,DUR)
def blur(t):
    if 6.60<=t<10.70: return 14*eIn(lin(t,6.60,7.40))
    if 14.30<=t<14.50: return 20*eIn(lin(t,14.30,14.42))
    if 14.50<=t<14.70: return 10*(1-eOut(lin(t,14.50,14.70)))
    if 23.42<=t<23.62: return 8*(1-eOut(lin(t,23.42,23.62)))
    if 29.167<=t<29.50: return 18*(1-eOut(lin(t,29.167,29.50)))
    return 0

def scale_about(img,z,c):
    if abs(z-1)<1e-4: return img
    cx,cy=c; M=np.float32([[z,0,cx*(1-z)],[0,z,cy*(1-z)]])
    return cv2.warpAffine(img,M,(Wd,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def gblur(img,s):
    if s<0.4: return img
    return cv2.GaussianBlur(img,(0,0),s)

yy,xx=np.mgrid[0:H,0:Wd].astype(np.float32)
# orange wash mask: strongest top-left
d_tl=np.sqrt(xx**2+yy**2)
mask_tl=np.clip(1.15-d_tl/1900,0.35,1)[...,None]
glow_tl=np.clip(1-d_tl/1100,0,1)[...,None]**2
# bottom gradients (from footage palette: wall peach -> coral/terracotta light; app: its navy)
g=np.clip((yy/H-0.74)/0.26,0,1); g=g*g*(3-2*g)
peach_top=np.array([138,176,227],np.float32); peach_bot=np.array([87,120,200],np.float32)
peach_col=peach_top*(1-g[...,None])+peach_bot*g[...,None]; peach_a=(g**1.2*0.9)[...,None]
gn=np.clip((yy/H-0.80)/0.20,0,1); gn=gn*gn*(3-2*gn)
navy_col=np.array([31,19,7],np.float32); navy_a=(gn*0.95)[...,None]
# fog texture
rng=np.random.default_rng(3)
FH=H+700
fogT=np.zeros((FH,Wd),np.float32)
for sc,wt in [(90,0.35),(220,0.4),(520,0.25)]:
    n=rng.random((FH//sc+3,Wd//sc+3)).astype(np.float32)
    fogT+=wt*cv2.resize(n,(Wd,FH),interpolation=cv2.INTER_CUBIC)
fogT=cv2.GaussianBlur(fogT,(0,0),40)
fogT=(fogT-fogT.min())/(fogT.max()-fogT.min())
fog=fogT[:H]
# scanlines
scan5=((yy.astype(int)%5)<2).astype(np.float32)[...,None]
scan3=((yy.astype(int)%3)==0).astype(np.float32)[...,None]
radial_right=np.clip(1-np.sqrt((xx-1080)**2+(yy-700)**2)/1500,0,1)[...,None]

def rnd(seed):
    x=math.sin(seed*12.9898+78.233)*43758.5453; return x-math.floor(x)

def slice_offsets(img,f,n=5,amp=40):
    out=img.copy()
    for i in range(n):
        y0=int(rnd(f*3+i)*H); h=int(30+rnd(f*7+i)*140); dx=int((rnd(f*11+i)-0.5)*2*amp)
        out[y0:y0+h]=np.roll(img[y0:y0+h],dx,axis=1)
    return out
def rgb_shift(img,d,edge=True):
    d=int(round(d))
    if d==0: return img
    b,g_,r=cv2.split(img)
    r2=np.roll(r,d,axis=1); b2=np.roll(b,-d,axis=1)
    sh=cv2.merge([b2,g_,r2])
    if edge:  # stronger at the edges, as in the usual Shift-Channels-with-mask build
        m=np.clip(np.abs(xx-540)/540*1.4,0.25,1)[...,None]
        return (img*(1-m)+sh*m)
    return sh
def liquid(img,amp,t):
    if amp<0.5: return img
    mx=(xx+np.sin(yy/55+t*40)*amp).astype(np.float32); my=(yy+np.cos(xx/70+t*33)*amp*0.6).astype(np.float32)
    return cv2.remap(img.astype(np.float32),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def vblur(img,L):
    L=int(L)
    if L<3: return img
    k=np.ones((L,1),np.float32)/L; return cv2.filter2D(img,-1,k)
def screen(a,b): return 255-(255-a)*(255-b)/255

def source(t,f):
    """returns float32 BGR frame for time t (before graphics)"""
    if 14.5<=t<23.42:
        # app with vertical whip between clips
        for k,(a,b) in enumerate(APP):
            if a<=t<b: break
        def appf(k,tt):
            a,b=APP[k]; return apps[k].seekget(min(tt-a,b-a-1/FPS)).astype(np.float32)
        img=None
        for bnd in (17.72,21.20):
            if bnd-0.10<=t<bnd+0.10:
                kk=0 if bnd==17.72 else 1
                p=eInOut(lin(t,bnd-0.10,bnd+0.10)); s=int(p*H)
                o=appf(kk,min(t,bnd-1/FPS)); i_=appf(kk+1,max(t,bnd))
                both=np.vstack([o,i_]); img=both[s:s+H]
                img=vblur(img,90*math.sin(math.pi*p))
        if img is None: img=appf(k,t)
        img=scale_about(img,zoom(t),(540,960))
    else:
        rt=min(t,36.73)
        img=raw.seekget(rt).astype(np.float32)
        img=scale_about(img,zoom(t),centre(t))
    img=gblur(img,blur(t))
    # --- colour worlds ---
    if 1.76<=t<6.30:  # orange "danger" wash
        a=eOut(lin(t,1.76,2.15))*(1-eIn(lin(t,5.95,6.25)))
        tint=img*np.array([0.55,0.82,1.12],np.float32)+np.array([10,40,70],np.float32)
        img=img+(tint-img)*(a*mask_tl*0.8)
        img=img+np.array([40,130,255],np.float32)*glow_tl*(0.35*a)
    if 6.95<=t<10.82:  # red monochrome sweep + scanlines
        p=lin(t,7.00,7.60); edge=p*1.3*H
        m=np.clip((edge-yy)/220,0,1)[...,None]
        lum=(0.11*img[...,0]+0.59*img[...,1]+0.30*img[...,2])[...,None]
        red=np.concatenate([lum*0.14,lum*0.18,np.clip(40+lum*1.25,0,255)],axis=2)
        red=red*(1-0.06*scan5)
        img=img*(1-m)+red*m
    if 10.55<=t<10.70:
        img=rgb_shift(img,14*math.sin(lin(t,10.55,10.70)*math.pi)+4,edge=False); img=slice_offsets(img,f,4,45)
    if 10.70<=t<10.80:  # inverted cyan scan-line frame
        inv=255-img
        cy=np.concatenate([np.clip(inv[...,0:1]*1.0+40,0,255),inv[...,1:2]*0.92+20,inv[...,2:3]*0.6],axis=2)
        img=cy*0.3+np.array([255,240,226],np.float32)*0.7  # pale blue-white, not saturated cyan
        img=img*(1-0.18*scan3); img=slice_offsets(img,f,6,60)
    return np.clip(img,0,255)

def post(img,t,f):
    """transitions that sit over graphics"""
    if 6.20<=t<6.54:  # light leak (screen blend, timed on the pause)
        p=lin(t,6.20,6.52)
        if p<0.4: col=np.array([60,90,255])*(1-p/0.4)+np.array([200,240,255])*(p/0.4)
        else: col=np.array([200,240,255])*(1-(p-0.4)/0.6)+np.array([60,150,255])*((p-0.4)/0.6)
        k=math.sin(math.pi*p)
        leak=np.clip(col.astype(np.float32)*k*(0.35+0.9*radial_right),0,255)
        img=screen(img,leak)
    if 14.34<=t<14.75:  # to white, then app exposes down
        a=eIn(lin(t,14.34,14.47)) if t<14.50 else 1-eOut(lin(t,14.50,14.75))
        img=img*(1-a)+250*a
    if 23.30<=t<23.62:  # RGB split + liquid warp
        if t<23.42:
            p=lin(t,23.30,23.42); img=rgb_shift(img,40*eIn(p)+4); img=liquid(img,30*lin(t,23.34,23.42),t)
        else:
            p=lin(t,23.42,23.62); img=rgb_shift(img,46*(1-eOut(p)),edge=False); img=liquid(img,20*(1-lin(t,23.42,23.49)),t)
    if 28.98<=t<29.33:  # glow bloom from the chest -> white -> new shot
        if t<29.14:
            p=eIn(lin(t,28.98,29.14)); r=150+2300*p
            d=np.sqrt((xx-520)**2+(yy-1000)**2)
            a=(np.clip(1-d/r,0,1)**0.6*min(1,0.3+p))[...,None]
        elif t<29.167: a=1.0
        else: a=1-eOut(lin(t,29.167,29.33))
        img=screen(img,np.full_like(img,255)*a) if not isinstance(a,float) else img*(1-a)+255*a
    if 33.70<=t<34.30:  # fog dissolve
        dens=math.sin(math.pi*lin(t,33.70,34.30))**0.8
        off=int(lin(t,33.70,34.30)*690)   # haze drifts upward, no wrap-around seam
        fz=fogT[700-off-10+10:700-off+H] if False else fogT[690-off:690-off+H]
        bias=np.clip((yy/H-0.3)*0.5,0,0.4)
        A=np.clip(dens*(0.70+0.6*fz)+bias*dens,0,1)[...,None]
        img=img*(1-A)+np.array([238,240,244],np.float32)*A
    return img

def layer(path):
    if not os.path.exists(path): return None,None
    gx=cv2.imread(path,cv2.IMREAD_UNCHANGED)
    if gx is None: return None,None
    return gx[...,:3].astype(np.float32), gx[...,3:4].astype(np.float32)/255

def person_matte(t,f):
    """rembg (u2net_human_seg) matte of the raw frame, moved by the same zoom/blur as the footage"""
    if 14.5<=t<23.42: return None
    mp=W+f'mattes/m{f:05d}.png'
    if not os.path.exists(mp): return None
    m=cv2.imread(mp,0)
    m=m.astype(np.float32)/255
    m=scale_about(m,zoom(t),centre(t))
    m=cv2.GaussianBlur(m,(0,0),max(1.2,blur(t)))
    return m[...,None]

def frost(img,Ma):
    """frosted glass inside the mask: heavy blur of what is behind + white veil + a little saturation"""
    ys,xs=np.where(Ma>0.003)
    if not len(ys): return img
    y0=max(0,ys.min()-90); y1=min(H,ys.max()+90); x0=max(0,xs.min()-90); x1=min(Wd,xs.max()+90)
    reg=img[y0:y1,x0:x1]
    fr=cv2.GaussianBlur(reg,(0,0),22)
    mean=fr.mean(axis=2,keepdims=True); fr=mean+(fr-mean)*1.35
    fr=fr*0.84+255*0.14
    a=Ma[y0:y1,x0:x1,None]
    out=img.copy(); out[y0:y1,x0:x1]=reg*(1-a)+fr*a
    return out

def frame(f):
    t=f/FPS
    img=source(t,f)
    # bottom gradient (palette of the shot); not on the 3-frame inverted glitch flash
    if 14.5<=t<23.42: img=img*(1-navy_a)+navy_col*navy_a
    elif not (10.70<=t<10.80): img=img*(1-peach_a)+peach_col*peach_a
    # 1) behind layer, then the person is put back on top of it
    bc,ba=layer(GR+f'gfxB/g{f:05d}.png')
    if bc is not None:
        comp_=img*(1-ba)+bc*ba
        m=person_matte(t,f)
        img=comp_ if m is None else comp_*(1-m)+img*m
    # 2) frosted glass cards
    mpth=GR+f'gfxM/g{f:05d}.png'
    gm=cv2.imread(mpth,cv2.IMREAD_UNCHANGED) if os.path.exists(mpth) else None
    if gm is not None: img=frost(img,gm[...,3].astype(np.float32)/255)
    # 3) front layer
    fc,fa=layer(GR+f'gfx/g{f:05d}.png')
    if fc is not None: img=img*(1-fa)+fc*fa
    img=post(img,t,f)
    return np.clip(img,0,255).astype(np.uint8)

if ONLY:
    want=sorted(int(round(t*FPS)) for t in ONLY)
    os.makedirs(W+'stills',exist_ok=True)
    for f in range(max(want)+1):
        t=f/FPS
        if f in want:
            cv2.imwrite(W+f'stills/s{f:05d}.png',frame(f))
        else:  # keep readers in step cheaply
            if 14.5<=t<23.42:
                for k,(a,b) in enumerate(APP):
                    if a<=t<b: apps[k].seekget(t-a)
            else: raw.seekget(min(t,36.73))
    sys.exit()

enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-',
    '-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
for f in range(N):
    enc.stdin.write(frame(f).tobytes())
    if f%60==0: print(f,flush=True)
enc.stdin.close(); enc.wait()
