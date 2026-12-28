"""Pixel-square hook. Edit the settings, then: python3 render.py"""
import random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H,FPS,DUR=1080,1920,60,5
CELL=60                      # square size, px
BG=(232,230,235)
# colour follows the edit's palette: one (dark, bright) pair per hook
PALETTE=[((150,0,8),(235,8,16)),((10,50,130),(41,118,227))]
TRAVEL=.42                   # time the head takes from A to B
POP,LIFE=.035,.36            # soft appear; then straight into fading pale -> gone
TEXT=[(0.0,2.5,'Stop','Scrolling'),(2.5,5.1,'Now watch','This')]
# start time, A (col,row), B (col,row), seed, palette index
TRAILS=[(.03,(1,10),(8,4),3,0),(.13,(16,10),(10,4),8,0),(.25,(1,21),(12,24),5,0),(.62,(16,20),(6,25),6,0),(.80,(4,4),(15,8),7,0),
        (2.50,(16,9),(8,4),12,1),(2.60,(1,5),(9,10),21,1),(2.72,(16,21),(4,24),9,1),(3.09,(1,20),(11,25),14,1),(3.27,(14,4),(3,8),15,1)]
FD='/usr/share/fonts/opentype/inter/'
def walk(A,B,seed):
    """Stepped path A->B, plus a few paler neighbours so the head has some body."""
    r=random.Random(seed);x,y=A;p=[A]
    while (x,y)!=B:
        dx,dy=B[0]-x,B[1]-y
        if r.random()<abs(dx)/(abs(dx)+abs(dy)):x+=1 if dx>0 else -1
        else:y+=1 if dy>0 else -1
        p.append((x,y))
    out=[];n=len(p)-1
    for i,c in enumerate(p):
        k=1-(1-i/n)**(1/1.5)                     # quick launch, soft landing
        out.append((c,1.,k))
        if r.random()<.55:
            q=(c[0]+r.choice((-1,1)),c[1]) if r.random()<.5 else (c[0],c[1]+r.choice((-1,1)))
            if q not in p and 1<=q[0]<=16 and (4<=q[1]<=10 or 20<=q[1]<=25):out.append((q,r.choice((.35,.55,.75)),k+.03))
    return out
sq=[];ev=[]
for t0,A,B,seed,pi in TRAILS:
    for j,(c,o,k) in enumerate(walk(A,B,seed)):
        sq.append((c,o,t0+k*TRAVEL,pi))
        if o==1 and j%2==0:ev.append((t0+k*TRAVEL,.30*(1-.6*k),1+.25*k))
cl=lambda x:max(0.,min(1.,x))
ease=lambda x:1-(1-cl(x))**3
smooth=lambda x:cl(x)**2*(3-2*cl(x))
def squares(t):
    a=np.zeros((H,W),np.float32)
    for (x,y),o,i,_ in sq:
        v=o*smooth((t-i)/POP)*(1-cl((t-i-POP)/LIFE))**1.7
        if v>.004:
            z=a[y*CELL:(y+1)*CELL,x*CELL:(x+1)*CELL];np.maximum(z,v,out=z)
    return a
def fit(s,name,size,maxw):
    while ImageFont.truetype(FD+name,size).getlength(s)>maxw:size-=2
    return ImageFont.truetype(FD+name,size)
grad=np.linspace(0,1,W)[None,:,None]
GR=[(np.array(d)*(1-grad)+np.array(c)*grad)*np.ones((H,1,1)) for d,c in PALETTE]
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
for t,g,p in ev:put(T,t,g,p)
for a,*_ in TEXT:put(WH,a+.40,.35);put(TH,a+.62,.8)
mix*=.8/abs(mix).max()
with wave.open('sfx.wav','wb') as w:w.setparams((1,2,SR,0,'NONE',''));w.writeframes((mix*32767).astype('<i2').tobytes())
# ---- picture
def enc(fmt,*o):return subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt',fmt,'-s',f'{W}x{H}','-r',str(FPS),'-i','-',*o],stdin=subprocess.PIPE)
A=enc('rgb24','-i','sfx.wav','-vf','setsar=1','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','../pixel-hook-v2.mp4')
B=enc('rgba','-vf','setsar=1','-c:v','prores_ks','-profile:v','4444','-pix_fmt','yuva444p10le','../pixel-squares-overlay-v2-white.mov')
def frame(n):
    t=n/FPS;a=squares(t);m=text(t)[...,None];h=int(t>=TEXT[1][0]-.02)
    im=np.full((H,W,3),BG,np.float32);im=im*(1-a[...,None])+np.array(PALETTE[h][1])*a[...,None];im=im*(1-m)+GR[h]*m
    o=np.full((H,W,4),255,'u1');o[...,3]=(a*255).round()      # white overlay: tint it to any palette
    return im.round().astype('u1').tobytes(),o.tobytes()
from multiprocessing import Pool
with Pool(4) as pool:
    for x,y in pool.imap(frame,range(FPS*DUR),chunksize=4):A.stdin.write(x);B.stdin.write(y)
for p in(A,B):p.stdin.close();assert p.wait()==0
