from django.contrib import admin
from mailingservice.models import Client, Message, MailingSettings


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("id", "first_name", "last_name", "email")
    list_filter = ("first_name", "last_name",)
    search_fields = ("name",)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("id", "topic_message",)
    list_filter = ("topic_message",)
    search_fields = ("topic_message",)


@admin.register(MailingSettings)
class MailingSettingsAdmin(admin.ModelAdmin):
    list_display = ("message", )
    list_filter = ("message",)
    search_fields = ("message",)
