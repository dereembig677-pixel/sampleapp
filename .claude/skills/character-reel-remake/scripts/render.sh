#!/bin/bash
# full render: parallel chromium workers -> R/raw, R/s3, R/s2
cd "$(dirname "$0")"; rm -rf R; mkdir -p R
python3 - <<'P'
jobs=[]
MB={**{f:10 for f in range(1,6)},**{f:6 for f in range(6,13)},**{f:4 for f in range(13,18)},**{f:5 for f in range(55,63)},63:4,64:4,65:4}
for f in range(1,244):
    n=MB.get(f,1)
    if f in (158,159,163,164,165,166,167,168): continue
    
    for i in range(n):
        q=f+((i+.5)/n-.5)*((1.0 if f<4 else .62) if n>1 else 0)
        if f==62:q=min(q,62.4)
        if f==63:q=63+(i+.5)/n*.4
        jobs.append(round(max(1,q),3))
# never let a sub-sample cross a cut
jobs=sorted(set(max(1,j) for j in jobs))
W=4
for w in range(W): open(f'R/l{w}','w').write(','.join(map(str,jobs[w::W])))
print(len(jobs),'renders')
P
for w in 0 1 2 3; do node shot.js R/raw "$(cat R/l$w)" > R/log$w 2>&1 & done; wait
node shot.js R/s3 158,159,163,164,165,166,167,168 s3 > R/logs3 2>&1 & node shot.js R/s2 98 s2 > R/logs2 2>&1 & wait
cat R/log*
