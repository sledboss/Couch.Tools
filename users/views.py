# Imports
from django.views.generic import View
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.contrib.auth import update_session_auth_hash
from .tokens import account_activation_token
from django.utils.http import urlsafe_base64_encode
from django.core.mail import EmailMessage
from django.utils.encoding import force_bytes
import requests
import json, mimetypes
from django.http import JsonResponse
from django.contrib.auth import views as auth_views
from .utils import validate_username


# Models
from users.models import User, Contact

# Forms
from .forms import SignupForm, UserPasswordChangeForm, SetUserPasswordForm


# Views
class RegisterView(View):
    def get(self, request, *args, **kwargs):
        context = {"form": SignupForm()}
        return render(request, "users/register.html", context=context)

    def post(self, request, *args, **kwargs):
        user_form = SignupForm(request.POST)
        context = {"form": user_form}
        username = user_form.data.get("user_name")
        if username != "":
            is_username_correct = validate_username(username)
            if is_username_correct == False:
                user_form.add_error(
                    "user_name",
                    "Username input field should only allow for uppercase and lowercase letters and numbers",
                )

        if user_form.is_valid():
            user_form.save()
            user = authenticate(
                request,
                username=request.POST["email"],
                password=request.POST["password1"],
            )
            login(request, user)
            return redirect("users:verify_email")
        messages.error(request, "Please remove the form errors")
        return render(request, "users/register.html", context=context)


class ContactSupportView(View):
    def get(self, request, *args, **kwargs):
        context = {}
        return render(request, "users/contact-support.html", context=context)

    def post(self, request, *args, **kwargs):
        category = request.POST.get("radioGroup")
        subject = request.POST.get("subject")
        query = request.POST.get("query")
        attachment = request.FILES.get("attachment", None)
        if attachment:
            # Check if the file is an image
            allowed_types = ["image"]
            file_type, encoding = mimetypes.guess_type(attachment.name)
            if not any(
                file_type.startswith(audio_type) for audio_type in allowed_types
            ):
                messages.error(request, "Only image files are allowed!")
                return redirect("users:contact_support")

        Contact.objects.create(
            category=category,
            subject=subject,
            text=query,
            attachment=attachment,
        )
        messages.success(request, "Your request has been made successfully")

        return redirect("pages:home")


class ResetPasswordView(View):
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            form = UserPasswordChangeForm(request.user)
            context = {"form": form}
            return render(request, "users/reset-password.html", context)
        return redirect("users:login")

    def post(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            form = UserPasswordChangeForm(request.user, request.POST)
            if form.is_valid():
                user = form.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Your password was successfully updated!")
                return redirect("dashboard:dashboard")
            else:
                messages.error(request, "Please correct the error below.")
                return render(request, "users/reset-password.html", {"form": form})
        return redirect("users:login")


class SetPasswordView(View):
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated and not request.user.has_usable_password():
            form = SetUserPasswordForm(request.user)
            context = {"form": form}
            return render(request, "users/set-password.html", context)
        return redirect("users:login")

    def post(self, request, *args, **kwargs):
        if request.user.is_authenticated and not request.user.has_usable_password():
            form = SetUserPasswordForm(request.user, request.POST)
            if form.is_valid():
                user = form.save()
                update_session_auth_hash(request, user)
                messages.success(request, "Your password was successfully set!")
                return redirect("dashboard:dashboard")
            else:
                messages.error(request, "Please correct the error below.")
                return render(request, "users/set-password.html", {"form": form})
        return redirect("users:login")


# send email with verification link
def verify_email(request):
    if request.user.is_authenticated and not request.user.email_verified:
        current_site = get_current_site(request)
        user = request.user
        email = request.user.email
        subject = "Verify Email"
        message = render_to_string(
            "users/verify-email/verify-email.html",
            {
                "request": request,
                "user": user,
                "domain": current_site.domain,
                "uid": urlsafe_base64_encode(force_bytes(user.pk)),
                "token": account_activation_token.make_token(user),
            },
        )
        email = EmailMessage(subject, message, to=[email])
        email.content_subtype = "html"
        email.send()
        logout(request)
        return render(request, "users/verify-email/verify-email-done.html")
    return redirect("users:login")


def verify_email_done(request):
    return render(request, "users/verify-email/verify-email-done.html")


def verify_email_confirm(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None
    if user is not None and account_activation_token.check_token(user, token):
        user.email_verified = True
        user.save()
        # Log in the user
        login(request, user)
        messages.success(request, "You have successfully verified your account.")
        return redirect("dashboard:dashboard")
    else:
        messages.warning(request, "The link is invalid.")
    return render(request, "users/verify-email/verification-error.html")


class VerifyGrecaptchaView(View):
    def post(self, request, *args, **kwargs):
        data = json.load(request)
        response = data["data"]["response"]
        key = "6LfIPV8kAAAAABY_6DbJpn7IePLlGH4yCSTFyWjK"
        url = "https://www.google.com/recaptcha/api/siteverify"
        recaptcha_params = {"secret": key, "response": response}
        response = requests.post(url, data=recaptcha_params)
        if response.status_code != 200:
            return JsonResponse({"recaptcha": False}, status=200)
        else:
            return JsonResponse({"recaptcha": True}, status=200)


class CustomPasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    def post(self, request, *args, **kwargs):
        form = self.get_form()

        if form.is_valid():
            # Call the parent post method to handle the form
            response = super().post(request, *args, **kwargs)

            # Log in the user
            username = form.user
            auth_user = authenticate(
                request, username=username, password=form.cleaned_data["new_password1"]
            )
            messages.success(request, "Your password has been reset successfully")
            login(request, auth_user)

            # Redirect to the dashboard
            return redirect("dashboard:dashboard")

        # If the form is not valid, return the form with errors
        return self.form_invalid(form)
