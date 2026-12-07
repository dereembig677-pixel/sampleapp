import sys, json, glob, os
from faster_whisper import WhisperModel
S=sys.argv[1]
m=WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
for w in sorted(glob.glob(S+"/audio/*.wav")):
    b=os.path.basename(w)[:-4]; out=f"{S}/tx/{b}.json"
    if os.path.exists(out): continue
    segs,info=m.transcribe(w, language="fa", word_timestamps=True, vad_filter=True, beam_size=5,
        initial_prompt="سلام دوستان، امروز در این ویدیو با هم می‌ریم")
    res=[{"start":s.start,"end":s.end,"text":s.text,"words":[{"w":x.word,"s":x.start,"e":x.end,"p":x.probability} for x in s.words]} for s in segs]
    json.dump(res, open(out,"w"), ensure_ascii=False, indent=1)
    print(b, " | ".join(f"[{r['start']:.1f}-{r['end']:.1f}] {r['text']}" for r in res), flush=True)
