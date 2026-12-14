import sys,glob,numpy as np
from PIL import Image
from rembg import new_session, remove
s=new_session("u2net_human_seg")
fs=sorted(glob.glob("proxy/*.jpg")); out=np.zeros((len(fs),640,360),np.uint8)
for i,f in enumerate(fs):
  out[i]=np.array(remove(Image.open(f),session=s,only_mask=True))
  if i%100==0: print(i,flush=True)
np.save("masks.npy",out)
