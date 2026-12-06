"""Manual search links for platforms that forbid automation.

No scraping, no form filling: these are ordinary search URLs a human
opens in a browser. This is how the agent covers Naukri, LinkedIn,
Internshala, Wellfound and Indeed without violating their terms.
"""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote_plus

from app.config import Settings, get_settings

DEFAULT_QUERIES = [
    "generative ai fresher",
    "ai ml engineer fresher",
    "data scientist fresher",
    "python developer fresher",
    "data analyst fresher",
    "rag llm developer",
]


def slugify(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")


def _format(template: str, query: str) -> str:
    return (
        template.replace("{query}", quote_plus(query))
        .replace("{slug}", slugify(query))
        .replace("{city}", "bengaluru")
    )


def search_links(
    settings: Settings | None = None,
    queries: list[str] | None = None,
    limit_per_site: int = 6,
) -> list[dict[str, str]]:
    settings = settings or get_settings()
    cfg = settings.sources.get("manual_search") or {}
    if not cfg.get("enabled", True):
        return []

    queries = queries or DEFAULT_QUERIES
    links: list[dict[str, str]] = []
    for site in cfg.get("links") or []:
        template = site.get("url", "")
        if not template:
            continue
        for query in queries[:limit_per_site]:
            links.append(
                {
                    "site": site.get("name", site.get("key", "site")),
                    "key": site.get("key", ""),
                    "query": query,
                    "url": _format(template, query),
                    "note": site.get("note", ""),
                }
            )
    return links


def links_for_job(title: str, settings: Settings | None = None) -> list[dict[str, str]]:
    """Search links for a specific job title (manual application fallback)."""
    settings = settings or get_settings()
    cfg = settings.sources.get("manual_search") or {}
    links: list[dict[str, str]] = []
    for site in cfg.get("links") or []:
        template = site.get("url", "")
        if not template:
            continue
        links.append(
            {
                "site": site.get("name", ""),
                "url": _format(template, title),
                "note": site.get("note", ""),
            }
        )
    return links
