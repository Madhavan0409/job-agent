"""Orchestrated recruitment search.

Pipeline: parse request → query public feeds and ATS boards → discover
employers from real URLs → deduplicate → verify → score → prepare drafts →
build the grouped report.

Every stage reports what it actually retrieved. A failed request is a
failure, never an empty success.
"""

from __future__ import annotations

import logging
import re
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db.models import DiscoveredJob, SearchRun
from app.discovery.base import HttpClient, RawJob
from app.discovery.feeds import build_adapters
from app.discovery.service import (
    expire_deadlines,
    expire_stale,
    sync_sources,
    upsert_job,
)
from app.domain.matching import run_matching
from app.domain.profile import Profile, load_profile, sync_profile_to_db
from app.domain.text import normalize
from app.recruitment.ats import AtsBoard, BoardResult, detect_ats, fetch_board
from app.recruitment.companies import (
    companies_ready_for_boards,
    discover_from_jobs,
    discover_from_listing_pages,
    mark_company_run,
)
from app.recruitment.query import GENERIC_TITLE_TOKENS, SearchRequest
from app.recruitment.report import Shortlist, build_shortlist

log = logging.getLogger(__name__)

CACHE_TTL_SECONDS = 600
_CACHE: dict[str, tuple[float, list[RawJob]]] = {}

UNPAID_MARKERS = ("unpaid", "no stipend", "without stipend", "equity only")


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


@dataclass
class SearchOptions:
    verify_top: int = 6
    probe_careers: bool = True
    include_feeds: bool = True
    include_boards: bool = True
    include_web: bool = True
    max_web_queries: int = 4
    prepare: bool = True
    prepare_limit: int = 5
    dry_run: bool = True
    max_hosts: int = 8


@dataclass
class FeedHealth:
    source: str
    query: str
    success: bool = False
    retrieved: int = 0
    new: int = 0
    duplicates: int = 0
    relevant: int = 0
    verified: int = 0
    errors: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "query": self.query,
            "success": self.success,
            "retrieved": self.retrieved,
            "new": self.new,
            "duplicates": self.duplicates,
            "relevant": self.relevant,
            "verified": self.verified,
            "errors": self.errors,
        }


def _employment_kind(raw: RawJob) -> str:
    text = normalize(f"{raw.employment_type} {raw.title} {raw.description[:400]}")
    if re.search(r"\bintern(?:ship)?s?\b", text):
        return "internship"
    if re.search(r"\btrainee\b|\bgraduate programme\b|\bgraduate program\b", text):
        return "trainee"
    if re.search(r"\bpart[\s-]?time\b", text):
        return "part_time"
    if re.search(r"\bcontract(?:or)?\b|\bfreelance\b", text):
        return "contract"
    if re.search(r"\bfull[\s-]?time\b|\bpermanent\b", text):
        return "full_time"
    return ""


def _work_mode(raw: RawJob) -> str:
    text = normalize(f"{raw.location} {raw.employment_type} {raw.description[:600]}")
    if "hybrid" in text:
        return "hybrid"
    if "remote" in text or "work from home" in text or "wfh" in text:
        return "remote"
    if "on-site" in text or "onsite" in text or "in-office" in text:
        return "on_site"
    return "unknown"


def _salary_lpa(raw: RawJob) -> float | None:
    import re

    text = normalize(raw.salary_text)
    match = re.search(r"(\d+(?:\.\d+)?)\s*(?:lpa|lakhs?|l\b)", text)
    if match:
        return float(match.group(1))
    return None


GENERIC_ROLE_TOKENS = GENERIC_TITLE_TOKENS

SENIOR_TITLE_RE = re.compile(
    r"\b(?:senior|sr\.?|lead|staff|principal|architect|head|manager|director|vp|chief|distinguished)\b",
    re.I,
)


def _title_relevance(title: str, request: SearchRequest) -> bool:
    if request.matches_title(title):
        return True
    plan = request.role_plan
    from app.domain.text import contains_any

    specific = [kw for kw in plan.keywords if kw not in GENERIC_ROLE_TOKENS]
    return bool(specific) and bool(contains_any(title, specific))


