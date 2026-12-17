import cv2, numpy as np, sys
from rembg import new_session, remove
sess=new_session(sys.argv[1])
cap=cv2.VideoCapture('src2/inter_all.mp4'); f0,f1=int(sys.argv[2]),int(sys.argv[3])
cap.set(cv2.CAP_PROP_POS_FRAMES,f0)
for f in range(f0,f1):
    ok,im=cap.read()
    small=cv2.resize(im,(648,1152))
    m=remove(small,session=sess,only_mask=True)
    cv2.imwrite(f'matte_new/{f:05d}.png',np.array(m))
    if f==f0: print('first done',flush=True)
