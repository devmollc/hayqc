import hashlib

from django.contrib.auth.views import (
    LoginView,
    LogoutView,
    PasswordResetCompleteView,
    PasswordResetConfirmView,
    PasswordResetDoneView,
    PasswordResetView,
)
from django.http import HttpResponse
from django.urls import reverse_lazy

from apps.core.ratelimit import client_ip, rate_limited

from .forms import EmailAuthenticationForm, StyledPasswordResetForm, StyledSetPasswordForm

RATE_WINDOW = 3600  # seconds


class RateLimitedPostMixin:
    """Cap POSTs per client IP and per submitted address.

    Per address stops one account being guessed (or one inbox reset-bombed) from
    rotating IPs; per IP stops one client spraying many addresses.
    """

    rate_scope = ""
    email_field = ""
    ip_limit = 0
    email_limit = 0

    def post(self, request, *args, **kwargs):
        email = request.POST.get(self.email_field, "").strip().lower()
        email_key = hashlib.sha256(email.encode()).hexdigest()[:32]
        if rate_limited(f"{self.rate_scope}_ip:{client_ip(request)}", self.ip_limit, RATE_WINDOW) or (
            email and rate_limited(f"{self.rate_scope}_email:{email_key}", self.email_limit, RATE_WINDOW)
        ):
            return HttpResponse("Too many attempts. Try again later.", status=429, content_type="text/plain")
        return super().post(request, *args, **kwargs)


class AccountLoginView(RateLimitedPostMixin, LoginView):
    rate_scope = "staff_login"
    email_field = "username"
    ip_limit = 20
    email_limit = 10
    template_name = "accounts/login.html"
    authentication_form = EmailAuthenticationForm


class AccountLogoutView(LogoutView):
    pass


class AccountPasswordResetView(RateLimitedPostMixin, PasswordResetView):
    rate_scope = "password_reset"
    email_field = "email"
    ip_limit = 5
    email_limit = 3
    template_name = "accounts/password_reset.html"
    form_class = StyledPasswordResetForm
    email_template_name = "accounts/password_reset_email.html"
    success_url = reverse_lazy("accounts:password_reset_done")


class AccountPasswordResetDoneView(PasswordResetDoneView):
    template_name = "accounts/password_reset_done.html"


class AccountPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "accounts/password_reset_confirm.html"
    form_class = StyledSetPasswordForm
    success_url = reverse_lazy("accounts:password_reset_complete")


class AccountPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "accounts/password_reset_complete.html"
