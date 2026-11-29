import json, cv2, numpy as np, sys, os, subprocess
fr=json.load(open('frames.json')); P=json.load(open('pieces.json'))
pidx=[]; 
for j,(s,e) in enumerate(P): pidx+=[j]*(round(e*30)-round(s*30))
FPS=30; END=int(38.3*FPS); W,H=1080,1920
def cam_cx(sf):
    if sf<268: return 1290
    if 3009<=sf<3356: return 610
    if 3806<=sf<4095: return 495
    return 740
S={'stage1':(5.73,8.92),'broll1':(8.92,11.62),'q':(16.62,26.93),'crowd':(26.93,28.13),'dots':(28.13,33.77)}
yy,xx=np.mgrid[0:H,0:W]; vig=(1-0.45*np.clip(((xx-540)/760)**2+((yy-900)/1150)**2,0,1))[...,None].astype(np.float32)
def grade(img):
    f=img.astype(np.float32)/255; f=np.clip((f-0.5)*1.06+0.5-0.01,0,1); f=f*vig
    return (f*255).astype(np.uint8)
class Clip:
    def __init__(s,path,start): s.c=cv2.VideoCapture(path); s.fps=s.c.get(5); s.start=start; s.last=None; s.pos=-1
    def get(s,t):
        want=int((s.start+t)*s.fps)
        if want<s.pos or s.last is None: s.c.set(1,want); s.pos=want-1
        while s.pos<want:
            ok,f=s.c.read(); s.pos+=1
            if ok: s.last=f
        return s.last
src=cv2.VideoCapture('src30.mp4'); cache={}
def srcframe(i):
    i=max(i,130)
    if i in cache: return cache[i]
    if not hasattr(srcframe,'pos') or i!=srcframe.pos+1: src.set(1,i)
    ok,f=src.read(); srcframe.pos=i; cache.clear(); cache[i]=f; return f
dc=Clip('broll/datacenter/v0.mp4',0.0); cr=Clip('broll/crowd/v1.mp4',3.0)
def cover(img,z=1.0,dark=1.0):
    h,w=img.shape[:2]; s=max(W/w,H/h)*z; r=cv2.resize(img,(int(w*s+1),int(h*s+1)),interpolation=cv2.INTER_CUBIC)
    y0=(r.shape[0]-H)//2; x0=(r.shape[1]-W)//2; o=r[y0:y0+H,x0:x0+W]
    return (o.astype(np.float32)*dark).astype(np.uint8)
def speaker(k,t):
    sf=fr[min(k,len(fr)-1)]; f=srcframe(sf); j=pidx[min(k,len(pidx)-1)]; cx=cam_cx(sf)
    if j<=1: z=1.0+0.08*(t/4.47)
    elif j>=19: z=1.06+0.08*np.clip((t-33.8)/4.5,0,1)
    else: z=1.0 if j%2==0 else 1.13
    ch=1080/z; cw=ch*9/16; x0=np.clip(cx-cw/2,0,1920-cw); y0=(1080-ch)*0.30
    M=np.float32([[W/cw,0,-x0*W/cw],[0,H/ch,-y0*H/ch]])
    return grade(cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC))
def card(k,t):
    sf=fr[min(k,len(fr)-1)]; f=srcframe(sf); cx=cam_cx(sf)
    ch=760; cw=int(ch*780/600); x0=int(np.clip(cx-cw/2,0,1920-cw)); crop=f[110:110+ch,x0:x0+cw]
    o=np.zeros((H,W,3),np.uint8); a=S['q'][0]+0.05; p=np.clip((t-a)/0.4,0,1); cin=1-2**(-10*p) if p<1 else 1
    y=int(1010+(1-cin)*40); o[y:y+600,90:870]=grade_card(cv2.resize(crop,(780,600),interpolation=cv2.INTER_AREA)); return o
def grade_card(img):
    f=img.astype(np.float32)/255; f=np.clip((f-0.5)*1.06+0.5-0.01,0,1); return (f*255).astype(np.uint8)
def base(k):
    t=k/FPS
    if S['broll1'][0]<=t<S['broll1'][1]:
        u=t-S['broll1'][0]; return cover(dc.get(u),1.0+0.06*u/2.7,0.5)
    if S['crowd'][0]<=t<S['crowd'][1]:
        u=t-S['crowd'][0]; return cover(cr.get(u),1.04+0.05*u,0.7)
    if S['q'][0]<=t<S['q'][1]: return card(k,t)
    return speaker(k,t)
def over(img,png):
    o=cv2.imread(png,cv2.IMREAD_UNCHANGED)
    if o is None: return img
    a=o[...,3:4].astype(np.float32)/255; return (img*(1-a)+o[...,:3]*a).astype(np.uint8)
if __name__=='__main__':
    mode=sys.argv[1]; gdir=sys.argv[2]
    if mode=='preview':
        for k in map(int,sys.argv[3].split(',')):
            cv2.imwrite(f'prev/{k:05d}.jpg',over(base(k),f'{gdir}/{k:05d}.png'))
    else:
        a,b=int(sys.argv[3]),int(sys.argv[4]); out=sys.argv[5]
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
        for k in range(a,b): p.stdin.write(over(base(k),f'{gdir}/{k:05d}.png').tobytes())
        p.stdin.close(); p.wait()
