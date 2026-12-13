# usage: python3 extract_card.py <page.mp4> <card_dir>  — cropped story frames shown in the phone card
import subprocess, json, sys, os
page, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
# (output start, output end, page-recording start): portfolio (grid, reels) then testimonials
segs = [(0.40,0.70,9.20),(0.70,1.00,7.85),(1.00,1.30,7.10),(1.30,1.60,6.10),
        (1.60,2.05,10.05),(2.05,2.50,14.85),(2.50,3.05,16.70)]
plan = {}
for a, b, p in segs:
    n0, n1 = round(a*30), round(b*30)
    for f in range(n0, n1): plan[f] = p + (f-n0)/30
for f, pt in plan.items():
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{pt:.3f}','-i',page,'-frames:v','1','-vf','crop=576:1020:72:105','-q:v','3',f'{out}/{f:04d}.jpg'], check=True)
json.dump(sorted(plan), open(f'{out}/index.json','w'))
