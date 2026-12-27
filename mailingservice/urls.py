from django.urls import path
from django.views.decorators.cache import cache_page

from mailingservice.apps import MailingserviceConfig
from mailingservice.views import ClientsListView, ClientsDetailView, ClientsCreateView, ClientsUpdateView, \
    ClientsDeleteView, MessageCreateView, MessageDeleteView, MessageDetailView, MessageListView, MessageUpdateView, \
    MailingSettingsUpdateView, MailingSettingsDeleteView, MailingSettingsCreateView, MailingSettingsDetailView, \
    MailingSettingsListView, MailingSendView, HomeView, MailingDisableView

app_name = MailingserviceConfig.name

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    # Клиенты
    path("client/", ClientsListView.as_view(), name="client_list"),
    path("client/detail/<int:pk>/", cache_page(60)(ClientsDetailView.as_view()), name="client_detail"),
    path("client/create/", ClientsCreateView.as_view(), name="client_create"),
    path("client/<int:pk>/update/", ClientsUpdateView.as_view(), name="client_update"),
    path("client/<int:pk>/delete/", ClientsDeleteView.as_view(), name="client_delete"),
    # Сообщения
    path("message/", MessageListView.as_view(), name="message_list"),
    path("message/detail/<int:pk>", cache_page(60)(MessageDetailView.as_view()), name="message_detail"),
    path("message/create/", MessageCreateView.as_view(), name="message_create"),
    path("message/<int:pk>/update/", MessageUpdateView.as_view(), name="message_update"),
    path("message/<int:pk>/delete/", MessageDeleteView.as_view(), name="message_delete"),
    # Рассылки
    path("mailingsettings/", MailingSettingsListView.as_view(), name="mailingsettings_list"),
    path("mailingsettings/detail/<int:pk>/", cache_page(60)(MailingSettingsDetailView.as_view()), name="mailingsettings_detail"),
    path("mailingsettings/create/", MailingSettingsCreateView.as_view(), name="mailingsettings_create"),
    path("mailingsettings/<int:pk>/update/", MailingSettingsUpdateView.as_view(), name="mailingsettings_update"),
    path("mailingsettings/<int:pk>/delete/", MailingSettingsDeleteView.as_view(), name="mailingsettings_delete"),
    path("mailingsettings/<int:pk>/disable/", MailingDisableView.as_view(), name="mailingsettings_disable"),  # Отключение рассылок модером

    path("mailingsettings/<int:pk>/send/", MailingSendView.as_view(), name="mailingsettings_send"),  # Отправка рассылок
]
