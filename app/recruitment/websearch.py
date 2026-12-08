"""Independent web discovery through a free, self-hosted search engine.

SearXNG is optional and self-hostable; no paid API is required. When
``SEARXNG_URL`` is not set the source is reported as *not configured* and
nothing is claimed to have been searched. Search results are only used to
find employer sites and ATS boards - job text always comes from the
official board or career page afterwards.

No CAPTCHA, login or anti-bot protection is bypassed, and the configured
search instance is used through its public JSON API.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass, field

from app.discovery.base import HttpClient, RawJob
from app.recruitment.ats import AtsBoard, detect_ats, fetch_board
from app.recruitment.companies import _is_job_board_host, domain_of
from app.recruitment.query import SearchRequest

log = logging.getLogger(__name__)


@dataclass
class SearchHit:
    title: str = ""
    url: str = ""
    snippet: str = ""


@dataclass
class WebDiscovery:
    configured: bool = False
    ok: bool = False
    hits: int = 0
    jobs: list[RawJob] = field(default_factory=list)
    boards: list[str] = field(default_factory=list)
    leads: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def searxng_url() -> str:
    return os.environ.get("SEARXNG_URL", "").strip().rstrip("/")


def is_configured() -> bool:
    return bool(searxng_url())


def search_searxng(query: str, http: HttpClient, limit: int = 10) -> list[SearchHit]:
    base = searxng_url()
    if not base:
        raise RuntimeError("SEARXNG_URL is not configured.")
    payload = http.get_json(
        f"{base}/search",
        {"q": query, "format": "json", "categories": "general", "language": "en"},
    )
    if payload is None:
        raise RuntimeError("SearXNG returned no data (not running, blocked or non-JSON).")
    hits: list[SearchHit] = []
    for item in (payload.get("results") or [])[:limit]:
        url = str(item.get("url") or "")
        if url.startswith("http"):
            hits.append(
                SearchHit(
                    title=str(item.get("title") or ""),
                    url=url,
                    snippet=str(item.get("content") or ""),
                )
            )
    return hits


def discovery_queries(request: SearchRequest, max_queries: int = 6) -> list[str]:
    """Search phrases for this request: role variations x place x level."""
    role = request.role or "AI Engineer"
    location = request.location or "India"
    titles = [title for title in request.role_plan.title_patterns if " " in title][:2]
    variants = [
        f'"{role}" {location} fresher',
        f'"{role}" {location} internship',
        f'"{role}" India remote fresher',
        f'"{role}" India internship remote',
    ]
    for title in titles:
        variants.append(f'"{title}" {location}')
        variants.append(f'"{title}" India remote')
    out: list[str] = []
    seen: set[str] = set()
    for query in variants:
        if query.lower() in seen:
            continue
        seen.add(query.lower())
        out.append(query)
    return out[:max_queries]


def discover(
    session,
    request: SearchRequest,
    http: HttpClient,
    *,
    max_queries: int = 4,
) -> WebDiscovery:
    result = WebDiscovery(configured=is_configured())
    if not result.configured:
        result.errors.append("SEARXNG_URL is not configured (optional, free and self-hostable).")
        return result

    boards: dict[str, AtsBoard] = {}
    leads: dict[str, str] = {}
    seen_urls: set[str] = set()
    for query in discovery_queries(request, max_queries):
        try:
            hits = search_searxng(query, http)
        except RuntimeError as exc:
            result.errors.append(f"{query}: {exc}")
            continue
        for hit in hits:
            if hit.url not in seen_urls:
                seen_urls.add(hit.url)
                result.hits += 1
            board = detect_ats(hit.url)
            if board is not None:
                boards[board.source_key] = board
                continue
            host = domain_of(hit.url)
            if host and not _is_job_board_host(host):
                leads.setdefault(host, hit.url)

    for board in list(boards.values())[:8]:
        board_result = fetch_board(board, http)
        result.boards.append(
            f"{board.ats}:{board.token}:{'ok' if board_result.ok else 'failed'}"
        )
        if board_result.ok:
            result.jobs.extend(board_result.jobs)
        else:
            result.errors.append(f"{board.source_key}: {board_result.error}")
    result.leads = list(leads)[:10]
    result.ok = result.hits > 0
    log.info(
        "Web discovery: %s hits, %s boards, %s jobs",
        result.hits,
        len(result.boards),
        len(result.jobs),
    )
    return result
