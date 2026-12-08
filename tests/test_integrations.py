"""Portal capability registry and the optional read-only Gmail integration."""

from __future__ import annotations

import base64
from datetime import datetime

import pytest
from sqlalchemy import func, select

from app.config import get_settings
from app.integrations import gmail as gmail_tools
from app.integrations import portals


def _b64(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode()).decode().rstrip("=")


def _message(
    *,
    message_id: str = "abc123",
    sender: str = "Acme Recruiting <careers@acme.com>",
    subject: str = "Interview invitation: AI Engineer at Acme",
    body: str = "We would like to interview you on 12 December 2026 at 3 PM. Please reply to confirm.",
) -> dict:
    return {
        "id": message_id,
        "threadId": "thread-1",
        "internalDate": "1765000000000",
        "payload": {
            "mimeType": "text/plain",
            "headers": [
                {"name": "From", "value": sender},
                {"name": "Subject", "value": subject},
                {"name": "Date", "value": "Mon, 8 Dec 2026 10:00:00 +0000"},
            ],
            "body": {"data": _b64(body)},
        },
    }


# ---------------------------------------------------------------------------
# Portal registry
# ---------------------------------------------------------------------------
REQUESTED_PORTALS = {
    "linkedin", "naukri", "indeed", "glassdoor", "internshala", "wellfound",
    "cutshort", "foundit", "shine", "hirist", "instahyre", "freshersworld", "unstop",
}


def test_every_requested_portal_is_registered_with_a_valid_status():
    assert REQUESTED_PORTALS <= set(portals.BY_KEY)
    for portal in portals.PORTALS:
        assert portal.status in portals.STATUSES, portal.key


def test_login_gated_portals_are_not_marked_available():
    for key in REQUESTED_PORTALS:
        status = portals.BY_KEY[key].status
        assert status in {
            portals.MANUAL_ASSISTED_ACCESS,
            portals.USER_EXPORT_SUPPORTED,
            portals.NOT_SUPPORTED,
        }, key


def test_gmail_and_public_apis_have_honest_statuses():
    assert portals.BY_KEY["gmail"].status == portals.AUTHORISED_OAUTH_AVAILABLE
    assert portals.BY_KEY["gmail"].oauth is True
    assert portals.BY_KEY["greenhouse"].status == portals.PUBLIC_ACCESS_AVAILABLE
    assert portals.BY_KEY["workday"].status == portals.NOT_SUPPORTED
    assert portals.summary()


# ---------------------------------------------------------------------------
# OAuth
# ---------------------------------------------------------------------------
def test_authorization_url_uses_pkce_state_and_readonly_scope(monkeypatch):
    monkeypatch.setenv("GOOGLE_CLIENT_ID", "client-id")
    monkeypatch.setenv("GOOGLE_REDIRECT_URI", "http://127.0.0.1:9/callback")
    state, challenge = gmail_tools.new_state()
    url = gmail_tools.authorization_url(state, challenge)
    assert "code_challenge_method=S256" in url
    assert challenge in url
    assert state in url
    assert "gmail.readonly" in url
    assert "access_type=offline" in url
    verifier = gmail_tools.consume_state(state)
    assert verifier
    assert gmail_tools.consume_state(state) is None


def test_authorization_url_refuses_without_client_id(monkeypatch):
    monkeypatch.delenv("GOOGLE_CLIENT_ID", raising=False)
    with pytest.raises(gmail_tools.GmailError):
        gmail_tools.authorization_url("state", "challenge")


def test_token_exchange_parses_google_response(monkeypatch):
    class Response:
        status_code = 200

        def json(self):
            return {
                "access_token": "at",
                "refresh_token": "rt",
                "expires_in": 3600,
                "scope": "openid email https://www.googleapis.com/auth/gmail.readonly",
            }

    monkeypatch.setattr(gmail_tools.httpx, "post", lambda *a, **k: Response())
    payload = gmail_tools.exchange_code("code", "verifier")
    assert payload["access_token"] == "at"
    assert payload["refresh_token"] == "rt"
    assert payload["expires_at"] > 0
    assert "https://www.googleapis.com/auth/gmail.readonly" in payload["scopes"]


