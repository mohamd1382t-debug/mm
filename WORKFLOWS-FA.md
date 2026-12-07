# گردش‌کارهای GitHub Actions

- `Build Windows`: ساخت پوشهٔ برنامهٔ ویندوز و ZIP؛ روی push به main و اجرای دستی اجرا می‌شود. با push تگ `v*`، ZIP را در GitHub Releases منتشر می‌کند.
- `Manga Web`: اجرای موقت رابط Gradio و ساخت لینک عمومی تا پایان job؛ میزبانی دائمی نیست.
- `Fetch and publish OCR models`: دریافت مدل‌ها با اجرای دستی یا زمان‌بندی ماهانه و بارگذاری در Release با تگ ثابت `models`.
- `Test OCR and translation`: بررسی نحو و فایل‌های موتور، اجرای OCR واقعی روی تصویر آزمایشی، و تست API ترجمه در صورت تنظیم Secret با نام `GEMINI_API_KEY`.

## انتشار نسخهٔ ویندوز

برای انتشار خودکار، یک تگ مانند `v1.0.0` بساز و push کن:

```bash
git tag v1.0.0
git push origin v1.0.0
```

در مخزن GitHub از Settings → Actions → General، اجازهٔ `Read and write permissions` برای GITHUB_TOKEN را فعال کن. Workflow به `contents: write` نیاز دارد.

## تست زندهٔ ترجمه

در Settings → Secrets and variables → Actions یک Repository secret با نام `GEMINI_API_KEY` بساز. بدون این Secret، تست OCR اجرا می‌شود اما تست آنلاین ترجمه Skip خواهد شد.

## مدل‌های OCR

Workflow مدل‌ها را در Release با تگ `models` منتشر می‌کند. کد برنامه در این فورک به همین مخزن `mohamd1382t-debug/mm` اشاره می‌کند.

> فایل keystore و متن رمز آن از بسته حذف شده‌اند؛ در این تنظیم فعلی Workflow اندروید ساخته نمی‌شود. فایل کلید خصوصی را در مخزن عمومی قرار نده.
