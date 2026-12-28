#!/usr/bin/env python3
"""Cue-sheet driven sound pass. Fixed order: whooshes -> textures -> risers/hits -> music (after the picture is approved).
  sfx.py sheet out.cues.json sheet.md [--hook-end 5.0]        review the cue sheet first
  sfx.py mix voice.wav out.cues.json mix.wav [--library DIR] [--music song.mp3|synth] [--music-db -19] [--music-under duck|aroll|all] [--spec spec.json]
                                             [--risers 5.0,21.4] [--off 3,7] [--no-sfx] [--stems DIR]
DIR may hold real sounds named like the cue sounds (whoosh.wav, ui_click-1.wav ...): they replace the synthesised ones and are aligned by their loudest frame.
Never covers the voice: every effect is held at least 6 LU under the voice around it; if the sum clips the hit is lowered, never the voice."""
import sys, json, argparse, subprocess, glob, os
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; R = np.random.default_rng(7)
def T(d): return np.arange(int(d * SR)) / SR
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [max(20, lo), min(hi, SR / 2.1)], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def sweep(d, pk, lo, hi, q=.5, shape=2.2):
    """noise whose band rises to the peak and falls after it: energy sits on the fastest frame of the move"""
    t = T(d); n = R.standard_normal(len(t)); u = np.where(t < pk, t / pk, 1 - (t - pk) / (d - pk)).clip(0, 1); out = np.zeros(len(t)); N = 14; c = np.geomspace(lo, hi, N); pos = np.log(np.interp(u ** 1.3, [0, 1], [lo, hi]))
    for f in c: out += bp(n, f * (1 - q * .4), f * (1 + q * .4)) * np.exp(-((pos - np.log(f)) / .38) ** 2)
    return out * u ** shape
