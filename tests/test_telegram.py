"""Optional Telegram notifications: configuration, dedupe and failures."""

from __future__ import annotations

from app.notifications import telegram


class FakeResponse:
    def __init__(self, status_code: int = 200):
        self.status_code = status_code


def _setup(monkeypatch, tmp_path):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "123")
    monkeypatch.setattr(telegram, "state_path", lambda: tmp_path / "telegram_state.json")


def test_unconfigured_telegram_is_skipped(monkeypatch):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_CHAT_ID", raising=False)
    assert telegram.is_configured() is False
    assert telegram.send_message("hello", key="x") is False


def test_message_is_sent_once_per_key(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    calls = []

    def fake_post(url, json=None, timeout=None):
        calls.append((url, json))
        return FakeResponse(200)

    monkeypatch.setattr(telegram.httpx, "post", fake_post)
    assert telegram.send_message("hello", key="job:1") is True
    assert telegram.send_message("hello again", key="job:1") is False
    assert telegram.send_message("other", key="job:2") is True
    assert len(calls) == 2
    assert "sendMessage" in calls[0][0]


def test_telegram_http_error_is_not_reported_as_sent(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    monkeypatch.setattr(telegram.httpx, "post", lambda *a, **k: FakeResponse(403))
    assert telegram.send_message("hello", key="job:3") is False
    assert telegram.already_sent("job:3") is False


def test_new_job_alert_uses_the_vacancy_url_as_key(monkeypatch, tmp_path):
    _setup(monkeypatch, tmp_path)
    sent = []
    monkeypatch.setattr(
        telegram, "send_message", lambda text, key="": sent.append(key) or True
    )
    url = "https://acme.example/jobs/1"
    telegram.notify_new_job("AI Engineer", "Acme", "Bengaluru", url, 82)
    telegram.notify_new_job("AI Engineer", "Acme", "Bengaluru", url, 82)
    assert sent[0] == sent[1]  # same vacancy -> same dedupe key
