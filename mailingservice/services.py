import smtplib

from django.conf import settings
from django.core.cache import cache
from django.core.mail import send_mail
from django.utils import timezone

from config.settings import CACHE_ENABLED
from .models import MailingReport, MailingSettings, Client, Message
from .utils import is_manager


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
       со статусом и ответом сервера.

    Возвращает количество успешно доставленных писем.
    """
    now = timezone.now()
    if now < mailing.start_time:
        raise ValueError("Отправка запрещена: рассылка ещё не началась.")
    if now > mailing.end_time:
        raise ValueError("Отправка запрещена: срок рассылки истёк.")

    # Актуализируем статус перед отправкой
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


def get_model_list_from_cache(model, user):
    """Общий список объектов модели из кеша с учётом прав: свои — или все для менеджера.
    Кэшируются id объектов, возвращается queryset."""
    if not CACHE_ENABLED:
        return model.objects.all() if is_manager(user) else model.objects.filter(owner=user)

    if is_manager(user):
        key = f"{model.__name__.lower()}_list_all"
        queryset = model.objects.all()
    else:
        key = f"{model.__name__.lower()}_list_{user.pk}"
        queryset = model.objects.filter(owner=user)

    ids = cache.get(key)
    if ids is None:
        ids = list(queryset.values_list("pk", flat=True))
        cache.set(key, ids, 60)
    return model.objects.filter(pk__in=ids)


def get_client_list_from_cache(user):
    return get_model_list_from_cache(Client, user)


def get_message_list_from_cache(user):
    return get_model_list_from_cache(Message, user)


def get_mailingsettings_list_from_cache(user):
    return get_model_list_from_cache(MailingSettings, user)
