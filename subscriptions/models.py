# imports
from django.db import models
from django.utils.translation import gettext_lazy as _


# constants
from .constants import SUBSCRIPTION_STATUS


class Subscription(models.Model):
    SUBSCRIPTION_STATUS = (
        (SUBSCRIPTION_STATUS["ACTIVE"], "active"),
        (SUBSCRIPTION_STATUS["INACTIVE"], "inactive"),
        (SUBSCRIPTION_STATUS["CANCELLED"], "cancelled"),
        (SUBSCRIPTION_STATUS["UNPAID"], "unpaid"),
    )
    user = models.ForeignKey(
        "users.User",
        verbose_name=_("User"),
        on_delete=models.CASCADE,
        related_name="subscription",
    )
    subscription_id = models.TextField(_("Subscription Id"))
    price_id = models.TextField(_("Price Id"))
    unit_amount = models.TextField(_("Unit Amount"))
    stripe_subscription = models.JSONField(_("Stripe Subscription"), default=dict)
    stripe_product = models.JSONField(_("Stripe Product"), default=dict)
    status = models.CharField(_("Status"), choices=SUBSCRIPTION_STATUS, max_length=50)

    class Meta:
        verbose_name = "Subscription"
        verbose_name_plural = "Subscriptions"

    def __str__(self):
        return f"{self.id}"
