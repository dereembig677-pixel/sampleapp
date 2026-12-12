# Put the real app recording into the 3D phone.
# usage: python3 add_screens.py recording.mp4 splash=0:1.5 home=2:6 buy=10:18 sell=20:25
# Each name=start:end (seconds in the recording) becomes screens/<name>/00001.jpg... at 25 fps,
# cropped to the phone screen aspect (370x800), and screens.js is rewritten. Then re-render.
import sys, subprocess, os, json
rec=sys.argv[1]; cfg={}
# app recording is 720x1280 with black side bars and a browser toolbar at the bottom: keep the app area
CROP=os.environ.get("CROP","crop=560:1212:80:0")
for arg in sys.argv[2:]:
    n,r=arg.split("="); d=f"screens/{n}"
    os.makedirs(d,exist_ok=True); [os.remove(os.path.join(d,f)) for f in os.listdir(d)]
    k=1
    for part in r.split("+"):   # several ranges are joined in order
        a,b=map(float,part.split(":"))
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(a),"-t",str(b-a),"-i",rec,"-vf",
          f"fps=25,{CROP},scale=740:1600:force_original_aspect_ratio=increase,crop=740:1600","-q:v","2","-start_number",str(k),f"{d}/%05d.jpg"],check=True)
        k=len(os.listdir(d))+1
    cfg[n]={"dir":d,"fps":25,"frames":len(os.listdir(d)),"at":None}
# start each recording clip when its screen first appears on the phone (times from keys.json)
k=json.load(open("keys.json")); K,S=k["K"],k["S"]
starts={"splash":S["B"],"home":[K["bTitle"]+0.6,S["D"],S["I"]+0.4],"buy":S["F"],"sell":K["spin"]+0.33}
for n in cfg: cfg[n]["at"]=starts.get(n,0)
full={n:cfg.get(n) for n in ["splash","home","buy","sell"]}
open("screens.js","w").write("window.SCREENS="+json.dumps(full)+";")
print(full)
