import sys, subprocess, numpy as np, cv2
from rembg import new_session, remove
from PIL import Image
a,b=int(sys.argv[1]),int(sys.argv[2])
CUTS=[0,135,273,896,1053,1148,1305,1440,1584]; BR=[(273,896),(1053,1148)]
s=new_session('u2net_human_seg')
cmd=['ffmpeg','-v','error','-ss',f'{a/30:.4f}','-i','raw/raw.mp4','-frames:v',str(b-a),'-vf','scale=540:960','-f','rawvideo','-pix_fmt','rgb24','-']
p=subprocess.Popen(cmd,stdout=subprocess.PIPE)
i=a
while i<b:
    buf=p.stdout.read(540*960*3)
    if len(buf)<540*960*3: break
    if not any(x<=i<y for x,y in BR):
        f=np.frombuffer(buf,np.uint8).reshape(960,540,3)
        m=remove(Image.fromarray(f),session=s,only_mask=True,post_process_mask=False)
        cv2.imwrite(f'mask/{i:05d}.png',np.array(m))
    i+=1
print('done',a,b)
