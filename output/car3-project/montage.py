# B-roll rhythm montage in the style of reference 25 (dark moody grade, beat cuts, whip/twirl/rotate transitions)
import cv2, numpy as np, subprocess, json, sys
W,H=1080,1920; FPS=30; BPM=97; BEAT=60/BPM
B=lambda n:f'src/broll/{n}.mov'
# (clip, src_start, speed, beats, transition_in, z0, z1, r0, r1, cx, cy)
SH=[('0738',0.2,0.8,2  ,'cut'  ,1.18,1.06, 0, 0,.5,.55),
    ('0753',0.0,1.0,1  ,'whipL',1.25,1.35, 0, 0,.5,.5),
    ('0740',0.4,1.0,1  ,'rot'  ,1.30,1.42,-6,-2,.55,.45),
    ('0743',0.3,1.2,0.5,'punch',1.20,1.26, 0, 0,.5,.62),
    ('0743',2.0,1.2,0.5,'punch',1.65,1.72, 0, 0,.5,.66),
    ('0735',3.6,1.2,1  ,'twirl',1.10,1.22, 0, 0,.5,.5),
    ('0733',0.5,1.0,1  ,'whipU',1.05,1.12, 4, 0,.5,.5),
    ('0736',0.6,1.2,0.5,'punch',1.30,1.36, 0, 0,.5,.6),
    ('0737',1.0,1.2,0.5,'whipL',1.15,1.20, 0, 0,.5,.55),
    ('0734',1.0,1.0,1  ,'rot'  ,1.12,1.20,-5, 3,.5,.5),
    ('0746',0.8,1.0,1  ,'twirl',1.10,1.20, 0, 0,.5,.55),
    ('0753',0.6,1.0,0.5,'punch',1.60,1.66, 0, 0,.45,.5),
    ('0740',1.6,1.0,0.5,'punch',1.75,1.82, 0, 0,.55,.47),
    ('0735',0.4,1.2,1  ,'whipR',1.05,1.15, 0, 0,.5,.5),
    ('0743',1.0,1.0,1  ,'whipU',1.38,1.26, 0, 0,.5,.62),
    ('0746',0.0,0.0,3  ,'twirl',1.00,1.16,-3, 0,.5,.55)]   # speed 0 = ramp 1.6x -> 0.45x
DUR={}
def load(clip,a,n_src):
    cmd=['ffmpeg','-v','error','-ss',f'{a:.3f}','-i',B(clip),'-frames:v',str(n_src),'-vf',f'fps={FPS},scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','bgr24','-']
    raw=subprocess.run(cmd,capture_output=True).stdout; fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
    return fr
# shot frame boundaries on the beat grid
bnd=[0]; acc=0
for s in SH: acc+=s[3]; bnd.append(round(acc*BEAT*FPS))
N=bnd[-1]
x=np.arange(256)/255.0
def grade_lut():
    y=x*0.80                                   # exposure down
    y=np.clip(y+0.16*np.sin((y-0.42)*np.pi),0,1)   # contrast
    y=y**1.38
    y=np.where(y>0.72,0.72+(y-0.72)*0.55,y)    # highlight roll-off (bright showroom)
    b=np.clip(y*1.03+0.025*(1-y)**3,0,1); g=y; r=np.clip(y*0.98+0.03*y**2,0,1)   # teal shadows / warm highs
    return (np.stack([b,g,r],-1)*255).astype(np.uint8).reshape(256,1,3)
LUT=grade_lut()
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
rr=np.sqrt(((xx-W/2)/(W*0.58))**2+((yy-H/2)/(H*0.58))**2)
VIG=(1-0.55*np.clip(rr-0.3,0,1)**1.3)[...,None].astype(np.float32)
rng=np.random.default_rng(7)
def grade(img):
    g=cv2.LUT(img,LUT).astype(np.float32)
    m=g.mean(-1,keepdims=True); g=m+(g-m)*0.78   # desaturate a touch
    g=g*VIG+rng.normal(0,2.2,(H//2,W//2,1)).repeat(2,0).repeat(2,1).astype(np.float32)
    return g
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
        M=np.float32([[1,0,dx*off*W],[0,1,dy*off*H]]); img=cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_REFLECT)
        return mblur(img,dx*s*180,dy*s*180)
    if typ=='rot':
        img=cam(img,1+0.12*s,(14 if side<0 else -14)*s,.5,.5); return zblur(img,0.08*s)
    if typ=='twirl':
        img=twirl(img,(1.1 if side<0 else -1.1)*s); return zblur(img,0.10*s)
    return img
frames=[]
for k,(clip,a,sp,beats,tin,z0,z1,r0,r1,cx,cy) in enumerate(SH):
    n=bnd[k+1]-bnd[k]
    if sp==0:   # ramp: fast then slow
        u=np.linspace(0,1,n); v=1.6-(1.6-0.45)*np.clip(u/0.45,0,1)**1.0; pos=np.concatenate([[0],np.cumsum(v)[:-1]])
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
    for d in (1,2,3):
        s=(1-(d-1)/3)**1.5
        if b-d>=0: out[b-d]=trans(frames[b-d],typ,s,-1)
        if b+d-1<N: out[b+d-1]=trans(frames[b+d-1],typ,s,+1)
# exit: whip out on last 3 frames into the next shot of the review
for d in (1,2,3):
    out[N-d]=trans(frames[N-d],'whipL',(1-(d-1)/3)**1.5,-1)
# entry: quick flash-in on first 2 frames
out[0]=out[0].astype(np.float32)*0.4+255*0.35; out[1]=out[1].astype(np.float32)*0.8+40
path=sys.argv[1] if len(sys.argv)>1 else 'montage_v.mp4'
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
for f in out: ff.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
json.dump(dict(N=N,bnd=bnd,types=[s[4] for s in SH],beat=BEAT),open('montage.json','w'))
print('frames',N,N/FPS)
