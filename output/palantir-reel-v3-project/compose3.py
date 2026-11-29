import json, cv2, numpy as np, sys, subprocess
fr=json.load(open('frames.json')); FPS=30; W,H=1080,1920; SP=1.08
def cam_cx(sf):
    if sf<268: return 1290
    if 3009<=sf<3356: return 610
    if 3806<=sf<4095: return 495
    return 740
SC=[(0,2.81,'spk',lambda u:1.04+0.05*u/2.81),(2.81,6.51,'spk',lambda u:1.0+0.05*u/3.7),(6.51,8.58,'spk',lambda u:1.07+0.03*u/2),
    (8.58,12.50,'spk',lambda u:1.05),(12.50,14.01,'spk',lambda u:1.0+0.05*u/1.5),(14.01,22.31,'blur',None),
    (22.31,23.21,'broll',('../broll/crowd/v1.mp4',3.0)),(23.21,28.71,'broll',('../broll/crowd/v2.mp4',0.0))]
yy,xx=np.mgrid[0:H,0:W]; vig=(1-0.28*np.clip(((xx-540)/800)**2+((yy-900)/1200)**2,0,1))[...,None].astype(np.float32)
def grade(img,sat=0.9,dark=1.0):
    f=img.astype(np.float32)/255; g=f.mean(2,keepdims=True); f=g+(f-g)*sat
    f[...,2]*=1.03; f[...,0]*=0.97
    f=(f-0.5)*0.96+0.5; f=0.025+f*0.975          # soft contrast, lifted blacks
    return (np.clip(f*vig*dark,0,1)*255).astype(np.uint8)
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
clips={}; src=cv2.VideoCapture('src30.mp4'); st={'pos':-10,'f':None}
def srcframe(i):
    if i<268: i=max(i,130)
    if i==st['pos']: return st['f']
    if not (st['pos']<i<=st['pos']+3): src.set(1,i); st['pos']=i-1
    while st['pos']<i: ok,f=src.read(); st['pos']+=1; st['f']=f
    return st['f']
def cover(img,z):
    h,w=img.shape[:2]; s=max(W/w,H/h)*z; M=np.float32([[s,0,W/2-w*s/2],[0,s,H/2-h*s/2]]); return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def spk_raw(t,z):
    k2=min(int(round(t*SP*30)),len(fr)-1); sf=fr[k2]; f=srcframe(sf); cx=cam_cx(sf)
    ch=1080/z; cw=ch*9/16; x0=np.clip(cx-cw/2,0,1920-cw); y0=(1080-ch)*0.28
    M=np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]]); return cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC)
def scene_img(i,t):
    a,b,kind,arg=SC[i]; u=t-a
    if kind=='spk': return grade(spk_raw(t,arg(max(u,0))))
    if kind=='blur':
        im=spk_raw(t,1.0); sm=cv2.resize(im,(135,240),interpolation=cv2.INTER_AREA); sm=cv2.GaussianBlur(sm,(0,0),6); im=cv2.resize(sm,(W,H),interpolation=cv2.INTER_CUBIC)
        return grade(im,sat=0.7,dark=0.42)
    path,s0=arg
    if path not in clips: clips[path]=Clip(path,s0)
    return grade(cover(clips[path].get(max(u,0)),1.03+0.04*max(u,0)/5),sat=0.65,dark=(0.58 if 'v2.mp4' in path else 0.78))
def base(k):
    t=k/FPS; i=max(j for j,s in enumerate(SC) if s[0]<=t+1e-6)
    img=scene_img(i,t); a=SC[i][0]; d=0.22
    if i>0 and t-a<d and not (SC[i][2]=='spk' and SC[i-1][2]=='spk'):
        w=(t-a)/d; w=w*w*(3-2*w); prev=scene_img(i-1,t); img=(prev*(1-w)+img*w).astype(np.uint8)
    return img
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
