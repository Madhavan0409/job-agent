"""Installable app shell and remote-access guard."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_manifest_and_service_worker_are_served(client):
    manifest = client.get("/manifest.webmanifest")
    assert manifest.status_code == 200
    assert manifest.json()["short_name"] == "Job Agent"

    worker = client.get("/sw.js")
    assert worker.status_code == 200
    assert "job-agent-shell" in worker.text
    # The shell caches static assets only, never HTML or API responses.
    assert 'startsWith("/static/")' in worker.text


def _remote_client() -> TestClient:
    from app.api.main import app

    return TestClient(app, client=("192.168.1.50", 5000))


def test_remote_clients_are_refused_by_default(monkeypatch):
    monkeypatch.delenv("ALLOW_REMOTE_UI", raising=False)
    with _remote_client() as remote:
        assert remote.get("/").status_code == 403


def test_remote_access_requires_a_configured_token(monkeypatch):
    monkeypatch.setenv("ALLOW_REMOTE_UI", "1")
    monkeypatch.delenv("REMOTE_UI_TOKEN", raising=False)
    with _remote_client() as remote:
        response = remote.get("/")
        assert response.status_code == 403
        assert "REMOTE_UI_TOKEN" in response.text


def test_remote_access_with_token_sets_a_cookie(monkeypatch):
    monkeypatch.setenv("ALLOW_REMOTE_UI", "1")
    monkeypatch.setenv("REMOTE_UI_TOKEN", "s3cret-token")
    with _remote_client() as remote:
        assert remote.get("/?token=wrong").status_code == 403
        ok = remote.get("/?token=s3cret-token")
        assert ok.status_code == 200
        # The cookie keeps the session working without the token in every URL.
        assert remote.get("/").status_code == 200
