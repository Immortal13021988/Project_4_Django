from datetime import datetime

from django.conf import settings
from django.db import models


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


class Massage(models.Model):
    """Модель сообщения"""

    topic_massage = models.CharField(verbose_name="Тема", max_length=300)
    body_massage = models.TextField(verbose_name="Сообщение")
    created_at = models.DateTimeField(
        verbose_name="Дата создания", default=datetime.now
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        verbose_name="Владелец сообщения",
        blank=True,
        null=True,
    )

    def __str__(self):
        return f"{self.topic_massage}"

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"


class MailingSettings(models.Model):
    """Настройки рассылки"""
    class Periodicity(models.TextChoices):
        DAY = "Раз в день"
        WEEK = "Раз в неделю"
        MONTH = "Раз в месяц"
        DAY_EXCEPT_WEEKENDS = "По будням"

    class Status(models.TextChoices):
        CREATE = "Рассылка создана"
        ACTIVE = "Рассылка активна"
        COMPLETED = "Рассылка завершена"

    start_time = models.DateField(
        verbose_name="Дата и время начала отправки",
    )
    and_time = models.DateField(
        verbose_name="Дата и время окончания отправки",
    )
    periodicity = models.CharField(
        choices=Periodicity.choices,
        max_length=21,
        verbose_name="Периодичность отправки рассылки",
    )
    status = models.CharField(
        choices=Status.choices,
        max_length=20,
        verbose_name="Статус рассылки",
        default=Status.CREATE,
    )
    message = models.ForeignKey(
        "Massage", on_delete=models.CASCADE, verbose_name="Сообщение к отправке"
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

    def __str__(self):
        return f"Рассылка {self.message} - {self.status}"

    class Meta:
        verbose_name = "Рассылка"
        verbose_name_plural = "Рассылки"
        permissions = [("can_disable_mailing", "Может отключить рассылку")]


class MailingReport(models.Model):
    """Отчет о рассылках"""
    class Status(models.TextChoices):
        SUCCESS = "Успешно"
        FAIL = "Не успешно"

    last_attempt_time = models.DateTimeField(
        verbose_name="Дата и время последней попытки"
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
        return f"{self.mailing} - {self.last_attempt_time}"

    class Meta:
        verbose_name = "Отчет"
        verbose_name_plural = "Отчеты"
