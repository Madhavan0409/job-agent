"""Extract schema.org JobPosting data from public pages (JSON-LD).

Used by the "add job by URL" importer and by deep verification. It only
reads pages a normal browser could read, after a robots.txt check.
"""

from __future__ import annotations

import json
import re
from typing import Any

from app.domain.text import clean_text, parse_datetime

JSONLD_RE = re.compile(
    r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.S | re.I
)


def _iter_nodes(value: Any):
    if isinstance(value, list):
        for item in value:
            yield from _iter_nodes(item)
    elif isinstance(value, dict):
        yield value
        for key in ("@graph", "itemListElement", "mainEntity"):
            if key in value:
                yield from _iter_nodes(value[key])


def _is_job_posting(node: dict[str, Any]) -> bool:
    node_type = node.get("@type")
    types = node_type if isinstance(node_type, list) else [node_type]
    return any(str(t).lower() == "jobposting" for t in types if t)


def _location_text(posting: dict[str, Any]) -> str:
    parts: list[str] = []
    locations = posting.get("jobLocation") or []
    if isinstance(locations, dict):
        locations = [locations]
    for loc in locations:
        if not isinstance(loc, dict):
            continue
        address = loc.get("address")
        if isinstance(address, dict):
            for key in ("addressLocality", "addressRegion", "addressCountry"):
                value = address.get(key)
                if isinstance(value, dict):
                    value = value.get("name")
                if value:
                    parts.append(str(value))
        elif isinstance(address, str):
            parts.append(address)
    if posting.get("jobLocationType") == "TELECOMMUTE":
        parts.insert(0, "Remote")
    return ", ".join(dict.fromkeys(parts))


def find_job_postings(html: str) -> list[dict[str, Any]]:
    postings: list[dict[str, Any]] = []
    for block in JSONLD_RE.findall(html or ""):
        text = block.strip()
        # Some sites wrap JSON-LD in HTML comments.
        text = re.sub(r"^\s*<!--|-->\s*$", "", text).strip()
        text = text.replace("&quot;", '"')
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            try:
                data = json.loads(text.replace("\\/", "/"))
            except json.JSONDecodeError:
                continue
        for node in _iter_nodes(data):
            if _is_job_posting(node):
                postings.append(node)
    return postings


def posting_to_dict(posting: dict[str, Any], url: str = "") -> dict[str, Any]:
    company = posting.get("hiringOrganization") or {}
    if isinstance(company, dict):
        company_name = company.get("name", "")
    else:
        company_name = str(company)

    emp = posting.get("employmentType")
    if isinstance(emp, list):
        employment_type = ", ".join(str(e) for e in emp)
    else:
        employment_type = str(emp or "")

    salary_parts: list[str] = []
    salary = posting.get("baseSalary")
    if isinstance(salary, dict):
        value = salary.get("value")
        currency = salary.get("currency", "")
        if isinstance(value, dict):
            low, high = value.get("minValue"), value.get("maxValue")
            unit = value.get("unitText", "")
            if low or high:
                salary_parts.append(f"{currency} {low or ''}-{high or ''} {unit}".strip())
            elif value.get("value"):
                salary_parts.append(f"{currency} {value['value']} {unit}".strip())
        elif value:
            salary_parts.append(f"{currency} {value}".strip())

    return {
        "title": clean_text(str(posting.get("title", ""))),
        "company": clean_text(str(company_name)),
        "description": clean_text(str(posting.get("description", ""))),
        "location": _location_text(posting),
        "employment_type": clean_text(employment_type),
        "salary_text": clean_text(" ".join(salary_parts)),
        "posted_at": parse_datetime(posting.get("datePosted")),
        "deadline": parse_datetime(posting.get("validThrough")),
        "remote": posting.get("jobLocationType") == "TELECOMMUTE",
        "url": posting.get("url") or url,
        "raw": {k: v for k, v in posting.items() if k in {"identifier", "industry", "occupationalCategory", "experienceRequirements", "educationRequirements", "skills", "qualifications"}},
    }
