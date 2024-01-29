from django.contrib import admin
from .models import User, Contact
from django.contrib.auth.admin import UserAdmin as DjanoAdmin
from django.contrib.auth.models import Group

# Register your models here.


class UserAdmin(DjanoAdmin):
    model = User
    list_display = (
        "id",
        "email",
        "is_superuser",
        "is_active",
        "email_verified",
    )
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            "Personal info",
            {
                "fields": (
                    "user_name",
                    "first_name",
                    "last_name",
                )
            },
        ),
        (
            "Account",
            {
                "fields": (
                    "is_active",
                    "email_verified",
                    "is_subscribed",
                    "stripe_customer_id",
                    "transcribe_count",
                )
            },
        ),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
        (
            "Permissions",
            {
                "fields": (
                    "is_staff",
                    "is_superuser",
                )
            },
        ),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "password1",
                    "password2",
                    "user_name",
                ),
            },
        ),
    )
    ordering = ("email",)
    search_fields = (
        "email",
        "user_name",
    )


admin.site.unregister(Group)
admin.site.register(User, UserAdmin)


admin.site.register(Contact)
