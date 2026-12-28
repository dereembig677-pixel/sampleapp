import json, re, subprocess, os
WK = os.path.dirname(os.path.abspath(__file__)); PJ = os.path.join(WK, '..', 'project')
cm = json.load(open(f'{WK}/cutmap.json')); al = json.load(open(f'{WK}/aligned.json'))
GAP12 = 0.2  # breath between part 1 and part 2
SPEED = 1.06  # v4: slightly faster narration (pitch kept)
COLD_SEG = 29  # v4: "in this video, 3 things..." opens the video as a cold open
REMOVE = {'p1': [13, 14, 15, 18, 22, 23, 24, 25], 'p2': []}  # v4: shorter intro
REMOVE_RAW = {'p2': [[170.9, 172.2], [176.4, 177.85]]}  # v5: a stumble and a stray word that are not in the script
TITLE_HOLD = 1.5  # title sting after the cold open
# trim trailing silence of part 1 and leading silence of part 2
_e1 = al['p1'][-1]['words'][-1]['e'] + 0.18; _s2 = al['p2'][0]['words'][0]['s'] - 0.12
cm['parts'][1]['keep'] = [[max(a, _s2), b] for a, b in cm['parts'][1]['keep'] if b > _s2 + 0.02]
cm['parts'][0]['keep'] = [[a, min(b, _e1)] for a, b in cm['parts'][0]['keep'] if a < _e1 - 0.02]
def fs(key, i): return al[key][i]['words'][0]['s']
def le(key, i): return al[key][i]['words'][-1]['e']
def subtract(keep, a, b):
    out = []
    for x, y in keep:
        if y <= a or x >= b: out.append([x, y]); continue
        if x < a: out.append([x, a])
        if y > b: out.append([b, y])
    return [k for k in out if k[1] - k[0] > 0.02]
def intersect(keep, a, b): return [[max(x, a), min(y, b)] for x, y in keep if min(y, b) - max(x, a) > 0.02]
k1 = cm['parts'][0]['keep']; k2 = cm['parts'][1]['keep']
cold = intersect(k1, fs('p1', COLD_SEG) - 0.04, min(le('p1', COLD_SEG) + 0.15, fs('p1', COLD_SEG + 1) - 0.06))
main1 = subtract(k1, fs('p1', COLD_SEG) - 0.05, fs('p1', COLD_SEG + 1) - 0.05)
for i in REMOVE['p1']: main1 = subtract(main1, fs('p1', i) - 0.05, fs('p1', i + 1) - 0.05)
main2 = k2
for i in REMOVE['p2']: main2 = subtract(main2, fs('p2', i) - 0.05, fs('p2', i + 1) - 0.05)
for a_, b_ in REMOVE_RAW['p2']: main2 = subtract(main2, a_, b_)
pieces = [{'key': 'p1', 'file': cm['parts'][0]['file'], 'keep': cold}, {'key': 'p1', 'file': cm['parts'][0]['file'], 'keep': main1},
          {'key': 'p2', 'file': cm['parts'][1]['file'], 'keep': main2}]
o = 0.35
for j, P in enumerate(pieces):
    P['off'] = round(o, 4); o += sum(b - a for a, b in P['keep']) / SPEED + (TITLE_HOLD if j == 0 else GAP12)
TOTAL_SPEECH = o - GAP12
offs = {'p1': pieces[1]['off'], 'p2': pieces[2]['off']}
def M(key, t):
    P = pieces[0] if key == 'p1' and cold[0][0] - 0.01 <= t <= cold[-1][1] + 0.01 else pieces[1] if key == 'p1' else pieces[2]
    acc = 0
    for a, b in P['keep']:
        if t < a: return P['off'] + acc / SPEED
        if t <= b: return P['off'] + (acc + t - a) / SPEED
        acc += b - a
    return P['off'] + acc / SPEED
for key in al:
    for i, seg in enumerate(al[key]):
        seg['cut'] = i in REMOVE[key]
        seg['S'] = M(key, seg['words'][0]['s']); seg['E'] = M(key, seg['words'][-1]['e'])
        for w in seg['words']: w['S'] = M(key, w['s']); w['E'] = M(key, w['e'])
def seg(key, i): return al[key][i]
def W(key, i, sub, occ=0):
    n = 0
    for w in al[key][i]['words']:
        if sub in w['w']:
            if n == occ: return round(w['S'], 3)
            n += 1
    raise KeyError((key, i, sub))
