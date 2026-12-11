"""v3 edit - rebuilt from scratch in the style of the user's reference 22
(.claude/skills/video-references/references/22-persian-driving-longform-pink-hook-comments.mp4).
No colour grade, no relight. Writes edl3.json, cues3.json, sfx3.json, meta3.json (raw-second times mapped with at()).
"""
import json

FPS = 30
FACE_I = (.53, .40)   # intro talking head face centre (normalised)
FACE_O = (.50, .45)   # outro talking head
CLOSE = 1.25          # punch-in framing for zoom cuts

SEG = []
def seg(a, b, mode='norm', z=1.0, c=(.5, .5)):
    SEG.append(dict(v_in=round(a, 3), v_out=round(b, 3), mode=mode, z=z, cx=c[0], cy=c[1]))

# ---- cold-open hook: "دوستای کلیپی، چطورید" on a pink duotone, speaker cut out in front of the words ----
seg(0.40, 1.62, 'hook', 1.30, FACE_I)
# ---- intro talking head: continuous take, punch-in zoom cuts at sentence starts (no time removed) ----
cuts = [1.62, 3.40, 8.40, 12.90, 18.00, 22.20, 35.80, 38.20, 43.10, 47.20, 50.40, 52.55]
for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
    seg(a, b, 'norm', 1.0 if i % 2 == 0 else CLOSE, FACE_I)
# ---- body (POV / pedal cams): continuous, only the silent gaps between takes are removed ----
seg(52.55, 381.90); seg(386.90, 456.40); seg(457.40, 552.00)
# ---- outro talking head: zoom cuts at word boundaries ~every 5 s, short pauses tightened ----
words = json.load(open('work/ctc_full.json'))
starts = [w['s'] for w in words if 552.0 < w['s'] < 639.0]
keep = [(552.00, 593.40), (593.75, 627.60), (628.00, 636.20), (636.55, 639.60)]   # pauses -> 0.1-0.2 s
k = 0
for a, b in keep:
    t = a
    while t < b - 0.5:
        nxt = min([s for s in starts if s > t + 4.6] + [b])
        if b - nxt < 2.0: nxt = b
        seg(t, nxt, 'norm', 1.0 if k % 2 == 0 else 1.22, FACE_O); k += 1; t = nxt

EDL = []; t = 0.0
for s in SEG:
    d = s['v_out'] - s['v_in']
    EDL.append(dict(o_in=round(t, 3), o_out=round(t + d, 3), a_in=s['v_in'], mute=False, **s)); t += d
TOTAL = round(t, 3)
def at(rt):
    for e in EDL:
        if e['v_in'] - 1e-3 <= rt <= e['v_out'] + 1e-3: return round(e['o_in'] + rt - e['v_in'], 3)
    raise ValueError(rt)

C = []; SFX = []
def cue(**k): C.append(k); return k
def sfx(t, name, vol, **k): SFX.append(dict(t=round(t, 3), name=name, vol=vol, **k))
def sub(r0, r1, text):            # bottom subtitle (white, soft shadow, slides in with motion blur)
    cue(type='sub', t=at(r0), dur=round(at(r1) - at(r0), 3), text=text)
def key(r0, r1, text):            # keyword on the speaker's chest (pops in)
    cue(type='key', t=at(r0), dur=round(at(r1) - at(r0), 3), text=text); sfx(at(r0), 'pop_soft', -26)
def cap(r0, text, dur=2.6):       # sparse body caption (bottom)
    cue(type='sub', t=at(r0), dur=dur, text=text)

BLUR = []    # (t0, t1, dim) full-frame background blur for the comment cards
PIP = []     # (t0, t1, cx, cy, z) floating rounded video card over the blurred frame
LEAK = []    # warm light-leak flashes (output times)

# =========================== FIRST 30 s (mirrors the reference) ===========================
H0, H1 = EDL[0]['o_in'], EDL[0]['o_out']
cue(type='hook', t=H0, dur=round(H1 - H0, 3), layer='back',
    lines=[['دوستــــــــــای', 'p', 0.10], ['چطــــــــــور', 'w', 0.42], ['کلــــــــــیپی', 'r', 0.74]])
