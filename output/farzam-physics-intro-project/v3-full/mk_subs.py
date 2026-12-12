import json
W=json.load(open('../job/words.json'))
MERGE={('چهل','و','یک'):'۴۱',('نود','و','دو'):'۹۹'}
toks=[];i=0
while i<len(W):
    m=None
    for k,v in MERGE.items():
        if tuple(x['w'] for x in W[i:i+len(k)])==k: m=(len(k),v)
    if m: toks.append(dict(w=m[1],s=W[i]['s'],e=W[i+m[0]-1]['e'])); i+=m[0]
    else: toks.append(dict(W[i])); i+=1
DISP={'ده':'۱۰','سی':'۳۰','پونزده':'۱۵','بیست':'۲۰'}
ch=[];p=0
for line in open('phrases.txt',encoding='utf8'):
    ws=line.replace('۶۱','۴۱').split()
    if not ws: continue
    seg=toks[p:p+len(ws)]; assert [t['w'] for t in seg]==ws,(ws,[t['w'] for t in seg])
    p+=len(ws); ch.append(seg)
assert p==len(toks)
out=[]
for k,c in enumerate(ch):
    a=c[0]['s']-0.05; b=c[-1]['e']+0.2
    if k+1<len(ch):
        n=ch[k+1][0]['s']-0.05; b=n if n-b<0.5 else min(b,n)
    out.append([round(a,3),round(b,3),' '.join(DISP.get(x['w'],x['w']) for x in c)])
open('subs.js','w').write('const S='+json.dumps(out,ensure_ascii=False)+';')
print(len(out),[o for o in out if '۴۱' in o[2]])