def S(key, i): return round(al[key][i]['S'], 3)
def E(key, i): return round(al[key][i]['E'], 3)
def toks(key, i, gold=(), key_words=(), bold=(), sub=None):
    out = []
    for w in al[key][i]['words']:
        txt = w['w'].strip('،.؟?!:«»')
        if not txt: continue
        st = 'n'
        if any(k in txt for k in key_words): st = 'k'
        elif any(g in txt for g in gold): st = 'g'
        elif any(b in txt for b in bold): st = 'b'
        out.append({'w': txt + ('؟' if '؟' in w['w'] else ''), 's': round(w['S'], 3), 'style': st})
    return out
def T(text, t0, style='n', step=0.18):  # manual tokens
    return [{'w': w, 's': round(t0 + k * step, 3), 'style': style} for k, w in enumerate(text.split())]
# ---------- captions: 2–5 word lines by meaning ----------
HL = ['بوگاتی', 'هیچی', 'پادکست', 'جرقه', 'خاموش', 'اینفلوئنسر', 'پول', 'وایرال', 'سطحی', 'میلیارد', 'چرخه', 'ساده', 'شعار', 'متخصص', 'عمیق', 'دیجیتال', 'سنتی',
      'ارزش', 'کسب‌وکار', 'بیزینس', 'پنج', 'بازاریابی', 'فروش', 'تامنیل', 'تایتل', 'کیفیت', 'مالی', 'سود', 'سؤال', 'حرفه', 'انگیزه', 'سه‌ساعته', 'هوبرمن', 'کامنت',
      'سابسکرایب', 'وجود', 'انتخاب', 'تحویل', 'هیجان‌زده', 'روراست', 'نیاز', 'رشد', 'یوتیوب', 'اسپانسر', 'تیم', 'خالی', 'کجای']
caps = []
for key in ['p1', 'p2']:
    for seg_ in al[key]:
        if seg_.get('cut'): continue
        ws = [w for w in seg_['words'] if w['w'].strip('،.؟?!:')]
        line = []
        for k, w in enumerate(ws):
            line.append(w)
            brk = any(p in w['w'] for p in '،.؟?!:') or len(line) >= 4
            nxt_gap = (ws[k + 1]['S'] - w['E']) if k + 1 < len(ws) else 9
            if brk or nxt_gap > 0.35 or k == len(ws) - 1:
                if len(line) == 1 and caps and k == len(ws) - 1 and line[0]['S'] - caps[-1]['e'] < 0.2 and len(caps[-1]['tokens']) < 5 and caps[-1].get('seg') == id(seg_):
                    caps[-1]['tokens'].append({'w': line[0]['w'].strip('،.:'), 's': round(line[0]['S'], 3), 'style': 'g' if any(h in line[0]['w'] for h in HL) else 'n'})
                    caps[-1]['e'] = round(line[0]['E'], 3)
                else:
                    tk = [{'w': x['w'].strip('،.:'), 's': round(x['S'], 3), 'style': 'g' if any(h in x['w'] for h in HL) else 'n'} for x in line]
                    # only one gold per line
                    seen = False
                    for x in tk:
                        if x['style'] == 'g':
                            if seen: x['style'] = 'n'
                            seen = True
                    caps.append({'s': round(line[0]['S'], 3), 'e': round(line[-1]['E'], 3), 'tokens': tk, 'seg': id(seg_)})
                line = []
for i in range(len(caps) - 1):  # hold until next line if the gap is short, hide in pauses
    if caps[i + 1]['s'] - caps[i]['e'] < 0.45: caps[i]['e'] = caps[i + 1]['s'] - 0.04
    else: caps[i]['e'] += 0.2
for c in caps: c.pop('seg', None)

