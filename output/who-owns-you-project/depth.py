# Monocular depth (Depth Anything V2) for every image -> 8-bit depth maps (white = near) used by the WebGL parallax plate.
import torch,numpy as np,cv2,glob,os
from PIL import Image
from transformers import pipeline
pipe=pipeline('depth-estimation',model='depth-anything/Depth-Anything-V2-Base-hf',device='cpu')
for f in sorted(glob.glob('img/[0-9][0-9].jpg')):
    n=os.path.basename(f)[:2];im=Image.open(f).convert('RGB')
    d=np.array(pipe(im)['predicted_depth'].squeeze().float().numpy() if hasattr(pipe(im)['predicted_depth'],'numpy') else pipe(im)['depth'])
    d=cv2.resize(d.astype(np.float32),im.size,interpolation=cv2.INTER_CUBIC)
    lo,hi=np.percentile(d,1),np.percentile(d,99);d=np.clip((d-lo)/(hi-lo+1e-6),0,1)
    d=cv2.bilateralFilter(d,9,0.1,7);d=cv2.GaussianBlur(d,(0,0),2)
    cv2.imwrite(f'depth/{n}.png',(d*255).astype(np.uint8));print(n,flush=True)
