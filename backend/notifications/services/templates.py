import re
from typing import Any, Dict, Optional


_VAR = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")


def build_context(user, extra: Optional[Dict[str, Any]] = None) -> Dict[str, str]:
    """Flatten user + profile into template vars."""
    profile = getattr(user, "profile", None)
    ctx = {
        "username": getattr(user, "username", "") or "",
        "email": getattr(user, "email", "") or "",
        "first_name": getattr(user, "first_name", "") or "",
        "last_name": getattr(user, "last_name", "") or "",
        "phone": getattr(profile, "phone", "") if profile else "",
    }
    if extra:
        for k, v in extra.items():
            ctx[str(k)] = "" if v is None else str(v)
    return ctx


def render(
    text: str,
    context: Dict[str, str],
    variable_map: Optional[Dict[str, str]] = None,
) -> str:
    if not text:
        return ""

    resolved = dict(context)
    if variable_map:
        for alias, real_key in variable_map.items():
            if real_key in context:
                resolved[alias] = context[real_key]

    def _sub(match):
        key = match.group(1)
        return resolved.get(key, match.group(0))

    return _VAR.sub(_sub, text)
