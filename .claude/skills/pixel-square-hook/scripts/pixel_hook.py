#!/usr/bin/env python3
"""Pixel-square comet trails -> transparent ProRes 4444 overlay + synced tick track (WAV)."""
import argparse, random, subprocess, wave, os
import numpy as np
P=argparse.ArgumentParser(description=__doc__)
P.add_argument('--out',required=True,help='overlay .mov; ticks go next to it as .wav')
P.add_argument('--color',default='#FFFFFF',help="hex from the edit's palette (white = tint later)")
P.add_argument('--size',default='1080x1920'); P.add_argument('--fps',type=int,default=60)
P.add_argument('--dur',type=float,default=2.0); P.add_argument('--start',type=float,default=.03)
P.add_argument('--trails',type=int,default=5); P.add_argument('--gap',type=float,default=.16,help='delay between trails')
P.add_argument('--cell',type=int,default=60)
P.add_argument('--travel',type=float,default=.42); P.add_argument('--pop',type=float,default=.035); P.add_argument('--fade',type=float,default=.36)
P.add_argument('--avoid',action='append',default=[],help='x0,y0,x1,y1 px kept clear (face, text); repeatable')
P.add_argument('--safe',default='60,240,1020,1560',help='x0,y0,x1,y1 px the squares stay inside')
P.add_argument('--seed',type=int,default=1); P.add_argument('--tick',help='tick sound file; omit for no WAV')
a=P.parse_args()
W,H=map(int,a.size.split('x')); C=a.cell; R=random.Random(a.seed)
if W%C or H%C: P.error('--cell must divide width and height')
box=lambda s:tuple(map(float,s.split(',')))
S=box(a.safe); AV=[box(v) for v in a.avoid]
def ok(c):
    x,y=c[0]*C,c[1]*C
    return S[0]<=x and S[1]<=y and x+C<=S[2] and y+C<=S[3] and not any(x<v[2] and x+C>v[0] and y<v[3] and y+C>v[1] for v in AV)
cells=[(x,y) for x in range(W//C) for y in range(H//C) if ok((x,y))]
def path():
    for need in range(12,4,-1):
        for _ in range(3000):
            A,B=R.sample(cells,2)
            if not need<=abs(A[0]-B[0])+abs(A[1]-B[1])<=20: continue
            (x,y),p=A,[A]
            while (x,y)!=B:
                dx,dy=B[0]-x,B[1]-y
                if R.random()<abs(dx)/(abs(dx)+abs(dy)): x+=(dx>0)-(dx<0)
                else: y+=(dy>0)-(dy<0)
                p.append((x,y))
            if all(map(ok,p)): return p
    raise SystemExit('No room for a trail: shrink --avoid or widen --safe')
sq=[];ev=[];used=set()
for n in range(a.trails):
    p=min((path() for _ in range(12)),key=lambda q:len(used&set(q)))   # spread trails out
    used|=set(p);t0=a.start+n*a.gap;L=len(p)-1
    for i,c in enumerate(p):
        k=1-(1-i/L)**(1/1.5)                      # quick launch, soft landing
        t=t0+k*a.travel;sq.append((c,1.,t))
        if i%2==0: ev.append((t,.3*(1-.6*k),1+.25*k))
        if R.random()<.55:
            q=(c[0]+R.choice((-1,1)),c[1]) if R.random()<.5 else (c[0],c[1]+R.choice((-1,1)))
            if q not in p and ok(q): sq.append((q,R.choice((.35,.55,.75)),t+.03*a.travel))
end=max(t for *_,t in sq)+a.pop+a.fade
if end>a.dur: print(f'warning: last trail ends at {end:.2f}s, after --dur {a.dur}')
cl=lambda x:max(0.,min(1.,x))
def frame(t):
    g=np.zeros((H//C,W//C))
    for (x,y),o,i in sq:
        u=cl((t-i)/a.pop); g[y,x]=max(g[y,x],o*u*u*(3-2*u)*(1-cl((t-i-a.pop)/a.fade))**1.7)
    return (g*255).round().astype('u1').repeat(C,0).repeat(C,1)
rgb=[int(a.color.lstrip('#')[i:i+2],16) for i in (0,2,4)]
f=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(a.fps),'-i','-','-vf','setsar=1','-c:v','prores_ks','-profile:v','4444','-pix_fmt','yuva444p10le',a.out],stdin=subprocess.PIPE)
o=np.empty((H,W,4),'u1');o[...,:3]=rgb
for n in range(round(a.dur*a.fps)): o[...,3]=frame(n/a.fps);f.stdin.write(o.tobytes())
f.stdin.close()
if f.wait(): raise SystemExit('ffmpeg failed')
print(f'{a.out}: {len(sq)} squares, {a.trails} trails, last fades at {end:.2f}s')
if a.tick:
    SR=48000;m=np.zeros(int(SR*a.dur))
    s=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',a.tick,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4')
    for t,g,p in ev:
        z=np.interp(np.arange(0,len(s)-1,p),np.arange(len(s)),s)*g;i=int(t*SR)
        if i<len(m): z=z[:len(m)-i];m[i:i+len(z)]+=z
    m*=.5/max(abs(m).max(),1e-9);w=os.path.splitext(a.out)[0]+'.wav'
    with wave.open(w,'wb') as h: h.setparams((1,2,SR,0,'NONE',''));h.writeframes((m*32767).astype('<i2').tobytes())
    print(w)
