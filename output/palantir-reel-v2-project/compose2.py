import json, cv2, numpy as np, sys, subprocess
fr=json.load(open('frames.json')); FPS=30; W,H=1080,1920; END=930
def cam_cx(sf):
    if sf<268: return 1290
    if 3009<=sf<3356: return 610
    if 3806<=sf<4095: return 495
    return 740
SC=[(0,3.03,'spk',lambda u:1.06+0.12*u/3.03),
    (3.03,7.03,'spk','host'),
    (7.03,9.27,'spk',lambda u:1.12),
    (9.27,12.15,'stage',None),
    (12.15,13.5,'broll',('../broll/datacenter/v0.mp4',0.3)),
    (13.5,15.13,'spk','five'),
    (15.13,16.73,'broll',('../broll/q1/v1.mp4',1.0)),
    (16.73,18.77,'spk',lambda u:1.15),
    (18.77,21.0,'broll',('../broll/q3/v3.mp4',0.0)),
    (21.0,22.2,'spk',lambda u:1.0),
    (22.2,24.1,'broll',('../broll/q5/v3.mp4',1.0)),
    (24.1,25.07,'broll',('../broll/crowd/v1.mp4',3.0)),
    (25.07,29.6,'broll',('../broll/crowd/v2.mp4',0.0)),
    (29.6,31.01,'spk',lambda u:1.10+0.10*u/1.4)]
WORDS=json.loads(open('words.js').read().split('=',1)[1].rstrip(';\n'))
ws=lambda i:WORDS[i][1]
def ease(x): x=min(max(x,0),1); return 1-2**(-10*x) if x<1 else 1
def zoom_special(kind,t,a):
    if kind=='host': return (1.0+0.06*(t-a)/4) + 0.22*ease((t-(ws(21)-0.03))/0.12)
    if kind=='five': return 1.0+0.18*ease((t-(ws(44)-0.03))/0.12)
yy,xx=np.mgrid[0:H,0:W]; vig=(1-0.4*np.clip(((xx-540)/780)**2+((yy-880)/1150)**2,0,1))[...,None].astype(np.float32)
def grade(img,dark=1.0,sat=1.0,warm=0.0):
    f=img.astype(np.float32)/255
    if sat!=1.0: g=f.mean(2,keepdims=True); f=g+(f-g)*sat
    if warm: f[...,2]*=1+warm; f[...,0]*=1-warm
    f=np.clip((f-0.5)*1.08+0.5-0.015,0,1)*vig*dark
    return (np.clip(f,0,1)*255).astype(np.uint8)
class Clip:
    def __init__(s,path,start): s.c=cv2.VideoCapture(path); s.fps=s.c.get(5) or 30; s.start=start; s.last=None; s.pos=-1; s.n=int(s.c.get(7))
    def get(s,t):
        want=int((s.start+t)*s.fps); want=min(want,s.n-2)
        if want<s.pos or s.last is None: s.c.set(1,want); s.pos=want-1
        while s.pos<want:
            ok,f=s.c.read(); s.pos+=1
            if ok: s.last=f
            else: break
        return s.last
clips={}
src=cv2.VideoCapture('src30.mp4'); state={'pos':-10,'f':None}
def srcframe(i):
    i=max(i,130) if i<268 else i
    if i==state['pos']: return state['f']
    if i!=state['pos']+1: src.set(1,i)
    ok,f=src.read(); state['pos']=i; state['f']=f; return f
def cover(img,z):
    h,w=img.shape[:2]; s=max(W/w,H/h)*z
    M=np.float32([[s,0,W/2-w*s/2],[0,s,H/2-h*s/2]]); return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def speaker(k,z):
    sf=fr[min(k,len(fr)-1)]; f=srcframe(sf); cx=cam_cx(sf)
    ch=1080/z; cw=ch*9/16; x0=np.clip(cx-cw/2,0,1920-cw); y0=(1080-ch)*0.28
    M=np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]]); return grade(cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC))
def base(k):
    t=k/FPS
    for i,(a,b,kind,arg) in enumerate(SC):
        if a<=t<b: break
    u=t-a; punch=1.0+0.10*(1-ease(u/0.22)) if i>0 else 1.0   # punch-in transition on every cut
    if kind=='spk':
        z=zoom_special(arg,t,a) if isinstance(arg,str) else arg(u); return speaker(k,z*punch)
    if kind=='stage': return np.zeros((H,W,3),np.uint8)
    path,st=arg
    if path not in clips: clips[path]=Clip(path,st)
    return grade(cover(clips[path].get(u),(1.04+0.05*u)*punch),dark=0.72,sat=0.65,warm=0.06)
def over(img,png):
    o=cv2.imread(png,cv2.IMREAD_UNCHANGED)
    a=o[...,3:4].astype(np.float32)/255; return (img*(1-a)+o[...,:3]*a).astype(np.uint8)
if __name__=='__main__':
    mode=sys.argv[1]; g=sys.argv[2]
    if mode=='preview':
        for k in map(int,sys.argv[3].split(',')): cv2.imwrite(f'prev/{k:05d}.jpg',over(base(k),f'{g}/{k:05d}.png'))
    else:
        a,b,out=int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for k in range(a,b): p.stdin.write(over(base(k),f'{g}/{k:05d}.png').tobytes())
        p.stdin.close(); p.wait()
