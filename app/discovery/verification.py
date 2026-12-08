"""Listing verification: is this job real, live and still open?

Two levels:
  * feed verification — the listing appeared in a feed fetched *now*;
  * deep verification — fetch the public job page, check HTTP status,
    schema.org validThrough and common "closed" phrases.

Nothing here bypasses a login wall, CAPTCHA or anti-bot protection.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.discovery.base import HttpClient
from app.discovery.jsonld import find_job_postings
from app.domain.text import clean_text

log = logging.getLogger(__name__)

EXPIRED_MARKERS = [
    "no longer accepting applications",
    "no longer accepting application",
    "this job is no longer available",
    "job has expired",
    "job expired",
    "position has been filled",
    "this position has been filled",
    "applications are closed",
    "applications closed",
    "vacancy is closed",
    "vacancy closed",
    "role is closed",
    "this posting has closed",
    "job posting is closed",
    "we are no longer accepting",
]

BLOCKED_MARKERS = [
    "access denied",
    "verify you are human",
    "captcha",
    "enable javascript and cookies",
    "just a moment...",
    "attention required",
]


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def verify_url(url: str, http: HttpClient) -> dict[str, object]:
    """Deep-check a public job URL."""
    response = http.get(url)
    if response is None:
        return {
            "status": "unverified",
            "note": "Page could not be fetched (network error, robots.txt or timeout).",
            "http_status": None,
            "final_url": "",
        }

    status_code = response.status_code
    if status_code in (404, 410):
        return {"status": "expired", "note": f"Job page returned HTTP {status_code}.", "http_status": status_code}

    if status_code in (401, 403, 429):
        return {
            "status": "unverified",
            "note": f"HTTP {status_code}: site blocks automated access. Human check required.",
            "http_status": status_code,
            "final_url": str(response.url),
        }
    if status_code >= 500:
        return {
            "status": "unverified",
            "note": f"HTTP {status_code}: employer site error. Retry later.",
            "http_status": status_code,
            "final_url": str(response.url),
        }

    html = response.text[: http.max_bytes]
    lowered = clean_text(html).lower()

    postings = find_job_postings(html)
    if postings:
        posting = postings[0]
        valid_through = posting.get("validThrough")
        if valid_through:
            from app.domain.text import parse_datetime

            deadline = parse_datetime(valid_through)
            if deadline and deadline < _now():
                return {
                    "status": "expired",
                    "note": f"schema.org validThrough passed ({deadline:%d %b %Y}).",
                    "http_status": status_code,
                    "final_url": str(response.url),
                }

    expired_hits = [marker for marker in EXPIRED_MARKERS if marker in lowered]
    if expired_hits:
        return {
            "status": "expired",
            "note": f"Page says: '{expired_hits[0]}'.",
            "http_status": status_code,
            "final_url": str(response.url),
        }

    blocked_hits = [marker for marker in BLOCKED_MARKERS if marker in lowered]
    if blocked_hits:
        return {
            "status": "unverified",
            "note": f"Anti-bot page detected ('{blocked_hits[0]}'); human check required.",
            "http_status": status_code,
            "final_url": str(response.url),
        }

    if len(lowered) < 200:
        return {
            "status": "unverified",
            "note": "Page body too small to verify; human check required.",
            "http_status": status_code,
            "final_url": str(response.url),
        }

    return {
        "status": "verified",
        "note": f"HTTP {status_code}, live page without closure markers.",
        "http_status": status_code,
            "final_url": str(response.url),
    }


def verify_deadline(deadline: datetime | None) -> tuple[str, str] | None:
    if deadline and deadline < _now():
        return ("expired", f"Application deadline passed ({deadline:%d %b %Y}).")
    return None
