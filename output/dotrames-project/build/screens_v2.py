# Put the new in-app recording (720x1280 with browser chrome) into the 3D phone.
# usage: python3 screens_v2.py rec.mp4 home=0:7 buy=9.5:17.8 sell=18:23.8
# App area (576x1094 at 72,118) is scaled to 740 wide, a drawn status bar goes on top, white below.
import sys,subprocess,os,json
from PIL import Image,ImageDraw,ImageFont
rec=sys.argv[1]; SB=110
sb=Image.new('RGB',(740,SB),(255,255,255)); d=ImageDraw.Draw(sb)
try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
except: f=ImageFont.load_default()
d.text((70,52),"9:41",fill=(20,20,20),font=f,anchor="lm")
x=670; d.rounded_rectangle((x-50,38,x,66),6,outline=(20,20,20),width=3); d.rectangle((x-45,43,x-12,61),fill=(20,20,20)); d.rectangle((x+2,47,x+6,57),fill=(20,20,20))
for i in range(4): d.rectangle((560+i*12,62-10-i*6,568+i*12,64),fill=(20,20,20))
sb.save('/tmp/claude-0/s/339185795580/scratchpad/statusbar.png')
cfg={}
for arg in sys.argv[2:]:
    n,r=arg.split("="); dd=f"screens/{n}"
    os.makedirs(dd,exist_ok=True); [os.remove(os.path.join(dd,x)) for x in os.listdir(dd)]
    a,b=map(float,r.split(":"))
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),"-t",str(b-a),"-i",rec,"-i","/tmp/claude-0/s/339185795580/scratchpad/statusbar.png","-filter_complex",
      f"[0:v]fps=25,crop=576:1090:72:122,scale=740:1400,pad=740:1600:0:{SB}:white[a];[a][1:v]overlay=0:0","-q:v","2",f"{dd}/%05d.jpg"],check=True)
    cfg[n]=len(os.listdir(dd))
print(cfg)
