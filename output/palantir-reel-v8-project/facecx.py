import cv2,json,numpy as np
cas=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml'); prof=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_profileface.xml')
def det(im):
    g=cv2.cvtColor(cv2.resize(im,(960,540)),cv2.COLOR_BGR2GRAY)
    fs=list(cas.detectMultiScale(g,1.1,6,minSize=(45,45)))+list(prof.detectMultiScale(g,1.1,6,minSize=(45,45)))+[(960-x-w,y,w,h) for (x,y,w,h) in prof.detectMultiScale(cv2.flip(g,1),1.1,6,minSize=(45,45))]
    fs=[f for f in fs if f[1]<300 and 225<=f[0]+f[2]/2<=750]   # speakers' zone (x 450-1500 in source px); excludes the bust statue
    if not fs: return None
    x,y,w,h=max(fs,key=lambda f:f[2]*f[3]); return (x+w/2)*2
def run(path,frames):
    c=cv2.VideoCapture(path); fr=sorted(set(frames)); res={}; prev=None; cuts=set()
    for f in fr:
        if f!=(prev+1 if prev is not None else -1): c.set(1,f)
        ok,im=c.read(); prev=f
        if not ok: continue
        g=cv2.cvtColor(cv2.resize(im,(160,90)),cv2.COLOR_BGR2GRAY).astype(float)
        res[f]=[det(im) if f%3==0 else None, g]
    # shot segmentation over consecutive frames
    out={}; seg=[]; lastg=None; lastf=None
    def flush():
        v=[res[x][0] for x in seg if res[x][0] is not None]; cx=float(np.median(v)) if v else None
        for x in seg: out[x]=cx
    for f in fr:
        if f not in res: continue
        g=res[f][1]
        if lastg is not None and (f!=lastf+1 or np.mean(np.abs(g-lastg))>20): flush(); seg=[]
        seg.append(f); lastg=g; lastf=f
    flush(); return out
fr=json.load(open('frames.json'))
need=set(fr)|set(range(130,140))|set(range(722,766))
o=run('src30.mp4',need)
r=run('react.mp4',range(0,126)); r2=run('react2.mp4',range(0,72))
json.dump({'src':{str(k):v for k,v in o.items()},'react':{str(k):v for k,v in r.items()},'react2':{str(k):v for k,v in r2.items()}},open('facecx.json','w'))
miss=[k for k,v in o.items() if v is None]; print('src frames',len(o),'no face',len(miss), 'react', {k:r[k] for k in [0,30,60,90]})
