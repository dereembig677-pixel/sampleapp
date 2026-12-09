"""Edit decision list + graphics cues + SFX + music for the driving-in-traffic tutorial.
Writes edl.json, cues.json, sfx.json, music.json. All cue times are given in RAW source seconds
(rt) and mapped onto the output timeline through the EDL, or directly in output seconds (ot).
"""
import json

FPS = 30
# ---------------- EDL ----------------
# each segment: v_in, v_out (video source), a_in (audio source start; default = v_in), mute, kind, zoom
# kind: face (talking head: face relight), pov, intro-broll
# zoom: (z0, z1, cx, cy) normalised crop centre
SEG = []
def seg(v_in, v_out, a_in=None, kind='pov', zoom=(1.0, 1.0, .5, .5), mute=False, tag=None, inserts=None):
    SEG.append(dict(v_in=v_in, v_out=v_out, a_in=v_in if a_in is None else a_in, kind=kind,
                    zoom=zoom, mute=mute, tag=tag, inserts=inserts or []))

FACE = (.53, .40)
# ---- INTRO / HOOK (first ~30 s) ----
seg(38.10, 42.75, kind='face', zoom=(1.18, 1.30, *FACE), tag='q')                 # "تو ترافیک دنده چند باشه؟ کلاچ کی...؟ ترمز چطوری؟"
seg(242.55, 246.80, a_in=249.05, kind='pov', zoom=(1.0, 1.12, .45, .55), tag='roll')  # rollback visual + "ترمز و ول کنم... ماشینم دنده عقب میره"
seg(413.45, 416.45, kind='pov', zoom=(1.08, 1.0, .5, .5), tag='pay')              # "ماشین حرکت میکنه میره بالا، به همین راحتی"
seg(45.15, 49.90, kind='face', zoom=(1.0, 1.06, *FACE), tag='promise',            # "همه اون سوالا جواب بدم و براتون فیلم‌برداری کنم..."
    inserts=[(47.15, 112.0), (47.80, 516.0), (48.45, 268.2), (49.10, 236.5)])     # (raw time in this seg, raw source of 0.65 s insert)
seg(59.80, 61.75, kind='pov', zoom=(1.0, 1.10, .5, .5), mute=True, tag='title')   # title sting over open road
seg(1.60, 7.65, kind='face', zoom=(1.0, 1.0, *FACE), tag='hello')                 # "سلام... آموزش صفر تا صد رانندگی با خودروی دنده دستی"
seg(12.85, 15.35, kind='face', zoom=(1.14, 1.14, *FACE), tag='comments')          # "یه سری از دوستان کامنت گذاشتن..."
seg(33.60, 35.45, kind='face', zoom=(1.0, 1.0, *FACE), tag='comments2')           # "...ما تو ترافیک باید چطوری رانندگی کنیم"
# ---- BODY ----
seg(52.55, 97.60, kind='face', zoom=(1.0, 1.0, *FACE), tag='ch1')   # first 0.0-0.5s face, then POV (cut inside at 52.5 in raw)
seg(106.00, 202.60, tag='ch2')
seg(202.80, 381.90, tag='ch4')
seg(386.90, 456.40, tag='ch4b')
seg(457.40, 552.00, tag='ch5')
seg(552.00, 639.60, kind='face', zoom=(1.0, 1.0, .5, .45), tag='ch6')

# split long segments into ~11 s sub-shots with alternating punch-in (visual change rhythm)
def build_edl():
    out = []; t = 0.0
    words = json.load(open('work/ctc_full.json')) if False else None
    for s in SEG:
        d = s['v_out'] - s['v_in']
        pieces = [(s['v_in'], s['v_out'])]
        if d > 16 and s['tag'] not in ('q', 'roll', 'pay', 'promise', 'title'):
            n = max(1, round(d / 11)); step = d / n
            pieces = [(s['v_in'] + i * step, s['v_in'] + (i + 1) * step) for i in range(n)]
        for k, (a, b) in enumerate(pieces):
            z = s['zoom']
            if len(pieces) > 1:
                pat = [(1.0, 1.04), (1.12, 1.12), (1.0, 1.0), (1.06, 1.14)][k % 4]
                if s['kind'] == 'face': pat = [(1.0, 1.03), (1.16, 1.16), (1.04, 1.10)][k % 3]
                z = (pat[0], pat[1], z[2], z[3])
            out.append(dict(o_in=round(t, 3), o_out=round(t + b - a, 3), v_in=round(a, 3), v_out=round(b, 3),
                            a_in=round(s['a_in'] + (a - s['v_in']), 3), kind=s['kind'], zoom=z, mute=s['mute'],
                            tag=s['tag'], first=(k == 0)))
            t += b - a
    return out, t

