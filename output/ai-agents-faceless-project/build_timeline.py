"""Storyboard + subtitles on the edited timeline. Every on-screen item is cued to the word that introduces it.
usage: python3 -I build_timeline.py edit.json timeline.json"""
import sys, json, re

E = json.load(open(sys.argv[1]))
LINES = {l["id"]: l["words"] for l in E["lines"]}
END_CARD = 4.0
DUR = round(LINES[87][-1]["e"] + 0.6 + END_CARD, 2)
LEAD = 0.15  # visuals land slightly before the word (reference: 2-6 frames early)

def strip(w): return re.sub(r"[،؛.؟?:!,]", "", w.replace("\u200c", ""))
def W(line, sub=None, nth=0):
    ws = LINES[line]
    if sub is None: return ws[0]["s"]
    hits = [w for w in ws if strip(sub) in strip(w["t"])]
    if len(hits) <= nth: raise KeyError((line, sub))
    return hits[nth]["s"]
def LS(line): return LINES[line][0]["s"] - 0.3   # scene start before a line

Y = "#FFD60A"
def w(t, hl=False): return {"t": t, "c": Y} if hl else {"t": t}

scenes = []
def add(type_, start, **kw):
    scenes.append(dict(type=type_, s=round(start, 3), **kw))
def rel(t, sc_start): return round(t - sc_start - LEAD, 3)

# ---------------- storyboard ----------------
s = 0.0
add("title", s, kicker="راهنمای انتخاب ایجنت", lines=[[w("کدوم"), w("ایجنت", 1), w("هوش مصنوعی")], [w("به درد تو می‌خوره؟")]])
s = LS(1); add("statement", s, icon="q", lines=[[w("این"), w("همه"), w("ایجنت", 1)], [w("کدومش"), w("به درد"), w("کار تو"), w("می‌خوره؟")]], size=80)
s = LS(2); add("items", s, heading="ایجنت‌هایی که بررسی می‌کنیم", cw=290, gap=30, ch=300, items=[
    dict(icon="laptop", label="Claude", sub="Desktop", ltr=1, ltr2=1, at=rel(W(2, "Claude"), s)),
    dict(icon="chat", label="ChatGPT", sub="Desktop", ltr=1, ltr2=1, at=rel(W(2, "ChatGPT"), s)),
    dict(icon="loop", label="Hermes", sub="Agent", ltr=1, ltr2=1, at=rel(W(2, "Hermes"), s)),
    dict(icon="phone", label="OpenClaw", sub="Open Source", ltr=1, ltr2=1, at=rel(W(2, "OpenClaw"), s)),
    dict(icon="cloud", label="Manus", sub="Cloud", ltr=1, ltr2=1, at=rel(W(2, "Manus"), s))])
s = LS(3) + 0.45; add("items", s, heading="اصلاً فرقشون چیه؟", cw=420, gap=40, ch=300, items=[
    dict(icon="coin", label="کدوم رایگانه؟", at=rel(W(3, "رایگانه"), s)),
    dict(icon="laptop", label="کدوم روی سیستم خودت؟", lsize=36, at=rel(W(3, "سیستم"), s))])
s = LS(4); add("flow", s, heading="خیلی‌ها همین‌جا گیر می‌کنن", cw=330, steps=[
    dict(icon="laptop", label="نصبش می‌کنن", at=rel(W(4, "نصب"), s)),
    dict(icon="q", label="جواب نمی‌ده", at=rel(W(4, "جواب"), s)),
    dict(icon="user", label="بی‌خیالش می‌شن", at=rel(W(4, "بی‌خیالش"), s))])
# chapter 1
s = LS(5); add("chapter", s, num=1, icon="chat", kicker="بخش اول", title="چت‌بات یا ایجنت؟", sub="تفاوتشون چیه و چرا مهمه")
s = LS(6); add("compare", s, leftAt=rel(W(7, "ایجنت"), s),
    right=dict(icon="chat", title="چت‌بات", sub="می‌پرسی، یه متن تحویل می‌گیری", steps=["سؤال", "یک متن", "تمام"], ats=[rel(W(6, "بپرسی"), s), rel(W(6, "متن"), s), rel(W(6, "کارش"), s)]),
    left=dict(icon="loop", title="ایجنت", sub="هدف می‌دی، خودش انجامش می‌ده", steps=["مسیر", "اجرا", "سنجش", "مرحله‌ی بعد"], ats=[rel(W(8, "مسیر"), s), rel(W(8, "اجرا"), s), rel(W(8, "می‌سنجه"), s), rel(W(8, "بعدی"), s)]))
