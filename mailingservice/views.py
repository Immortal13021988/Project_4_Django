from django.shortcuts import render
from mailingservice.models import Massage, MailingSettings, Client
from django.views.generic import ListView, DetailView, TemplateView, View
from django.views.generic.edit import CreateView, UpdateView, DeleteView


class ClientsListView(ListView):
    model = Client
# def clients_list(request):
#     clients = Client.objects.all()
#     context = {"clients": clients}
#     return render(request, "mailingservice/clients_list.html", context)


class ClientsDetailView(DetailView):
    model = Client

