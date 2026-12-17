# Face-overlap QC: Haar face box on the raw frame -> same zoom as comp.py -> expand to cover hair/chin
# -> measure front-layer graphics alpha inside it. Behind-pass graphics are excluded (the person matte covers them).
import cv2, numpy as np, subprocess, math, sys, json
sys.argv=[sys.argv[0]]
import importlib.util
S='/tmp/claude-0/s/175998105372/scratchpad/'; W=S+'work/'
src=open(W+'comp.py').read(); src=src[:src.index('def scale_about')].replace("raw=Reader(SRC+'raw.mp4',True)",'').replace("apps=[Reader(W+'app0.mp4'),Reader(W+'app1.mp4'),Reader(W+'app2.mp4')]",'')   # reuse helpers only (zoom, centre, scale_about)
g={}; exec(src,g)
g2={}; exec(open(W+'comp.py').read()[open(W+'comp.py').read().index('def scale_about'):open(W+'comp.py').read().index('def gblur')],dict(g,**{'np':np,'cv2':cv2}),g2)
g2['scale_about']=lambda img,z,c,_g=g: (img if abs(z-1)<1e-4 else cv2.warpAffine(img,np.float32([[z,0,c[0]*(1-z)],[0,z,c[1]*(1-z)]]),(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT))
casc=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
H,Wd=1920,1080
p=subprocess.Popen(['ffmpeg','-v','error','-i',S+'src/raw.mp4','-vf','scale=1080:-2,crop=1080:1920,fps=30','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
N=1122; last=None; rows=[]; bad=[]
for f in range(N):
    t=f/30
    b=p.stdout.read(H*Wd)
    if len(b)==H*Wd: gray=np.frombuffer(b,np.uint8).reshape(H,Wd)
    if 14.5<=t<23.42: continue
    small=cv2.resize(gray,(540,960))
    fs=casc.detectMultiScale(small,1.1,5,minSize=(60,60))
    if len(fs):
        x,y,w,h=max(fs,key=lambda r:r[2]*r[3])*2; last=(x,y,w,h)
    if last is None: continue
    x,y,w,h=last
    # expand: hair above, chin below, ears at sides
    x0,y0,x1,y1=x-0.12*w, y-0.35*h, x+1.12*w, y+1.12*h
    z=g['zoom'](t); cx,cy=g['centre'](t)
    X0,Y0=cx+(x0-cx)*z, cy+(y0-cy)*z; X1,Y1=cx+(x1-cx)*z, cy+(y1-cy)*z
    X0,Y0,X1,Y1=[int(round(v)) for v in (max(0,X0),max(0,Y0),min(Wd,X1),min(H,Y1))]
    gx=cv2.imread(W+f'gfx/g{f:05d}.png',cv2.IMREAD_UNCHANGED)
    a=gx[Y0:Y1,X0:X1,3].astype(np.float32)/255
    import os
    mp=W+f'mattes/m{f:05d}.png'
    if os.path.exists(mp):   # precise: only graphics pixels that sit ON the person inside the head box
        m=g2['scale_about'](cv2.imread(mp,0).astype(np.float32)/255,z,(cx,cy))[Y0:Y1,X0:X1]
        cov=float(((a>0.25)&(m>0.5)).sum()/max(1,(m>0.5).sum()))
    else:
        cov=float((a>0.25).mean()); rows.append((f,round(t,2),cov,(X0,Y0,X1,Y1)))
    if cov>0.004: bad.append((f,round(t,2),round(cov*100,2),(X0,Y0,X1,Y1)))
print('checked',len(rows),'frames; flagged',len(bad))
for r in bad[:80]: print(r)
json.dump(rows,open(W+'facecheck.json','w'))
