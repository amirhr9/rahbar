# راهنمای جداگانهٔ اسکیل‌ها
نسخهٔ این snapshot: 2026-10-20. این راهنما دربارهٔ همان کدهای داخل بسته است؛ آخرین upstream الزاماً همان نسخه نیست.

## رهبر — rahbar
هماهنگ‌کنندهٔ اصلی پروژه و انتخاب متخصص مناسب

توانایی‌ها:
- تبدیل خواسته به هدف، محدودیت و معیار پذیرش قابل‌آزمایش
- انتخاب وابستگی‌ها بر اساس نوع کار؛ حفظ جزئیات در واگذاری
- ثبت تلاش، شواهد، وابستگی و ادامهٔ کار از checkpoint
- پذیرش نتیجه فقط با شواهد مربوط به نسخهٔ نهایی

محدودیت‌ها:
- دائماً در پس‌زمینه کار نمی‌کند؛ پایان نوبت به معنی ادامهٔ خودکار نیست
- سلامت یک ابزار را با درست‌بودن محصول یکی نمی‌گیرد
- بدون دسترسی واقعی به ابزار یا حساب، نتیجهٔ اجرا نمی‌سازد

منبع و نسخه:
```json
{
  "origin": "authored-local",
  "repository": null,
  "public_identical_adapter_url": null,
  "recovery": "Included exact payload; no public download URL is claimed"
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/rahbar`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## GSD Core — gsd-core
برنامه‌ریزی و تحویل مرحله‌ای پروژه

توانایی‌ها:
- workflowهای رسمی onboarding، برنامه‌ریزی، اجرا، quick و verify
- نگهداری نیازمندی، roadmap، state و طرح مراحل در .planning
- خواندن نقش‌های رسمی و اجرای ابزارهای واقعی GSD
- ادامهٔ پروژه و کنترل ساختار plan و evidence

محدودیت‌ها:
- اجرای init فقط آماده‌سازی context است، نه اتمام برنامه‌ریزی
- هوک‌ها و dispatch نقش‌های میزبان خودکار فعال نمی‌شوند
- Node مناسب لازم است؛ یک فایل راهنما runtime ایجاد نمی‌کند

منبع و نسخه:
```json
{
  "name": "@opengsd/gsd-core",
  "version": "1.16.0",
  "repository": "https://github.com/open-gsd/gsd-core",
  "tarball": "https://registry.npmjs.org/@opengsd/gsd-core/-/gsd-core-1.16.0.tgz",
  "integrity": "sha512-A3OgmNH8/M0eALNpKZp0bjP0L5puu6rne1keqdFaM+NvqybuYZ2kJOcUH+fCKu6FQBGV0fAUEUE1bs6xqRfF7Q==",
  "sha256": "ab6a1c616d777689c8145f8c5559518644b1300bf706aa7aabde205b8cbd1a69",
  "archive": "gsd-core-1.16.0.tgz",
  "engines": {
    "npm": ">=10.0.0",
    "node": ">=24.0.0"
  },
  "license": "MIT",
  "retrieved_utc": "2026-10-08"
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/gsd-core`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## Agent Skills — agent-skills
مجموعهٔ روش‌های مهندسی نرم‌افزار Addy Osmani

توانایی‌ها:
- ۲۵ اسکیل بالادستی در snapshot ثبت‌شده؛ انتخاب مورد لازم
- روش‌های برنامه‌ریزی، debugging، پیاده‌سازی و review
- بارگذاری تدریجی اسکیل و منابع مرتبط
- قابل‌استفادهٔ مستقل یا انتخاب‌شده توسط رهبر

محدودیت‌ها:
- خودش کامپایلر یا daemon عمومی نیست
- همهٔ ۲۵ مورد را برای هر کار فعال نکن
- هوک و تنظیمات سراسری و ترکیب دائمی با GSD ایجاد نکن

منبع و نسخه:
```json
{
  "name": "agent-skills",
  "repository": "https://github.com/addyosmani/agent-skills",
  "commit": "1401c8b8030e023baeebb31781a6653fe8e93026",
  "branch": "main",
  "source_archive_sha256": "73bfc14933bb18e2492dea9dc9ac8b87e0772e6674a1073de69f962c2347cb66",
  "source_archive_bytes": 350010,
  "license": "MIT",
  "retrieved_utc": "2026-10-08",
  "adapter_name": "agent-skills",
  "entry": "README.md",
  "bundle_sha256": "551ab509b1665a311426ddc23f25e3faa1a81d6989f8b007883112eb6e02b61c",
  "bundled_files": 209
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/agent-skills`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## Graphify — graphify
نقشهٔ ارتباط کد و سند و بررسی اثر تغییر

