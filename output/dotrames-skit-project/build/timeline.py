import json
FPS=25
SEGS=[("A",0.40,7.40),("B",7.60,11.60),("C",12.04,12.84),("D",13.44,18.84)]
END=("END",18.84,20.32,2.4)   # video only, slowed under the blurred end card
snap=lambda x: round(x*FPS)/FPS
out=[]; t=0.0
for n,a,b in SEGS:
    a,b=snap(a),snap(b); out.append({"name":n,"in":a,"out":b,"start":round(t,3),"dur":round(b-a,3)}); t+=b-a
a,b=snap(END[1]),snap(END[2]); d=round((b-a)*END[3],3)
out.append({"name":"END","in":a,"out":b,"start":round(t,3),"dur":d,"slow":END[3]}); t+=d
def tl(raw):
    for s in out[:-1]:
        if s["in"]-0.05<=raw<=s["out"]+0.05: return round(s["start"]+raw-s["in"],3)
W=[]
for s in json.load(open("aligned.json")):
    for w in s["words"]:
        if w[0] is None: continue
        a=tl(w[0])
        if a is not None: W.append([a,tl(w[1]) or a+0.3,w[2]])
W.sort(key=lambda w:w[0])
json.dump({"fps":FPS,"total":round(t,3),"segs":out,"words":W},open("timeline.json","w"),ensure_ascii=False,indent=1)
open("timeline.js","w").write("window.TL="+json.dumps({"fps":FPS,"total":round(t,3),"segs":out,"words":W},ensure_ascii=False)+";")
print(round(t,2)); [print(s) for s in out]
