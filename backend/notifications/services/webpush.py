import logging
from typing import Any, Dict, Tuple

import requests
from django.conf import settings

logger = logging.getLogger("notifications")


def send_webpush(
    player_id: str,
    title: str,
    body: str,
) -> Tuple[bool, Dict[str, Any]]:
    """Fire a OneSignal web push to a single subscription / player id."""
    app_id = settings.ONESIGNAL_APP_ID
    api_key = settings.ONESIGNAL_REST_API_KEY

    payload = {
        "app_id": app_id,
        "include_player_ids": [player_id],
        "headings": {"en": title or "Notification"},
        "contents": {"en": body or ""},
        # web only — assignment says skip iOS/Android
        "isAnyWeb": True,
        "isIos": False,
        "isAndroid": False,
    }

    if settings.NOTIFICATION_DRY_RUN or not app_id or not api_key:
        logger.info(
            "[webpush dry-run] player=%s title=%s", player_id[:12] if player_id else "", title
        )
        return True, {"dry_run": True, "payload": payload}

    if not player_id:
        return False, {"error": "missing onesignal player id"}

    try:
        resp = requests.post(
            "https://onesignal.com/api/v1/notifications",
            json=payload,
            headers={
                "Authorization": f"Basic {api_key}",
                "Content-Type": "application/json",
            },
            timeout=20,
        )
        try:
            data = resp.json()
        except ValueError:
            data = {"raw": resp.text}
        if resp.status_code >= 400:
            logger.warning("OneSignal error %s: %s", resp.status_code, data)
            return False, data
        return True, data
    except requests.RequestException as exc:
        logger.exception("OneSignal request failed")
        return False, {"error": str(exc)}
