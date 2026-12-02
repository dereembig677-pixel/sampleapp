import sys, os, numpy as np, onnxruntime as ort
from rembg import new_session, remove
from PIL import Image
so=ort.SessionOptions(); so.enable_cpu_mem_arena=False
s=new_session('u2net_human_seg',sess_opts=so)
a,b=int(sys.argv[1]),int(sys.argv[2])
for i in range(a,b+1):
    f='%04d.png'%i; out='mask_u/'+f
    if os.path.exists(out) or not os.path.exists('src/'+f): continue
    remove(Image.open('src/'+f),session=s,only_mask=True).save(out)
print('done')
