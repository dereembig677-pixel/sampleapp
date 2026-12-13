import json, numpy as np
FPS=30; N=461; CUT=6.5; FL=10.45; ZB=3.5
tr=np.array(json.load(open("track_src.json")))
def smooth(a,cut_idx,w=9):
    out=a.copy()
    for s,e in [(0,cut_idx),(cut_idx,len(a))]:
        seg=a[s:e]; k=np.ones(w)/w
        p=np.pad(seg,(w//2,w//2),mode='edge'); out[s:e]=np.convolve(p,k,'valid')
    return out
ci=int(round(CUT*FPS))
hx=smooth(tr[:,0],ci,15); hy=smooth(tr[:,1],ci,15)
def eo(p): p=min(max(p,0),1); return 1-(1-p)**3
def lin(a,s,e):
    x=np.arange(s,e); c=np.polyfit(x,a[s:e],1); r=a.copy(); r[s:e]=np.polyval(c,x); return r
hxB2=lin(hx,int(ZB*FPS),ci); hxB4=lin(hx,int(FL*FPS),N); hyB2=lin(hy,int(ZB*FPS),ci); hyB4=lin(hy,int(FL*FPS),N); hxB3=lin(hx,ci,int(FL*FPS))
cams=[]
for i in range(N):
    t=i/FPS
    if t<ZB: z=1.0+0.06*t/ZB; cx=.5; cy=.5
    elif t<CUT:
        p=(t-ZB)/(CUT-ZB); z=1.5+0.08*p; cx=hxB2[i]; cy=hyB2[i]+0.08/z
    elif t<FL:
        p=(t-CUT)/(FL-CUT); z=1.06+0.08*p; cx=.5+(hxB3[i]-.5)*0.5; cy=.5
    else:
        p=(t-FL)/(15.4-FL); z=1.2+0.08*p; cx=hxB4[i]; cy=hyB4[i]+(0.5-0.28)/z
    h=0.5/z; cx=min(max(cx,h),1-h); cy=min(max(cy,h),1-h)
    ox=(hx[i]-cx)*z+.5; oy=(hy[i]-cy)*z+.5
    cams.append(dict(z=z,cx=cx,cy=cy,hx=ox*1080,hy=oy*1920,hs=z))
json.dump(cams,open("cam.json","w"))
for i in range(0,N,30): c=cams[i]; print(i/30, {k:round(v,3) for k,v in c.items()})
