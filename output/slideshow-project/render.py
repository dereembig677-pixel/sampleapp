import cv2, numpy as np, subprocess
W,H,FPS=1920,1080,30; TOT=34.0
files=['1-brands.webp','2-massage-oil.webp','3-tibet-mask.webp','4-tampon.jpg','5-tampon-factory.jpg']
cuts=[0,6.4,12.8,19.2,25.6,TOT]; XF=1.0
slides=[]
for f in files:
    im=cv2.imread(f,cv2.IMREAD_COLOR).astype(np.float32)
    bg=cv2.resize(im,(W,int(W*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA)
    y0=(bg.shape[0]-H)//2; bg=bg[y0:y0+H]
    bg=cv2.GaussianBlur(bg,(0,0),40)*0.45
    slides.append((im,bg))
def ease(x): x=min(max(x,0),1); return 0.5-0.5*np.cos(np.pi*x)
def frame_of(i,t):
    im,bg=slides[i]; s0,s1=cuts[i]-XF/2,cuts[i+1]+XF/2
    p=(t-s0)/(s1-s0)
    fh=1000; sc=fh/im.shape[0]*(1.0+0.035*ease(p))   # slow gentle push-in
    M=np.float32([[sc,0,W/2-sc*im.shape[1]/2],[0,sc,H/2-sc*im.shape[0]/2]])
    fg=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    mask=cv2.warpAffine(np.ones(im.shape[:2],np.float32),M,(W,H),flags=cv2.INTER_LINEAR)
    sh=cv2.GaussianBlur(mask,(0,0),25)
    out=bg*(1-0.55*sh[...,None])
    return out*(1-mask[...,None])+fg*mask[...,None]
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-i','music.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',
  '-af','loudnorm=I=-22:TP=-3:LRA=7','-c:a','aac','-b:a','192k','-ar','48000','-t',str(TOT),'../slideshow-tibet-suranjan.mp4'],stdin=subprocess.PIPE)
for k in range(int(TOT*FPS)):
    t=(k+0.5)/FPS
    i=max(j for j in range(5) if t>=cuts[j]-XF/2 or j==0)
    fr=frame_of(i,t)
    if i>0 and t<cuts[i]+XF/2:
        a=ease((t-(cuts[i]-XF/2))/XF); fr=frame_of(i-1,t)*(1-a)+fr*a
    fr*=ease(t/0.8)*ease((TOT-t)/1.8)
    p.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
