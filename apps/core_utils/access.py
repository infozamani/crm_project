"""قواعد سطح رکورد: چه کسی همه رکوردها را می‌بیند و چه کسی فقط رکوردهای خودش."""


def sees_all_sales(user):
    return user.is_ceo or user.is_sales_manager


def is_limited_technician(user):
    """تکنسینی که فقط باید کارهای محول‌شده به خودش را ببیند."""
    return user.is_technician and not user.is_superuser


def technician_requests(user, queryset, prefix=''):
    """محدودکردن queryset به درخواست‌های تعمیرِ تخصیص‌یافته به تکنسین."""
    if not is_limited_technician(user):
        return queryset
    return queryset.filter(**{f'{prefix}assignments__technician__user': user}).distinct()
