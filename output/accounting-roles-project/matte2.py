import os
from rembg import new_session, remove
from PIL import Image
s=new_session('u2net_human_seg')
for a,b in [(550,705),(1540,1664)]:
  for i in range(a,b+1):
    f='%04d.png'%i; out='mask_u/'+f
    if os.path.exists(out) or not os.path.exists('src/'+f): continue
    remove(Image.open('src/'+f),session=s,only_mask=True).save(out)
print('done')
