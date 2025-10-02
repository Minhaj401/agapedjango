from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
import os


class Command(BaseCommand):
    help = 'Set password for a user specified by DJANGO_SUPERUSER_USERNAME and DJANGO_SUPERUSER_PASSWORD. Creates the user if it does not exist.'

    def handle(self, *args, **options):
        username = os.getenv('DJANGO_SUPERUSER_USERNAME')
        password = os.getenv('DJANGO_SUPERUSER_PASSWORD')
        email = os.getenv('DJANGO_SUPERUSER_EMAIL', '')

        if not (username and password):
            self.stdout.write(self.style.ERROR('Set DJANGO_SUPERUSER_USERNAME and DJANGO_SUPERUSER_PASSWORD environment variables.'))
            return

        User = get_user_model()
        user, created = User.objects.get_or_create(username=username, defaults={'email': email, 'is_staff': True, 'is_superuser': True})
        user.set_password(password)
        user.is_active = True
        user.save()

        if created:
            self.stdout.write(self.style.SUCCESS(f'Created user {username} and set password.'))
        else:
            self.stdout.write(self.style.SUCCESS(f'Updated password for user {username}.'))
