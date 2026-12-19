import sys, os, glob, onnxruntime as ort
from rembg import new_session, remove
from PIL import Image
model,outd,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
so=ort.SessionOptions(); so.intra_op_num_threads=int(os.environ.get('NT','3'))
s=new_session(model,sess_opts=so)
for i in range(a,b+1):
    f=f'src/{i:04d}.png'; o=f'{outd}/{i:04d}.png'
    if not os.path.exists(f) or os.path.exists(o): continue
    remove(Image.open(f),session=s,only_mask=True).save(o); print(i,flush=True)
