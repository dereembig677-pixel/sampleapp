# specimen.py out.html font_dir "small text" "BIG TEXT" light1.ttf:black1.ttf [light2.ttf:black2.ttf ...]  then: node html_shot.js out.html out.png
import sys
out,d,a,b,*prs=sys.argv[1:];st='';h=''
for p in prs:
    for f in p.split(':'): st+=f'@font-face{{font-family:"{f}";src:url("{d}/{f}")}}'
    l,k=p.split(':');h+=f'<div class=c><small dir=ltr>{p}</small><div style=\'font:44px/1.3 "{l}"\'>{a}</div><div style=\'font:76px/1.3 "{k}"\'>{b}</div></div>'
open(out,'w').write(f'<meta charset=utf-8><style>{st}body{{margin:0;background:#174a94;color:#fff;width:1500px;direction:rtl;display:grid;grid-template-columns:repeat(3,1fr);gap:8px}}.c{{background:#1d5cb0;padding:12px;text-align:center}}small{{font:13px sans-serif;opacity:.7;display:block}}</style>{h}')
