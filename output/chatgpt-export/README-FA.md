# انتقال اسکیل‌های ادیت به ChatGPT

## محتوای این بسته
| پوشه / فایل | چیست |
|---|---|
| `1-my-skills/` | ۹ اسکیلی که با هم ساختیم، هر کدام یک zip جدا: edit-video، video-references، graphic-design-principles، joseph-editing-style، voicestudio، whisper-transcribe، yt-dlp، motionclone، awesome-claude-video-skills |
| `2-video-editing-skills-all.zip` | ۱۰۱ اسکیل ادیت و موشن نصب‌شده از ۱۵ ریپو: ffmpeg-skill، hyperframes، ghost-editor، shorts، motion-design، threejs و بقیه |
| `3-custom-gpt-knowledge/` | آمادهٔ ساخت یک Custom GPT: دستورالعمل + ۴ فایل دانش |

ویدیوها، صداها، مدل‌های هوش مصنوعی و فونت‌ها عمداً حذف شده‌اند (حجیم‌اند یا لایسنس دارند). متن کامل اسکیل‌ها، اسکریپت‌ها، تصاویر lookbook جوزپ و تصویرهای خلاصهٔ رفرنس‌ها هست.

## راه ۱: Custom GPT (پیشنهادی، با همه‌ی نسخه‌های پولی ChatGPT کار می‌کند)
1. در ChatGPT: **Explore GPTs ← Create ← Configure**.
2. محتوای `00-GPT-INSTRUCTIONS.txt` را کپی کن و در کادر **Instructions** بچسبان.
3. در **Knowledge** این ۴ فایل را آپلود کن: `01-my-editing-system.md`، `02-joseph-style-breakdowns.md`، `03-motion-and-video-skills-catalog.md`، `04-graphic-design-principles-fa.pdf`.
4. در **Capabilities** گزینهٔ **Code Interpreter & Data Analysis** را روشن کن تا بتواند با پایتون فایل بسازد، مثل زیرنویس، صدا یا پیش‌نمایش.
5. Save کن (Only me).

## راه ۲: Skills در ChatGPT (اگر در حسابت فعال است)
اسکیل‌ها همان فرمت استاندارد Agent Skills هستند (پوشه + `SKILL.md`). اگر ChatGPT یا Codex تو بخش Skills دارد، zip هر اسکیل را از `1-my-skills/` جداگانه آپلود کن. اسکیل‌های بستهٔ ۲ را هم می‌توانی از zip بیرون بیاوری و هر کدام را جدا اضافه کنی. برای **Codex** (ابزار برنامه‌نویسی OpenAI) پوشهٔ هر اسکیل را در `~/.codex/skills/` بگذار.

## فرق مهم با Claude Code
ChatGPT ابزارهای این محیط را ندارد: مرورگر رندر (Playwright)، دانلود از اینترنت داخل کد، VoiceStudio، کارت گرافیک و نصب ۱۵ ریپو. پس:
- **می‌تواند:** تحلیل ویدیو، برنامهٔ ادیت خط‌به‌خط، زیرنویس SRT/ASS، کالرگرید و برش ساده با ffmpeg داخل Code Interpreter (در حد محدودیت‌های آن)، و دستور قدم‌به‌قدم برای CapCut، Premiere یا After Effects.
- **معمولاً نمی‌تواند:** رندر کامل موشن‌گرافیک مثل ادیت‌هایی که اینجا ساختیم، دانلود بی‌رول، یا ساخت نریشن با VoiceStudio.

پس ChatGPT بیشتر «مغز و برنامه‌ریز» ادیت است و ساخت نهایی با تو یا Claude Code است.

## نکته‌های لایسنس
- اسکیل‌های بستهٔ ۲ از ریپوهای عمومی گیت‌هاب‌اند و فایل LICENSE هر کدام داخلش هست؛ برای استفادهٔ شخصی مشکلی ندارد.
- خروجی VoiceStudio/OmniVoice فقط برای کار غیرتجاری مجاز است.
- فونت‌ها و ویدیوهای رفرنس داخل بسته نیستند.
