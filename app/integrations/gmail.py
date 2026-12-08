"""Optional Gmail integration: Google OAuth 2.0 (PKCE) + read-only Gmail API.

Security rules enforced here:

* The app never asks for a password, token or OTP. The user signs in on
  Google's own consent screen.
* Only ``gmail.readonly`` (plus basic identity) is requested.
* Tokens are stored in ``%LOCALAPPDATA%\\job-agent`` with owner-only
  permissions, never in Git or the database.
* Only messages matching an explicit search query are read. Nothing is
  sent, deleted or modified.
* The user reviews parsed records before anything is saved.
* Disconnecting revokes the token at Google and deletes the local copy.
"""

from __future__ import annotations

import base64
import hashlib
import html
import json
import logging
import os
import re
import secrets
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlencode

import httpx

from app.config import get_settings
from app.domain.text import clean_text, parse_datetime

log = logging.getLogger(__name__)

AUTH_ENDPOINT = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
REVOKE_ENDPOINT = "https://oauth2.googleapis.com/revoke"
GMAIL_API = "https://gmail.googleapis.com/gmail/v1/users/me"
SCOPES = [
    "openid",
    "email",
    "https://www.googleapis.com/auth/gmail.readonly",
]
DEFAULT_QUERY = (
    '(recruiter OR interview OR application OR "thank you for applying" '
    'OR offer OR rejection) newer_than:365d'
)
MAX_MESSAGES = 50
MAX_BODY_CHARS = 20_000

ATS_DOMAINS = {
    "greenhouse.io": "Greenhouse",
    "lever.co": "Lever",
    "ashbyhq.com": "Ashby",
    "smartrecruiters.com": "SmartRecruiters",
    "workable.com": "Workable",
    "myworkdayjobs.com": "Workday",
    "icims.com": "iCIMS",
    "successfactors.com": "SAP SuccessFactors",
    "oraclecloud.com": "Oracle",
    "linkedin.com": "LinkedIn",
    "indeed.com": "Indeed",
    "naukri.com": "Naukri",
}

GENERIC_SENDERS = {
    "careers", "recruiting", "recruitment", "talent", "talent acquisition",
    "hr", "jobs", "no reply", "noreply", "do not reply", "notification",
}

# state -> {"verifier": str, "created": epoch}. Single-user local app, one process.
_PENDING: dict[str, dict[str, Any]] = {}
STATE_TTL_SECONDS = 900


class GmailError(RuntimeError):
    """A user-facing Gmail/OAuth failure."""


# ---------------------------------------------------------------------------
# Configuration and token storage
# ---------------------------------------------------------------------------
def oauth_config() -> dict[str, str]:
    settings = get_settings()
    return {
        "client_id": os.environ.get("GOOGLE_CLIENT_ID", "").strip(),
        "client_secret": os.environ.get("GOOGLE_CLIENT_SECRET", "").strip(),
        "redirect_uri": os.environ.get("GOOGLE_REDIRECT_URI", "").strip()
        or f"http://127.0.0.1:{settings.port}/integrations/gmail/callback",
    }


def is_configured() -> bool:
    return bool(oauth_config()["client_id"])


def token_path() -> Path:
    return get_settings().data_dir / "google_oauth_token.json"


def load_token() -> dict[str, Any] | None:
    path = token_path()
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        log.warning("Gmail token file could not be read; treating as disconnected")
        return None


def save_token(payload: dict[str, Any]) -> Path:
    path = token_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    for target in (tmp, path):
        try:
            os.chmod(target, 0o600)
        except OSError:  # pragma: no cover - Windows ACLs are not POSIX modes
            pass
    tmp.replace(path)
    return path


def delete_token() -> bool:
    path = token_path()
    try:
        path.unlink()
        return True
    except FileNotFoundError:
        return False


def token_status() -> dict[str, Any]:
    token = load_token()
    if not token:
        return {"connected": False, "email": "", "scopes": [], "expires_at": None}
    return {
        "connected": bool(token.get("refresh_token") or token.get("access_token")),
        "email": token.get("email", ""),
        "scopes": token.get("scopes", []),
        "expires_at": token.get("expires_at"),
    }


