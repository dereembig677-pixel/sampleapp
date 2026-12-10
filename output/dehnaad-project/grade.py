import cv2, numpy as np
H,W=1920,1080
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
_v=((xx-560)/W*1.15)**2+((yy-820)/H*1.05)**2
VIG=np.clip(1-1.25*_v,0.42,1)[...,None]
def grade(bgr):
    hsv=cv2.cvtColor(bgr,cv2.COLOR_BGR2HSV).astype(np.float32)
    h,s,v=hsv[...,0],hsv[...,1],hsv[...,2]
    # purple wall (OpenCV hue ~125-150) -> brand-navy blue (~112), less saturated, darker
    w=np.clip(1-np.abs(h-136)/18,0,1)*np.clip((s-70)/60,0,1)
    w=cv2.GaussianBlur(w,(0,0),3)
    hsv[...,0]=h+(111-h)*w
    hsv[...,1]=s*(1-0.22*w)
    hsv[...,2]=v*(1-0.46*w)
    out=cv2.cvtColor(np.clip(hsv,0,255).astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32)/255
    # contrast curve: deeper blacks with soft toe, gentle highlight roll-off
    out=np.clip((out-0.035)/0.965,0,1); out=out**1.08
    out=out*(1-0.10*out)+0.06*out*out
    # warm skin/highlights slightly, cool shadows toward navy
    lum=out.mean(2,keepdims=True)
    out=out+(np.array([-0.018,0.0,0.022])*lum)+(np.array([0.020,0.006,-0.004])*(1-lum)*0.4)
    out=out*VIG
    # bloom on highlights
    hi=np.clip(out-0.62,0,1); bl=cv2.GaussianBlur(hi,(0,0),22)
    out=1-(1-out)*(1-bl*0.55)
    return np.clip(out*255,0,255).astype(np.uint8)
if __name__=='__main__':
    import sys
    f=cv2.imread(sys.argv[1]); g=grade(f)
    cv2.imwrite(sys.argv[2],cv2.resize(np.hstack([f,g]),(1080,960)))