# ---------- scenes ----------
sc = []
def add(**k): sc.append(k); return k
p1, p2 = 'p1', 'p2'
END = TOTAL_SPEECH
# ===== COLD OPEN (v4): the promise first =====
c0 = S(p1, 29); c1 = E(p1, 29)
add(type='blocks', s=c0 - 0.3, e=c0 + 1.25, y=700, foundAt=c0 + 0.6)
add(type='branch', s=c0 + 1.05, e=c0 + 2.45, y=230, root='کسب‌وکار', items=[dict(p, at=round(c0 + 1.15 + k * 0.12, 3)) for k, p in enumerate([{'num': '۱', 't': 'ساختن ارزش'}, {'num': '۲', 't': 'بازاریابی'}, {'num': '۳', 't': 'فروش'}, {'num': '۴', 't': 'ارائه‌ی ارزش'}, {'num': '۵', 't': 'مدیریت مالی'}])])
add(type='rain', s=c0 + 2.3, e=c1 + 0.35)
add(type='card', s=c0 + 2.25, e=c1 + 0.3, clip='47005', frames=240, full=True)
add(type='kinetic', s=c1 - 0.2, e=S(p1, 0) - 0.1, y=500, size=130, kicker='به زبون ساده، بدون شعار', tokens=T('ساختار یه کسب‌وکار', c1 - 0.05, 'k', 0.14), hideCap=True, sfx='impact', riser=True)
# ===== HOOK: midnight scrolling, told with motion (no text walls) =====
add(type='clock', s=S(p1, 0) - 0.2, e=S(p1, 1) - 0.1, frm=0, to=12, x=1480, y=330)
sc[-1]['from'] = 4
phone_items = [{'clip': '2948', 'frames': 240}, {'clip': '41278', 'frames': 240}, {'clip': '63', 'frames': 240, 'caption': 'پارسال هیچی نداشتم…'}, {'clip': '35540', 'frames': 240, 'caption': 'امسال بوگاتی خریدم!'}]
add(type='phone', s=S(p1, 0) - 0.1, e=W(p1, 3, 'کنار') + 1.0, x=960, y=560, push=1.25, items=phone_items,
    swipes=[W(p1, 0, 'بالا'), W(p1, 0, 'پایین'), W(p1, 1, 'امسال') - 0.2], downAt=W(p1, 3, 'گوشی'), offAt=W(p1, 3, 'گوشی') - 0.1)
add(type='iconpop', s=W(p1, 1, 'پارسال') - 0.1, e=E(p1, 1) + 0.4, x=1480, y=440, icon='👛', text='پارسال: هیچی', strike=W(p1, 1, 'هیچی') + 0.2)
add(type='card', s=W(p1, 1, 'بوگاتی') - 0.25, e=E(p1, 1) + 0.6, clip='35540', frames=240, w=620, h=400, x=440, y=470, origin=[960, 560], label='امسال 🚗', sfx='whoosh')
add(type='hearts', s=W(p1, 2, 'هیجان') - 0.1, e=W(p1, 2, 'دوستت') + 0.6, x=960, y=640)
add(type='plane', s=W(p1, 2, 'دوستت') - 0.15, e=E(p1, 2) + 0.4, **{'from': [1120, 420]}, to=[1500, 360], text='برای دوستت')
add(type='story', s=W(p1, 2, 'استوری') - 0.15, e=E(p1, 2) + 0.4, x=430, y=400, text='استوری')
# honest moment: B&W footage + a big simple question above it
add(type='flash', s=W(p1, 3, 'روراست') - 0.05, e=W(p1, 3, 'روراست') + 0.3)
add(type='card', s=W(p1, 3, 'روراست') - 0.05, e=E(p1, 4) + 0.3, clip='9188', frames=240, bw=True, full=True, sfx='shutter')
add(type='kinetic', s=W(p1, 3, 'سؤال') - 0.1, e=S(p1, 4) - 0.05, y=200, size=118, tokens=T('یه سؤال ساده', W(p1, 3, 'سؤال') - 0.15, 'k', 0.15), hideCap=True)
add(type='kinetic', s=S(p1, 4), e=E(p1, 4) + 0.3, y=200, size=92, maxW=1500, tokens=toks(p1, 4, key_words=['چی؟'], bold=['دقیقاً', 'یاد', 'گرفتم']), hideCap=True)
add(type='ghostword', s=S(p1, 5), e=E(p1, 5) + 0.3, text='هیچ', size=520, y=520)
add(type='kinetic', s=S(p1, 5), e=E(p1, 5) + 0.3, y=520, size=110, tokens=toks(p1, 5, key_words=['هیچه', 'هیچی']), hideCap=True)
# 15-second podcast clip, then "make money" with money motion
add(type='card', s=S(p1, 6) - 0.1, e=W(p1, 6, 'پول'), clip='2955', frames=240, w=1080, h=608, y=470, label='⏱ ۱۵ ثانیه')
add(type='line', s=W(p1, 6, 'پونزده'), e=W(p1, 6, 'پول'), pts=[[1500, 820], [420, 820]], at=W(p1, 6, 'پونزده'), dur=W(p1, 6, 'پول') - W(p1, 6, 'پونزده') - 0.3, lw=6)
add(type='rain', s=W(p1, 6, 'پول') - 0.2, e=E(p1, 6) + 0.7)
add(type='card', s=W(p1, 6, 'پول') - 0.1, e=E(p1, 6) + 0.3, clip='47005', frames=240, full=True, label='💸 پول دربیار', glow='rgba(61,220,132,0.35)', sfx='cash')
add(type='chips', s=S(p1, 7), e=E(p1, 7) + 0.3, y=470, gap=40, items=[
    {'t': 'بعدش چی؟', 'at': W(p1, 7, 'بعدش')}, {'t': 'از کجا؟', 'at': W(p1, 7, 'کجا')}, {'t': 'چطوری؟', 'at': W(p1, 7, 'چطوری'), 'on': True}])