EDL, TOTAL = build_edl()
# body: the ch1 segment is face only until the raw cut at 52.5 -> POV, so mark kind per frame later by raw time
FACE_RAW = [(0, 52.5), (552.0, 640)]

def at(rt, tag=None):
    """map raw time -> output time (first matching segment, optionally restricted by tag)"""
    for e in EDL:
        if tag and e['tag'] != tag: continue
        if e['v_in'] - 1e-3 <= rt <= e['v_out'] + 1e-3 and (tag or e['tag'].startswith('ch')):
            return round(e['o_in'] + rt - e['v_in'], 3)
    raise ValueError(f'raw {rt} not in edl (tag {tag})')
def ata(rt, tag):  # audio-based mapping (for segments whose audio source differs)
    for e in EDL:
        if e['tag'] == tag:
            return round(e['o_in'] + rt - e['a_in'], 3)
def seg_start(tag): return next(e['o_in'] for e in EDL if e['tag'] == tag)
def seg_end(tag): return [e['o_out'] for e in EDL if e['tag'] == tag][-1]

C = []; SFX = []
def cue(**k): C.append(k); return k
def sfx(t, name, vol=-12, **k): SFX.append(dict(t=round(t, 3), name=name, vol=vol, **k))

def throw(t, text, color, x, y=420, size=150, dur=1.55, layer='front', r0=None, r1=None, mode='solid'):
    q = cue(type='throw', t=round(t - 0.12, 3), dur=dur, text=text, color=color, x=x, y=y, size=size, layer=layer, mode=mode)
    if r0 is not None: q['r0'] = r0
    if r1 is not None: q['r1'] = r1
    sfx(t - 0.12, 'whoosh_up', -13)
    sfx(t - 0.12 + dur - 0.32, 'whoosh_down', -20)

# ======================= INTRO =======================
# Q: four questions thrown up from behind the instructor's shoulders (roto: back layer)
throw(at(38.90, 'q'), 'دنده چند؟', 'w', 370, 470, 132, 1.55, 'back', -7, 6)
throw(at(39.85, 'q'), 'کلاچ کی؟', 'y', 1560, 430, 132, 1.55, 'back', 7, -6)
throw(at(40.75, 'q'), 'کی ول کنیم؟', 'w', 380, 470, 124, 1.55, 'back', -6, 5)
throw(at(41.70, 'q'), 'ترمز چطوری؟', 'y', 1540, 440, 124, 1.08, 'back', 6, -5)
sfx(seg_start('q'), 'hit', -10)
# ROLL: rollback stakes
t_roll = seg_start('roll')
sfx(t_roll, 'glitch', -12)
cue(type='scan', t=t_roll, dur=0.35)
throw(ata(252.05, 'roll'), 'عقب میره!', 'y', 960, 520, 190, 1.35, 'front', -5, 6)
sfx(ata(252.05, 'roll') + 0.05, 'error', -12)
cue(type='emoji', t=ata(252.3, 'roll'), dur=1.3, name='grimace', x=1500, y=300, size=260)
sfx(ata(252.3, 'roll'), 'pop', -16)
# PAY: payoff tease
t_pay = seg_start('pay')
sfx(t_pay, 'whoosh_cine', -12)
cue(type='flash', t=t_pay, dur=0.22, a=0.6)
throw(at(415.6, 'pay'), 'به همین راحتی', 'w', 960, 470, 160, 1.25, 'front', -4, 4)
# PROMISE + rapid preview inserts
throw(at(45.7, 'promise'), 'جواب همه‌ی سؤال‌ها', 'y', 960, 860, 110, 1.4, 'front', -4, 4, 'solid')
for i, (rt, src) in enumerate(SEG[3]['inserts']):
    sfx(at(rt, 'promise'), 'whoosh_fast', -15)
# TITLE sting
t_title = seg_start('title')
sfx(t_title - 1.6, 'riser', -14)
sfx(t_title, 'subdrop', -9)
cue(type='flash', t=t_title, dur=0.3, a=0.85)
cue(type='title', t=t_title, dur=seg_end('title') - t_title + 0.2, l1='رانندگی در', l2='ترافیک',
    sub='سنگین · سبک · سربالایی · سرپایینی')
