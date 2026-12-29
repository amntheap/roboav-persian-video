![RoboAV Persian Video Localizer](assets/banner.svg)

<div dir="rtl">

# فارسی‌ساز ویدیو RoboAV

[فارسی](README.fa.md) | [English](README.md)

اسکیل مستقل برای تحلیل ویدیو، آماده‌سازی گفتار فارسی محاوره‌ای، تشخیص متن، زیرنویس راست‌به‌چپ و رندر پس از تأیید. نسخه آزمایشی است؛ ترجمه، انتخاب گوینده، بازبینی OCR و جزئیات خلاقانه به عهده کاربر و ایجنت است.

## نصب
مخزن را دریافت کنید:

</div>

```bash
git clone https://github.com/amntheap/roboav-persian-video.git
cd roboav-persian-video
```

<div dir="rtl">

ویندوز: پایتون ۳.۱۱ پیشنهاد می‌شود. نصب‌کننده ابتدا ابزارها را شناسایی می‌کند. گزینه نصب ابزارهای سیستمی فقط در صورت درخواست فعال است؛ پیش از اجرای اسکریپت آن را بخوانید.

</div>

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -Profile standard -InstallSystemTools -InstallAssets
.\.venv\Scripts\Activate.ps1
python doctor.py --profile standard
```

Linux / macOS

```bash
# Ubuntu / Debian:
sudo apt install python3 python3-venv git ffmpeg tesseract-ocr tesseract-ocr-eng tesseract-ocr-fas
# macOS: use Homebrew instead:
# brew install python@3.11 git ffmpeg tesseract tesseract-lang
bash install.sh --profile standard --install-assets
source .venv/bin/activate
python doctor.py
```

<div dir="rtl">

پروفایل کمینه برای تحلیل و استخراج گفتار، استاندارد برای OCR و رندر، کامل برای کتابخانه‌های اختیاری صوتی است. نصب مدل Whisper پیش‌فرض نیست؛ گزینه‌های tiny تا large-v3 از حدود ۷۸ مگابایت تا ۳.۱ گیگابایت هستند. حجم کتابخانه‌های سیستم و پایتورچ می‌تواند چند گیگابایت باشد؛ نصب‌کننده پیش از دانلود می‌پرسد. گزینه پیش‌فرض CPU است. برای GPU از [راهنمای رسمی پایتورچ](https://docs.pytorch.org/get-started/locally/) استفاده کنید. در صورت نیاز TESSDATA_PREFIX را روی پوشه assets/tessdata بگذارید. فونت وزیرمتن و مجوز OFL از مخزن رسمی دانلود می‌شوند.

### نصب اسکیل Codex
از Codex بخواهید اسکیل این مخزن را نصب کند و نصب‌کننده را بررسی و اجرا کند. مسیر اسکیل طبق [راهنمای رسمی](https://learn.chatgpt.com/docs/build-skills) در پوشه .agents/skills کاربر یا پروژه است. اسکیل هم‌نام را بازنویسی نکنید. اگر نمایش داده نشد، Codex را دوباره راه‌اندازی کنید.

### جریان کار

</div>

```mermaid
flowchart TD
 A[ویدیو مرجع] --> B[تحلیل و برش‌ها] --> C[استخراج گفتار]
 C --> D[ترجمه و زمان‌بندی] --> E[گوینده و سبک] --> F{تایید متن}
 F --> G[تولید صدا] --> H[هماهنگی]
 H --> I[OCR و جایگزینی] --> J[زیرنویس و برند] --> K[پیش‌نمایش] --> L{تایید}
 L --> M[رندر نهایی] --> N[کنترل کیفیت]
