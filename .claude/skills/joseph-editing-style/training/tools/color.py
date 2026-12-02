# color.py IMAGE x0 y0 x1 y1  -> dominant colours (hex) in the box, plus mean
import sys; from PIL import Image; import numpy as np
im=np.asarray(Image.open(sys.argv[1]).convert('RGB')); x0,y0,x1,y1=map(int,sys.argv[2:6])
r=im[y0:y1,x0:x1].reshape(-1,3); q=(r//16)*16+8
vals,cnt=np.unique(q,axis=0,return_counts=True); o=np.argsort(-cnt)[:6]
print('mean #%02x%02x%02x'%tuple(r.mean(0).astype(int)))
for i in o: print('#%02x%02x%02x'%tuple(vals[i]), f'{cnt[i]/len(r):.0%}')