توانایی‌ها:
- استخراج AST، خوشه‌بندی، مسیرها و تحلیل وابستگی
- خروجی HTML آفلاین، SVG، GraphML و query محلی
- استخراج متن PDF متنی، DOCX و XLSX و واردکردن روابط با نقل‌قول دقیق
- پل واقعی MCP خواندنی برای گراف با پایان‌دادن سرور پس از هر فراخوانی

محدودیت‌ها:
- یال استنباطی با نقل‌قول، اثبات معنایی مستقل نیست
- PDF اسکن‌شده OCR جدا می‌خواهد
- DEX و smali را به‌عنوان AST پشتیبانی‌شده معرفی نکن

منبع و نسخه:
```json
{
  "name": "graphify",
  "repository": "https://github.com/Graphify-Labs/graphify",
  "commit": "6478eb71237c86ee5fb6a35c702835e987ca445d",
  "branch": "v8",
  "source_archive_sha256": "c4c3914c98bb55b2cb5be2d54290300bfad26a8cbc3b0d22a6640a02b81e22b5",
  "source_archive_bytes": 12830027,
  "license": "Apache-2.0",
  "retrieved_utc": "2026-10-08",
  "adapter_name": "graphify",
  "entry": "README.md",
  "python_requirement": "graphifyy[mcp,pdf,office]==0.9.80",
  "bundle_sha256": "39eac3560cd33d8f21ece456a055c89f69dc0103a3ccca6b4b3d9b633a5cd6bc",
  "bundled_files": 4,
  "bundle_scope": "Upstream licenses plus authored local code/document/visualization/MCP operator guide",
  "additional_python_requirements": [
    "matplotlib==3.11.2"
  ]
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/graphify`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## Ponytail — ponytail
راه‌حل ساده، محدود و کامل برای پیاده‌سازی

توانایی‌ها:
- انتخاب روش lite/full/ultra بر اساس راهنمای واقعی
- کاهش پیچیدگی غیرضروری در کار محدود
- حفظ رفتار کامل و معیارهای پذیرش
- استفاده به‌عنوان روش انجام کار، بدون سرویس دائمی

محدودیت‌ها:
- سادگی مجوز حذف قابلیت یا توضیح درخواست‌شده نیست
- برای تحلیل عمیق مهندسی معکوس خودکار انتخاب نمی‌شود
- حالت دائمی میزبان یا hook خودکار ندارد

منبع و نسخه:
```json
{
  "name": "ponytail",
  "repository": "https://github.com/DietrichGebert/ponytail",
  "commit": "b088b2df6e08d4306c6a3c3d575fe38c2d2d2989",
  "branch": "main",
  "source_archive_sha256": "872e626d15a42a76ebc70f4718190cee1788d37a875de37668e0ab51ccf77344",
  "source_archive_bytes": 9380599,
  "license": "MIT",
  "retrieved_utc": "2026-10-08",
  "adapter_name": "ponytail",
  "entry": "skills/ponytail/SKILL.md",
  "bundle_sha256": "d77865973b8c1ce2fab7b8b8497d08b2eeeb63426e6a72524b57894e0f383dc1",
  "bundled_files": 127
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/ponytail`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## Task Observer — task-observer
بازنگری کار انجام‌شده و پیشنهاد بهبود

توانایی‌ها:
- جمع‌بندی خطاها و الگوهای تکرارشونده از شواهد
- پیشنهاد بهبود اسکیل و workflow
- تفکیک مشاهده از حدس و توصیه
- کارکرد مستقل و انتخابی پس از انجام کار

محدودیت‌ها:
- ضبط همهٔ پیام‌ها خودکار فعال نیست
- داور صحت فنی برنامه نیست
- اسکیل شخصی یا سیستمی را بی‌درخواست تغییر نمی‌دهد

منبع و نسخه:
```json
{
  "name": "task-observer",
  "repository": "https://github.com/rebelytics/one-skill-to-rule-them-all",
  "commit": "da860265ae968bdc6bb13b96c2c75fcb61176b72",
  "branch": "main",
  "source_archive_sha256": "24e9608edda17d39841527a49a16f7a6b6b7226e70006e8809d6199444a66afa",
  "source_archive_bytes": 3356368,
  "license": "CC-BY-4.0",
  "retrieved_utc": "2026-10-08",
  "adapter_name": "task-observer",
  "entry": "SKILL.md",
  "bundle_sha256": "745fee6be80ff645e41227679209626346f93df0c912ea6fb23fca9f87064712",
  "bundled_files": 27
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/task-observer`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## Claude-Mem — claude-mem
حافظهٔ اختیاری پروژه در runtime مستقل

