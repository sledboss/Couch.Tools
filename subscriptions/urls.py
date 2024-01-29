from django.urls import path
from .views import CheckoutView, WebhookView, ManageSubscriptionView

urlpatterns = [
    path("checkout/<str:price_id>", CheckoutView.as_view(), name="checkout"),
    path("webhook/", WebhookView.as_view(), name="webhook"),
    path(
        "manage-subscription/",
        ManageSubscriptionView.as_view(),
        name="manage_subscription",
    ),
]
