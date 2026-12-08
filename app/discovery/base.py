"""Discovery primitives: raw job shape, polite HTTP client, URL canonicalisation."""

from __future__ import annotations

import hashlib
import logging
import time
import urllib.robotparser as robotparser
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Iterable
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

import httpx

from app.config import Settings, get_settings

log = logging.getLogger(__name__)

TRACKING_PARAMS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "utm_id",
    "ref",
    "referrer",
    "source",
    "gh_src",
    "trk",
    "trackingid",
    "lever-source",
    "lever-origin",
    "ashby_source",
    "src",
}


@dataclass
class RawJob:
    source_key: str
    url: str
    title: str
    company: str = ""
    description: str = ""
    location: str = ""
    remote: bool = False
    salary_text: str = ""
    employment_type: str = ""
    experience_text: str = ""
    education_text: str = ""
    tags: list[str] = field(default_factory=list)
    posted_at: datetime | None = None
    deadline: datetime | None = None
    source_job_id: str = ""
    raw: dict[str, Any] = field(default_factory=dict)

    @property
    def url_hash(self) -> str:
        return hash_url(self.url)

    def dedupe_key(self) -> str:
        """Fallback identity for listings without a usable URL."""
        base = "|".join(
            part.strip().lower()
            for part in (self.company, self.title, self.location)
            if part and part.strip()
        )
        return hashlib.sha256(base.encode("utf-8")).hexdigest()


def canonicalize_url(url: str) -> str:
    if not url:
        return ""
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url.lstrip("/")
    parsed = urlparse(url)
    query = [(k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=False) if k.lower() not in TRACKING_PARAMS]
    path = parsed.path.rstrip("/") or "/"
    return urlunparse(
        (
            "https",
            parsed.netloc.lower().removeprefix("www."),
            path,
            "",
            urlencode(query),
            "",
        )
    )


def hash_url(url: str) -> str:
    return hashlib.sha256(canonicalize_url(url).encode("utf-8")).hexdigest()


def domain_of(url: str) -> str:
    host = urlparse(canonicalize_url(url)).netloc.lower()
    return host.removeprefix("www.")


class HttpClient:
    """Small httpx wrapper: one user agent, rate limit, robots.txt checks."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        cfg = self.settings.fetch_config
        self.user_agent = cfg.get("user_agent") or "JobAgent/1.0"
        self.timeout = float(cfg.get("timeout_seconds") or 30)
        self.respect_robots = bool(cfg.get("respect_robots_txt", True))
        self.max_bytes = int(cfg.get("max_page_bytes") or 2_000_000)
        interval = float(cfg.get("requests_per_second") or 1.0)
        self.min_interval = 1.0 / interval if interval > 0 else 0.0
        self._last_request = 0.0
        self._robots: dict[str, robotparser.RobotFileParser | None] = {}
        self._client = httpx.Client(
            headers={
                "User-Agent": self.user_agent,
                "Accept": "application/json, application/rss+xml, application/xml, text/html;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-IN,en;q=0.8",
            },
            timeout=self.timeout,
            follow_redirects=True,
        )

    # ------------------------------------------------------------------
    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "HttpClient":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def _throttle(self) -> None:
        if self.min_interval <= 0:
            return
        elapsed = time.monotonic() - self._last_request
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self._last_request = time.monotonic()

    # ------------------------------------------------------------------
    def robots_allowed(self, url: str) -> bool:
        if not self.respect_robots:
            return True
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"}:
            return True
        base = f"{parsed.scheme}://{parsed.netloc}"
        if base not in self._robots:
            parser = robotparser.RobotFileParser()
            parser.set_url(f"{base}/robots.txt")
            try:
                response = self._client.get(f"{base}/robots.txt", timeout=10.0)
                if response.status_code == 200:
                    parser.parse(response.text.splitlines())
                else:
                    parser = None  # no robots.txt -> allowed
            except Exception:  # noqa: BLE001 - unreachable robots.txt: allow, log
                log.info("robots.txt unavailable for %s; proceeding", base)
                parser = None
            self._robots[base] = parser
        parser = self._robots[base]
        if parser is None:
            return True
        return parser.can_fetch(self.user_agent, url)

    # ------------------------------------------------------------------
    def get(self, url: str, *, check_robots: bool = True) -> httpx.Response | None:
        if check_robots and not self.robots_allowed(url):
            log.warning("robots.txt disallows %s — skipping", url)
            return None
        self._throttle()
        try:
            return self._client.get(url)
        except httpx.HTTPError as exc:
            log.warning("GET %s failed: %s", url, type(exc).__name__)
            return None

    def get_json(
        self,
        url: str,
        params: dict[str, Any] | None = None,
        *,
        check_robots: bool = True,
    ) -> Any | None:
        if check_robots and not self.robots_allowed(url):
            log.warning("robots.txt disallows %s - skipping", url)
            return None
        self._throttle()
        try:
            response = self._client.get(url, params=params or {})
            response.raise_for_status()
            return response.json()
        except (httpx.HTTPError, ValueError) as exc:
            log.warning("GET JSON %s failed: %s", url, type(exc).__name__)
            return None

    def get_text(self, url: str) -> str | None:
        response = self.get(url)
        if response is None or response.status_code >= 400:
            return None
        if len(response.content) > self.max_bytes:
            return response.content[: self.max_bytes].decode(response.encoding or "utf-8", errors="replace")
        return response.text

    def post_json(self, url: str, payload: dict[str, Any] | None = None) -> Any | None:
        if not self.robots_allowed(url):
            log.warning("robots.txt disallows %s — skipping", url)
            return None
        self._throttle()
        try:
            response = self._client.post(url, json=payload or {})
            response.raise_for_status()
            return response.json()
        except (httpx.HTTPError, ValueError) as exc:
            log.warning("POST JSON %s failed: %s", url, type(exc).__name__)
            return None


class SourceAdapter:
    """Base class for discovery sources."""

    key: str = "base"
    name: str = "Base"
    kind: str = "api"

    def __init__(self, settings: Settings | None = None, http: HttpClient | None = None) -> None:
        self.settings = settings or get_settings()
        self.http = http or HttpClient(self.settings)
        self.notes: list[str] = []

    def fetch(self) -> list[RawJob]:  # pragma: no cover - abstract
        raise NotImplementedError

    # Utility used by subclasses.
    def collect(self, jobs: Iterable[RawJob]) -> list[RawJob]:
        seen: set[str] = set()
        out: list[RawJob] = []
        for job in jobs:
            if not job.url or not job.title:
                continue
            key = job.url_hash or job.dedupe_key()
            if key in seen:
                continue
            seen.add(key)
            out.append(job)
        return out
