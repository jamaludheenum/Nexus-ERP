from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ("email", "username", "role", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active")
    ordering = ("email",)

    # Show our custom ERP fields when editing or adding a user in Admin
    fieldsets = UserAdmin.fieldsets + (
        ("ERP Profile", {"fields": ("role", "phone_number")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("ERP Profile", {"fields": ("email", "role", "phone_number")}),
    )