sfx(H0, 'whoosh_cine', -22); sfx(H0 + 0.12, 'sub_soft', -24); sfx(H1 - 0.05, 'whoosh_soft', -23)
sub(1.70, 3.30, 'سلام امیدوارم که حالتون خوب باشه')
key(5.30, 6.20, 'صفر تا صد')
sub(6.20, 8.30, 'رانندگی با خودروی دنده‌دستی')
sub(8.45, 10.00, 'خیلی ازش استفاده کردن')
sub(10.85, 12.60, 'ممنونم که حمایت کردید')
LEAK.append(at(8.40))
# comments mentioned -> cascade of dark YouTube comments over the blurred frame
c0, c1 = at(13.30), at(18.00)
BLUR.append((c0, c1, 0.9))
cue(type='cascade', t=c0, dur=round(c1 - c0, 3))
for k_ in range(4): sfx(c0 + 0.15 + k_ * 0.32, 'pop_tiny', -27)
cue(type='flash', t=c1 - 0.05, dur=0.22); sfx(c1 - 0.05, 'shine', -30)
sub(20.10, 21.40, 'امروز می‌خوام این کلیپو ضبط کنم')
# single comments read out one by one
s0, s1 = at(22.20), at(35.70)
BLUR.append((s0, s1, 0.62))
cue(type='single', t=s0, dur=round(s1 - s0, 3), items=[
    [0.0, '@ali_driver', '۳ روز پیش', ['دور میدون دقیقاً باید چیکار کنیم؟'], '۴۱۲', '#5B7DB1'],
    [at(25.70) - s0, '@reza.m78', '۱ هفته پیش', ['چه دنده‌ای بدیم؟ دنده یک بعد دو؟', 'کلاچ رو بگیریم یا نه؟'], '۸۵۶', '#6E9E86'],
    [at(31.40) - s0, '@mohsen.kh', '۵ روز پیش', ['تو ترافیک چطوری رانندگی کنیم؟'], '۱٫۲ هزار', '#C98B5B']])
for tt in (s0, at(25.70), at(31.40)): sfx(tt, 'whoosh_soft', -28); sfx(tt + 0.1, 'pop_tiny', -28)
cue(type='flash', t=s1 - 0.05, dur=0.22); sfx(s1 - 0.05, 'shine', -30)
# questions as chest keywords
key(38.85, 39.75, 'دنده چند؟')
key(39.80, 41.60, 'کلاچ کی؟')
key(41.70, 43.00, 'ترمز چطوری؟')
LEAK.append(at(38.20))
sub(45.20, 46.70, 'همه‌ی اون سؤالا رو جواب بدم')
sub(50.40, 52.50, 'بریم که با هم یاد بگیریم')
LEAK.append(at(52.55)); sfx(at(52.55) - 0.1, 'whoosh_soft', -24)

