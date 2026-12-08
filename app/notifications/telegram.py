"""Optional Telegram notifications through the official Bot API.

Credentials come only from the environment (``TELEGRAM_BOT_TOKEN`` and
``TELEGRAM_CHAT_ID``). Sent keys are remembered in the runtime data directory
so the same vacancy or digest is never notified twice.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

import httpx

from app.config import get_settings

API = "https://api.telegram.org"
MAX_REMEMBERED = 300
log = logging.getLogger(__name__)


def credentials() -> tuple[str, str]:
    return (
        os.environ.get("TELEGRAM_BOT_TOKEN", "").strip(),
        os.environ.get("TELEGRAM_CHAT_ID", "").strip(),
    )


def is_configured() -> bool:
    token, chat = credentials()
    return bool(token and chat)


def state_path() -> Path:
    return get_settings().data_dir / "telegram_state.json"


def _load_state() -> dict[str, Any]:
    path = state_path()
    if not path.exists():
        return {"sent": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"sent": []}
    if not isinstance(data.get("sent"), list):
        data["sent"] = []
    return data


def already_sent(key: str) -> bool:
    return bool(key) and key in _load_state()["sent"]


def _remember(key: str) -> None:
    if not key:
        return
    path = state_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    data = _load_state()
    sent = [item for item in data["sent"] if item != key]
    sent.append(key)
    path.write_text(json.dumps({"sent": sent[-MAX_REMEMBERED:]}, indent=2), encoding="utf-8")


def send_message(
    text: str,
    *,
    key: str = "",
    timeout: float = 20.0,
) -> bool:
    """Send a Telegram message. Returns False when unconfigured or deduplicated."""
    token, chat = credentials()
    if not token or not chat:
        log.info("Telegram is not configured; skipping notification")
        return False
    if key and already_sent(key):
        log.info("Telegram notification %s already sent; skipping", key)
        return False
    try:
        response = httpx.post(
            f"{API}/bot{token}/sendMessage",
            json={
                "chat_id": chat,
                "text": (text or "")[:4000],
                "disable_web_page_preview": True,
            },
            timeout=timeout,
        )
    except httpx.HTTPError as exc:
        log.warning("Telegram request failed: %s", type(exc).__name__)
        return False
    if response.status_code >= 400:
        log.warning("Telegram rejected the message (HTTP %s)", response.status_code)
        return False
    _remember(key)
    return True


def notify_digest(text: str, day: str) -> bool:
    """The daily digest is sent at most once per day."""
    return send_message(text, key=f"digest:{day}")


def notify_new_job(title: str, company: str, location: str, url: str, score: float) -> bool:
    """Immediate alert for a strong new match, deduplicated by vacancy URL."""
    import hashlib

    key = "job:" + hashlib.sha256((url or f"{company}|{title}").encode()).hexdigest()[:16]
    text = (
        f"New strong match ({score:.0f}/100)\n"
        f"{title} - {company}\n"
        f"{location or 'Location not disclosed'}\n{url}"
    )
    return send_message(text, key=key)