def _matches_request(raw: RawJob, request: SearchRequest) -> tuple[bool, str]:
    """Return (relevant, reason when not relevant)."""
    title = raw.title or ""

    senior = bool(SENIOR_TITLE_RE.search(title))
    if senior and request.experience in {"fresher", "fresher_2"}:
        return False, "seniority"

    if not _title_relevance(title, request):
        return False, "role"

    if not request.matches_location(raw.location, _work_mode(raw)):
        return False, "location"

    kind = _employment_kind(raw)
    if request.employment and kind:
        wanted = set(request.employment)
        if kind == "trainee":
            if not ({"internship", "full_time"} & wanted):
                return False, "employment"
        elif kind not in wanted:
            return False, "employment"

    if raw.posted_at and raw.posted_at < _now() - timedelta(days=request.freshness_days):
        return False, "stale"
    if raw.deadline and raw.deadline < _now():
        return False, "deadline"

    salary = _salary_lpa(raw)
    if request.salary_min is not None and salary is not None and salary < request.salary_min:
        return False, "salary"
    if request.paid_only:
        haystack = normalize(f"{raw.salary_text} {raw.description[:600]}")
        if any(marker in haystack for marker in UNPAID_MARKERS):
            return False, "unpaid"
    return True, ""


def _job_matches_request(job: DiscoveredJob, request: SearchRequest) -> bool:
    """Apply the request's relevance rules to a stored listing."""
    if not job.title:
        return False
    if SENIOR_TITLE_RE.search(job.title) and request.experience in {"fresher", "fresher_2"}:
        return False
    if not _title_relevance(job.title, request):
        return False
    if not request.matches_location(job.location or "", job.work_mode or ""):
        return False
    kind = job.employment_kind or ""
    if request.employment and kind:
        wanted = set(request.employment)
        if kind == "trainee":
            if not ({"internship", "full_time"} & wanted):
                return False
        elif kind not in wanted:
            return False
    if request.paid_only:
        haystack = normalize(f"{job.salary_text or ''} {(job.description or '')[:600]}")
        if any(marker in haystack for marker in UNPAID_MARKERS):
            return False
    return True


def _cached_fetch(key: str, adapter: Any) -> list[RawJob]:
    cached = _CACHE.get(key)
    if cached and (time.monotonic() - cached[0]) < CACHE_TTL_SECONDS:
        return list(cached[1])
    jobs = adapter.fetch()
    _CACHE[key] = (time.monotonic(), list(jobs))
    return list(jobs)


def clear_cache() -> None:
    _CACHE.clear()


def _persist_raw(
    session: Session,
    raw: RawJob,
    request: SearchRequest,
    verification_level: str,
) -> tuple[DiscoveredJob, bool, bool]:
    """Persist one listing. Returns (row, created, duplicate_of_existing)."""
    row, created = upsert_job(
        session,
        raw,
        verification_status="verified_feed" if verification_level == "secondary" else "verified",
        note=(
            f"Seen on public ATS board ({raw.source_key})."
            if verification_level == "official"
            else f"Present in public feed ({raw.source_key})."
        ),
        verification_level=verification_level,
    )
    row.search_query = row.search_query or request.role
    row.work_mode = _work_mode(raw) if raw.location else row.work_mode
    row.employment_kind = _employment_kind(raw) or row.employment_kind
    return row, created, not created


def _score_scope(session: Session, job_ids: list[int]) -> dict[str, Any]:
    if not job_ids:
        return {"scored": 0}
    profile = load_profile()
    profile_row = sync_profile_to_db(session, profile, get_settings())
    session.flush()
    return run_matching(
        session,
        profile_row,
        profile,
        settings=get_settings(),
        use_llm=False,
        only_job_ids=job_ids,
    )


