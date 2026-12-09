import cv2, numpy as np, json, sys
cap=cv2.VideoCapture(sys.argv[1]); casc=cv2.CascadeClassifier(cv2.data.haarcascades+"haarcascade_frontalface_default.xml")
out=[];i=0
while True:
  ok,f=cap.read()
  if not ok: break
  g=cv2.cvtColor(cv2.resize(f,(540,960)),cv2.COLOR_BGR2GRAY)
  fs=casc.detectMultiScale(g,1.1,5,minSize=(60,60))
  face=None
  if len(fs): x,y,w,h=max(fs,key=lambda r:r[2]*r[3]); face=[float(x+w/2)*2,float(y+h/2)*2,float(w)*2]
  hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
  m=(((hsv[...,0]<8)|(hsv[...,0]>170))&(hsv[...,1]>110)&(hsv[...,2]>70)).astype(np.uint8)
  m[:950]=0; m[:, :180]=0
  m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
  n,l,st,c=cv2.connectedComponentsWithStats(m)
  cake=None
  if n>1:
    k=1+np.argmax(st[1:,4]); x,y,w,h,a=st[k]; cake=[int(x),int(y),int(w),int(h)]
  out.append({"face":face,"cake":cake}); i+=1
json.dump(out,open(sys.argv[2],"w"))
print(i); 
for j in range(0,i,15): print(j,out[j])
