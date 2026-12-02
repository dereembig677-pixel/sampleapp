# sat.py IMG x0 y0 x1 y1 -> top saturated/bright colours (for thin strokes/text)
import sys; from PIL import Image; import numpy as np
im=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int); x0,y0,x1,y1=map(int,sys.argv[2:6])
r=im[y0:y1,x0:x1].reshape(-1,3); mx=r.max(1); mn=r.min(1); s=(mx-mn)
mode=sys.argv[6] if len(sys.argv)>6 else 'sat'
k=s if mode=='sat' else mx
idx=np.argsort(-k)[:max(5,len(r)//50)]
print('top', '#%02x%02x%02x'%tuple(np.median(r[idx],0).astype(int)), 'n',len(idx))