```

```bash
python scripts/localize.py init MyVideoProject
python scripts/localize.py analyze MyVideoProject --interval 2
python scripts/localize.py transcribe MyVideoProject
python scripts/timing.py MyVideoProject/Reference/video.mp4 --wpm 128
# After voice approval, put Raw/voice.wav in project
python scripts/localize.py voice-transcribe MyVideoProject
python scripts/localize.py captions MyVideoProject --mode word
python scripts/localize.py ocr MyVideoProject --interval 0.5
python scripts/localize.py preview MyVideoProject
# Only after actual approval:
python scripts/localize.py approve MyVideoProject
python scripts/localize.py final MyVideoProject
python scripts/localize.py validate MyVideoProject
```

<div dir="rtl">

ابتدا فایل ویدیو را در Reference/video.mp4 قرار دهید. خروجی تحلیل در Analysis و خروجی رندر در Out نگهداری می‌شود. فایل خام بازنویسی نمی‌شود. اطلاعات ویدیو، فریم‌ها، فهرست صحنه‌ها، ترنسکریپت و OCR ذخیره می‌شوند. STYLE.md نیاز به بررسی واقعی فریم‌ها دارد. ترجمه با ایجنت و بر پایه متن مرجع انجام می‌شود. متن، سبک انگلیسی، گوینده پیشنهادی و بودجه کلمات را تأیید کنید. پس از تولید دستی صدا آن را در Raw/voice.wav قرار دهید. با timing.py مدت را بررسی کنید؛ اگر طولانی است مکث‌ها را بررسی کنید و متن را بازتولید کنید. آخر کلمات بریده نمی‌شود.

### صدا
مدل پیشنهادی gemini-3.8-flash-tts است. [راهنمای رسمی TTS](https://aistudio.google.com/docs/speech-generation). پیش‌فرض دستی است؛ گوینده و سبک براساس مرجع پیشنهاد داده می‌شود. استفاده مستقیم از API اختیاری و فقط با تأیید ارسال متن، کلید معتبر و دسترسی مجاز است. مراحل API در راهنمای انگلیسی است. قابلیت شبیه‌سازی صدای افراد در این اسکیل وجود ندارد.

### OCR و زیرنویس
جعبه‌های تشخیص‌داده‌شده را بازبینی کنید. فقط متن‌های مجاز را طبق راهنمای visual.md در فایل replacements.json با زمان و مختصات وارد کنید. فونت، اندازه و قالب در config.json تنظیم می‌شوند. خروجی از وزیرمتن و RAQM برای نوشتار درست استفاده می‌کند. حباب با رنگ پس‌زمینه محلی تطبیق می‌یابد. متن متحرک با نقاط کلیدی بازبینی‌شده دنبال می‌شود؛ حذف متن پیچیده و تغییر پرسپکتیو کاملاً خودکار نیست. واترمارک دیگران را بدون مجوز حذف نکنید. لوگوی خود را اختیاری در Assets/logo.png قرار دهید و مسیر را در config مشخص کنید.

### نمونه پرامپت
«با اسکیل roboav-persian-video ویدیو Reference را فارسی کن. ابتدا متن آماده تولید صدا، گوینده، سبک و مدت را بده.»
«متن تایید شد و فایل صدا در Raw است، پیش‌نمایش با زیرنویس فارسی بساز.»
«حباب‌ها را ساده‌تر کن و لوگوی خودم را اضافه کن؛ پیش‌نمایش تازه بده.»
«پیش‌نمایش تایید است؛ رندر نهایی و کنترل کیفیت انجام شود.»

### ابزارهای پیشرفته
[Remotion](https://www.remotion.dev/docs/agents/skills)، [HyperFrames](https://github.com/heygen-com/hyperframes)، [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) ابزارهای اختیاری هستند؛ نصب و مجوزهای جداگانه طبق راهنمای انگلیسی. هیچ اسکیل یا دارایی شخص ثالث بازتوزیع نمی‌شود.

### به‌روزرسانی و عیب‌یابی
اجرای doctor.py ابزارهای سالم و مشکلات را گزارش می‌کند. برای به‌روزرسانی از update.ps1 یا update.sh استفاده کنید. اگر تاریخچه گیت تغییر کرده باشد، نصب‌کننده به‌روزرسانی متوقف می‌شود. برای تست از دستور زیر استفاده کنید.

</div>

```bash
python -m unittest discover -s tests -v
```

<div dir="rtl">

دموی مصنوعی: [قبل](examples/demo-before.mp4) و [بعد، بدون صدا](examples/demo-after-silent.mp4). سازندهٔ دمو در examples/demo.py است. محدودیت‌های نسخه آزمایشی: ترجمه و انتخاب گوینده توسط ایجنت، بدون تقلید صدای فرد؛ ردیابی و حذف پیچیده متن نیاز به بازبینی؛ ترکیب موسیقی مجاز به صورت دستی؛ آزمون API زنده انجام نشده. خروجی را قبل از انتشار بررسی کنید. مجوز MIT فقط برای کد خود پروژه است؛ [مجوزهای دیگر](THIRD_PARTY_NOTICES.md)، [همکاری](CONTRIBUTING.md)، [امنیت](SECURITY.md).

</div>
