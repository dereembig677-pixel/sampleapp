# Edit plan: builds timeline.json + sprites.json (rendered by sprite.js)
import json, re

W = json.load(open("words.json", encoding="utf8"))
YEL = "#FFD60A"
DUR = 123.70

# ---------------------------------------------------------------- subtitles
# one chunk per line; "-" prefix = hidden (a graphic carries those words)
# {word} = yellow highlight; "a||b" = spoken a, displayed b; "!" prefix = big emphasis
CHUNKS = """
درود بر شما عزیزان
امیدوارم هر کجا که هستید
سالم و تندرست باشید
-بنده فرزام عابدینی هستم
-رتبه چهل و یک کنکور
-سال نود و دو تجربی
-و مدرس و معلم درس فیزیک
-و دانشجوی سال آخر پزشکی
این سال‌ها افتخار همراهی با
-ده رتبه تک‌رقمی
-بیش از سی رتبه دورقمی
-و چندصد رتبه سه‌رقمی
رو داشتم
از امسال
در کنار دوره‌ها و کلاس‌های خودم
-بخشی تحت عنوان آموزش رایگان
برای شما عزیزان آماده کردم
که حتی اگر
دانش‌آموز من نباشید
یا اصلا {خودخوان} بخونید
و دبیری هم نداشته باشید
بتونید با این مطالب
و با این محتواها
کل {فیزیک دبیرستان} رو
به درستی و
!صفر تا صد
یاد بگیرید
ما در بخش {آموزش رایگان}
در قالب ویدیوهای کوتاه
پونزده الی بیست دقیقه‌ای||{۱۵ الی ۲۰} دقیقه‌ای
-درست بیاموزیم
مطالب و مباحث
فیزیک دبیرستان رو
به درستی یاد خواهیم گرفت
-من در بخش فیزیک در عمل
نمودها و مثال‌های واقعی
از کاربرد علم فیزیک
در زندگی روزمره
رو براتون آماده می‌کنم
که این درس‌ها براتون
خیلی {شیرین‌تر} باشه
-ما آزمون‌های قلم‌چی ماز و خیلی سبز
رو به طور کامل
در ویدیوهای داخل کانال
{تحلیل} می‌کنیم
و دیگر آزمون‌ها
سوالات خوبشون رو براتون
به صورت {گلچین‌شده}
کار می‌کنم و تحلیل می‌کنم
تا اون‌ها رو هم یاد بگیرید
و سرآخر
در قالب ویدیوها و پادکست‌های
-من اگر جای شما بودم
بهتون خواهم گفت
که اگر من
به عنوان
-رتبه چهل و یک کنکور
و با این تجربه‌ای
که در این سال‌ها کسب کردم
جای شما بودم
امروز
!{چجوری} برای کنکور درس می‌خوندم
!{چجوری} تست می‌زدم
!{چجوری} مرور می‌کردم
!{چجوری} آزمون می‌دادم
و تمامی سوالات
و بخش‌های مبهمی رو
که در ذهن شما
شاید وجود داشته باشه
رو براتون برطرف می‌کنم
اگر دوست دارید
از این محتواها استفاده کنید
پیشنهاد می‌کنم
در کانال تلگرام بنده
حاضر باشید
اونجا جوین بشید
و از این ویدیوها و مطالب
که در کانال تلگرامم
پیج اینستاگرام
آپارات یوتیوب
و سایت خودم
قرار می‌گیره
به طور کامل و
!تماما رایگان
بتونید همیشه
استفاده بفرمایید
امیدوارم که هر کجا هستید
موفق و پیروز باشید
""".strip().splitlines()

def strip_marks(s):
    return s.replace("{", "").replace("}", "")

subs, wi = [], 0
for line in CHUNKS:
    hidden = line.startswith("-"); big = line.startswith("!")
    line = line.lstrip("-!")
    spoken, disp = (line.split("||") + [None])[:2]
    toks = strip_marks(spoken).split()
    seg = W[wi:wi + len(toks)]
    assert [x["w"] for x in seg] == toks, (toks, [x["w"] for x in seg])
    wi += len(toks)
    subs.append(dict(text=disp or spoken, s=seg[0]["s"], e=seg[-1]["e"], hidden=hidden, big=big,
                     words=seg))
