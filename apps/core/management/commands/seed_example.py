from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.accounts.models import User
from apps.core.models import SourceApplication

ADMIN_EMAIL = "admin@hayqc.local"
ADMIN_PASSWORD = "admin123"


class Command(BaseCommand):
    help = (
        "Seed example data for local development: an admin login and one example application. "
        "Idempotent. Refuses to run unless DEBUG is on, because the admin password is published "
        "in this file."
    )

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_example is for development only; it needs DEBUG=True.")

        admin, _ = User.objects.get_or_create(email=ADMIN_EMAIL, defaults={"is_staff": True, "is_superuser": True})
        admin.set_password(ADMIN_PASSWORD)
        admin.save()

        SourceApplication.objects.get_or_create(slug="acme", defaults={"name": "Acme"})

        self.stdout.write(self.style.SUCCESS("Example data ready."))
        self.stdout.write(f"  sign in at http://localhost:8000/  ({ADMIN_EMAIL} / {ADMIN_PASSWORD})")