# ---------------------------------------------------------------------------
# OAuth
# ---------------------------------------------------------------------------
def _pkce_pair() -> tuple[str, str]:
    verifier = secrets.token_urlsafe(64)
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return verifier, challenge


def new_state() -> tuple[str, str]:
    """Create and remember a state + PKCE challenge. Returns (state, challenge)."""
    now = time.time()
    for key, value in list(_PENDING.items()):
        if now - value["created"] > STATE_TTL_SECONDS:
            _PENDING.pop(key, None)
    state = secrets.token_urlsafe(24)
    verifier, challenge = _pkce_pair()
    _PENDING[state] = {"verifier": verifier, "created": now}
    return state, challenge


def consume_state(state: str) -> str | None:
    entry = _PENDING.pop(state, None)
    if not entry:
        return None
    if time.time() - entry["created"] > STATE_TTL_SECONDS:
        return None
    return entry["verifier"]


def authorization_url(state: str, challenge: str) -> str:
    cfg = oauth_config()
    if not cfg["client_id"]:
        raise GmailError(
            "Gmail is not configured: set GOOGLE_CLIENT_ID (and optionally "
            "GOOGLE_CLIENT_SECRET) in .env."
        )
    params = {
        "client_id": cfg["client_id"],
        "redirect_uri": cfg["redirect_uri"],
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "prompt": "consent",
        "include_granted_scopes": "true",
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
    }
    return f"{AUTH_ENDPOINT}?{urlencode(params)}"


def exchange_code(code: str, verifier: str) -> dict[str, Any]:
    cfg = oauth_config()
    data = {
        "code": code,
        "client_id": cfg["client_id"],
        "redirect_uri": cfg["redirect_uri"],
        "grant_type": "authorization_code",
        "code_verifier": verifier,
    }
    if cfg["client_secret"]:
        data["client_secret"] = cfg["client_secret"]
    response = httpx.post(TOKEN_ENDPOINT, data=data, timeout=20)
    if response.status_code >= 400:
        raise GmailError(f"Google token exchange failed (HTTP {response.status_code}).")
    payload = response.json()
    if "access_token" not in payload:
        raise GmailError("Google returned no access token.")
    payload["expires_at"] = time.time() + int(payload.get("expires_in") or 3600)
    payload["scopes"] = (payload.get("scope") or "").split()
    return payload


def refresh_access_token(refresh_token: str) -> dict[str, Any]:
    cfg = oauth_config()
    data = {
        "client_id": cfg["client_id"],
        "refresh_token": refresh_token,
        "grant_type": "refresh_token",
    }
    if cfg["client_secret"]:
        data["client_secret"] = cfg["client_secret"]
    response = httpx.post(TOKEN_ENDPOINT, data=data, timeout=20)
    if response.status_code >= 400:
        raise GmailError("Google refresh failed; reconnect Gmail.")
    payload = response.json()
    payload["expires_at"] = time.time() + int(payload.get("expires_in") or 3600)
    return payload


def access_token() -> str:
    token = load_token()
    if not token:
        raise GmailError("Gmail is not connected.")
    expires_at = float(token.get("expires_at") or 0)
    if token.get("access_token") and expires_at > time.time() + 60:
        return str(token["access_token"])
    if not token.get("refresh_token"):
        raise GmailError("The Gmail token expired; reconnect Gmail.")
    refreshed = refresh_access_token(str(token["refresh_token"]))
    token.update(refreshed)
    save_token(token)
    return str(token["access_token"])


def revoke() -> bool:
    token = load_token()
    if not token:
        return False
    value = token.get("refresh_token") or token.get("access_token") or ""
    revoked = False
    if value:
        try:
            response = httpx.post(
                REVOKE_ENDPOINT, params={"token": value}, timeout=15
            )
            revoked = response.status_code < 400
        except httpx.HTTPError:
            revoked = False
    delete_token()
    return revoked


