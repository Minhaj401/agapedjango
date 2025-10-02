from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
import os


class Command(BaseCommand):
    help = 'Create an initial superuser using DJANGO_SUPERUSER_USERNAME/EMAIL/PASSWORD env vars if none exists.'

    def handle(self, *args, **options):
        User = get_user_model()

        # If a superuser already exists, do nothing
        if User.objects.filter(is_superuser=True).exists():
            self.stdout.write(self.style.NOTICE('Superuser already exists; skipping creation.'))
            return

        username = os.getenv('DJANGO_SUPERUSER_USERNAME')
        email = os.getenv('DJANGO_SUPERUSER_EMAIL')
        password = os.getenv('DJANGO_SUPERUSER_PASSWORD')

        if not (username and email and password):
            self.stdout.write(self.style.ERROR('Environment variables DJANGO_SUPERUSER_USERNAME, DJANGO_SUPERUSER_EMAIL, and DJANGO_SUPERUSER_PASSWORD must be set to create a superuser.'))
            return

        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(self.style.SUCCESS(f'Created superuser {username}'))
