#!/usr/bin/env python3
"""Shortlist clips in a long podcast. clipfinder.py words.json out.json [--min 25] [--max 75] [--top 8]
Scores windows that START on a question or a strong claim and END on a finished sentence, using signals from the lesson: question -> answer, story, contrast,
number, conclusion. It is a shortlist: read each candidate and judge hook, story and pay-off yourself before cutting."""
import argparse, json, re
ap = argparse.ArgumentParser(); ap.add_argument('words'); ap.add_argument('out'); ap.add_argument('--min', type=float, default=25); ap.add_argument('--max', type=float, default=75); ap.add_argument('--top', type=int, default=8); a = ap.parse_args()
W = json.load(open(a.words))['words']; S = [[0]]
if not W: raise SystemExit('no words in ' + a.words)
for i in range(1, len(W)): S.append([i]) if re.search(r'[.?!؟]$', W[i-1]['w']) else S[-1].append(i)
T = [' '.join(W[k]['w'] for k in s) for s in S]; has = lambda p, t: len(re.findall(p, t.lower()))
Q = r'\?|؟'; CON = r"\b(but|however|not because|the truth|instead|actually|most people|nobody|everyone)\b|ولی|اما|برعکس|هیچ‌?کس|همه"; ST = r"\b(when i|i was|one day|years ago|my (first|dad|mom|friend)|remember|story|told me)\b|یه روز|یادمه|سال پیش|داستان"; VAL = r"\b(because|the reason|that'?s why|step|key|secret|should|means|if you)\b|چون|دلیل|یعنی|باید|اگه"; END = r"\b(that'?s (it|why|how)|so |in the end|and that|period)\b|پس|همین|در نهایت"; WEAK = r"^(and|so|yeah|um|uh|like|right|okay|it|that|he|she|they)\b|^(و|بعد|آره|خب)"
C = []
for i in range(len(S)):
    for j in range(i, len(S)):
        d = W[S[j][-1]]['e'] - W[S[i][0]]['s']
        if d > a.max: break
        if d < a.min: continue
        body = ' '.join(T[i:j+1]); r = {'opens on question': 3 * bool(has(Q, T[i])), 'opens on contrast': 2 * bool(has(CON, T[i])), 'story': min(3, 1.5 * has(ST, body)), 'explains': min(3, .7 * has(VAL, body)), 'number': min(1.5, .5 * has(r'\d', body)), 'ends closed': 1.5 * bool(has(END, T[j])), 'weak first word': -2 * bool(re.match(WEAK, T[i].lower())), 'ends on question': -3 * bool(has(Q, T[j])), 'length': -abs(d - 45) / 25}
        C.append({'score': round(sum(r.values()), 2), 'start': W[S[i][0]]['s'], 'end': W[S[j][-1]]['e'], 'words': [S[i][0], S[j][-1]], 'why': {k: round(v, 1) for k, v in r.items() if abs(v) > .2}, 'first': T[i], 'last': T[j]})
C.sort(key=lambda c: -c['score']); keep = []
for c in C:
    if all(min(c['end'], k['end']) - max(c['start'], k['start']) < .4 * min(c['end'] - c['start'], k['end'] - k['start']) for k in keep): keep.append(c)
    if len(keep) == a.top: break
json.dump(keep, open(a.out, 'w'), ensure_ascii=False, indent=1)
for k in keep: print(f"{k['score']:5.1f}  {k['start']:7.1f}-{k['end']:7.1f}  {k['first'][:70]} ... {k['last'][-50:]}")
print(len(keep), 'candidates' if keep else 'candidates: lower --min or check the punctuation of the transcript')
