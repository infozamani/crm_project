"""
اسکریپت تشخیصی مستقل — بدون نیاز به جنگو.
این را مستقیم با venv پروژه‌تان اجرا کنید تا دقیقاً مشخص شود مشکل کجاست:

    (venv) > python test_persian_pdf.py

اگر پیام‌های ❌ دیدید، همان‌جا مشکل است. اگر همه ✅ بود ولی PDF واقعی پروژه
هنوز خراب است، یعنی مشکل در نحوه صدا زدن reshape_html_for_pdf() در
views.py شماست (مثلاً فراموش شده صدا زده شود، یا قبل از render نه بعدش).
"""
import sys

print("=" * 60)
print("مرحله ۱: بررسی نصب بودن کتابخانه‌ها")
print("=" * 60)

try:
    import arabic_reshaper
    print("✅ arabic_reshaper نصب است.")
except ImportError as e:
    print(f"❌ arabic_reshaper نصب نیست یا import آن خطا می‌دهد: {e}")
    print("   دستور نصب: pip install arabic-reshaper")
    sys.exit(1)

try:
    from bidi.algorithm import get_display
    print("✅ python-bidi نصب است.")
except ImportError as e:
    print(f"❌ python-bidi نصب نیست یا import آن خطا می‌دهد: {e}")
    print("   دستور نصب: pip install python-bidi")
    sys.exit(1)

try:
    from xhtml2pdf import pisa
    print("✅ xhtml2pdf نصب است.")
except ImportError as e:
    print(f"❌ xhtml2pdf نصب نیست: {e}")
    sys.exit(1)

print()
print("=" * 60)
print("مرحله ۲: بررسی خروجی خود reshape (بدون PDF)")
print("=" * 60)

sample = "گزارش خلاصه فروش"
reshaped = arabic_reshaper.reshape(sample)
final = get_display(reshaped)

print(f"متن اصلی:      {sample}")
print(f"بعد از reshape: {reshaped}")
print(f"بعد از bidi:    {final}")

if reshaped == sample:
    print("❌ reshape هیچ تغییری نداد! یعنی arabic_reshaper درست کار نمی‌کند.")
else:
    print("✅ reshape با موفقیت حروف را به فرم متصل تبدیل کرد.")

print()
print("=" * 60)
print("مرحله ۳: ساخت یک PDF واقعی آزمایشی")
print("=" * 60)

import os
FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "fonts")
font_path = os.path.join(FONT_DIR, "Vazirmatn-Regular.ttf")

if not os.path.exists(font_path):
    print(f"❌ فونت پیدا نشد در مسیر: {font_path}")
    print("   مطمئن شوید Vazirmatn-Regular.ttf را در static/fonts/ کپی کرده‌اید")
    print("   و این اسکریپت را از پوشه اصلی پروژه (کنار پوشه static) اجرا می‌کنید.")
    sys.exit(1)
else:
    print(f"✅ فونت پیدا شد: {font_path}")

html = f"""
<!DOCTYPE html><html><head><meta charset="UTF-8">
<style>
    @font-face {{ font-family: 'Vazirmatn'; src: url('{font_path}'); }}
    body {{ font-family: 'Vazirmatn'; font-size: 16px; }}
    p {{ text-align: right; }}
</style></head><body>
<p>{final}</p>
<p>{get_display(arabic_reshaper.reshape("این یک متن آزمایشی برای بررسی درستی نمایش حروف فارسی است."))}</p>
</body></html>
"""

output_path = "diagnostic_output.pdf"
with open(output_path, "wb") as f:
    result = pisa.CreatePDF(src=html, dest=f, encoding="utf-8")

if result.err:
    print("❌ خطا در تولید PDF.")
else:
    print(f"✅ فایل {output_path} ساخته شد. آن را باز کنید و بررسی کنید.")
    print("   اگر این فایل درست نمایش داده شد ولی PDF واقعی پروژه خراب بود،")
    print("   مشکل قطعاً در views.py شماست، نه در این پایپ‌لاین.")

print()
print("=" * 60)
print("تمام. اگر همه چک‌ها ✅ بودند اما مشکل ادامه داشت، فایل views.py")
print("مربوط به Quote/Contract PDF خودتان را کامل برایم بفرستید.")
print("=" * 60)