s = LS(9); add("flow", s, heading="مثال: گزارش فروش این ماه", cw=300, steps=[
    dict(icon="file", label="باز کردن اکسل", at=rel(W(9, "اکسلت"), s)),
    dict(icon="gear", label="جمع‌وجور اعداد", at=rel(W(9, "اعداد"), s)),
    dict(icon="chart", label="رسم نمودار", at=rel(W(9, "نمودار"), s)),
    dict(icon="check", label="فایل نهایی", at=rel(W(9, "نهایی"), s))])
# chapter 2
s = LS(10); add("chapter", s, num=2, icon="gear", kicker="بخش دوم", title="یه ایجنت از چی ساخته شده؟", sub="پنج بخش اصلی")
s = LS(11); add("anatomy", s, center="ایجنت", parts=[
    dict(icon="brain", label="مغز", sub="مثل Claude یا Gemini", at=rel(W(12, "مغز"), s)),
    dict(icon="tool", label="ابزارها", sub="فایل، اینترنت، نرم‌افزار", at=rel(W(14, "ابزارها"), s)),
    dict(icon="memory", label="حافظه", sub="یادش می‌مونه چی کار کرده", at=rel(W(16, "حافظه"), s)),
    dict(icon="plug", label="درگاه ارتباطی", sub="اپ، مرورگر، تلگرام", at=rel(W(18, "درگاه"), s)),
    dict(icon="pin", label="محل انجام کار", sub="مهم‌ترین بخش", at=rel(W(20, "محل"), s))])
s = LS(22); add("items", s, heading="ایجنت دقیقاً کجا کار می‌کنه؟", cw=400, gap=40, ch=300, items=[
    dict(icon="laptop", label="لپ‌تاپ خودت", at=rel(W(23, "لپ‌تاپ"), s)),
    dict(icon="cloud", label="سرور شرکت سازنده", lsize=36, at=rel(W(23, "سرور"), s)),
    dict(icon="server", label="سرور خودت", at=rel(W(23, "سروری"), s))])
s = LS(24); add("statement", s, icon="pin", lines=[[w("بر اساس"), w("محل اجرا")], [w("سه", 1), w("گروه", 1), w("ایجنت")]],
    sub="هیچ‌کدوم مطلقاً از بقیه سرتر نیست")
s = LS(27); add("groups", s, heading="سه گروه ایجنت", groups=[
    dict(icon="laptop", title="دسکتاپ", sub="روی سیستم خودت", agents=["Claude Desktop", "ChatGPT Desktop"], at=rel(W(27, "اول"), s)),
    dict(icon="cloud", title="ابری", sub="روی سرور شرکت سازنده", agents=["Manus", "Gemini Spark"], at=rel(W(29, "دوم"), s)),
    dict(icon="phone", title="شخصی و اوپن‌سورس", sub="رایگان، راه‌اندازی با خودت", agents=["OpenClaw", "Hermes Agent"], at=rel(W(32, "سوم"), s))])
# chapter 3: desktop
s = LS(35); add("chapter", s, num=3, icon="laptop", kicker="گروه اول", title="ایجنت‌های دسکتاپ", sub="روی سیستم خودت نصب می‌شن")
s = LS(36); add("agent", s, icon="laptop", name="Claude Desktop", tag="گروه ۱ · دسکتاپ", num=1, facts=[
    dict(head=1, t="سه فضا", at=rel(W(37, "سه"), s)),
    dict(t="Chat — گفت‌وگوی معمولی", at=rel(W(38, "Chat"), s)),
    dict(t="Cowork — سپردن کار، بدون کدنویسی", at=rel(W(39, "Cowork"), s)),
    dict(t="Code — همون Claude Code، گرافیکی", at=rel(W(40, "Code"), s)),
    dict(head=1, t="تغییر جدید", at=rel(W(41, "تغییر"), s)),
    dict(t="تسک‌های Cowork در Pro و Max روی فضای ابری", at=rel(W(41, "Pro"), s)),
    dict(t="اجرای کاملاً محلی؟ بخش Code", at=rel(W(42, "اصرار"), s))])
