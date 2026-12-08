import cv2,numpy as np,sys
cap=cv2.VideoCapture(sys.argv[1]); i=0
K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))
while True:
    ok,f=cap.read()
    if not ok: break
    c=f[330:950].copy()
    box=c[350:415,150:570]; hsv=cv2.cvtColor(box,cv2.COLOR_BGR2HSV)
    m=((hsv[...,2]>200)&(hsv[...,1]<50)).astype(np.uint8)*255
    m=cv2.dilate(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)),K)
    M=np.zeros(c.shape[:2],np.uint8); M[350:415,150:570]=m
    c=cv2.inpaint(c,M,9,cv2.INPAINT_TELEA)
    cv2.imwrite(f'fr/{i:05d}.jpg',c,[cv2.IMWRITE_JPEG_QUALITY,95])
    # background: cover 1080x1920 at 1/4 res, heavy blur
    s=cv2.resize(c,(int(720*480/620),480),interpolation=cv2.INTER_AREA)
    x0=(s.shape[1]-270)//2; b=s[:,x0:x0+270]
    b=cv2.GaussianBlur(b,(0,0),14)
    cv2.imwrite(f'bg/{i:05d}.jpg',b,[cv2.IMWRITE_JPEG_QUALITY,88]); i+=1
print(i)