def tone(f, d, dec, a=.002): t = T(d); return np.sin(2 * np.pi * f * t) * np.exp(-t / dec) * np.minimum(1, t / a)
def rev(x, d=.6, w=.25): k = R.standard_normal(int(d * SR)) * np.exp(-T(d) / (d / 5)); k = lp(k, 5000); k /= np.sqrt((k ** 2).sum()); y = fftconvolve(np.pad(x, (0, len(k))), k)[:len(x) + len(k)]; return np.pad(x, (0, len(k))) + w * y
def click(f=2400, d=.03, body=0.4): return hp(R.standard_normal(int(d * SR)), 1500) * np.exp(-T(d) / .0025) * .5 + body * tone(f, d, .005)[:int(d * SR)]
def seq(parts, d): y = np.zeros(int(d * SR)); [y.__iadd__(np.pad(p, (int(t * SR), 0))[:len(y)] if len(p) + int(t * SR) >= len(y) else np.pad(p, (int(t * SR), len(y) - len(p) - int(t * SR)))) for t, p in parts]; return y
SYN = {
 'whoosh': lambda v: sweep(.52, .24 + .02 * v, 180, 2600 + 300 * v) + .6 * lp(sweep(.52, .24, 90, 500), 400), 'whoosh_air': lambda v: hp(sweep(.6, .3, 500, 5200 + 400 * v), 350) * .8, 'whoosh_tail': lambda v: sweep(.45, .02, 200, 2400), 'swish': lambda v: hp(sweep(.24, .11, 1200, 6500 + 500 * v), 900),
 'scifi_whoosh': lambda v: rev(sweep(.8, .4, 200, 3200) + .25 * np.sin(2 * np.pi * np.cumsum(np.interp(T(.8), [0, .4, .8], [140, 620, 180])) / SR) * np.sin(np.pi * T(.8) / .8) ** 2, .7, .3),
 'ui_tick': lambda v: click(3200 + 200 * v, .02, .3), 'ui_click': lambda v: seq([(0, click(2300 + 150 * v)), (.055, click(1700) * .6)], .12), 'dull_click': lambda v: lp(seq([(0, click(700, .05, .9))], .09), 1800), 'pop': lambda v: np.sin(2 * np.pi * np.cumsum(420 + 60 * v + 520 * np.exp(-T(.11) / .02)) / SR) * np.exp(-T(.11) / .028) * np.minimum(1, T(.11) / .002),
 'ui_confirm': lambda v: rev(seq([(0, tone(880, .16, .05)), (.075, tone(1318.5, .22, .08))], .3) + .15 * seq([(0, click())], .3), .4, .18), 'notification': lambda v: rev(seq([(0, tone(1174.7, .3, .1) + .3 * tone(2349, .3, .05)), (.11, tone(1760, .4, .16) + .3 * tone(3520, .4, .06))], .55), .5, .2), 'pluck': lambda v: rev(tone(523.25, .4, .11) + .4 * tone(1046.5, .4, .05), .5, .2),
 'gears': lambda v: seq([(i * .034 + .004 * R.random(), click(1500 + 900 * R.random(), .02, .35) * (.5 + .5 * R.random())) for i in range(12)], .46), 'keyboard': lambda v: seq([(i * .085 + .02 * R.random(), lp(click(1100 + 500 * R.random(), .03, .5), 5200) * (.6 + .4 * R.random())) for i in range(9)], .85),
 'draw': lambda v: hp(bp(R.standard_normal(int(.7 * SR)), 1800, 6500) * (.6 + .4 * np.sin(2 * np.pi * 21 * T(.7))) * np.sin(np.pi * T(.7) / .7) ** .7, 1200) * .5, 'marker': lambda v: bp(R.standard_normal(int(.34 * SR)), 900, 4200) * (.7 + .3 * np.sin(2 * np.pi * 34 * T(.34))) * np.sin(np.pi * T(.34) / .34) ** .5 * .6,
 'cash': lambda v: rev(seq([(0, click(1800, .04, .6)), (.06, tone(2093, .4, .12) + .6 * tone(3136, .4, .1) + .4 * tone(4186, .4, .07)), (.13, tone(2637, .4, .14))], .6), .4, .15), 'shutter': lambda v: seq([(0, click(1300, .03, .4)), (.045, bp(R.standard_normal(int(.05 * SR)), 900, 6000) * np.exp(-T(.05) / .015)), (.085, click(900, .03, .5) * .8)], .16),
 'hit_soft': lambda v: lp(np.sin(2 * np.pi * np.cumsum(48 + 70 * np.exp(-T(.5) / .035)) / SR) * np.exp(-T(.5) / .13), 900) + .12 * lp(seq([(0, click(800))], .5), 2500), 'hit_bass': lambda v: rev(np.sin(2 * np.pi * np.cumsum(38 + 95 * np.exp(-T(1.0) / .05)) / SR) * np.exp(-T(1.0) / .28), .9, .15),
 'riser_bass': lambda v: np.sin(2 * np.pi * np.cumsum(np.geomspace(45, 190, int(1.6 * SR))) / SR) * (T(1.6) / 1.6) ** 2.4 + .5 * sweep(1.6, 1.58, 120, 1800, shape=3), 'riser_metal': lambda v: sum(np.sin(2 * np.pi * np.cumsum(np.geomspace(f, f * 2, int(1.5 * SR))) / SR) / (i + 1) for i, f in enumerate((331, 519, 787, 1181))) * (T(1.5) / 1.5) ** 3 * .6 + .5 * hp(sweep(1.5, 1.48, 1500, 7500, shape=3), 1000), 'suckback': lambda v: rev(sweep(.9, .88, 200, 4000, shape=3.5), .3, .1)}
FAM = {**{k: 'whoosh' for k in ('whoosh', 'whoosh_air', 'whoosh_tail', 'swish', 'scifi_whoosh')}, **{k: 'hit' for k in ('hit_soft', 'hit_bass', 'riser_bass', 'riser_metal', 'suckback')}}
# peak level, dBFS, with the voice peaking near -4. From the course: whoosh -12 (never above -10), textures -6..-7 for tiny clicks, risers/hits -5.
# Textures here sit lower than the number in the course because synthesised clicks are brighter than a recorded library.
LV = {'whoosh': -12, 'texture': -10, 'hit': -7}; TW = {'whoosh_tail': -7, 'swish': -5, 'whoosh_air': -3, 'ui_tick': -6, 'gears': -5, 'keyboard': -7, 'draw': -8, 'marker': -6, 'notification': -4, 'ui_confirm': -4, 'cash': -3, 'pluck': -4, 'ui_click': -2, 'riser_bass': -4, 'riser_metal': -9, 'hit_soft': -2}
db = lambda x: 10 ** (x / 20)
def load(p, ch=1): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float).copy()
def rms(x): return 10 * np.log10((x ** 2).mean() + 1e-12)
def clean(C, off=()):  # one sound per moment: when cues collide keep the stronger job
    C = [c for i, c in enumerate(C) if i not in off]; pr = {'hit': 3, 'whoosh': 2, 'texture': 1}; out = []
    for c in C:
        c['fam'] = FAM.get(c['sound'], 'texture'); near = [o for o in out if abs(o['t'] - c['t']) < .10]
        if near and max(pr[o['fam']] for o in near) >= pr[c['fam']]: continue
        rep = [o for o in out if o['sound'] == c['sound'] and 0 <= c['t'] - o['t'] < .22 and c['fam'] == 'texture']
        if len(rep) >= 1 and c['sound'] in ('gears', 'keyboard', 'draw', 'ui_confirm'): continue
        out.append(c)
    return out
