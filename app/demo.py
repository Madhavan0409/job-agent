"""Demo data and the local ATS harness job.

Everything here is labelled as a demo fixture. It exists so the pipeline,
dashboard and browser workflow can be exercised without pretending that
synthetic listings are real openings.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db.models import DiscoveredJob, JobApplication, JobMatchScore
from app.discovery.base import RawJob, hash_url, canonicalize_url

log = logging.getLogger(__name__)

DATA_FILE = Path(__file__).parent / "data" / "demo_jobs.json"

HARNESS_DESCRIPTION = (
    "This is a local, simulated employer page used to verify the agent's browser "
    "workflow end to end. The role is a junior Generative AI developer position: build "
    "RAG pipelines over documents with Python and LangChain, expose them through FastAPI, "
    "and keep everything documented. Requirements: fresher, 0-1 years of experience, BCA/MCA "
    "or any bachelor's degree, Python, SQL, REST APIs. Exposure to LangChain, vector search "
    "and Power BI is a plus. Bengaluru or remote within India. The form is served on localhost "
    "and the submission is recorded locally; no real employer receives anything."
)


def harness_base_url(settings: Settings) -> str:
    return f"http://127.0.0.1:{settings.port}"


def ensure_harness_job(session: Session, settings: Settings | None = None) -> DiscoveredJob:
    settings = settings or get_settings()
    job = session.scalar(select(DiscoveredJob).where(DiscoveredJob.source_key == "harness"))
    if job is None:
        job = DiscoveredJob(
            source_key="harness",
            source_job_id="local-harness-1",
            url=f"{harness_base_url(settings)}/harness/pending",
            url_hash=hash_url(f"{harness_base_url(settings)}/harness/pending"),
            company="Job Agent Test Co (local harness)",
            title="Junior Generative AI Developer (local harness)",
            description=HARNESS_DESCRIPTION,
            location="Bengaluru, Karnataka, India",
            remote=True,
            salary_text="₹5 LPA (simulated)",
            employment_type="Full-time",
            tags=["Generative AI", "RAG", "Python", "FastAPI"],
            posted_at=datetime.now(timezone.utc).replace(tzinfo=None),
            verification_status="verified",
            verification_note="Local ATS test harness served by this app.",
            http_status=200,
            is_active=True,
        )
        session.add(job)
        session.flush()
        job.url = f"{harness_base_url(settings)}/harness/{job.id}"
        job.url_hash = hash_url(job.url)
        session.flush()
    else:
        # The harness lives on localhost; keep the stored URL in sync with
        # the current port unless an application already references it.
        desired = f"{harness_base_url(settings)}/harness/{job.id}"
        if job.url != desired and job.application is None:
            job.url = desired
            job.url_hash = hash_url(desired)
            session.flush()
    return job


def seed_fixture_jobs(session: Session, settings: Settings | None = None) -> int:
    """Load the demo listings when no live discovery is possible."""
    settings = settings or get_settings()
    if not DATA_FILE.exists():
        return 0
    data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    created = 0
    for item in data:
        url = canonicalize_url(item["url"])
        exists = session.scalar(select(DiscoveredJob).where(DiscoveredJob.url_hash == hash_url(url)))
        if exists:
            continue
        posted_days = int(item.get("posted_days_ago") or 0)
        job = DiscoveredJob(
            source_key="fixture",
            source_job_id=hash_url(url)[:12],
            url=url,
            url_hash=hash_url(url),
            company=item.get("company", ""),
            title=item["title"],
            description=item.get("description", ""),
            location=item.get("location", ""),
            remote=bool(item.get("remote")),
            salary_text=item.get("salary_text", ""),
            employment_type=item.get("employment_type", ""),
            tags=item.get("tags") or [],
            posted_at=now - timedelta(days=posted_days),
            verification_status="demo",
            verification_note="DEMO FIXTURE — synthetic listing, not a real opening. Used to demonstrate scoring.",
            verified_at=now,
            is_active=True,
        )
        session.add(job)
        created += 1
    session.flush()
    log.info("Seeded %s demo jobs", created)
    return created


def reset_demo(session: Session) -> dict[str, int]:
    """Remove only demo/harness rows; never touches imported or live data."""
    jobs = session.scalars(
        select(DiscoveredJob).where(DiscoveredJob.source_key.in_(["fixture", "harness"]))
    ).all()
    removed = len(jobs)
    for job in jobs:
        for application in session.scalars(select(JobApplication).where(JobApplication.job_id == job.id)).all():
            session.delete(application)
        for score in session.scalars(select(JobMatchScore).where(JobMatchScore.job_id == job.id)).all():
            session.delete(score)
        session.delete(job)
    session.flush()
    return {"jobs_removed": removed}


def harness_status(job: DiscoveredJob) -> dict[str, object]:
    app = job.application
    if app is None:
        return {"status": "not_applied", "attempts": 0}
    return {"status": app.status, "attempts": app.attempts, "workflow": app.workflow}
