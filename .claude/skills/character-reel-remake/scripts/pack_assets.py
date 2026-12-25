# images -> scene/cfg.js (inlined, so WebGL can read them from file://). Run from the project folder after build_character.py
import base64
b=lambda k:base64.b64encode(open(f'scene/a/{k}.png','rb').read()).decode()
r=float(open('scene/a/moss_r.txt').read())
js='window.ASSETS={'+','.join(f"{k}:'data:image/png;base64,{b(k)}'" for k in ('char','char2','blink','moss','money'))+'};\n'
js+=f'window.MOSS={{r:{r}}};\n'
# x,y,w,h: where the figure sits on the 720x1280 stage; neck: pivot of the head sway (0-1 of the image); shadows: x,y,rx,ry,opacity under shoes and stool feet
js+='window.CHAR={x:118.3,y:398.4,w:489,h:784.4,pw:1152,ph:1848,neck:[.60,.275],shadows:[[222,1173,84,8,.7],[372,1138,26,5,.6],[491,1163,24,5,.65],[598,1138,24,5,.6],[474,1122,22,4,.5],[330,1160,240,15,.34],[470,1150,170,16,.34]]};\n'
open('scene/cfg.js','w').write(js);print('scene/cfg.js written')