s = LS(43); add("verdict", s, name="Claude Desktop", limitsAt=rel(W(44, "ولی"), s),
    good=[dict(t="کارهای تحلیلی و متنی", at=rel(W(44, "تحلیلی"), s)), dict(t="کار با فایل، با دقت بالا", at=rel(W(44, "دقت"), s))],
    limits=[dict(t="Cowork رایگان نیست", at=rel(W(44, "رایگان"), s)), dict(t="سهمیه رو خیلی بیشتر مصرف می‌کنه", at=rel(W(44, "مصرف"), s))])
s = LS(45); add("agent", s, icon="chat", name="ChatGPT Desktop", nameSize=60, tag="گروه ۱ · دسکتاپ", num=2, facts=[
    dict(head=1, t="سه حالت", at=rel(W(46, "سه"), s)),
    dict(t="Chat — پرسش و پاسخ", at=rel(W(47, "Chat"), s)),
    dict(t="Work — کارهای چندمرحله‌ای", at=rel(W(47, "Work"), s)),
    dict(t="خروجی کامل: گزارش، اسلاید، جدول", at=rel(W(47, "گزارش"), s)),
    dict(t="Codex — برنامه‌نویسی و کار فنی", at=rel(W(48, "Codex"), s)),
    dict(head=1, t="نسخه‌ی قدیمی داری؟", at=rel(W(49, "قدیمی"), s)),
    dict(t="برای Work اپ جدید رو نصب کن", at=rel(W(49, "Work"), s))])
s = LS(50); add("verdict", s, name="ChatGPT Desktop", limitsAt=rel(W(53, "فقط"), s),
    good=[dict(t="هر سه حالت برای کاربر رایگان", at=rel(W(51, "رایگان"), s)), dict(t="نقطه‌ی شروع بدون هزینه", at=rel(W(52, "هزینه"), s))],
    limits=[dict(t="Work سهمیه رو سریع مصرف می‌کنه", at=rel(W(53, "سریع"), s))])
# chapter 4: cloud
s = LS(54); add("chapter", s, num=4, icon="cloud", kicker="گروه دوم", title="ایجنت‌های ابری", sub="همه‌چیز روی سرور شرکت سازنده")
s = LS(55); add("agent", s, icon="cloud", name="Manus", tag="گروه ۲ · ابری", num=3, facts=[
    dict(t="ایجنت همه‌کاره، متعلق به Meta", at=rel(W(56, "همه‌کاره"), s)),
    dict(t="کاملاً روی فضای ابری", at=rel(W(56, "کاملاً"), s)),
    dict(t="سرچ، تحقیق و ساخت فایل نهایی", at=rel(W(57, "سرچ"), s)),
    dict(head=1, t="مثال", at=rel(W(58, "مثلاً"), s)),
    dict(t="۱۰ رقیب + جدول مقایسه‌ی قیمت", at=rel(W(58, "رقیب"), s)),
    dict(t="فوق‌العاده برای کارهای باز و مبهم", at=rel(W(59, "مبهم"), s)),
    dict(head=1, t="قیمت", at=rel(W(60, "پلن"), s)),
    dict(t="پلن رایگان · پولی از ۲۰ دلار", at=rel(W(60, "رایگان"), s))])
s = LS(61); add("verdict", s, name="Manus", limitsAt=rel(W(62, "ولی"), s),
    good=[dict(t="نمی‌خوای چیزی نصب کنی", at=rel(W(61, "نصب"), s)), dict(t="منابع سیستمت درگیر نشه", at=rel(W(61, "منابع"), s))],
    limits=[dict(t="فایل‌ها روی سرور یه شرکت دیگه", at=rel(W(62, "سرور"), s)), dict(t="با اطلاعات محرمانه احتیاط کن", at=rel(W(62, "حساس"), s))])
s = LS(63); add("agent", s, icon="globe", name="Gemini Spark", tag="گروه ۲ · ابری", num=4, facts=[
    dict(t="ایجنت همیشه‌فعال گوگل", at=rel(W(64, "همیشه‌فعال"), s)),
    dict(t="حتی با سیستم خاموش، بیداره", at=rel(W(64, "خاموشه"), s)),
    dict(t="وصل به Gmail، Docs و Sheets", at=rel(W(65, "Gmail"), s)),
    dict(t="قبل از ایمیل یا خرج پول، تأیید می‌گیره", at=rel(W(65, "قبل"), s)),
    dict(head=1, t="فعلاً", at=rel(W(66, "فعلاً"), s)),
    dict(t="برای کاربرای رایگان نیست", at=rel(W(66, "رایگان"), s)),
    dict(t="توی خیلی از کشورها فعال نشده", at=rel(W(66, "کشورها"), s))])
