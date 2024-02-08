# imports
from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.forms import AuthenticationForm
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.forms import (
    UserCreationForm,
    PasswordChangeForm,
    PasswordResetForm,
    SetPasswordForm,
)

# models
from .models import User


class DateInput(forms.DateInput):
    input_type = "date"


class SignupForm(UserCreationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].widget.attrs["class"] = "form-control"
        self.fields["email"].widget.attrs["placeholder"] = _("Enter Your Email")
        self.fields["user_name"].widget.attrs["class"] = "form-control"
        self.fields["user_name"].widget.attrs["placeholder"] = _("Enter Your Name")
        self.fields["user_name"].required = True
        self.fields["password1"].widget.attrs["class"] = "r-pass col-11"
        self.fields["password1"].widget.attrs["placeholder"] = _("Enter Your Password")
        self.fields["password2"].widget.attrs["class"] = "r-pass col-11"
        self.fields["password2"].widget.attrs["placeholder"] = _(
            "Re-enter Your Password"
        )

    class Meta:
        model = User
        fields = (
            "email",
            "user_name",
            "password1",
            "password2",
        )


class UserLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super(UserLoginForm, self).__init__(*args, **kwargs)
        self.fields["username"].widget.attrs["class"] = "form-control"
        self.fields["username"].widget.attrs["placeholder"] = "Enter Your Email"
        self.fields["password"].widget.attrs["class"] = "r-pass col-11"
        self.fields["password"].widget.attrs["placeholder"] = "Enter Your Password"

    username = forms.EmailField()


class UserPasswordResetForm(PasswordResetForm):
    def __init__(self, *args, **kwargs):
        super(UserPasswordResetForm, self).__init__(*args, **kwargs)
        self.fields["email"].widget.attrs["class"] = "form-control"

    def clean_email(self):
        data = self.cleaned_data["email"]
        return data.lower()


class UserPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["old_password"].widget.attrs["class"] = "r-pass col-11"
        self.fields["new_password1"].widget.attrs["class"] = "r-pass col-11"
        self.fields["new_password2"].widget.attrs["class"] = "r-pass col-11"


class SetUserPasswordForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["new_password1"].widget.attrs["class"] = "r-pass col-11"
        self.fields["new_password2"].widget.attrs["class"] = "r-pass col-11"
