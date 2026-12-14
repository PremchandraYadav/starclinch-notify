import logging
from typing import Any, Dict, List, Optional

from django.contrib.auth import get_user_model

from notifications.models import Channel, ChannelTemplate, NotificationLog, Trigger
from notifications.services.email_client import send_email
from notifications.services.templates import build_context, render
from notifications.services.webpush import send_webpush
from notifications.services.whatsapp import send_whatsapp_text

logger = logging.getLogger("notifications")
User = get_user_model()


def fire_trigger(
    slug: str,
    user,
    extra_context: Optional[Dict[str, Any]] = None,
    channels: Optional[List[str]] = None,
) -> List[NotificationLog]:
    """
    Main entry point used by auth views / cron.
    Respects per-channel is_enabled toggles.
    """
    try:
        trigger = Trigger.objects.prefetch_related("templates").get(
            slug=slug, is_active=True
        )
    except Trigger.DoesNotExist:
        logger.warning("Unknown or inactive trigger: %s", slug)
        return []

    ctx = build_context(user, extra_context)
    logs: List[NotificationLog] = []

    qs = trigger.templates.all()
    if channels:
        qs = qs.filter(channel__in=channels)

    for tmpl in qs:
        if not tmpl.is_enabled:
            logs.append(
                _log(
                    trigger,
                    user,
                    tmpl.channel,
                    NotificationLog.STATUS_SKIPPED,
                    recipient="",
                    payload={"reason": "channel disabled"},
                )
            )
            continue

        if tmpl.channel == Channel.WHATSAPP:
            logs.append(_send_whatsapp(trigger, user, tmpl, ctx))
        elif tmpl.channel == Channel.EMAIL:
            logs.append(_send_email(trigger, user, tmpl, ctx))
        elif tmpl.channel == Channel.WEBPUSH:
            logs.append(_send_push(trigger, user, tmpl, ctx))

    return logs


def test_send(template: ChannelTemplate, user, override_recipient: str = "") -> NotificationLog:
    """Admin 'Test send' button — ignores is_enabled so you can verify drafts."""
    ctx = build_context(user)
    if template.channel == Channel.WHATSAPP:
        return _send_whatsapp(
            template.trigger, user, template, ctx, override_to=override_recipient, force=True
        )
    if template.channel == Channel.EMAIL:
        return _send_email(
            template.trigger, user, template, ctx, override_to=override_recipient, force=True
        )
    return _send_push(
        template.trigger, user, template, ctx, override_player=override_recipient, force=True
    )


def _send_whatsapp(trigger, user, tmpl, ctx, override_to="", force=False):
    profile = getattr(user, "profile", None)
    to = override_to or (profile.phone if profile else "")
    body = render(tmpl.body, ctx, tmpl.variable_map or None)
    if not to:
        # test sends should surface the miss loudly; auto-fires just skip
        status = (
            NotificationLog.STATUS_FAILED if force else NotificationLog.STATUS_SKIPPED
        )
        return _log(
            trigger,
            user,
            Channel.WHATSAPP,
            status,
            recipient="",
            error="No phone number on user profile",
            payload={"body": body},
        )
    ok, resp = send_whatsapp_text(to, body)
    status = (
        NotificationLog.STATUS_DRY_RUN
        if resp.get("dry_run")
        else (NotificationLog.STATUS_SENT if ok else NotificationLog.STATUS_FAILED)
    )
    return _log(
        trigger,
        user,
        Channel.WHATSAPP,
        status,
        recipient=to,
        payload={"body": body},
        response=resp,
        error="" if ok else str(resp),
    )


def _send_email(trigger, user, tmpl, ctx, override_to="", force=False):
    to = override_to or (user.email or "")
    subject = render(tmpl.subject or tmpl.title, ctx, tmpl.variable_map or None)
    body = render(tmpl.body, ctx, tmpl.variable_map or None)
    if not to:
        status = (
            NotificationLog.STATUS_FAILED if force else NotificationLog.STATUS_SKIPPED
        )
        return _log(
            trigger,
            user,
            Channel.EMAIL,
            status,
            recipient="",
            error="User has no email",
            payload={"subject": subject, "body": body},
        )
    ok, resp = send_email(to, subject, body)
    status = (
        NotificationLog.STATUS_DRY_RUN
        if resp.get("dry_run")
        else (NotificationLog.STATUS_SENT if ok else NotificationLog.STATUS_FAILED)
    )
    return _log(
        trigger,
        user,
        Channel.EMAIL,
        status,
        recipient=to,
        payload={"subject": subject, "body": body},
        response=resp,
        error="" if ok else str(resp),
    )


def _send_push(trigger, user, tmpl, ctx, override_player="", force=False):
    profile = getattr(user, "profile", None)
    player = override_player or (profile.onesignal_player_id if profile else "")
    title = render(tmpl.title or "Notification", ctx, tmpl.variable_map or None)
    body = render(tmpl.body, ctx, tmpl.variable_map or None)
    if not player:
        status = (
            NotificationLog.STATUS_FAILED if force else NotificationLog.STATUS_SKIPPED
        )
        return _log(
            trigger,
            user,
            Channel.WEBPUSH,
            status,
            recipient="",
            error="No OneSignal player id — subscribe to web push in the browser first",
            payload={"title": title, "body": body},
        )
    ok, resp = send_webpush(player, title, body)
    status = (
        NotificationLog.STATUS_DRY_RUN
        if resp.get("dry_run")
        else (NotificationLog.STATUS_SENT if ok else NotificationLog.STATUS_FAILED)
    )
    return _log(
        trigger,
        user,
        Channel.WEBPUSH,
        status,
        recipient=player,
        payload={"title": title, "body": body},
        response=resp,
        error="" if ok else str(resp),
    )


def _log(trigger, user, channel, status, recipient="", payload=None, response=None, error=""):
    return NotificationLog.objects.create(
        trigger=trigger,
        user=user if getattr(user, "pk", None) else None,
        channel=channel,
        status=status,
        recipient=recipient or "",
        payload=payload or {},
        response=response or {},
        error=error or "",
    )
