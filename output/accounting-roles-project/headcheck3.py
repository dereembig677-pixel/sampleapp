import cv2, numpy as np, json, sys
sys.path.insert(0,'../accounting-roles-project'); from zoom import M
G=sys.argv[1]; heads=json.load(open('heads.json')); bad=[]
for k,(x0,y0,x1,y1) in heads.items():
    n=int(k); fg=cv2.imread(f'{G}/front/{n:04d}.png',cv2.IMREAD_UNCHANGED)
    if fg is None: continue
    m=(cv2.imread(f'mask_u/{n:04d}.png',0)>128).astype(np.uint8)*255; m=cv2.resize(m,(1080,1920))
    band=np.zeros_like(m); band[y0:y1+60,:]=m[y0:y1+60,:]
    band=cv2.warpAffine(band,M(n/30),(1080,1920))>128       # head/neck band after the zoom
    ov=int(((fg[...,3]>40)&band).sum())
    if ov>150: bad.append((round(n/30,2),ov))
print('frames with graphics over the head:',bad if bad else 'none')
