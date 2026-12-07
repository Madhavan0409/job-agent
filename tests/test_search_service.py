"""Offline search run: dedupe, verification levels, report, approval safety."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from app.config import get_settings
from app.db.models import DiscoveredJob, JobApplication, SearchRun
from app.discovery.base import RawJob
from app.discovery.service import upsert_job
from app.recruitment.query import parse_search_request
from app.recruitment.service import SearchOptions, clear_cache, run_search


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _raw(**overrides) -> RawJob:
    base = dict(
        source_key="test-feed",
        url="https://acme.example/careers/ai-engineer",
        title="AI Engineer",
        company="Acme",
        description=(
            "Build RAG applications with Python, LangChain, FastAPI and SQL. "
            "Fresher friendly, 0-1 years of experience. BCA or MCA welcome. "
            "Bengaluru on-site. Salary Rs 6 LPA."
        ),
        location="Bengaluru, India",
        employment_type="Full-time",
        salary_text="Rs 6 LPA",
        posted_at=_now() - timedelta(days=1),
        source_job_id="job-1",
    )
    base.update(overrides)
    return RawJob(**base)


@pytest.fixture()
def req():
    clear_cache()
    return parse_search_request("AI Engineer / Bengaluru / Fresher-2 / Internship + Full-time", get_settings().preferences)


def _offline_options(**overrides) -> SearchOptions:
    base = dict(
        include_feeds=False,
        include_boards=False,
        probe_careers=False,
        verify_top=0,
        prepare=False,
        dry_run=True,
    )
    base.update(overrides)
    return SearchOptions(**base)


def test_feed_sighting_is_secondary_not_verified(session):
    job, created = upsert_job(session, _raw(), verification_level="secondary")
    assert created
    assert job.verification_status == "verified_feed"
    assert job.verification_level == "secondary"


def test_duplicate_titles_with_location_suffix_are_merged(session):
    first, created_first = upsert_job(
        session, _raw(), verification_level="secondary"
    )
    second, created_second = upsert_job(
        session,
        _raw(
            url="https://other-feed.example/job/9",
            title="AI Engineer - Bengaluru",
            source_key="other-feed",
            source_job_id="other-9",
        ),
        verification_level="secondary",
    )
    assert created_first
    assert not created_second
    assert first.id == second.id


def test_same_external_id_is_not_stored_twice(session):
    first, _ = upsert_job(session, _raw(), verification_level="secondary")
    second, created = upsert_job(
        session, _raw(url="https://acme.example/careers/ai-engineer?utm_source=x"),
        verification_level="secondary",
    )
    assert not created
    assert first.id == second.id


def test_expired_deadline_is_deactivated(session):
    past = _now() - timedelta(days=2)
    job, _created = upsert_job(
        session, _raw(deadline=past), verification_level="secondary"
    )
    session.flush()
    assert job.verification_status == "expired"
    assert job.is_active is False


def test_offline_search_builds_report_and_run_row(session, req):
    upsert_job(session, _raw(), verification_level="secondary")
    upsert_job(
        session,
        _raw(
            url="https://acme.example/careers/data-intern",
            title="Data Science Intern",
            description="Internship. Python and pandas. Stipend Rs 20,000. Bengaluru.",
            employment_type="Internship",
            source_job_id="job-2",
            salary_text="Rs 20,000 per month",
        ),
        verification_level="secondary",
    )
    session.flush()

    result = run_search(session, req, get_settings(), _offline_options(), adapters=[])
    shortlist = result["shortlist"]

    assert result["ok"]
    assert result["dry_run"] is True
    assert shortlist.total >= 1
    assert shortlist.grouped["A. Eligible fresher roles"] or shortlist.grouped["C. Potentially eligible — verify"]

    run = session.get(SearchRun, result["run_id"])
    assert run.status == "finished"
    assert run.report_path
    from pathlib import Path

    report = Path(run.report_path)
    assert report.exists()
    text = report.read_text(encoding="utf-8")
    assert "Source health" in text
    assert "Method and limitations" in text


def test_offline_search_never_submits(session, req):
    upsert_job(session, _raw(), verification_level="secondary")
    session.flush()

    run_search(
        session,
        req,
        get_settings(),
        _offline_options(prepare=True, prepare_limit=3),
        adapters=[],
    )
    applications = session.scalars(select(JobApplication)).all()
    assert all(app.status != "submitted" for app in applications)
    assert all(app.workflow != "automated" for app in applications)


def test_search_reports_source_health_per_source(session, req):
    class FakeAdapter:
        key = "fake-feed"
        name = "Fake feed"

        def __init__(self, jobs):
            self.jobs = jobs
            self.notes = []

        def fetch(self):
            return list(self.jobs)

    adapters = [FakeAdapter([_raw()])]
    options = _offline_options(include_feeds=True, prepare=False)
    result = run_search(session, req, get_settings(), options, adapters=adapters)
    health = result["stats"]["source_health"]
    rows = {row["source"]: row for row in health}
    assert rows["fake-feed"]["success"] is True
    assert rows["fake-feed"]["retrieved"] == 1
    assert rows["fake-feed"]["new"] == 1
    assert rows["fake-feed"]["relevant"] == 1


def test_failed_source_is_not_reported_as_success(session, req):
    class BrokenAdapter:
        key = "broken-feed"
        name = "Broken feed"
        notes: list[str] = []

        def fetch(self):
            raise RuntimeError("network down")

    adapters = [BrokenAdapter()]
    options = _offline_options(include_feeds=True, prepare=False)
    result = run_search(session, req, get_settings(), options, adapters=adapters)
    rows = {row["source"]: row for row in result["stats"]["source_health"]}
    assert rows["broken-feed"]["success"] is False
    assert any("network down" in error for error in rows["broken-feed"]["errors"])


def test_search_respects_limit_and_dismissed_jobs(session, req):
    job, _ = upsert_job(session, _raw(), verification_level="secondary")
    job.dismissed_by_user = True
    session.flush()
    result = run_search(session, req, get_settings(), _offline_options(), adapters=[])
    shortlist = result["shortlist"]
    ids = [
        record.job.id
        for records in shortlist.grouped.values()
        for record in records
    ]
    assert job.id not in ids


def test_senior_titles_are_not_relevant_to_a_fresher_request(req):
    from app.recruitment.service import _matches_request

    for title in ("Staff Software Engineer", "Engineering Lead", "Senior AI Engineer", "Tech Lead"):
        ok, reason = _matches_request(_raw(title=title), req)
        assert not ok, title
        assert reason == "seniority"


def test_international_does_not_make_a_role_an_internship():
    from app.recruitment.service import _employment_kind

    raw = _raw(
        title="Engineering Lead",
        employment_type="Full-time",
        description="Work with international clients on full-time projects.",
    )
    assert _employment_kind(raw) == "full_time"


def test_aggregator_country_variants_are_not_treated_as_employers():
    from app.recruitment.companies import _is_job_board_host

    assert _is_job_board_host("www.arbeitnow.nl")
    assert _is_job_board_host("arbeitnow.co.uk")
    assert _is_job_board_host("www.jobicy.com")
    assert not _is_job_board_host("acme.example")
    assert not _is_job_board_host("careers.acme.example")


def test_unpaid_listings_are_filtered_when_paid_is_requested(req):
    from app.recruitment.service import _matches_request

    req.paid_only = True
    unpaid = _raw(
        title="AI Intern",
        employment_type="Internship",
        description="Unpaid internship. Python and RAG. Bengaluru.",
        salary_text="",
    )
    ok, reason = _matches_request(unpaid, req)
    assert not ok
    assert reason == "unpaid"

    paid = _raw(
        title="AI Intern",
        employment_type="Internship",
        description="Paid internship with stipend. Python and RAG. Bengaluru.",
        salary_text="Rs 20,000 per month",
    )
    ok, _reason = _matches_request(paid, req)
    assert ok
