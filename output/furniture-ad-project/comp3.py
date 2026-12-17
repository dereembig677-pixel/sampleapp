import cv2, numpy as np, sys, os, subprocess
from plan3 import *
GDIR=sys.argv[1]; MODE=sys.argv[2]   # 'frames:<list>' or 'video:<out>'
cap=cv2.VideoCapture('../src2/inter_all.mp4')
cur={'i':-1,'im':None}
def get_src(f):
    f=min(f,SRC_N-1)
    if f==cur['i']: return cur['im']
    if f!=cur['i']+1: cap.set(cv2.CAP_PROP_POS_FRAMES,f)
    ok,im=cap.read()
    if ok: cur['i'],cur['im']=f,im
    return cur['im']
def warp(im,z,c,scale_in=1.0,interp=cv2.INTER_LINEAR):
    k=K0*z*scale_in; M=np.float32([[k,0,c[0]*(1-z)],[0,k,c[1]*(1-z)]])
    return cv2.warpAffine(im,M,(W,H),flags=interp,borderMode=cv2.BORDER_REFLECT)
def load_rgba(p):
    if not os.path.exists(p): return None
    im=cv2.imread(p,cv2.IMREAD_UNCHANGED)
    return None if im is None or im[...,3].max()==0 else im
def over(base,rgba,extra_alpha=None):
    a=rgba[...,3:4].astype(np.float32)/255
    if extra_alpha is not None: a=a*extra_alpha[...,None]
    return (base*(1-a)+rgba[...,:3].astype(np.float32)*a)
END_F=SRC_N-1
def frame(i):
    t=i/FPS
    if i<SRC_N:
        f=i; z,c,bl=zoom(f); pz,pb=punch(f); z*=pz; bl=max(bl,pb*0.5); im=get_src(f)
        out=warp(im,z,c).astype(np.float32)
        if bl>0.02:   # zoom-through motion blur: average a few zoom samples
            acc=out.copy(); n=1
            for d in (0.012,0.024,0.036):
                acc+=warp(im,z*(1+d*bl*2),c); n+=1
            out=acc/n
        if i<14:      # blur-to-sharp open
            s=(1-ease_out3(i/14))*16
            if s>0.3: out=cv2.GaussianBlur(out,(0,0),s)
    else:             # end: freeze last frame, keep gentle push-in, defocus
        f=END_F; z,c,_=zoom(f); te=t-SRC_DUR
        z*=1+0.025*ease_io(te/1.2); out=warp(get_src(f),z,c).astype(np.float32)
        s=12*ease_io(te/0.6)
        if s>0.3: out=cv2.GaussianBlur(out,(0,0),s)
    fr=cv2.imread(f'{GDIR}/x{i:05d}.png',cv2.IMREAD_UNCHANGED) if os.path.exists(f'{GDIR}/x{i:05d}.png') else None
    if fr is not None and fr[...,3].max()>0:
        fm=(fr[...,3].astype(np.float32)/255)[...,None]
        out=out*(1-fm)+cv2.GaussianBlur(out,(0,0),16)*fm
    back=load_rgba(f'{GDIR}/b{i:05d}.png')
    if back is not None:
        m=None; mp=(f'../matte_new/{i:05d}.png' if i<OFF else f'../matte/{i-OFF:05d}.png')
        if i<SRC_N and os.path.exists(mp):
            mm=cv2.imread(mp,0); z,c,_=zoom(i)
            m=warp(mm,z*punch(i)[0],c,scale_in=2.0).astype(np.float32)/255
            m=cv2.GaussianBlur(m,(0,0),1.2); m=1-m
        out=over(out,back,m)
    front=load_rgba(f'{GDIR}/f{i:05d}.png')
    if front is not None: out=over(out,front)
    return np.clip(out,0,255).astype(np.uint8)
if MODE.startswith('frames:'):
    for i in map(int,MODE[7:].split(',')):
        cv2.imwrite(f'prev_{i}.jpg',cv2.resize(frame(i),(540,960)))
else:
    a,b=map(int,MODE.split(':')[1].split('-')); outp=MODE.split(':')[2]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p',outp],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(frame(i).tobytes())
    p.stdin.close(); p.wait()
