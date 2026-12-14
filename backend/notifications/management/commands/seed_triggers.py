from django.core.management.base import BaseCommand

from notifications.models import Channel, ChannelTemplate, Trigger

# Default copy for the demo — interviewer can edit from the admin UI.
DEFAULTS = [
    {
        "slug": "login",
        "name": "Login",
        "description": "Fires when a user signs in on the website.",
        "templates": {
            Channel.WHATSAPP: {
                "body": "Hey {{first_name}}! Welcome back to Starclinch.",
                "provider_status": "approved",
                "provider_template_name": "login_whatsapp",
                "is_enabled": True,
            },
            Channel.EMAIL: {
                "subject": "You're signed in",
                "body": "Hi {{first_name}},\n\nYou just logged in as {{username}}.\n\nIf this wasn't you, reset your password.",
                "is_enabled": True,
            },
            Channel.WEBPUSH: {
                "title": "Welcome back",
                "body": "Hi {{first_name}}, you're signed in.",
                "is_enabled": True,
            },
        },
    },
    {
        "slug": "logout",
        "name": "Logout",
        "description": "Fires when a user signs out.",
        "templates": {
            Channel.WHATSAPP: {
                "body": "See you soon, {{first_name}}. You've been logged out.",
                "provider_status": "approved",
                "provider_template_name": "logout_whatsapp",
                "is_enabled": True,
            },
            Channel.EMAIL: {
                "subject": "Signed out of Starclinch",
                "body": "Hi {{first_name}},\n\nThis is a confirmation that {{username}} logged out successfully.",
                "is_enabled": True,
            },
            Channel.WEBPUSH: {
                "title": "Logged out",
                "body": "Session ended for {{username}}.",
                "is_enabled": True,
            },
        },
    },
    {
        "slug": "inactive_1d",
        "name": "Not logged in for 1 day",
        "description": "Cron picks users with last_seen older than 24 hours.",
        "templates": {
            Channel.WHATSAPP: {
                "body": "{{first_name}}, it's been a day. Come hang out again?",
                "provider_status": "approved",
                "provider_template_name": "inactive_1d_whatsapp",
                "is_enabled": False,
            },
            Channel.EMAIL: {
                "subject": "We noticed you were away",
                "body": "Hey {{first_name}},\n\nIt's been about a day since you last visited. Everything ok?",
                "is_enabled": False,
            },
            Channel.WEBPUSH: {
                "title": "Missed you today",
                "body": "Pop back in whenever you're free.",
                "is_enabled": False,
            },
        },
    },
    {
        "slug": "inactive_1w",
        "name": "Not logged in for 1 week",
        "description": "Cron picks users with last_seen older than 7 days.",
        "templates": {
            Channel.WHATSAPP: {
                "body": "We miss you, {{first_name}}! It's been a week.",
                "provider_status": "approved",
                "provider_template_name": "inactive_1w_whatsapp",
                "is_enabled": True,
            },
            Channel.EMAIL: {
                "subject": "It's been a week…",
                "body": "Hi {{first_name}},\n\nIt's been a week since you last logged in. Here's a nudge to come back.",
                "is_enabled": True,
            },
            Channel.WEBPUSH: {
                "title": "Come visit us again",
                "body": "{{first_name}}, it's been a week — we'd love to see you.",
                "is_enabled": True,
            },
        },
    },
    {
        "slug": "password_reset",
        "name": "Password reset",
        "description": "Fires when someone requests a password reset.",
        "templates": {
            Channel.WHATSAPP: {
                "body": "Password reset requested for {{username}}. If that wasn't you, ignore this.",
                "provider_status": "draft",
                "is_enabled": False,
            },
            Channel.EMAIL: {
                "subject": "Password reset request",
                "body": "Hi {{first_name}},\n\nWe got a password reset request for {{email}}.\n(Demo only — no reset link in this build.)",
                "is_enabled": False,
            },
            Channel.WEBPUSH: {
                "title": "Password reset",
                "body": "A reset was requested for your account.",
                "is_enabled": False,
            },
        },
    },
]


class Command(BaseCommand):
    help = "Seed default triggers + empty/prefilled channel templates"

    def handle(self, *args, **options):
        created_t = 0
        created_c = 0
        for item in DEFAULTS:
            trigger, was_created = Trigger.objects.update_or_create(
                slug=item["slug"],
                defaults={
                    "name": item["name"],
                    "description": item["description"],
                    "is_active": True,
                },
            )
            if was_created:
                created_t += 1
            for channel, defaults in item["templates"].items():
                _, c = ChannelTemplate.objects.update_or_create(
                    trigger=trigger,
                    channel=channel,
                    defaults=defaults,
                )
                if c:
                    created_c += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Triggers ready. new_triggers={created_t} templates_touched={ChannelTemplate.objects.count()}"
            )
        )
