import cv2, numpy as np, sys
from rembg import remove, new_session
from PIL import Image
s=new_session(sys.argv[3])
cap=cv2.VideoCapture(sys.argv[1]); i=0
while True:
    ok,f=cap.read()
    if not ok: break
    m=remove(Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2RGB)),session=s,only_mask=True)
    np.asarray(m); m.save(f"{sys.argv[2]}/{i:04d}.png"); i+=1
    if i%100==0: print(i,flush=True)
print('done',i)
