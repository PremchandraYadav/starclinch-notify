from django.conf import settings
from django.db import models


class Trigger(models.Model):
    """
    One row in the admin table.
    slug is what the website code fires, e.g. 'login' / 'logout'.
    """

    slug = models.SlugField(unique=True, max_length=64)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Channel(models.TextChoices):
    WHATSAPP = "whatsapp", "WhatsApp"
    EMAIL = "email", "Email"
    WEBPUSH = "webpush", "Web Push"


class ChannelTemplate(models.Model):
    """
    One cell in the admin table — template for a trigger on one channel.
    """

    trigger = models.ForeignKey(
        Trigger,
        on_delete=models.CASCADE,
        related_name="templates",
    )
    channel = models.CharField(max_length=20, choices=Channel.choices)
    # web push + email subject-ish
    title = models.CharField(max_length=255, blank=True)
    # email subject (kept separate so webpush title doesn't collide)
    subject = models.CharField(max_length=255, blank=True)
    body = models.TextField(
        blank=True,
        help_text="Supports {{username}}, {{email}}, {{first_name}}, {{phone}}",
    )
    # Meta WhatsApp named template (sandbox may just use text messages)
    provider_template_name = models.CharField(max_length=120, blank=True)
    provider_status = models.CharField(
        max_length=32,
        default="draft",
        help_text="draft | pending | approved — mostly for WhatsApp sync UX",
    )
    is_enabled = models.BooleanField(default=False)
    # optional mapping if we ever rename vars, e.g. {"name": "first_name"}
    variable_map = models.JSONField(default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("trigger", "channel")
        ordering = ["trigger_id", "channel"]

    def __str__(self):
        return f"{self.trigger.slug} / {self.channel}"


class NotificationLog(models.Model):
    STATUS_QUEUED = "queued"
    STATUS_SENT = "sent"
    STATUS_FAILED = "failed"
    STATUS_SKIPPED = "skipped"
    STATUS_DRY_RUN = "dry_run"

    STATUS_CHOICES = [
        (STATUS_QUEUED, "Queued"),
        (STATUS_SENT, "Sent"),
        (STATUS_FAILED, "Failed"),
        (STATUS_SKIPPED, "Skipped"),
        (STATUS_DRY_RUN, "Dry run"),
    ]

    trigger = models.ForeignKey(
        Trigger,
        on_delete=models.SET_NULL,
        null=True,
        related_name="logs",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notification_logs",
    )
    channel = models.CharField(max_length=20, choices=Channel.choices)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    recipient = models.CharField(max_length=255, blank=True)
    payload = models.JSONField(default=dict, blank=True)
    response = models.JSONField(default=dict, blank=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.channel} {self.status} @ {self.created_at:%Y-%m-%d %H:%M}"
