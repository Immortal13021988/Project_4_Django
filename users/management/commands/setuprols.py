from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q


class Command(BaseCommand):
    def handle(self, *args, **options):
        user = get_user_model()
        user = user.objects.create(
            email="admin@mail.ru",
            first_name="Admin",
            last_name="Admin"
        )

        user.set_password("admin")

        user.is_staff = True
        user.is_superuser = True

        user.save()

        self.stdout.write(self.style.SUCCESS(f"Successfully created admin user with Email: {user.email}!"))


GROUP_NAME = "Менеджеры"

PERMISSIONS = {
    "mailingservice": [
        "view_client",
        "view_mailingsettings",
        "view_massage",
        "can_disable_mailing",
    ],
    "users": [
        "view_user",
        "can_block_user",
    ],
}


class Command2(BaseCommand):
    help = "Создаёт группу «Менеджеры», выдаёт ей права и при необходимости добавляет пользователя"

    def add_arguments(self, parser):
        parser.add_argument(
            "--email",
            type=str,
            help="Email пользователя, которого нужно сразу добавить в группу Менеджеры",
        )

    def handle(self, *args, **options):
        group, created = Group.objects.get_or_create(name=GROUP_NAME)
        if created:
            self.stdout.write(self.style.SUCCESS(f"Группа «{GROUP_NAME}» создана."))
        else:
            self.stdout.write(f"Группа «{GROUP_NAME}» уже существует.")

        query = Q()
        for app_label, codenames in PERMISSIONS.items():
            for codename in codenames:
                query |= Q(content_type__app_label=app_label, codename=codename)

        permissions = list(Permission.objects.filter(query))
        found = {
            (perm.content_type.app_label, perm.codename)
            for perm in permissions
        }

        missing = []
        for app_label, codenames in PERMISSIONS.items():
            for codename in codenames:
                if (app_label, codename) not in found:
                    missing.append(f"{app_label}.{codename}")

        group.permissions.add(*permissions)

        self.stdout.write(
            self.style.SUCCESS(
                f"Группе «{GROUP_NAME}» назначено прав: {len(permissions)}"
            )
        )

        if missing:
            self.stdout.write(
                self.style.WARNING(
                    "Не найдены права (проверь Meta.permissions и миграции): "
                    + ", ".join(missing)
                )
            )

        email = options.get("email")
        if email:
            user = get_user_model()
            try:
                user = user.objects.get(email=email)
            except user.DoesNotExist as exc:
                raise CommandError(
                    f"Пользователь с email {email} не найден. "
                    "Сначала зарегистрируй его или создай через createsuperuser."
                ) from exc

            user.groups.add(group)
            self.stdout.write(
                self.style.SUCCESS(
                    f"Пользователь {email} добавлен в группу «{GROUP_NAME}»."
                )
            )