sfx(t_title + 0.45, 'click_sci', -14)
# HELLO / COMMENTS
cue(type='key', t=at(4.6, 'hello'), dur=2.9, text='دوره‌ی صفر تا صد رانندگی با دنده‌دستی', size=40, y=950)
sfx(at(4.6, 'hello'), 'ui_open', -16)
cue(type='comments', t=at(13.6, 'comments'), dur=seg_end('comments2') - at(13.6, 'comments') + 0.1,
    items=['تو ترافیک دنده چند باشه؟', 'کلاچ رو کی بگیریم؟', 'سربالایی ماشین عقب میره!'])
for k in range(3): sfx(at(13.6, 'comments') + 0.15 + k * 0.45, 'pop_soft', -15)

INTRO_END = seg_end('comments2')

# ======================= BODY =======================
def chapter(t, num, title, sub=None):
    cue(type='chapter', t=t, dur=2.6, num=num, title=title, sub=sub)
    cue(type='scan', t=t - 0.05, dur=0.4)
    sfx(t - 0.05, 'glitch', -13); sfx(t, 'whoosh_data', -12); sfx(t + 0.35, 'click_sci', -15)
TRANS = []  # glitch transitions (output times) handled in composite
def trans(t): TRANS.append(round(t, 3))

# --- Chapter 1: two kinds of traffic ---
trans(seg_start('ch1')); chapter(at(55.0), 1, 'دو مدل ترافیک', 'سبک و سنگین')
cue(type='traffic', t=at(58.2), dur=at(72.4) - at(58.2), title='دو مدل ترافیک')
sfx(at(58.2), 'ui_premium', -13)
cue(type='key', t=at(76.2), dur=3.2, text='سرعت کمتر از ۱۰ کیلومتر', size=46)
sfx(at(76.2), 'ui_open', -16)
cue(type='key', t=at(81.6), dur=3.6, text='هر ۵ تا ۱۰ متر یک توقف', size=46)
sfx(at(81.6), 'ui_open', -16)
cue(type='key', t=at(90.6), dur=3.2, text='سربالایی؟ داستان فرق می‌کنه', size=46)
sfx(at(90.6), 'ui_open', -16)
# --- Chapter 2: flat road, alone ---
trans(at(106.0)); chapter(at(106.0), 2, 'جاده‌ی صاف', 'تک‌سرنشین · ترافیک سنگین')
cue(type='badge', t=at(107.6), dur=3.2, value='۱', label='دنده'); sfx(at(107.6), 'gear', -11)
P2 = at(109.3)
cue(type='pedals', t=P2, dur=at(156.0) - P2, keys=[
    [0, 1, 1, 0], [at(115.0) - P2, 1, 1, 0], [at(116.0) - P2, .55, 1, 0], [at(122.2) - P2, .55, 1, 0], [at(122.9) - P2, .55, 0, 0],
    [at(130.6) - P2, .55, 0, 0], [at(131.6) - P2, 0, 0, 0], [at(141.4) - P2, 0, 0, 0], [at(142.2) - P2, 0, 0, .5],
    [at(147.9) - P2, 0, 0, .5], [at(148.6) - P2, 0, 0, 0], [at(152.6) - P2, 0, 0, 0], [at(153.2) - P2, 1, 0, 0], [at(153.9) - P2, 1, 1, 0]])
sfx(P2, 'ui_premium', -15)
cue(type='key', t=at(115.4), dur=3.0, text='کلاچ تا نقطه‌ی درگیری', size=46); sfx(at(115.4), 'ui_open', -16)
cue(type='emoji', t=at(121.0), dur=1.6, name='flushed', x=1390, y=330, size=220); sfx(at(121.0), 'pop', -17)
cue(type='key', t=at(126.7), dur=2.4, text='بدون گاز!', big=True, color='y', size=88); sfx(at(126.7), 'hit_soft', -13)
cue(type='key', t=at(141.4), dur=3.2, text='سرعت بیشتر: فقط گاز، بدون کلاچ', size=46); sfx(at(141.4), 'ui_open', -16)
cue(type='key', t=at(152.4), dur=2.8, text='توقف: کلاچ + ترمز', size=46); sfx(at(152.4), 'ui_open', -16)
# --- Chapter 3: five passengers ---
trans(at(156.3)); chapter(at(156.3), 3, 'جاده‌ی صاف', 'پنج سرنشین · ماشین سنگین')
cue(type='people', t=at(163.2), dur=3.0); sfx(at(163.2), 'pop_soft', -15)
P3 = at(169.3)
cue(type='pedals', t=P3, dur=at(186.0) - P3, keys=[
    [0, 1, 1, 0], [at(174.3) - P3, 1, 1, 0], [at(175.0) - P3, .6, 1, 0], [at(176.0) - P3, .6, 0, 0], [at(176.6) - P3, .6, 0, .3],
    [at(179.6) - P3, .6, 0, .3], [at(181.4) - P3, 0, 0, .3]])
