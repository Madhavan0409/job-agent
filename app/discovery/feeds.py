"""Concrete discovery adapters for free public APIs and RSS feeds."""

from __future__ import annotations

import logging
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Any

from app.config import Settings, get_settings
from app.discovery.base import HttpClient, RawJob, SourceAdapter
from app.domain.text import clean_text, parse_datetime

log = logging.getLogger(__name__)


def _as_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v) for v in value if v]
    if isinstance(value, str):
        # Jobicy returns stringified lists such as "['Healthcare']".
        stripped = value.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            return [p.strip(" '\"") for p in stripped[1:-1].split(",") if p.strip(" '\"")]
        return [stripped] if stripped else []
    return [str(value)]


def _num(value: Any) -> datetime | None:
    """Parse epoch seconds or milliseconds."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return parse_datetime(value)
    if number > 1e11:  # milliseconds
        number /= 1000.0
    return parse_datetime(number)


def _bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "remote"}


class RemotiveAdapter(SourceAdapter):
    key = "remotive"
    name = "Remotive"
    kind = "api"

    def fetch(self) -> list[RawJob]:
        cfg = self.settings.source_config(self.key)
        if not cfg.get("enabled", True):
            return []
        params = dict(cfg.get("params") or {})
        data = self.http.get_json(cfg.get("endpoint", "https://remotive.com/api/remote-jobs"), params)
        if data is None:
            raise RuntimeError("Remotive request failed or was blocked by robots.txt.")
        jobs = []
        for item in data.get("jobs", []):
            jobs.append(
                RawJob(
                    source_key=self.key,
                    source_job_id=str(item.get("id", "")),
                    url=str(item.get("url", "")),
                    title=clean_text(item.get("title")),
                    company=clean_text(item.get("company_name")),
                    description=clean_text(item.get("description")),
                    location=clean_text(item.get("candidate_required_location")) or "Remote",
                    remote=True,
                    salary_text=clean_text(item.get("salary")),
                    employment_type=clean_text(item.get("job_type")),
                    tags=_as_list(item.get("tags")) + _as_list(item.get("category")),
                    posted_at=parse_datetime(item.get("publication_date")),
                    raw=item,
                )
            )
        log.info("Remotive: %s listings", len(jobs))
        return self.collect(jobs)


class JobicyAdapter(SourceAdapter):
    key = "jobicy"
    name = "Jobicy"
    kind = "api"

    def fetch(self) -> list[RawJob]:
        cfg = self.settings.source_config(self.key)
        if not cfg.get("enabled", True):
            return []
        params = dict(cfg.get("params") or {})
        data = self.http.get_json(cfg.get("endpoint", "https://jobicy.com/api/v2/remote-jobs"), params)
        if data is None:
            raise RuntimeError("Jobicy request failed or was blocked.")
        jobs = []
        for item in data.get("jobs", []):
            salary = ""
            if item.get("annualSalaryMin") or item.get("annualSalaryMax"):
                salary = f"{item.get('salaryCurrency', '')} {item.get('annualSalaryMin', '')}-{item.get('annualSalaryMax', '')} {item.get('salaryPeriod', '')}".strip()
            jobs.append(
                RawJob(
                    source_key=self.key,
                    source_job_id=str(item.get("id", "")),
                    url=str(item.get("url", "")),
                    title=clean_text(item.get("jobTitle")),
                    company=clean_text(item.get("companyName")),
                    description=clean_text(item.get("jobDescription") or item.get("jobExcerpt")),
                    location=clean_text(item.get("jobGeo")) or "Remote",
                    remote=True,
                    salary_text=salary,
                    employment_type=clean_text(", ".join(_as_list(item.get("jobType")))),
                    tags=_as_list(item.get("jobIndustry")) + _as_list(item.get("jobType")),
                    posted_at=parse_datetime(item.get("pubDate")),
                    deadline=parse_datetime(item.get("expiryDate")),
                    raw=item,
                )
            )
        log.info("Jobicy: %s listings", len(jobs))
        return self.collect(jobs)


class HimalayasAdapter(SourceAdapter):
    key = "himalayas"
    name = "Himalayas"
    kind = "api"

    def fetch(self) -> list[RawJob]:
        cfg = self.settings.source_config(self.key)
        if not cfg.get("enabled", True):
            return []
        params = dict(cfg.get("params") or {})
        data = self.http.get_json(cfg.get("endpoint", "https://himalayas.app/jobs/api"), params)
        if data is None:
            raise RuntimeError("Himalayas request failed or was blocked.")
        jobs = []
        for item in data.get("jobs", []):
            guid = str(item.get("guid") or "")
            url = item.get("applicationLink") or (f"https://himalayas.app/jobs/{guid}" if guid else "")
            restrictions = _as_list(item.get("locationRestrictions"))
            salary = ""
            if item.get("minSalary") and item.get("maxSalary"):
                salary = f"{item.get('currency', '')} {item.get('minSalary')}-{item.get('maxSalary')} {item.get('salaryPeriod', '')}".strip()
            jobs.append(
                RawJob(
                    source_key=self.key,
                    source_job_id=guid,
                    url=str(url),
                    title=clean_text(item.get("title")),
                    company=clean_text(item.get("companyName")),
                    description=clean_text(item.get("description") or item.get("excerpt")),
                    location=", ".join(restrictions) or "Remote",
                    remote=True,
                    salary_text=salary,
                    employment_type=clean_text(item.get("employmentType")),
                    tags=_as_list(item.get("categories")) + _as_list(item.get("parentCategories")),
                    posted_at=_num(item.get("pubDate")),
                    deadline=_num(item.get("expiryDate")),
                    raw={k: item.get(k) for k in ("seniority", "employmentType", "locationRestrictions", "guid")},
                )
            )
        log.info("Himalayas: %s listings", len(jobs))
        return self.collect(jobs)


class ArbeitnowAdapter(SourceAdapter):
    key = "arbeitnow"
    name = "Arbeitnow"
    kind = "api"

    def fetch(self) -> list[RawJob]:
        cfg = self.settings.source_config(self.key)
        if not cfg.get("enabled", True):
            return []
        data = self.http.get_json(cfg.get("endpoint", "https://www.arbeitnow.com/api/job-board-api"), cfg.get("params"))
        if data is None:
            raise RuntimeError("Arbeitnow request failed or was blocked.")
        jobs = []
        for item in data.get("data", []):
            jobs.append(
                RawJob(
                    source_key=self.key,
                    source_job_id=str(item.get("slug", "")),
                    url=str(item.get("url", "")),
                    title=clean_text(item.get("title")),
                    company=clean_text(item.get("company_name")),
                    description=clean_text(item.get("description")),
                    location=clean_text(item.get("location")),
                    remote=_bool(item.get("remote")),
                    employment_type=clean_text(", ".join(_as_list(item.get("job_types")))),
                    tags=_as_list(item.get("tags")),
                    posted_at=_num(item.get("created_at")),
                    raw={"slug": item.get("slug"), "remote": item.get("remote")},
                )
            )
        log.info("Arbeitnow: %s listings", len(jobs))
        return self.collect(jobs)


class AdzunaAdapter(SourceAdapter):
    """Adzuna search API (free key). Supports India and city queries.

    The key is read from ``ADZUNA_APP_ID`` / ``ADZUNA_APP_KEY``. Without
    keys this source raises, so the report says "not configured" instead of
    pretending the search succeeded.
    """

    key = "adzuna"
    name = "Adzuna"
    kind = "api"
    query = ""
    location = ""
    freshness_days = 30

    def fetch(self) -> list[RawJob]:
        cfg = self.settings.source_config(self.key)
        if not cfg.get("enabled", True):
            return []
        app_id = os.environ.get("ADZUNA_APP_ID", "").strip()
        app_key = os.environ.get("ADZUNA_APP_KEY", "").strip()
        if not app_id or not app_key:
            raise RuntimeError(
                "Adzuna credentials missing: set ADZUNA_APP_ID and ADZUNA_APP_KEY."
            )
        country = str(cfg.get("country") or "in")
        base = f"https://api.adzuna.com/v1/api/jobs/{country}/search"
        pages = int(os.environ.get("ADZUNA_PAGES") or cfg.get("pages") or 3)
        per_page = int(os.environ.get("ADZUNA_RESULTS_PER_PAGE") or cfg.get("results_per_page") or 50)
        jobs: list[RawJob] = []
        for page in range(1, pages + 1):
            params = {
                "app_id": app_id,
                "app_key": app_key,
                "results_per_page": per_page,
                "what": self.query,
                "where": self.location,
                "max_days_old": max(int(self.freshness_days or 30), 1),
                "content-type": "application/json",
            }
            # An official API authenticated with the user's own key is not a
            # crawl, so the generic crawler robots rule does not apply here.
            # The request is still rate-limited and never bypasses a login.
            data = self.http.get_json(f"{base}/{page}", params, check_robots=False)
            if not data:
                if page == 1:
                    raise RuntimeError("Adzuna returned no data (blocked, invalid key or network error).")
                break
            results = data.get("results") or []
            for item in results:
                company = item.get("company") or {}
                location = item.get("location") or {}
                jobs.append(
                    RawJob(
                        source_key=self.key,
                        source_job_id=str(item.get("id") or ""),
                        url=str(item.get("redirect_url") or ""),
                        title=clean_text(item.get("title")),
                        company=clean_text(company.get("display_name")),
                        description=clean_text(item.get("description")),
                        location=clean_text(location.get("display_name")) or self.location,
                        salary_text=(
                            f"₹{int(item['salary_min']):,}"
                            if item.get("salary_min")
                            else ""
                        ),
                        employment_type=clean_text(
                            item.get("contract_time") or item.get("contract_type")
                        ),
                        posted_at=parse_datetime(item.get("created")),
                        raw={"source": "adzuna", "category": item.get("category")},
                    )
                )
            if len(results) < int(params["results_per_page"]):
                break
        log.info("Adzuna: %s listings", len(jobs))
        return self.collect(jobs)


class JoobleAdapter(SourceAdapter):
    """Jooble search API (free key), queried with a POST body."""

    key = "jooble"
    name = "Jooble"
    kind = "api"
    query = ""
    location = ""
    freshness_days = 30

    def fetch(self) -> list[RawJob]:
        cfg = self.settings.source_config(self.key)
        if not cfg.get("enabled", True):
            return []
        key = os.environ.get("JOOBLE_API_KEY", "").strip()
        if not key:
            raise RuntimeError("Jooble credentials missing: set JOOBLE_API_KEY.")
        endpoint = str(cfg.get("endpoint") or "https://jooble.org/api")
        jobs: list[RawJob] = []
        location = self.location

        def query(page: int, where: str):
            return self.http.post_json(
                f"{endpoint.rstrip('/')}/{key}",
                {"keywords": self.query, "location": where, "page": str(page)},
            )

        data = query(1, location)
        if data is not None and not (data.get("jobs") or []) and location and location.lower() != "india":
            # Jooble indexes few city-level Indian listings; retry India-wide
            # once and let the local location filter decide. Costs one extra call.
            self.notes.append(f"No Jooble results for {location}; retried India-wide.")
            location = "India"
            data = query(1, location)

        for page in range(1, int(cfg.get("pages") or 3) + 1):
            if page > 1:
                data = query(page, location)
            if not data:
                if page == 1:
                    raise RuntimeError("Jooble returned no data (blocked, invalid key or network error).")
                break
            results = data.get("jobs") or []
            for item in results:
                jobs.append(
                    RawJob(
                        source_key=self.key,
                        source_job_id=str(item.get("id") or ""),
                        url=str(item.get("link") or ""),
                        title=clean_text(item.get("title")),
                        company=clean_text(item.get("company")),
                        description=clean_text(item.get("snippet")),
                        location=clean_text(item.get("location")) or location,
                        salary_text=clean_text(item.get("salary")),
                        employment_type=clean_text(item.get("type")),
                        posted_at=parse_datetime(item.get("updated")),
                        raw={"source": "jooble", "source_name": item.get("source")},
                    )
                )
            if len(results) < 20:
                break
        log.info("Jooble: %s listings", len(jobs))
        return self.collect(jobs)


class RssAdapter(SourceAdapter):
    """Generic RSS/Atom feed adapter (company career pages, WWR, etc.)."""

    key = "rss"
    name = "RSS"
    kind = "rss"

    def __init__(self, settings: Settings | None = None, http: HttpClient | None = None, feed_url: str = "", key: str = "rss", name: str = "RSS") -> None:
        super().__init__(settings, http)
        self.feed_url = feed_url
        self.key = key
        self.name = name

    def fetch(self) -> list[RawJob]:
        if not self.feed_url:
            return []
        response = self.http.get(self.feed_url)
        if response is None:
            raise RuntimeError(f"RSS request failed: {self.feed_url}")
        if response.status_code >= 400:
            raise RuntimeError(f"RSS HTTP {response.status_code}: {self.feed_url}")
        if response.status_code >= 300:
            raise RuntimeError(
                f"RSS redirected to an unusable response (HTTP {response.status_code}): {self.feed_url}"
            )
        if not response.content.strip():
            raise RuntimeError(f"RSS returned an empty body: {self.feed_url}")
        try:
            root = ET.fromstring(response.content)
        except ET.ParseError as exc:
            raise RuntimeError(f"RSS parse error ({exc}): {self.feed_url}") from exc

        items = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
        jobs: list[RawJob] = []
        for item in items:
            def find(*names: str) -> str:
                for name in names:
                    node = item.find(name)
                    if node is not None and node.text:
                        return node.text
                    node = item.find(f"{{http://www.w3.org/2005/Atom}}{name}")
                    if node is not None and node.text:
                        return node.text
                return ""

            raw_title = clean_text(find("title"))
            link = find("link") or find("guid") or find("id")
            if not link:
                anchor = item.find("{http://www.w3.org/2005/Atom}link")
                if anchor is not None:
                    link = anchor.attrib.get("href", "")
            description = clean_text(find("description") or find("content") or find("summary"))
            pub = find("pubDate") or find("published") or find("updated")

            company, title = "", raw_title
            if ":" in raw_title:
                left, right = raw_title.split(":", 1)
                if 0 < len(left) < 60:
                    company, title = left.strip(), right.strip()

            categories = [c.text.strip() for c in item.findall("category") if c.text]
            location = "Remote"
            loc_match = re.search(r"Region:\s*([^\n<]+)", description, re.I)
            if loc_match:
                location = loc_match.group(1).strip()

            jobs.append(
                RawJob(
                    source_key=self.key,
                    source_job_id=find("guid"),
                    url=link,
                    title=title,
                    company=company,
                    description=description,
                    location=location,
                    remote=True,
                    tags=categories,
                    posted_at=parse_datetime(pub),
                    raw={"feed": self.feed_url, "raw_title": raw_title},
                )
            )
        log.info("%s: %s listings", self.name, len(jobs))
        return self.collect(jobs)


def build_adapters(settings: Settings | None = None, http: HttpClient | None = None) -> list[SourceAdapter]:
    settings = settings or get_settings()
    http = http or HttpClient(settings)
    adapters: list[SourceAdapter] = []
    classes = {
        "remotive": RemotiveAdapter,
        "jobicy": JobicyAdapter,
        "himalayas": HimalayasAdapter,
        "arbeitnow": ArbeitnowAdapter,
        "adzuna": AdzunaAdapter,
        "jooble": JoobleAdapter,
    }
    for key, cls in classes.items():
        cfg = settings.source_config(key)
        if cfg.get("enabled"):
            adapters.append(cls(settings, http))

    custom = settings.source_config("custom_rss")
    if custom.get("enabled"):
        for index, feed in enumerate(custom.get("feeds") or []):
            adapters.append(
                RssAdapter(settings, http, feed_url=feed, key=f"rss_{index}", name=f"RSS {index + 1}")
            )

    wwr = settings.source_config("weworkremotely")
    if wwr.get("enabled") and wwr.get("endpoint"):
        adapters.append(
            RssAdapter(settings, http, feed_url=wwr["endpoint"], key="weworkremotely", name="We Work Remotely")
        )

    # Any other configured RSS source (for example remotive_rss) is generic.
    handled = {"custom_rss", "weworkremotely", *classes}
    for key, cfg in (settings.sources.get("sources") or {}).items():
        if key in handled or not isinstance(cfg, dict):
            continue
        if cfg.get("kind") == "rss" and cfg.get("enabled") and cfg.get("endpoint"):
            adapters.append(
                RssAdapter(
                    settings,
                    http,
                    feed_url=str(cfg["endpoint"]),
                    key=key,
                    name=str(cfg.get("name") or key),
                )
            )
    return adapters
