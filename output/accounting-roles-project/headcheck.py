# QC: flag sampled frames where any foreground graphic (front layer) touches the speaker's head/neck.
import cv2, numpy as np, json, sys
G=sys.argv[1]; heads=json.load(open('heads.json')); bad=[]
for k,(x0,y0,x1,y1) in heads.items():
    n=int(k); fg=cv2.imread(f'{G}/front/{n:04d}.png',cv2.IMREAD_UNCHANGED)
    if fg is None: continue
    m=cv2.resize(cv2.imread(f'mask_u/{n:04d}.png',0),(1080,1920))>128
    head=np.zeros_like(m); head[y0:y1+60, :]=m[y0:y1+60, :]          # person pixels in the head/neck band only
    a=fg[...,3]>40; ov=int((a&head).sum())
    if ov>150: bad.append((round(n/30,2),ov))
print('frames with graphics over the head:',bad if bad else 'none')
