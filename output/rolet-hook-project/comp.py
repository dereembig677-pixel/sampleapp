import cv2, numpy as np, json, sys, subprocess
from multiprocessing import Pool
sys.path.insert(0,'.'); from grade import grade
W,H=1080,1920; cam=json.load(open('cam.json')); tr=json.load(open('track.json'))
cap=cv2.VideoCapture('../dl/raw.mp4'); SRC=[]
while True:
  ok,f=cap.read()
  if not ok:break
  SRC.append(f)
N=len(SRC)
# transition frames: 79-80 ramp out, 81 out max, 82-85 land on shot 2 (source 85 held under blur)
TR={78:(78,0.15),79:(79,0.35),80:(80,0.7),81:(80,1.0),82:(85,1.0),83:(85,0.65),84:(85,0.35),85:(85,0.15)}
def zoomblur(img,amt,cx,cy):
  if amt<=0: return img
  acc=img.astype(np.float32); n=10
  for k in range(1,n):
    s=1+amt*0.12*k/n; M=np.float32([[s,0,cx*(1-s)],[0,s,cy*(1-s)]])
    acc+=cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_REFLECT).astype(np.float32)
  return (acc/n).astype(np.uint8)
def face_for(si):
  f=tr[si]['face']; return f
def work(i):
  si,amt=TR.get(i,(i,0.0))
  face=tr[si]['face'] or next((tr[j]['face'] for j in range(si,N) if tr[j]['face']),None)
  g=grade(SRC[si],face)
  c=cam[i]; s=c['s']; tx,ty=c['tx'],c['ty']
  M=np.float32([[s,0,W/2-tx*s],[0,s,H/2-ty*s]])
  g=cv2.warpAffine(g,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
  if amt>0:
    g=zoomblur(g,amt*2.2,W/2,H*0.42)
    # warm light-leak bloom at the cut
    yy,xx=np.ogrid[:H,:W]; r=np.sqrt(((xx-W*0.85)/700.)**2+((yy-H*0.3)/900.)**2)
    leak=np.clip(1-r,0,1)[...,None]*amt*np.array([60,140,255],np.float32)*0.55
    g=np.clip(g.astype(np.float32)+leak,0,255).astype(np.uint8)
  # fine grain
  rng=np.random.default_rng(i); n=rng.normal(0,3.2,(H//2,W//2)).astype(np.float32)
  n=cv2.resize(n,(W,H))[...,None]; g=np.clip(g.astype(np.float32)+n,0,255)
  ov=cv2.imread(f'ov/{i:04d}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
  a=ov[...,3:4]/255.; g=g*(1-a)+ov[...,:3]*a
  ov=cv2.imread(f'ov2/{i:04d}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
  a=ov[...,3:4]/255.
  # deepen the style's soft dark halo so white words separate from the white coat
  sm=cv2.resize(ov[...,3],(W//4,H//4)); sm=cv2.dilate(sm,np.ones((9,9),np.uint8)); sm=cv2.GaussianBlur(sm,(0,0),9)
  halo=cv2.resize(sm,(W,H))[...,None]/255.
  g=g*(1-0.42*np.clip(halo*1.6,0,1))
  g=g*(1-a)+ov[...,:3]*a
  return np.clip(g+0.5,0,255).astype(np.uint8).tobytes()
if __name__=='__main__':
  p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-',
    '-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','video_only.mp4'],stdin=subprocess.PIPE)
  with Pool(4) as pool:
    for b in pool.imap(work,range(N),chunksize=4): p.stdin.write(b)
  p.stdin.close(); p.wait(); print('done',N)
