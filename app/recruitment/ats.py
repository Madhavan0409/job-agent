"""Adapters for public applicant-tracking-system job boards.

Only public, documented endpoints are used. No login, CAPTCHA, OTP or
anti-bot bypass happens here. If a board returns an error, the caller gets
an explicit failure and the source-health report says so — a board is never
reported as successfully searched when the request failed.
"""

from __future__ import annotations

import html
import logging
import re
import time
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from urllib.parse import urlparse

from app.discovery.base import HttpClient, RawJob
from app.domain.text import clean_text, parse_datetime

log = logging.getLogger(__name__)

MAX_PAGES = 5
PAGE_LIMIT = 100
RETRIES = 2


@dataclass
class BoardResult:
    ok: bool = False
    jobs: list[RawJob] = field(default_factory=list)
    error: str = ""
    http_status: int | None = None
    pages: int = 0
    retrieved: int = 0


@dataclass(frozen=True)
class AtsBoard:
    ats: str
    token: str

    @property
    def source_key(self) -> str:
        return f"ats:{self.ats}:{self.token}"

    @property
    def display_name(self) -> str:
        words = re.split(r"[-_.]+", self.token)
        label = " ".join(w.capitalize() for w in words if w)
        return f"{label} ({self.ats} board)"


ATS_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("greenhouse", re.compile(r"(?:boards|job-boards)\.greenhouse\.io/(?:embed/job_board\?for=)?([A-Za-z0-9_-]+)", re.I)),
    ("lever", re.compile(r"jobs\.lever\.co/([A-Za-z0-9_-]+)", re.I)),
    ("ashby", re.compile(r"jobs\.ashbyhq\.com/([A-Za-z0-9_%.-]+)", re.I)),
    ("smartrecruiters", re.compile(r"(?:careers|jobs)\.smartrecruiters\.com/([A-Za-z0-9_-]+)", re.I)),
    ("workable", re.compile(r"apply\.workable\.com/([A-Za-z0-9_-]+)", re.I)),
]


def detect_ats(url: str) -> AtsBoard | None:
    """Detect an ATS board from a public URL, if the URL names one."""
    if not url:
        return None
    for ats, pattern in ATS_PATTERNS:
        match = pattern.search(url)
        if match:
            token = match.group(1).strip("/")
            if token and token not in {"embed", "job_board"}:
                return AtsBoard(ats=ats, token=token)
    return None


def _get_json(http: HttpClient, url: str, params: dict[str, Any] | None = None) -> tuple[Any, int | None, str]:
    """GET JSON with bounded retries. Returns (payload, status, error)."""
    error = ""
    for attempt in range(RETRIES + 1):
        try:
            response = http._client.get(url, params=params or {})
        except Exception as exc:  # noqa: BLE001 - network failure is data
            error = f"{type(exc).__name__}: {exc}"
        else:
            status = response.status_code
            if status == 200:
                try:
                    return response.json(), status, ""
                except ValueError:
                    return None, status, "Response was not JSON."
            if status in (401, 403, 404, 410):
                return None, status, f"HTTP {status}: board not accessible without authentication."
            if status == 429:
                error = "HTTP 429: rate limited."
            else:
                error = f"HTTP {status}."
        if attempt < RETRIES:
            time.sleep(1.5 * (attempt + 1))
    return None, None, error or "Request failed."


def _bullets(items: Any) -> str:
    if not isinstance(items, list):
        return ""
    parts: list[str] = []
    for item in items:
        if isinstance(item, dict):
            text = item.get("text") or item.get("content") or ""
            if text:
                parts.append(str(text))
        elif item:
            parts.append(str(item))
    return "\n".join(parts)


def _remote(location: str, workplace: str = "") -> bool:
    haystack = f"{location} {workplace}".lower()
    return "remote" in haystack or "anywhere" in haystack


