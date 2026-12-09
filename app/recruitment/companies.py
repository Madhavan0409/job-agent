"""Company discovery from real evidence.

Employers are only registered when we have a URL that proves they exist:

* a job URL on the employer's own domain, or
* an ATS board URL found on a public careers page.

Domains are never guessed from a company name. Careers pages are probed
politely through :class:`app.discovery.base.HttpClient`, which applies the
configured rate limit, timeout and ``robots.txt`` policy.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Company
from app.discovery.base import HttpClient, RawJob, domain_of
from app.recruitment.ats import AtsBoard, detect_ats

log = logging.getLogger(__name__)

# Aggregators and social sites are job sources, not employers, so probing
# them for a careers page would be meaningless. Matching is by brand label so
# country variants such as arbeitnow.nl and www.jobicy.com are skipped too.
JOB_BOARD_BRANDS = {
    "remotive",
    "jobicy",
    "himalayas",
    "arbeitnow",
    "weworkremotely",
    "adzuna",
    "jooble",
    "linkedin",
    "naukri",
    "indeed",
    "internshala",
    "wellfound",
    "foundit",
    "glassdoor",
    "monster",
    "shine",
    "timesjobs",
    "cutshort",
    "instahyre",
    "ycombinator",
    "workatastartup",
    "simplyhired",
    "apna",
    "ziprecruiter",
}


def _is_job_board_host(host: str) -> bool:
    labels = host.lower().removeprefix("www.").split(".")
    return any(label in JOB_BOARD_BRANDS for label in labels)

CAREERS_PATHS = ("/careers", "/jobs", "/careers/", "/company/careers", "/about/careers", "/en/careers")
ATS_LINK_RE = re.compile(
    r"https?://(?:boards|job-boards)\.greenhouse\.io/[A-Za-z0-9_-]+"
    r"|https?://jobs\.lever\.co/[A-Za-z0-9_-]+"
    r"|https?://jobs\.ashbyhq\.com/[A-Za-z0-9_%.-]+"
    r"|https?://(?:careers|jobs)\.smartrecruiters\.com/[A-Za-z0-9_-]+"
    r"|https?://apply\.workable\.com/[A-Za-z0-9_-]+",
    re.I,
)


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


@dataclass
class DiscoveryHealth:
    key: str
    query: str = "company discovery"
    success: bool = False
    retrieved: int = 0
    new_companies: int = 0
    boards_found: int = 0
    errors: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "source": self.key,
            "query": self.query,
            "success": self.success,
            "retrieved": self.retrieved,
            "new": self.new_companies,
            "boards_found": self.boards_found,
            "errors": self.errors,
        }


def _upsert_company(
    session: Session,
    *,
    name: str = "",
    domain: str = "",
    careers_url: str = "",
    board: AtsBoard | None = None,
    source_url: str = "",
    discovered_from: str = "",
    status: str = "discovered",
) -> tuple[Company, bool]:
    row: Company | None = None
    if board is not None:
        row = session.scalar(
            select(Company).where(Company.ats_type == board.ats, Company.ats_token == board.token)
        )
    if row is None and domain:
        row = session.scalar(select(Company).where(Company.domain == domain))
    created = row is None
    if row is None:
        row = Company(domain=domain, ats_type=board.ats if board else "", ats_token=board.token if board else "")
        session.add(row)
    if name:
        row.name = name
    if domain:
        row.domain = domain
    if careers_url:
        row.careers_url = careers_url
    if board is not None:
        row.ats_type = board.ats
        row.ats_token = board.token
    if source_url:
        row.source_url = source_url
    if discovered_from:
        row.discovered_from = discovered_from
    row.status = status
    session.flush()
    return row, created


def _candidate_hosts(jobs: Iterable[RawJob]) -> dict[str, str]:
    """Map employer host -> a sample URL, skipping aggregators."""
    hosts: dict[str, str] = {}
    for job in jobs:
        host = domain_of(job.url)
        if not host or _is_job_board_host(host):
            continue
        hosts.setdefault(host, job.url)
    return hosts


def discover_from_jobs(
    session: Session,
    jobs: Iterable[RawJob],
    http: HttpClient,
    *,
    probe_careers: bool = True,
    max_hosts: int = 12,
) -> list[DiscoveryHealth]:
    """Register companies named by real job URLs and their ATS boards.

    Returns one health record per host examined, so the report can state
    exactly which employers were checked and what happened.
    """
    health: list[DiscoveryHealth] = []
    hosts = _candidate_hosts(jobs)
    for host, sample in list(hosts.items())[:max_hosts]:
        record = DiscoveryHealth(key=host)
        board = detect_ats(sample)
        if board is not None:
            _upsert_company(
                session,
                domain=board_domain(board),
                board=board,
                source_url=sample,
                discovered_from="job_url",
                status="board_known",
            )
            record.success = True
            record.retrieved = 1
            record.boards_found = 1
            health.append(record)
            continue

        _upsert_company(
            session,
            name=host.split(".")[0].replace("-", " ").title(),
            domain=host,
            source_url=sample,
            discovered_from="job_url",
            status="careers_unknown",
        )
        record.success = True
        record.retrieved = 1

        if probe_careers:
            found = probe_careers_page(host, http)
            if found is None:
                record.errors.append("No public careers page responded.")
                record.success = False
            else:
                careers_url, board = found
                _upsert_company(
                    session,
                    domain=host,
                    careers_url=careers_url,
                    board=board,
                    source_url=careers_url,
                    discovered_from="careers_page",
                    status="careers_found" if board else "careers_found_no_ats",
                )
                record.boards_found = int(board is not None)
        health.append(record)
    return health


def discover_from_listing_pages(
    session: Session,
    jobs: Iterable[RawJob],
    http: HttpClient,
    *,
    max_pages: int = 8,
) -> list[DiscoveryHealth]:
    """Read a few job pages and register any ATS board they link to."""
    health: list[DiscoveryHealth] = []
    seen: set[str] = set()
    seen_companies: set[str] = set()
    for job in jobs:
        if len(seen) >= max_pages:
            break
        if not job.url or job.url in seen or detect_ats(job.url) is not None:
            continue
        company_key = (job.company or "").strip().lower()
        if company_key:
            if company_key in seen_companies:
                continue
            seen_companies.add(company_key)
        seen.add(job.url)
        record = DiscoveryHealth(key=f"{job.company or domain_of(job.url) or 'listing'} page")
        response = http.get(job.url)
        if response is None or response.status_code >= 400:
            record.errors.append("Listing page could not be fetched.")
            health.append(record.as_dict())
            continue
        html = response.text[: http.max_bytes]
        boards: list[AtsBoard] = []
        tokens: set[str] = set()
        for match in ATS_LINK_RE.finditer(html):
            board = detect_ats(match.group(0))
            if board is not None and board.source_key not in tokens:
                tokens.add(board.source_key)
                boards.append(board)
        record.success = True
        record.retrieved = 1
        record.boards_found = len(boards)
        if not boards:
            record.errors.append("No ATS board link found on the listing page.")
        for board in boards:
            _upsert_company(
                session,
                domain=board_domain(board),
                board=board,
                source_url=job.url,
                discovered_from="listing_page",
                status="board_known",
            )
        health.append(record.as_dict())
    return health


def board_domain(board: AtsBoard) -> str:
    return {
        "greenhouse": "greenhouse.io",
        "lever": "lever.co",
        "ashby": "ashbyhq.com",
        "smartrecruiters": "smartrecruiters.com",
        "workable": "workable.com",
    }.get(board.ats, "")


def probe_careers_page(host: str, http: HttpClient) -> tuple[str, AtsBoard | None] | None:
    """Fetch the first reachable careers page and look for an ATS board.

    Returns ``None`` when no page could be read (network error, robots.txt,
    non-200). A reachable page without an ATS link returns the page and
    ``None`` rather than an invented board.
    """
    for path in CAREERS_PATHS:
        url = f"https://{host}{path}"
        response = http.get(url)
        if response is None or response.status_code >= 400:
            continue
        html = response.text[: http.max_bytes]
        if len(html) < 200:
            continue
        match = ATS_LINK_RE.search(html)
        board = detect_ats(match.group(0)) if match else None
        return str(response.url), board
    return None


def companies_ready_for_boards(session: Session, limit: int = 20) -> list[AtsBoard]:
    rows = session.scalars(
        select(Company).where(Company.ats_type != "", Company.ats_token != "").limit(limit)
    ).all()
    return [AtsBoard(ats=row.ats_type, token=row.ats_token) for row in rows]


def mark_company_run(session: Session, board: AtsBoard, *, jobs_seen: int, error: str = "") -> None:
    row = session.scalar(
        select(Company).where(Company.ats_type == board.ats, Company.ats_token == board.token)
    )
    if row is None:
        return
    row.last_checked_at = _now()
    row.last_error = error[:500]
    row.jobs_seen = max(row.jobs_seen or 0, jobs_seen)
    if error:
        row.status = "board_error"
    elif jobs_seen:
        row.status = "board_ok"
    session.flush()
