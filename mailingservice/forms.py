from django import forms
from django.core.exceptions import ValidationError
from django.forms import BooleanField
from django.utils import timezone

from mailingservice.models import Client, Message, MailingSettings

STOP_WORDS = ["казино", "криптовалюта", "крипта", "биржа", "дешево", "бесплатно", "обман", "полиция", "радар"]


class StyleFormMixin:
    """Общая стилизация полей"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field, forms.BooleanField):
                field.widget.attrs["class"] = "form-check-input"
            else:
                field.widget.attrs["class"] = "form-control"


class ClientForm(StyleFormMixin, forms.ModelForm):
    class Meta:
        model = Client
        fields = ("first_name", "last_name", "email", "comment")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].widget.attrs.update(
            {"placeholder": "Введите адрес электронной почты"}
        )
        self.fields["first_name"].widget.attrs.update({"placeholder": "Введите имя"})
        self.fields["last_name"].widget.attrs.update({"placeholder": "Введите фамилию"})
        self.fields["comment"].widget.attrs.update({"placeholder": "Напишите комментарий"})

    def _check_stop_words(self, value, field_name, label):
        for word in STOP_WORDS:
            if value and word in value.lower():
                self.add_error(field_name, f"{label} не может содержать слово: {word.upper()}")
        return value

    def clean_first_name(self):
        return self._check_stop_words(
            self.cleaned_data.get("first_name"), "first_name", "Имя"
        )

    def clean_last_name(self):
        return self._check_stop_words(
            self.cleaned_data.get("last_name"), "last_name", "Фамилия"
        )


class MessageForm(StyleFormMixin, forms.ModelForm):
    class Meta:
        model = Message
        fields = ("topic_message", "body_message")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["topic_message"].widget.attrs.update({"placeholder": "Укажите тему"})
        self.fields["body_message"].widget.attrs.update(
            {"placeholder": "Введите текст сообщения"}
        )

    def clean_topic_message(self):
        topic_message = self.cleaned_data.get("topic_message")
        for word in STOP_WORDS:
            if topic_message and word in topic_message.lower():
                self.add_error("topic_message", f"Тема не может содержать слово: {word.upper()}")
        return topic_message

    def clean_body_message(self):
        body_message = self.cleaned_data.get("body_message")
        for word in STOP_WORDS:
            if body_message and word in body_message.lower():
                self.add_error("body_message", f"Сообщение не может содержать слово: {word.upper()}")
        return body_message


class MailingSettingsForm(StyleFormMixin, forms.ModelForm):
    class Meta:
        model = MailingSettings
        fields = ("start_time", "end_time", "message", "clients")
        widgets = {
            "start_time": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
            ),
            "end_time": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
            ),
        }

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["message"].widget.attrs.update({"placeholder": "Выберите сообщение"})
        self.fields["clients"].widget.attrs.update({"placeholder": "Выберите клиента"})

        if user is not None:
            """Что бы не показывать чужих клиентов и сообщения при создании и редактировании"""
            is_staff_like = user.is_superuser or user.groups.filter(name="Менеджеры").exists()
            clients = Client.objects.all() if is_staff_like else Client.objects.filter(owner=user)
            messages_ = Message.objects.all() if is_staff_like else Message.objects.filter(owner=user)
            self.fields["clients"].queryset = clients
            self.fields["message"].queryset = messages_

    def clean_start_time(self):
        start_time = self.cleaned_data.get("start_time")
        if start_time and start_time < timezone.now():
            raise ValidationError("Дата и время начала не могут быть в прошлом.")
        return start_time

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get("start_time")
        end_time = cleaned_data.get("end_time")
        if start_time and end_time and start_time >= end_time:
            self.add_error("end_time", "Дата и время окончания должны быть позже начала.")
        return cleaned_data