# ---------------------------------------------------------------------------
# Gmail API
# ---------------------------------------------------------------------------
def _headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def account_email(token: str) -> str:
    response = httpx.get(f"{GMAIL_API}/profile", headers=_headers(token), timeout=20)
    if response.status_code >= 400:
        raise GmailError(f"Could not read the Gmail profile (HTTP {response.status_code}).")
    return str(response.json().get("emailAddress") or "")


def list_message_ids(token: str, query: str = "", limit: int = 25) -> list[str]:
    response = httpx.get(
        f"{GMAIL_API}/messages",
        params={"q": query or DEFAULT_QUERY, "maxResults": min(max(limit, 1), MAX_MESSAGES)},
        headers=_headers(token),
        timeout=30,
    )
    if response.status_code >= 400:
        raise GmailError(f"Gmail search failed (HTTP {response.status_code}).")
    return [str(item["id"]) for item in response.json().get("messages", []) if item.get("id")]


def get_message(token: str, message_id: str) -> dict[str, Any]:
    response = httpx.get(
        f"{GMAIL_API}/messages/{quote(message_id)}",
        params={"format": "full"},
        headers=_headers(token),
        timeout=30,
    )
    if response.status_code >= 400:
        raise GmailError(f"Gmail message could not be read (HTTP {response.status_code}).")
    return response.json()


def _decode(data: str) -> str:
    try:
        return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4)).decode("utf-8", "replace")
    except (ValueError, TypeError):
        return ""


def message_body(payload: dict[str, Any]) -> str:
    """Plain text first, HTML stripped as a fallback, bounded in size."""
    plain: list[str] = []
    rich: list[str] = []

    def walk(part: dict[str, Any]) -> None:
        mime = str(part.get("mimeType") or "")
        data = (part.get("body") or {}).get("data") or ""
        if data:
            text = _decode(str(data))
            if mime == "text/plain":
                plain.append(text)
            elif mime == "text/html":
                rich.append(text)
        for child in part.get("parts") or []:
            if isinstance(child, dict):
                walk(child)

    walk(payload)
    if plain:
        text = "\n".join(plain)
    elif rich:
        text = re.sub(r"<[^>]+>", " ", html.unescape("\n".join(rich)))
    else:
        text = ""
    return clean_text(text)[:MAX_BODY_CHARS]


def _headers_map(payload: dict[str, Any]) -> dict[str, str]:
    headers = (payload or {}).get("headers") or []
    return {
        str(item.get("name", "")).lower(): str(item.get("value", ""))
        for item in headers
        if isinstance(item, dict)
    }


def _sender_parts(sender: str) -> tuple[str, str]:
    match = re.match(r'"?([^"<]*)"?\s*<([^>]+)>', sender or "")
    if match:
        return match.group(1).strip(), match.group(2).strip().lower()
    return "", (sender or "").strip().lower()


def _root_domain(email: str) -> str:
    host = email.split("@")[-1] if "@" in email else email
    parts = [p for p in host.split(".") if p]
    if len(parts) >= 2:
        return ".".join(parts[-2:])
    return host


def _ats_for(email: str) -> str:
    host = email.split("@")[-1].lower() if "@" in email else ""
    for domain, name in ATS_DOMAINS.items():
        if host.endswith(domain):
            return name
    return ""


def _company_from(sender_name: str, sender_email: str, subject: str, text: str) -> str:
    from_subject = re.search(r"\bat\s+([A-Z][A-Za-z0-9&.\- ]{1,60})", subject)
    if from_subject:
        return from_subject.group(1).strip(" .-")
    name = re.sub(r"\b(team|careers?|recruit(ing|ment)?|talent( acquisition)?|hr|hiring)\b", "", sender_name, flags=re.I)
    name = re.sub(r"\s+", " ", name).strip(" -|,")
    if name and name.lower() not in GENERIC_SENDERS and not _ats_for(sender_email):
        return name[:120]
    if name and _ats_for(sender_email):
        return name[:120]
    domain = _root_domain(sender_email)
    if domain and domain not in {"gmail.com", "yahoo.com", "outlook.com", "hotmail.com"}:
        return domain.split(".")[0].replace("-", " ").title()
    return ""


