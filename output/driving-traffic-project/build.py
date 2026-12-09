"""v2 edit decision list + graphics cues + SFX + music for the driving-in-traffic tutorial.
Writes edl.json, cues.json, sfx.json, meta.json. Cue times are given in RAW source seconds and mapped
onto the output timeline with at().

v2 rules (user feedback): the intro stays in the instructor's own order (no reordering) with a cinematic
look; no cuts inside an explanation and no punch-in jumps; fewer texts; glass UI pills; motion-graphic
scenes on the light background; softer, fewer SFX; TV glitch only at real section changes.
"""
import json

FPS = 30
SEG = []
def seg(v_in, v_out, kind='pov', zk=((0, 1.0),), cx=.5, cy=.5, tag=None, look='std', enter=None):
    """zk: zoom keyframes [(raw_t, zoom)], interpolated with smoothstep -> slow continuous moves only.
    enter: transition at the start of this segment: 'glitch' (multi-colour TV glitch) or 'smooth'."""
    SEG.append(dict(v_in=v_in, v_out=v_out, kind=kind, zk=[list(k) for k in zk], cx=cx, cy=cy, tag=tag,
                    look=look, enter=enter))

FACE = (.53, .40)
# INTRO: raw order, one continuous shot, slow cinematic push-in (the comments scene covers 13.4-35.8)
seg(1.55, 52.55, 'face', ((1.55, 1.0), (13.4, 1.07), (35.8, 1.04), (52.55, 1.13)), *FACE, tag='intro', look='cine')
# BODY: continuous raw; the only cuts are the silent gaps between takes (381.9-386.9, 456.4-457.4)
seg(52.55, 381.90, 'pov', tag='b1', enter='glitch')
seg(386.90, 456.40, 'pov', ((386.9, 1.0), (456.4, 1.04)), tag='b2', enter='smooth')
seg(457.40, 639.60, 'pov', tag='b3', enter='glitch')
FACE_RAW = [(0, 52.5), (552.0, 640)]

EDL = []; t = 0.0
for s in SEG:
    d = s['v_out'] - s['v_in']
    EDL.append(dict(o_in=round(t, 3), o_out=round(t + d, 3), a_in=s['v_in'], mute=False, **s))
    t += d
TOTAL = round(t, 3)

def at(rt):
    for e in EDL:
        if e['v_in'] - 1e-3 <= rt <= e['v_out'] + 1e-3: return round(e['o_in'] + rt - e['v_in'], 3)
    raise ValueError(f'raw {rt} not in edl')

C = []; SFX = []
def cue(**k): C.append(k); return k
def sfx(t, name, vol, **k): SFX.append(dict(t=round(t, 3), name=name, vol=vol, **k))

# ---------- cue helpers ----------
def throw(rt, words, color, x, y, size, dur=1.6, mode='solid'):
    """kinetic thrown text: words fly up from below the frame (staggered), hang, fall back down"""
    t0 = at(rt) - 0.1
    cue(type='throw', t=t0, dur=dur, words=words, color=color, x=x, y=y, size=size, mode=mode)
    sfx(t0 + 0.05, 'whoosh_soft', -25)
def pop(rt, text, color='w', size=92, dur=2.4, x=960, y=880):
    """pop-up text (scale + blur-to-sharp, no overshoot)"""
    cue(type='pop', t=at(rt), dur=dur, text=text, color=color, size=size, x=x, y=y)
    sfx(at(rt), 'pop_soft', -24)
def pill(rt, text, dur=3.0, y=930, x=960, size=44):
    cue(type='pill', t=at(rt), dur=dur, text=text, size=size, x=x, y=y, glass=True)
    sfx(at(rt), 'pop_glass', -27)
def chapter(rt, num, title, sub):
    cue(type='chapter', t=at(rt), dur=2.9, num=num, title=title, sub=sub, glass=True)
    sfx(at(rt), 'whoosh_cine', -24); sfx(at(rt) + 0.3, 'click_soft', -28)
def scene(kind, r0, r1, **k):
    cue(type='scene', kind=kind, t=at(r0), dur=round(at(r1) - at(r0), 3), **k)
    sfx(at(r0), 'scene_in', -24); sfx(at(r1) - 0.45, 'scene_out', -28)
    return at(r0)

GLITCH = []; SMOOTH = []
for e in EDL:
    if e['enter'] == 'glitch': GLITCH.append(e['o_in'])
    if e['enter'] == 'smooth': SMOOTH.append(e['o_in'])
GLITCH.append(at(202.85))  # chapter 3 (uphill): section change without a cut
for g in GLITCH: sfx(g - 0.03, 'glitch', -22)
for s in SMOOTH: sfx(s - 0.35, 'whoosh_soft', -27)

