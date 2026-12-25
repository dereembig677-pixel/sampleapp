# blue-screen keyer: key(src,dst)
import cv2,numpy as np
def key(src,dst,lo=.30,hi=.86):
    im=(cv2.imread(src) if isinstance(src,str) else src).astype(np.float32);b,g,r=im[...,0],im[...,1],im[...,2]
    # local background estimate (screen has a slight gradient)
    d=(b-r);sat=d/np.maximum(b,1);d0=np.median(np.concatenate([d[:40,:120].ravel(),d[:40,-40:].ravel()]));s0=np.median(sat[:40,:120])
    hard=((d>.80*d0)&(sat>.8*s0)).astype(np.uint8);hard=cv2.erode(hard,np.ones((3,3)))
    w=cv2.GaussianBlur(hard.astype(np.float32),(0,0),25)[...,None]+1e-4;bg=cv2.GaussianBlur(im*hard[...,None],(0,0),25)/w
    far=(w<.004);gm=np.median(im[hard>0],0);bg=np.where(far,gm,bg)
    dl=bg[...,0]-bg[...,2]
    a=1-np.clip((d/dl-lo)/(hi-lo),0,1)
    # only pixels near real screen may be transparent -> shadows/spill inside the figure stay solid
    near=cv2.dilate(hard,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));a=np.where(near>0,a,1)
    al=a[...,None];fg=np.where(al>.05,(im-bg*(1-al))/np.maximum(al,.05),im);fg=np.clip(fg,0,255)
    lum=fg.max(2);lim=np.maximum(fg[...,1],fg[...,2])*1.02+4;ex=np.maximum(fg[...,0]-lim,0);fg[...,0]-=ex
    # cyan spill: green may not exceed red by much on this wardrobe
    g2=np.minimum(fg[...,1],fg[...,2]*1.04+5);fg[...,1]=g2;fg[...,0]=np.minimum(fg[...,0],np.maximum(fg[...,1],fg[...,2])*1.02+4)
    n,l,s,_=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8));k=1+np.argmax(s[1:,4]);a=a*cv2.dilate((l==k).astype(np.uint8),np.ones((5,5)))
    out=np.dstack([fg,a*255]).round().clip(0,255).astype(np.uint8);cv2.imwrite(dst,out);return out
