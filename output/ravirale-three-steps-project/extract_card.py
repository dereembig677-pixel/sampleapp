# usage: python3 extract_card.py <page.mp4> <out_dir>  — one folder of cropped story frames per phone example
import subprocess, json, sys, os
page, out = sys.argv[1], sys.argv[2]
# (shown from, shown until, page-recording start)  portfolio: grid, red set, B&W; testimonials: armchair, studio, woman
EX = [(0.45,0.82,9.20),(0.82,1.20,7.80),(1.20,1.62,7.00),(1.62,2.10,10.05),(2.10,2.52,14.85),(2.52,2.98,16.62)]
meta = []
for k,(a,b,p) in enumerate(EX):
    d = f'{out}/ex{k}'; os.makedirs(d, exist_ok=True)
    dur = (b - a) + 0.22
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{p:.3f}','-t',f'{dur:.3f}','-i',page,'-vf','fps=30,crop=576:1020:72:105',
                    '-q:v','3','-start_number','0',f'{d}/%03d.jpg'], check=True)
    meta.append({'start':a,'end':b,'n':len(os.listdir(d))})
json.dump(meta, open(f'{out}/examples.json','w'))
print(meta)
