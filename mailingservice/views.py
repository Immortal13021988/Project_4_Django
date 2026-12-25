from django.shortcuts import render
from django.urls import reverse_lazy

from mailingservice.forms import MassageForm
from mailingservice.models import Massage, MailingSettings, Client
from django.views.generic import ListView, DetailView, View
from django.views.generic.edit import CreateView, UpdateView, DeleteView


class ClientsListView(ListView):
    model = Client
# def clients_list(request):
#     clients = Client.objects.all()
#     context = {"clients": clients}
#     return render(request, "mailingservice/clients_list.html", context)


class ClientsDetailView(DetailView):
    model = Client


class ClientsCreateView(CreateView):
    model = Client
    form_class = MassageForm
    success_url = reverse_lazy("mailingservice:client_list")


class ClientsDeleteView(DeleteView):
    model = Client
    form_class = MassageForm
    success_url = reverse_lazy("mailingservice:client_list")


class ClientsUpdateView(UpdateView):
    model = Client
    form_class = MassageForm
    success_url = reverse_lazy("mailingservice:client_list")


class MassageListView(ListView):
    model = Massage


class MassageDetailView(DetailView):
    model = Massage


class MassageCreateView(CreateView):
    model = Massage
    form_class = MassageForm
    success_url = reverse_lazy("mailingservice:massage_list")


class MassageDeleteView(DeleteView):
    model = Massage
    form_class = MassageForm
    success_url = reverse_lazy("mailingservice:massage_list")


class MassageUpdateView(UpdateView):
    model = Massage
    form_class = MassageForm
    success_url = reverse_lazy("mailingservice:massage_list")


class MailingSettingsListView(ListView):
    model = MailingSettings


class MailingSettingsDetailView(DetailView):
    model = MailingSettings


class MailingSettingsCreateView(CreateView):
    model = MailingSettings
    form_class = MassageForm
    success_url = reverse_lazy("mailingservice:mailingsetting_list")


class MailingSettingsDeleteView(DeleteView):
    model = MailingSettings
    form_class = MassageForm
    success_url = reverse_lazy("mailingservice:mailingsetting_list")


class MailingSettingsUpdateView(UpdateView):
    model = MailingSettings
    form_class = MassageForm
    success_url = reverse_lazy("mailingservice:mailingsetting_list")