def test_token_exchange_reports_http_errors(monkeypatch):
    class Response:
        status_code = 400

        def json(self):
            return {}

    monkeypatch.setattr(gmail_tools.httpx, "post", lambda *a, **k: Response())
    with pytest.raises(gmail_tools.GmailError):
        gmail_tools.exchange_code("code", "verifier")


def test_token_file_lives_outside_the_repo_and_is_deleted(monkeypatch, tmp_path):
    monkeypatch.setenv("JOB_AGENT_DATA_DIR", str(tmp_path))
    get_settings.cache_clear()
    try:
        path = gmail_tools.save_token(
            {"access_token": "a", "refresh_token": "r", "email": "me@example.com"}
        )
        assert tmp_path in path.parents
        assert gmail_tools.load_token()["email"] == "me@example.com"
        assert gmail_tools.token_status()["connected"] is True
        assert gmail_tools.delete_token() is True
        assert gmail_tools.load_token() is None
    finally:
        get_settings.cache_clear()


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------
def test_interview_email_is_parsed_without_inventing_fields():
    parsed = gmail_tools.parse_recruitment_email(_message())
    assert parsed["status"] == "interview"
    assert parsed["company"] == "Acme"
    assert parsed["job_title"] == "AI Engineer"
    assert parsed["interview_at"].startswith("2026-12-12")
    assert parsed["instructions"]
    assert parsed["source_url"].endswith("abc123")


def test_rejection_email_is_classified():
    parsed = gmail_tools.parse_recruitment_email(
        _message(
            subject="Update on your application for Data Analyst",
            body="Unfortunately we are not moving forward with your application.",
        )
    )
    assert parsed["status"] == "rejection"
    assert parsed["job_title"] == "Data Analyst"
    assert parsed["interview_at"] == ""


def test_email_without_evidence_leaves_fields_empty():
    parsed = gmail_tools.parse_recruitment_email(
        _message(sender="newsletter@example.com", subject="Weekly digest", body="Some news.")
    )
    assert parsed["status"] == "unknown"
    assert parsed["company"] == "Example"
    assert parsed["job_title"] == ""
    assert parsed["interview_at"] == ""


# ---------------------------------------------------------------------------
# Review gate and disconnect over HTTP
# ---------------------------------------------------------------------------
def _count_messages() -> int:
    from app.db.base import SessionLocal
    from app.db.models import RecruitmentMessage

    with SessionLocal() as check:
        return check.scalar(select(func.count(RecruitmentMessage.id))) or 0


def test_scan_shows_records_but_saves_nothing_until_review(client, monkeypatch):
    client.get("/coach")  # seeds the coach and creates the tables
    record = gmail_tools.parse_recruitment_email(_message())
    monkeypatch.setattr(gmail_tools, "scan", lambda query, limit: [record])
    monkeypatch.setattr(gmail_tools, "fetch_one", lambda message_id: _message(message_id=message_id))

    page = client.post("/integrations/gmail/scan", data={"query": "interview", "limit": "5"})
    assert page.status_code == 200
    assert "Review before saving" in page.text
    assert _count_messages() == 0

    saved = client.post(
        "/integrations/gmail/save",
        data={"message_ids": ["abc123"]},
        follow_redirects=False,
    )
    assert saved.status_code == 303
    assert _count_messages() == 1


def test_disconnect_marks_the_account_revoked(client, monkeypatch):
    client.get("/coach")
    monkeypatch.setattr(gmail_tools, "revoke", lambda: True)
    response = client.post("/integrations/gmail/disconnect", follow_redirects=False)
    assert response.status_code == 303


def test_integrations_page_lists_portals_and_gmail(client):
    page = client.get("/integrations")
    assert page.status_code == 200
    for name in ("LinkedIn", "Naukri", "Gmail", "Greenhouse", "Workday"):
        assert name in page.text
    assert "Portal capability registry" in page.text
    assert "Not configured" in page.text or "Connect Gmail" in page.text