# ======================= INTRO (raw order) =======================
INTRO_END = EDL[0]['o_out']
# "... تحت عنوان صفر تا صد رانندگی با خودروی دنده دستی"
throw(5.35, ['آموزش', 'صفر', 'تا', 'صد'], 'y', 420, 420, 100, 2.5)
throw(6.30, ['رانندگی', 'با', 'دنده‌دستی'], 'w', 420, 540, 70, 1.75)
# "یه سری از دوستان اومدن کامنت گذاشتن..." -> YouTube comments scene on the light background
s0 = scene('comments', 13.40, 35.80, hl=[[at(22.3), 0], [at(27.4), 1], [at(31.9), 2]], like=at(33.7))
for k in range(5): sfx(s0 + 0.75 + k * 0.32, 'pop_tiny', -31)
for rt in (22.3, 27.4, 31.9): sfx(at(rt), 'click_soft', -30)
# "تو ترافیک باید دنده چند باشه؟ کلاچ کی بگیریم؟ ... ترمز چطوری بگیریم؟"
throw(38.95, ['دنده', 'چند؟'], 'w', 400, 470, 104, 1.45)
throw(40.25, ['کلاچ', 'کی؟'], 'y', 1560, 470, 104, 1.45)
throw(41.95, ['ترمز', 'چطوری؟'], 'w', 400, 470, 104, 1.45)
# "همه اون سوالا جواب بدم و براتون فیلمبرداری کنم"
pop(45.65, 'جواب همه‌ی این سؤال‌ها', 'y', 84, 3.0, 960, 850)
sfx(INTRO_END - 0.05, 'riser', -27)  # riser ends on the cut

# ======================= BODY =======================
chapter(55.0, 1, 'دو مدل ترافیک', 'سبک و سنگین')
scene('traffic', 58.10, 72.60, hl=[[at(61.6), 'heavy'], [at(64.7), 'light'], [at(71.6), None]])
pill(76.2, 'سرعت کمتر از ۱۰ کیلومتر بر ساعت', 3.0)
pill(81.4, 'هر ۵ تا ۱۰ متر، یه توقف', 3.2)

chapter(104.9, 2, 'جاده‌ی صاف', 'تک‌سرنشین')
pop(108.4, 'دنده ۱', 'w', 110, 2.2, 1560, 300); sfx(at(108.4) + 0.05, 'gear', -24)
scene('shake', 118.40, 123.40, rpm=at(118.6), shake=at(120.45), go=at(122.4))
pop(126.7, 'بدون گاز!', 'y', 110, 2.3)
pill(141.4, 'سرعت بیشتر = فقط گاز، بدون کلاچ', 3.2)
pill(152.5, 'توقف: کلاچ + ترمز', 2.8)

scene('people', 158.40, 166.60, seats=[at(160.5), at(161.4), at(161.7), at(162.0), at(162.6)], weight=at(163.4))
pill(183.8, 'بدون گاز، ماشین حرکت نمی‌کنه', 3.0)

chapter(202.9, 3, 'سربالایی', 'ترافیک در شیب')
scene('slope', 213.10, 222.50, tilt=at(214.6), grav=at(216.0), hold=at(218.6))
pop(243.6, 'عقب میره!', 'y', 120, 2.2)
pop(262.0, 'ترفند: ترمز دستی', 'w', 96, 2.4)
cue(type='tag', t=at(266.55), dur=1.8, box=[700, 640, 560, 400], text='ترمز دستی', glass=True)
sfx(at(266.55), 'click_soft', -27)
ST = [280.8, 282.5, 285.3, 292.9, 305.4, 316.9]
cue(type='steps', t=at(280.6), dur=round(at(321.0) - at(280.6), 3), glass=True,
    items=['ترمز دستی بالا', 'کلاچ تا ته', 'دنده یک', 'کلاچ تا نقطه‌ی لرزش', 'گاز + خواباندن ترمز دستی', 'کلاچ آرام بالا'],
    times=[round(at(r) - at(280.6), 3) for r in ST])
for r in ST: sfx(at(r), 'pop_tiny', -29)
pop(387.3, 'یک بار دیگه، سریع‌تر', 'w', 88, 2.4)
pop(416.6, 'حتی یک سانت هم عقب نرفت', 'y', 84, 2.8)
pill(433.3, 'ماشین سنگین‌تر = گاز بیشتر', 3.2)

chapter(457.7, 4, 'ترافیک سبک', 'بزرگراه و جاده')
pill(472.3, 'حداقل سرعت حدود ۲۰', 3.0)
pill(483.3, 'دنده ۱ یا ۲ · بدون کلاچ', 3.0)
cue(type='tag', t=at(498.4), dur=3.4, box=[700, 470, 380, 360], text='دور موتور حدود ۱۰۰۰', glass=True)
sfx(at(498.4), 'click_soft', -27)
pop(505.6, 'دور ۱۰۰۰ ← کلاچ', 'y', 92, 2.8)
L5 = at(545.0)
cue(type='recap', t=L5, dur=round(at(557.9) - L5, 3), title='تا اینجا گفتیم', glass=True,
    items=['ترافیک سبک', 'ترافیک سنگین', 'سربالایی و سرپایینی', 'تک‌سرنشین و چندسرنشین'],
    times=[round(at(r) - L5, 3) for r in (545.2, 546.8, 548.9, 555.7)])