add(type='spark', s=W(p1, 8, 'جرقه') - 0.2, e=E(p1, 8) + 0.6, y=470, dieAt=W(p1, 8, 'خاموش'), sfx='sparkle')
add(type='card', s=S(p1, 9) - 0.05, e=E(p1, 9) + 0.25, clip='18296', frames=240, bw=True, w=980, h=552, y=480, cross=W(p1, 9, 'نیست'), sfx='hit', sfxAt=W(p1, 9, 'نیست'))
# camera shot first, then the words arrive above it
cam_s = S(p1, 10) - 0.35
add(type='card', s=cam_s, e=W(p1, 10, 'پادکستم') - 0.2, clip='2948', frames=240, w=1000, h=563, y=610, push=1.35)
kt = toks(p1, 10, key_words=['اشتباه'])[:5]
for k, x in enumerate(kt): x['s'] = round(max(x['s'], cam_s + 0.7 + k * 0.08), 3)
add(type='kinetic', s=cam_s + 0.6, e=W(p1, 10, 'پادکستم') - 0.2, y=190, size=96, tokens=kt, hideCap=True)
add(type='compare', s=W(p1, 10, 'پادکستم') - 0.2, e=W(p1, 11, 'نه') - 0.05, y=470,
    right={'t': '۱۵ ثانیه', 'clip': '2948', 'frames': 240, 'w': 560, 'h': 430}, rightColor='#8C9AAD',
    left={'t': '۳ ساعت گفتگوی عمیق', 'clip': '2955', 'frames': 240, 'w': 560, 'h': 430, 'offset': 90}, leftAt=W(p1, 10, 'سه‌ساعته'), arrowAt=W(p1, 10, 'منظورم'))
add(type='chips', s=W(p1, 11, 'اندرو') - 0.1, e=W(p1, 11, 'نه') - 0.05, y=880, items=[{'t': 'مثل اندرو هوبرمن', 'icon': '🎙', 'at': W(p1, 11, 'اندرو'), 'on': True}])
# "a cut-off piece": a 3-hour timeline with a tiny 15 s piece snipped out
add(type='cutbar', s=W(p1, 11, 'نه') - 0.1, e=E(p1, 11) + 0.5, y=470, cut=W(p1, 11, 'بریده'), sfx='hit', sfxAt=W(p1, 11, 'بریده'))
# influencers
add(type='card', s=S(p1, 12), e=E(p1, 12) + 0.15, clip='34477', frames=240, full=True, label='اینفلوئنسرها')
add(type='chips', s=W(p1, 12, 'تکرار'), e=E(p1, 12) + 0.15, y=880, aux=True, gap=24, items=[
    {'t': 'برو پول دربیار', 'at': W(p1, 12, 'تکرار')}, {'t': 'برو پول دربیار', 'at': W(p1, 12, 'برو')}, {'t': 'برو پول دربیار', 'at': W(p1, 12, 'دربیار'), 'on': True}], hideCap=True)
add(type='quote', s=S(p1, 17) - 0.1, e=E(p1, 17) + 0.25, y=460, size=66, tokens=toks(p1, 17, gold=['میلیارد']), by='نصیحت سطحی', hideCap=True)
add(type='kinetic', s=S(p1, 16), e=E(p1, 16) + 0.1, y=480, size=84, tokens=toks(p1, 16, key_words=['سطحی']), hideCap=True)
add(type='kinetic', s=S(p1, 19), e=E(p1, 19) + 0.2, y=480, size=100, tokens=toks(p1, 19, key_words=['چرخه']), hideCap=True)
add(type='circle', s=W(p1, 19, 'چرخه') + 0.15, e=E(p1, 19) + 0.2, x=820, y=490, rx=190, ry=95)
# structure of a business: foundation, pillars, roof
add(type='blocks', s=S(p1, 20) - 0.1, e=E(p1, 21) + 0.3, y=690, foundAt=W(p1, 21, 'پایه'))
add(type='chips', s=W(p1, 20, 'ساده'), e=E(p1, 21) + 0.3, y=950, gap=36, items=[
    {'t': 'به زبون ساده', 'icon': '✓', 'at': W(p1, 20, 'ساده'), 'on': True}, {'t': 'بدون شعار', 'icon': '✓', 'at': W(p1, 20, 'شعار'), 'on': True}], aux=True)
