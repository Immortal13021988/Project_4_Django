from django.urls import path

from mailingservice.apps import MailingserviceConfig
from mailingservice.views import ClientsListView, ClientsDetailView, ClientsCreateView, ClientsUpdateView, \
    ClientsDeleteView, MassageCreateView, MassageDeleteView, MassageDetailView, MassageListView, MassageUpdateView

app_name = MailingserviceConfig.name

urlpatterns = [
    path("", ClientsListView.as_view(), name="client_list"),
    path("client/detail/<int:pk>", ClientsDetailView.as_view(), name="client_detail"),
    path("client/create/", ClientsCreateView.as_view(), name="client_create"),
    path("client/<int:pk>/update", ClientsUpdateView.as_view(), name="client_update"),
    path("client/<int:pk>/delete", ClientsDeleteView.as_view(), name="client_delete"),
    path("massage/", MassageListView.as_view(), name="massage_list"),
    path("massage/detail/<int:pk>", MassageDetailView.as_view(), name="massage_detail"),
    path("massage/create/", MassageCreateView.as_view(), name="massage_create"),
    path("massage/<int:pk>/update", MassageUpdateView.as_view(), name="massage_update"),
    path("massage/<int:pk>/delete", MassageDeleteView.as_view(), name="massage_delete"),

]
