# Rotoscoping: subject mattes with rembg (isnet-general-use), plus a clean background plate
# (subject removed by inpainting) so the subject can move on its own layer for camera parallax.
import sys,numpy as np,cv2
from PIL import Image
from rembg import new_session,remove
sess=new_session('isnet-general-use')
for n in sys.argv[1:]:
    im=Image.open(f'img/{n}.jpg').convert('RGB')
    m=remove(im,session=sess,only_mask=True,post_process_mask=True)
    a=np.array(m).astype(np.float32)/255
    a=cv2.GaussianBlur(a,(0,0),1.2)                     # soft edge (feather)
    rgba=np.dstack([np.array(im),(a*255).astype(np.uint8)])
    Image.fromarray(rgba,'RGBA').save(f'roto/{n}_fg.png')
    hard=(a>0.15).astype(np.uint8)*255
    hard=cv2.dilate(hard,np.ones((25,25),np.uint8))
    small=cv2.resize(np.array(im),None,fx=0.5,fy=0.5);hs=cv2.resize(hard,None,fx=0.5,fy=0.5)
    bgp=cv2.inpaint(cv2.cvtColor(small,cv2.COLOR_RGB2BGR),hs,9,cv2.INPAINT_TELEA)
    bgp=cv2.resize(bgp,(im.width,im.height),interpolation=cv2.INTER_CUBIC)
    orig=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR);k=cv2.GaussianBlur(hard,(0,0),6)[...,None]/255.0
    plate=(orig*(1-k)+bgp*k).astype(np.uint8)
    cv2.imwrite(f'roto/{n}_bg.jpg',plate,[cv2.IMWRITE_JPEG_QUALITY,90])
    print(n,'coverage',round(float((a>0.5).mean()),3),flush=True)
