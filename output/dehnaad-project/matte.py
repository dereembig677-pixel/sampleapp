import sys, os, onnxruntime as ort
from rembg import new_session, remove
from PIL import Image
so=ort.SessionOptions(); so.enable_cpu_mem_arena=False
s=new_session('u2net_human_seg',sess_opts=so)
a,b,step=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 1
for i in range(a,b,step):
    f='%05d.png'%i; out='mask/'+f
    if os.path.exists(out) or not os.path.exists('src/'+f): continue
    remove(Image.open('src/'+f),session=s,only_mask=True).save(out)
print('done',a,b)
