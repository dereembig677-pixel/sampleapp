# words.json (CTC-aligned) -> timeline.js (caption phrases with per-word start times)
import json
W=json.load(open('words.json'))
# phrases: (section, list of word indices); section 1 = red pill, others = plain captions
P=[(1,[0,1,2,3]),(1,[4,5]),(1,[6,7,8]),(1,[9,10]),(1,[11,12,13]),(1,[14,15]),(1,[16,17,18,19,20]),(1,[21,22,23]),(1,[24,25,26]),
   (2,[27,28]),(2,[29,30]),(2,[31,32,33,34,35]),(2,[36,37,38]),
   (3,[39,40,41]),(3,[42,43,44,45]),(3,[46,47]),(3,[48,49,50,51]),
   (4,[52,53,54,55]),(4,[56,57,58]),(4,[59,60,61]),(4,[62,63,64]),
   (5,[65,66,67]),(5,[68,69,70]),(5,[71,72,73]),(5,[74,75,76]),(5,[77,78])]   # 5 = CTA clip (starts 23.9 s)
assert sum(len(p[1]) for p in P)==len(W), (sum(len(p[1]) for p in P),len(W))
out=[]
for k,(sec,idx) in enumerate(P):
    nxt=P[k+1][1][0] if k+1<len(P) else None
    start=W[idx[0]]['s']; last_end=W[idx[-1]]['e']
    end=W[nxt]['s'] if nxt is not None else 99
    if nxt is not None and W[nxt]['s']-last_end>0.35: end=last_end+0.2   # hide in real pauses
    out.append({'sec':sec,'s':round(start,3),'e':round(end,3),'words':[{'w':W[i]['w'],'s':W[i]['s']} for i in idx]})
open('timeline.js','w').write('window.PHRASES='+json.dumps(out,ensure_ascii=False)+';\n')
for o in out: print(o['sec'],o['s'],o['e'],' '.join(w['w'] for w in o['words']))