def _greenhouse(board: AtsBoard, http: HttpClient) -> BoardResult:
    payload, status, error = _get_json(
        http, f"https://boards-api.greenhouse.io/v1/boards/{board.token}/jobs", {"content": "true"}
    )
    result = BoardResult(http_status=status)
    if not isinstance(payload, dict) or "jobs" not in payload:
        result.error = error or "Unexpected Greenhouse payload."
        return result
    jobs = payload.get("jobs") or []
    result.pages = 1
    for item in jobs:
        if not isinstance(item, dict):
            continue
        location = ((item.get("location") or {}).get("name") or "").strip()
        url = str(item.get("absolute_url") or "")
        if not url:
            continue
        result.jobs.append(
            RawJob(
                source_key=board.source_key,
                url=url,
                title=str(item.get("title") or "").strip(),
                company=board.display_name,
                description=clean_text(html.unescape(str(item.get("content") or ""))),
                location=location,
                remote=_remote(location),
                posted_at=parse_datetime(item.get("first_published") or item.get("updated_at")),
                source_job_id=str(item.get("id") or ""),
                raw={"ats": board.ats, "board": board.token, "company_from": "board_token"},
            )
        )
    result.retrieved = len(result.jobs)
    result.ok = True
    return result


def _lever(board: AtsBoard, http: HttpClient) -> BoardResult:
    payload, status, error = _get_json(
        http, f"https://api.lever.co/v0/postings/{board.token}", {"mode": "json"}
    )
    result = BoardResult(http_status=status)
    if not isinstance(payload, list):
        result.error = error or "Unexpected Lever payload."
        return result
    result.pages = 1
    for item in payload:
        if not isinstance(item, dict):
            continue
        categories = item.get("categories") or {}
        location = str(categories.get("location") or "")
        url = str(item.get("hostedUrl") or item.get("applyUrl") or "")
        if not url:
            continue
        description = str(item.get("descriptionPlain") or "")
        description += "\n" + _bullets(item.get("lists"))
        result.jobs.append(
            RawJob(
                source_key=board.source_key,
                url=url,
                title=str(item.get("text") or "").strip(),
                company=board.display_name,
                description=clean_text(description),
                location=location,
                remote=_remote(location, str(item.get("workplaceType") or "")),
                employment_type=str(categories.get("commitment") or ""),
                posted_at=parse_datetime(item.get("createdAt")),
                source_job_id=str(item.get("id") or ""),
                raw={"ats": board.ats, "board": board.token, "company_from": "board_token"},
            )
        )
    result.retrieved = len(result.jobs)
    result.ok = True
    return result


def _ashby(board: AtsBoard, http: HttpClient) -> BoardResult:
    payload, status, error = _get_json(
        http, f"https://api.ashbyhq.com/posting-api/job-board/{board.token}"
    )
    result = BoardResult(http_status=status)
    if not isinstance(payload, dict) or "jobs" not in payload:
        result.error = error or "Unexpected Ashby payload."
        return result
    result.pages = 1
    for item in payload.get("jobs") or []:
        if not isinstance(item, dict) or item.get("isListed") is False:
            continue
        location = str(item.get("location") or "")
        url = str(item.get("jobUrl") or "")
        if not url:
            continue
        result.jobs.append(
            RawJob(
                source_key=board.source_key,
                url=url,
                title=str(item.get("title") or "").strip(),
                company=board.display_name,
                description=clean_text(str(item.get("descriptionHtml") or item.get("descriptionPlain") or "")),
                location=location,
                remote=_remote(location, str(item.get("workplaceType") or "")),
                employment_type=str(item.get("employmentType") or ""),
                posted_at=parse_datetime(item.get("publishedAt")),
                source_job_id=str(item.get("id") or ""),
                raw={"ats": board.ats, "board": board.token, "company_from": "board_token"},
            )
        )
    result.retrieved = len(result.jobs)
    result.ok = True
    return result