add(type='kinetic', s=S(p1, 26), e=E(p1, 27) + 0.1, y=490, size=90, tokens=toks(p1, 26) + toks(p1, 27, key_words=['خودت']), hideCap=True)
# digital business: a living network vs a traditional shop
add(type='network', s=W(p1, 28, 'دیجیتال') - 0.3, e=E(p1, 28) + 0.4, x=1200, y=480, oldAt=W(p1, 28, 'سنتی'))
# this very video inside a YouTube player, chapters 1-2-3
add(type='ytplayer', s=W(p1, 30, 'اول') - 0.8, e=E(p1, 33) + 0.3, y=430, items=[
    {'num': '۱', 't': 'پایه‌ی اصلی هر کسب‌وکار', 'at': W(p1, 30, 'اول')}, {'num': '۲', 't': 'کسب‌وکار از چه بخش‌هایی ساخته می‌شه؟', 'at': W(p1, 31, 'دوم')},
    {'num': '۳', 't': 'چه حرفه‌ای به درد تو می‌خوره؟', 'at': W(p1, 32, 'سوم')}], sfx='soft')
# ===== PART 2 =====
add(type='blocks', s=S(p2, 0) - 0.35, e=W(p2, 0, 'ولی') - 0.05, y=690, foundAt=W(p2, 0, 'ارزشه') - 0.1, foundLabel='پایه = ارزش', sfx='soft')
_w0 = [w['w'] for w in toks(p2, 0)]
add(type='kinetic', s=W(p2, 0, 'ولی'), e=W(p2, 0, 'پس') - 0.05, y=490, size=92, tokens=toks(p2, 0, key_words=['ارزش'])[_w0.index('ولی'):_w0.index('پس')], hideCap=True)
add(type='kinetic', s=W(p2, 0, 'پس'), e=E(p2, 0) + 0.2, y=490, size=92, tokens=toks(p2, 0, gold=['خوب'], key_words=['ساخته'])[_w0.index('پس'):], hideCap=True)
add(type='kinetic', s=S(p2, 1), e=W(p2, 1, 'تولید') - 0.2, y=490, size=100, kicker='به زبون ساده', tokens=T('کسب‌وکار یعنی…', min(W(p2, 1, 'کسب'), S(p2, 1) + 0.55), 'k', 0.4), hideCap=True)
add(type='flow', s=S(p2, 1), e=E(p2, 2) + 0.3, y=440, gap=400, items=[
    {'t': 'تو', 'icon': '🧑‍💻', 'sub': 'تولید / ارائه', 'at': W(p2, 1, 'تولید')}, {'t': 'نیاز مردم', 'icon': '👥', 'sub': 'می‌خوان یا لازم دارن', 'at': W(p2, 1, 'مردم')},
    {'t': 'قیمت', 'icon': '🏷', 'sub': 'حاضرن بپردازن', 'at': W(p2, 2, 'قیمتی')}, {'t': 'سود و رشد', 'icon': '📈', 'at': W(p2, 2, 'رشد'), 'on': True}])
add(type='notif', s=W(p2, 2, 'پولی'), e=W(p2, 2, 'رشد') + 0.6, y=860, w=720, title='واریز به حساب', sub='بابت محصول / خدمت تو', icon='💳', iconA='#2DD36F', iconB='#138a49', value='+۲۵,۰۰۰,۰۰۰', valueColor='#3DDC84', sfx='cash')
parts5 = [{'num': '۱', 't': 'ساختن ارزش'}, {'num': '۲', 't': 'بازاریابی'}, {'num': '۳', 't': 'فروش'}, {'num': '۴', 't': 'ارائه‌ی ارزش'}, {'num': '۵', 't': 'مدیریت مالی'}]
# "5 parts": a business root that branches into the 5 parts one by one
b0 = W(p2, 3, 'پنج') - 0.2
add(type='branch', s=S(p2, 3) - 0.2, e=W(p2, 3, 'مغازه') - 0.1, y=230, root='کسب‌وکار', items=[dict(p, at=round(b0 + 0.25 + k * 0.32, 3)) for k, p in enumerate(parts5)])
for k, (sub, clip, lab) in enumerate([('مغازه', '15914', 'مغازه'), ('رستوران', '15875', 'رستوران'), ('یوتیوب', '41271', 'کانال یوتیوب')]):
    add(type='card', s=W(p2, 3, sub) - 0.1, e=E(p2, 3) + 0.4, clip=clip, frames=240, w=540, h=380, x=1560 - k * 600, y=480, label=lab)
