import subprocess, numpy as np, cv2, sys, os
V='/root/.claude/uploads/ffa24d13-5cfc-5548-860b-b811c0957485/c94a7c02-1000091453.mp4'
D=os.path.dirname(os.path.abspath(__file__)); W,H=1080,1920; N=round(11.6*24)
pre=[int(v) for v in sys.argv[1].split(',')] if len(sys.argv)>1 else None
dec=subprocess.Popen(['ffmpeg','-v','error','-i',V,'-vf','scale=1080:1920:flags=lanczos','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
frames=[]
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    frames.append(np.frombuffer(b,np.uint8).reshape(H,W,3))
print('src frames',len(frames))
enc=None
if not pre:
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','24','-i','-','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p',D+'/video_noaudio.mp4'],stdin=subprocess.PIPE)
def eo(p): p=min(max(p,0),1); return 1-2**(-10*p) if p<1 else 1
for f in (pre or range(N)):
    t=f/24
    base=frames[min(f,len(frames)-1)].astype(np.float32)
    if t>=10.0:
        s=1+14*eo((t-10.0)/0.6)
        base=cv2.GaussianBlur(base,(0,0),s)
        z=1+0.04*eo((t-10.0)/1.6)  # slow push-in
        M=cv2.getRotationMatrix2D((540,960),0,z); base=cv2.warpAffine(base,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    ov=cv2.imread(f'{D}/ov/{f:04d}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
    a=ov[...,3:]/255.
    out=(base*(1-a)+ov[...,:3]*a).clip(0,255).astype(np.uint8)
    if pre: cv2.imwrite(f'{D}/prev_{f:04d}.jpg',cv2.resize(out,(540,960)))
    else: enc.stdin.write(out.tobytes())
if enc: enc.stdin.close(); enc.wait()
