# rows.py IMG x0 y0 x1 y1 mode(white|blue|dark) -> row & col extents of text pixels (source px and x1.5)
import sys; from PIL import Image; import numpy as np
im=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int); x0,y0,x1,y1=map(int,sys.argv[2:6]); m=sys.argv[6]
a=im[y0:y1,x0:x1]; R,G,B=a[...,0],a[...,1],a[...,2]
if m=='white': k=(R>200)&(G>200)&(B>200)
elif m=='blue': k=(B>200)&(B-R>80)
elif m=='dark': k=(R<80)&(G<80)&(B<80)
rows=np.where(k.sum(1)>0)[0]; cols=np.where(k.sum(0)>0)[0]
# list contiguous row bands
bands=[];s=None;p=None
for r in rows:
  if s is None: s=r
  elif r!=p+1: bands.append((s,p)); s=r
  p=r
if s is not None: bands.append((s,p))
for b in bands:
  sub=k[b[0]:b[1]+1]; c=np.where(sub.sum(0)>0)[0]
  print(f"rows {y0+b[0]}-{y0+b[1]} (h {b[1]-b[0]+1}) cols {x0+c[0]}-{x0+c[-1]} | 1080: y {1.5*(y0+b[0]):.0f}-{1.5*(y0+b[1]):.0f} h {1.5*(b[1]-b[0]+1):.0f} x {1.5*(x0+c[0]):.0f}-{1.5*(x0+c[-1]):.0f} cx {0.75*(2*x0+c[0]+c[-1]):.0f}")
