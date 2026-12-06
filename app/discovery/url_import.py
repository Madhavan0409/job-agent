"""Import a single job from a public URL (schema.org JSON-LD first)."""

from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass

from app.config import Settings, get_settings
from app.discovery.base import HttpClient, RawJob, canonicalize_url
from app.discovery.jsonld import find_job_postings, posting_to_dict
from app.domain.text import clean_text

log = logging.getLogger(__name__)


@dataclass
class ImportResult:
    ok: bool
    message: str
    job: RawJob | None = None
    verification: str = "unverified"


def _fallback_extract(html: str, url: str) -> RawJob:
    """Best-effort extraction for pages without JSON-LD, marked for review."""
    import re

    def meta(name: str) -> str:
        match = re.search(
            rf'<meta[^>]+(?:name|property)=["\']{re.escape(name)}["\'][^>]+content=["\'](.*?)["\']',
            html,
            re.I | re.S,
        )
        return clean_text(match.group(1)) if match else ""

    title_match = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    title = clean_text(title_match.group(1)) if title_match else ""
    h1_match = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.I | re.S)
    h1 = clean_text(h1_match.group(1)) if h1_match else ""

    body_match = re.search(r"<main[^>]*>(.*?)</main>|<article[^>]*>(.*?)</article>", html, re.I | re.S)
    body = clean_text(body_match.group(0)) if body_match else clean_text(meta("description"))
    body = re.sub(r"\s+", " ", body)[:8000]

    return RawJob(
        source_key="url_import",
        source_job_id=hashlib.sha256(url.encode()).hexdigest()[:16],
        url=url,
        title=h1 or title,
        company="",
        description=body,
        location=meta("job_location"),
        raw={"extraction": "fallback-html"},
    )


def import_from_url(url: str, settings: Settings | None = None, http: HttpClient | None = None) -> ImportResult:
    settings = settings or get_settings()
    url = canonicalize_url(url)
    if not url.startswith("https://"):
        return ImportResult(False, "Only http(s) URLs can be imported.")

    owns_client = http is None
    http = http or HttpClient(settings)
    try:
        response = http.get(url)
        if response is None:
            return ImportResult(False, "Could not fetch the page (network error or robots.txt disallows it).")
        if response.status_code in (401, 403, 429):
            return ImportResult(
                False,
                f"HTTP {response.status_code}: the site blocks automated access. Open it manually instead.",
                verification="unverified",
            )
        if response.status_code >= 400:
            return ImportResult(False, f"HTTP {response.status_code} while fetching the page.")

        html = response.text[: http.max_bytes]
        postings = find_job_postings(html)
        if postings:
            data = posting_to_dict(postings[0], url)
            if not data.get("title"):
                return ImportResult(False, "Found job structured data but no job title.")
            job = RawJob(
                source_key="url_import",
                source_job_id=str(hashlib.sha256(url.encode()).hexdigest()[:16]),
                url=str(data.get("url") or url),
                title=data["title"],
                company=data["company"],
                description=data["description"],
                location=data["location"],
                remote=bool(data["remote"]) or "remote" in (data["location"] or "").lower(),
                salary_text=data["salary_text"],
                employment_type=data["employment_type"],
                posted_at=data["posted_at"],
                deadline=data["deadline"],
                raw={"extraction": "jsonld", **data["raw"]},
            )
            return ImportResult(True, "Imported from schema.org JobPosting data.", job, "verified")

        job = _fallback_extract(html, url)
        if not job.title:
            return ImportResult(False, "No job title could be extracted from the page.")
        return ImportResult(
            True,
            "Imported with limited metadata (no schema.org JobPosting found). Please review before applying.",
            job,
            "needs_review",
        )
    finally:
        if owns_client:
            http.close()
