# person matte (rembg u2net_human_seg) for frames that have graphics behind the subject
import subprocess, numpy as np, cv2, sys
from rembg import new_session, remove
from PIL import Image
S='/tmp/claude-0/s/175998105372/scratchpad/'
ranges=[(0,int(6.2*30)),(int(10.4*30),int(14.1*30))]
sess=new_session('u2net_human_seg')
H,W=1920,1080
p=subprocess.Popen(['ffmpeg','-v','error','-i',S+'src/raw.mp4','-vf','scale=1080:-2,crop=1080:1920,fps=30','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
last=max(b for a,b in ranges)
for f in range(last+1):
    b=p.stdout.read(H*W*3)
    if len(b)<H*W*3: break
    if any(a<=f<=c for a,c in ranges):
        im=Image.fromarray(np.frombuffer(b,np.uint8).reshape(H,W,3))
        m=np.array(remove(im,session=sess,only_mask=True))
        cv2.imwrite(S+f'work/mattes/m{f:05d}.png',m)
        if f%30==0: print(f,flush=True)
p.kill()
