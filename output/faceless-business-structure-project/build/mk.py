import sys, re, json, urllib.request
def search(q, kind="video"):
    url = f"https://mixkit.co/free-stock-video/{q}/" if kind=="video" else f"https://mixkit.co/free-sound-effects/{q}/"
    import subprocess
    try: h = subprocess.run(["curl","-s","-m","25",url],capture_output=True,text=True).stdout
    except Exception as e: return []
    out=[]
    for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h, re.S):
        try: d=json.loads(m.group(1))
        except: continue
        def walk(x):
            if isinstance(x,dict):
                if x.get("@type") in ("VideoObject","AudioObject") and x.get("contentUrl"): out.append((x["contentUrl"],x.get("name",""),x.get("duration","")))
                for v in x.values(): walk(v)
            elif isinstance(x,list):
                for v in x: walk(v)
        walk(d)
    if kind!="video" and not out:
        for m in re.finditer(r'preview-url-value="(https://assets\.mixkit\.co/[^"]+\.mp3)".*?item-grid-card__title">\s*(.*?)\s*</h2>.*?duration">\s*([\d:]+)', h, re.S):
            out.append(m.groups())
    return out
kind = sys.argv[1]
for q in sys.argv[2:]:
    for u,n,d in search(q,kind): print(q,"|",u,"|",n,"|",d)
