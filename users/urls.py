# imports
from django.urls import path
from django.contrib.auth.views import LogoutView, LoginView
from .forms import UserLoginForm
from .views import (
    RegisterView,
    ContactSupportView,
    ResetPasswordView,
    SetPasswordView,
    verify_email,
    verify_email_confirm,
    verify_email_done,
    VerifyGrecaptchaView,
)


# urls
urlpatterns = [
    path("logout/", LogoutView.as_view(), name="logout"),
    path(
        "login/",
        LoginView.as_view(
            template_name="users/login.html", authentication_form=UserLoginForm
        ),
        name="login",
    ),
    path("register/", RegisterView.as_view(), name="register"),
    path("contact-support/", ContactSupportView.as_view(), name="contact_support"),
    path("reset-password/", ResetPasswordView.as_view(), name="reset_password"),
    path("set-password/", SetPasswordView.as_view(), name="set_password"),
    path("verify-email/", verify_email, name="verify_email"),
    path("verify-email-done/", verify_email_done, name="verify_email_done"),
    path(
        "verify-email-confirm/<uidb64>/<token>/",
        verify_email_confirm,
        name="verify-email-confirm",
    ),
    path(
        "verify-grecaptcha/", VerifyGrecaptchaView.as_view(), name="verify_grecaptcha"
    ),
]