def _role_from(subject: str) -> str:
    patterns = [
        r"(?:application|interview|position|role|opportunity)[^:,\-]*?(?:for|:|-)\s*(.+?)(?:\s+at\s+|\s*[-|]\s*|$)",
        r"(.+?)\s+(?:role|position)\b",
        r"your\s+(.+?)\s+application",
    ]
    for pattern in patterns:
        match = re.search(pattern, subject, re.I)
        if match:
            value = match.group(1).strip(" -:|,.")
            value = re.sub(r"^(the|a|an)\s+", "", value, flags=re.I)
            if 2 <= len(value) <= 120:
                return value
    return ""


def _status(text: str) -> str:
    low = text.lower()
    if any(k in low for k in ("unfortunately", "not moving forward", "will not be proceeding",
                              "not selected", "regret to inform", "other candidates",
                              "not shortlisted")):
        return "rejection"
    if any(k in low for k in ("offer letter", "pleased to offer", "congratulations", "we are delighted")):
        return "offer"
    if any(k in low for k in ("interview", "schedule a call", "your availability", "invite you")):
        return "interview"
    if any(k in low for k in ("received your application", "thank you for applying",
                              "application has been received", "application confirmation",
                              "successfully applied")):
        return "applied"
    if any(k in low for k in ("opportunity", "reach out", "your profile", "role at", "hiring")):
        return "recruiter"
    return "unknown"


_DATE_PATTERNS = [
    r"\b(\d{4}-\d{2}-\d{2})\b",
    r"\b(\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4})\b",
    r"\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4})\b",
]


def _interview_date(text: str) -> datetime | None:
    for pattern in _DATE_PATTERNS:
        match = re.search(pattern, text, re.I)
        if match:
            parsed = parse_datetime(match.group(1))
            if parsed is not None:
                return parsed
    return None


def _instructions(text: str) -> list[str]:
    out: list[str] = []
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        low = sentence.lower()
        if any(k in low for k in ("reply", "confirm", "join", "deadline", "calendar",
                                  "schedule", "by ", "link")):
            cleaned = re.sub(r"\s+", " ", sentence).strip()
            if 20 <= len(cleaned) <= 240:
                out.append(cleaned)
        if len(out) >= 3:
            break
    return out


def parse_recruitment_email(message: dict[str, Any]) -> dict[str, Any]:
    """Turn one Gmail message into a reviewable recruitment record."""
    payload = message.get("payload") or {}
    headers = _headers_map(payload)
    sender = headers.get("from", "")
    subject = headers.get("subject", "")
    sent_at = headers.get("date", "")
    body = message_body(payload)
    text = f"{subject}\n{body}"
    sender_name, sender_email = _sender_parts(sender)
    status = _status(text)
    company = _company_from(sender_name, sender_email, subject, text)
    role = _role_from(subject)
    interview_at = _interview_date(text) if status == "interview" else None
    internal = message.get("internalDate")
    received = None
    if internal:
        try:
            received = datetime.fromtimestamp(int(internal) / 1000, tz=timezone.utc).replace(tzinfo=None)
        except (ValueError, TypeError, OSError):
            received = None
    message_id = str(message.get("id") or "")
    return {
        "external_id": message_id,
        "thread_id": str(message.get("threadId") or ""),
        "company": company,
        "job_title": role,
        "status": status,
        "interview_at": interview_at.isoformat() if interview_at else "",
        "subject": subject[:300],
        "snippet": body[:400],
        "source_url": f"https://mail.google.com/mail/u/0/#inbox/{message_id}" if message_id else "",
        "sender": sender[:200],
        "sent_at": sent_at[:80],
        "received_at": received.isoformat() if received else "",
        "instructions": _instructions(text),
        "ats": _ats_for(sender_email),
    }


def scan(query: str = "", limit: int = 25) -> list[dict[str, Any]]:
    """Read and parse messages without saving anything."""
    token = access_token()
    records = []
    for message_id in list_message_ids(token, query=query, limit=limit):
        records.append(parse_recruitment_email(get_message(token, message_id)))
    return records


def fetch_one(message_id: str) -> dict[str, Any]:
    return get_message(access_token(), message_id)
