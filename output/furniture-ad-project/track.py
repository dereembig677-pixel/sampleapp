import cv2, numpy as np, json
cap=cv2.VideoCapture('src/inter.mp4')
frames=[]
while True:
    ok,f=cap.read()
    if not ok: break
    frames.append(cv2.cvtColor(cv2.resize(f,(648,1152)),cv2.COLOR_BGR2GRAY))
print(len(frames))
def track(f0,f1,pt):
    # pt in intermediate coords; work at half res
    p=np.array(pt,np.float32)/2
    m=np.zeros_like(frames[f0]); cv2.circle(m,(int(p[0]),int(p[1])),45,255,-1)
    feats=cv2.goodFeaturesToTrack(frames[f0],60,0.01,5,mask=m)
    res={f0:list(pt)}; cur=p.copy(); pts=feats
    for f in range(f0+1,f1):
        nxt,st,err=cv2.calcOpticalFlowPyrLK(frames[f-1],frames[f],pts,None,winSize=(31,31),maxLevel=3)
        good=st.ravel()==1
        d=np.median((nxt[good]-pts[good]).reshape(-1,2),axis=0)
        cur=cur+d; res[f]=[float(cur[0]*2),float(cur[1]*2)]
        pts=nxt[good].reshape(-1,1,2)
        if len(pts)<15:
            m=np.zeros_like(frames[f]); cv2.circle(m,(int(cur[0]),int(cur[1])),45,255,-1)
            pts=cv2.goodFeaturesToTrack(frames[f],60,0.01,5,mask=m)
    # smooth
    ks=sorted(res); a=np.array([res[k] for k in ks])
    k=9; pad=np.pad(a,((k,k),(0,0)),mode='edge'); ker=np.ones(2*k+1)/(2*k+1)
    sm=np.stack([np.convolve(pad[:,i],ker,'valid') for i in range(2)],1)
    return {int(kk):sm[i].tolist() for i,kk in enumerate(ks)}
out={'sofa2':track(105,291,(360,846)),'sofa3':track(291,605,(144,1584))}
json.dump(out,open('track.json','w'))
for n,d in out.items():
    ks=sorted(d); print(n,d[ks[0]],d[ks[len(ks)//2]],d[ks[-1]])
