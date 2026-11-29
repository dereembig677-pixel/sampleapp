import json, cv2, numpy as np, sys, subprocess
fr=json.load(open('frames.json')); FPS=30; W,H=1080,1920; SP=1.08
B=22.3029
PS=[0,1.64,2.81,4.44,6.51,7.10,8.58,10.12,11.48,12.5,14.01,15.49,17.38,19.44,20.56,22.30,23.27,23.93,25.77,28.40,29.20]
END=30.64
WORDS=json.loads(open('words.js').read().split('=',1)[1].rstrip(';\n')); ws=lambda i:WORDS[i][1]
def cam_cx(sf):
    if sf<268: return 1290
    if 3009<=sf<3356: return 610
    if 3806<=sf<4095: return 495
    return 740
def piece(t): return max(i for i,p in enumerate(PS[:-1]) if p<=t+1e-6)
def v2x(t): return (t*1.08 if t<B else 24.1+(t-B))*30
ZP={0:1.06,1:1.17,2:1.0,3:1.0,4:1.05,5:1.15,6:1.0,7:1.06,8:1.0,9:1.12,10:1.0,11:1.14,12:1.02,13:1.0,14:1.12,19:1.04,20:1.14}
yy,xx=np.mgrid[0:H,0:W]; vig=(1-0.25*np.clip(((xx-540)/820)**2+((yy-880)/1200)**2,0,1))[...,None].astype(np.float32)
def grade(img,sat=0.92,dark=1.0):
    f=img.astype(np.float32)/255; g=f.mean(2,keepdims=True); f=g+(f-g)*sat; f[...,2]*=1.025; f[...,0]*=0.975
    f=(f-0.5)*1.03+0.5; f=0.01+f*0.99; return (np.clip(f*vig*dark,0,1)*255).astype(np.uint8)
class Clip:
    def __init__(s,path,start): s.c=cv2.VideoCapture(path); s.fps=s.c.get(5) or 30; s.start=start; s.last=None; s.pos=-1; s.n=int(s.c.get(7))
    def get(s,t):
        want=min(int((s.start+t)*s.fps),s.n-2)
        if want<s.pos or s.last is None: s.c.set(1,want); s.pos=want-1
        while s.pos<want:
            ok,f=s.c.read(); s.pos+=1
            if ok: s.last=f
            else: break
        return s.last
clips={}; src=cv2.VideoCapture('src30.mp4'); cache={}
def srcframe(i):
    if i<268: i=max(i,130)
    if i in cache: return cache[i]
    if not hasattr(srcframe,'pos') or not (srcframe.pos<i<=srcframe.pos+4): src.set(1,i); srcframe.pos=i-1
    while srcframe.pos<i:
        ok,f=src.read(); srcframe.pos+=1; cache[srcframe.pos]=f
    for k in list(cache):
        if k<i-3: del cache[k]
    return cache[i]
def blended(t):  # speed 1.08 with frame blending instead of dropping frames
    x=v2x(t); i=int(x); a=x-i; i=min(i,len(fr)-2)
    f0=srcframe(fr[i])
    if a>0.15 and fr[i+1]==fr[i]+1:
        f1=srcframe(fr[i+1])
        motion=float(np.mean(cv2.absdiff(cv2.resize(f0,(240,135)),cv2.resize(f1,(240,135)))))
        if motion<4.0: return cv2.addWeighted(f0,1-a,f1,a,0), fr[i]   # blend only on calm frames (no ghosting on fast hands)
        return (f1 if a>0.5 else f0), fr[i]
    return f0, fr[i]
def crop(f,cx,z):
    ch=1080/z; cw=ch*9/16; x0=np.clip(cx-cw/2,0,1920-cw); y0=(1080-ch)*0.30
    M=np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]]); return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC)
def cover(img,z):
    h,w=img.shape[:2]; s=max(W/w,H/h)*z; M=np.float32([[s,0,W/2-w*s/2],[0,s,H/2-h*s/2]]); return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def broll(path,s0,u,dark=0.85):
    if path not in clips: clips[path]=Clip(path,s0)
    img=cover(clips[path].get(u),1.03+0.03*u); f=img.astype(np.float32); f[...,2]*=1.06; f[...,1]*=1.0; f[...,0]*=0.9
    return grade(np.clip(f,0,255).astype(np.uint8),sat=0.7,dark=dark)
def base(k):
    t=k/FPS
    if t>=PS[-1]:   # hold on the host's reaction after the last line (like the references' endings)
        u=t-PS[-1]; f=srcframe(min(722+int(u*30),765)); return grade(crop(f,1270,1.05))
    p=piece(t)
    if 20.56<=t<22.30: return broll('../broll/q5/v3.mp4',1.0,t-20.56,dark=0.85)
    if 22.30<=t<23.93: return broll('../broll/crowd/v1.mp4',3.0,t-22.30)
    if 23.93<=t<25.77: return broll('../broll/crowd/v2.mp4',0.0,t-23.93,dark=0.78)
    f,sf=blended(t); z=1.03
    if p in (2,3): z=1.0
    if p==3 and t>=ws(18)-0.03: z=1.14            # punch-in: "watching"
    if 8.58<=t<12.5: z=1.12 if (ws(32)-0.03<=t<ws(33)-0.10) else 1.0   # punch-in: "databases"; wide while the card is up
    if p==9 and t>=ws(44)-0.03: z=1.14            # punch-in: "5 questions"
    if p==19 and t>=ws(94)-0.03: z=1.12           # punch-in for the last line
    return grade(crop(f,cam_cx(sf),z))
def over(img,png):
    o=cv2.imread(png,cv2.IMREAD_UNCHANGED); a=o[...,3:4].astype(np.float32)/255; return (img*(1-a)+o[...,:3]*a).astype(np.uint8)
if __name__=='__main__':
    mode,g=sys.argv[1],sys.argv[2]
    if mode=='preview':
        for k in map(int,sys.argv[3].split(',')): cv2.imwrite(f'prev/{k:05d}.jpg',over(base(k),f'{g}/{k:05d}.png')); cv2.imwrite(f'prev/{k:05d}_base.jpg',base(k))
    else:
        a,b,out=int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for k in range(a,b): p.stdin.write(over(base(k),f'{g}/{k:05d}.png').tobytes())
        p.stdin.close(); p.wait()
