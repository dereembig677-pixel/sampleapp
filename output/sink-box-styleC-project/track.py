# track.py SRC1080 OUT.json  -> per-frame similarity transforms (anchor-frame px -> frame px) for tracked segments
# Background features via LK optical flow + RANSAC (the subject is rejected as outliers; optional matte excludes it).
import sys, json, cv2, numpy as np, os
SEGS={'s1':(99,215,101),'s2':(266,424,296),'s3':(425,578,440),'s4':(579,716,650)}   # (first,last,anchor)
if os.environ.get('SEGS'): SEGS=json.loads(os.environ['SEGS'])
ROI=json.loads(os.environ.get('ROI','{}'))   # seg -> [y0,y1] fraction of height used for features
MD=os.environ.get('MATTE','')
cap=cv2.VideoCapture(sys.argv[1]); frames={}
need=set(i for a,b,_ in SEGS.values() for i in range(a,b+1)); n=0
while True:
    ok,f=cap.read()
    if not ok: break
    if n in need: frames[n]=cv2.cvtColor(cv2.resize(f,(540,960)),cv2.COLOR_BGR2GRAY)
    n+=1
def mask(i,k):
    p=f'{MD}/{i:04d}.png'
    m=np.full((960,540),255,np.uint8)
    if k in ROI: y0,y1=ROI[k]; m[:int(y0*960)]=0; m[int(y1*960):]=0
    if MD and os.path.exists(p):
        a=cv2.resize(cv2.imread(p,0),(540,960)); m[cv2.dilate(a,np.ones((25,25)))>40]=0
    return m
out={}
for k,(a,b,anc) in SEGS.items():
    T={anc:np.eye(3)}
    for direction in (1,-1):
        cur=anc
        while a<=cur+direction<=b:
            nx=cur+direction; g0,g1=frames[cur],frames[nx]
            p0=cv2.goodFeaturesToTrack(g0,600,0.01,8,mask=mask(cur,k))
            p1,st,_=cv2.calcOpticalFlowPyrLK(g0,g1,p0,None,winSize=(21,21),maxLevel=3)
            ok=st[:,0]==1; M,inl=cv2.estimateAffinePartial2D(p0[ok],p1[ok],method=cv2.RANSAC,ransacReprojThreshold=2.0)
            M3=np.vstack([M,[0,0,1]]); T[nx]=M3@T[cur]; cur=nx
    S=np.diag([2,2,1]); Si=np.diag([.5,.5,1])
    out[k]={'anchor':anc,'T':{i:(S@T[i]@Si)[:2].round(5).tolist() for i in sorted(T)}}
    tr=[(i,T[i][0,2]*2,T[i][1,2]*2,np.hypot(T[i][0,0],T[i][1,0])) for i in sorted(T)]
    print(k,'frames',len(tr),'dx range %.0f..%.0f dy %.0f..%.0f scale %.3f..%.3f'%(min(t[1] for t in tr),max(t[1] for t in tr),min(t[2] for t in tr),max(t[2] for t in tr),min(t[3] for t in tr),max(t[3] for t in tr)))
json.dump(out,open(sys.argv[2],'w'))