assert wi == len(W), (wi, len(W))
for i, c in enumerate(subs):  # hold until next chunk if the gap is short
    nxt = subs[i + 1]["s"] if i + 1 < len(subs) else DUR
    c["e2"] = nxt - 0.02 if nxt - c["e"] < 0.6 else c["e"] + 0.25

def wt(word, after=0.0, n=0):
    """start time of the n-th occurrence of `word` after time `after`"""
    hits = [x for x in W if x["w"] == word and x["s"] >= after]
    return hits[n]["s"]

# ---------------------------------------------------------------- B-roll (sepia film inserts)
BROLL = [  # out_start, out_end, clip, clip_in
    (25.70, 28.30, "4761", 1.0),
    (28.30, 31.45, "9011", 3.0),
    (50.25, 52.45, "744", 4.0),
    (52.45, 54.30, "43495", 1.5),
    (54.30, 56.55, "4369", 3.0),
    (62.35, 65.85, "20468", 6.0),
    (67.70, 70.60, "8926", 4.0),
]
BROLL_RANGES = [(25.70, 31.45), (50.25, 56.55), (62.35, 65.85), (67.70, 70.60)]

# ---------------------------------------------------------------- zoom plan (punch-ins = "cuts")
ZOOM = [  # start, scale
    (0.0, 1.00), (4.15, 1.14), (8.60, 1.00), (18.50, 1.12), (22.75, 1.00), (31.45, 1.12),
    (34.20, 1.00), (38.10, 1.12), (42.70, 1.00), (56.55, 1.12), (58.95, 1.00), (65.85, 1.12),
    (70.60, 1.00), (73.90, 1.12), (77.20, 1.00), (80.20, 1.14), (87.20, 1.00), (94.20, 1.12),
    (100.85, 1.00), (119.70, 1.00),
]

# ---------------------------------------------------------------- sprites
SP = []   # sprite specs for sprite.js
GR = []   # graphic groups for the compositor

SHADOW = "0 6px 22px rgba(0,0,0,.65), 0 2px 4px rgba(0,0,0,.5)"
YGLOW = "0 0 26px rgba(255,214,10,.55), 0 0 6px rgba(255,214,10,.35), 0 6px 18px rgba(0,0,0,.6)"
WGLOW = "0 0 22px rgba(255,255,255,.35), 0 6px 18px rgba(0,0,0,.6)"

def hl(text, base_style="", ystyle=None):
    ystyle = ystyle or f"color:{YEL};text-shadow:{YGLOW}"
    return re.sub(r"\{([^}]+)\}", lambda m: f'<span style="{ystyle}">{m.group(1)}</span>', text)

def group(gid, parts_html, times, x, y, end, layer="front", css="", anim="blur", sfx=None, exit="blur",
          anchor="c"):
    """parts_html: block html where each part is wrapped as <p{k}>…</p{k}> tokens."""
    n = len(times)
    for k in range(n):
        html = parts_html
        for j in range(n):
            vis = "visible" if j == k else "hidden"
            html = html.replace(f"<p{j}>", f'<span class="pt" style="visibility:{vis}">').replace(f"</p{j}>", "</span>")
        SP.append(dict(id=f"{gid}_{k}", html=html, css=css))
    GR.append(dict(id=gid, n=n, t=times, x=x, y=y, end=end, layer=layer, anim=anim, exit=exit,
                   anchor=anchor))

# ---- chest subtitles
SUB_CSS = f"#c{{font-family:MExtraBold;font-size:88px;line-height:1.25;text-align:center;text-shadow:{SHADOW}}}"
BIG_CSS = f"#c{{font-family:MBlack;font-size:124px;line-height:1.2;text-align:center;text-shadow:{SHADOW}}}"
def in_broll(t):
    return any(a - 0.05 <= t < b for a, b in BROLL_RANGES)

for i, c in enumerate(subs):
    if c["hidden"]:
        continue
    text = c["text"]
    if c["big"] and "{" not in text:
        text = "{" + text + "}"
    html = "<p0>" + hl(text) + "</p0>"
    br = in_broll(c["s"])
    y = 960 if br else 1330
    group(f"sub{i:03d}", html, [c["s"] - 0.04], 540, y, c["e2"], layer="front",
          css=BIG_CSS if c["big"] else SUB_CSS, anim="sub", exit="fade")

# ---- title blocks (top zone, behind the speaker's head)
TB = "#c{text-align:center;line-height:1.08}"
def T(cls_font, size, color="#fff", glow=None):
    g = glow or SHADOW
    return f"font-family:{cls_font};font-size:{size}px;color:{color};text-shadow:{g}"

