"""Search page, JSON API and per-job actions."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.db.models import DiscoveredJob


def _job(session, **overrides) -> DiscoveredJob:
    base = dict(
        source_key="test-feed",
        source_job_id="job-1",
        url="https://acme.example/careers/ai-engineer",
        url_hash=f"hash-{overrides.get('title', 'default')}",
        company="Acme",
        title="AI Engineer",
        description=(
            "Python, RAG, FastAPI and SQL. Fresher friendly, 0-1 years. BCA or MCA welcome. Bengaluru."
        ),
        location="Bengaluru, India",
        employment_type="Full-time",
        employment_kind="full_time",
        salary_text="Rs 6 LPA",
        work_mode="on_site",
        verification_status="verified_feed",
        verification_level="secondary",
        eligibility_verdict="ELIGIBLE",
        posted_at=datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=1),
        last_seen_at=datetime.now(timezone.utc).replace(tzinfo=None),
        is_active=True,
    )
    base.update(overrides)
    job = DiscoveredJob(**base)
    session.add(job)
    session.commit()
    return job


def test_search_page_renders(client, session):
    _job(session)
    response = client.get("/search")
    assert response.status_code == 200
    assert "Recruitment search" in response.text
    assert "Eligibility verdict" in response.text


def test_search_api_filters_and_returns_23_fields(client, session):
    _job(session)
    _job(
        session,
        title="Graphic Designer",
        url="https://acme.example/careers/designer",
        url_hash="hash-designer",
        eligibility_verdict="NOT ELIGIBLE",
        verification_level="secondary",
    )
    response = client.get("/api/search", params={"role": "AI Engineer", "location": "Bengaluru"})
    assert response.status_code == 200
    body = response.json()
    titles = [job["fields"]["Title"] for job in body["jobs"]]
    assert "AI Engineer" in titles
    assert "Graphic Designer" not in titles
    assert len(body["jobs"][0]["fields"]) == 23


def test_offline_search_run_endpoint(client):
    response = client.post(
        "/api/search/run",
        json={"offline": True, "role": "AI Engineer", "prepare": False, "limit": 10},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["run_id"] >= 1
    assert "groups" in body
    assert "source_health" in body


def test_save_and_reject_toggle(client, session):
    job = _job(session)
    response = client.post(f"/jobs/{job.id}/save", follow_redirects=False)
    assert response.status_code in {303, 307}
    session.refresh(job)
    assert job.saved_by_user is True

    client.post(f"/jobs/{job.id}/dismiss", follow_redirects=False)
    session.refresh(job)
    assert job.dismissed_by_user is True


def test_mark_applied_records_manual_submission(client, session):
    job = _job(session)
    response = client.post(f"/jobs/{job.id}/mark-applied", follow_redirects=False)
    assert response.status_code in {303, 307}

    from sqlalchemy import select

    from app.db.models import JobApplication

    application = session.scalar(select(JobApplication).where(JobApplication.job_id == job.id))
    assert application is not None
    assert application.workflow == "manual"
    assert application.status == "submitted"
    assert application.confirmation_ref == ""


def test_approve_action_marks_pending_approval_approved(client, session):
    from app.domain.profile import load_profile, sync_profile_to_db
    from app.tracking import service as tracking

    job = _job(session)
    profile_row = sync_profile_to_db(session, load_profile())
    session.flush()
    application, _created = tracking.get_or_create_application(
        session, job, profile_row.id, workflow="manual"
    )
    approval = tracking.request_approval(session, application, "Submit this application?")
    session.commit()

    response = client.post(f"/jobs/{job.id}/approve", follow_redirects=False)
    assert response.status_code in {303, 307}
    session.refresh(approval)
    assert approval.status == "approved"
    assert application.status != "submitted"
