import json
W=json.load(open('words.json'))
# speech ranges per clip (source seconds)
SPEECH={'GH017287':[(0.30,18.25)],'GH017288':[(0.35,9.75)],'GH017290':[(0.40,5.75),(7.95,15.95)],
 'GH017297':[(0.40,14.62)],'GH017300':[(0.35,10.72),(11.5,24.32),(26.9,35.1),(54.55,56.0)],'GH017303':[(0.12,12.65)]}
EXTRA={'GH017290':[{'w':'Let\'s','s':14.40,'e':15.30,'seg':9},{'w':'do','s':15.31,'e':15.62,'seg':9},{'w':'this!','s':15.65,'e':15.93,'seg':9}]}
def islands(clip,a,b,maxgap=0.55,pre=0.12,post=0.14):
    ws=[w for w in W[clip]+EXTRA.get(clip,[]) if w['s']>=a-0.05 and w['e']<=b+0.05]; ws.sort(key=lambda w:w['s'])
    out=[];cur=None
    for w in ws:
        s,e=max(a,w['s']-pre),min(b,w['e']+post)
        if cur and s-cur[1]<maxgap-pre-post: cur[1]=max(cur[1],e)
        else:
            if cur: out.append(cur)
            cur=[s,e]
    out.append(cur)
    # merge very short islands into a neighbour when the gap is modest (avoid micro jump-cuts)
    i=0
    while i<len(out)-1:
        if (out[i][1]-out[i][0]<0.75 or out[i+1][1]-out[i+1][0]<0.75) and out[i+1][0]-out[i][1]<1.0:
            out[i][1]=out[i+1][1]; del out[i+1]
        else: i+=1
    # shave tiny overlaps
    for i in range(1,len(out)):
        if out[i][0]<out[i-1][1]: m=(out[i][0]+out[i-1][1])/2; out[i-1][1]=m; out[i][0]=m
    return out,ws
def sp(clip):
    r=[]
    for a,b in SPEECH[clip]:
        isl,_=islands(clip,a,b); r+=[{'clip':clip,'i':s,'o':e,'spd':1,'aud':'speech','kind':'talk'} for s,e in isl]
    return r
B=lambda clip,i,o,spd=1,aud='none',tag='':{'clip':clip,'i':i,'o':o,'spd':spd,'aud':aud,'kind':'broll','tag':tag}
EDL=(sp('GH017287')+sp('GH017288')
 +[B('GH017289',3.2,5.4,1,'grind','grindA'),B('GH017289',13.3,15.3,1,'grind','grindA')]
 +sp('GH017290')
 +[B('GH017291',3.0,5.6,1,'grind','grindB'),B('GH017291',17.6,19.9,1,'grind','grindB'),B('GH017296',8.5,10.2,1,'grind','grindB')]
 +sp('GH017297')
 +[B('GH017298',9.5,15.0,2.5,'press','pressOut'),B('GH017299',2.2,9.2,2.5,'press','pressOut'),B('GH017299',22.0,27.5,2.5,'press','pressOut')]
 +sp('GH017300')
 +[B('GH017301',5.6,8.4,1,'amb','pressIn'),B('GH017302',110,134,4,'press','pressIn'),B('GH017302',200,224,4,'press','pressIn'),B('GH017302',261.4,265.0,1,'amb','pressIn')]
 +sp('GH017303'))
t=0
for s in EDL:
    s['t']=round(t,3); s['d']=round((s['o']-s['i'])/s['spd'],3); t+=s['d']
TOTAL=t
# map words to output time
words=[]
for clip in W:
    for w in W[clip]+EXTRA.get(clip,[]):
        for s in EDL:
            if s['clip']==clip and s['kind']=='talk' and s['i']-0.01<=w['s'] and w['e']<=s['o']+0.05:
                words.append({'w':w['w'],'s':round(s['t']+w['s']-s['i'],3),'e':round(s['t']+min(w['e'],s['o'])-s['i'],3),'clip':clip,'seg':w['seg']});break
words.sort(key=lambda w:w['s'])
json.dump({'edl':EDL,'total':TOTAL,'words':words},open('edl.json','w'),ensure_ascii=False,indent=0)
for s in EDL: print(f"{s['t']:7.2f} {s['d']:5.2f} {s['clip']} {s['i']:.2f}-{s['o']:.2f} x{s['spd']} {s['kind']} {s.get('tag','')}")
print('TOTAL',TOTAL,'words',len(words),'of',sum(len(W[c]) for c in W)+3)
