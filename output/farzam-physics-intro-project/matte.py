# usage: matte.py start_idx end_idx  (indices at 15 fps sampling)
import cv2, numpy as np, sys, os
os.environ.setdefault("OMP_NUM_THREADS","2")
from rembg import new_session, remove
from PIL import Image
s=new_session("u2net_human_seg")
a,b=int(sys.argv[1]),int(sys.argv[2])
cap=cv2.VideoCapture("raw/raw.mp4")
os.makedirs("mattes",exist_ok=True)
for k in range(a,b):
    fn=f"mattes/m{k:05d}.png"
    if os.path.exists(fn): continue
    cap.set(cv2.CAP_PROP_POS_MSEC,k*1000/15); ok,f=cap.read()
    if not ok: break
    crop=cv2.resize(f[:,731:1339],(320,568))
    m=remove(Image.fromarray(cv2.cvtColor(crop,cv2.COLOR_BGR2RGB)),session=s,only_mask=True)
    cv2.imwrite(fn,np.array(m))
