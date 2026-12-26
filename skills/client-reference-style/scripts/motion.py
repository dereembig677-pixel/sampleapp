"""Motion primitives. RGB uint8 frame, top-left pixel coordinates, zero-based 29.97 fps clock."""
import numpy as np, cv2 as cv, json
from PIL import Image,ImageFont,ImageDraw
from functools import lru_cache
from pathlib import Path
cv.setNumThreads(1)
def clamp(a):return np.clip(a,0,1)
def ink(txt,font,w,h,rotate=False):
 f=ImageFont.truetype(str(font),360);x,y,r,b=f.getbbox(txt,direction='rtl',language='fa')
 im=Image.new('L',(r-x+20,b-y+20));ImageDraw.Draw(im).text((10-x,10-y),txt,font=f,fill=255,direction='rtl',language='fa')
 a=np.array(im);x,y,u,v=cv.boundingRect(a);a=a[y:y+v,x:x+u]
 if rotate:a=np.rot90(a)
 return cv.resize(a,(w,h),interpolation=cv.INTER_AREA)
def paint(a,x,y,m,col=(255,255,255),alpha=1.):
 x,y=int(x),int(y);h,w=m.shape;v=max(0,-y);u=max(0,-x);r=min(w,a.shape[1]-x);b=min(h,a.shape[0]-y)
 if r<=u or b<=v:return
 d=a[y+v:y+b,x+u:x+r];t=m[v:b,u:r,None].astype(np.float32)*(alpha/255)
 p=np.array(col,np.float32) if type(col) in [tuple,list] else col[v:b,u:r]
 d[:]=np.clip(d*(1-t)+p*t+.5,0,255)
@lru_cache(60)
def rounded(w,h,r):
 y,x=np.ogrid[:h,:w];r=min(r,h/2,w/2)
 return np.uint8(255*clamp(r+.5-np.hypot(np.maximum(abs(y+.5-h*.5)-h*.5+r,0),np.maximum(abs(x+.5-w*.5)-w*.5+r,0))))
def blur(m,s):
 return cv.GaussianBlur(m,(0,0),s) if s>.25 else m
def shade(a,x,y,m,dx=5,dy=7,s=4,amount=.84):
 p=round(s*3);mask=blur(np.pad(m,p),s)
 paint(a,x+dx-p,y+dy-p,mask,(0,0,0),amount)
def text(a,x,y,m,style='body',color=(255,255,255),alpha=1,side=0):
 if style=='display' or style=='hero':
  shade(a,x,y,m,6,9,5,alpha*.94)
  for t in range(8,0,-1):paint(a,x+t,y+t,m,(39+t*2,36+t*2,35+t*3),alpha*.43)
 elif style=='body':shade(a,x,y,m,2,3,2,alpha*.81)
 else:shade(a,x,y,m,4,5,4,alpha*.73)
 paint(a,x,y,m,color,alpha)
def band(a,x,y,w,h,t,J,rough=False):
 if t<0:return
 off=J['spring'][min(t,len(J['spring'])-1)]
 if rough:off=max(0,40-6*t)
 y+=off;w2=round(w*(1-.024*np.exp(-((t-3)/1.9)**2)));x+=round((w-w2)/2)
 m=rounded(w2,h,h//2);shade(a,x,y,m,3,8,7,.8)
 if t<5:
  pad=28;m=np.pad(m,((pad,pad),(0,0)));y-=pad;m=cv.blur(m,(1,[41,25,11,4,3][t]))
 paint(a,x,y,m,J['brown'],[.76,.94,1][min(2,t)])
def rail(a,J,dy=0):
 x,y,w,h=J['rail'];y+=dy;r=rounded(w,h,h/2)
 paint(a,x,y,r,(0,0,0),.66)
 e=(r.astype('float32')-np.pad(r[:-1],((1,0),(0,0)))).clip(0,255);e*=np.exp(-np.arange(h)[:,None]/5.)
 paint(a,x,y,e,(255,255,255),.86)
def photo(a,p,cx,cy,w,h,scale=1.,r=28,sigma=0):
 u,v=round(w*scale),round(h*scale)
 if min(u,v)<1:return
 q=blur(cv.resize(p,(u,v),interpolation=cv.INTER_LANCZOS4),sigma)
 x=round(cx-u/2);y=round(cy-v/2);m=rounded(u,v,r*scale);shade(a,x,y,m,1,6,8,.52)
 paint(a,x,y,m,q)
def arrow(a,progress,fade,J):
 if progress<=0:return
 pts=np.array(J['arrow'],float)-[145,775];t=np.linspace(0,1,201)[:,None];s=1-t
 pos=pts[0]*s**3+3*pts[1]*t*s*s+3*pts[2]*s*t*t+pts[3]*t**3
 d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pos,axis=0),axis=1))]
 mask=np.zeros((600,660),np.uint8);tip=min(np.searchsorted(d,d[-1]*progress),200)
 for k in range(tip):
  if d[k]%14<=8:cv.line(mask,tuple(np.rint(pos[k]*3).astype(int)),tuple(np.rint(pos[k+1]*3).astype(int)),255,6,cv.LINE_AA)
 v=pos[tip]-pos[max(tip-4,0)];v/=np.linalg.norm(v)+1e-8;u=np.array([-v[1],v[0]])
 if progress>.65:
  p=pos[tip];cv.fillPoly(mask,[np.int32(3*np.array([p+5*v,p-10*v+7*u,p-5*v,p-10*v-7*u]))],255,cv.LINE_AA)
 m=cv.resize(mask,(220,200),interpolation=cv.INTER_AREA)
 for width,gain,col in [(10,2.1,(255,190,82)),(3,1.1,(255,220,138)),(.3,1,(255,254,214))]:
  z=blur(m.astype(np.float32),width);paint(a,145,775,np.minimum(255,z*gain),col,fade)
