# Cut list: raw in/out (seconds) in story order. Snapped to 25 fps.
import json
FPS=25
SEGS=[("A",5.55,12.85),("B",0.15,4.85),("C",13.95,20.15),("D",21.15,28.25),("E",29.50,30.50),
      ("F",32.05,40.50),("G",41.25,46.05),("H",47.45,49.10),("I",49.25,56.95)]
END=("END",56.95,58.40,2.4)  # video only, slowed 2x
snap=lambda x: round(x*FPS)/FPS
out=[]; t=0.0
for n,a,b in SEGS:
    a,b=snap(a),snap(b); out.append({"name":n,"in":a,"out":b,"start":round(t,3),"dur":round(b-a,3)}); t+=b-a
a,b=snap(END[1]),snap(END[2]); d=round((b-a)*END[3],3)
out.append({"name":"END","in":a,"out":b,"start":round(t,3),"dur":d,"slow":END[3]}); t+=d
al=json.load(open("aligned.json"))
words=[]
for s in al:
    for w in s["words"]:
        words.append(w)
# map raw word time to timeline time
def tl(raw):
    for s in out[:-1]:
        if s["in"]-0.05<=raw<=s["out"]+0.05: return round(s["start"]+raw-s["in"],3)
    return None
W=[]
for w in words:
    if w[0] is None: continue
    a=tl(w[0]); b=tl(w[1])
    if a is not None: W.append([a,b if b is not None else a+0.3,w[2]])
W.sort(key=lambda w:w[0])
json.dump({"fps":FPS,"total":round(t,3),"segs":out,"words":W},open("timeline.json","w"),ensure_ascii=False,indent=1)
print(round(t,2)); [print(s) for s in out]
