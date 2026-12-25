import cv2,numpy as np,glob,os,sys
os.makedirs('R/out',exist_ok=True)
raw={}
for p in sorted(glob.glob('R/raw/*.png')): raw.setdefault(int(float(os.path.basename(p)[:-4])+.5),[]).append(p)
rd=lambda p:cv2.imread(p).astype(np.float32)
rng=np.random.default_rng(5);H,W=1920,1080
red=rd('R/s2/098.000.png') if os.path.exists('R/s2/098.000.png') else rd(glob.glob('R/s2/*.png')[0])
def neg(im,amp=26):
    g=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
    v=255-g;v=(v-128)*1.0+118;n=rng.normal(0,1,(H//2,W//2)).astype(np.float32);n=cv2.resize(n,(W,H),interpolation=cv2.INTER_LINEAR)
    return np.repeat(np.clip(v+n*amp,0,255)[...,None],3,2)
prev=None
for f in range(1,244):
    if f in (158,159): im=neg(rd(f'R/s3/{f:03d}.000.png'))
    elif 163<=f<=166:
        n=neg(rd(f'R/s3/{f:03d}.000.png'),20);sh=int(140*1.5);can=red.copy();lay=np.zeros((H,W,4),np.float32);lay[:,sh:,:3]=n[:,:W-sh];lay[:,sh:,3]=1
        k=np.ones((1,61),np.float32)/61;lay=cv2.copyMakeBorder(lay,0,0,0,80,cv2.BORDER_REPLICATE);lay=cv2.filter2D(lay,-1,k,borderType=cv2.BORDER_CONSTANT)[:,:W];a=lay[...,3:];im=can*(1-a)+lay[...,:3]
    elif f in (167,168):
        n=neg(rd(f'R/s3/{f:03d}.000.png'),30);sh=int(184*1.5);g=np.linspace(0,1,H,dtype=np.float32)[:,None];im=np.repeat(np.concatenate([g*0,g*0+2,18+44*np.exp(-((g-.22)/.24)**2)],1)[:,None,:],W,1)*np.float32(np.clip(1.15-g,.12,1))[:,None,:];im[:,:W-sh]=n[:,sh:];x2=W-sh+int(144*1.5);im[:,x2:]=n[:,:W-x2]
        cv2.GaussianBlur(im[:,W-sh:x2],(0,0),14,dst=None);im[:,W-sh:x2]=cv2.GaussianBlur(im[:,W-sh:x2],(0,0),14)
    else:
        ps=raw[f];im=sum((rd(p)/255)**2.2 for p in ps)/len(ps) if len(ps)>1 else None
        im=rd(ps[0]) if im is None else np.power(im,1/2.2)*255
    im=np.clip(im+rng.normal(0,.55,(H,W,1)),0,255)  # fine dither against banding
    cv2.imwrite(f'R/out/{f:03d}.png',im.round().astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
print('ok',len(glob.glob('R/out/*.png')))
