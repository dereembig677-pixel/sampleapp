import sys,re
# parse ffmpeg metadata print file -> per-frame scene scores; print peaks
f=sys.argv[1]; t=None; pts=[]
for line in open(f):
    m=re.search(r'pts_time:([0-9.]+)',line)
    if m: t=float(m.group(1)); continue
    m=re.search(r'scene_score=([0-9.]+)',line)
    if m and t is not None: pts.append((t,float(m.group(1))))
import statistics
vals=[v for _,v in pts]; 
ev=[(t,v) for i,(t,v) in enumerate(pts) if v>0.06 and v==max(x for _,x in pts[max(0,i-5):i+6])]
print(f"frames={len(pts)} median={statistics.median(vals):.4f} max={max(vals):.3f} events={len(ev)}")
print(" ".join(f"{t:.2f}({v:.2f})" for t,v in ev))