# =========================== BODY: sparse captions ===========================
for r, txt in [
    (55.55, 'دو مدل ترافیک'), (59.0, 'سبک و سنگین'), (61.6, 'ترافیک سنگین: تو شهر'), (65.4, 'ترافیک سبک: بزرگراه و جاده'),
    (76.3, 'سرعت کمتر از ۱۰ کیلومتر'), (81.0, 'هر ۵ تا ۱۰ متر یه توقف'), (89.8, 'سربالایی قضیه فرق می‌کنه'),
    (107.6, 'دنده یک'), (109.5, 'پا روی کلاچ و ترمز'), (115.0, 'کلاچ رو کم‌کم برمی‌داریم'), (120.45, 'ماشین شروع می‌کنه لرزیدن'),
    (122.4, 'پا از روی ترمز'), (126.7, 'حتی گاز نمی‌دیم'), (141.4, 'حالا گاز'), (152.6, 'توقف: کلاچ + ترمز'),
    (158.8, 'پنج نفر سرنشین'), (167.6, 'یه خورده گاز'), (183.8, 'بدون گاز حرکت نمی‌کنه'),
    (203.8, 'سربالایی'), (217.9, 'یه کوچه‌ی شیب‌دار'), (241.3, 'ترمز رو ول کنیم...'), (243.6, 'ماشین عقب میره'),
    (262.0, 'یه ترفند'), (280.7, 'ترمز دستی بالا'), (282.9, 'کلاچ کامل'), (285.3, 'دنده یک'),
    (292.9, 'کلاچ تا نقطه‌ی لرزش'), (301.7, 'به هیچ عنوان عقب نمیره'), (305.4, 'گاز بیشتر'),
    (310.0, 'ترمز دستی رو می‌خوابونم'), (316.9, 'کلاچ آروم بالا'), (323.1, 'از روی پدال‌ها'),
    (387.0, 'یه بار دیگه، سریع‌تر'), (416.6, 'حتی یک سانت عقب نرفت'), (433.3, 'ماشین سنگین‌تر = گاز بیشتر'),
    (458.1, 'ترافیک سبک'), (472.3, 'حداقل سرعت حدود ۲۰'), (481.0, 'دنده یک یا دو'), (483.3, 'نیازی به کلاچ نیست'),
    (505.6, 'دور ۱۰۰۰ ← کلاچ'), (546.1, 'سبک · سنگین · سربالایی · سرپایینی'),
    (563.7, 'خلاص + ترمز'), (575.4, 'ترمز داغ می‌کنه'), (601.5, 'ترمز ضربه‌ای، نه یکسره')]:
    cap(r, txt)
# floating rounded video cards (zoomed detail over the blurred frame)
for r0, r1, cx, cy, z, txt in [(266.4, 269.4, .52, .78, 1.9, 'ترمز دستی'), (498.3, 502.8, .456, .59, 2.2, 'دور موتور حدود ۱۰۰۰')]:
    PIP.append((at(r0), at(r1), cx, cy, z)); BLUR.append((at(r0), at(r1), 0.7))
    cue(type='piplabel', t=at(r0), dur=round(at(r1) - at(r0), 3), text=txt)
    sfx(at(r0), 'whoosh_soft', -27); sfx(at(r1) - 0.3, 'scene_out', -30)
# "please stand by" TV card on the switch from POV back to the talking head
cue(type='standby', t=at(552.0) - 0.9, dur=0.9)
sfx(at(552.0) - 0.9, 'syn_static', -27, dur=0.9)
# outro: next-episode YouTube page sheet + subscribe button
cue(type='ytsheet', t=at(617.7), dur=round(at(627.4) - at(617.7), 3),
    title='آموزش رانندگی دور میدان، دوربرگردان و پل | قسمت بعد')
sfx(at(617.7), 'whoosh_soft', -25)
cue(type='subscribe', t=at(636.0), dur=round(TOTAL - at(636.0) + 0.6, 3))
sfx(at(636.0), 'pop_glass', -26); sfx(at(636.0) + 0.9, 'tick', -26); sfx(at(636.0) + 0.95, 'pop_tiny', -28)

json.dump(EDL, open('edl3.json', 'w'), ensure_ascii=False, indent=1)
json.dump(sorted(C, key=lambda q: q['t']), open('cues3.json', 'w'), ensure_ascii=False, indent=1)
json.dump(sorted(SFX, key=lambda q: q['t']), open('sfx3.json', 'w'), ensure_ascii=False, indent=1)
MUSIC = [dict(track='digital-clouds', start=0.0, end=TOTAL + 1.2, gain=-25, fi=0.3, fo=2.0, off=0.0)]
json.dump(dict(music=MUSIC, total=TOTAL, hook=[H0, H1], blur=BLUR, pip=PIP, leak=LEAK,
               face_raw=[[0, 52.5], [552.0, 640]]), open('meta3.json', 'w'), indent=1)
print(f'total {TOTAL:.2f}s segs {len(EDL)} cues {len(C)} sfx {len(SFX)}')
