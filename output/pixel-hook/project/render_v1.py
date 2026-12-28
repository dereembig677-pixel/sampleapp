"""Pixel-square hook. Edit the settings, then: python3 render.py"""
import random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,DUR=1080,1920,60,5
CELL=60                      # square size, px
COLOR=(235,8,16); BG=(232,230,235)
STEP_IN,STEP_OUT=.055,.03    # delay between squares appearing / fading
POP,FADE=.05,.16             # time each square takes to appear / fade
HOLD=.12                     # pause between last appear and first fade
TEXT=[(0.0,2.5,'Stop','Scrolling'),(2.5,5.1,'Now watch','This')]
# start time, first cell (col,row), preferred direction, squares, seed
TRAILS=[(.05,(2,8),(1,-1),14,3),(.17,(15,7),(-1,-1),14,8),(.29,(3,21),(1,1),16,5),
        (2.55,(15,8),(-1,-1),14,12),(2.67,(2,7),(1,-1),14,21),(2.79,(14,21),(-1,1),16,9)]
FD='/usr/share/fonts/opentype/inter/'
def walk(start,d,n,seed):
    r=random.Random(seed)
    while True:
        p=start;out=[p]
        while len(out)<n:
            o=[(p[0]+x,p[1]+y) for x,y in((d[0],0),(d[0],0),(0,d[1]),(0,-d[1]),(-d[0],0))]
            # stay clear of the text band and inside the safe zone
            o=[q for q in o if q not in out and 1<=q[0]<=16 and (4<=q[1]<=10 or 20<=q[1]<=25)]
            if not o:break
            p=r.choice(o);out.append(p)
        if len(out)==n:return [(c,r.choice((1,1,.8,.6,.4))) for c in out]
sq=[];ev=[]
for t0,s,d,n,seed in TRAILS:
    f0=t0+n*STEP_IN+HOLD
    for i,(c,a) in enumerate(walk(s,d,n,seed)):
        sq.append((c,a,t0+i*STEP_IN,f0+i*STEP_OUT));ev+=[(t0+i*STEP_IN,.30*a+.1,1.),(f0+i*STEP_OUT,.16,.75)]
cl=lambda x:max(0.,min(1.,x))
ease=lambda x:1-(1-cl(x))**3
def squares(t):
    a=np.zeros((H,W),np.float32)
    for (x,y),o,i,f in sq:
        v=o*cl((t-i)/POP)*(1-cl((t-f)/FADE))
        if v>0:a[y*CELL:(y+1)*CELL,x*CELL:(x+1)*CELL]=np.maximum(a[y*CELL:(y+1)*CELL,x*CELL:(x+1)*CELL],v)
    return a
def fit(s,name,size,maxw):
    while ImageFont.truetype(FD+name,size).getlength(s)>maxw:size-=2
    return ImageFont.truetype(FD+name,size)
grad=np.linspace(0,1,W)[None,:,None]
G=(np.array([150,0,8])*(1-grad)+np.array([240,14,22])*grad)*np.ones((H,1,1))
def text(t):
    m=Image.new('L',(W,H));
    for a,b,k,w in TEXT:
        if not a<=t<b:continue
        out=1-cl((t-(b-.2))/.2) if b<DUR else 1
        for s,f,y,t0 in((k,fit(k,'Inter-MediumItalic.otf',76,800),830,a+.25),(w,fit(w,'Inter-ExtraBoldItalic.otf',300,860),1010,a+.55)):
            x0=(W-f.getlength(s))/2
            for i,c in enumerate(s):
                p=ease((t-t0-i*.045)/.35)
                if p<=0:continue
                L=Image.new('L',(W,H));ImageDraw.Draw(L).text((x0+f.getlength(s[:i]),y+(1-p)*50),c,font=f,fill=int(255*p*out),anchor='ls' if 0 else 'lm')
                m=Image.fromarray(np.maximum(np.asarray(m),np.asarray(L)))
    return np.asarray(m,np.float32)/255
# ---- sound
SR=48000;mix=np.zeros((SR*DUR,),np.float32)
def load(n):
    r=subprocess.run(['ffmpeg','-v','error','-i',n,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.float32)
def put(s,t,g,p=1.):
    s=np.interp(np.arange(0,len(s)-1,p),np.arange(len(s)),s)*g;i=int(max(t,0)*SR);s=s[:len(mix)-i];mix[i:i+len(s)]+=s
T,WH,TH=map(load,('tick.wav','whoosh.wav','thump.wav'))
for k,(t,g,p) in enumerate(ev):put(T,t,g,p*(1+.03*(k%5)))
for a,*_ in TEXT:put(WH,a+.40,.35);put(TH,a+.62,.8)
mix*=.8/abs(mix).max()
with wave.open('sfx.wav','wb') as w:w.setparams((1,2,SR,0,'NONE',''));w.writeframes((mix*32767).astype('<i2').tobytes())
# ---- picture
def enc(fmt,*o):return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt',fmt,'-s',f'{W}x{H}','-r',str(FPS),'-i','-',*o],stdin=subprocess.PIPE)
A=enc('rgb24','-i','sfx.wav','-vf','setsar=1','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','../pixel-hook.mp4')
B=enc('rgba','-vf','setsar=1','-c:v','prores_ks','-profile:v','4444','-pix_fmt','yuva444p10le','../pixel-squares-overlay.mov')
for n in range(FPS*DUR):
    t=n/FPS;a=squares(t);m=text(t)[...,None]
    im=np.full((H,W,3),BG,np.float32);im=im*(1-a[...,None])+np.array(COLOR)*a[...,None];im=im*(1-m)+G*m
    A.stdin.write(im.round().astype('u1').tobytes())
    o=np.empty((H,W,4),'u1');o[...,:3]=COLOR;o[...,3]=(a*255).round();B.stdin.write(o.tobytes())
for p in(A,B):p.stdin.close();assert p.wait()==0