ch5 = [S(p2, 5), S(p2, 7), S(p2, 15), S(p2, 19), S(p2, 23)]
add(type='tracker', s=S(p2, 4), e=E(p2, 29) + 0.4, y=96, items=parts5, active=[[S(p2, 4), -1]] + [[ch5[i] - 0.15, i] for i in range(5)])
add(type='kinetic', s=S(p2, 4), e=S(p2, 5) - 0.05, y=520, size=86, tokens=toks(p2, 4, gold=['همه‌جا'], key_words=['ویدیویی']), hideCap=True)
def chapter(i, key, seg_i, title, end):
    add(type='chapter', s=S(key, seg_i) - 0.15, e=end, num=parts5[i]['num'], y=430, kicker=f'بخش {["اول","دوم","سوم","چهارم","پنجم"][i]}', tokens=T(title, W(key, seg_i, title.split()[0]) if title.split()[0] in al[key][seg_i]['text'] else S(key, seg_i) + 0.4, 'b', 0.2), tsize=80, hideCap=True, sfx='soft', riser=True)
chapter(0, p2, 5, 'ساختن ارزش', W(p2, 5, 'یعنی') - 0.05)
add(type='card', s=W(p2, 5, 'یعنی'), e=E(p2, 5) + 0.1, clip='41271', frames=240, offset=60, w=1040, h=585, y=490, label='محتوای واقعاً مفید')
add(type='line', s=S(p2, 6), e=E(p2, 6) + 0.3, pts=[[1500, 760], [1320, 760], [1320, 640], [1110, 640], [1110, 520], [900, 520], [900, 400], [690, 400], [690, 280], [480, 280]], at=S(p2, 6) + 0.2, dur=E(p2, 6) - S(p2, 6) - 0.4, lw=7)
add(type='kinetic', s=W(p2, 6, 'بهترین') - 0.1, e=E(p2, 6) + 0.3, x=520, y=190, size=54, tokens=T('بهترین نسخه‌ی خودت', W(p2, 6, 'بهترین'), 'g', 0.2), hideCap=False)
chapter(1, p2, 7, 'بازاریابی', E(p2, 7) + 0.2)
add(type='card', s=S(p2, 8), e=E(p2, 9) + 0.3, clip='42137', frames=240, full=True, label='بهترین محصول دنیا', fadeAt=W(p2, 9, 'وجود') - 0.3)
add(type='flow', s=S(p2, 10), e=E(p2, 11) + 0.2, y=440, gap=460, items=[
    {'t': 'آدم‌هایی که دنبالشن', 'icon': '👥', 'at': W(p2, 10, 'آدم')}, {'t': 'بازاریابی', 'icon': '📣', 'at': W(p2, 10, 'دنبال')}, {'t': 'تو', 'icon': '⭐', 'sub': 'وجود داری!', 'at': W(p2, 11, 'وجود'), 'on': True}])
add(type='card', s=S(p2, 12), e=S(p2, 14) - 0.05, clip='36425', frames=240, full=True, label='هنوز این کانال رو نمی‌شناسه')
add(type='subscribe', s=S(p2, 14) - 0.1, e=E(p2, 14) + 0.5, y=470, click=W(p2, 14, 'سابسکرایب') + 0.35, sfx='click')
chapter(2, p2, 15, 'فروش', E(p2, 15) + 0.4)
grid_clips = ['63', '2948', '41278', '15875', '52427', '34477']
hitems = [{'clip': c, 'frames': 200} for c in grid_clips]
hitems[4] = {'clip': '41271', 'frames': 240, 'thumbText': 'ویدیوی تو', 'title': 'ساختار کسب‌وکار به زبون ساده'}
add(type='ythome', s=S(p2, 16) - 0.1, e=E(p2, 18) + 0.4, items=hitems, hl=4, hlAt=W(p2, 16, 'انتخاب') - 0.2,
    thumbAt=W(p2, 17, 'تامنیل'), titleAt=W(p2, 17, 'تایتله'), click=W(p2, 18, 'دست') + 0.5, sfx='click')
chapter(3, p2, 19, 'ارائه‌ی ارزش', E(p2, 19) + 0.3)
add(type='card', s=S(p2, 20), e=E(p2, 20) + 0.2, clip='42130', frames=240, full=True, label='همون چیزی که قولشو دادی')
add(type='compare', s=S(p2, 21), e=E(p2, 21) + 0.3, y=470,
    right={'t': 'قول بزرگ', 'clip': '35540', 'frames': 240, 'w': 560, 'h': 430}, rightColor='#F5B942',
    left={'t': 'ویدیوی خالی', 'sub': 'یه بار کلیک… دیگه برنمی‌گرده', 'w': 560, 'h': 430}, leftColor='#8C9AAD', leftAt=W(p2, 21, 'خالی') - 0.1, arrowAt=W(p2, 21, 'خود') - 0.2)
