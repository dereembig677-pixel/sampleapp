import sys, os, numpy as np, onnxruntime as ort
from rembg import new_session, remove
from PIL import Image
s=new_session('u2net_human_seg')
for a,b in [(148,310),(1075,1210)]:
  for i in range(a,b+1):
    f='%04d.png'%i; out='mask_u/'+f
    if os.path.exists(out): continue
    remove(Image.open('src/'+f),session=s,only_mask=True).save(out)
print('done')
