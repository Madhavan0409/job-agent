"""Independent web discovery through the optional SearXNG layer."""

from __future__ import annotations

import pytest

from app.config import get_settings
from app.discovery.base import RawJob
from app.recruitment import websearch
from app.recruitment.ats import BoardResult
from app.recruitment.query import parse_search_request


class FakeHttp:
    def __init__(self, payload=None):
        self.payload = payload
        self.calls: list[tuple[str, dict]] = []

    def get_json(self, url, params=None, **kwargs):
        self.calls.append((url, params or {}))
        return self.payload


def _request():
    return parse_search_request(
        "AI Engineer / Bengaluru / Fresher-2 yrs", get_settings().preferences
    )


def test_unconfigured_search_is_reported_not_claimed(monkeypatch):
    monkeypatch.delenv("SEARXNG_URL", raising=False)
    result = websearch.discover(None, _request(), FakeHttp())
    assert result.configured is False
    assert result.jobs == []
    assert result.errors and "SEARXNG_URL" in result.errors[0]


def test_queries_cover_city_level_and_remote_india():
    queries = websearch.discovery_queries(_request(), max_queries=6)
    assert len(queries) == 6
    joined = " ".join(queries).lower()
    assert "bengaluru" in joined
    assert "remote" in joined and "india" in joined
    assert len(set(queries)) == len(queries)


def test_search_results_are_parsed(monkeypatch):
    monkeypatch.setenv("SEARXNG_URL", "http://searx.local")
    payload = {
        "results": [
            {"title": "AI Engineer", "url": "https://boards.greenhouse.io/acme", "content": "fresher"},
            {"title": "Bad", "url": "not-a-url", "content": ""},
        ]
    }
    hits = websearch.search_searxng("AI Engineer Bengaluru", FakeHttp(payload))
    assert len(hits) == 1
    assert hits[0].url.endswith("/acme")


def test_ats_boards_from_search_results_are_fetched(monkeypatch):
    monkeypatch.setenv("SEARXNG_URL", "http://searx.local")
    payload = {
        "results": [
            {"title": "Acme board", "url": "https://boards.greenhouse.io/acme", "content": ""},
            {"title": "Acme careers", "url": "https://acme.example/careers", "content": ""},
        ]
    }
    fake_job = RawJob(
        source_key="ats:greenhouse:acme",
        url="https://boards.greenhouse.io/acme/jobs/1",
        title="AI Engineer",
        company="Acme",
        description="Python and RAG",
    )
    monkeypatch.setattr(
        websearch,
        "fetch_board",
        lambda board, http: BoardResult(ok=True, jobs=[fake_job], retrieved=1),
    )
    result = websearch.discover(None, _request(), FakeHttp(payload), max_queries=2)
    assert result.configured is True
    assert result.hits == 2
    assert result.jobs == [fake_job]
    assert result.boards == ["greenhouse:acme:ok"]
    assert "acme" in " ".join(result.leads)


def test_search_failure_is_reported(monkeypatch):
    monkeypatch.setenv("SEARXNG_URL", "http://searx.local")
    result = websearch.discover(None, _request(), FakeHttp(None), max_queries=1)
    assert result.configured is True
    assert result.ok is False
    assert result.errors
