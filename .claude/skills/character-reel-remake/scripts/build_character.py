# Head + expressions on the finished body -> scene/a/char.png, char2.png (neutral mouth), blink.png. Run from the project folder.
import cv2,numpy as np
cv=cv2
b=cv.imread('character/body.png',-1).astype(np.float32);rgb,al=b[...,:3],b[...,3];H,W=al.shape
Y,X=np.mgrid[:H,:W].astype(np.float32)
h=cv.imread('character/headcut.png',-1).astype(np.float32);SC,TX,TY=.83,490.5,642-825*.83
hc=h[...,:3].copy()
def P(x,y):return (x,y)
def ell(im,c,ax,ang,col,soft):
    m=np.zeros(im.shape[:2],np.float32);cv.ellipse(m,(int(c[0]*16),int(c[1]*16)),(int(ax[0]*16),int(ax[1]*16)),ang,0,360,1,-1,cv.LINE_AA,4);m=cv.GaussianBlur(m,(0,0),soft)[...,None];return im*(1-m)+np.float32(col)*m
# tidy the upscaler speck, then the small catch-light from the portrait
hc=ell(hc,(439,556),(12,5),0,(26,28,32),2);hc=ell(hc,(318,561),(8,4),0,(26,28,32),2)
hc=ell(hc,(325,570),(3.6,4.4),0,(238,242,248),.8);hc=ell(hc,(451,567),(4.8,5.4),0,(238,242,248),.8)
def curve(im,pts,w0,col=(18,26,44)):
    p=np.array(pts,float);t=np.linspace(0,1,240)[:,None];q=(1-t)**2*p[0]+2*t*(1-t)*p[1]+t*t*p[2];m=np.zeros(im.shape[:2],np.float32)
    for i,(x,y) in enumerate(q):cv.circle(m,(int(x*16),int(y*16)),int(w0*(.4+.6*np.sin(np.pi*i/239))*8),1,-1,cv.LINE_AA,4)
    m=cv.GaussianBlur(m,(0,0),.7)[...,None];return im*(1-m)+np.float32(col)*m
def inp(im,polys):
    mk=np.zeros(im.shape[:2],np.uint8)
    for q in polys:cv.fillPoly(mk,[np.int32(q)],255)
    f=cv.inpaint(im.clip(0,255).astype(np.uint8),mk,9,cv.INPAINT_TELEA).astype(np.float32);k=cv.GaussianBlur(mk,(0,0),2)[...,None]/255.;return im*(1-k)+cv.GaussianBlur(f,(0,0),6)*k
lid=[[(294,570),(342,568),(342,610),(296,610)],[(408,568),(476,564),(476,606),(408,606)]]
bl=inp(hc,lid)
# closed eye: the lid line stays, a second soft lower line closes the eye
bl=inp(hc,[[(272,546),(350,546),(350,612),(272,612)],[(398,536),(526,536),(526,606),(398,606)]])
bl=curve(bl,[(279,566),(312,592),(344,568)],7);bl=curve(bl,[(406,565),(446,594),(514,556)],7.5)
nt=inp(hc,[[(312,682),(450,682),(450,722),(312,722)]]);nt=curve(nt,[(334,706),(382,694),(432,703)],6.5)
def out(face,n):
    a=h[...,3:]/255;pm=np.dstack([face*a,a*255]).astype(np.float32);w=cv.warpAffine(cv.GaussianBlur(pm,(0,0),.45),np.float32([[SC,0,TX],[0,SC,TY]]),(W,H),flags=cv.INTER_LINEAR)
    A=w[...,3:]/255;ab=al[...,None]/255
    # contact shadow of the jaw on neck + hood
    sm=cv.GaussianBlur(cv.warpAffine(w[...,3],np.float32([[1,0,6],[0,1,16]]),(W,H)),(0,0),11)[...,None]/255*np.clip((Y-560)/60,0,1)[...,None];bd=rgb*(1-.42*sm)
    c=w[...,:3]+bd*ab*(1-A);aa=A+ab*(1-A);c=np.where(aa>1e-3,c/np.maximum(aa,1e-3),0)
    r=cv.resize(np.dstack([c*aa,aa*255]).astype(np.float32),(1152,1848),interpolation=cv.INTER_AREA);ra=r[...,3:]/255;r[...,:3]=np.where(ra>1e-3,r[...,:3]/np.maximum(ra,1e-3),0)
    cv.imwrite(f'scene/a/{n}.png',r.round().clip(0,255).astype(np.uint8));return r
R=[out(hc,'char'),out(nt,'char2'),out(bl,'blink')]
bg=np.float32((78,34,12));cp=lambda i:i[...,:3]*(i[...,3:]/255)+bg*(1-i[...,3:]/255)
cv.imwrite('check_faces.png',np.hstack([cp(i)[0:640,380:1040] for i in R]).clip(0,255).astype(np.uint8));cv.imwrite('check_whole.png',cp(R[0]).clip(0,255).astype(np.uint8))
