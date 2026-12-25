import cv2,numpy as np
im=cv2.imread('character/head_threequarter_4x.png').astype(np.float32);H,W=im.shape[:2]
yy,xx=np.mgrid[:H,:W].astype(np.float32)
bg=np.median(np.concatenate([im[:40].reshape(-1,3),im[:600,:40].reshape(-1,3),im[:600,-60:].reshape(-1,3)]),0)
sat=im.max(2)-im.min(2);l=im.mean(2)
a=np.clip((186-l)/70,0,1);a=np.maximum(a,np.clip((sat-22)/45,0,1))
# keep only head: above hood/neck line
px=[0,200,262,325,360,400,440,480,520,600,683,710,740,755,765,772,1040];py=[765,765,768,774,784,795,808,820,824,826,826,821,804,788,768,740,700]
line=np.interp(xx[0],px,py);a*=np.clip((line[None]-yy)/2+.5,0,1)
hard=(a>.5).astype(np.uint8);n,lb,s,_=cv2.connectedComponentsWithStats(hard);k=1+np.argmax(s[1:,4]);hard=(lb==k).astype(np.uint8)
c,_=cv2.findContours(hard,cv2.RETR_CCOMP,1)[0:2];fill=hard.copy()
# fill interior holes except real gaps showing bg
inv=((1-hard)*(yy<line[None]-1)).astype(np.uint8);n,lb,s,_=cv2.connectedComponentsWithStats(inv)
for i in range(1,n):
    if s[i,4]<60 or l[lb==i].mean()<175: fill[lb==i]=1
solid=cv2.erode(fill,np.ones((5,5)));a=np.where(solid>0,1,a)*cv2.dilate(fill,np.ones((5,5)))
a=cv2.erode(a.astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)));a=cv2.GaussianBlur(a,(0,0),1.1)
# colour: pull edge pixels from just inside
core=cv2.erode(fill,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))).astype(np.float32)
acc=im*core[...,None];w=core.copy();q=im.copy()
f=cv2.inpaint(im.astype(np.uint8),((core<.5)&(cv2.dilate(fill,np.ones((9,9)))>0)&(np.abs(line[None]-yy)>14)).astype(np.uint8)*255,4,cv2.INPAINT_TELEA).astype(np.float32)
o=np.dstack([f,a*255])[:,::-1];cv2.imwrite('character/headcut.png',o.clip(0,255).astype(np.uint8))
b=np.float32((120,60,20))[None,None];al=o[...,3:]/255;cv2.imwrite('check_headcut.png',np.hstack([o[...,:3]*al+b*(1-al),np.repeat(al*255,3,2)]).clip(0,255).astype(np.uint8))
