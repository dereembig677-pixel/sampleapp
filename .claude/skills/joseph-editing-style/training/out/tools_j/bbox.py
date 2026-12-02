# bbox.py IMG x0 y0 x1 y1 [thr] -> bbox of near-white pixels (src px) and x1.5 values
import sys; from PIL import Image; import numpy as np
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int); x0,y0,x1,y1=map(int,sys.argv[2:6]); thr=int(sys.argv[6]) if len(sys.argv)>6 else 210
m=a[y0:y1,x0:x1].min(2)>thr; ys,xs=np.nonzero(m)
if len(xs)==0: print('none'); sys.exit()
b=(xs.min()+x0,ys.min()+y0,xs.max()+x0,ys.max()+y0); print('src',b,'1080:',[round(v*1.5) for v in b],'w,h',round((b[2]-b[0])*1.5),round((b[3]-b[1])*1.5))
rows=m.sum(1); print('rows with ink:', [y0+i for i in range(len(rows)) if rows[i]>2][:1], '...', [y0+i for i in range(len(rows)) if rows[i]>2][-1:])
