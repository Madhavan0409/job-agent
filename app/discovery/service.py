"""Discovery orchestration: fetch sources, deduplicate, persist, verify."""

from __future__ import annotations

import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Any, Iterable

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db.models import DiscoveredJob, JobSource
from app.discovery.base import HttpClient, RawJob, domain_of
from app.discovery.feeds import build_adapters
from app.discovery.verification import verify_deadline, verify_url

log = logging.getLogger(__name__)


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _signature(company: str, title: str) -> str:
    text = f"{company} {title}".lower()
    return re.sub(r"[^a-z0-9]+", "", text)[:120]


def normalize_title(title: str) -> str:
    """Normalise a title for dedupe.

    Removes a trailing location/remote marker ("AI Engineer - Bengaluru",
    "AI Engineer (Remote)") and collapses punctuation so the same vacancy is
    not stored twice just because two feeds format it differently.
    """
    value = (title or "").lower()
    value = re.sub(r"[\(\[\{][^\)\]\}]{0,40}[\)\]\}]", " ", value)
    value = re.sub(r"\s*[-–—/|]\s*(?:bengaluru|bangalore|hyderabad|pune|mumbai|chennai|delhi|"
                   r"noida|gurgaon|gurugram|india|remote|hybrid|onsite|on[-\s]?site)\b.*$", "", value)
    value = re.sub(r"[^a-z0-9+#.]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def location_key(location: str) -> str:
    value = (location or "").lower()
    value = re.sub(r"\b(india|karnataka|maharashtra|telangana|tamil nadu)\b", " ", value)
    value = re.sub(r"[^a-z]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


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
    """Find the same vacancy stored under another URL.

    Matching order: external id from the same source, then normalised
    company + normalised title, then company + title + location signature.
    """
    if job.source_job_id:
        by_external = session.scalar(
            select(DiscoveredJob).where(
                DiscoveredJob.source_key == job.source_key,
                DiscoveredJob.source_job_id == job.source_job_id,
            )
        )
        if by_external is not None:
            return by_external

    if not job.company or not job.title:
        return None

    title_key = normalize_title(job.title)
    loc_key = location_key(job.location)
    signature = _signature(job.company, job.title)
    candidates = session.scalars(
        select(DiscoveredJob).where(
            func.lower(DiscoveredJob.company) == job.company.lower(),
        )
    ).all()
    for candidate in candidates:
        same_signature = _signature(candidate.company, candidate.title) == signature
        same_title = normalize_title(candidate.title) == title_key
        same_location = location_key(candidate.location) == loc_key
        if same_signature or (same_title and (same_location or not loc_key or not location_key(candidate.location))):
            return candidate

    # Different employer spelling, identical title + identical official URL path.
    if len(title_key) > 8:
        by_title = session.scalars(
            select(DiscoveredJob).where(func.lower(DiscoveredJob.title) == job.title.lower())
        ).all()
        for candidate in by_title:
            if domain_of(candidate.url) == domain_of(job.url) and location_key(candidate.location) == loc_key:
                return candidate
    return None


def upsert_job(
    session: Session,
    job: RawJob,
    verification_status: str = "verified_feed",
    note: str = "",
    verification_level: str = "secondary",
) -> tuple[DiscoveredJob, bool]:
    """Insert or refresh a listing. Returns (row, created).

    ``verification_status`` tracks the listing lifecycle (verified_feed,
    verified, expired, unverified). ``verification_level`` records how
    strong the evidence is (official, public_api, secondary, page_checked,
    unverified). A feed sighting is never promoted to a deep verification.
    """
    from app.discovery.base import hash_url

    url_hash = hash_url(job.url)
    existing = session.scalar(select(DiscoveredJob).where(DiscoveredJob.url_hash == url_hash))
    if existing:
        _refresh(existing, job, verification_level)
        return existing, False

    duplicate = find_duplicate(session, job)
    if duplicate:
        _refresh(duplicate, job, verification_level, merged=True)
        if duplicate.source_key != job.source_key:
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
        verification_level=verification_level if status != "expired" else "expired",
        verification_note=status_note or f"Present in live feed ({job.source_key}).",
        verified_at=_now(),
        company_domain=domain_of(job.url),
        official_url=job.url if verification_level == "official" else "",
        raw=job.raw,
        first_seen_at=_now(),
        last_seen_at=_now(),
        is_active=status != "expired",
    )
    session.add(row)
    session.flush()
    return row, True


def _refresh(
    row: DiscoveredJob,
    job: RawJob,
    verification_level: str,
    merged: bool = False,
) -> None:
    """Update a stored listing without ever weakening its evidence level."""
    row.last_seen_at = _now()
    if row.verification_status == "expired" and not verify_deadline(job.deadline):
        # The source is advertising it again; reactivate but keep the level.
        row.is_active = True
        row.verification_status = "verified_feed"
    if len(job.description or "") > len(row.description or ""):
        row.description = job.description
    if job.salary_text and not row.salary_text:
        row.salary_text = job.salary_text
    if job.posted_at and not row.posted_at:
        row.posted_at = job.posted_at
    if job.deadline:
        row.deadline = job.deadline

    rank = {"unverified": 0, "secondary": 1, "page_checked": 2, "public_api": 2, "official": 3, "expired": 0}
    current = rank.get(row.verification_level or "unverified", 0)
    incoming = rank.get(verification_level, 0)
    if incoming > current:
        row.verification_level = verification_level
    if not merged and row.verification_status != "expired":
        row.verification_status = "verified_feed"
    row.verified_at = _now()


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
                        verification_level="secondary",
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
    job.verification_level = {
        "verified": "page_checked",
        "expired": "expired",
    }.get(job.verification_status, "unverified")
    job.verification_note = str(result["note"])
    job.http_status = result["http_status"]  # type: ignore[assignment]
    job.verified_at = _now()

    # A followed redirect can land on the employer's own page. Record it as
    # the official URL only when it left the listing host and is not another
    # aggregator. This is evidence from the live page, not a guess.
    final_url = str(result.get("final_url") or "")
    if final_url and job.verification_status != "expired":
        from app.recruitment.companies import _is_job_board_host, domain_of

        final_host = domain_of(final_url)
        listing_host = domain_of(job.url)
        if final_host and final_host != listing_host and not _is_job_board_host(final_host):
            job.official_url = final_url
            job.company_domain = final_host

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
        job.verification_status = "expired"
        job.verification_level = "expired"
        job.verification_note = f"Not seen in any feed for {days} days."
    session.flush()
    return len(stale)


def expire_deadlines(session: Session) -> int:
    """Deactivate listings whose stated deadline has passed.

    Run on every refresh so a listing cannot be reported as active after its
    own deadline, even if no feed re-observes it.
    """
    now = _now()
    rows = session.scalars(
        select(DiscoveredJob).where(
            DiscoveredJob.is_active.is_(True),
            DiscoveredJob.deadline.is_not(None),
            DiscoveredJob.deadline < now,
        )
    ).all()
    for job in rows:
        job.is_active = False
        job.verification_status = "expired"
        job.verification_level = "expired"
        job.verification_note = f"Application deadline passed ({job.deadline:%d %b %Y})."
    session.flush()
    return len(rows)
