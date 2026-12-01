import sys,os,numpy as np
from rembg import new_session, remove
from PIL import Image
s=new_session('u2net_human_seg'); os.makedirs('mat',exist_ok=True)
for i in range(int(sys.argv[1]),int(sys.argv[2])+1):
    f='%04d.png'%i; im=Image.open('src/'+f); w,h=im.size
    remove(im.resize((w//2,h//2)),session=s,only_mask=True).resize((w,h),Image.BILINEAR).save('mat/'+f)
print('done')
