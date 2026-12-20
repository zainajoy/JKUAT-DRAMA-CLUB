
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Safely create the initial Django superuser."

    def handle(self, *args, **options):
        User = get_user_model()

        # Never create another administrator if one already exists.
        if User.objects.filter(is_superuser=True).exists():
            self.stdout.write(
                self.style.SUCCESS(
                    "A superuser already exists. No changes made."
                )
            )
            return

        username = os.environ.get("DJANGO_BOOTSTRAP_ADMIN_USERNAME", "").strip()
        email = os.environ.get("DJANGO_BOOTSTRAP_ADMIN_EMAIL", "").strip()
        password = os.environ.get("DJANGO_BOOTSTRAP_ADMIN_PASSWORD", "")

        if not username or not email or not password:
            raise CommandError(
                "Administrator setup variables are missing."
            )

        if User.objects.filter(username=username).exists():
            raise CommandError(
                "That username already exists. No administrator was created."
            )

        User.objects.create_superuser(
            username=username,
            email=email,
            password=password,
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Initial administrator '{username}' created successfully."
            )
        )
