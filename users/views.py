from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.views import PasswordResetView, PasswordResetDoneView, PasswordResetConfirmView, \
    PasswordResetCompleteView
from django.core.exceptions import PermissionDenied
from django.core.mail import send_mail
from django.http import HttpResponseGone
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.views import View
from django.views.generic import CreateView, TemplateView, ListView

from .forms import CustomUserCreationForm
from .models import User


class RegisterView(CreateView):
    template_name = 'users/register.html'
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('users:login')

    def form_valid(self, form):
        """Подтверждение почты"""
        response = super().form_valid(form)

        self.object.is_active = False
        self.object.save(update_fields=["is_active"])

        # Генерируем ссылку активации
        uid = urlsafe_base64_encode(force_bytes(self.object.pk))
        token = default_token_generator.make_token(self.object)
        activation_link = self.request.build_absolute_uri(
            reverse("users:activate", kwargs={"uidb64": uid, "token": token})
        )

        send_mail(
            subject="Подтверждение регистрации",
            message=(
                f"Здравствуйте, {self.object.email}!\n\n"
                f"Подтвердите регистрацию по ссылке:\n{activation_link}"
            ),
            from_email=None,  # возьмётся из DEFAULT_FROM_EMAIL
            recipient_list=[self.object.email],
        )
        return response


class ActivateView(TemplateView):
    template_name = "users/activation_done.html"

    def get(self, request, *args, **kwargs):
        try:
            uid = force_str(urlsafe_base64_decode(kwargs["uidb64"]))
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            user = None

        if user is not None and default_token_generator.check_token(
                user, kwargs["token"]
        ):
            user.is_active = True
            user.save(update_fields=["is_active"])
            return super().get(request, *args, **kwargs)

        # Ссылка просрочена или неверна
        self.template_name = "users/activation_failed.html"
        return super().get(request, *args, **kwargs)


class UserPasswordResetView(PasswordResetView):
    template_name = "users/password_reset_form.html"
    email_template_name = "users/password_reset_email.html"
    success_url = reverse_lazy("users:password_reset_done")


class UserPasswordResetDoneView(PasswordResetDoneView):
    template_name = "users/password_reset_done.html"


class UserPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = "users/password_reset_confirm.html"
    success_url = reverse_lazy("users:password_reset_complete")


class UserPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = "users/password_reset_complete.html"


class UsersListView(PermissionRequiredMixin, ListView):
    """Список всех пользователей сервиса — только для менеджеров."""
    permission_required = "users.view_user"
    raise_exception = True
    model = User
    template_name = "users/users_list.html"
    context_object_name = "users"


class UserToggleBlockView(PermissionRequiredMixin, View):
    """Блокировка/разблокировка одним POST-запросом."""
    permission_required = "users.can_block_user"
    raise_exception = True

    def post(self, request, pk):
        user = get_object_or_404(User, pk=pk)
        if user.is_superuser and not request.user.is_superuser:
            raise PermissionDenied
        if user == request.user:
            raise PermissionDenied
        user.is_active = not user.is_active
        user.save(update_fields=["is_active"])
        return redirect("users:users_list")