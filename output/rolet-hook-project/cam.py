import json, numpy as np
FPS=30; N=253; W,H=1080,1920
tr=json.load(open('track.json'))
def fill(key,idx):
    v=[None if tr[i][key] is None else tr[i][key][idx] for i in range(N)]
    xs=[i for i in range(N) if v[i] is not None and not 79<=i<=86]
    return np.interp(range(N),xs,[v[i] for i in xs])
def gsm(a,s,lo,hi):
    a=a.copy(); seg=a[lo:hi]; k=np.exp(-0.5*(np.arange(-3*s,3*s+1)/s)**2); k/=k.sum()
    p=np.pad(seg,3*s,mode='edge'); a[lo:hi]=np.convolve(p,k,'valid'); return a
fx,fy=fill('face',0),fill('face',1)
cx0,cy0,cw,ch=[fill('cake',j) for j in range(4)]
for arr in (fx,fy,cx0,cy0,cw,ch):
    arr[:]=gsm(arr,4,0,81); arr[:]=gsm(arr,4,85,N)
def eo(t): return 1-(1-np.clip(t,0,1))**4   # expo-ish out
def eio(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def zoom(t):
    if t<2.0: return 1.0+0.06*eio(t/1.9)
    if t<2.62: return 1.06+0.10*eo((t-2.04)/0.22)
    if t<2.80: return 1.16+0.25*((t-2.62)/0.18)**2
    if t<6.48: return 1.20-0.16*eo((t-2.80)/0.7)+0.03*eio((t-3.5)/2.9)
    if t<7.25: return 1.07+0.07*eo((t-6.48)/0.18)
    return 1.14-0.06*eo((t-7.25)/0.45)+0.02*eio((t-7.7)/0.8)
out=[]
for i in range(N):
    t=i/FPS; s=zoom(t)
    tx=0.55*fx[i]+0.45*W/2; ty=0.5*fy[i]+0.5*(cy0[i]+ch[i]/2)
    vw,vh=W/s,H/s
    tx=np.clip(tx,vw/2,W-vw/2); ty=np.clip(ty,vh/2,H-vh/2)
    def P(x,y): return [(x-tx)*s+W/2,(y-ty)*s+H/2]
    cake=P(cx0[i],cy0[i])+P(cx0[i]+cw[i],cy0[i]+ch[i])
    out.append({"s":float(s),"tx":float(tx),"ty":float(ty),"cake":[float(v) for v in cake],"face":[float(fx[i]),float(fy[i])]})
json.dump(out,open('cam.json','w'))
for i in range(0,N,20): print(i,round(out[i]['s'],3),[round(v) for v in out[i]['cake']])
