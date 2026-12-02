# v2: camera moves over details + Mixkit "Infinity" (Arulo), cuts on 16-beat phrase boundaries
import cv2, numpy as np, subprocess, sys
W,H,FPS=1920,1080,30
PH=0.5356807*16            # one musical phrase (16 beats @ ~112 bpm)
OFF=0.044                  # first downbeat in the track
TOT=45.6
cuts=[0,PH,2*PH,3*PH,4*PH,TOT]; XF=1.0
files=['1-brands.webp','2-massage-oil.webp','3-tibet-mask.webp','4-tampon.jpg','5-tampon-factory.jpg']
# keyframes: (fraction of slide, cx, cy, zoom) in image pixels (1536x1024); zoom 1 = whole image fits height
K=[
 [(0,768,512,1.0),(.15,768,512,1.03),(.40,768,200,1.6),(.58,768,205,1.66),(.80,760,600,1.3),(1,760,600,1.36)],
 [(0,768,512,1.0),(.15,768,512,1.03),(.40,560,790,1.52),(.58,560,790,1.56),(.80,1200,640,1.32),(1,1200,640,1.36)],
 [(0,768,512,1.0),(.15,768,512,1.03),(.40,700,373,1.26),(.58,700,373,1.3),(.80,1150,620,1.45),(1,1150,620,1.52)],
 [(0,768,512,1.0),(.15,768,512,1.03),(.40,587,695,1.52),(.58,587,700,1.56),(.80,1300,689,1.44),(1,1300,689,1.47)],
 [(0,768,512,1.0),(1,768,512,1.08)],
]
def eio(x): x=min(max(x,0),1); return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2
def ease(x): x=min(max(x,0),1); return 0.5-0.5*np.cos(np.pi*x)
slides=[]
for f in files:
    im=cv2.imread(f,cv2.IMREAD_COLOR).astype(np.float32)
    bg=cv2.resize(im,(W,int(W*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA)
    y0=(bg.shape[0]-H)//2; bg=cv2.GaussianBlur(bg[y0:y0+H],(0,0),40)*0.45
    slides.append((im,bg))
def cam(i,p):
    k=K[i]
    for a,b in zip(k,k[1:]):
        if p<=b[0]:
            u=eio((p-a[0])/(b[0]-a[0]))
            # interpolate zoom in log space so speed feels even
            z=np.exp(np.log(a[3])+(np.log(b[3])-np.log(a[3]))*u)
            return a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u, z
    return k[-1][1:]
def frame_of(i,t):
    im,bg=slides[i]; ih,iw=im.shape[:2]
    s0,s1=cuts[i]-(XF/2 if i else 0),cuts[i+1]+(XF/2 if i<4 else 0)
    cx,cy,z=cam(i,(t-s0)/(s1-s0)); sc=H/ih*z
    hw,hh=W/2/sc,H/2/sc
    cx=iw/2 if 2*hw>=iw else min(max(cx,hw),iw-hw); cy=min(max(cy,hh),ih-hh)
    M=np.float32([[sc,0,W/2-sc*cx],[0,sc,H/2-sc*cy]])
    fg=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_CONSTANT)
    mask=cv2.warpAffine(np.ones((ih,iw),np.float32),M,(W,H),flags=cv2.INTER_LINEAR)
    if mask.min()>0.999: return fg
    sh=cv2.GaussianBlur(mask,(0,0),25)
    return bg*(1-0.55*sh[...,None])*(1-mask[...,None])+fg*mask[...,None]
out=sys.argv[1] if len(sys.argv)>1 else '../slideshow-tibet-suranjan-v2.mp4'
if out=='preview':
    import itertools
    for i,fr in itertools.product(range(4),(.5,.95)):
        s0,s1=cuts[i]-(XF/2 if i else 0),cuts[i+1]+XF/2
        cv2.imwrite(f'/tmp/claude-0/-home-user-sampleapp/de56db79-7f88-5a8e-bc55-0dc616c54c6b/scratchpad/pv{i}{int(fr*100)}.jpg',cv2.resize(np.clip(frame_of(i,s0+fr*(s1-s0)),0,255).astype(np.uint8),(640,360)))
    sys.exit()
af=f'atrim=start={OFF},asetpts=PTS-STARTPTS,afade=t=in:d=0.6,afade=t=out:st={TOT-3.5}:d=3.5,loudnorm=I=-22:TP=-3:LRA=7'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
  '-i','music-mixkit-infinity.mp3','-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','18','-pix_fmt','yuv420p',
  '-movflags','+faststart','-af',af,'-c:a','aac','-b:a','192k','-ar','48000','-t',str(TOT),out],stdin=subprocess.PIPE)
for k in range(int(TOT*FPS)):
    t=(k+0.5)/FPS
    i=max(j for j in range(5) if j==0 or t>=cuts[j]-XF/2)
    fr=frame_of(i,t)
    if i>0 and t<cuts[i]+XF/2:
        a=ease((t-(cuts[i]-XF/2))/XF); fr=frame_of(i-1,t)*(1-a)+fr*a
    fr=fr*(ease(t/0.8)*ease((TOT-t)/2.0))
    p.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
