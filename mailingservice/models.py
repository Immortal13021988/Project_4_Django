from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Client(models.Model):
    """Модель клиентов"""

    email = models.CharField(
        unique=True,
        verbose_name="Email",
        help_text="Электронная почта",
    )
    first_name = models.CharField(
        max_length=50,
        verbose_name="Имя",
        blank=True,
        null=True,
    )
    last_name = models.CharField(
        max_length=50,
        verbose_name="Фамилия",
        blank=True,
        null=True,
    )
    comment = models.CharField(
        max_length=400,
        verbose_name="Комментарий",
        blank=True,
        null=True,
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        verbose_name="Отправитель",
        blank=True,
        null=True,
    )

    def __str__(self):
        return f"{self.email}"

    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"


class Message(models.Model):
    """Модель сообщения"""

    topic_message = models.CharField(verbose_name="Тема", max_length=300)
    body_message = models.TextField(verbose_name="Сообщение")
    created_at = models.DateTimeField(
        verbose_name="Дата создания", default=timezone.now
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        verbose_name="Владелец сообщения",
        blank=True,
        null=True,
    )

    def __str__(self):
        return f"{self.topic_message}"

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"


class MailingSettings(models.Model):
    """Настройки рассылки"""

    class Status(models.TextChoices):
        CREATED = "Создана"
        STARTED = "Запущена"
        COMPLETED = "Завершена"
        DISABLED = "Отключена"

    status = models.CharField(
        choices=Status.choices,
        max_length=10,
        default=Status.CREATED,
        verbose_name="Статус рассылки",
    )

    start_time = models.DateTimeField(
        verbose_name="Дата и время начала отправки",
    )
    end_time = models.DateTimeField(
        verbose_name="Дата и время окончания отправки",
    )
    message = models.ForeignKey(
        "Message", on_delete=models.CASCADE, verbose_name="Сообщение к отправке"
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        verbose_name="Владелец рассылки",
        blank=True,
        null=True,
    )
    clients = models.ManyToManyField(
        "Client",
        verbose_name="Получатели рассылки",
    )

    def update_status(self):
        """Пересчитывает статус по текущему времени и сохраняет его в базе, добавлен статус 'отключено'
            т.е. если отключено - то пересчитывать не будет"""

        if self.status == self.Status.DISABLED:
            return

        now = timezone.now()
        if now < self.start_time:
            new_status = self.Status.CREATED
        elif now > self.end_time:
            new_status = self.Status.COMPLETED
        else:
            new_status = self.Status.STARTED

        if self.status != new_status:
            self.status = new_status
            self.save(update_fields=["status"])

    def clean(self):
        """Валидация начала и конца отправки"""
        super().clean()
        if self.start_time and self.end_time and self.start_time >= self.end_time:
            raise ValidationError(
                {"end_time": "Дата и время окончания должны быть позже начала."}
            )

    def __str__(self):
        return f"Рассылка {self.message} - {self.status}"

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"
        permissions = [("can_disable_mailing", "Может отключить рассылку")]


class MailingReport(models.Model):
    """Отчет о рассылках (попытки)"""

    class Status(models.TextChoices):
        SUCCESS = "Успешно"
        FAIL = "Не успешно"

    attempt_time = models.DateTimeField(
        verbose_name="Дата и время последней попытки",
        auto_now=True
    )
    status = models.CharField(
        choices=Status.choices,
        blank=True,
        null=True,
        max_length=10,
        verbose_name="Статус попытки (успешно / не успешно)",
    )
    response = models.TextField(
        verbose_name="Ответ почтового сервера",
        blank=True,
        null=True,
    )
    mailing = models.ForeignKey(
        MailingSettings,
        on_delete=models.SET_NULL,
        related_name="reports",
        verbose_name="Рассылка",
        blank=True,
        null=True,
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        verbose_name="Владелец рассылки",
        blank=True,
        null=True,
    )

    def __str__(self):
        return f"{self.mailing} — {self.status} — {self.attempt_time:%d.%m.%Y %H:%M}"

    class Meta:
        verbose_name = "Отчет"
        verbose_name_plural = "Отчеты"
        ordering = ["-attempt_time"]