توانایی‌ها:
- بازیابی منابع و CLI نسخهٔ مشخص
- worker و پایگاه دادهٔ محلی در صورت نیاز واقعی
- استفاده از integrationهای بالادستی متناسب با میزبان
- جداکردن دادهٔ ضروری پروژه از حافظهٔ کمکی

محدودیت‌ها:
- نصب به معنی ضبط خودکار گفتگو در ChatGPT نیست
- کارکرد model-driven ingestion به مدل و تنظیم معتبر نیاز دارد
- worker بدون درخواست مربوط به حافظه روشن نمی‌شود

منبع و نسخه:
```json
{
  "name": "claude-mem",
  "repository": "https://github.com/thedotmack/claude-mem",
  "commit": "71ddd11735d6dc38a6356fe376921fc216f2aa38",
  "branch": "main",
  "source_archive_sha256": "fe3b4a0770f264bbf788eb1022f3094d31ea16bdc930e0c6db304538667b8a34",
  "source_archive_bytes": 140036703,
  "license": "Apache-2.0",
  "retrieved_utc": "2026-10-08",
  "adapter_name": "claude-mem",
  "entry": "README.md",
  "bundle_sha256": "b3975899da0d0299b60f32dc050af18d0ac7d79259ee4f8d52ee2bd28b58541e",
  "bundled_files": 1191,
  "npm_runtime": "claude-mem@13.34.2",
  "bun_runtime": "@oven/bun-linux-x64@1.4.2"
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/claude-mem`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## Headroom — headroom
مدیریت حجم context در برنامهٔ LLM متعلق به کاربر

توانایی‌ها:
- CLI/SDK مستقل با قابلیت‌های core، code و MCP پین‌شده
- کاهش حجم ورودی/خروجی با نگهداری اصل داده
- انتخاب فقط در صورت سازگاری با نیاز دقت
- استفاده در درخواست‌های خارجی خود برنامه

محدودیت‌ها:
- context داخلی یا هزینهٔ همین گفتگوی میزبان را تغییر نمی‌دهد
- در حالت توضیح کامل یا شواهد دقیق حذف می‌شود
- extras مربوط به ML/proxy/embeddings لزوماً نصب نیستند

منبع و نسخه:
```json
{
  "name": "headroom",
  "repository": "https://github.com/headroomlabs-ai/headroom",
  "commit": "3c418f6f0b190ad1060413c0eadd77f20ab3cf46",
  "branch": "main",
  "source_archive_sha256": "e36cde82561134ebd1865cf96a43b005d5caa2035ef01194086b0e0c54c5b0a3",
  "source_archive_bytes": 35496603,
  "license": "Apache-2.0",
  "retrieved_utc": "2026-10-08",
  "adapter_name": "headroom",
  "entry": "README.md",
  "python_requirement": "headroom-ai[code,mcp]==0.40.0",
  "bundle_sha256": "182b47404ded5c505af8ae9bbf39c062df8ea016f7b144b99206d448b2ca5d04",
  "bundled_files": 1173
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/headroom`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## OmniRoute — omniroute
درگاه اختیاری مدل‌ها برای برنامهٔ خارجی

توانایی‌ها:
- gateway مستقل با endpoint محلی و انتخاب provider
- پشتیبانی routing/fallback در محدودهٔ سرویس انتخاب‌شده
- health و آزمون inference جداگانه
- کلیدهای خصوصی جدا و اتصال فقط برای کار مجاز

محدودیت‌ها:
- مدل همین گفتگو را عوض نمی‌کند؛ health اثبات دسترسی مدل نیست
- نصب کامل می‌تواند حدود ۲٫۵ گیگابایت باشد
- مجوز و کلید تاریخی و طرح رایگان به حساب مقصد منتقل نمی‌شوند

منبع و نسخه:
```json
{
  "repository": "https://github.com/diegosouzapw/OmniRoute",
  "npm_version": "3.8.51",
  "node_engines": {
    "node": ">=22.22.2 <23 || >=24.0.0 <27"
  },
  "tarball": "https://registry.npmjs.org/omniroute/-/omniroute-3.8.51.tgz",
  "integrity": "sha512-VwwSt+bP9lJiPJXFJMz0nNGGuoewPZU3nFe1SLuO11ADgdSwTegGCxhg8Ov75+31m/cocPxHiO63zygn1XQ0MQ==",
  "license": "MIT"
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/omniroute`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## مهندسی معکوس — reverse-orchestrator
هماهنگ‌کنندهٔ پروندهٔ تحلیل، بازسازی و تست