add(type='kinetic', s=S(p2, 22), e=E(p2, 22) + 0.3, y=490, size=100, tokens=toks(p2, 22, key_words=['کیفیت'], gold=['آخر']), hideCap=True)
chapter(4, p2, 23, 'مدیریت مالی', E(p2, 23) + 0.3)
add(type='chips', s=S(p2, 24), e=E(p2, 24) + 0.3, y=470, gap=34, items=[
    {'t': 'یوتیوب', 'icon': '▶', 'at': W(p2, 24, 'یوتیوب')}, {'t': 'اسپانسر', 'icon': '🤝', 'at': W(p2, 24, 'اسپانسر')}, {'t': 'محصول دیجیتال', 'icon': '💻', 'at': W(p2, 24, 'محصول'), 'on': True}])
add(type='bars', s=S(p2, 25), e=E(p2, 27) + 0.3, y=540, title='پولی که درمیاد باید…', items=[
    {'t': 'هزینه‌های تیم', 'icon': '👥', 'v': .45, 'pct': '45%', 'at': W(p2, 25, 'هزینه')}, {'t': 'خرج رشد', 'icon': '🚀', 'v': .3, 'pct': '30%', 'at': W(p2, 26, 'رشد')},
    {'t': 'سود', 'icon': '💰', 'v': .25, 'pct': '25%', 'at': W(p2, 27, 'سودی'), 'on': True}])
add(type='flash', s=W(p2, 28, 'لنگ') - 0.05, e=W(p2, 28, 'لنگ') + 0.3)
add(type='card', s=W(p2, 28, 'لنگ') - 0.05, e=E(p2, 28) + 0.3, clip='47416', frames=240, bw=True, full=True, label='بدون مدیریت مالی، دووم نمیاری', labelColor='#E7A3A8', sfx='shutter')
# ===== final question =====
add(type='kinetic', s=S(p2, 29), e=E(p2, 29) + 0.15, y=490, size=100, tokens=toks(p2, 29, key_words=['سؤال'], gold=['مهم']), hideCap=True, sfx='impact')
add(type='kinetic', s=S(p2, 30), e=E(p2, 30) + 0.35, y=490, size=120, tokens=toks(p2, 30, key_words=['کجای']), hideCap=True)
for k, (seg_i, sub, clip, lab) in enumerate([(31, 'اینفلوئنسر', '34486', 'اینفلوئنسر'), (32, 'استارتاپ', '41183', 'کارمند استارتاپ'), (33, 'صاحب', '33031', 'صاحب بیزینس')]):
    add(type='card', s=W(p2, seg_i, sub) - 0.15, e=E(p2, 33) + 0.4, clip=clip, frames=240, w=520, h=600, x=1560 - k * 600, y=500, label=lab)
add(type='kinetic', s=S(p2, 34), e=E(p2, 34) + 0.1, y=490, size=96, tokens=toks(p2, 34, key_words=['یکیه']), hideCap=True)
add(type='kinetic', s=S(p2, 35), e=E(p2, 35) + 0.3, y=490, size=120, tokens=toks(p2, 35, key_words=['حرفه']), hideCap=True)
add(type='kinetic', s=S(p2, 36), e=E(p2, 36) + 1.0, y=490, size=92, maxW=1400, tokens=toks(p2, 36, key_words=['ارزش'], gold=['بیشترین']), hideCap=True)
# ===== end card =====
ec = E(p2, 36) + 1.1
add(type='kinetic', s=ec, e=ec + 4.2, y=330, size=70, kicker='ادامه دارد…', tokens=T('قسمت بعد: کدوم حرفه مناسب توئه؟', ec + 0.2, 'b', 0.12), hideCap=True)
sc[-1]['tokens'][-2]['style'] = 'k'
add(type='subscribe', s=ec + 0.6, e=ec + 4.2, y=620, click=ec + 2.0, sfx='click', aux=True)
DUR = round(ec + 4.6, 2)
# grow-in sound defaults for cards w/o explicit
for x in sc:  # a list scene starts when its first item appears, so nothing waits on an empty screen
    if x['type'] in ('chips', 'flow', 'agenda', 'bars') and x.get('items'):
        x['s'] = round(min(it.get('at', x['s']) for it in x['items']) - 0.15, 3)
