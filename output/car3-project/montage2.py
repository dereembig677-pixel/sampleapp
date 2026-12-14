# B-roll rhythm montage in the style of reference 25 (footage colour kept, beat cuts, whip/twirl/rotate transitions)
import cv2, numpy as np, subprocess, json, sys
W,H=1080,1920; FPS=30; BPM=97; BEAT=60/BPM
B=lambda n:f'src/broll/{n}.mov'
# Shot table matched frame-for-frame to reference 25's cuts (so its music & sound design land on every cut)
# (clip, src_in, speed, first_frame, transition_in, z0, z1, r0, r1, cx, cy)
SH=[('0734',0.3,1.0,  0,'cut'  ,1.08,1.16, 0, 0,.5,.5),
    ('0737',0.4,1.1, 14,'whipL',1.12,1.22,-6,-2,.5,.5),
    ('0746',0.2,1.0, 28,'zoom' ,1.45,1.38, 0, 0,.5,.43),
    ('0740',0.3,1.0, 38,'cut'  ,1.55,1.62, 0, 0,.5,.47),
    ('0753',0.0,1.0, 47,'whipR',1.35,1.50, 0, 0,.5,.5),
    ('0743',0.5,1.0, 60,'rot'  ,1.30,1.40, 8, 0,.5,.62),
    ('0738',0.0,0.9, 72,'twirl',1.30,1.22, 0, 0,.6,.47),
    ('0733',0.5,1.0, 94,'rot'  ,1.10,1.18,-9,-5,.5,.5),
    ('0746',1.2,1.0,103,'cut'  ,1.70,1.80, 0, 0,.48,.38),
    ('0735',3.8,1.2,112,'rot'  ,1.15,1.25, 7, 2,.5,.5),
    ('0740',1.0,1.0,121,'rot'  ,2.10,1.25,-10,0,.5,.47),
    ('0738',1.2,1.0,139,'cut'  ,1.45,1.52, 0, 0,.6,.47),
    ('0746',0.0,1.0,149,'twirl',1.40,1.30, 0, 0,.5,.43),
    ('0746',1.6,1.2,166,'whipL',1.90,2.00, 0, 0,.25,.37),
    ('0738',1.6,1.0,176,'whipR',1.40,1.30, 0, 0,.6,.47),
    ('0736',0.3,1.0,185,'zoom' ,1.30,1.38, 0, 0,.5,.6),
    ('0737',1.8,1.0,194,'cut'  ,1.45,1.52, 0, 0,.5,.4),
    ('0735',0.0,1.3,203,'whipU',1.05,1.12, 0, 0,.5,.5),
    ('0746',0.6,1.0,222,'twirl',1.42,1.34, 0, 0,.5,.43),
    ('0738',0.4,1.0,239,'cut'  ,1.35,1.40, 0, 0,.6,.47),
    ('0740',0.0,1.0,249,'flash',1.65,1.75, 0, 0,.5,.47),
    ('0753',0.6,1.0,259,'cut'  ,1.65,1.75, 0, 0,.45,.5),
    ('0746',0.4,1.0,268,'cut'  ,3.00,3.15, 0, 0,.63,.505),
    ('0738',0.8,1.0,277,'cut'  ,3.00,2.80, 0, 0,.63,.57),
    ('0733',1.6,1.0,286,'cut'  ,1.35,1.45, 0, 5,.5,.5),
    ('0746',0.0,0.0,295,'twirl',1.30,1.42, 0, 0,.5,.43)]   # speed 0 = ramp fast -> slow
END=316
DUR={}
def load(clip,a,n_src):
    cmd=['ffmpeg','-v','error','-ss',f'{a:.3f}','-i',B(clip),'-frames:v',str(n_src),'-vf',f'fps={FPS},scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','bgr24','-']
    raw=subprocess.run(cmd,capture_output=True).stdout; fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
    return fr
