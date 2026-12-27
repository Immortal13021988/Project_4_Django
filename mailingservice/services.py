import smtplib

from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from .models import MailingReport, MailingSettings


def _send_one(client, mailing):
    """Отправка одного письма. Возвращает None при успехе или текст ошибки."""
    try:
        send_mail(
            subject=mailing.message.topic_message,
            message=mailing.message.body_message,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[client.email],
            fail_silently=False,
        )
        return None
    except (smtplib.SMTPException, ConnectionError) as exc:
        return str(exc)


def send_mailing(mailing):
    """
    Отправка рассылки.

    1. Проверяет, что текущее время между start_time и end_time,
       иначе выбрасывает ValueError с текстом ошибки.
    2. Берёт всех получателей рассылки.
    3. Для каждого отправляет письмо и создаёт запись попытки
       со статусом и ответом сервера (пункт 5 ТЗ).

    Возвращает количество успешно доставленных писем.
    """
    now = timezone.now()
    if now < mailing.start_time:
        raise ValueError("Отправка запрещена: рассылка ещё не началась.")
    if now > mailing.end_time:
        raise ValueError("Отправка запрещена: срок рассылки истёк.")

    # Актуализируем статус перед отправкой (пункт 3 ТЗ)
    mailing.update_status()

    sent = 0
    for client in mailing.clients.all():
        error = _send_one(client, mailing)

        if error is None:
            status = MailingReport.Status.SUCCESS
            response = "Письмо доставлено"
            sent += 1
        else:
            status = MailingReport.Status.FAIL
            response = error

        MailingReport.objects.create(
            mailing=mailing,
            owner=mailing.owner,
            status=status,
            response=response,
        )

    return sent