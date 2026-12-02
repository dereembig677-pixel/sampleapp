import sys, json, glob, os
from faster_whisper import WhisperModel
src, out = sys.argv[1], sys.argv[2]
m = WhisperModel("medium.en", device="cpu", compute_type="int8", cpu_threads=4)
for f in sorted(glob.glob(os.path.join(src, "*.mp4"))):
    n = os.path.basename(f)[:-4]
    if os.path.exists(f"{out}/{n}.words.json"): continue
    segs, _ = m.transcribe(f, word_timestamps=True, vad_filter=False, beam_size=5,
        initial_prompt="Short-form video editing, Instagram reels, Claude, Premiere, After Effects, viral edits, clients.")
    words, lines = [], []
    for s in segs:
        lines.append(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text.strip()}")
        for w in s.words: words.append({"w": w.word.strip(), "s": round(w.start,2), "e": round(w.end,2)})
    json.dump(words, open(f"{out}/{n}.words.json","w"), indent=0)
    open(f"{out}/{n}.transcript.txt","w").write("\n".join(lines)+"\n")
    print(n, len(words), flush=True)