# 1) name card: «فرزام عابدینی» + role lines
t_f = wt("فرزام")
html = (f'<div style="margin-bottom:6px;{T("MExtraBold",58,YEL,YGLOW)}"><p1>مدرس فیزیک</p1>'
        f'<span style="{T("MLight",58)}"> <p2>|</p2> </span><p3>دانشجوی پزشکی</p3></div>'
        f'<div style="{T("MBlack",150,"#fff",WGLOW)}"><p0>فرزام عابدینی</p0></div>')
group("name", html, [t_f - 0.05, wt("مدرس"), wt("دانشجوی") - 0.25, wt("دانشجوی")],
      540, 330, 12.30, layer="back", css=TB, anim="word", sfx="text")

# 2) results block
html = ""
rows = [("۱۰", "رتبه تک‌رقمی", wt("ده")), ('<bdi dir="ltr">+۳۰</bdi>', "رتبه دورقمی", wt("بیش")), ("چندصد", "رتبه سه‌رقمی", wt("چندصد"))]
times = []
for k, (num, lab, t) in enumerate(rows):
    html += (f'<div><span style="{T("MBlack",92,YEL,YGLOW)}"><p{k}>{num}</p{k}></span>'
             f'<span style="{T("MExtraBold",58)}"><p{k}>&nbsp; {lab}</p{k}></span></div>')
    times.append(t - 0.05)
# a part tag may appear twice (number + label) -> fix replace logic by using same index (handled: replace all)
group("ranks", html, times, 540, 330, 18.50, layer="back", css="#c{text-align:center;line-height:1.02}",
      anim="pop", sfx="pop")

# 3) «آموزش رایگان»
html = (f'<div style="{T("MBold",62)}"><p0>بخشی</p0> <p1>تحت عنوان</p1></div>'
        f'<div style="{T("MBlack",168,YEL,YGLOW)}"><p2>آموزش رایگان</p2></div>')
group("free", html, [wt("بخشی"), wt("تحت"), wt("آموزش", 22) - 0.05], 540, 330, 25.62, layer="back",
      css=TB, anim="word", sfx="big")

# 4) the four sections: kicker + huge yellow title (the four phrases asked for: large & bold)
def section(gid, kicker, title, t_title, end, size=172, t_kick=None):
    html = (f'<div style="{T("MBold",60)}"><p0>{kicker}</p0></div>'
            f'<div style="{T("MBlack",size,YEL,YGLOW)}"><p1>{title}</p1></div>')
    group(gid, html, [t_kick if t_kick is not None else t_title - 0.45, t_title - 0.06], 540, 330, end,
          layer="back", css=TB, anim="slam", sfx="big")

section("sec1", "بخش اول", "درست بیاموزیم", wt("درست", 42), 48.20, t_kick=wt("پونزده") )
section("sec2", "بخش دوم", "فیزیک در عمل", wt("فیزیک", 48.5), 56.55, t_kick=wt("بخش", 48))
section("sec3", "بخش سوم", "تحلیل آزمون‌ها", wt("آزمون‌های", 59) - 0.25, 73.70, t_kick=wt("ما", 58.9))
section("sec4", "بخش چهارم", "من اگر جای شما بودم", wt("من", 77), 87.15, size=150, t_kick=wt("پادکست‌های"))

# exam brands as chips
CHIP = ("display:inline-block;background:rgba(32,22,14,.92);border:2px solid rgba(255,214,10,.55);"
        "border-radius:22px;padding:6px 34px 16px;margin:0 10px;" + T("MBlack", 70))
html = "".join(f'<p{k}><span style="{CHIP}">{n}</span></p{k}>' for k, n in enumerate(["قلم‌چی", "ماز", "خیلی سبز"]))
group("chips", html, [wt("قلم‌چی"), wt("ماز"), wt("خیلی", 61)], 540, 1320, 62.33, layer="front",
      css="#c{padding:50px}", anim="pop", sfx="pop")

# ---- CTA
def icon(name, size, color="#fff"):
    if name == "web":
        return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9">'
                '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2c3 3.2 3 16.8 0 20M12 2c-3 3.2-3 16.8 0 20"/></svg>')
    svg = open(f"assets/{name}.svg").read()
    return svg.replace("<svg ", f'<svg width="{size}" height="{size}" fill="{color}" ')