def _prepare_top(
    session: Session,
    request: SearchRequest,
    settings: Settings,
    options: SearchOptions,
    job_ids: list[int] | None = None,
) -> list[dict[str, Any]]:
    """Create resume/cover/answers drafts and approval items; never submits."""
    if not options.prepare:
        return []
    from app.db.models import JobApplication, JobMatchScore
    from app.pipeline import RunOptions, _prepare_one

    profile = load_profile(settings)
    profile_row = sync_profile_to_db(session, profile, settings)
    session.flush()

    stmt = (
        select(DiscoveredJob, JobMatchScore)
        .join(JobMatchScore, JobMatchScore.job_id == DiscoveredJob.id)
        .outerjoin(JobApplication, JobApplication.job_id == DiscoveredJob.id)
        .where(
            DiscoveredJob.is_active.is_(True),
            DiscoveredJob.dismissed_by_user.is_(False),
            JobMatchScore.profile_id == profile_row.id,
            JobMatchScore.eligibility != "rejected",
            JobMatchScore.verdict != "NOT ELIGIBLE",
            JobApplication.id.is_(None),
        )
        .order_by(JobMatchScore.total_score.desc())
        .limit(options.prepare_limit)
    )
    if job_ids is not None:
        stmt = stmt.where(DiscoveredJob.id.in_(job_ids))
    outcomes: list[dict[str, Any]] = []
    run_options = RunOptions(dry_run=True, prepare=True, render_pdf=False, verify_top=0)
    for job, score in session.execute(stmt).all():
        try:
            outcome = _prepare_one(
                session, job, score, profile, profile_row.id, settings, run_options, 0
            )
        except Exception as exc:  # noqa: BLE001 - one job must not stop the run
            session.rollback()
            outcomes.append({"job_id": job.id, "status": "error", "error": str(exc)})
            continue
        outcome["job_id"] = job.id
        outcome["title"] = job.title
        outcome["company"] = job.company
        outcomes.append(outcome)
    return outcomes


def _notify_strong_matches(shortlist: Shortlist) -> None:
    """Immediate Telegram alert for eligible fresher roles (deduplicated by URL)."""
    from app.notifications.telegram import is_configured, notify_new_job

    if not is_configured():
        return
    for record in shortlist.grouped.get("A. Eligible fresher roles", []):
        score = record.score.total_score if record.score else 0.0
        notify_new_job(
            record.job.title,
            record.job.company,
            record.job.location,
            record.job.url,
            score,
        )


def _manual_links(settings: Settings, request: SearchRequest) -> list[dict[str, str]]:
    cfg = settings.sources.get("manual_search") or {}
    if not cfg.get("enabled", True):
        return []
    slug = "-".join(request.role.lower().split())
    query = request.role.replace(" ", "+")
    links: list[dict[str, str]] = []
    for item in cfg.get("links") or []:
        template = str(item.get("url") or "")
        if not template:
            continue
        links.append(
            {
                "key": str(item.get("key") or ""),
                "name": str(item.get("name") or item.get("key") or ""),
                "note": str(item.get("note") or "Manual review."),
                "url": template.replace("{slug}", slug).replace("{query}", query),
            }
        )
    return links


