import torch,torch.nn as nn,torch.nn.functional as F,cv2,numpy as np,sys
class D(nn.Module):
    def __init__(s,n=64,g=32):
        super().__init__()
        for i in range(5):setattr(s,f'conv{i+1}',nn.Conv2d(n+i*g,g if i<4 else n,3,1,1))
    def forward(s,x):
        L=[x]
        for i in range(4):L.append(F.leaky_relu(getattr(s,f'conv{i+1}')(torch.cat(L,1)),.2))
        return s.conv5(torch.cat(L,1))*.2+x
class R(nn.Module):
    def __init__(s):super().__init__();s.rdb1,s.rdb2,s.rdb3=D(),D(),D()
    def forward(s,x):return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class N(nn.Module):
    def __init__(s):
        super().__init__();c=lambda a,b:nn.Conv2d(a,b,3,1,1)
        s.conv_first=c(3,64);s.body=nn.Sequential(*[R() for _ in range(23)]);s.conv_body=c(64,64);s.conv_up1=c(64,64);s.conv_up2=c(64,64);s.conv_hr=c(64,64);s.conv_last=c(64,3)
    def forward(s,x):
        l=lambda t:F.leaky_relu(t,.2);f=s.conv_first(x);f=f+s.conv_body(s.body(f))
        for c in(s.conv_up1,s.conv_up2):f=l(c(F.interpolate(f,scale_factor=2)))
        return s.conv_last(l(s.conv_hr(f)))
m=N();m.load_state_dict(torch.load('gen/esr.pth',weights_only=True)['params_ema']);m.eval()
src,dst,*b=sys.argv[1:];im=cv2.imread(src)
if b:x,y,w,h=map(int,b);im=im[y:y+h,x:x+w]
with torch.no_grad():o=m(torch.from_numpy(im[...,::-1].copy()).permute(2,0,1)[None].float()/255)[0].clamp(0,1)
cv2.imwrite(dst,(o.permute(1,2,0).numpy()[...,::-1]*255).round().astype('uint8'))
