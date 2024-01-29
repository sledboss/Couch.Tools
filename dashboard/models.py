from django.db import models
from django.utils.translation import gettext_lazy as _


class Transcription(models.Model):
    user = models.ForeignKey(
        "users.User", verbose_name=_("User"), on_delete=models.CASCADE
    )
    title = models.TextField(_("Title"))
    youtube_link = models.URLField(
        _("Youtube link"), max_length=200, null=True, blank=True
    )
    image = models.ImageField(
        _("Image"),
    )
    transcription = models.TextField(_("Transcription"))
    summary = models.TextField(_("Summary"))
    duration = models.TextField(_("Duration"))
    tags = models.ManyToManyField(
        "dashboard.Tag",
        verbose_name=_("Tags"),
        related_name="transcription_tags",
        null=True,
        blank=True,
    )
    created_at = models.DateField(_("Created Date"), auto_now_add=True)

    class Meta:
        ordering = ["-id"]
        verbose_name = "Transcription"
        verbose_name_plural = "Transcriptions"

    def __str__(self):
        return f"{self.id}"


class Tag(models.Model):
    user = models.ForeignKey(
        "users.User",
        verbose_name=_("User"),
        on_delete=models.CASCADE,
        related_name="user_tags",
    )
    name = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.name}"

    class Meta:
        ordering = ["-id"]
        verbose_name = "Tag"
        verbose_name_plural = "Tags"
