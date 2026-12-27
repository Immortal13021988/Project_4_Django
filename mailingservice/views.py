from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse_lazy

from .forms import ClientForm, MessageForm, MailingSettingsForm
from .models import Client, Message, MailingSettings
from .services import send_mailing, get_mailingsettings_list_from_cache, get_message_list_from_cache, \
    get_client_list_from_cache
from django.views.generic import ListView, DetailView, View, TemplateView
from django.views.generic.edit import CreateView, UpdateView, DeleteView

from .utils import is_manager


class OwnerListMixin(LoginRequiredMixin):
    """Список: свой — или всё для менеджера и суперпользователя."""

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.is_superuser or is_manager(user):
            return qs
        return qs.filter(owner=user)


class OwnerObjectMixin(LoginRequiredMixin):
    """Чужой объект можно открыть менеджеру/суперюзеру,
    но редактировать и удалять — только владельцу или суперпользователю."""

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        user = self.request.user
        if obj.owner == user or user.is_superuser:
            return obj
        if is_manager(user):
            return obj
        raise PermissionDenied


class OwnerEditMixin(LoginRequiredMixin):
    """Изменять и удалять может только владелец или суперпользователь."""

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if obj.owner != self.request.user and not self.request.user.is_superuser:
            raise PermissionDenied
        return obj


class OwnerCreateMixin:
    """Создание: владелец проставляется до сохранения."""

    def form_valid(self, form):
        response = super().form_valid(form)
        cache.delete(f"client_list_{self.request.user.pk}")
        return response


class CanEditMixin:
    """Флаг can_edit в контекст: показывать ли кнопки в шаблоне."""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        obj = getattr(self, "object", None)
        user = self.request.user
        context["can_edit"] = bool(
            obj and (obj.owner == user or user.is_superuser)
        )
        return context


class ClientsListView(OwnerListMixin, ListView):
    model = Client

    def get_queryset(self):

        return get_client_list_from_cache(self.request.user)


class ClientsDetailView(OwnerObjectMixin, CanEditMixin, DetailView):
    model = Client


class ClientsCreateView(LoginRequiredMixin, OwnerCreateMixin, CreateView):
    model = Client
    form_class = ClientForm
    success_url = reverse_lazy("mailingservice:client_list")


class ClientsUpdateView(OwnerEditMixin, UpdateView):
    model = Client
    form_class = ClientForm
    success_url = reverse_lazy("mailingservice:client_list")


class ClientsDeleteView(OwnerEditMixin, DeleteView):
    model = Client
    form_class = ClientForm
    success_url = reverse_lazy("mailingservice:client_list")


class MessageListView(OwnerListMixin, ListView):
    model = Message

    def get_queryset(self):

        return get_message_list_from_cache(self.request.user)


class MessageDetailView(OwnerObjectMixin, CanEditMixin, DetailView):
    model = Message


class MessageCreateView(LoginRequiredMixin, OwnerCreateMixin, CreateView):
    model = Message
    form_class = MessageForm
    success_url = reverse_lazy("mailingservice:message_list")


class MessageUpdateView(OwnerEditMixin, UpdateView):
    model = Message
    form_class = MessageForm
    success_url = reverse_lazy("mailingservice:message_list")


class MessageDeleteView(OwnerEditMixin, DeleteView):
    model = Message
    form_class = MessageForm
    success_url = reverse_lazy("mailingservice:message_list")


class MailingSettingsListView(OwnerListMixin, ListView):
    model = MailingSettings

    def get_queryset(self):
        return get_mailingsettings_list_from_cache(self.request.user)


class MailingSettingsDetailView(OwnerObjectMixin, CanEditMixin, DetailView):
    model = MailingSettings

    def get_context_data(self, **kwargs):
        """Сбор статистики попыток"""
        context = super().get_context_data(**kwargs)
        reports = self.object.reports.all()
        context["attempts_total"] = reports.count()
        context["attempts_ok"] = reports.filter(status="Успешно").count()
        context["attempts_fail"] = reports.filter(status="Не успешно").count()
        return context


class MailingSettingsCreateView(LoginRequiredMixin, OwnerCreateMixin, CreateView):
    model = MailingSettings
    form_class = MailingSettingsForm
    success_url = reverse_lazy("mailingservice:mailingsettings_list")

    def get_form_kwargs(self):
        """Что бы не показывать чужих клиентов и сообщения при создании и редактировании"""
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs


class MailingSettingsUpdateView(OwnerEditMixin, UpdateView):
    model = MailingSettings
    form_class = MailingSettingsForm
    success_url = reverse_lazy("mailingservice:mailingsettings_list")

    def get_form_kwargs(self):
        """Что бы не показывать чужих клиентов и сообщения при создании и редактировании"""
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs


class MailingSettingsDeleteView(OwnerEditMixin, DeleteView):
    model = MailingSettings
    form_class = MailingSettingsForm
    success_url = reverse_lazy("mailingservice:mailingsettings_list")


class MailingSendView(PermissionRequiredMixin, View):
    """Ручной запуск рассылки"""

    permission_required = "mailingservice.can_disable_mailing"

    def post(self, request, pk):
        mailing = get_object_or_404(MailingSettings, pk=pk)
        if mailing.owner != request.user and not request.user.is_superuser:
            raise PermissionDenied
        try:
            sent = send_mailing(mailing)
            messages.success(request, f"Рассылка отправлена: {sent} писем доставлено.")
        except ValueError as err:
            messages.error(request, str(err))
        return redirect("mailingservice:mailingsettings_detail", pk=pk)


class HomeView(TemplateView):
    template_name = "mailingservice/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        mailings = MailingSettings.objects.all()
        for mailing in mailings:
            mailing.update_status()

        context["total_mailings"] = mailings.count()
        context["active_mailings"] = mailings.filter(
            status=MailingSettings.Status.STARTED
        ).count()
        context["total_clients"] = Client.objects.count()
        return context


class MailingDisableView(View):

    def post(self, request, pk):
        if not is_manager(request.user):
            raise PermissionDenied
        mailing = get_object_or_404(MailingSettings, pk=pk)
        mailing.status = MailingSettings.Status.DISABLED
        mailing.save(update_fields=["status"])
        return redirect("mailingservice:mailingsettings_list")