# shot frame boundaries on the beat grid
bnd=[s[3] for s in SH]+[END]
N=END
x=np.arange(256)/255.0
s_curve=np.clip(x+0.10*np.sin((x-0.5)*np.pi)*0.9,0,1)**1.12
LUT=(np.stack([np.clip(s_curve*0.96,0,1)]*3,-1)*255).astype(np.uint8).reshape(256,1,3)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
rr=np.sqrt(((xx-W/2)/(W*0.62))**2+((yy-H*0.47)/(H*0.62))**2)
VIG=(1-0.30*np.clip(rr-0.35,0,1)**1.4)[...,None].astype(np.float32)
def grade(img): return cv2.LUT(img,LUT).astype(np.float32)*VIG
def cam(img,z,rot,cx,cy):
    M=cv2.getRotationMatrix2D((cx*W,cy*H),rot,z); M[0,2]+=W/2-cx*W; M[1,2]+=H/2-cy*H
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def mblur(img,dx,dy):
    L=int(max(abs(dx),abs(dy)));
    if L<3: return img
    sm=cv2.resize(img,(W//2,H//2)); k=np.zeros((L//2*2+1,L//2*2+1),np.float32); c=L//2
    cv2.line(k,(int(c-dx/4),int(c-dy/4)),(int(c+dx/4),int(c+dy/4)),1,1); k/=k.sum()
    return cv2.resize(cv2.filter2D(sm,-1,k),(W,H))
def zblur(img,amt,n=6):
    if amt<0.01: return img
    img=img.astype(np.float32); acc=img.copy()
    for i in range(1,n): acc+=cam(img,1+amt*i/n,0,.5,.5)
    return acc/n
def twirl(img,a):
    if abs(a)<1e-3: return img
    dx,dy=xx-W/2,yy-H/2; r=np.sqrt(dx*dx+dy*dy); th=a*np.exp(-(r/(W*0.55))**2)
    c,s=np.cos(th),np.sin(th); mx=(W/2+c*dx-s*dy).astype(np.float32); my=(H/2+s*dx+c*dy).astype(np.float32)
    return cv2.remap(img,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
DIRS={'whipL':(-1,0),'whipR':(1,0),'whipU':(0,-1)}
def trans(img,typ,s,side):   # s 0..1 strength, side -1 outgoing / +1 incoming
    if typ in DIRS:
        dx,dy=DIRS[typ]; off=s*0.42*(1 if side<0 else -1)
        z=1+0.25*s; M=np.float32([[z,0,W/2*(1-z)+dx*off*W],[0,z,H/2*(1-z)+dy*off*H]])
        img=cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
        return mblur(img,dx*s*260,dy*s*260)
    if typ=='rot':
        img=cam(img,1+0.12*s,(14 if side<0 else -14)*s,.5,.5); return zblur(img,0.08*s)
    if typ=='twirl':
        img=twirl(img,(1.1 if side<0 else -1.1)*s); return zblur(img,0.10*s)
    return img
frames=[]
for k,(clip,a,sp,f0,tin,z0,z1,r0,r1,cx,cy) in enumerate(SH):
    n=bnd[k+1]-bnd[k]
    if sp==0:   # ramp: fast then slow
        u=np.linspace(0,1,n); v=1.8-(1.8-0.4)*np.clip(u/0.35,0,1); pos=np.concatenate([[0],np.cumsum(v)[:-1]])
    else: pos=np.arange(n)*sp
    src=load(clip,a,int(pos[-1])+2)
    for j in range(n):
        p=j/max(1,n-1); e=1-(1-p)**2
        f=src[min(int(pos[j]),len(src)-1)]
        f=cam(f,z0+(z1-z0)*e,r0+(r1-r0)*e,cx,cy)
        frames.append(np.clip(grade(f),0,255).astype(np.uint8))
out=[None]*N
for i in range(N): out[i]=frames[i]
# transitions around each boundary
for k in range(1,len(SH)):
    b=bnd[k]; typ=SH[k][4]
    if typ=='punch':
        for j in range(5):
            if b+j<N: z=1+0.10*(1-j/5)**2; out[b+j]=cam(frames[b+j],z,0,.5,.5).astype(np.float32)+ (28 if j==0 else 10 if j==1 else 0)
        continue
    if typ=='cut': continue
    if typ=='flash':
        for j,g in enumerate((90,45,15)):
            if b+j<N: out[b+j]=frames[b+j].astype(np.float32)+g
        continue
    if typ=='zoom':
        for d in (1,2):
            s=1-(d-1)/2
            out[b-d]=zblur(frames[b-d],0.18*s); out[b+d-1]=zblur(frames[b+d-1],0.14*s)
        continue
    for d in (1,2,3):
        s=(1-(d-1)/3)**1.5
        if b-d>=0: out[b-d]=trans(frames[b-d],typ,s,-1)
        if b+d-1<N: out[b+d-1]=trans(frames[b+d-1],typ,s,+1)
# exit: whip out on last 3 frames into the next shot of the review
for d in (1,2,3):
    out[N-d]=trans(frames[N-d],'whipL',(1-(d-1)/3)**1.5,-1)
path=sys.argv[1] if len(sys.argv)>1 else 'montage_v.mp4'
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
for f in out: ff.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
json.dump(dict(N=N,bnd=bnd,types=[s[4] for s in SH],beat=BEAT),open('montage.json','w'))
print('frames',N,N/FPS)
