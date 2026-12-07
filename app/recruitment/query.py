"""Free-form search requests and dynamic role expansion.

A request such as::

    AI Engineer / Bengaluru / Fresher-2 yrs / Internship + Full-time / All / Paid

is parsed into structured filters. Role expansion is driven by the requested
title and ``config/preferences.yaml``: no employer, and no fixed list of
roles, is baked into the code.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from app.domain import text as T

LOCATION_ALIASES = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "banglore": "Bengaluru",
    "hyderabad": "Hyderabad",
    "pune": "Pune",
    "mumbai": "Mumbai",
    "chennai": "Chennai",
    "delhi": "Delhi",
    "ncr": "Delhi NCR",
    "noida": "Noida",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "kolkata": "Kolkata",
    "ahmedabad": "Ahmedabad",
    "kochi": "Kochi",
    "remote": "Remote",
    "india": "India",
}

EMPLOYMENT_ALIASES = {
    "internship": "internship",
    "intern": "internship",
    "internships": "internship",
    "full-time": "full_time",
    "full time": "full_time",
    "fulltime": "full_time",
    "permanent": "full_time",
    "contract": "contract",
    "part-time": "part_time",
    "trainee": "trainee",
}

EXPERIENCE_PATTERNS = [
    (
        r"\bfresher(?:s)?\s*(?:-|–|to)\s*(?:2|two)\b|\b0\s*(?:-|to)\s*2\b|\bup\s*to\s*2\b|\b0\s*(?:-|to)\s*3\b",
        "fresher_2",
    ),
    (r"\bfresher(?:s)?\b|\bentry[\s-]?level\b|\b0\s*(?:-|to)\s*1\b", "fresher"),
    (r"\b1\s*(?:-|to)\s*3\b", "one_three"),
    (r"\bany\b|\ball\b", "any"),
]

ACRONYM_PAIRS = {
    "ai": ["artificial intelligence"],
    "ml": ["machine learning"],
    "dl": ["deep learning"],
    "nlp": ["natural language processing"],
    "genai": ["generative ai", "generative artificial intelligence"],
    "llm": ["large language model", "llms"],
    "qa": ["quality assurance"],
}

# Single words that describe any role. They are kept out of the title
# patterns so "Support Engineer" cannot match an "AI Engineer" request.
GENERIC_TITLE_TOKENS = {
    "engineer",
    "engineering",
    "developer",
    "analyst",
    "scientist",
    "associate",
    "intern",
    "internship",
    "trainee",
    "junior",
    "senior",
    "entry",
    "level",
    "software",
    "technical",
    "specialist",
    "manager",
    "lead",
    "data",
}

# Universal title modifiers, not role lists: they let "AI Engineer" also
# match "Junior AI Engineer", "AI Engineer Intern" and "AI Engineering
# Trainee" without enumerating employers.
MODIFIERS = ["", "junior ", "associate ", "entry level ", "graduate ", "trainee ", "intern "]
SUFFIXES = ["", " intern", " internship", " trainee", " associate", " developer", " engineer"]


@dataclass
class RolePlan:
    """Patterns used to recognise a role family in titles and descriptions."""

    requested: str = ""
    family: str = "requested"
    title_patterns: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "requested": self.requested,
            "family": self.family,
            "title_patterns": self.title_patterns,
            "keywords": self.keywords,
        }


def _clean_role(value: str) -> str:
    role = re.sub(r"\s+", " ", value or "").strip(" .,;:-")
    return role


def _family_titles(prefs: dict[str, Any]) -> dict[str, list[str]]:
    roles = prefs.get("roles") or {}
    families: dict[str, list[str]] = {}
    for key in ("priority_1", "priority_2", "adjacent"):
        titles = [str(t) for t in (roles.get(key) or []) if str(t).strip()]
        for title in titles:
            families.setdefault(key, []).append(title)
    return families


def _tokens(title: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-z]+", (title or "").lower())
        if token not in {"and", "or", "the", "of", "a", "an", "in"}
    }


def expand_role(role: str, prefs: dict[str, Any]) -> RolePlan:
    """Expand a requested title into related titles and keywords.

    Related titles come from two dynamic sources:

    1. the candidate's preference families (priority_1/2/adjacent), matched
       by token overlap with the request;
    2. generic seniority/suffix modifiers applied to the request itself.

    Nothing is invented beyond those two rules.
    """
    requested = _clean_role(role) or "AI Engineer"
    lower = requested.lower()
    plan = RolePlan(requested=requested)

    patterns: list[str] = [lower]
    keywords: set[str] = set(_tokens(requested))

    # Acronyms and short forms, both directions.
    for token, expansions in ACRONYM_PAIRS.items():
        if re.search(rf"\b{re.escape(token)}\b", lower) or any(exp in lower for exp in expansions):
            patterns.append(token)
            patterns.extend(expansions)
            keywords.add(token)
            keywords.update(expansions)

    # Modifier/suffix combinations around the requested title.
    base = lower
    for prefix in MODIFIERS:
        for suffix in SUFFIXES:
            candidate = f"{prefix}{base}{suffix}".strip()
            candidate = re.sub(r"\s+", " ", candidate)
            if candidate and candidate not in patterns:
                patterns.append(candidate)

    # Preference families that share meaningful tokens with the request.
    # Generic words ("developer", "engineer") do not decide the family, so
    # "Python Developer" prefers the Python family over "Generative AI
    # Developer" just because both contain "developer".
    request_tokens = _tokens(requested)
    meaningful_tokens = request_tokens - GENERIC_TITLE_TOKENS
    scoring_tokens = meaningful_tokens or request_tokens
    families = _family_titles(prefs)
    best_family = ""
    best_overlap = 0
    for family, titles in families.items():
        for title in titles:
            title_tokens = _tokens(title)
            if meaningful_tokens:
                title_tokens = title_tokens - GENERIC_TITLE_TOKENS
            overlap = len(scoring_tokens & title_tokens)
            if overlap > best_overlap:
                best_overlap = overlap
                best_family = family
    if best_overlap:
        plan.family = best_family
        for title in families.get(best_family, []):
            candidate = title.lower()
            if candidate not in patterns:
                patterns.append(candidate)
            keywords.update(_tokens(title))
            for token, expansions in ACRONYM_PAIRS.items():
                if token in candidate:
                    patterns.extend(expansions)

    # Global title keywords stay available for description-level matching.
    keywords.update(str(k).lower() for k in (prefs.get("roles", {}).get("title_keywords") or []))

    plan.title_patterns = [
        p
        for p in dict.fromkeys(patterns)
        if p and p not in GENERIC_TITLE_TOKENS
    ]
    plan.keywords = sorted(keywords)
    return plan


@dataclass
class SearchRequest:
    role: str = "AI Engineer"
    location: str = "Bengaluru"
    experience: str = "fresher_2"
    employment: list[str] = field(default_factory=lambda: ["internship", "full_time"])
    work_mode: str = "all"
    salary_min: float | None = None
    paid_only: bool = True
    freshness_days: int = 30
    limit: int = 50
    raw_query: str = ""
    role_plan: RolePlan = field(default_factory=RolePlan)

    def as_dict(self) -> dict[str, Any]:
        return {
            "role": self.role,
            "location": self.location,
            "experience": self.experience,
            "employment": list(self.employment),
            "work_mode": self.work_mode,
            "salary_min": self.salary_min,
            "paid_only": self.paid_only,
            "freshness_days": self.freshness_days,
            "limit": self.limit,
            "raw_query": self.raw_query,
            "role_plan": self.role_plan.as_dict(),
        }

    # -- matching helpers -------------------------------------------------
    @property
    def max_years(self) -> float | None:
        return {
            "fresher": 0.0,
            "fresher_2": 2.0,
            "one_three": 3.0,
            "any": None,
        }.get(self.experience, 2.0)

    def matches_title(self, title: str) -> bool:
        return bool(T.contains_any(title, self.role_plan.title_patterns))

    def matches_location(self, location: str, work_mode: str) -> bool:
        combined = T.normalize(f"{location} {work_mode}")
        loc = T.normalize(location)
        if self.work_mode == "remote" and "remote" not in combined:
            return False
        if self.work_mode == "hybrid" and "hybrid" not in combined:
            return False
        if self.work_mode == "on_site" and any(x in combined for x in ("remote", "hybrid")):
            return False
        wanted = T.normalize(self.location)
        if not wanted or wanted in {"anywhere", "india"}:
            return True
        if wanted in combined:
            return True
        if wanted == "bengaluru" and "bangalore" in combined:
            return True
        if "remote" in combined or "hybrid" in combined:
            # An explicit request for remote work accepts any remote listing.
            if self.work_mode in {"remote", "hybrid"}:
                return True
            # For a city request, a generic remote listing is acceptable, but a
            # listing pinned to another city/region is not.
            generic_remote = loc in {
                "",
                "remote",
                "remote work",
                "work from home",
                "wfh",
                "anywhere",
                "worldwide",
                "global",
            }
            if generic_remote:
                return True
            return any(
                marker in combined for marker in ("india", "anywhere", "worldwide", "global")
            )
        return False


def _extract_location(text: str, prefs: dict[str, Any], default: str) -> str:
    haystack = T.normalize(text)
    for alias, canonical in LOCATION_ALIASES.items():
        if re.search(rf"\b{re.escape(alias)}\b", haystack):
            return canonical
    home = (prefs.get("location") or {}).get("home_city") or default
    return str(home)


def _extract_employment(text: str) -> list[str]:
    haystack = T.normalize(text)
    found: list[str] = []
    for alias, canonical in EMPLOYMENT_ALIASES.items():
        if re.search(rf"\b{re.escape(alias)}\b", haystack) and canonical not in found:
            found.append(canonical)
    if not found:
        return ["internship", "full_time"]
    # "All" in a request means both.
    if re.search(r"\ball\b|\bany\b", haystack) and len(found) == 1:
        return ["internship", "full_time"]
    return found


def _extract_experience(text: str) -> str:
    haystack = T.normalize(text)
    for pattern, value in EXPERIENCE_PATTERNS:
        if re.search(pattern, haystack):
            return value
    numeric = re.search(r"(\d{1,2})\s*(?:\+)?\s*(?:years?|yrs?)", haystack)
    if numeric:
        return "any" if int(numeric.group(1)) >= 3 else "fresher_2"
    return "fresher_2"


def _extract_work_mode(text: str) -> str:
    haystack = T.normalize(text)
    if re.search(r"\bhybrid\b", haystack):
        return "hybrid"
    if re.search(r"\bremote\b|\bwork\s+from\s+home\b|\bwfh\b", haystack):
        return "remote"
    if re.search(r"\bon[\s-]?site\b|\bonsite\b|\bin[\s-]?office\b", haystack):
        return "on_site"
    return "all"


def _extract_salary(text: str) -> float | None:
    match = re.search(r"(?:rs\.?|inr|₹)?\s*(\d+(?:\.\d+)?)\s*(?:lpa|lakhs?|l\b)", T.normalize(text))
    if match:
        return float(match.group(1))
    return None


def _extract_freshness(text: str) -> int:
    haystack = T.normalize(text)
    match = re.search(r"(?:last|past|new(?:er)? than)\s*(\d{1,2})\s*days?", haystack)
    if match:
        return max(1, int(match.group(1)))
    if "today" in haystack or "24 hours" in haystack:
        return 1
    if "week" in haystack:
        return 7
    if "month" in haystack:
        return 30
    return 30


def _extract_role(pieces: list[str], text: str) -> str:
    for piece in pieces:
        candidate = piece.strip()
        if not candidate:
            continue
        low = candidate.lower()
        if any(alias in low for alias in LOCATION_ALIASES):
            continue
        if re.fullmatch(r"[\d\s\-\+a-z]*years?[\d\s\-\+]*|fresher.*|.*internship.*|paid|all|any", low):
            continue
        return _clean_role(candidate)
    # No separator: strip the most obvious filter phrases.
    candidate = re.sub(
        r"(?:in\s+)?(?:bengaluru|bangalore|hyderabad|pune|mumbai|chennai|delhi|remote|india)\b.*$",
        "",
        text,
        flags=re.I,
    )
    candidate = re.sub(r"\b(?:fresher|internship|full[\s-]?time|paid|all|any)\b.*$", "", candidate, flags=re.I)
    return _clean_role(candidate) or "AI Engineer"


def parse_search_request(
    query: str = "",
    prefs: dict[str, Any] | None = None,
    *,
    role: str | None = None,
    location: str | None = None,
    experience: str | None = None,
    employment: list[str] | None = None,
    work_mode: str | None = None,
    salary_min: float | None = None,
    paid_only: bool | None = None,
    freshness_days: int | None = None,
    limit: int | None = None,
) -> SearchRequest:
    """Parse a free-form request, letting explicit arguments win."""
    prefs = prefs or {}
    text = (query or "").strip()
    pieces = [p for p in re.split(r"[|/;•\n]+", text) if p.strip()]

    resolved_role = role or _extract_role(pieces, text)
    resolved_location = location or _extract_location(text, prefs, "Bengaluru")
    resolved_experience = experience or _extract_experience(text or "fresher")
    resolved_employment = employment or _extract_employment(text)
    resolved_mode = work_mode or _extract_work_mode(text)
    resolved_salary = salary_min if salary_min is not None else _extract_salary(text)
    resolved_paid = paid_only if paid_only is not None else ("paid" in T.normalize(text) or not text)
    resolved_freshness = freshness_days or _extract_freshness(text)
    resolved_limit = max(1, min(500, limit or 50))

    request = SearchRequest(
        role=resolved_role,
        location=resolved_location,
        experience=resolved_experience,
        employment=resolved_employment,
        work_mode=resolved_mode,
        salary_min=resolved_salary,
        paid_only=resolved_paid,
        freshness_days=resolved_freshness,
        limit=resolved_limit,
        raw_query=text,
    )
    request.role_plan = expand_role(resolved_role, prefs)
    return request
