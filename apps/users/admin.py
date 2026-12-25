from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User
from .signals import sync_role_group


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'first_name', 'last_name', 'role', 'phone_number', 'is_active_employee', 'is_staff')
    list_filter = ('role', 'is_active_employee', 'is_staff', 'is_superuser')
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('نقش', {'fields': ('role',)}),
    )

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        sync_role_group(form.instance)  # فرم ادمین گروه‌ها را بعد از save بازنویسی می‌کند

    fieldsets = BaseUserAdmin.fieldsets + (
        ('اطلاعات تکمیلی', {'fields': ('role', 'phone_number', 'is_active_employee')}),
    )
