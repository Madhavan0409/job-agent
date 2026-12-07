"""Text normalisation, keyword matching and date parsing helpers."""

from __future__ import annotations

import html
import re
from datetime import datetime, timedelta, timezone

TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")
URL_RE = re.compile(r"https?://\S+")


def clean_text(value: str | None) -> str:
    """Strip HTML, unescape entities and collapse whitespace."""
    if not value:
        return ""
    text = html.unescape(value)
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<br\s*/?>|</p>|</li>", "\n", text, flags=re.I)
    text = TAG_RE.sub(" ", text)
    text = text.replace("\xa0", " ")
    lines = [WS_RE.sub(" ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line).strip()


def compact(value: str | None, limit: int = 400) -> str:
    text = clean_text(value)
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def normalize(value: str | None) -> str:
    return WS_RE.sub(" ", (value or "").lower()).strip()


def _term_pattern(term: str) -> re.Pattern[str]:
    escaped = re.escape(term.strip().lower())
    # Word boundaries for short tokens avoid "ai" matching "email".
    if len(term) <= 4 and term.isalnum():
        return re.compile(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])")
    return re.compile(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])")


def contains_any(text: str, terms: list[str] | tuple[str, ...]) -> list[str]:
    """Return the terms present in `text`."""
    haystack = normalize(text)
    hits: list[str] = []
    for term in terms:
        if not term:
            continue
        if _term_pattern(term).search(haystack):
            hits.append(term)
    return hits


def match_synonyms(text: str, synonyms: dict[str, list[str]]) -> dict[str, list[str]]:
    """Map canonical skill -> matched synonym terms found in the text."""
    haystack = normalize(text)
    found: dict[str, list[str]] = {}
    for canonical, terms in synonyms.items():
        matched = [t for t in terms if _term_pattern(t).search(haystack)]
        if matched:
            found[canonical] = matched
    return found


def word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9+#.]+", text or ""))


# --------------------------------------------------------------------------
# Dates
# --------------------------------------------------------------------------
def parse_datetime(value: object) -> datetime | None:
    """Parse ISO strings, epoch timestamps and common human formats."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.astimezone(timezone.utc).replace(tzinfo=None) if value.tzinfo else value
    if isinstance(value, (int, float)):
        try:
            return datetime.fromtimestamp(float(value), tz=timezone.utc).replace(tzinfo=None)
        except (OverflowError, OSError, ValueError):
            return None

    text = str(value).strip()
    if not text:
        return None

    # Epoch seconds as a string.
    if re.fullmatch(r"\d{10}(\.\d+)?", text):
        return parse_datetime(float(text))

    iso = text.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(iso)
        return parsed.astimezone(timezone.utc).replace(tzinfo=None) if parsed.tzinfo else parsed
    except ValueError:
        pass

    for fmt in (
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%b %d, %Y",
        "%d %b %Y",
        "%d %B %Y",
        "%a, %d %b %Y %H:%M:%S %z",
    ):
        try:
            parsed = datetime.strptime(text, fmt)
            return parsed.astimezone(timezone.utc).replace(tzinfo=None) if parsed.tzinfo else parsed
        except ValueError:
            continue

    lowered = text.lower()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    relative = re.search(r"(\d+)\s*(minute|hour|day|week|month)s?\s+ago", lowered)
    if relative:
        amount = int(relative.group(1))
        unit = relative.group(2)
        delta = {
            "minute": timedelta(minutes=amount),
            "hour": timedelta(hours=amount),
            "day": timedelta(days=amount),
            "week": timedelta(weeks=amount),
            "month": timedelta(days=30 * amount),
        }[unit]
        return now - delta
    if lowered in {"just posted", "today", "now"}:
        return now
    if lowered == "yesterday":
        return now - timedelta(days=1)
    return None


def days_since(value: datetime | None) -> int | None:
    if not value:
        return None
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    return max(0, (now - value).days)


def parse_experience_years(text: str, title: str = "") -> float | None:
    """Smallest *required* experience found in a job description/title.

    Returns None when nothing is stated (unknown, not zero). Sentences that
    describe the company's own experience ("our team has 10+ years") and
    clauses marked "preferred"/"nice to have" are ignored, so a fresher role
    is not misclassified by a preferred-experience line.
    """
    raw = f"{title}\n{text or ''}"
    haystack = normalize(raw)

    if re.search(r"\b(fresher|freshers|entry[\s-]?level|graduate trainee|no prior experience)\b", haystack):
        return 0.0
    if re.search(r"\b0\s*(?:-|to|–)\s*[12]\s*(?:\+)?\s*(?:years?|yrs?)\b", haystack):
        return 0.0

    company_markers = (
        "our team",
        "our company",
        "company has",
        "founded",
        "organisation has",
        "organization has",
        "we have",
        "industry experience",
        "years in business",
    )
    preferred_markers = (
        "preferred",
        "nice to have",
        "good to have",
        "bonus",
        "desirable",
        "added advantage",
        "a plus",
    )
    required_markers = ("required", "must", "mandatory", "minimum", "at least", "essential")

    sentences = [
        normalize(part)
        for part in re.split(r"(?<=[.!?;])\s+|\n+", raw)
        if part.strip()
    ]
    relevant = []
    for sentence in sentences:
        if any(marker in sentence for marker in company_markers):
            continue
        if any(marker in sentence for marker in preferred_markers) and not any(
            marker in sentence for marker in required_markers
        ):
            continue
        relevant.append(sentence)

    candidates: list[float] = []
    for sentence in relevant:
        for match in re.finditer(
            r"(\d{1,2})\s*(?:\+|plus)?\s*(?:-|to|–)\s*(\d{1,2})\s*(?:\+)?\s*(?:years?|yrs?)", sentence
        ):
            candidates.append(float(match.group(1)))
        for match in re.finditer(r"(\d{1,2})\s*\+\s*(?:years?|yrs?|y\b)", sentence):
            candidates.append(float(match.group(1)))
        for match in re.finditer(
            r"(?:minimum|min\.?|at least|over|more than)\s*(?:of\s*)?(\d{1,2})\s*(?:years?|yrs?)", sentence
        ):
            candidates.append(float(match.group(1)))
        for match in re.finditer(r"(\d{1,2})\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp\b)", sentence):
            candidates.append(float(match.group(1)))

    if candidates:
        return min(candidates)

    if re.search(r"\b(fresher|freshers)\b", normalize(title)):
        return 0.0
    if re.search(r"\b(intern|internship|trainee)\b", normalize(title)):
        return 0.0
    return None
