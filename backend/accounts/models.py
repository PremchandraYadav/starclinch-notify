from django.conf import settings
from django.db import models
from django.utils import timezone


class Profile(models.Model):
    """Extra bits we need for inactivity triggers + push targeting."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        help_text="E.164 preferred, e.g. +9198xxxxxxxx — WhatsApp sandbox needs this",
    )
    last_seen_at = models.DateTimeField(default=timezone.now)
    # OneSignal player / subscription id from the browser SDK
    onesignal_player_id = models.CharField(max_length=120, blank=True)
    # Avoid spamming the same inactivity nudge every cron tick
    last_inactive_1d_sent_at = models.DateTimeField(null=True, blank=True)
    last_inactive_1w_sent_at = models.DateTimeField(null=True, blank=True)

    def touch(self):
        self.last_seen_at = timezone.now()
        self.save(update_fields=["last_seen_at"])

    def __str__(self):
        return f"profile:{self.user.username}"
