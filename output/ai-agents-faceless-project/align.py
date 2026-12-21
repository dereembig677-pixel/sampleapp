"""CTC forced alignment of corrected Persian text to the voiceover.
usage: python3 -I align.py audio.wav lines.json out.json
lines.json: [{"s":start,"e":end,"text":"...corrected words..."}] (rough times from Whisper)
Each word gets exact start/end from wav2vec2-large-xlsr-53-persian (Viterbi over CTC posteriors).
Latin words (brand names) are aligned through a Persian phonetic spelling in PHON."""
import sys, json, re
import numpy as np, torch, wave
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor

PHON = {"claude": "کلود", "desktop": "دسکتاپ", "chatgpt": "چت جی پی تی", "hermes": "هرمس", "openclaw": "اوپن کلاو",
        "manus": "مانوس", "gemini": "جمینای", "agent": "ایجنت", "cowork": "کوورک", "code": "کود", "codex": "کودکس",
        "chat": "چت", "work": "ورک", "openai": "اوپن ای آی", "meta": "متا", "google": "گوگل", "gmail": "جیمیل",
        "docs": "داکس", "sheets": "شیتس", "wsl": "دبلیو اس ال", "api": "ای پی آی", "pro": "پرو", "max": "مکس",
        "linux": "لینوکس", "windows": "ویندوز", "mac": "مک", "telegram": "تلگرام", "whatsapp": "واتساپ",
        "discord": "دیسکورد", "excel": "اکسل", "agent's": "ایجنت", "ai": "ای آی", "plus": "پلاس", "x": "ایکس", "spark": "اسپارک", "classic": "کلاسیک", "skill": "اسکیل", "sheets": "شیتس"}
NUM = {"۰":"0","۱":"1","۲":"2","۳":"3","۴":"4","۵":"5","۶":"6","۷":"7","۸":"8","۹":"9"}

NUMW = {"۲۰": "بیست", "۲۴": "بیست و چهار"}
def norm_word(w, vocab):
    w = w.replace("\u200c", "")
    for k, v in NUMW.items(): w = w.replace(k, " " + v + " ")
    w = re.sub(r"[A-Za-z']+", lambda m: " " + PHON.get(m.group(0).lower(), "") + " ", w)
    s = w.replace("ي", "ی").replace("ك", "ک").replace("ۀ", "ه").replace("ة", "ه").replace("أ", "ا")
    s = "".join(c for c in s if c in vocab or c == " ")
    return re.sub(r"\s+", " ", s).strip()

def main(audio, lines_p, out_p):
    proc = Wav2Vec2Processor.from_pretrained("jonatasgrosman/wav2vec2-large-xlsr-53-persian")
    model = Wav2Vec2ForCTC.from_pretrained("jonatasgrosman/wav2vec2-large-xlsr-53-persian").eval()
    vocab = proc.tokenizer.get_vocab(); blank = vocab["<pad>"]; sep = vocab["|"]
    wf = wave.open(audio); sr = wf.getframerate(); assert sr == 16000
    wav = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    if wav.ndim > 1: wav = wav.mean(1)
    lines = json.load(open(lines_p)); out = []
    for li, L in enumerate(lines):
        s0 = max(0, L.get("lo", L["s"] - 0.35)); e0 = min(len(wav) / sr, L.get("hi", L["e"] + 0.35))
        chunk = wav[int(s0 * sr):int(e0 * sr)].astype(np.float32)
        with torch.no_grad():
            iv = proc(chunk, sampling_rate=16000, return_tensors="pt").input_values
            lp = torch.log_softmax(model(iv).logits[0], -1).numpy()
        T = lp.shape[0]; fdur = (e0 - s0) / T
        words = L["text"].split()
        toks, owner = [], []
        for wi, w in enumerate(words):
            nw = norm_word(w, vocab).replace(" ", "|")
            for c in nw:
                toks.append(vocab[c]); owner.append(wi)
            if wi < len(words) - 1:
                toks.append(sep); owner.append(-1)
        # Viterbi over CTC lattice with blanks
        ext = [blank]; eo = [-1]
        for t_, o in zip(toks, owner): ext += [t_, blank]; eo += [o, -1]
        S = len(ext); NEG = -1e9
        dp = np.full((T, S), NEG); bp = np.zeros((T, S), dtype=np.int32)
        dp[0, 0] = lp[0, ext[0]]
        if S > 1: dp[0, 1] = lp[0, ext[1]]
        allow2 = np.array([j >= 2 and ext[j] != blank and ext[j] != ext[j - 2] for j in range(S)])
        for t in range(1, T):
            prev = dp[t - 1]
            c0 = prev
            c1 = np.concatenate([[NEG], prev[:-1]])
            c2 = np.concatenate([[NEG, NEG], prev[:-2]])
            c2 = np.where(allow2, c2, NEG)
            stack = np.stack([c0, c1, c2]); arg = stack.argmax(0)
            dp[t] = stack.max(0) + lp[t, ext]; bp[t] = arg
        j = S - 1 if S < 2 or dp[T - 1, S - 1] >= dp[T - 1, S - 2] else S - 2
        path = []
        for t in range(T - 1, -1, -1):
            path.append((t, j)); j -= bp[t, j]
        path.reverse()
        ws = {}
        for t, j in path:
            o = eo[j]
            if o >= 0 and ext[j] != blank:
                a = ws.setdefault(o, [t, t]); a[1] = t
        res = []
        for wi, w in enumerate(words):
            if wi in ws:
                res.append({"t": w, "s": round(s0 + ws[wi][0] * fdur, 3), "e": round(s0 + (ws[wi][1] + 1) * fdur, 3)})
            else:
                res.append({"t": w, "s": None, "e": None})
        # fill gaps for words with no aligned chars
        for i, r in enumerate(res):
            if r["s"] is None:
                pe = res[i - 1]["e"] if i else s0
                nx = next((x["s"] for x in res[i + 1:] if x["s"] is not None), e0)
                r["s"], r["e"] = pe, min(nx, pe + 0.3)
        out.append({"id": L.get("id", li), "words": res})
        print(li, " ".join(f'{r["t"]}@{r["s"]:.2f}' for r in res[:4]), flush=True)
    json.dump(out, open(out_p, "w"), ensure_ascii=False, indent=0)

if __name__ == "__main__":
    main(*sys.argv[1:4])
