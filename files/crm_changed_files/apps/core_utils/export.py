def safe_cell(value):
    """خنثی‌کردن تزریق فرمول در خروجی CSV/Excel."""
    text = str(value)
    return f"'{text}" if text.startswith(('=', '+', '-', '@', '\t', '\r')) else text