sfx(P3, 'ui_premium', -15)
cue(type='key', t=at(183.8), dur=3.0, text='بدون گاز حرکت نمی‌کنه', size=46); sfx(at(183.8), 'ui_open', -16)
cue(type='key', t=at(193.4), dur=3.6, text='کمی گاز بیشتر = فشار کمتر به موتور', size=46); sfx(at(193.4), 'ui_open', -16)
# --- Chapter 4: uphill ---
trans(at(202.8)); chapter(at(202.8), 4, 'سربالایی', 'ترافیک در شیب')
cue(type='frame', t=at(212.0), dur=at(240.0) - at(212.0), label='سربالایی', a=0.45)
cue(type='key', t=at(241.3), dur=2.0, text='اگه ترمز رو ول کنیم...', size=46); sfx(at(241.3), 'ui_open', -16)
cue(type='key', t=at(243.6), dur=2.4, text='عقب میره!', big=True, color='y', size=96); sfx(at(243.6), 'error', -12)
cue(type='emoji', t=at(243.8), dur=1.8, name='scream', x=1500, y=300, size=250); sfx(at(243.8), 'pop', -17)
cue(type='key', t=at(262.0), dur=2.6, text='ترفند: ترمز دستی', big=True, color='w', size=84); sfx(at(262.0), 'hit_soft', -13)
cue(type='tag', t=at(266.55), dur=1.7, box=[700, 640, 560, 400], text='ترمز دستی', labelPos='top'); sfx(at(266.55), 'click_digital', -14)
cue(type='key', t=at(273.8), dur=3.0, text='پا رو از ترمز برنداریم', size=46); sfx(at(273.8), 'ui_open', -16)
L4 = at(280.6)
cue(type='list', t=L4, dur=at(321.0) - L4, title='مراحل حرکت در سربالایی', size=44, w=700, x=1150, y=250,
    items=['ترمز دستی بالا', 'کلاچ تا ته', 'دنده یک', 'کلاچ تا نقطه‌ی لرزش', 'گاز + خواباندن ترمز دستی', 'کلاچ آرام بالا'],
    times=[at(280.8) - L4, at(282.5) - L4, at(285.3) - L4, at(292.9) - L4, at(305.4) - L4, at(316.9) - L4])
for rt in (280.8, 282.5, 285.3, 292.9, 305.4, 316.9): sfx(at(rt), 'pop_item', -14)
cue(type='key', t=at(300.8), dur=3.0, text='دیگه به هیچ عنوان عقب نمیره', size=44, x=560); sfx(at(300.8), 'ui_open', -17)
# pedal-cam repeat
P4 = at(344.2)
cue(type='pedals', t=P4, dur=at(381.5) - P4, keys=[
    [0, 0, 1, 0], [at(352.4) - P4, 0, 1, 0], [at(353.2) - P4, 1, 1, 0], [at(361.5) - P4, 1, 1, 0], [at(362.7) - P4, .55, 1, 0],
    [at(366.7) - P4, .55, 1, 0], [at(367.3) - P4, .55, 0, 0], [at(371.6) - P4, .55, 0, 0], [at(372.5) - P4, .55, 0, .5],
    [at(379.6) - P4, .55, 0, .5], [at(381.0) - P4, .2, 0, .5]])
