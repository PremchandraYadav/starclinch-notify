from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import BaseCommand

from accounts.models import Profile

User = get_user_model()


class Command(BaseCommand):
    help = "Create demo admin + regular user and seed notification triggers"

    def handle(self, *args, **options):
        call_command("seed_triggers")

        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@starclinch.local",
                "first_name": "Asha",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin.set_password("admin1234")
            admin.save()
            self.stdout.write("Created admin / admin1234")
        else:
            self.stdout.write("Admin already exists")

        Profile.objects.update_or_create(
            user=admin,
            defaults={"phone": "+919999000001"},
        )

        demo, created = User.objects.get_or_create(
            username="demo",
            defaults={
                "email": "demo@starclinch.local",
                "first_name": "Ravi",
                "is_staff": False,
            },
        )
        if created:
            demo.set_password("demo1234")
            demo.save()
            self.stdout.write("Created demo / demo1234")
        else:
            self.stdout.write("Demo user already exists")

        Profile.objects.update_or_create(
            user=demo,
            defaults={"phone": "+919999000002"},
        )

        self.stdout.write(self.style.SUCCESS("Bootstrap complete."))
