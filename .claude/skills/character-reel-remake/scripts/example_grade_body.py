import cv2,numpy as np,os,key
cv=cv2
# EXAMPLE from the seated pose: every polygon and rectangle below belongs to that one image. For a new pose redo them.
src=cv.imread('gen/full.png').astype(np.float32)
p='gen/body2x.png'
if os.path.exists(p):
    e=cv.imread(p).astype(np.float32);Y=np.arange(e.shape[0])[:,None,None];k=np.clip((Y-655)/20,0,1)
    f=np.median(src[:80,:200].reshape(-1,3),0);d=e[...,0]-e[...,2];w=np.clip((d/np.median(d[700:760,:60])-.8)/.12,0,1)[...,None];e=e*(1-w)+f*w
    # restore a little cloth texture from the original over the clean upscale
    hf=src-cv.GaussianBlur(src,(0,0),3);src=src*(1-k)+(e+.35*hf)*k
o=key.key(src,'scene/a/_k.png').astype(np.float32);rgb,al=o[...,:3],o[...,3];H,W=al.shape
A=1536/1152
def poly(pts,s=1.6):
    m=np.zeros((H,W),np.uint8);cv.fillPoly(m,[np.round(np.float32(pts)*A*16).astype(np.int32)],255,cv.LINE_AA,4);return cv.GaussianBlur(m.astype(np.float32)/255,(0,0),s)
Y,X=np.mgrid[:H,:W].astype(np.float32)
hsv=cv.cvtColor(rgb/255,cv.COLOR_BGR2HSV);h_,s_,v_=hsv[...,0],hsv[...,1],hsv[...,2]
def grade(im,m,gain,gam=1.,sat=1.):
    x=np.power(np.clip(im/255,0,1),gam)*np.float32(gain);g=x.mean(2,keepdims=True);x=g+(x-g)*sat;m=m[...,None];return im*(1-m)+np.clip(x,0,1)*255*m
B=lambda m,s=1.6:cv.GaussianBlur(m.astype(np.float32),(0,0),s)
zone=(Y<800)|((Y>1080)&(Y<1330)&(X>500)&(X<870))
skin=B(np.clip((s_-.22)/.12,0,1)*np.clip((v_-.30)/.14,0,1)*((h_<40)|(h_>345))*zone)
HP=[(401,900),(413,946),(448,977),(483,978),(513,983),(583,976),(620,961),(636,938),(637,900),(622,865),(600,842),(560,840),(530,848),(510,842),(470,832),(445,840),(416,865)]
hands=poly(HP)*np.clip((v_-.26)/.10,0,1)
L_=(rgb@np.float32((.114,.587,.299)))[...,None]
rgb=grade(rgb,skin*(Y<1000),(.70,.93,1.06),1.0,1.12)
lk=np.clip(L_/255,0,1);sk=np.concatenate([lk*.50,lk*.945,lk*1.50],2);sk=sk*255*1.02;sk=np.minimum(sk,np.float32((130,190,250)))
rgb=rgb*(1-hands[...,None])+(sk*.88+rgb*.12)*hands[...,None]
# seat wood
rgb=grade(rgb,B((Y>1245)&(Y<1350)&(X>1150)&(X<1400),2),(.72,.90,1.04),1.05,1.1)
# hoodie: neutral near-black like the sheet
hood=B(np.clip((.42-v_)/.10,0,1)*np.clip((.5-s_)/.15,0,1)*(Y>520)*(Y<1330)*(1-poly([(940,943),(1045,943),(1045,1016),(860,1013),(868,986),(900,977),(938,966)],1.)))*(1-skin)
g=rgb.mean(2,keepdims=True);hd=(g*np.float32((1.04,1.0,1.02))*.80)
rgb=rgb*(1-hood[...,None])+hd*hood[...,None]
# back shoe: plain leather panel like the sheet (no stitched mark)
m=np.uint8(poly([(512,1484),(530,1474),(556,1500),(582,1494),(588,1512),(556,1534),(526,1530)],1.)*255);m=cv.dilate(m,np.ones((5,5)))
f=cv.inpaint(rgb.clip(0,255).astype(np.uint8),(m>90).astype(np.uint8)*255,7,cv.INPAINT_TELEA).astype(np.float32);k=cv.GaussianBlur(m,(0,0),3)[...,None]/255.;rgb=rgb*(1-k)+cv.GaussianBlur(f,(0,0),9)*k
# trousers: warm oatmeal of the sheet; shoes: clean white
TP=[(180,1580),(232,1572),(250,1581),(300,1598),(350,1621),(400,1641),(455,1659),(463,1620),(478,1560),(487,1533),(503,1490),(520,1479),(550,1451),(580,1421),(600,1398),(616,1375),(640,1340),(760,1160),(868,1060),(890,985),(868,983),(773,983),(703,946),(638,957),(583,976),(513,983),(483,978),(448,977),(413,946),(401,900),(343,890),(180,950)]
tr=poly(TP,1.3)*(1-hands);sh=poly([(60,1540),(60,1840),(440,1840),(440,1690),(700,1690),(700,1380),(616,1360)],1.3)*(1-tr)*np.clip((v_-.30)/.15,0,1)
tr=tr*(1-np.clip((.22-v_)/.08,0,1)*(Y>1290))
g=rgb.mean(2,keepdims=True)
rgb=rgb*(1-tr[...,None])+np.clip(g*np.float32((.865,.945,1.01)),0,255)*tr[...,None]
rgb=rgb*(1-sh[...,None])+np.clip(g*np.float32((1.0,.995,1.0)),0,255)*sh[...,None]
# remove the old head: keep only what lies under the hood line
px=np.array([0,300,330,350,560,600,640,665,690,715,745,765,800,1000])+450;py=[622,622,622,622,600,600,588,570,552,540,537,550,600,600]
ln=np.interp(X[0],px,py);al=al*np.clip((Y-ln[None])/2+.5,0,1)
cv.imwrite('gen/body.png',np.dstack([rgb,al]).round().clip(0,255).astype(np.uint8))
