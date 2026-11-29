import json, cv2, numpy as np, sys, subprocess
FPS=30; W,H=1080,1920
fr=json.load(open('frames.json')); TO=json.load(open('timing_out.json')); cfg=TO['cfg']; PO=TO['PO']; WO=TO['words']
FC=json.load(open('facecx.json')); FS={int(k):v for k,v in FC['src'].items()}; FR={int(k):v for k,v in FC['react'].items()}; FR2={int(k):v for k,v in FC['react2'].items()}
eu,R2=cfg['eu'],cfg['R2']; SE=cfg['SE']; TOT=cfg['TOT']
ws=lambda i:WO[i][1]
def o2e(t):
    a=eu/1.08; b=a+1.6/1.04
    return t*1.08 if t<a else (eu+(t-a)*1.04 if t<b else R2+(t-b))
def piece(t): return max(i for i,p in enumerate(PO[:-1]) if p<=t+1e-6)
yy,xx=np.mgrid[0:H,0:W]; vig=(1-0.25*np.clip(((xx-540)/820)**2+((yy-880)/1200)**2,0,1))[...,None].astype(np.float32)
def grade(img):
    f=img.astype(np.float32)/255; g=f.mean(2,keepdims=True); f=g+(f-g)*0.92; f[...,2]*=1.025; f[...,0]*=0.975
    f=(f-0.5)*1.03+0.5; f=0.01+f*0.99; return (np.clip(f*vig,0,1)*255).astype(np.uint8)
class Seq:
    def __init__(s,path): s.c=cv2.VideoCapture(path); s.pos=-10; s.cache={}
    def get(s,i):
        if i in s.cache: return s.cache[i]
        if not (s.pos<i<=s.pos+4): s.c.set(1,i); s.pos=i-1
        while s.pos<i:
            ok,f=s.c.read(); s.pos+=1; s.cache[s.pos]=f
        for k in list(s.cache):
            if k<i-3: del s.cache[k]
        return s.cache[i]
src=Seq('src30.mp4'); rea=Seq('react.mp4'); rea2=Seq('react2.mp4')
def crop(f,cx,z):
    ch=1080/z; cw=ch*9/16; x0=np.clip(cx-cw/2,0,1920-cw); y0=(1080-ch)*0.30
    M=np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]]); return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC)
def speech_frame(t):
    x=o2e(t)*30; i=min(int(x),len(fr)-2); a=x-i; s0=fr[i]; f0=src.get(max(s0,130) if s0<268 else s0)
    if a>0.15 and fr[i+1]==s0+1:
        f1=src.get(fr[i+1]); m=float(np.mean(cv2.absdiff(cv2.resize(f0,(240,135)),cv2.resize(f1,(240,135)))))
        if m<4.0: return cv2.addWeighted(f0,1-a,f1,a,0), s0
        return (f1 if a>0.5 else f0), s0
    return f0, s0
def base(k):
    t=k/FPS
    if t>=SE:   # ending hold: host listening (10:54)
        i=min(15+int((t-SE)*30),111); return grade(crop(rea.get(i),FR.get(i) or 1193,1.04))
    p=piece(t)
    if p==15:   # "You think you're unique": host, hand on chin (21:07)
        i=min(4+int((t-PO[15])*30),70); return grade(crop(rea2.get(i),FR2.get(i) or 1200,1.06))
    if p==13:   # question 4: host reaction (0:24)
        i=min(722+int((t-PO[13])*30),765); return grade(crop(src.get(i),FS.get(i) or 1270,1.05))
    f,sf=speech_frame(t); cx=FS.get(sf) or 760; z=1.0
    if p==4 and t>=ws(23)-0.03: z=1.14
    if p in (6,7,8) and ws(36)-0.03<=t<ws(37)-0.08: z=1.12
    if p==9 and t>=ws(48)-0.03: z=1.14
    if p in (11,14): z=1.15
    if p==21 and t>=ws(110)-0.03: z=1.12
    return grade(crop(f,cx,z))
CUTS=sorted(set([round(p,3) for p in PO[1:-1]]+[round(SE,3), round(ws(23)-0.03,3), round(ws(36)-0.03,3), round(ws(37)-0.08,3), round(ws(48)-0.03,3), round(ws(110)-0.03,3)]))
def cut_blur(img,t,win=0.12):
    d=min(abs(t-c) for c in CUTS)
    if d>=win: return img
    w=1-d/win; w=w*w*(3-2*w)
    sm=cv2.resize(img,(W//3,H//3),interpolation=cv2.INTER_AREA)
    sig=0.5+6*w; sm=cv2.GaussianBlur(sm,(0,0),sig)
    L=int(1+28*w); k=np.zeros((L,1),np.float32); k[:,0]=1.0/L; sm=cv2.filter2D(sm,-1,k)   # vertical motion blur
    bl=cv2.resize(sm,(W,H),interpolation=cv2.INTER_CUBIC)
    return cv2.addWeighted(img,1-0.92*w,bl,0.92*w,0)
def rrmask(x,y,w,h,r):
    m=np.zeros((H,W),np.uint8); x,y,w,h,r=[int(round(v)) for v in (x,y,w,h,r)]
    cv2.rectangle(m,(x+r,y),(x+w-r,y+h),255,-1); cv2.rectangle(m,(x,y+r),(x+w,y+h-r),255,-1)
    for cx_,cy_ in [(x+r,y+r),(x+w-r,y+r),(x+r,y+h-r),(x+w-r,y+h-r)]: cv2.circle(m,(cx_,cy_),r,255,-1,lineType=cv2.LINE_AA)
    return cv2.GaussianBlur(m,(3,3),0).astype(np.float32)/255
def frost(img,rects):
    if not rects: return img
    sm=cv2.resize(img,(W//4,H//4),interpolation=cv2.INTER_AREA); sm=cv2.GaussianBlur(sm,(0,0),7); bl=cv2.resize(sm,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)
    g=bl.mean(2,keepdims=True); bl=g+(bl-g)*1.18; bl=np.clip(bl*1.06+6,0,255)
    out=img.astype(np.float32)
    for r in rects:
        m=rrmask(r['x'],r['y'],r['w'],r['h'],r['r'])[...,None]*r['a']; out=out*(1-m)+bl*m
    return out.astype(np.uint8)
def over(img,png):
    o=cv2.imread(png,cv2.IMREAD_UNCHANGED); a=o[...,3:4].astype(np.float32)/255; return (img*(1-a)+o[...,:3]*a).astype(np.uint8)
if __name__=='__main__':
    mode,g=sys.argv[1],sys.argv[2]
    if mode=='preview':
        for k in map(int,sys.argv[3].split(',')): cv2.imwrite(f'prev/{k:05d}.jpg',over(frost(cut_blur(base(k),k/FPS),json.load(open(f'{g}/{k:05d}.json'))),f'{g}/{k:05d}.png'))
    else:
        a,b,out=int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for k in range(a,b): p.stdin.write(over(frost(cut_blur(base(k),k/FPS),json.load(open(f'{g}/{k:05d}.json'))),f'{g}/{k:05d}.png').tobytes())
        p.stdin.close(); p.wait()