PRIM = {'cutbar','blocks','network','ytplayer','branch','ythome','card','kinetic','compare','flow','chips','agenda','bars','grid','quote','counter','phone','subscribe','chapter','notif','spark','line'}
prim = sorted([x for x in sc if x['type'] in PRIM], key=lambda x: x['s'])
for x in prim:
    nxt = [y['s'] for y in prim if y['s'] > x['e'] - 0.01]
    if not nxt: continue
    n = min(nxt)
    if 0 < n - x['e'] <= 4.5 and not any(y is not x and y['s'] <= x['e'] and y['e'] >= n for y in prim):
        x['e'] = round(n, 3)
# no two centre-stage elements on screen at once: the earlier one finishes leaving before the next arrives
def centre(x):
    if x.get('aux'): return False
    if x['type'] in ('cutbar','blocks','network','ytplayer','branch','ythome','kinetic', 'chapter', 'quote', 'agenda', 'counter', 'flow', 'grid', 'bars', 'compare', 'subscribe'):
        return abs(x.get('x', 960) - 960) < 300 and 300 <= x.get('y', 490) <= 700
    if x['type'] in ('card', 'chips'): return abs(x.get('x', 960) - 960) < 300 and 380 <= x.get('y', 470) <= 600
    return False
cs = sorted([x for x in sc if centre(x)], key=lambda x: x['s'])
for i, a in enumerate(cs):
    for b in cs[i + 1:]:
        if b['s'] > a['s'] + 0.05 and a['e'] > b['s']:
            a['e'] = round(b['s'] + 0.02, 3); break
# v3: a new chapter clears the stage: everything else fades out as it arrives
for c in [x for x in sc if x['type'] == 'chapter']:
    for x in sc:
        if x is c or x['type'] in ('tracker', 'chapter', 'flash'): continue
        if x['s'] < c['s'] < x['e']: x['e'] = round(c['s'] + 0.1, 3)
# final fill: no empty stage between scenes (gaps up to 2.5 s are bridged by holding the previous visual)
_vis = sorted([x for x in sc if x['type'] in PRIM and not x.get('aux')], key=lambda x: x['s'])
for x in _vis:
    nxt = [y['s'] for y in _vis if y['s'] > x['e'] - 0.01]
    if not nxt: continue
    n = min(nxt)
    if 0.3 < n - x['e'] <= 2.5 and not any(y['s'] <= x['e'] + 0.05 < y['e'] for y in _vis if y is not x): x['e'] = round(n + 0.05, 3)
def fixf(o):
    if isinstance(o, dict):
        if 'clip' in o: o['frames'] = len(os.listdir(f"{PJ}/clips/{o['clip']}"))
        for v in o.values(): fixf(v)
    elif isinstance(o, list):
        for v in o: fixf(v)
fixf(sc)
TL = {'duration': DUR, 'scenes': sc, 'captions': caps, 'showCaptions': False, 'music': [[0, round(S(p1, 3) + 1.5, 2), 'night_sky', 0], [round(S(p1, 3) - 1.0, 2), round(S(p1, 19) + 1.5, 2), 'silent_descent', 0], [round(S(p1, 19) - 1.0, 2), round(S(p2, 0) + 1.5, 2), 'deep_urban', 0], [round(S(p2, 0) - 1.0, 2), round(S(p2, 29) + 1.5, 2), 'skyline', 0], [round(S(p2, 29) - 1.0, 2), DUR, 'possible_dreams', 0]]}
open(f'{PJ}/timeline.js', 'w').write('window.TL=' + json.dumps(TL, ensure_ascii=False) + ';\n')
json.dump({'offs': offs, 'dur': DUR, 'gap12': GAP12, 'speed': SPEED, 'pieces': pieces}, open(f'{WK}/edit_meta.json', 'w'))
print('duration', DUR, 'scenes', len(sc), 'captions', len(caps))
# ---- gap report ----
vis = [s for s in sc if s['type'] not in ('flash', 'tracker', 'ghostword', 'circle')]
t = 0.3; gs = None
def segat(t):
    for key in ['p1', 'p2']:
        for i, sg in enumerate(al[key]):
            if sg['S'] - 0.3 <= t <= sg['E'] + 0.3: return f"{key}#{i} {sg['text'][:50]}"
    return '-'
while t < DUR:
    on = any(s['s'] <= t < s['e'] for s in vis)
    if not on and gs is None: gs = t
    if on and gs is not None:
        if t - gs > 0.6: print(f"GAP {gs:.1f}-{t:.1f} ({t-gs:.1f}s) {segat(gs)}")
        gs = None
    t += 0.05
