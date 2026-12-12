# Cut list: raw in/out (seconds) in story order. Snapped to 25 fps.
import json
FPS=25
SEGS=[("A",4.78,11.92),("B",0.20,4.78),("C",12.12,18.40),("D",18.60,25.76),("E",25.86,26.92),
      ("F",26.92,35.40),("G",35.92,40.80),("H",40.80,40.80),("I",40.80,48.40)]
END=("END",47.30,48.40,3.0)  # video only, slowed 3x under the blurred end card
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
        if s["out"]>s["in"] and s["in"]-0.05<=raw<=s["out"]+0.05: return round(s["start"]+raw-s["in"],3)
    return None
W=[]
for w in words:
    if w[0] is None: continue
    a=tl(w[0]); b=tl(w[1])
    if a is not None: W.append([a,b if b is not None else a+0.3,w[2]])
W.sort(key=lambda w:w[0])
json.dump({"fps":FPS,"total":round(t,3),"segs":out,"words":W},open("timeline.json","w"),ensure_ascii=False,indent=1)
print(round(t,2)); [print(s) for s in out]
