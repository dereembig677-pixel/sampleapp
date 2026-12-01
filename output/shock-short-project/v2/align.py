# CTC forced alignment (wav2vec2 Persian) of the corrected transcript on the demucs vocal stems.
# usage: python3 align.py <transcript.json> <voc1.wav> <voc2.wav> <out words.json>
import json, sys, wave, numpy as np, torch
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
M = 'jonatasgrosman/wav2vec2-large-xlsr-53-persian'
proc = Wav2Vec2Processor.from_pretrained(M); model = Wav2Vec2ForCTC.from_pretrained(M).eval()
SR = 16000; AUD = {}
for k, f in ((1, sys.argv[2]), (2, sys.argv[3])):
    w = wave.open(f); AUD[k] = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
vocab = proc.tokenizer.get_vocab(); blank = proc.tokenizer.pad_token_id; SEP = vocab['|']
def norm(s):
    s = s.replace('‌', '').replace('ي', 'ی').replace('ك', 'ک').replace('+', ' ')
    return ''.join(ch for ch in s if ch in vocab or ch == ' ')
def viterbi(lp, toks):
    T = lp.shape[0]; S = 2 * len(toks) + 1
    ext = np.array([blank if s % 2 == 0 else toks[s // 2] for s in range(S)])
    skip = np.zeros(S, bool); skip[3::2] = ext[3::2] != ext[1:-2:2]
    dp = np.full(S, -1e9); dp[0] = lp[0, ext[0]]; dp[1] = lp[0, ext[1]]; bp = np.zeros((T, S), np.int32)
    idx = np.arange(S)
    for t in range(1, T):
        c0 = dp; c1 = np.concatenate([[-1e9], dp[:-1]]); c2 = np.where(skip, np.concatenate([[-1e9, -1e9], dp[:-2]]), -1e9)
        stack = np.stack([c0, c1, c2]); k = stack.argmax(0)
        dp = stack[k, idx] + lp[t, ext]; bp[t] = idx - k
    s = S - 1 if dp[S - 1] > dp[S - 2] else S - 2; path = [0] * T
    for t in range(T - 1, -1, -1): path[t] = s; s = bp[t, s]
    return path
out = []
segs = json.load(open(sys.argv[1]))['segs']
for si, (clip, a, b, text) in enumerate(segs):
    seg = AUD[clip][int(a * SR):int(b * SR)]
    inp = proc(seg, sampling_rate=SR, return_tensors='pt').input_values
    with torch.no_grad(): lp = torch.log_softmax(model(inp).logits[0], -1).numpy()
    fdur = (len(seg) / SR) / lp.shape[0]
    entries = []
    for tok in text.split(' '):
        disp, al = tok.split('=', 1) if '=' in tok else (tok, tok)
        entries.append((disp, norm(al.replace('!', '').replace('؟', '').replace('…', '').replace('،', '')).split()))
    toks, widx = [], []
    for i, (d, parts) in enumerate(entries):
        for p in parts:
            if toks: toks.append(SEP); widx.append(-1)
            for ch in p: toks.append(vocab[ch]); widx.append(i)
    path = viterbi(lp, toks); first, last = {}, {}
    for t, s in enumerate(path):
        if s % 2 == 1 and widx[s // 2] >= 0: first.setdefault(widx[s // 2], t); last[widx[s // 2]] = t
    for i, (d, parts) in enumerate(entries):
        if i in first:
            out.append(dict(w=d, s=round(a + first[i] * fdur, 3), e=round(a + (last[i] + 1) * fdur, 3), seg=si, clip=clip, hidden=d == '-'))
    print(f'{si:2d} c{clip} ' + ' '.join(f"{x['w']}[{x['s']:.2f}]" for x in out if x['seg'] == si), flush=True)
json.dump(out, open(sys.argv[4], 'w'), ensure_ascii=False, indent=0)
