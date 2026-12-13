# make the speaker's wall uniform. Per frame: person mask (rembg), split wall vs arch panel by saturation,
# smooth each region separately with normalized convolution (no bleed across the arch edge or from the person),
# keep a thin band at the arch edge and the fine grain, composite the person back.
# usage: python3 wall.py src dst a b [debug]
import sys,os,cv2,numpy as np
from rembg import new_session, remove
from PIL import Image
src,dst,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); dbg=len(sys.argv)>5
os.makedirs(dst,exist_ok=True); S=new_session('u2net_human_seg')
SIG=50   # smoothing sigma at half resolution (~100 px full res): removes stains, keeps the vignette
def nconv(img,w,s):
    H,W_=w.shape; img=cv2.resize(img,(W_//4,H//4),interpolation=cv2.INTER_AREA); w=cv2.resize(w,(W_//4,H//4),interpolation=cv2.INTER_AREA); s=s/4
    num=cv2.GaussianBlur(img*w[...,None],(0,0),s); den=cv2.GaussianBlur(w,(0,0),s)[...,None]
    return cv2.resize(num/np.maximum(den,1e-4),(W_,H),interpolation=cv2.INTER_CUBIC)
def _old(img,w,s):
    num=cv2.GaussianBlur(img*w[...,None],(0,0),s); den=cv2.GaussianBlur(w,(0,0),s)[...,None]
    return num/np.maximum(den,1e-4)
for n in range(a,b):
    if os.path.exists(f'{dst}/{n:05d}.jpg') and os.path.getsize(f'{dst}/{n:05d}.jpg')>100000: continue
    im=cv2.imread(f'{src}/{n:05d}.jpg'); f=im.astype(np.float32)/255
    pm=np.array(remove(Image.fromarray(im[...,::-1]),session=S,only_mask=True)).astype(np.float32)/255
    h=cv2.resize(f,(960,540),interpolation=cv2.INTER_AREA)
    ph=cv2.resize(pm,(960,540),interpolation=cv2.INTER_AREA)
    pbig=cv2.dilate((ph>0.2).astype(np.uint8),np.ones((15,15),np.uint8)).astype(np.float32)
    sat=cv2.cvtColor((h*255).astype(np.uint8),cv2.COLOR_BGR2HSV)[...,1].astype(np.float32)
    sat=cv2.GaussianBlur(sat,(0,0),3)
    vals=sat[pbig<0.5].astype(np.uint8)
    thr,_=cv2.threshold(vals,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    arch=(sat<thr).astype(np.uint8)
    arch=cv2.morphologyEx(arch,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    arch=cv2.morphologyEx(arch,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8))
    nl,lab,st,_=cv2.connectedComponentsWithStats(arch)
    if nl>1: k=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); arch=(lab==k).astype(np.uint8)
    arch=cv2.morphologyEx(arch,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8))
    # full-res region masks
    A=cv2.resize(arch.astype(np.float32),(1920,1080),interpolation=cv2.INTER_LINEAR)
    A=(cv2.GaussianBlur(A,(0,0),2)>0.5).astype(np.float32)
    Ah=cv2.resize(A,(960,540),interpolation=cv2.INTER_AREA)
    wA=Ah*(1-pbig); wW=(1-Ah)*(1-pbig)
    sA=cv2.resize(nconv(h,wA,SIG),(1920,1080),interpolation=cv2.INTER_CUBIC)
    sW=cv2.resize(nconv(h,wW,SIG),(1920,1080),interpolation=cv2.INTER_CUBIC)
    Aa=cv2.GaussianBlur(A,(0,0),1.2)
    smooth=sA*Aa[...,None]+sW*(1-Aa[...,None])
    # thin band around the arch edge keeps its original shading (bevel/shadow line)
    edge=cv2.morphologyEx(A,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))
    band=cv2.GaussianBlur(cv2.dilate(edge,np.ones((15,15),np.uint8)),(0,0),5)
    fine=f-cv2.GaussianBlur(f,(0,0),1.5)
    bg=smooth+fine*0.85
    bg=f*band[...,None]+bg*(1-band[...,None])
    pmk=cv2.GaussianBlur(cv2.dilate((pm>0.25).astype(np.uint8),np.ones((7,7),np.uint8)).astype(np.float32),(0,0),3)
    out=f*pmk[...,None]+bg*(1-pmk[...,None])
    if dbg: out[...,1]+=0.25*edge
    cv2.imwrite(f'{dst}/{n:05d}.jpg',np.clip(out*255,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
