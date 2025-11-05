from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
import os

User = get_user_model()

class Command(BaseCommand):
    help = 'Creates an initial superuser'

    def handle(self, *args, **kwargs):
        username = 'admin'  # Fixed username
        email = 'admin@example.com'  # Fixed email
        password = 'Admin@123'  # Fixed secure password

        if not User.objects.filter(username=username).exists():
            User.objects.create_superuser(username=username, email=email, password=password)
            self.stdout.write(self.style.SUCCESS(f'Superuser {username} created successfully'))