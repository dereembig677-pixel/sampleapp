import json, cv2, numpy as np, sys, subprocess
FPS=30; W,H=1080,1920
fr=json.load(open('frames.json')); TO=json.load(open('timing_out.json')); cfg=TO['cfg']; PO=TO['PO']; WO=TO['words']
FC=json.load(open('facecx.json')); FS={int(k):v for k,v in FC['src'].items()}; FR={int(k):v for k,v in FC['react'].items()}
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
src=Seq('src30.mp4'); rea=Seq('react.mp4')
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
REACT_MID=(ws(87)-0.05, ws(91)-0.05)
def base(k):
    t=k/FPS
    if t>=SE:   # ending hold: host listening
        i=min(50+int((t-SE)*30),111); return grade(crop(rea.get(i),FR.get(i) or 1193,1.04))
    if REACT_MID[0]<=t<REACT_MID[1]:
        i=15+int((t-REACT_MID[0])*30); return grade(crop(rea.get(i),FR.get(i) or 1193,1.04))
    p=piece(t)
    if p==14:   # question 4: host reaction
        i=min(722+int((t-PO[14])*30),765); return grade(crop(src.get(i),FS.get(i) or 1270,1.05))
    f,sf=speech_frame(t); cx=FS.get(sf) or 760; z=1.0
    if p==4 and t>=ws(23)-0.03: z=1.14                       # "watching"
    if p in (7,8,9) and ws(37)-0.03<=t<ws(38)-0.08: z=1.12    # "databases"
    if p==10 and t>=ws(49)-0.03: z=1.14                       # "5 questions"
    if p in (12,15): z=1.15                                   # alternate framing between questions
    if p==22 and t>=ws(115)-0.03: z=1.12                      # "50 years" callback
    return grade(crop(f,cx,z))
def over(img,png):
    o=cv2.imread(png,cv2.IMREAD_UNCHANGED); a=o[...,3:4].astype(np.float32)/255; return (img*(1-a)+o[...,:3]*a).astype(np.uint8)
if __name__=='__main__':
    mode,g=sys.argv[1],sys.argv[2]
    if mode=='preview':
        for k in map(int,sys.argv[3].split(',')): cv2.imwrite(f'prev/{k:05d}.jpg',over(base(k),f'{g}/{k:05d}.png'))
    else:
        a,b,out=int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for k in range(a,b): p.stdin.write(over(base(k),f'{g}/{k:05d}.png').tobytes())
        p.stdin.close(); p.wait()
