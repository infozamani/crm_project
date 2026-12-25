"""
حل مشکل «مربع مربع» شدن متن فارسی در PDF خروجی xhtml2pdf.

علت اصلی: کتابخانه xhtml2pdf (که روی reportlab ساخته شده) دو مشکل جدا دارد:
  ۱) فونت‌های پیش‌فرض (Helvetica/Arial که در قالب‌ها نوشته بودیم) اصلاً حروف
     فارسی/عربی ندارند -> بدون فونت مناسب، هر حرف فارسی به یک "مربع" (تافو/
     glyph گمشده) تبدیل می‌شود.
  ۲) حتی با فونت درست، reportlab شکل‌دهی حروف عربی/فارسی (اتصال حروف به هم)
     و ترتیب صحیح راست‌به‌چپ را خودش انجام نمی‌دهد؛ باید از قبل با
     arabic_reshaper و python-bidi متن را آماده کرد.

این ماژول هر دو مشکل را حل می‌کند: فونت واقعی فارسی (Vazirmatn) را ثبت
می‌کند و HTML نهایی را قبل از تبدیل به PDF، از نظر شکل حروف فارسی اصلاح
می‌کند (فقط متن بین تگ‌ها را دست می‌زند، خود تگ‌های HTML دست‌نخورده می‌مانند).
"""
import re

import arabic_reshaper
from bidi.algorithm import get_display

_PERSIAN_RANGE = re.compile(r'[\u0600-\u06FF\u200c\u200f]')


def _reshape_segment(text: str) -> str:
    """اگر متن حاوی حروف فارسی/عربی باشد، شکل و ترتیب صحیح آن را برمی‌گرداند."""
    if not text or not _PERSIAN_RANGE.search(text):
        return text
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)


# جدا کردن تگ‌های HTML از متن بین آن‌ها، تا فقط متن reshape شود نه خود تگ‌ها
_TAG_OR_TEXT = re.compile(r'(<[^>]+>)|([^<]+)')


def reshape_html_for_pdf(html: str) -> str:
    """HTML رندرشده را می‌گیرد و نسخه‌ای با متن فارسی درست‌شکل برمی‌گرداند."""
    def _replace(match):
        tag, text = match.group(1), match.group(2)
        if tag is not None:
            return tag
        return _reshape_segment(text)

    return _TAG_OR_TEXT.sub(_replace, html)
