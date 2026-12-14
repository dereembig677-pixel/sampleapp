import cv2, numpy as np, json, subprocess, sys, os
FPS=30; W,H=1080,1920
E=json.load(open('edl.json')); F0=E[0]['fs']; F1=E[-1]['fe']
out_path=sys.argv[1]; only=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
x=np.arange(256)/255.0
s_curve=np.clip(x+0.10*np.sin((x-0.5)*np.pi)*0.9,0,1)**1.12
LUT8=(np.stack([np.clip(s_curve*0.96,0,1)]*3,-1)*255).astype(np.uint8).reshape(256,1,3)
yy,xx=np.mgrid[0:H,0:W]
r=np.sqrt(((xx-W/2)/(W*0.62))**2+((yy-H*0.47)/(H*0.62))**2)
VIG=(1-0.30*np.clip(r-0.35,0,1)**1.4)[...,None].astype(np.float32)
counts={k:len(os.listdir(f'frames3/p{k:02d}')) for k in range(len(E))}
def frame(i):
    k=next(k for k,p in enumerate(E) if p['fs']<=i<p['fe']); p=E[k]; n=p['fe']-p['fs']; j=i-p['fs']
    img=cv2.imread(f'frames3/p{k:02d}/{min(j,counts[k]-1)+1:04d}.jpg')
    z=p['z0']+(p['z1']-p['z0'])*j/max(1,n-1)
    if abs(z-1)>1e-3 or p['cx']!=.5 or p['cy']!=.5:
        h=0.5/z; cx=min(max(p['cx'],h),1-h); cy=min(max(p['cy'],h),1-h)
        M=np.float32([[z,0,W/2-cx*W*z],[0,z,H/2-cy*H*z]])
        img=cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    return img
def comp(i):
    img=cv2.LUT(frame(i),LUT8).astype(np.float32)*VIG
    G=cv2.imread(f'layers3/glass_{i:04d}.png',cv2.IMREAD_UNCHANGED)
    if G is not None and G[...,3].max()>0:
        ga=G[...,3:4].astype(np.float32)/255.0; img=img*(1-ga)+cv2.GaussianBlur(img,(0,0),16)*1.04*ga
    L=cv2.imread(f'layers3/front_{i:04d}.png',cv2.IMREAD_UNCHANGED)
    if L is not None:
        a=L[...,3:4].astype(np.float32)/255.0; img=img*(1-a)+L[...,:3].astype(np.float32)*a
    return np.clip(img,0,255).astype(np.uint8)
if only:
    for i in only: cv2.imwrite(f'{out_path}_{i:04d}.jpg',comp(i),[cv2.IMWRITE_JPEG_QUALITY,90])
else:
    a,b=[int(v) for v in os.environ.get('RANGE',f'{F0},{F1}').split(',')]
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',out_path],stdin=subprocess.PIPE)
    for i in range(a,b): ff.stdin.write(comp(i).tobytes())
    ff.stdin.close(); ff.wait()