LAT = "font-family:Bebas;letter-spacing:2px;"
t_tg = wt("تلگرام")
html = (f'<div style="direction:ltr;display:flex;align-items:center;gap:26px;filter:drop-shadow(0 0 18px rgba(255,214,10,.35))">'
        f'<p0>{icon("telegram",104)}</p0>'
        f'<span style="{LAT}font-size:120px;color:#fff;text-shadow:{WGLOW}"><p1>@PHYSICS_</p1><p1><span style="color:{YEL}">FARZAM</span></p1></span></div>')
group("tg", html, [t_tg - 0.1, t_tg + 0.12], 540, 1150, 109.30, layer="front", css="#c{padding:50px}",
      anim="pop", sfx="pop")

ic = [("telegram", wt("تلگرامم")), ("instagram", wt("اینستاگرام")), ("aparat", wt("آپارات")),
      ("youtube", wt("یوتیوب")), ("web", wt("سایت"))]
html = ('<div style="direction:ltr;display:flex;gap:44px;justify-content:center;'
        'filter:drop-shadow(0 0 14px rgba(255,255,255,.3)) drop-shadow(0 6px 12px rgba(0,0,0,.6))">'
        + "".join(f"<p{k}>{icon(n, 96)}</p{k}>" for k, (n, _) in enumerate(ic)) + "</div>"
        + f'<div style="direction:ltr;margin-top:26px;{LAT}font-size:92px;color:#fff;text-shadow:{YGLOW}">'
          f'<p5>ABEDINIFARZAM<span style="color:{YEL}">.COM</span></p5></div>')
group("icons", html, [t for _, t in ic] + [wt("سایت") + 0.2], 540, 340, 119.60, layer="front",
      css="#c{text-align:center;padding:50px}", anim="pop", sfx="pop")

# outro card
html = (f'<div style="direction:ltr;display:flex;align-items:center;justify-content:center;gap:24px">'
        f'<p0>{icon("telegram",92)}</p0><span style="{LAT}font-size:104px;color:#fff;text-shadow:{WGLOW}"><p0>@PHYSICS_<span style="color:{YEL}">FARZAM</span></p0></span></div>'
        f'<div style="direction:ltr;display:flex;align-items:center;justify-content:center;gap:24px;margin-top:18px">'
        f'<p1>{icon("web",86)}</p1><span style="{LAT}font-size:92px;color:#fff;text-shadow:{WGLOW}"><p1>ABEDINIFARZAM<span style="color:{YEL}">.COM</span></p1></span></div>')
group("outro", html, [119.85, 120.25], 540, 840, DUR + 1, layer="front", css="#c{text-align:center;padding:50px}",
      anim="pop", sfx="pop")

# ---------------------------------------------------------------- sound cues
SFX = []
def cue(t, name, gain):
    SFX.append(dict(t=round(t, 3), f=name, g=gain))
for g in GR:
    if g["id"].startswith("sub"):
        continue
    if g["id"] in ("sec1", "sec2", "sec3", "sec4", "free"):
        cue(g["t"][-1] - 0.32, "whoosh_tonal.wav", -15)
        cue(g["t"][-1], "hit.mp3", -13)
    elif g["id"] == "name":
        cue(g["t"][0], "text3.wav", -16)
        cue(g["t"][1], "pop.mp3", -18)
    else:
        for t in g["t"]:
            cue(t, "pop.mp3", -17)
for a, b, clip, _ in BROLL:
    cue(a - 0.12, "whoosh1.wav", -21)
for a, b in BROLL_RANGES:
    cue(b - 0.12, "whoosh1.wav", -23)
for c in subs:
    if c["big"]:
        cue(c["s"] - 0.04, "click5.mp3", -20)
cue(wt("تماما"), "shine.mp3", -18)
cue(wt("سایت") + 0.2, "shine.mp3", -19)
cue(117.2, "riser.wav", -24)

json.dump(SP, open("sprites.json", "w"), ensure_ascii=False, indent=0)
json.dump(dict(groups=GR, broll=BROLL, broll_ranges=BROLL_RANGES, zoom=ZOOM, sfx=SFX, dur=DUR),
          open("timeline.json", "w"), ensure_ascii=False, indent=1)
print(len(SP), "sprites", len(GR), "groups", len(SFX), "cues")
