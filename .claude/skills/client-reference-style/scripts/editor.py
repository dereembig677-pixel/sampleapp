"""Apply ordered cue layers to conformed 720x1280 RGB frames. See example.json."""
from motion import *
import subprocess as sp,sys
def leader(a,f):
 if not 0<=f<5:return
 h,w=a.shape[:2];y,x=np.ogrid[:h,:w];radius=np.hypot(x-354,y-439)
 k=clamp((radius-532+5*f)/34);paper=np.empty_like(a);paper[:]=(255,231,201)
 g=np.exp(-((radius-568)/43)**2)
 paper[:]=paper*(1-.39*g[:,:,None])+np.array([189,45,23])*.39*g[:,:,None]
 a[:]=np.clip(a.astype(float)*[.88,.9,.98]+[18,21,30],0,255)
 paint(a,0,0,k*240,paper)
 m=np.zeros(a.shape[:2],np.uint8);cv.putText(m,'FILM',(22,774),cv.FONT_HERSHEY_SIMPLEX,9,255,23,cv.LINE_AA)
 m=cv.warpAffine(m,cv.getRotationMatrix2D((360,662),[7,-5,2,-3,6][f],1),(720,1280))
 m=np.roll(np.fliplr(m),-151*f,1);m=np.clip(m.astype(float)*np.random.default_rng(f+449).normal(.84,.24,m.shape),0,255)
 paint(a,0,0,m,(255,239,222),.91)
def push(a,scale,x=360,y=640,dx=0,dy=0):
 M=cv.getRotationMatrix2D((x,y),0,scale);M[:,2]+=[dx,dy]
 return cv.warpAffine(a,M,(720,1280),flags=cv.INTER_LANCZOS4,borderMode=cv.BORDER_REFLECT101)
SKILL=Path(__file__).resolve().parents[1]
FACES={'display':['Paykan-ExtraBlack.ttf','Lalezar-Regular.ttf'],'body':['Paykan-Regular.ttf','Vazirmatn-Medium.ttf'],'script':['Maneli.ttf','PlaypenSansArabic-SemiBold.ttf']}
def face(name,job):
 """display, body or script -> licensed font if the user supplied it, else the free one. Any other name is a path."""
 if name not in FACES:
  p=job/name
  if p.exists():return p
  raise FileNotFoundError(p)
 for f in FACES[name]:
  for d in (job/'fonts',Path.home()/'clinic-private/fonts',SKILL/'fonts'):
   if (d/f).exists():return d/f
 raise FileNotFoundError(name)
class Edit:
 def __init__(self,path):
  self.path=Path(path).resolve().parent
  self.job=json.load(open(path));s=self.path/self.job.get('style','style.json');self.J=json.load(open(s if s.exists() else SKILL/'style.json'))
 @lru_cache(60)
 def media(self,key):
  a=cv.imread(str(self.path/key),cv.IMREAD_UNCHANGED)
  if a is None:raise FileNotFoundError(key)
  return cv.cvtColor(a,cv.COLOR_BGRA2RGBA if a.shape[2]==4 else cv.COLOR_BGR2RGB)
 @lru_cache(120)
 def title(self,s,font,w,h,rotate):
  return ink(s,face(font,self.path),w,h,rotate)
 def frame(self,a,i):
  for q in self.job['layers']:
   b,e=q['in'],q['out']
   if not b<=i<e:continue
   t=i-b;u=t/max(1,e-b-1);effect=q['kind'];J=self.J
   if effect=='push':a=push(a,q.get('from',1)*(1-u)+q['to']*u,*q.get('anchor',[360,640]))
   elif effect=='mono':a=cv.cvtColor(cv.cvtColor(a,cv.COLOR_RGB2GRAY),cv.COLOR_GRAY2RGB)
   elif effect=='band':band(a,*q['box'],t,J)
   elif effect=='burn':leak(a,t)
   elif effect=='leader':leader(a,t)
   elif effect=='two':number(a,t)
   elif effect=='image':
    x,y,w,h=q['box'];k=min(t,e-i-1,9);sc=J['scale'][k]
    photo(a,self.media(q['file'])[:,:,:3],x+w/2,y+h/2,w,h,sc,q.get('radius',29),max(0,4-1.15*k))
   elif effect=='matte':
    p=self.media(q['file']);x,y,w,h=q['box'];p=cv.resize(p,(w,h),interpolation=cv.INTER_AREA)
    paint(a,x,y,p[:,:,3],p[:,:,:3])
   elif effect=='arrow':arrow(a,min(1,(t+1)/10),min(1,(e-i)/4),dict(J,arrow=q.get('path',J['arrow'])))
   elif effect in ('text','caption'):
    if effect=='caption':
     off=q.get('dy',0);rail(a,J,off);w=q['width'];h=q.get('height',38);x,y=round(360-w/2),648+off
    else:x,y,w,h=q['box']
    m=self.title(q['text'],q['font'],w,h,q.get('vertical',False))
    if 'beats' in q:
     V=q.get('vertical',False);m=np.rot90(m,-1).copy() if V else m.copy();w0,h0=w,h;h,w=m.shape;r=w
     for threshold,at in q['beats']:
      l=round(threshold*w);d=t-at
      if d<0:m[:,l:r]=0
      elif d<2:
       z=m[:,l:r];m[:,l:r]=cv.warpAffine(z,np.float32([[1,0,0],[0,1,[8,2][d]]]),(r-l,h))*[.32,.73][d]
      r=l
     if V:m=np.rot90(m)
     w,h=w0,h0
    text(a,x,y,m,q.get('style','body'),q.get('color',[255,255,255]))
   else:raise ValueError(effect)
  return a
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('job');p.add_argument('source');p.add_argument('dest');o=p.parse_args()
 edit=Edit(o.job)
 src=sp.Popen(['ffmpeg','-v','error','-i',o.source,'-vf','fps=2997/100,scale=720:1280:force_original_aspect_ratio=increase:in_color_matrix=bt709,crop=720:1280','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
 dst=sp.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 720x1280 -r 2997/100 -i - -i'.split()+[o.source]+ '-map 0:v -map 1:a? -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:v libx264 -preset fast -crf 15 -c:a aac -b:a 256k -movflags +faststart'.split()+[o.dest],stdin=sp.PIPE)
 i=0
 while True:
  buf=src.stdout.read(720*1280*3)
  if not buf:break
  a=edit.frame(np.frombuffer(buf,np.uint8).reshape((1280,720,3)).copy(),i);dst.stdin.write(a.tobytes());i+=1
 dst.stdin.close();assert src.wait()==0 and dst.wait()==0 and i
