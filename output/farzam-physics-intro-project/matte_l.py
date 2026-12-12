import cv2, numpy as np, sys, os
from rembg import new_session, remove
from PIL import Image
s=new_session("u2net_human_seg"); a,b=int(sys.argv[1]),int(sys.argv[2])
cap=cv2.VideoCapture("raw/raw.mp4"); os.makedirs("mattes_l",exist_ok=True)
for k in range(a,b):
    fn=f"mattes_l/m{k:05d}.png"
    if os.path.exists(fn): continue
    cap.set(cv2.CAP_PROP_POS_MSEC,k*1000/15); ok,f=cap.read()
    if not ok: break
    crop=cv2.resize(f[:,400:1700],(650,540))
    m=remove(Image.fromarray(cv2.cvtColor(crop,cv2.COLOR_BGR2RGB)),session=s,only_mask=True)
    cv2.imwrite(fn,np.array(m))