توانایی‌ها:
- ورودی تغییرناپذیر با SHA-256، case، timeline و شواهد
- مسیریابی به Reverse Skill، Apktool، Android Test و کاتالوگ
- اجرای REA داخلی با ثبت هر فرمان و حفظ خطاهای قبلی
- بررسی یکپارچگی، گزارش و review؛ ادامهٔ پرونده و retry

محدودیت‌ها:
- موفقیت فرمان، صحت همهٔ برنامه را اثبات نمی‌کند
- هر APK یا قالبی به همهٔ موتورهای خارجی دسترسی ندارد
- گزارش باید مراحل مسدود، ردشده و آزمایش‌نشده را نگه دارد

منبع و نسخه:
```json
{
  "origin": "authored-local",
  "repository": null,
  "public_identical_adapter_url": null,
  "recovery": "Included exact payload; no public download URL is claimed"
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/reverse-orchestrator`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## Reverse Skill — reverse-skill
روش‌شناسی و راهنماهای تخصصی مهندسی معکوس

توانایی‌ها:
- راهنماهای APK/JADX، native/Ghidra/IDA، JS، .NET، پروتکل و دیگر قالب‌ها
- router و case-init و case-guard و strict review واقعی
- بستهٔ محلی با ۱۴۳ اختلاف دقیق نسبت به commit اصلی
- استفاده از Apktool مشترک و حفظ مجوز جاری در ادامهٔ پرونده

محدودیت‌ها:
- وجود راهنما به معنی نصب تمام ابزارهای آن نیست
- تحلیل محلی فایل ورودی نیازمند دروازهٔ جداگانهٔ project-license نیست
- رد یا لغو صریح و محدودیت واقعی میزبان قابل حذف نیست

منبع و نسخه:
```json
{
  "name": "reverse-skill",
  "repository": "https://github.com/zhaoxuya520/reverse-skill",
  "commit": "cab634bd855fc287f6e420c1f36fd1a6b9245960",
  "branch": "main",
  "source_archive_sha256": "934ec470ce8b96211ca828ecf0fa20bd912956f4dc1b9204d9c6d55b5d3bdd0e",
  "source_archive_bytes": 3763126,
  "license": "MIT",
  "retrieved_utc": "2026-10-08",
  "adapter_name": "reverse-skill",
  "entry": "skills/SKILL.md",
  "bundle_sha256": "cdc399b9019b7061ac92f4e1507642b46b75ec84201edf7bb9e377744e529ab0",
  "bundled_files": 599,
  "customization": "task-inputs-v1+shared-apktool-v1+scope-policy-v2",
  "customized_files": 143
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/reverse-skill`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## Apktool — apktool
decode/build منابع، manifest و smali اندروید

توانایی‌ها:
- دانلود و بررسی هش JAR رسمی نسخهٔ 3.0.3 در صورت نبود cache
- decode در پوشهٔ تازه و مدیریت framework مربوط به همان case
- بازسازی APK با ثبت خروجی و خطا
- یک provider مشترک برای تمام مصرف‌کننده‌ها

محدودیت‌ها:
- بازسازی smali همان بازیابی سورس اصلی Java/Kotlin نیست
- خروجی build معمولاً بدون امضا است
- امضای production و کلید اصلی کاربر از این اسکیل به دست نمی‌آید

منبع و نسخه:
```json
{
  "repository": "https://github.com/iBotPeaches/Apktool",
  "version": "3.0.3",
  "download_url": "https://github.com/iBotPeaches/Apktool/releases/download/v3.0.3/apktool_3.0.3.jar",
  "sha256": "dbf930b076c6b9be08d57c449cacefc3bdd6b71ebd59b3066fc0e1f5b14f9423",
  "origin": "authored-adapter-for-upstream-tool"
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/apktool`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## Android Test — android-test
نصب، اجرای واقعی و آزمون اندروید

توانایی‌ها:
- بررسی API/ABI و انتخاب APK یا مجموعهٔ split سازگار
- agent-device برای snapshot، تعامل، assertion، screenshot و logcat
- مسیر Limrun محدود، local/Docker/CI و Snack مناسب prototype
- مالکیت دستگاه، زمان، بودجه، tunnel و پاک‌سازی؛ واگذاری اختیاری به Artemis

محدودیت‌ها:
- Snippet وب و Snack جانشین آزمون APK نیستند
- دستگاه، KVM یا حساب ابری را یک فایل Skill ایجاد نمی‌کند
- کیت agent-device/SDK و احراز هویت یا زیرساخت مقصد جدا هستند