# chapter 5: personal / open source
s = LS(67); add("chapter", s, num=5, icon="phone", kicker="گروه سوم", title="ایجنت‌های شخصی و اوپن‌سورس", sub="رایگان، ولی راه‌اندازی با خودت")
s = LS(68); add("statement", s, icon="coin", lines=[[w("خود"), w("برنامه"), w("مجانیه")], [w("ولی"), w("هزینه‌ی"), w("API", 1), w("جداست")]],
    sub="هر چی بیشتر کار کنه، هزینه‌ش بیشتر می‌شه")
s = LS(70); add("agent", s, icon="phone", name="OpenClaw", tag="گروه ۳ · شخصی و اوپن‌سورس", num=5, facts=[
    dict(t="دستیار شخصی روی سیستم یا سرور خودت", at=rel(W(70, "دستیار"), s)),
    dict(t="وصل به تلگرام و واتساپ", at=rel(W(70, "تلگرام"), s)),
    dict(t="مثل یه آدم عادی بهش پیام بده", at=rel(W(71, "آدم"), s)),
    dict(t="معروف‌ترین گزینه، جامعه‌ی کاربری بزرگ", at=rel(W(71, "معروف‌ترین"), s)),
    dict(head=1, t="مثال", at=rel(W(72, "مثلاً"), s)),
    dict(t="خلاصه‌ی اخبار هر روز صبح در تلگرام", at=rel(W(72, "خلاصه‌ی"), s))])
s = LS(73); add("verdict", s, name="OpenClaw", limitsAt=rel(W(73, "ولی"), s),
    good=[dict(t="کارهای ساده و روتین", at=rel(W(73, "ساده"), s)), dict(t="از طریق پیام‌رسان", at=rel(W(73, "پیام‌رسان"), s))],
    limits=[dict(t="خودبه‌خود حرفه‌ای‌تر نمی‌شه", at=rel(W(73, "خودبه‌خود"), s)), dict(t="حواست به سطح دسترسی‌ها باشه", at=rel(W(74, "دسترسی‌هاش"), s)),
            dict(t="روی ویندوز به WSL نیاز داره", at=rel(W(75, "ویندوز"), s))])
s = LS(76); add("agent", s, icon="loop", name="Hermes Agent", nameSize=62, tag="گروه ۳ · شخصی و اوپن‌سورس", num=6, facts=[
    dict(head=1, t="فرقش با OpenClaw", at=rel(W(76, "فلسفه‌ش"), s)),
    dict(t="OpenClaw — پیام‌رسانی با ایجنت پشتش", at=rel(W(76, "OpenClaw", 1), s)),
    dict(t="Hermes — ایجنت یادگیرنده", at=rel(W(77, "یادگیرنده‌ست"), s)),
    dict(t="از تجربه Skill می‌سازه", at=rel(W(77, "Skill"), s)),
    dict(t="حافظه‌ی بلندمدت قوی‌تر", at=rel(W(78, "حافظه‌ی"), s)),
    dict(t="تلگرام، دیسکورد، واتساپ، ایمیل", at=rel(W(78, "تلگرام"), s)),
    dict(t="اپ مک و ویندوز + نسخه‌ی ابری", at=rel(W(78, "مک"), s))])
s = LS(79); add("verdict", s, name="Hermes Agent", limitsAt=rel(W(79, "فقط"), s),
    good=[dict(t="کارهای تکراری و زمان‌بندی‌شده", at=rel(W(79, "تکراری"), s)), dict(t="هر بار بهتر از قبل", at=rel(W(79, "بهتر"), s))],
    limits=[dict(t="ممکنه مهارتی رو اشتباه یاد بگیره", at=rel(W(79, "اشتباه"), s)), dict(t="هر از گاهی فایل Skillها رو چک کن", at=rel(W(80, "چک"), s))])
