import sys, json
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8")
segs, info = m.transcribe(sys.argv[1], language="fa", word_timestamps=True, beam_size=5,
  initial_prompt="دوترامس، پلتفرم آنلاین خرید و فروش نقره. نقره داره با فلزات ارزشمند دنیا رقابت می‌کنه. بدون هزینه، نه مالیات، نه اجرت، نه دردسر. وارد اپلیکیشن می‌شی. پشتیبانی ۲۴ ساعته، حفظ سرمایه، امنیت حساب کاربری.")
out=[]
for s in segs:
    out.append({"start":s.start,"end":s.end,"text":s.text,"words":[[w.start,w.end,w.word] for w in s.words]})
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text}", flush=True)
json.dump(out, open(sys.argv[2],"w"), ensure_ascii=False, indent=1)
