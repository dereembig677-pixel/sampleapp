import json, subprocess, re, numpy as np, torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M = 'jonatasgrosman/wav2vec2-large-xlsr-53-persian'
proc = Wav2Vec2Processor.from_pretrained(M); model = Wav2Vec2ForCTC.from_pretrained(M).eval()
torch.set_num_threads(4)
vocab = proc.tokenizer.get_vocab(); blank = vocab['<pad>']; sep = vocab['|']
def load(f):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)
def norm(w):
    w = w.replace('‌', '').replace('ي', 'ی').replace('ك', 'ک')
    return ''.join(c for c in w if c in vocab and c not in '|')
def align(audio, s, e, text):
    pad = 0.25; a = max(0, int((s - pad) * 16000)); b = min(len(audio), int((e + pad) * 16000))
    x = audio[a:b]
    with torch.no_grad():
        lp = torch.log_softmax(model(proc(x, sampling_rate=16000, return_tensors='pt').input_values).logits[0], -1).numpy()
    words = [w for w in re.split(r'\s+', text.strip()) if w]
    toks, wid = [], []
    for i, w in enumerate(words):
        n = norm(w)
        if not n: n = None
        if i: toks.append(sep); wid.append(-1)
        for c in (n or ''): toks.append(vocab[c]); wid.append(i)
    T, N = lp.shape[0], len(toks)
    # CTC viterbi over extended sequence (blank, t1, blank, t2, ...)
    ext = [blank]
    for t in toks: ext += [t, blank]
    S = len(ext); NEG = -1e9
    dp = np.full((T, S), NEG); bp = np.zeros((T, S), np.int32)
    dp[0, 0] = lp[0, ext[0]]; dp[0, 1] = lp[0, ext[1]]
    for t in range(1, T):
        prev = dp[t - 1]
        c0 = prev; c1 = np.concatenate([[NEG], prev[:-1]]); c2 = np.concatenate([[NEG, NEG], prev[:-2]])
        allow2 = np.array([j >= 2 and ext[j] != blank and ext[j] != ext[j - 2] for j in range(S)])
        c2 = np.where(allow2, c2, NEG)
        st = np.stack([c0, c1, c2]); arg = st.argmax(0)
        dp[t] = st.max(0) + lp[t, ext]; bp[t] = arg
    j = S - 1 if dp[T - 1, S - 1] > dp[T - 1, S - 2] else S - 2
    path = [0] * T
    for t in range(T - 1, -1, -1):
        path[t] = j; j -= bp[t, j]
    fr = (len(x) / 16000) / T
    ws = {};
    for t, j in enumerate(path):
        if j % 2 == 1:
            k = (j - 1) // 2; w = wid[k]
            if w >= 0:
                ws.setdefault(w, [t, t]); ws[w][1] = t
    out = []
    for i, w in enumerate(words):
        if i in ws: st_, en_ = ws[i][0] * fr + a / 16000, (ws[i][1] + 1) * fr + a / 16000
        else: st_ = en_ = None
        out.append({'w': w, 's': st_, 'e': en_})
    # fill missing
    for i, o in enumerate(out):
        if o['s'] is None:
            prev_e = next((out[k]['e'] for k in range(i - 1, -1, -1) if out[k]['e']), s)
            o['s'] = o['e'] = prev_e
    return out
sc = json.load(open('script.json'))
res = {}
for key, f in [('p1', '../in/narration-part1-clean.mp3'), ('p2', '../in/narration-part2-clean.mp3')]:
    au = load(f); res[key] = []
    for s, e, text in sc[key]:
        ws = align(au, s, e, text)
        res[key].append({'s': s, 'e': e, 'text': text, 'words': ws})
        print(key, s, ' '.join(f"{w['w']}@{w['s']:.2f}" for w in ws[:6]), flush=True)
json.dump(res, open('aligned.json', 'w'), ensure_ascii=False, indent=1)