# chapter 6: how to choose
s = LS(81); add("chapter", s, num=6, icon="q", kicker="جمع‌بندی", title="چهار سؤال کلیدی", sub="چطور انتخاب کنی؟")
s = LS(83); add("questions", s, heading="از خودت بپرس", qs=[
    dict(q="می‌خوای بدون پرداخت شروع کنی؟", a="حالت Work در ChatGPT Desktop", at=rel(W(83, "اولیش"), s), aAt=rel(W(83, "سراغ"), s)),
    dict(q="اشتراک پولی داری؟", a="Claude Cowork · برنامه‌نویسی: Claude Code یا Codex", at=rel(W(84, "دومین"), s), aAt=rel(W(84, "سراغ"), s)),
    dict(q="نمی‌خوای سیستمت درگیر بشه؟", a="Manus", at=rel(W(85, "سومین"), s), aAt=rel(W(85, "Manus"), s)),
    dict(q="دستیار ۲۴ ساعته توی تلگرام می‌خوای؟", a="OpenClaw یا Hermes · کار تکراری: Hermes", at=rel(W(86, "چهارمین"), s), aAt=rel(W(86, "OpenClaw"), s))])
s = LS(87); add("statement", s, icon="bolt", lines=[[w("قانون"), w("طلایی", 1)], [w("فقط"), w("با یکی", 1), w("شروع کن")]],
    sub="یه هفته باهاش کار کن، بعد برو سراغ بعدی")
s = LINES[87][-1]["e"] + 0.5; add("end", s, title="تو کدوم رو انتخاب می‌کنی؟", sub="توی کامنت‌ها بنویس", cta="سابسکرایب کن")

for i, sc in enumerate(scenes):
    sc["e"] = scenes[i + 1]["s"] if i + 1 < len(scenes) else DUR
    for k in ("items", "steps", "facts", "parts", "qs", "groups", "good", "limits"):
        for it in sc.get(k, []):
            for key in ("at", "aAt"):
                if key in it: it[key] = max(0.0, it[key])

# ---------------- subtitles: 2-4 words by meaning, hidden in pauses ----------------
FUNC = {"و", "که", "به", "از", "با", "رو", "تو", "یه", "این", "برای", "توی", "یا", "اما", "ولی", "اگه", "تا", "هم", "همون", "روی", "مثل", "چون", "بهش", "هر", "چی", "اون", "همه", "یک"}
HL = {"ایجنت", "ایجنت‌ها", "رایگان", "رایگانه", "ابری", "دسکتاپ", "حافظه", "ابزارها", "مغز", "اوپن‌سورس", "عالیه", "محدودیتش", "سه", "پنج",
      "محرمانه", "API", "طلایی", "یکی", "هوش", "Skill", "اشتباه"}
subs = []
for lid in sorted(LINES):
    ws = LINES[lid]
    # phrase split at punctuation
    phrases, cur = [], []
    for x in ws:
        cur.append(x)
        if re.search(r"[،؛.؟?:!]$", x["t"]): phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    for ph in phrases:
        n = len(ph); k = max(1, round(n / 3.2)); size = n / k
        chunks, i = [], 0
        while i < n:
            j = min(n, round(i + size))
            # don't end a chunk on a function word, and avoid a dangling single word
            while j < n and j - i < 4 and strip(ph[j - 1]["t"]) in FUNC: j += 1
            if n - j == 1 and j - i < 4: j = n
            chunks.append(ph[i:j]); i = j
        for c in chunks:
            words = [dict(t=re.sub(r"[؛.:]$", "", x["t"]).rstrip("،")) for x in c]
            # one highlight per line: latin brand names first, then key terms
            cand = [k2 for k2, x in enumerate(words) if re.search(r"[A-Za-z]", x["t"])] or [k2 for k2, x in enumerate(words) if strip(x["t"]) in HL]
            if cand: words[cand[0]]["hl"] = 1
            subs.append(dict(s=round(c[0]["s"] - 0.05, 3), e=round(c[-1]["e"] + 0.12, 3), w=words))
# merge brand-name pairs that were split ("Claude" | "Desktop")
for a, b in zip(subs, subs[1:]):
    if b["s"] < a["e"]: a["e"] = b["s"] - 0.01
    elif b["s"] - a["e"] < 0.35: a["e"] = b["s"] - 0.01   # continuous speech: no flicker
json.dump(dict(duration=DUR, scenes=scenes, subs=subs), open(sys.argv[2], "w"), ensure_ascii=False, indent=0)
print(f"duration {DUR}s, scenes {len(scenes)}, subs {len(subs)}")