def _smartrecruiters(board: AtsBoard, http: HttpClient) -> BoardResult:
    result = BoardResult()
    for page in range(MAX_PAGES):
        payload, status, error = _get_json(
            http,
            f"https://api.smartrecruiters.com/v1/companies/{board.token}/postings",
            {"limit": PAGE_LIMIT, "offset": page * PAGE_LIMIT},
        )
        result.http_status = status
        if not isinstance(payload, dict) or "content" not in payload:
            if page == 0:
                result.error = error or "Unexpected SmartRecruiters payload."
                return result
            break
        items = payload.get("content") or []
        result.pages += 1
        for item in items:
            if not isinstance(item, dict):
                continue
            loc = item.get("location") or {}
            location = ", ".join(
                part for part in (loc.get("city"), loc.get("region"), loc.get("country")) if part
            )
            url = str(item.get("ref") or "")
            if not url and item.get("id"):
                url = f"https://jobs.smartrecruiters.com/{board.token}/{item['id']}"
            if not url:
                continue
            company = ((item.get("company") or {}).get("name") or board.display_name)
            result.jobs.append(
                RawJob(
                    source_key=board.source_key,
                    url=url,
                    title=str(item.get("name") or "").strip(),
                    company=str(company),
                    description=clean_text(str(item.get("jobAd") or "")),
                    location=location,
                    remote=_remote(location, str(item.get("typeOfEmployment") or "")),
                    employment_type=str(item.get("typeOfEmployment") or ""),
                    posted_at=parse_datetime(item.get("releasedDate")),
                    source_job_id=str(item.get("id") or ""),
                    raw={"ats": board.ats, "board": board.token},
                )
            )
        total = payload.get("totalFound")
        if total is not None and (page + 1) * PAGE_LIMIT >= int(total):
            break
        if len(items) < PAGE_LIMIT:
            break
    result.retrieved = len(result.jobs)
    result.ok = True
    return result


def _workable(board: AtsBoard, http: HttpClient) -> BoardResult:
    payload, status, error = _get_json(
        http,
        f"https://apply.workable.com/api/v1/widget/accounts/{board.token}",
        {"details": "true"},
    )
    result = BoardResult(http_status=status)
    if not isinstance(payload, dict) or "jobs" not in payload:
        result.error = error or "Unexpected Workable payload."
        return result
    result.pages = 1
    for item in payload.get("jobs") or []:
        if not isinstance(item, dict):
            continue
        loc = item.get("location") or {}
        location = ", ".join(
            part for part in (loc.get("city"), loc.get("region"), loc.get("country")) if isinstance(part, str)
        )
        url = str(item.get("url") or item.get("shortlink") or "")
        if not url:
            continue
        result.jobs.append(
            RawJob(
                source_key=board.source_key,
                url=url,
                title=str(item.get("title") or "").strip(),
                company=str(item.get("company") or board.display_name),
                description=clean_text(str(item.get("description") or "")),
                location=location,
                remote=_remote(location, str(item.get("workplace") or "")),
                employment_type=str(item.get("employment_type") or ""),
                posted_at=parse_datetime(item.get("published_on")),
                source_job_id=str(item.get("shortcode") or item.get("id") or ""),
                raw={"ats": board.ats, "board": board.token},
            )
        )
    result.retrieved = len(result.jobs)
    result.ok = True
    return result


FETCHERS = {
    "greenhouse": _greenhouse,
    "lever": _lever,
    "ashby": _ashby,
    "smartrecruiters": _smartrecruiters,
    "workable": _workable,
}


def fetch_board(board: AtsBoard, http: HttpClient) -> BoardResult:
    fetcher = FETCHERS.get(board.ats)
    if fetcher is None:
        return BoardResult(error=f"Unsupported ATS '{board.ats}'.")
    try:
        return fetcher(board, http)
    except Exception as exc:  # noqa: BLE001 - never let one board kill a search
        log.exception("ATS board %s failed", board)
        return BoardResult(error=f"{type(exc).__name__}: {exc}")


def board_from_url(url: str) -> AtsBoard | None:
    return detect_ats(url)


def host_matches(url: str, token: str) -> bool:
    return urlparse(url).netloc.lower().endswith(f"{token.lower()}.com")
