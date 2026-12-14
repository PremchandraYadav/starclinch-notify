from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import Profile
from notifications.services.dispatcher import fire_trigger


class Command(BaseCommand):
    help = "Fire inactive_1d / inactive_1w triggers for quiet users (run via cron on Render)"

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry",
            action="store_true",
            help="Print who would be notified without sending",
        )

    def handle(self, *args, **options):
        now = timezone.now()
        day_ago = now - timedelta(days=1)
        week_ago = now - timedelta(days=7)

        # 1 day inactive — only if we haven't already nudged in the last day
        day_qs = Profile.objects.filter(last_seen_at__lte=day_ago).exclude(
            last_inactive_1d_sent_at__gte=day_ago
        )
        week_qs = Profile.objects.filter(last_seen_at__lte=week_ago).exclude(
            last_inactive_1w_sent_at__gte=week_ago
        )

        self.stdout.write(f"inactive_1d candidates: {day_qs.count()}")
        self.stdout.write(f"inactive_1w candidates: {week_qs.count()}")

        if options["dry"]:
            return

        for profile in day_qs.select_related("user"):
            fire_trigger("inactive_1d", profile.user)
            profile.last_inactive_1d_sent_at = now
            profile.save(update_fields=["last_inactive_1d_sent_at"])

        for profile in week_qs.select_related("user"):
            fire_trigger("inactive_1w", profile.user)
            profile.last_inactive_1w_sent_at = now
            profile.save(update_fields=["last_inactive_1w_sent_at"])

        self.stdout.write(self.style.SUCCESS("Done."))
