# Rotoscope downloaded Met Museum (CC0) objects into transparent PNG elements for the collage.
# usage: python3 el_roto.py <srcdir> name...
import sys,numpy as np,cv2
from PIL import Image
from rembg import new_session,remove
sess=new_session('isnet-general-use');src=sys.argv[1]
for n in sys.argv[2:]:
    im=Image.open(f'{src}/{n}_hi.jpg').convert('RGB');im.thumbnail((1600,1600))
    a=np.array(remove(im,session=sess,only_mask=True,post_process_mask=True)).astype(np.float32)/255
    # keep the largest connected component (drops museum labels / stray specks)
    k,lab,st,_=cv2.connectedComponentsWithStats((a>0.5).astype(np.uint8))
    if k>1:
        big=1+np.argmax(st[1:,cv2.CC_STAT_AREA]);keep=cv2.dilate((lab==big).astype(np.uint8),np.ones((9,9),np.uint8))
        a=a*keep
    a=cv2.GaussianBlur(a,(0,0),0.8)
    rgb=np.array(im).astype(np.float32)
    # archival grade: warm sepia, lifted blacks, a little contrast — so the object sits with the generated images
    g=rgb.mean(2,keepdims=True);sep=np.concatenate([g*1.07+10,g*0.95+4,g*0.78-4],2)
    rgb=np.clip(rgb*0.45+sep*0.55,0,255)
    ys,xs=np.where(a>0.05);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    out=np.dstack([rgb,a*255]).astype(np.uint8)[y0:y1,x0:x1]
    Image.fromarray(out,'RGBA').save(f'elements/{n}.png');print(n,out.shape,flush=True)
