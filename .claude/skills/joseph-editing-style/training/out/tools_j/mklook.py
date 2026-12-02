# mklook.py NN SPECFILE  ; spec lines: KK|slug|best_t|start|end|cols|width|crop(optional)
import sys,subprocess,os
from PIL import Image
D='/tmp/claude-0/-home-user-sampleapp/30798340-a375-5643-b87f-08ff7774e538/scratchpad/joseph'
NN=sys.argv[1]; V=f'{D}/src/{NN}.mp4'; L=f'{D}/out/{NN}/lookbook'; os.makedirs(L,exist_ok=True)
for line in open(sys.argv[2]):
    line=line.strip()
    if not line or line.startswith('#'): continue
    p=line.split('|'); kk,slug,bt,s,e,c,w=p[:7]; cr=p[7] if len(p)>7 else ''
    base=f'{L}/{NN}-{kk}-{slug}'
    subprocess.run(['ffmpeg','-y','-v','error','-ss',bt,'-i',V,'-frames:v','1','-vf','scale=540:-2','-q:v','3',base+'.jpg'],check=True)
    args=['bash',f'{D}/tools/keys.sh',V,s,e,base+'.keys.jpg',c,w]+([cr] if cr else [])
    subprocess.run(args,check=True)
    im=Image.open(base+'.keys.jpg')
    if im.width>1600: im.resize((1600,round(im.height*1600/im.width))).save(base+'.keys.jpg',quality=88)
    print(kk,slug,Image.open(base+'.keys.jpg').size)
