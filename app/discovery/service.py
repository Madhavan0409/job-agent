"""Discovery orchestration: fetch sources, deduplicate, persist, verify."""

from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Any, Iterable

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db.models import DiscoveredJob, JobSource
from app.discovery.base import HttpClient, RawJob
from app.discovery.feeds import build_adapters
from app.discovery.verification import verify_deadline, verify_url

log = logging.getLogger(__name__)


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _signature(company: str, title: str) -> str:
    text = f"{company} {title}".lower()
    return re.sub(r"[^a-z0-9]+", "", text)[:120]


def sync_sources(session: Session, settings: Settings) -> int:
    """Mirror config/sources.yaml into job_sources."""
    policy = (settings.sources.get("platform_policy") or {}).get("domains") or {}
    count = 0
    for key, cfg in (settings.sources.get("sources") or {}).items():
        row = session.scalar(select(JobSource).where(JobSource.key == key))
        if row is None:
            row = JobSource(key=key)
            session.add(row)
        row.name = cfg.get("name", key)
        row.kind = cfg.get("kind", "api")
        row.base_url = cfg.get("endpoint", "") or ""
        row.enabled = bool(cfg.get("enabled", True))
        row.notes = cfg.get("notes", "")
        host = re.sub(r"^https?://(www\.)?", "", row.base_url).split("/")[0]
        row.automation_policy = (policy.get(host) or {}).get("automation", "manual_only")
        count += 1
    session.flush()
    return count


def find_duplicate(session: Session, job: RawJob) -> DiscoveredJob | None:
    """Same company+title already stored (different URL) — treat as one job."""
    if not job.company or not job.title:
        return None
    signature = _signature(job.company, job.title)
    if not signature:
        return None
    candidates = session.scalars(
        select(DiscoveredJob).where(
            func.lower(DiscoveredJob.company) == job.company.lower(),
            func.lower(DiscoveredJob.title) == job.title.lower(),
        )
    ).all()
    for candidate in candidates:
        if _signature(candidate.company, candidate.title) == signature:
            return candidate
    return None


def upsert_job(
    session: Session,
    job: RawJob,
    verification_status: str = "verified_feed",
    note: str = "",
) -> tuple[DiscoveredJob, bool]:
    """Insert or refresh a listing. Returns (row, created)."""
    from app.discovery.base import hash_url

    url_hash = hash_url(job.url)
    existing = session.scalar(select(DiscoveredJob).where(DiscoveredJob.url_hash == url_hash))
    if existing:
        existing.last_seen_at = _now()
        existing.is_active = True
        if len(job.description or "") > len(existing.description or ""):
            existing.description = job.description
        if verification_status in {"verified", "verified_feed"}:
            existing.verification_status = "verified"
            existing.verified_at = _now()
            existing.verification_note = note or f"Present in live feed ({job.source_key})."
        return existing, False

    duplicate = find_duplicate(session, job)
    if duplicate:
        duplicate.last_seen_at = _now()
        if verification_status in {"verified", "verified_feed"}:
            duplicate.verification_status = "verified"
            duplicate.verified_at = _now()
            duplicate.verification_note = (
                f"{duplicate.verification_note} Also listed by {job.source_key}.".strip()
            )
        return duplicate, False

    status = verification_status
    status_note = note
    deadline_check = verify_deadline(job.deadline)
    if deadline_check:
        status, status_note = deadline_check

    row = DiscoveredJob(
        source_key=job.source_key,
        source_job_id=job.source_job_id,
        url=job.url,
        url_hash=url_hash,
        company=job.company,
        title=job.title,
        description=job.description,
        location=job.location,
        remote=job.remote,
        salary_text=job.salary_text,
        employment_type=job.employment_type,
        experience_text=job.experience_text,
        education_text=job.education_text,
        tags=job.tags,
        posted_at=job.posted_at,
        deadline=job.deadline,
        verification_status=status,
        verification_note=status_note or f"Present in live feed ({job.source_key}).",
        verified_at=_now() if status == "verified" else None,
        raw=job.raw,
        first_seen_at=_now(),
        last_seen_at=_now(),
        is_active=True,
    )
    session.add(row)
    session.flush()
    return row, True


def run_discovery(
    session: Session,
    settings: Settings | None = None,
    adapters: Iterable[Any] | None = None,
) -> dict[str, Any]:
    settings = settings or get_settings()
    sync_sources(session, settings)
    http = HttpClient(settings)
    adapters = list(adapters) if adapters is not None else build_adapters(settings, http)

    stats: dict[str, Any] = {"sources": [], "fetched": 0, "new": 0, "updated": 0, "errors": []}
    try:
        for adapter in adapters:
            try:
                raw_jobs = adapter.fetch()
            except Exception as exc:  # noqa: BLE001 - a source must not kill the run
                log.exception("Source %s failed", adapter.key)
                stats["errors"].append({"source": adapter.key, "error": f"{type(exc).__name__}: {exc}"})
                source = session.scalar(select(JobSource).where(JobSource.key == adapter.key))
                if source:
                    source.last_status = "failed"
                    source.last_error = str(exc)[:500]
                    source.last_run_at = _now()
                continue

            new = updated = 0
            for raw in raw_jobs:
                try:
                    _, created = upsert_job(
                        session,
                        raw,
                        verification_status="verified_feed",
                        note=f"Present in live feed ({adapter.name}) at {_now():%Y-%m-%d %H:%M} UTC.",
                    )
                    new += int(created)
                    updated += int(not created)
                except Exception as exc:  # noqa: BLE001
                    session.rollback()
                    stats["errors"].append({"source": adapter.key, "error": f"upsert: {exc}"})
            session.flush()

            source = session.scalar(select(JobSource).where(JobSource.key == adapter.key))
            if source:
                source.last_run_at = _now()
                source.last_status = "ok" if raw_jobs else "empty"
                source.last_error = "; ".join(adapter.notes)[:500]
                source.jobs_seen = len(raw_jobs)

            stats["fetched"] += len(raw_jobs)
            stats["new"] += new
            stats["updated"] += updated
            stats["sources"].append(
                {"source": adapter.key, "name": adapter.name, "fetched": len(raw_jobs), "new": new, "updated": updated, "notes": adapter.notes}
            )
    finally:
        http.close()

    return stats


def deep_verify(session: Session, job: DiscoveredJob, http: HttpClient | None = None, settings: Settings | None = None) -> DiscoveredJob:
    settings = settings or get_settings()
    owns = http is None
    http = http or HttpClient(settings)
    try:
        result = verify_url(job.url, http)
    finally:
        if owns:
            http.close()

    job.verification_status = str(result["status"])
    job.verification_note = str(result["note"])
    job.http_status = result["http_status"]  # type: ignore[assignment]
    job.verified_at = _now()
    if job.verification_status == "expired":
        job.is_active = False
    session.flush()
    return job


def expire_stale(session: Session, settings: Settings | None = None) -> int:
    settings = settings or get_settings()
    days = int(settings.preference("daily", "stale_days", default=45))
    cutoff = _now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=days)
    stale = session.scalars(
        select(DiscoveredJob).where(DiscoveredJob.last_seen_at < cutoff, DiscoveredJob.is_active.is_(True))
    ).all()
    for job in stale:
        job.is_active = False
        if job.verification_status == "verified":
            job.verification_status = "expired"
            job.verification_note = f"Not seen in any feed for {days} days."
    session.flush()
    return len(stale)
