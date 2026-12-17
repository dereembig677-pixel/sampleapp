# Face-overlap QC for video 2: Haar face box (raw frame) -> comp zoom -> expanded -> front-layer alpha inside
# (only pixels on the person where a matte exists). Flags frames over 0.4 %.
import cv2, numpy as np, subprocess, os, sys
S='/tmp/claude-0/s/175998105372/scratchpad/'; W=S+'w3/'
src=open(W+'comp.py').read(); g={}
exec(src[:src.index('yy,xx=')].replace("raw=Reader(SRC)",""),g)
casc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
H,Wd=1920,1080; N=g['N']
p=subprocess.Popen(['ffmpeg','-v','error','-i',g['SRC'],'-vf','scale=1080:1920,fps=30','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
last=None; bad=[]; n=0
for f in range(N):
    t=f/30; b=p.stdout.read(H*Wd)
    if len(b)<H*Wd: break
    gray=np.frombuffer(b,np.uint8).reshape(H,Wd)
    if t>=33.07: continue
    fs=casc.detectMultiScale(cv2.resize(gray,(540,960)),1.1,5,minSize=(50,50))
    if len(fs): last=max(fs,key=lambda r:r[2]*r[3])*2
    else: continue          # B-roll / no face: skip rather than reuse a stale box
    x,y,w,h=last; z,(cx,cy)=g['zc'](t)
    x0,y0,x1,y1=x-0.12*w,y-0.35*h,x+1.12*w,y+1.12*h
    X0,Y0,X1,Y1=[int(round(v)) for v in (max(0,cx+(x0-cx)*z),max(0,cy+(y0-cy)*z),min(Wd,cx+(x1-cx)*z),min(H,cy+(y1-cy)*z))]
    gx=cv2.imread(W+f'gfx/g{f:05d}.png',cv2.IMREAD_UNCHANGED); a=gx[Y0:Y1,X0:X1,3]>64
    mp=W+f'mattes/m{f:05d}.png'
    if os.path.exists(mp):
        m=g['scale_about'](cv2.imread(mp,0).astype(np.float32)/255,z,(cx,cy))[Y0:Y1,X0:X1]>0.5
        cov=(a&m).sum()/max(1,m.sum())
    else: cov=a.mean()
    n+=1
    if cov>0.004: bad.append((f,round(t,2),round(cov*100,2),(X0,Y0,X1,Y1)))
print('checked',n,'flagged',len(bad))
for r in bad: print(r)
