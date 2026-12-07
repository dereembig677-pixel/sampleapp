# "$10 edit vs $225 edit" comparison template (reference 23): light-grey studio backdrop, raw video in a small
# card (left, front), the finished edit in a big card (right), bold sans labels. Layout measured from the reference
# (720x1280) and scaled x1.5 to 1080x1920.  Usage: python3 build.py <raw.mp4> <edit.mp4> <out.mp4>
import sys,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920
BIG=(406,400,581,1034);SMALL=(92,864,376,670);RAD=14
FONT='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
# backdrop: bright centre falling off to grey corners (sampled 238 centre -> 204 corners)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);d=np.sqrt(((xx-W/2)/(W*0.62))**2+((yy-H*0.5)/(H*0.6))**2)
bg=np.clip(239-34*np.clip(d-0.25,0,1)**1.4/0.75**1.4,200,240);img=Image.fromarray(np.dstack([bg]*3).astype(np.uint8))
# soft drop shadows under the cards
sh=Image.new('L',(W,H),0);sd=ImageDraw.Draw(sh)
for x,y,w,h in [BIG,SMALL]:sd.rounded_rectangle([x+6,y+18,x+w+6,y+h+18],RAD,fill=120)
sh=sh.filter(ImageFilter.GaussianBlur(26));img=Image.composite(Image.new('RGB',(W,H),(120,120,120)),img,sh.point(lambda v:v*0.45))
dr=ImageDraw.Draw(img)
def label(text,cx,base,size):
    f=ImageFont.truetype(FONT,size);x=cx;
    # tight tracking like the reference
    ws=[f.getlength(ch) for ch in text];tr=-0.035*size;tw=sum(ws)+tr*(len(text)-1);x=cx-tw/2
    for ch,w in zip(text,ws):dr.text((x,base),ch,font=f,fill=(10,10,10),anchor='ls');x+=w+tr
label('$225 edit',BIG[0]+BIG[2]/2,375,80);label('$10 edit',SMALL[0]+SMALL[2]/2,846,56)
img.save('backdrop.png')
for n,(x,y,w,h) in [('big',BIG),('small',SMALL)]:
    m=Image.new('L',(w,h),0);ImageDraw.Draw(m).rounded_rectangle([0,0,w-1,h-1],RAD,fill=255);m.save(f'mask_{n}.png')
raw,edit,out=sys.argv[1:4]
fc=(f"[1:v]scale={BIG[2]}:{BIG[3]}:force_original_aspect_ratio=increase,crop={BIG[2]}:{BIG[3]},format=rgba[e];[3:v]format=gray[mb];[e][mb]alphamerge[E];"
    f"[2:v]scale={SMALL[2]}:{SMALL[3]}:force_original_aspect_ratio=increase,crop={SMALL[2]}:{SMALL[3]},fps=30,tpad=stop_mode=clone:stop_duration=5,format=rgba[r];[4:v]format=gray[ms];[r][ms]alphamerge[R];"
    f"[0:v][E]overlay={BIG[0]}:{BIG[1]}:shortest=0[a];[a][R]overlay={SMALL[0]}:{SMALL[1]}:eof_action=repeat,format=yuv420p[v]")
subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-framerate','30','-i','backdrop.png','-i',edit,'-i',raw,'-loop','1','-i','mask_big.png','-loop','1','-i','mask_small.png',
  '-filter_complex',fc,'-map','[v]','-map','1:a','-t','70.4','-c:v','libx264','-preset','slow','-crf','19','-maxrate','10M','-bufsize','20M','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
print('done',out)
