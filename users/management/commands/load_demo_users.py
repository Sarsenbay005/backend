from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Создает демо-пользователей для защиты проекта'

    def handle(self, *args, **options):
        User = get_user_model()
        users = [
            ('student', 'student12345', 'student@example.com'),
            ('manager', 'manager12345', 'manager@example.com'),
        ]

        for username, password, email in users:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={'email': email},
            )
            if created:
                user.set_password(password)
                user.save(update_fields=['password'])
                self.stdout.write(self.style.SUCCESS(f'Создан пользователь: {username} / {password}'))
            else:
                self.stdout.write(self.style.WARNING(f'Пользователь уже существует: {username}'))

        self.stdout.write(self.style.SUCCESS('Готово. Используйте данные для быстрого входа на защите.'))
