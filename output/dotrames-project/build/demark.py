# remove white wall marks top-left: per-frame detection in a band, inpaint, re-add grain
import cv2,numpy as np,sys,os
src,dst,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); dbg=len(sys.argv)>5
os.makedirs(dst,exist_ok=True)
X0,X1,Y0,Y1=20,240,0,300
rng=np.random.default_rng(0)
for n in range(a,b):
    im=cv2.imread(f'{src}/{n:05d}.jpg'); r=im[Y0:Y1,X0:X1]
    g=cv2.cvtColor(r,cv2.COLOR_BGR2GRAY).astype(np.int16)
    bg=cv2.medianBlur(g.astype(np.uint8),45).astype(np.int16)
    m=((g-bg)>4).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
    out=cv2.inpaint(r,m*255,9,cv2.INPAINT_TELEA)
    soft=cv2.GaussianBlur(m.astype(np.float32),(15,15),0)[...,None]
    noise=rng.normal(0,2.2,r.shape).astype(np.float32)
    out=out.astype(np.float32)+noise*soft
    r2=(r*(1-soft)+out*soft)
    im[Y0:Y1,X0:X1]=np.clip(r2,0,255).astype(np.uint8)
    if dbg: im[Y0:Y1,X0:X1][m>0]=im[Y0:Y1,X0:X1][m>0]//2+np.array([0,120,0],np.uint8)
    cv2.imwrite(f'{dst}/{n:05d}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,95])