for r in (545.2, 546.8, 548.9, 555.7): sfx(at(r), 'pop_tiny', -29)

chapter(558.4, 5, 'نکته‌ی آخر', 'سرپایینی در ترافیک')
pill(563.7, 'ترافیک سنگین: خلاص + ترمز', 3.2)
pop(575.4, 'ترمز داغ می‌کنه!', 'y', 96, 2.4)
pop(601.5, 'ترمز ضربه‌ای، نه یکسره', 'w', 88, 2.8)
cue(type='next', t=at(619.6), dur=round(at(627.4) - at(619.6), 3), glass=True,
    title='قسمت بعد', items=['دور میدان', 'دوربرگردان', 'پل'], times=[0.0, at(622.0) - at(619.6), at(624.6) - at(619.6)])
sfx(at(619.6), 'pop_glass', -25)
pill(636.6, 'لایک و سابسکرایب یادت نره', 3.0)
cue(type='endcard', t=TOTAL, dur=3.5, glass=True)

# ======================= SOUND DESIGN PASS =======================
# Every visual beat gets a soft, matched sound; two layers are synthesised in mix.py (syn_*).
for q in list(C):
    t, d = q['t'], q['dur']
    if q['type'] == 'throw': sfx(t + d - 0.42, 'whoosh_fall', -31)           # the words fall back down
    elif q['type'] == 'chapter':
        sfx(t, 'sub_soft', -31); sfx(t + d - 0.5, 'scene_out', -32)
    elif q['type'] == 'tag':
        sfx(t + 0.25, 'tick', -33); sfx(t + 0.42, 'tick', -35)                # brackets lock on
    elif q['type'] == 'next':
        for k, tt in enumerate(q['times'][1:]): sfx(t + tt, 'pop_tiny', -30)
    elif q['type'] == 'endcard': sfx(t + 0.1, 'shine', -29)
    elif q['type'] == 'scene':
        k = q['kind']
        if k == 'comments':
            sfx(q['hl'][2][0] - 0.05, 'swipe', -33)                           # list scrolls
            for i in range(9): sfx(q['like'] + i * 0.11, 'tick', -37 - i * 0.6)  # like counter ticking up
        elif k == 'traffic':
            for tt, _ in q['hl'][:2]: sfx(tt, 'click_soft', -32)
        elif k == 'shake':
            sfx(t + 0.3, 'syn_rumble', -25, dur=round(d - 0.6, 3), shake=round(q['shake'] - t - 0.3, 3),
                go=round(q['go'] - t - 0.3, 3))                                  # engine idle -> judder at the bite point
        elif k == 'people':
            for tt in q['seats']: sfx(tt, 'pop_tiny', -29)
            sfx(q['weight'] + 0.2, 'swipe', -31); sfx(q['weight'] + 1.3, 'thunk', -30)
        elif k == 'slope':
            sfx(q['tilt'], 'servo', -30); sfx(q['grav'] + 0.6, 'whoosh_low', -29); sfx(q['hold'], 'thunk', -26)
for g in GLITCH: sfx(g - 0.08, 'syn_static', -30, dur=0.36)                  # TV static under the glitch
sfx(INTRO_END, 'sub_soft', -28)                                               # letterbox opens

json.dump(EDL, open('edl.json', 'w'), ensure_ascii=False, indent=1)
json.dump(sorted(C, key=lambda q: q['t']), open('cues.json', 'w'), ensure_ascii=False, indent=1)
json.dump(sorted(SFX, key=lambda q: q['t']), open('sfx.json', 'w'), ensure_ascii=False, indent=1)
MUSIC = [  # gain = dB under the voice RMS
    dict(track='sci-fi-score', start=0.0, end=INTRO_END + 1.6, gain=-20, fi=0.8, fo=2.2, off=0.0),
    dict(track='deep-techno-ambience', start=at(386.9), end=at(421.3), gain=-26, fi=1.5, fo=2.5, off=10.0),
    dict(track='digital-clouds', start=at(617.6), end=TOTAL + 3.5, gain=-22, fi=1.5, fo=3.0, off=0.0),
]
json.dump(dict(music=MUSIC, glitch=GLITCH, smooth=SMOOTH, total=TOTAL, intro_end=INTRO_END, face_raw=FACE_RAW,
               letterbox=[0.0, INTRO_END]), open('meta.json', 'w'), indent=1)
print(f'total {TOTAL:.2f}s intro_end {INTRO_END:.2f}s segs {len(EDL)} cues {len(C)} sfx {len(SFX)}')
