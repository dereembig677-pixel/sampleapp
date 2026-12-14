import cv2,numpy as np,json,sys
sys.argv=['x','/dev/null','0']; exec(open('comp3.py').read().split('def comp(')[0])
k=3;p=E[k]; out={}
f0=frame(p['fs']); g=cv2.cvtColor(f0,cv2.COLOR_BGR2GRAY)
# locate badge in first frame: brightest blob in middle band
roi=g[600:1100,200:1000]; m=(roi>np.percentile(roi,99.3)).astype(np.uint8)
ys,xs=np.nonzero(m); print('lum stats',np.percentile(roi,[50,90,99,99.7]))
x0,x1=np.percentile(xs,[1,99]).astype(int)+200; y0,y1=np.percentile(ys,[1,99]).astype(int)+600
print('bbox0',x0,y0,x1,y1)
T=g[y0-10:y1+10,x0-10:x1+10]; prev=(x0-10,y0-10)
for i in range(p['fs'],p['fe']):
    gi=cv2.cvtColor(frame(i),cv2.COLOR_BGR2GRAY)
    r=cv2.matchTemplate(gi,T,cv2.TM_CCOEFF_NORMED); _,mx,_,loc=cv2.minMaxLoc(r)
    out[i]=[int(loc[0]),int(loc[1]),T.shape[1],T.shape[0],round(float(mx),3)]
    T=gi[loc[1]:loc[1]+T.shape[0],loc[0]:loc[0]+T.shape[1]].copy()
json.dump(out,open('badge_track.json','w')); print(list(out.values())[::10])
