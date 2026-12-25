from django.urls import path
from mailingservice.apps import MailingserviceConfig

from mailingservice.views import ClientsListView, ClientsDetailView


app_name = MailingserviceConfig.name


urlpatterns = [
    path("", ClientsListView.as_view(), name="client_list"),
    path("detail/", ClientsDetailView.as_view(), name="client_detail"),
]
