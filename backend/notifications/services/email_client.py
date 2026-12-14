import logging
from typing import Any, Dict, Tuple

import requests
from django.conf import settings

logger = logging.getLogger("notifications")


def send_email(to_email: str, subject: str, body: str) -> Tuple[bool, Dict[str, Any]]:
    provider = settings.EMAIL_PROVIDER
    if provider == "postmark":
        return _send_postmark(to_email, subject, body)
    # default: resend
    return _send_resend(to_email, subject, body)


def _send_resend(to_email: str, subject: str, body: str) -> Tuple[bool, Dict[str, Any]]:
    api_key = settings.RESEND_API_KEY
    payload = {
        "from": settings.EMAIL_FROM,
        "to": [to_email],
        "subject": subject or "(no subject)",
        "text": body,
    }

    if settings.NOTIFICATION_DRY_RUN or not api_key:
        logger.info("[email/resend dry-run] to=%s subject=%s", to_email, subject)
        return True, {"dry_run": True, "provider": "resend", "payload": payload}

    try:
        resp = requests.post(
            "https://api.resend.com/emails",
            json=payload,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            timeout=20,
        )
        data = _safe_json(resp)
        if resp.status_code >= 400:
            logger.warning("Resend error %s: %s", resp.status_code, data)
            return False, data
        return True, data
    except requests.RequestException as exc:
        logger.exception("Resend request failed")
        return False, {"error": str(exc)}


def _send_postmark(to_email: str, subject: str, body: str) -> Tuple[bool, Dict[str, Any]]:
    token = settings.POSTMARKAPP_TOKEN
    payload = {
        "From": settings.EMAIL_FROM,
        "To": to_email,
        "Subject": subject or "(no subject)",
        "TextBody": body,
        "MessageStream": "outbound",
    }

    if settings.NOTIFICATION_DRY_RUN or not token:
        logger.info("[email/postmark dry-run] to=%s subject=%s", to_email, subject)
        return True, {"dry_run": True, "provider": "postmark", "payload": payload}

    try:
        resp = requests.post(
            "https://api.postmarkapp.com/email",
            json=payload,
            headers={
                "Accept": "application/json",
                "Content-Type": "application/json",
                "X-Postmark-Server-Token": token,
            },
            timeout=20,
        )
        data = _safe_json(resp)
        if resp.status_code >= 400:
            logger.warning("Postmark error %s: %s", resp.status_code, data)
            return False, data
        return True, data
    except requests.RequestException as exc:
        logger.exception("Postmark request failed")
        return False, {"error": str(exc)}


def _safe_json(resp) -> Dict[str, Any]:
    try:
        return resp.json()
    except ValueError:
        return {"raw": resp.text}
