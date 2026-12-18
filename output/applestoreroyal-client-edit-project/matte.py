import sys, os, numpy as np, cv2
os.environ.setdefault('OMP_NUM_THREADS','2')
from rembg import remove, new_session
from PIL import Image
src,dst,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
s=new_session('u2net_human_seg')
for i in range(a,b):
    o=f'{dst}/{i:04d}.png'
    if os.path.exists(o): continue
    im=Image.open(f'{src}/{i:04d}.jpg').convert('RGB')
    m=np.array(remove(im.resize((540,960)),session=s,only_mask=True))
    bm=(m>128).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(bm); keep=np.zeros_like(bm)
    for k in range(1,n):
        if st[k,cv2.CC_STAT_AREA]>3500: keep[lab==k]=1
    m=(m*keep).astype(np.uint8)
    m=cv2.resize(m,(1080,1920),interpolation=cv2.INTER_CUBIC)
    Image.fromarray(m).save(o)
    if i%50==0: print(i,flush=True)
