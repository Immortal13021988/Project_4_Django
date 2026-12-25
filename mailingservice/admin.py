from django.contrib import admin
from mailingservice.models import Client, Massage, MailingSettings


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("id", "first_name", "last_name", "email")
    list_filter = ("first_name", "last_name",)
    search_fields = ("name",)


@admin.register(Massage)
class MassageAdmin(admin.ModelAdmin):
    list_display = ("id", "topic_massage",)
    list_filter = ("topic_massage",)
    search_fields = ("topic_massage",)


@admin.register(MailingSettings)
class MailingSettingsAdmin(admin.ModelAdmin):
    list_display = ("message", )
    list_filter = ("message",)
    search_fields = ("message",)
