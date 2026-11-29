import json,numpy as np,wave
P=json.load(open('pieces.json'))
w=wave.open('a48.wav'); sr=48000; a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).reshape(-1,2).astype(np.float32)
out=[]; fr=[]; f=int(0.010*sr); ramp=np.linspace(0,1,f)[:,None]
for s,e in P:
    A,B=round(s*30),round(e*30); fr+=list(range(A,B)); c=a[A*1600:B*1600].copy(); c[:f]*=ramp; c[-f:]*=ramp[::-1]; out.append(c)
o=np.concatenate(out); np.save('voice.npy',o); json.dump(fr,open('frames.json','w'))
x=wave.open('voice.wav','wb'); x.setnchannels(2); x.setsampwidth(2); x.setframerate(sr); x.writeframes(o.astype(np.int16).tobytes()); x.close()
print(len(o)/sr, len(fr))