def two():
 P=[[(302,837),(310,826),(318,781),(322,766)],[(322,766),(329,775),(334,785),(341,793)],[(341,793),(361,802),(395,800),(404,766)],[(404,766),(402,827),(390,880),(355,873)],[(355,873),(352,909),(346,966),(343,981)],[(343,981),(338,907),(329,876),(302,837)]]
 t=np.linspace(0,1,38)[:,None];s=1-t
 xy=np.vstack([s**3*np.array(b)+3*t*s**2*np.array(c)+3*t**2*s*np.array(d)+t**3*np.array(e) for b,c,d,e in P])
 m=np.zeros((680,338),np.uint8);cv.fillPoly(m,[np.int32((xy-[298,761])*3)],255,cv.LINE_AA)
 return cv.resize(m,(113,227),interpolation=cv.INTER_AREA)
def number(a,t,m=None,rough=False):
 if t<0 or t>37:return
 if m is None:m=two()
 x=298;y=761;v=float(min(1,(t+1)/5,(38-t)/5))
 if (t<=12 or t>=28) and not rough:
  dx,dy=([-.03,-.21,-.47,-.61,-.77,-.88,-.98,-1,-1,-1,-1,-1,-1][t],max(-.2,1-.124*t)) if t<=12 else (.72-.09*(t-28),.38+.08*(t-28))
  s=(min(1,(t+1)/5,(12-t)/4) if t<=12 else min(1,(t-28)/4,(38-t)/3))
  z=np.zeros((252,540),np.float32)
  for j in range(1,63):
   p=j*5;M=np.array([[.5,0,(x+dx*p)/2],[0,.5,(y+dy*p-643)/2]],np.float32)
   z[:,:360]+=cv.warpAffine(m,M,(360,252)).astype('float32')*(1-j/64)**.83
  z=cv.resize(blur(z[:,:360],14),(720,504))
  paint(a,0,643,np.minimum(213,z/13.7),(227,228,237),s)
 shade(a,x,y,m,2,6,6,.45*v);paint(a,x,y,m,alpha=v)
def leak(a,t):
 if not 0<=t<7:return
 Y,X=np.mgrid[0:1280:4,0:720:4];u=Y/1280;v=X/720
 edge=[.479,.308,.241,.205,.205,.237,.263][t]-.048*v
 k=clamp(.5+(u-edge)/[.092,.23,.48,.56,.45,.37,.45][t])
 strength=[.994,.998,.982,.56,.56,.403,.34][t]
 glow=(k*.99+.01)*strength
 col=np.array([[255,121,49],[255,172,78],[255,120,51],[179,81,39],[179,81,39],[158,79,43],[158,88,49]][t])
 light=glow[:,:,None]*col+np.maximum(0,(u-.79)/.21)[:,:,None]**3*np.array([145,102,15])*[1,1,1,.75,.66,.46,0][t]
 a[:]=np.minimum(255,255-(255-a.astype(np.float32))*(1-cv.resize(light.astype('float32'),(720,1280))/255))
