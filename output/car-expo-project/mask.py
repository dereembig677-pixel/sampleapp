import sys, glob, os, numpy as np
from PIL import Image
from rembg import new_session, remove
k,n=int(sys.argv[1]),int(sys.argv[2])
s=new_session("u2net_human_seg")
fs=sorted(glob.glob("frames/*.jpg"))[k::n]
for f in fs:
  o="masks/"+os.path.basename(f).replace(".jpg",".png")
  if os.path.exists(o): continue
  im=Image.open(f).resize((540,960))
  m=remove(im,session=s,only_mask=True)
  m.save(o)
