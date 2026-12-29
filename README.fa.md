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

از پایتون فعلی استفاده کنید؛ محیط مجازی جدید ساخته نمی‌شود. ابتدا نسخه و سلامت ابزارها را بررسی کنید. فقط پس از بررسی و اجازه صریح، وابستگی‌های ضروریِ نصب‌نشده نصب می‌شوند؛ ابزار سالم به هیچ وجه داون‌گرید یا جایگزین نمی‌شود. نسخه پایه آزموده‌شده ویندوز: Python 3.11.9، Whisper 20250625، Torch 2.3.0+cu118، Pillow 10.3.0 + RAQM، OpenCV 4.11.0.86، NumPy 1.26.4. نسخه‌های سالم دیگر حفظ می‌شوند.

</div>

```powershell
python scripts/dependencies.py --profile standard
python doctor.py --profile standard
# Only if missing, after reviewing:
powershell -NoProfile -ExecutionPolicy Bypass -File .\install.ps1 -Profile standard -InstallMissing -InstallAssets -WhisperModel base
```

```bash
python3 scripts/dependencies.py --profile standard
python3 doctor.py --profile standard
# Only if missing, after reviewing:
bash install.sh --profile standard --install-missing --install-assets --whisper-model base
```

<div dir="rtl">

رندر استاندارد با FFmpeg و Pillow/RAQM و OCR مستقیم Tesseract انجام می‌شود. در صورت نبود FFmpeg یا زبان OCR مناسب، اپراتور سیستم باید جداگانه با اجازه ابزار را نصب کند. مدل Whisper چندزبانه پایه برای دستگاه سبک؛ small یا medium در صورت نیاز کیفیت و حافظه کافی؛ مدل‌های بزرگ اختیاری و فقط با تأیید دانلود. فایل مدل موجود بدون دانلود مجدد استفاده می‌شود.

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
python scripts/localize.py init MyVideoProject --reference "INPUT_VIDEO.mp4"
python scripts/localize.py analyze MyVideoProject --interval 2
python scripts/localize.py transcribe MyVideoProject
python scripts/timing.py MyVideoProject/Reference/video.mp4 --wpm 128
# After voice approval, put Raw/voice.wav in project
python scripts/localize.py voice-transcribe MyVideoProject
python scripts/align_candidates.py MyVideoProject/Analysis/approved-text.txt MyVideoProject/Analysis/voice-transcript.json --out MyVideoProject/Analysis/alignment-candidates.json
# Review actual timing and mask; use prepare_preview.py as described in references/visual.md.
python scripts/localize.py ocr MyVideoProject --interval 0.25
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

<div dir="rtl">

## تکمیل گردش کار جدید
مدل گفتار دقیقاً Gemini 3.8 Flash TTS است. در Google AI Flow طبق فیلدهای گزارش‌شده کاربر، بخش Style انگلیسی و بخش Text/Expression شامل خود متن فارسی و نشانه‌های مجاز انگلیسی جداگانه داده می‌شود. مدل دیگری جایگزین نمی‌شود. اگر مدل در رابط موجود نبود به کاربر اطلاع دهید. [نمونه طرح](examples/flow-plan.example.json) و [راهنمای مدل](references/voice.md) را ببینید.

### نمونه Style
</div>

Natural conversational Iranian Persian, warm and curious, slightly brisk but clear. Gentle emphasis, short scene-change pauses, inviting ending. Do not speak directions.

<div dir="rtl">

### نمونه متن
سلام! &lt;short pause&gt; این تصویر ساده، یک نمونه از فارسی‌سازی ویدیو است. &lt;breath&gt; حالا به تغییر متن دقت کن!

### زیرنویس و موسیقی
ابتدا OCR زبان واقعی ویدیو و نقاط زمانی را بررسی کنید. کادرهای متحرک پیشنهادی را دستی تایید و ترجمه کنید؛ نوشته اصلی پیش از حباب شیشه‌ای محو می‌شود. حباب با روشنایی صحنه و عرض نوشته تطبیق می‌یابد: روشن با متن تیره یا تیره با متن روشن. بازبینی پیش‌نمایش ضروری است. [نمونه انگلیسی/فرانسوی قبل](examples/demo-v2-before.mp4) و [بعد فارسی](examples/demo-v2-after.mp4) مصنوعی است و صدای آزمون دارد، نه گوینده واقعی.

اگر مرجع موسیقی دارد، برای انرژی و حال‌وهوای کلی آن موسیقی کاملاً تازه و اصیل بسازید؛ از بازسازی ملودی یا هوک قابل‌شناسایی اثر محافظت‌شده و دانلود آن خودداری کنید. در صورت دسترسی ابزار تولید صدای Sound به‌صورت پیش‌فرض برای موسیقی اصیل؛ جریان کاری قبلی Lemo-Opuscar فقط برای ساخت اصیل با انتخاب کاربر. افکت‌های صوتی نیز اصیل و براساس دسته و زمان صحنه باشند، نه کپی نمونه اختصاصی. در صورت نبود امکان تولید صدا، صریح گزارش کنید. موسیقی و افکت مجاز را جداگانه در Assets بگذارید و طرح زمان و شدت صدا در Analysis/audio-plan.json را طبق [راهنمای صدا](references/audio.md) تایید کنید. رندر صدا را با گویندگی ترکیب می‌کند؛ پیش‌نمایش را گوش کنید و سپس تایید نمایید.

</div>

## Beta.2: reliable default workflow
A video path plus a localization request is enough; the skill handles the workflow automatically. Only the exact text/voice handoff and preview approval require the owner. Use the existing interpreter and cached multilingual model. Never install again automatically. The revised preparation helper validates exact approved text, real ASR-anchored cue timing, and source-pixel visual masking. Source-frame-rate preview uses smaller, legible adaptive glass bubbles. A stale caption plan falls back to a clearly marked draft using the exact approved words and observed ASR anchors; draft output requires timing review and a new preview before final. Prior previews remain saved. See references/voice.md and references/visual.md for exact command examples. Synthetic examples are visual tests, not evidence of speech alignment or live Gemini generation.
