import subprocess, numpy as np, cv2, sys, os
src, ovd, out = sys.argv[1], sys.argv[2], sys.argv[3]
W,H,FPS=1080,1920,30
MAT=os.environ.get('MAT','../matte/m')
def eo(p): p=min(max(p,0),1); return 1-(1-p)**3
def sA(t): return 1.18+0.03*eo((t-12.5)/3.0)
def framing(t):
    # face chin in source reaches y~790 at worst; output chin = 790*s, captions start ~985
    if t<6.32: s=1.18+0.04*eo(t/6.32); s*=1+0.15*(1-eo(t/0.2)); cx=540
    elif t<10.40: s=1.21+0.02*eo((t-6.32)/4.3); cx=560
    elif t<12.10: s=1.23+0.17*eio((t-10.40)/0.5); cx=560   # push in while the wall drops: head moves down, text fits above it
    elif t<12.5: s=1.40-0.17*eio((t-12.10)/0.35); cx=560   # back out before the next caption
    else: q=eio((t-12.5)/0.5); s=1.23+(sA(t)-1.23)*q; cx=560-20*q
    cy=960/s; return s,cy,cx
def eio(p): p=min(max(p,0),1); return 4*p**3 if p<.5 else 1-(-2*p+2)**3/2
def drop(t,ta,tu):
    if t<ta: return 0
    if t<tu: return int(H*eio((t-ta)/(10/30)))
    return int(H*(1-eio((t-tu)/(10/30))))
SPLIT=(10.40,12.56)
dec=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-',
    '-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
n=0
while True:
    buf=dec.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    f=np.frombuffer(buf,np.uint8).reshape(H,W,3); t=n/FPS
    s,cy,cx=framing(t); cw,ch=W/s,H/s
    M=np.float32([[s,0,-(cx-cw/2)*s],[0,s,-(cy-ch/2)*s]])
    g=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
    if SPLIT[0]<=t<=SPLIT[1]:
        bgl=cv2.cvtColor(cv2.imread(f'{ovd}_bg/{n:04d}.png'),cv2.COLOR_BGR2RGB)
        m=cv2.imread(f'{MAT}/{n:04d}.png',cv2.IMREAD_GRAYSCALE)
        m=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32)[...,None]/255
        comp=bgl.copy(); dL=drop(t,10.40,12.12); dR=drop(t,10.47,12.18)
        if dL<H: comp[dL:,:540]=g[:H-dL,:540]
        if dR<H: comp[dR:,540:]=g[:H-dR,540:]
        for d,sl in ((dL,slice(0,540)),(dR,slice(540,W))):  # soft shadow on the top edge of each sliding half
            if 0<d<H-40: comp[d:d+40,sl]=(comp[d:d+40,sl]*np.linspace(.55,1,40)[:,None,None]).astype(np.uint8)
        g=(g.astype(np.float32)*m+comp.astype(np.float32)*(1-m)).astype(np.uint8)
    p=os.path.join(ovd,f'{min(n,467):04d}.png')
    o=cv2.imread(p,cv2.IMREAD_UNCHANGED)
    if o is not None:
        o=cv2.cvtColor(o,cv2.COLOR_BGRA2RGBA).astype(np.float32); a=o[...,3:]/255
        g=(g.astype(np.float32)*(1-a)+o[...,:3]*a).astype(np.uint8)
    enc.stdin.write(g.tobytes()); n+=1
enc.stdin.close(); enc.wait(); print('frames',n)