sfx(P4, 'ui_premium', -15)
cue(type='tag', t=at(345.2), dur=2.6, box=[900, 560, 560, 460], text='ترمز دستی بالا', labelPos='top')
trans(at(386.9))
cue(type='key', t=at(387.2), dur=3.0, text='یک بار دیگه، سریع‌تر', big=True, color='w', size=76); sfx(at(387.2), 'whoosh_cine', -13)
cue(type='badge', t=at(398.6), dur=3.0, value='۱', label='دنده'); sfx(at(398.6), 'gear', -11)
cue(type='key', t=at(416.6), dur=3.2, text='حتی یک سانت هم عقب نرفت', big=True, color='y', size=78); sfx(at(416.6), 'success', -13)
cue(type='emoji', t=at(416.9), dur=2.2, name='cool', x=1560, y=300, size=240)
cue(type='key', t=at(433.3), dur=3.4, text='ماشین سنگین = گاز بیشتر', size=46); sfx(at(433.3), 'ui_open', -16)
cue(type='key', t=at(446.3), dur=3.4, text='مقدار گاز برای هر ماشین فرق داره', size=44); sfx(at(446.3), 'ui_open', -17)
# --- Chapter 5: light traffic ---
trans(at(457.4)); chapter(at(457.7), 5, 'ترافیک سبک', 'بزرگراه و جاده')
cue(type='key', t=at(472.3), dur=3.2, text='حداقل سرعت حدود ۲۰', size=46); sfx(at(472.3), 'ui_open', -16)
cue(type='badge', t=at(481.0), dur=3.4, value='۱/۲', label='دنده'); sfx(at(481.0), 'gear', -11)
cue(type='key', t=at(483.3), dur=2.6, text='نیازی به کلاچ نیست', big=True, color='w', size=76); sfx(at(483.3), 'hit_soft', -14)
cue(type='tag', t=at(498.4), dur=3.4, box=[700, 470, 380, 360], text='دور موتور حدود ۱۰۰۰', labelPos='top'); sfx(at(498.4), 'click_digital', -14)
cue(type='key', t=at(505.6), dur=3.6, text='دور موتور به ۱۰۰۰ رسید ← کلاچ', big=True, color='y', size=70); sfx(at(505.6), 'hit_soft', -13)
cue(type='key', t=at(509.0), dur=3.0, text='بالای ۱۰۰۰؟ کلاچ لازم نیست', size=44, y=820); sfx(at(509.0), 'ui_open', -17)
# recap
L5 = at(545.0)
cue(type='list', t=L5, dur=at(558.0) - L5, title='تا اینجا گفتیم', size=46, w=640, x=1200, y=280,
    items=['ترافیک سبک', 'ترافیک سنگین', 'سربالایی و سرپایینی', 'تک‌سرنشین و چندسرنشین'],
    times=[at(545.2) - L5, at(546.8) - L5, at(548.9) - L5, at(555.7) - L5])
for rt in (545.2, 546.8, 548.9, 555.7): sfx(at(rt), 'pop_item', -14)
# --- Chapter 6: downhill tip (talking head) ---
chapter(at(558.4), 6, 'نکته‌ی آخر', 'سرپایینی در ترافیک')
cue(type='key', t=at(563.7), dur=3.4, text='ترافیک سنگین: خلاص + ترمز', size=46); sfx(at(563.7), 'ui_open', -16)
cue(type='emoji', t=at(575.0), dur=2.0, name='fire', x=1500, y=330, size=230); sfx(at(575.0), 'pop', -16)
cue(type='key', t=at(575.4), dur=3.0, text='ترمز داغ می‌کنه!', big=True, color='y', size=80); sfx(at(575.4), 'hit_soft', -14)
cue(type='badge', t=at(583.0), dur=3.4, value='۱/۲', label='دنده'); sfx(at(583.0), 'gear', -11)
cue(type='key', t=at(601.5), dur=3.6, text='ترمز ضربه‌ای، نه یکسره', big=True, color='w', size=80); sfx(at(601.5), 'hit_soft', -14)
# outro: next episode teaser + subscribe
cue(type='roundabout', t=at(620.0), dur=at(627.4) - at(620.0), title='قسمت بعد: دور میدان', sub='میدان · دوربرگردان · پل')
sfx(at(620.0), 'ui_premium', -13)
cue(type='key', t=at(636.6), dur=3.0, text='لایک و سابسکرایب یادت نره', size=46); sfx(at(636.6), 'ui_open', -15)
cue(type='emoji', t=at(636.8), dur=2.6, name='thumbsup', x=1420, y=760, size=200)

cue(type='endcard', t=TOTAL, dur=3.5)
json.dump(EDL, open('edl.json', 'w'), ensure_ascii=False, indent=1)
json.dump(sorted(C, key=lambda q: q['t']), open('cues.json', 'w'), ensure_ascii=False, indent=1)
json.dump(sorted(SFX, key=lambda q: q['t']), open('sfx.json', 'w'), ensure_ascii=False, indent=1)
MUSIC = [  # (track, out_start, out_end, base gain dB, fade in, fade out, track offset)
    dict(track='cyberpunk-city', start=0.0, end=INTRO_END + 0.8, gain=-17, fi=0.05, fo=1.8, off=4.0),
    dict(track='deep-techno-ambience', start=at(386.9), end=at(421.3), gain=-24, fi=1.0, fo=2.5, off=10.0),
    dict(track='digital-clouds', start=at(617.6), end=TOTAL + 3.5, gain=-21, fi=1.5, fo=3.0, off=0.0),
]
json.dump(dict(music=MUSIC, trans=TRANS, total=TOTAL, intro_end=INTRO_END, face_raw=FACE_RAW), open('meta.json', 'w'), indent=1)
print(f'total {TOTAL:.2f}s  intro_end {INTRO_END:.2f}s  segs {len(EDL)}  cues {len(C)}  sfx {len(SFX)}')