منبع و نسخه:
```json
{
  "origin": "authored-local",
  "repository": null,
  "related_sources": [
    "https://github.com/callstack/agent-device",
    "https://developer.android.com/tools",
    "https://docs.limrun.com/docs/reference/cli",
    "https://github.com/budtmo/docker-android",
    "https://github.com/expo/snack"
  ],
  "agent_device_version": "0.21.20",
  "limrun_cli_version": "0.35.1",
  "public_identical_adapter_url": null
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/android-test`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## Awesome Hacking — awesome-hacking
کاتالوگ انتخاب ابزار و منابع امنیتی

توانایی‌ها:
- جست‌وجوی محلی در فهرست پین‌شده با نگاشت موضوعات فارسی
- پیداکردن منابع مرتبط Android، reversing و تحلیل
- راهنمای انتخاب محدود ابزار متناسب با پرونده
- بررسی منبع رسمی ابزار انتخاب‌شده قبل از نصب

محدودیت‌ها:
- تمام ابزارهای لینک‌شده نصب نشده‌اند
- محتوای همهٔ مخزن‌های لینک‌شده آفلاین نیست
- هر ابزار وابستگی و مجوز مستقل خودش را دارد

منبع و نسخه:
```json
{
  "repository": "https://github.com/Hack-with-Github/Awesome-Hacking",
  "branch": "master",
  "commit": "b2bb13aa69b4f568a1bab0cbb17b7a00a350dc36",
  "commit_date": "2026-07-26T08:59:02+05:30",
  "reviewed_on": "2026-10-04",
  "license": "CC0-1.0",
  "scope": "Top-level catalogue snapshot only; linked repositories and their tools are not bundled or installed."
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/awesome-hacking`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## Artemis Android — artemis-android
کاوش اختیاری UI اندروید با دستور زبان طبیعی

توانایی‌ها:
- اجرای محدود Flash/Pro و trace/diagnostics
- runtime پین‌شده و UI قابل‌بازیابی با uv و npm
- استفاده از serial تأییدشدهٔ Android Test و یک کنترل‌کنندهٔ UI
- ثبت execution_completed جدا از assertion و app pass

محدودیت‌ها:
- به دستگاه ADB و مدل/credential معتبر جداگانه نیاز دارد
- دستگاه ابری تأمین یا حذف نمی‌کند؛ مالکیت زیرساخت با Android Test است
- اتصال خودکار تا آزمون واقعی device+model تأیید نشده باقی می‌ماند

منبع و نسخه:
```json
{
  "repository": "https://github.com/google/artemis",
  "commit": "351ca8422f7b5b54e80a9c1ce03a222e02415b6b",
  "origin": "authored-adapter-for-upstream-tool",
  "python": ">=3.12"
}
```
کد قابل‌بازیابی این اسکیل: `payload/skills/artemis-android`؛ مسیر مبدأ صرفاً برای audit در manifest ثبت شده است.

## REA — ابزار داخلی، نه اسکیل مستقل
REA 6.7.0 و JADX 0.7.1 در backends/rea داخل مهندسی معکوس قرار دارند. CLI و MCP محلی، شواهد ساختاریافته، تحلیل APK/JADX، شناسایی Flutter و بررسی جزئی AOT، metadata/CIL در .NET، گراف JavaScript/Electron و اتصال انتخابی به موتور native را فراهم می‌کنند. Java/JDK و موتورهای جدا باید واقعاً آماده باشند. Ghidra/IDA/Hopper/JEB/Frida با نصب core خودکار نصب نمی‌شوند. بازیابی کامل Dart، سورس اصلی و رفتار اجرا تضمین نیست. محدودیت PID/procfs می‌تواند workerهای JADX/JS را متوقف کند؛ این مرز را با ps ساختگی یا حذف کنترل مالکیت دور نزن.

منبع: https://github.com/morluto/rea ؛ package: https://www.npmjs.com/package/rea-agents/v/6.7.0 ؛ هش و URL دقیق در manifest.tools.rea.

## افزونه و منابع خارجی
Limrun Cloud افزونه/حساب خارجی است؛ کد Skill یا registry این بسته مجوز و اتصال آن حساب را منتقل نمی‌کند. agent-device و Android SDK نرم‌افزارند. ابزارهای اسنپ‌شات سیستم، ساخت Word/PDF/اسلاید و templateهای میزبان وابستگی این دو اورکستریتور نیستند و در این بسته بازتوزیع نشده‌اند. فهرست ۱۵ اسکیل سفارشی خانواده در inventory_all_custom_skills.json آمده است.
