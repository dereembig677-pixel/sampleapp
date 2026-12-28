#!/usr/bin/env python3
"""Tight cut from a word transcript: removes silences and repeated takes, keeps the LAST complete take.
cut.py raw.mp4 words.json out.mp4 [--pad 0.03] [--gap 0.25] [--keep "12-40,55-90"] [--drop "3-9"] [--list]
Joseph's settings: 20-30 ms padding. --gap = the pause length that is left alone inside a sentence (raise it for calm speakers).
Writes out.words.json (times in the new cut) and out.edl.json. Always listen to every join."""
import argparse, json, re, subprocess, difflib
ap = argparse.ArgumentParser(); [ap.add_argument(x) for x in ('raw', 'words', 'out')]
ap.add_argument('--pad', type=float, default=.03); ap.add_argument('--gap', type=float, default=.25); ap.add_argument('--keep'); ap.add_argument('--drop'); ap.add_argument('--no-retakes', action='store_true'); ap.add_argument('--list', action='store_true'); ap.add_argument('--fps', type=int, default=30)
a = ap.parse_args(); D = json.load(open(a.words)); W = D['words'] if isinstance(D, dict) else D
rng = lambda s: {i for p in s.split(',') for i in range(int(p.split('-')[0]), int(p.split('-')[-1]) + 1)}
norm = lambda w: re.sub(r"[^\w\u0600-\u06FF']", '', w['w'].lower().replace('\u200c', ''))
ph = [[0]]
for i in range(1, len(W)):
    (ph.append([i]) if W[i]['s'] - W[i-1]['e'] > .45 or re.search(r'[.?!؟]$', W[i-1]['w']) else ph[-1].append(i))
drop, why = set(), []
if not a.no_retakes:
    for i, p in enumerate(ph):
        A = [norm(W[k]) for k in p]
        for q in ph[i+1:i+4]:
            B = [norm(W[k]) for k in q]; n = min(len(A), len(B))
            if n < 2: continue
            r = difflib.SequenceMatcher(None, A[:n], B[:n]).ratio()
            # an earlier attempt = same opening words, said again soon after, and the later one is at least as long
            if r >= (.9 if n < 4 else .7) and A[:2] == B[:2] and len(B) >= len(A) * .8:
                drop |= set(p); why.append(f"retake: '{' '.join(W[k]['w'] for k in p)}' -> kept later take"); break
if a.drop: drop |= rng(a.drop)
keep = [i for i in range(len(W)) if i not in drop and (not a.keep or i in rng(a.keep))]
seg = []
for i in keep:
    if seg and i == seg[-1][1] + 1 and W[i]['s'] - W[i-1]['e'] <= a.gap: seg[-1][1] = i
    else: seg.append([i, i])
f = 1 / a.fps; E = []; last = 0
for s, e in seg:
    lo = max(last, W[s]['s'] - a.pad); hi = W[e]['e'] + a.pad
    if e + 1 < len(W): hi = min(hi, max(W[e]['e'], W[e+1]['s'] - .005))
    lo = int(lo / f) * f; hi = (int(hi / f) + 1) * f  # whole frames, so picture and sound never drift
    lo = max(lo, last); E.append((lo, hi, s, e)); last = hi
nw, t = [], 0
for lo, hi, s, e in E:
    nw += [{**W[k], 's': round(t + max(0, W[k]['s'] - lo), 3), 'e': round(t + min(hi - lo, W[k]['e'] - lo), 3)} for k in range(s, e + 1)]; t += hi - lo
print('\n'.join(why)); print(f'{len(E)} pieces, {t:.2f} s')
if a.list: print('\n'.join(f"{lo:7.2f}-{hi:7.2f}  {' '.join(W[k]['w'] for k in range(s, e+1))}" for lo, hi, s, e in E)); raise SystemExit
has_v = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=index', '-of', 'csv=p=0', a.raw], capture_output=True, text=True).stdout.strip()
fc = ''.join((f"[0:v]fps={a.fps},trim={lo:.5f}:{hi:.5f},setpts=PTS-STARTPTS[v{i}];" if has_v else '') + f"[0:a]atrim={lo:.5f}:{hi:.5f},asetpts=PTS-STARTPTS,afade=t=in:d=0.006,afade=t=out:st={hi-lo-.006:.5f}:d=0.006[a{i}];" for i, (lo, hi, _, _) in enumerate(E))
fc += ''.join((f'[v{i}]' if has_v else '') + f'[a{i}]' for i in range(len(E))) + f"concat=n={len(E)}:v={1 if has_v else 0}:a=1{'[v]' if has_v else ''}[a]"
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.raw, '-filter_complex', fc, *(['-map', '[v]', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p'] if has_v else []), '-map', '[a]', *(['-c:a', 'aac', '-b:a', '256k'] if has_v else []), a.out], check=True)
stem = a.out.rsplit('.', 1)[0]; json.dump({'lang': D.get('lang', 'en') if isinstance(D, dict) else 'en', 'words': nw}, open(stem + '.words.json', 'w'), ensure_ascii=False, indent=0); json.dump([{'in': lo, 'out': hi, 'words': [s, e]} for lo, hi, s, e in E], open(stem + '.edl.json', 'w'))
