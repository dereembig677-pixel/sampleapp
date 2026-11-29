import sys, json, time
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
segs, info = m.transcribe(sys.argv[1], beam_size=1, vad_filter=True,
    condition_on_previous_text=False, initial_prompt="Podcast conversation about health, longevity, business, Superpower.")
t0=time.time()
with open(sys.argv[2], "w") as f:
    for s in segs:
        f.write(json.dumps({"s":round(s.start,2),"e":round(s.end,2),"t":s.text.strip()}, ensure_ascii=False)+"\n"); f.flush()
print("done", time.time()-t0)
