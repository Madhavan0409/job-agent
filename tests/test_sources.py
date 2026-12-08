"""India-capable sources: key gating, parsing and employer discovery."""

from __future__ import annotations

import pytest
from sqlalchemy import select

from app.config import get_settings
from app.db.models import Company
from app.discovery.base import RawJob
from app.discovery.feeds import (
    AdzunaAdapter,
    JoobleAdapter,
    build_adapters,
)
from app.recruitment.companies import discover_from_listing_pages


class FakeHttp:
    def __init__(self, *, json_payloads=None, post_payloads=None, page=""):
        self.json_payloads = list(json_payloads or [])
        self.post_payloads = list(post_payloads or [])
        self.page = page
        self.max_bytes = 2_000_000

    def get_json(self, url, params=None, **kwargs):
        return self.json_payloads.pop(0) if self.json_payloads else None

    def post_json(self, url, payload=None):
        return self.post_payloads.pop(0) if self.post_payloads else None

    def get(self, url):
        class Response:
            status_code = 200
            text = self.page

        return Response()


def test_adzuna_without_keys_fails_loudly(monkeypatch):
    monkeypatch.delenv("ADZUNA_APP_ID", raising=False)
    monkeypatch.delenv("ADZUNA_APP_KEY", raising=False)
    adapter = AdzunaAdapter(get_settings(), FakeHttp())
    with pytest.raises(RuntimeError, match="ADZUNA_APP_ID"):
        adapter.fetch()


def test_jooble_without_key_fails_loudly(monkeypatch):
    monkeypatch.delenv("JOOBLE_API_KEY", raising=False)
    adapter = JoobleAdapter(get_settings(), FakeHttp())
    with pytest.raises(RuntimeError, match="JOOBLE_API_KEY"):
        adapter.fetch()


def test_adzuna_parses_india_results(monkeypatch):
    monkeypatch.setenv("ADZUNA_APP_ID", "id")
    monkeypatch.setenv("ADZUNA_APP_KEY", "key")
    payload = {
        "results": [
            {
                "id": "1",
                "title": "AI Engineer",
                "company": {"display_name": "Acme"},
                "redirect_url": "https://acme.example/jobs/1",
                "description": "Python and RAG",
                "location": {"display_name": "Bengaluru, Karnataka"},
                "created": "2026-12-01T00:00:00Z",
                "salary_min": 600000,
                "contract_time": "full_time",
            }
        ]
    }
    adapter = AdzunaAdapter(get_settings(), FakeHttp(json_payloads=[payload]))
    adapter.query = "AI Engineer"
    adapter.location = "Bengaluru"
    jobs = adapter.fetch()
    assert len(jobs) == 1
    job = jobs[0]
    assert job.title == "AI Engineer"
    assert job.company == "Acme"
    assert job.location == "Bengaluru, Karnataka"
    assert job.source_key == "adzuna"


def test_jooble_parses_results(monkeypatch):
    monkeypatch.setenv("JOOBLE_API_KEY", "key")
    payload = {
        "jobs": [
            {
                "id": 1,
                "title": "Data Analyst",
                "company": "Acme",
                "link": "https://acme.example/jobs/1",
                "snippet": "SQL and Excel",
                "location": "Bengaluru",
                "type": "Full-time",
                "updated": "2026-12-01",
            }
        ]
    }
    adapter = JoobleAdapter(get_settings(), FakeHttp(post_payloads=[payload]))
    adapter.query = "Data Analyst"
    adapter.location = "Bengaluru"
    jobs = adapter.fetch()
    assert len(jobs) == 1
    assert jobs[0].company == "Acme"
    assert jobs[0].employment_type == "Full-time"


def test_build_adapters_includes_key_gated_sources():
    keys = {adapter.key for adapter in build_adapters(get_settings())}
    assert "adzuna" in keys
    assert "jooble" in keys


def test_generic_rss_sources_are_registered():
    keys = {adapter.key for adapter in build_adapters(get_settings())}
    assert "remotive_rss" in keys      # enabled RSS source, not the blocked API
    assert "remotive" not in keys      # API disabled because robots.txt blocks it
    assert "rss_0" in keys             # custom company feeds are expanded


def test_rss_adapter_reports_an_unusable_redirect_as_a_failure():
    from app.discovery.feeds import RssAdapter

    class RedirectHttp:
        class Response:
            status_code = 301
            content = b""

        def get(self, url):
            return self.Response()

    adapter = RssAdapter(get_settings(), RedirectHttp(), feed_url="https://example.com/dead.rss")
    with pytest.raises(RuntimeError, match="redirected"):
        adapter.fetch()


def test_listing_page_discovers_ats_board(session):
    class PageHttp(FakeHttp):
        def __init__(self):
            super().__init__(
                page='<a href="https://boards.greenhouse.io/acme/jobs/1">Apply</a>'
            )

    raw = RawJob(
        source_key="weworkremotely",
        url="https://weworkremotely.com/remote-jobs/acme-ai-engineer",
        title="AI Engineer",
        company="Acme",
        description="Python",
        location="Remote",
    )
    health = discover_from_listing_pages(session, [raw], PageHttp(), max_pages=1)
    assert health[0]["boards_found"] == 1
    company = session.scalar(select(Company).where(Company.ats_type == "greenhouse"))
    assert company is not None
    assert company.ats_token == "acme"


def test_deep_verify_records_the_employer_url_after_a_redirect(session):
    from app.db.models import DiscoveredJob
    from app.discovery.service import deep_verify

    class Response:
        status_code = 200
        url = "https://acme.example/careers/ai-engineer"
        text = "<html><body>" + "We are hiring an AI engineer. " * 20 + "</body></html>"

    class FakeHttp:
        max_bytes = 2_000_000

        def get(self, url):
            return Response()

    job = DiscoveredJob(
        source_key="adzuna",
        url="https://www.adzuna.com/land/ad/1",
        url_hash="hash-official-test",
        title="AI Engineer",
        company="Acme",
    )
    session.add(job)
    session.flush()
    deep_verify(session, job, http=FakeHttp(), settings=get_settings())
    assert job.official_url == "https://acme.example/careers/ai-engineer"
    assert job.company_domain == "acme.example"


def test_deep_verify_does_not_call_an_aggregator_redirect_official(session):
    from app.db.models import DiscoveredJob
    from app.discovery.service import deep_verify

    class Response:
        status_code = 200
        url = "https://www.adzuna.com/land/ad/1"
        text = "<html><body>" + "Apply for this role. " * 30 + "</body></html>"

    class FakeHttp:
        max_bytes = 2_000_000

        def get(self, url):
            return Response()

    job = DiscoveredJob(
        source_key="adzuna",
        url="https://www.adzuna.com/land/ad/1",
        url_hash="hash-aggregator-test",
        title="AI Engineer",
        company="Acme",
    )
    session.add(job)
    session.flush()
    deep_verify(session, job, http=FakeHttp(), settings=get_settings())
    assert job.official_url == ""
