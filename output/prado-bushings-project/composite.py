# usage: composite.py <gfx dir> <out dir> <F0> <F1> [list]
import sys, os, json, cv2, numpy as np
G,O=sys.argv[1],sys.argv[2]; F0,F1=int(sys.argv[3]),int(sys.argv[4])
LIST=[int(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 else range(F0,F1)
os.makedirs(O,exist_ok=True); PX='../px/'
E=json.load(open('edl.json')); EDL=E['edl']; TOTAL=E['total']; FPS=30; W,H=1080,1920
clamp=lambda x,a=0,b=1:max(a,min(b,x)); lin=lambda t,a,b:clamp((t-a)/(b-a))
expoOut=lambda p:1 if p>=1 else 1-2**(-10*p); expoIn=lambda p:0 if p<=0 else 2**(10*p-10); sIO=lambda p:p*p*(3-2*p)
class Clip:
    def __init__(s,path): s.cap=cv2.VideoCapture(path); s.fps=s.cap.get(5); s.n=int(s.cap.get(7)); s.pos=-1; s.last=None
    def at(s,t):
        i=int(clamp(round(t*s.fps),0,s.n-1))
        if i==s.pos: return s.last
        if i<s.pos or i>s.pos+40: s.cap.set(1,i); s.pos=i-1
        while s.pos<i:
            ok,f=s.cap.read(); s.pos+=1
            if ok: s.last=f
        return s.last
CL={}
def clip(c):
    if c not in CL: CL[c]=Clip(PX+c+'.mp4')
    return CL[c]
def transform(img,z,c):
    M=np.float32([[z,0,c[0]-c[0]*z],[0,z,c[1]-c[1]*z]]); return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def zoomblur(img,amt,c=(540,960),n=7):
    if amt<0.004: return img
    acc=np.zeros(img.shape,np.float32)
    for i in range(n): acc+=transform(img,1+amt*i/(n-1),c).astype(np.float32)
    return (acc/n).astype(np.uint8)
# section boundaries get a zoom-blur transition: boundary = start of seg k when kind or tag changes, or clip changes
BOUND=set()
for k in range(1,len(EDL)):
    a,b=EDL[k-1],EDL[k]
    if a['clip']!=b['clip']: BOUND.add(k)
# punch-in alternation index per talk segment within a clip run
alt={};run=0
for k,s in enumerate(EDL):
    if k in BOUND or k==0: run=0
    else: run+=1
    alt[k]=run
LUT=np.clip((np.arange(256)/255.0-0.5)*1.08+0.5+0.01,0,1)
LUT=(255*(LUT+0.06*np.sin(np.pi*LUT)*0)).astype(np.uint8)
def grade(f):
    f=cv2.LUT(f,LUT)
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV).astype(np.float32); hsv[...,1]=np.clip(hsv[...,1]*1.12,0,255)
    return cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
VIG=(1-0.22*np.clip(((xx-540)/760)**2+((yy-960)/1250)**2,0,1))[...,None]
def seg_at(t):
    for k,s in enumerate(EDL):
        if s['t']<=t<s['t']+s['d']: return k
    return len(EDL)-1
for n in LIST:
    if n<F0 or n>=F1: continue
    t=n/FPS; k=seg_at(t); s=EDL[k]; lt=t-s['t']
    src=clip(s['clip']).at(s['i']+lt*s['spd'])
    if s['kind']=='talk':
        z=1.0+(0.09 if alt[k]%2 else 0.0)+0.025*lt/max(s['d'],1); c=(540,860)
    else:
        z=1.04+0.05*lt/max(s['d'],1); c=(540,960)
    if t<0.6: z+=0.12*(1-expoOut(lin(t,0,0.6)))
    blur=0
    if k in BOUND and lt<0.18: p=expoOut(lin(lt,0,0.18)); z+=0.18*(1-p); blur=0.22*(1-p)
    if k+1 in BOUND and s['d']-lt<0.12: p=expoIn(lin(lt,s['d']-0.12,s['d'])); z+=0.20*p; blur=max(blur,0.25*p)
    f=transform(src,z,c)
    if blur>0: f=zoomblur(f,blur,c)
    f=grade(f).astype(np.float32)*VIG
    gp=f'{G}/{n:05d}.png'
    if os.path.exists(gp):
        gi=cv2.imread(gp,cv2.IMREAD_UNCHANGED); a=gi[...,3:4].astype(np.float32)/255
        f=f*(1-a)+gi[...,:3].astype(np.float32)*a
    if t>TOTAL-0.45: f*=1-sIO(lin(t,TOTAL-0.45,TOTAL))
    cv2.imwrite(f'{O}/{n:05d}.jpg',np.clip(f,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,94])
print('ok',F0,F1)
