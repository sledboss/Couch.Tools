from django.contrib import admin
from dashboard.models import Transcription, Tag

# Register your models here.


class TranscriptionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "title",
    )
    search_fields = [
        "id",
        "user__username",
        "title",
    ]

    raw_id_fields = ("user",)
    filter_horizontal = ("tags",)


class TagAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "name",
    )
    search_fields = [
        "id",
        "user__username",
    ]

    raw_id_fields = ("user",)


admin.site.register(Transcription, TranscriptionAdmin)
admin.site.register(Tag, TagAdmin)
