import logging
from typing import Any, Dict, Tuple

import requests
from django.conf import settings

logger = logging.getLogger("notifications")


def send_whatsapp_text(to_phone: str, body: str) -> Tuple[bool, Dict[str, Any]]:
    """
    Send a plain text message via WhatsApp Cloud API (sandbox).
    For production you'd use approved named templates; sandbox allows text to
    numbers that opted into the test list.
    """
    token = settings.WHATSAPP_ACCESS_TOKEN
    phone_id = settings.WHATSAPP_PHONE_NUMBER_ID
    payload = {
        "messaging_product": "whatsapp",
        "to": to_phone.lstrip("+").replace(" ", ""),
        "type": "text",
        "text": {"preview_url": False, "body": body},
    }

    if settings.NOTIFICATION_DRY_RUN or not token or not phone_id:
        logger.info("[whatsapp dry-run] to=%s body=%s", to_phone, body[:80])
        return True, {"dry_run": True, "payload": payload}

    url = (
        f"https://graph.facebook.com/{settings.WHATSAPP_API_VERSION}/"
        f"{phone_id}/messages"
    )
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=20)
        data = {}
        try:
            data = resp.json()
        except ValueError:
            data = {"raw": resp.text}
        if resp.status_code >= 400:
            logger.warning("WhatsApp API error %s: %s", resp.status_code, data)
            return False, data
        return True, data
    except requests.RequestException as exc:
        logger.exception("WhatsApp request failed")
        return False, {"error": str(exc)}
