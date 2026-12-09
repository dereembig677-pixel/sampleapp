import numpy as np, cv2
def smooth(x,lo,hi): t=np.clip((x-lo)/(hi-lo),0,1); return t*t*(3-2*t)
_vig=None
def grade(bgr, face=None):
    global _vig
    h,w=bgr.shape[:2]
    f=bgr.astype(np.float32)/255.0
    lin=f**2.2
    # --- lighting fix ---
    # white balance: warm slightly (wall/coat read cool)
    lin*=np.array([0.93,1.0,1.06],np.float32)  # B,G,R
    # exposure lift +0.2 stop
    lin*=1.04
    # face relight: soft radial key on the face (+0.35 stop) and slight warm
    if face is not None:
        fx,fy,fw=face
        yy,xx=np.ogrid[:h,:w]
        r=np.sqrt(((xx-fx)/(fw*1.1))**2+((yy-fy-fw*0.1)/(fw*1.35))**2)
        m=(1-smooth(r,0.35,1.25)).astype(np.float32)[...,None]
        lin*=1+m*np.array([0.22,0.28,0.32],np.float32)
    # highlight shoulder (protect white coat & marble), log-ish tonemap
    lin=lin/(1+lin*0.18)*1.18
    f=np.clip(lin,0,1)**(1/2.2)
    # --- grade ---
    # S-curve contrast
    f=np.clip(f,0,1); f=f+0.16*(f-0.5)*(1-np.abs(2*f-1))*2*0.6
    lum=(0.114*f[...,0]+0.587*f[...,1]+0.299*f[...,2])[...,None]
    # split tone: shadows slightly cool-teal, highlights warm cream
    sh=(1-smooth(lum,0.05,0.5)); hi=smooth(lum,0.5,1.0)
    f=f+sh*np.array([0.018,0.006,-0.012],np.float32)+hi*np.array([-0.025,0.0,0.015],np.float32)
    # saturation: boost reds (cake, lips), protect skin tones slightly
    hsv=cv2.cvtColor(np.clip(f,0,1),cv2.COLOR_BGR2HSV)  # H 0-360
    H=hsv[...,0]; S=hsv[...,1]
    red=np.clip(1-np.minimum(np.abs(H-355),np.abs(H+5))/18,0,1)*smooth(S,0.35,0.6)
    S=S*(1.10+0.20*red)
    hsv[...,1]=np.clip(S,0,1)
    f=cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR)
    # black point lift a touch (soft/premium), vignette
    f=0.012+f*0.985
    if _vig is None or _vig.shape[:2]!=(h,w):
        yy,xx=np.ogrid[:h,:w]
        r=np.sqrt(((xx-w/2)/(w*0.75))**2+((yy-h*0.45)/(h*0.72))**2)
        _vig=(1-0.22*smooth(r,0.55,1.15)).astype(np.float32)[...,None]
    f=f*_vig
    return np.clip(f*255+0.5,0,255).astype(np.uint8)