def run_search(
    session: Session,
    request: SearchRequest,
    settings: Settings | None = None,
    options: SearchOptions | None = None,
    *,
    http: HttpClient | None = None,
    adapters: Iterable[Any] | None = None,
) -> dict[str, Any]:
    settings = settings or get_settings()
    options = options or SearchOptions()

    run = SearchRun(
        role=request.role,
        location=request.location,
        experience=request.experience,
        employment=",".join(request.employment),
        work_mode=request.work_mode,
        salary_min=request.salary_min,
        freshness_days=request.freshness_days,
        limit_count=request.limit,
        status="running",
        started_at=_now(),
    )
    session.add(run)
    session.flush()

    health: list[dict[str, Any]] = []
    job_ids: list[tuple[int, str]] = []  # (id, source key)
    notes: list[str] = []
    owns_http = http is None
    http = http or HttpClient(settings)
    started = time.monotonic()

    try:
        sync_sources(session, settings)
        expire_deadlines(session)
        expire_stale(session, settings)

        all_raw: list[RawJob] = []
        raw_by_source: dict[str, list[RawJob]] = {}

        # -- public feeds -------------------------------------------------
        if options.include_feeds:
            feed_adapters = list(adapters) if adapters is not None else build_adapters(settings, http)
            for adapter in feed_adapters:
                record = FeedHealth(source=adapter.key, query=request.role)
                for attr, value in (
                    ("query", request.role),
                    ("location", request.location),
                    ("freshness_days", request.freshness_days),
                ):
                    if hasattr(adapter, attr):
                        setattr(adapter, attr, value)
                cache_key = f"{adapter.key}:{request.role}:{request.location}:{request.freshness_days}"
                try:
                    raw_jobs = _cached_fetch(cache_key, adapter)
                except Exception as exc:  # noqa: BLE001 - a source may fail
                    log.exception("Feed %s failed", adapter.key)
                    record.errors.append(f"{type(exc).__name__}: {exc}")
                    health.append(record.as_dict())
                    continue

                record.success = True
                record.retrieved = len(raw_jobs)
                raw_by_source[adapter.key] = raw_jobs
                all_raw.extend(raw_jobs)

                relevant: list[RawJob] = []
                for raw in raw_jobs:
                    ok, reason = _matches_request(raw, request)
                    if not ok:
                        if reason == "stale":
                            record.errors.append("Some listings were older than the freshness window.")
                        continue
                    relevant.append(raw)

                record.relevant = len(relevant)
                for raw in relevant:
                    try:
                        _row, created, _dup = _persist_raw(
                            session, raw, request, verification_level="secondary"
                        )
                    except Exception as exc:  # noqa: BLE001
                        session.rollback()
                        record.errors.append(f"upsert: {exc}")
                        continue
                    record.new += int(created)
                    record.duplicates += int(not created)
                record.errors = list(dict.fromkeys(record.errors))
                health.append(record.as_dict())

        # -- independent web discovery (optional SearXNG) ----------------
        if options.include_web:
            from app.recruitment import websearch

            web = websearch.discover(
                session, request, http, max_queries=options.max_web_queries
            )
            web_record = FeedHealth(source="web_search", query=request.role)
            if not web.configured:
                web_record.errors.append(
                    web.errors[0] if web.errors else "SEARXNG_URL is not configured."
                )
            else:
                web_record.success = web.ok
                web_record.retrieved = web.hits
                web_record.errors.extend(web.errors)
                for raw in web.jobs:
                    ok, _reason = _matches_request(raw, request)
                    if not ok:
                        continue
                    try:
                        _row, created, _dup = _persist_raw(
                            session, raw, request, verification_level="official"
                        )
                    except Exception as exc:  # noqa: BLE001
                        session.rollback()
                        web_record.errors.append(f"upsert: {exc}")
                        continue
                    web_record.new += int(created)
                    web_record.duplicates += int(not created)
                    all_raw.append(raw)
            web_record.errors = list(dict.fromkeys(web_record.errors))
            health.append(web_record.as_dict())

        # -- employer discovery ------------------------------------------
        raw_pool = list(all_raw)
        companies = discover_from_jobs(
            session,
            raw_pool,
            http,
            probe_careers=options.probe_careers,
            max_hosts=options.max_hosts,
        )
        for item in companies:
            item.query = f"company discovery for {request.role}"
            health.append(item.as_dict())

        # -- employers linked from the listing pages ---------------------
        for item in discover_from_listing_pages(
            session, raw_pool, http, max_pages=options.max_hosts
        ):
            item["query"] = f"careers discovery for {request.role}"
            health.append(item)

        # -- official ATS boards -----------------------------------------
        boards: dict[str, AtsBoard] = {}
        for raw in raw_pool:
            board = detect_ats(raw.url)
            if board is not None:
                boards[board.source_key] = board
        for board in companies_ready_for_boards(session, limit=20):
            boards.setdefault(board.source_key, board)

        if options.include_boards:
            for board in list(boards.values())[:20]:
                record = FeedHealth(source=board.source_key, query=request.role)
                result: BoardResult = fetch_board(board, http)
                mark_company_run(
                    session,
                    board,
                    jobs_seen=len(result.jobs),
                    error=result.error if not result.ok else "",
                )
                if not result.ok:
                    record.errors.append(result.error or "Board fetch failed.")
                    health.append(record.as_dict())
                    continue
                record.success = True
                record.retrieved = result.retrieved
                relevant = [raw for raw in result.jobs if _matches_request(raw, request)[0]]
                record.relevant = len(relevant)
                for raw in relevant:
                    try:
                        _row, created, _dup = _persist_raw(
                            session, raw, request, verification_level="official"
                        )
                    except Exception as exc:  # noqa: BLE001
                        session.rollback()
                        record.errors.append(f"upsert: {exc}")
                        continue
                    record.new += int(created)
                    record.duplicates += int(not created)
                health.append(record.as_dict())

        session.flush()

        # -- collect the jobs touched by this search ---------------------
        touched = session.scalars(
            select(DiscoveredJob).where(
                DiscoveredJob.first_seen_at >= run.started_at - timedelta(minutes=1)
            )
        ).all()
        scope_ids = {job.id for job in touched}
        # Also include clearly relevant listings seen before that match the
        # role plan, so a repeated search still reports them.
        for job in session.scalars(select(DiscoveredJob).where(DiscoveredJob.is_active.is_(True))).all():
            if _job_matches_request(job, request):
                scope_ids.add(job.id)
        ordered_ids = sorted(scope_ids)

        # -- verification -------------------------------------------------
        verified = 0
        ranked = sorted(
            (session.get(DiscoveredJob, job_id) for job_id in ordered_ids),
            key=lambda job: (
                job is not None
                and request.matches_title(job.title)
                and (job.verification_level or "unverified") == "secondary"
            ),
            reverse=True,
        )
        from app.discovery.service import deep_verify

        for job in ranked:
            if job is None or verified >= options.verify_top:
                break
            if (job.verification_level or "unverified") != "secondary":
                continue
            if not request.matches_title(job.title):
                continue
            deep_verify(session, job, http=http)
            verified += 1
            for row in health:
                if row.get("success") and row.get("source") == job.source_key:
                    row["verified"] = int(row.get("verified", 0)) + 1

        # -- scoring and report ------------------------------------------
        score_stats = _score_scope(session, ordered_ids)
        session.flush()

        jobs = [
            job
            for job in (session.get(DiscoveredJob, job_id) for job_id in ordered_ids)
            if job is not None
            and job.is_active
            and not job.dismissed_by_user
            and _job_matches_request(job, request)
        ]
        # Trim to the request limit, preferring recent and relevant listings.
        jobs.sort(
            key=lambda job: (
                bool(request.matches_title(job.title)),
                job.last_seen_at or job.first_seen_at or _now(),
            ),
            reverse=True,
        )
        jobs = jobs[: max(request.limit, 1) * 2]

        max_years = float(
            (settings.preferences.get("eligibility") or {}).get("max_required_experience_years", 2)
        )
        manual_links = _manual_links(settings, request)
        shortlist: Shortlist = build_shortlist(
            jobs,
            request=request.as_dict(),
            max_years=max_years,
            source_health=health,
            manual_links=manual_links,
            stats={
                "sources_queried": len(health),
                "sources_ok": sum(1 for row in health if row.get("success")),
                "retrieved": sum(int(row.get("retrieved") or 0) for row in health),
                "new": sum(int(row.get("new") or 0) for row in health),
                "duplicates": sum(int(row.get("duplicates") or 0) for row in health),
                "relevant": sum(int(row.get("relevant") or 0) for row in health),
                "verified": sum(int(row.get("verified") or 0) for row in health),
                "scored": score_stats.get("scored", 0),
                "source_health": health,
                "manual_links": manual_links,
            },
        )

        if not shortlist.grouped.get("A. Eligible fresher roles") and not shortlist.grouped.get(
            "B. Paid internships"
        ):
            notes.append(
                "No eligible fresher role or paid internship matched this request. "
                "The report lists potentially eligible roles and the reasons others failed."
            )
        shortlist.notes = notes

        _notify_strong_matches(shortlist)

        preparation = _prepare_top(
            session, request, settings, options, job_ids=[job.id for job in jobs]
        )
        if preparation:
            shortlist.stats["prepared"] = len(
                [item for item in preparation if item.get("status") != "error"]
            )
            shortlist.stats["preparation"] = preparation

        report_dir = settings.logs_dir / "reports"
        report_dir.mkdir(parents=True, exist_ok=True)
        report_path = report_dir / f"search-{run.id}-{datetime.now():%Y%m%d-%H%M%S}.md"
        report_path.write_text(shortlist.markdown(), encoding="utf-8")

        run.status = "finished"
        run.finished_at = _now()
        run.stats = shortlist.stats
        run.report_path = str(report_path)
        session.flush()

        return {
            "ok": True,
            "run_id": run.id,
            "dry_run": options.dry_run,
            "report_path": str(report_path),
            "stats": shortlist.stats,
            "shortlist": shortlist,
            "duration_seconds": round(time.monotonic() - started, 1),
        }

    except Exception as exc:  # noqa: BLE001 - record the failure truthfully
        log.exception("Search run failed")
        run.status = "failed"
        run.error = f"{type(exc).__name__}: {exc}"[:1000]
        run.finished_at = _now()
        session.flush()
        raise
    finally:
        if owns_http:
            http.close()


def report_path_for(session: Session, run_id: int) -> Path | None:
    run = session.get(SearchRun, run_id)
    if run is None or not run.report_path:
        return None
    return Path(run.report_path)