def pad_bed(n):
    t = np.arange(n) / SR; y = np.zeros(n); ch = [(110, 164.8, 220, 261.6), (87.3, 130.8, 174.6, 220), (130.8, 196, 261.6, 329.6), (98, 146.8, 196, 246.9)]; bar = 4.0
    for i in range(int(n / SR / bar) + 1):
        a, b = int(i * bar * SR), min(n, int((i + 1.15) * bar * SR))
        if a >= n: break
        u = np.arange(b - a) / SR; e = np.minimum(1, u / .9) * np.minimum(1, (u[-1] - u + 1e-3) / .6); y[a:b] += sum(np.sin(2 * np.pi * f * u + k) + .4 * np.sin(2 * np.pi * f * 1.003 * u) for k, f in enumerate(ch[i % 4])) * e
        for k in range(8):
            p = tone(ch[i % 4][k % 4] * 4, .5, .12) * .35; s = a + int(k * bar / 8 * SR); y[s:s + len(p)] += p[:max(0, n - s)] if s < n else 0
    return lp(y, 3200) / 6
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('mode', choices=['sheet', 'mix', 'demo']); ap.add_argument('a'); ap.add_argument('b', nargs='?'); ap.add_argument('c', nargs='?')
    for k in ('library', 'music', 'spec', 'risers', 'off', 'stems'): ap.add_argument('--' + k)
    ap.add_argument('--hook-end', type=float); ap.add_argument('--music-db', type=float, default=-19); ap.add_argument('--music-under', default='duck', choices=['duck', 'aroll', 'all']); ap.add_argument('--no-sfx', action='store_true'); ap.add_argument('--sfx-db', type=float, default=0); o = ap.parse_args()
    if o.mode == 'demo':  # every synthesised sound as a file, for audition
        os.makedirs(o.a, exist_ok=True); from scipy.io import wavfile
        for k, f in SYN.items(): x = f(0); wavfile.write(f'{o.a}/{k}.wav', SR, (x / np.abs(x).max() * .7 * 32767).astype(np.int16))
        return print(len(SYN), 'sounds in', o.a)
    if o.mode == 'sheet':
        C = clean(json.load(open(o.a))); F = {'whoosh': 'MOVEMENT', 'texture': 'EVENT', 'hit': 'BUILD/HIT'}
        open(o.b, 'w').write('# Cue sheet\n\n| # | time | frame | kind | what happens on screen | sound | peak dBFS |\n|---|---|---|---|---|---|---|\n' + ''.join(f"| {i} | {c['t']:.2f} | {round(c['t'] * 30)} | {F[c['fam']]} | {c['what']} | {c['sound']} | {LV[c['fam']] + TW.get(c['sound'], 0)} |\n" for i, c in enumerate(C)) + '\nQuestions for the editor: which single moment is the loudest? Any sound to avoid? Which rows to drop (--off 3,7)?\n'); return print(o.b, len(C), 'cues')
    raw = load(o.a, 1); n = len(raw); voice = raw / (np.abs(raw).max() + 1e-9) * db(-4); C = clean(json.load(open(o.b)), {int(i) for i in (o.off or '').split(',') if i})
    for i, r in enumerate(float(x) for x in (o.risers or '').split(',') if x): C += [{'t': r, 'sound': 'riser_bass' if i % 2 == 0 else 'riser_metal', 'what': 'riser', 'fam': 'hit', 'end': 1}, {'t': r, 'sound': 'hit_bass', 'what': 'hit under riser', 'fam': 'hit'}]
    st = {k: np.zeros(n) for k in ('whoosh', 'texture', 'hit')}; cnt = {}; log = []
    if not o.no_sfx:
        for c in sorted(C, key=lambda c: c['t']):
            k = c['sound']; cnt[k] = cnt.get(k, -1) + 1; files = sorted(glob.glob(f"{o.library}/{k}*.*")) if o.library else []
            x = load(files[cnt[k] % len(files)]) if files else (SYN.get(k) or SYN['pop'])(cnt[k] % 3); x = x / (np.abs(x).max() + 1e-9)
            env = np.convolve(np.abs(x), np.ones(480) / 480, 'same'); pk = int(env.argmax()); at = int((c['t'] + (.05 if c['fam'] == 'whoosh' else 0)) * SR)  # the cut's fastest frames are the first two after it
            s = at - (len(x) if c.get('end') else pk if c['fam'] == 'whoosh' else int(np.argmax(np.abs(x) > .2))); g = db(LV[c['fam']] + TW.get(k, 0) + o.sfx_db); lo, hi = max(0, s), min(n, s + len(x))
            if hi <= lo: continue
            y = x[lo - s:hi - s] * g; v = voice[max(0, lo - SR // 4):hi + SR // 4]; act = v[np.abs(v) > db(-34)]
            if len(act) > 2000 and not c.get('end'):
                over = rms(y[np.abs(y) > db(-50)] if (np.abs(y) > db(-50)).any() else y) - (rms(act) - 6)
                if over > 0: y = y * db(-over)
            st[c['fam']][lo:hi] += y; log.append(f"{c['t']:7.2f} {k:14s} {20 * np.log10(np.abs(y).max() + 1e-9):6.1f} dBFS  {c['what']}")
    mus = np.zeros(n)
    if o.music:
        m = pad_bed(n) if o.music == 'synth' else load(o.music); m = np.resize(m, n) if len(m) < n else m[:n]; mus = m * db(rms(voice[np.abs(voice) > db(-34)]) + o.music_db - rms(m[np.abs(m) > 1e-5])); g = np.ones(n)
        if o.spec and o.music_under != 'all':
            S = json.load(open(o.spec))['scenes']; floor = 0 if o.music_under == 'aroll' else db(-5)
            for s in S:
                if s['type'] not in ('aroll', 'broll', 'kword', 'half') and 't0' in s: g[int(s['t0'] * SR):int(s['t1'] * SR)] = floor
            k = np.hanning(int(.36 * SR)); g = fftconvolve(np.pad(g, len(k) // 2, 'edge'), k / k.sum(), 'same').clip(0, 1)[len(k) // 2:len(k) // 2 + n]
        mus *= g; f = int(1.0 * SR); mus[-f:] *= np.linspace(1, 0, f)
    mix = voice + sum(st.values()) + mus
    if np.abs(mix).max() > db(-.5): st['hit'] *= .6; mix = voice + sum(st.values()) + mus
    if o.stems:
        os.makedirs(o.stems, exist_ok=True); from scipy.io import wavfile
        for k, v in {'voice': voice, **st, 'music': mus}.items(): wavfile.write(f'{o.stems}/{k}.wav', SR, v.astype(np.float32))
    p = ['ffmpeg', '-v', 'info', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-']; m1 = subprocess.run(p + ['-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], input=mix.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); j = json.loads(m1[m1.rindex('{'):m1.rindex('}') + 1])
    gain = -14 - float(j['input_i'])
    for _ in range(3):  # the limiter eats loudness on peaky voices: measure the result and correct
        subprocess.run(p[:2] + ['error'] + p[3:] + ['-af', f'volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=2:release=50,aresample=48000', '-ac', '2', '-c:a', 'pcm_s16le', o.c], input=mix.astype(np.float32).tobytes(), check=True)
        e = subprocess.run(['ffmpeg', '-hide_banner', '-i', o.c, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; I = float(e[e.rindex('I:') + 2:].split()[0])
        if abs(I + 14) < .3: break
        gain += min(3, -14 - I)
    print('\n'.join(log)); print(f"{len(log)} effects, gain {gain:.1f} dB -> {o.c}")
if __name__ == '__main__': main()
