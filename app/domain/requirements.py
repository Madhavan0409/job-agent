"""Structured requirement extraction from a job description.

Everything returned here is either **disclosed** in the text or marked
``not_disclosed`` / ``ambiguous``. Nothing is guessed: a missing CGPA is not
invented, and an unstated deadline stays unstated.

The extractor is deterministic regex + phrase rules so it can be tested and
audited. An LLM may add to it later, but it must never override these values.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Any

from app.domain import text as T

DISCLOSED = "disclosed"
NOT_DISCLOSED = "not_disclosed"
AMBIGUOUS = "ambiguous"

PREFERRED_HINTS = (
    "preferred",
    "nice to have",
    "good to have",
    "bonus",
    "advantage",
    "plus.",
    "a plus",
    "desirable",
    "added advantage",
)
REQUIRED_HINTS = ("required", "must have", "must-have", "mandatory", "essential", "minimum")

DEGREE_TOKENS: list[tuple[str, str, int]] = [
    ("B.Tech", r"\bB\.?\s?Tech\b|\bBTech\b", re.I),
    ("B.E", r"\bB\.\s?E\.?\b|\bBE\b", 0),
    ("M.Tech", r"\bM\.?\s?Tech\b|\bMTech\b", re.I),
    ("MCA", r"\bMCA\b", re.I),
    ("BCA", r"\bBCA\b", re.I),
    ("B.Sc", r"\bB\.?\s?Sc\b", re.I),
    ("M.Sc", r"\bM\.?\s?Sc\b", re.I),
    ("Any graduate", r"\bany\s+graduate\b", re.I),
    ("Bachelor's", r"\bbachelor'?s?\b|\bundergraduate\b", re.I),
    ("Master's", r"\bmaster'?s?\b|\bpost[\s-]?graduate\b", re.I),
]

BRANCHES = {
    "computer science": r"computer\s+science|\bcse\b|\bcs\b",
    "information technology": r"information\s+technology|\bite\b|\bise\b",
    "electronics": r"electronics|\bece\b|\beee\b",
    "mechanical": r"mechanical",
    "civil": r"civil",
}

SELECTION_STEPS: list[tuple[str, str]] = [
    ("Aptitude test", r"\baptitude\b"),
    ("Written test", r"\bwritten\s+(?:test|exam)"),
    ("Coding test", r"\bcoding\s+(?:test|round|assessment)|\bprogramming\s+test\b|\bhackerrank\b|\bcodility\b"),
    ("Online assessment", r"\bonline\s+assessment\b"),
    ("Group discussion", r"\bgroup\s+discussion\b"),
    ("Technical interview", r"\btechnical\s+(?:interview|round)\b|\btech\s+round\b"),
    ("Managerial round", r"\bmanagerial\s+round\b|\bhiring\s+manager\b"),
    ("HR interview", r"\bhr\s+(?:round|interview)\b"),
    ("Walk-in interview", r"\bwalk[\s-]?in\b"),
    ("Document verification", r"\bdocument\s+verification\b"),
]

DOCUMENT_TERMS: list[tuple[str, str]] = [
    ("Resume/CV", r"\bresume\b|\bcv\b"),
    ("Marksheets", r"\bmarks?sheets?\b|\btranscripts?\b"),
    ("Degree certificate", r"\bdegree\s+certificate\b|\bpassing\s+certificate\b"),
    ("ID proof", r"\bid\s+proof\b|\bgovernment\s+id\b|\baadhaar\b|\bpan\s+card\b"),
    ("Passport photo", r"\bpassport\s+(?:size\s+)?photo"),
    ("Experience letter", r"\bexperience\s+letter\b"),
]


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?;])\s+|\n+", text or "") if s.strip()]


def split_required_preferred(text: str) -> tuple[str, str]:
    """Split a description into required and preferred clauses.

    A sentence that says "preferred" (and not "required") goes to the
    preferred bucket. This is what stops "3+ years preferred" from becoming a
    hard rejection.
    """
    required: list[str] = []
    preferred: list[str] = []
    for sentence in _sentences(text):
        low = sentence.lower()
        if any(h in low for h in PREFERRED_HINTS) and not any(h in low for h in REQUIRED_HINTS):
            preferred.append(sentence)
        else:
            required.append(sentence)
    return "\n".join(required), "\n".join(preferred)


@dataclass
class Field:
    value: Any = None
    status: str = NOT_DISCLOSED
    evidence: str = ""

    @property
    def disclosed(self) -> bool:
        return self.status == DISCLOSED

    def as_dict(self) -> dict[str, Any]:
        value = self.value
        if isinstance(value, (datetime, date)):
            value = value.isoformat()
        return {"value": value, "status": self.status, "evidence": self.evidence}


@dataclass
class Requirements:
    degrees: list[str] = field(default_factory=list)
    degree_only: Field = field(default_factory=Field)
    degree: Field = field(default_factory=Field)
    branches: list[str] = field(default_factory=list)
    branch_restriction: Field = field(default_factory=Field)
    batches: list[int] = field(default_factory=list)
    batch: Field = field(default_factory=Field)
    min_experience_years: float | None = None
    max_experience_years: float | None = None
    experience: Field = field(default_factory=Field)
    fresher_friendly: bool = False
    min_percentage: float | None = None
    min_cgpa: float | None = None
    marks: Field = field(default_factory=Field)
    backlogs_allowed: bool | None = None
    backlogs: Field = field(default_factory=Field)
    age_limit: int | None = None
    age: Field = field(default_factory=Field)
    bond_months: int | None = None
    bond: Field = field(default_factory=Field)
    application_fee: str = ""
    fee: Field = field(default_factory=Field)
    salary_text: str = ""
    salary: Field = field(default_factory=Field)
    deadline: datetime | None = None
    deadline_field: Field = field(default_factory=Field)
    work_mode: str = "unknown"
    work_mode_field: Field = field(default_factory=Field)
    employment_kind: str = ""
    employment: Field = field(default_factory=Field)
    selection_steps: list[str] = field(default_factory=list)
    selection: Field = field(default_factory=Field)
    documents: list[str] = field(default_factory=list)
    documents_field: Field = field(default_factory=Field)
    required_skills: list[str] = field(default_factory=list)
    preferred_skills: list[str] = field(default_factory=list)
    mca_completed_required: bool = False
    mca_pursuing_allowed: bool = False

    def as_dict(self) -> dict[str, Any]:
        return {
            "degrees": self.degrees,
            "degree": self.degree.as_dict(),
            "degree_only": self.degree_only.as_dict(),
            "branches": self.branches,
            "branch_restriction": self.branch_restriction.as_dict(),
            "batches": self.batches,
            "batch": self.batch.as_dict(),
            "min_experience_years": self.min_experience_years,
            "max_experience_years": self.max_experience_years,
            "experience": self.experience.as_dict(),
            "fresher_friendly": self.fresher_friendly,
            "min_percentage": self.min_percentage,
            "min_cgpa": self.min_cgpa,
            "marks": self.marks.as_dict(),
            "backlogs_allowed": self.backlogs_allowed,
            "backlogs": self.backlogs.as_dict(),
            "age_limit": self.age_limit,
            "age": self.age.as_dict(),
            "bond_months": self.bond_months,
            "bond": self.bond.as_dict(),
            "application_fee": self.application_fee,
            "fee": self.fee.as_dict(),
            "salary_text": self.salary_text,
            "salary": self.salary.as_dict(),
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "deadline_field": self.deadline_field.as_dict(),
            "work_mode": self.work_mode,
            "work_mode_field": self.work_mode_field.as_dict(),
            "employment_kind": self.employment_kind,
            "employment": self.employment.as_dict(),
            "selection_steps": self.selection_steps,
            "selection": self.selection.as_dict(),
            "documents": self.documents,
            "documents_field": self.documents_field.as_dict(),
            "required_skills": self.required_skills,
            "preferred_skills": self.preferred_skills,
            "mca_completed_required": self.mca_completed_required,
            "mca_pursuing_allowed": self.mca_pursuing_allowed,
        }


def _first_match(pattern: str, text: str, flags: int = re.I) -> re.Match[str] | None:
    return re.search(pattern, text, flags)


def _snippet(text: str, start: int, end: int, width: int = 90) -> str:
    left = max(0, start - 25)
    right = min(len(text), end + width)
    return T.normalize(text[left:right]).strip(" .,;:-")


def _extract_degrees(text: str) -> tuple[list[str], Field]:
    found: list[str] = []
    evidence = ""
    for name, pattern, flags in DEGREE_TOKENS:
        match = re.search(pattern, text, flags)
        if match:
            found.append(name)
            if not evidence:
                evidence = _snippet(text, match.start(), match.end())
    if not found:
        return [], Field()
    return found, Field(value=found, status=DISCLOSED, evidence=evidence)


def _extract_degree_only(text: str) -> Field:
    pattern = re.compile(
        r"(?:only|strictly)\s+(?:for\s+)?(?:B\.?\s?Tech|B\.?\s?E|engineering)\b"
        r"|\b(?:B\.?\s?Tech|B\.?\s?E|engineering)\b[^.\n]{0,30}\bonly\b"
        r"|\bB\.?\s?Tech\s*(?:/|,|or)?\s*(?:B\.?\s?E)?\s*only\b"
        r"|\bB\.?\s?E\s*(?:/|,|or)?\s*B\.?\s?Tech\s*only\b"
        r"|\bmust\s+(?:be|have|hold)\s+(?:a\s+|an\s+)?(?:B\.?\s?Tech|B\.?\s?E|engineering)\b"
        r"|\bengineering\s+(?:graduates?|students?)\s+only\b",
        re.I,
    )
    match = pattern.search(text)
    if not match:
        return Field()
    return Field(value=True, status=DISCLOSED, evidence=_snippet(text, match.start(), match.end()))


def _extract_branches(text: str) -> tuple[list[str], Field]:
    found: list[str] = []
    evidence = ""
    for name, pattern in BRANCHES.items():
        match = re.search(pattern, text, re.I)
        if match:
            found.append(name)
            if not evidence:
                evidence = _snippet(text, match.start(), match.end())
    if not found:
        return [], Field()
    # Only a restriction when the text says so; a plain mention is context.
    restricted = bool(
        re.search(
            r"(?:only|must|preferably|eligible|branch|speciali[sz]ation|discipline)[^.]{0,60}"
            r"(?:computer\s+science|information\s+technology|\bcse\b|\bit\b|\bise\b|electronics|mechanical|civil)",
            text,
            re.I,
        )
    )
    field = Field(
        value=found,
        status=DISCLOSED if restricted else AMBIGUOUS,
        evidence=evidence,
    )
    return found, field


def _extract_batches(text: str) -> tuple[list[int], Field]:
    years: list[int] = []
    evidence = ""
    patterns = [
        r"(?:batch|graduating|graduation|pass(?:ing)?[\s-]?out|passout)\D{0,25}(20\d{2})",
        r"(20\d{2})\s*(?:batch|pass(?:ing)?[\s-]?out|graduates?)",
        r"(?:freshers?|graduates?)\s*(?:of|from)?\s*(20\d{2})\s*(?:-|–|to)\s*(20\d{2})",
    ]
    for pattern in patterns:
        for match in re.finditer(pattern, text, re.I):
            for value in match.groups():
                if value:
                    year = int(value)
                    if 2018 <= year <= 2032 and year not in years:
                        years.append(year)
            if not evidence:
                evidence = _snippet(text, match.start(), match.end())

    # A batch keyword followed by a list ("batch: 2024, 2025 and 2026") should
    # yield every year in the list, not just the first one.
    for anchor in re.finditer(
        r"(?:batch|graduating|graduation|pass(?:ing)?[\s-]?out|passout)[^.\n]{0,60}", text, re.I
    ):
        window = anchor.group(0)
        for value in re.findall(r"20\d{2}", window):
            year = int(value)
            if 2018 <= year <= 2032 and year not in years:
                years.append(year)
        if not evidence:
            evidence = _snippet(text, anchor.start(), anchor.end())

    if not years:
        return [], Field()
    return sorted(years), Field(value=sorted(years), status=DISCLOSED, evidence=evidence)


def _experience_range(required_text: str, title: str) -> tuple[float | None, float | None, bool]:
    low = T.parse_experience_years(required_text, title)
    high: float | None = low
    match = re.search(
        r"(\d{1,2})\s*(?:\+)?\s*(?:-|to|–)\s*(\d{1,2})\s*(?:\+)?\s*(?:years?|yrs?)",
        required_text,
        re.I,
    )
    if match:
        low, high = float(match.group(1)), float(match.group(2))
    else:
        plus = re.search(r"(\d{1,2})\s*\+\s*(?:years?|yrs?)", required_text, re.I)
        if plus:
            low = high = float(plus.group(1))
    fresher = bool(re.search(r"\b(fresher|freshers|entry[\s-]?level|no prior experience)\b", required_text, re.I))
    if fresher and low is None:
        low = high = 0.0
    return low, high, fresher


def _extract_deadline(text: str, explicit: datetime | None) -> Field:
    if explicit is not None:
        return Field(value=explicit, status=DISCLOSED, evidence="Provided by the source listing.")
    patterns = [
        r"(?:apply|application)\s*(?:by|before|until)\s*[:\-]?\s*([^.\n]{6,50})",
        r"(?:last\s+date|closing\s+date|deadline)(?:\s+to\s+apply)?\s*[:\-]?\s*([^.\n]{6,50})",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.I)
        if not match:
            continue
        raw = match.group(1)
        candidate = _parse_date_in(raw)
        if candidate:
            return Field(value=candidate, status=DISCLOSED, evidence=_snippet(text, match.start(), match.end()))
    return Field()


def _parse_date_in(value: str) -> datetime | None:
    parsed = T.parse_datetime(value.strip(" .;"))
    if parsed:
        return parsed
    # Find a date-shaped token inside a longer phrase.
    for token in re.findall(r"\d{1,2}[\s/-][A-Za-z0-9]+[\s/-]\d{2,4}|\d{4}-\d{2}-\d{2}", value):
        parsed = T.parse_datetime(token)
        if parsed:
            return parsed
    return None


def _extract_salary(text: str) -> tuple[str, Field]:
    pattern = re.compile(
        r"(?:stipend|salary|ctc|compensation|pay)[^.\n]{0,60}?"
        r"(?:₹|rs\.?|inr)\s*[\d,]+(?:\.\d+)?\s*(?:lpa|lakhs?|k|per\s+month|/month|a\s+month)?",
        re.I,
    )
    match = pattern.search(text)
    if not match:
        return "", Field()
    value = T.normalize(match.group(0)).strip()
    return value, Field(value=value, status=DISCLOSED, evidence=_snippet(text, match.start(), match.end()))


def _extract_work_mode(text: str) -> tuple[str, Field]:
    match = re.search(r"\bhybrid\b", text, re.I)
    if match:
        return "hybrid", Field(value="hybrid", status=DISCLOSED, evidence=_snippet(text, match.start(), match.end()))
    match = re.search(
        r"\b(?:fully\s+)?remote\b|\bwork\s+from\s+home\b|\bwfh\b|\banywhere\b",
        text,
        re.I,
    )
    if match and not re.search(r"\bno\s+remote\b|\bnot\s+(?:a\s+)?remote\b", text, re.I):
        return "remote", Field(value="remote", status=DISCLOSED, evidence=_snippet(text, match.start(), match.end()))
    match = re.search(
        r"\bon[\s-]?site\b|\bonsite\b|\bin[\s-]?office\b|\bwork\s+from\s+office\b|\bwfo\b",
        text,
        re.I,
    )
    if match:
        return "on_site", Field(value="on_site", status=DISCLOSED, evidence=_snippet(text, match.start(), match.end()))
    return "unknown", Field()


def _extract_employment(text: str, fallback: str) -> tuple[str, Field]:
    checks = [
        ("internship", r"\bintern(?:ship|s)?\b"),
        ("trainee", r"\btrainee\b|\bgraduate\s+trainee\b"),
        ("part_time", r"\bpart[\s-]?time\b"),
        ("contract", r"\bcontract(?:ual)?\b|\bfreelance\b"),
        ("full_time", r"\bfull[\s-]?time\b|\bpermanent\b"),
    ]
    for name, pattern in checks:
        match = re.search(pattern, text, re.I)
        if match:
            return name, Field(value=name, status=DISCLOSED, evidence=_snippet(text, match.start(), match.end()))
    if fallback:
        return fallback.lower().replace("-", "_").replace(" ", "_"), Field(
            value=fallback, status=DISCLOSED, evidence="Provided by the source listing."
        )
    return "", Field()


def _extract_selection(text: str) -> tuple[list[str], Field]:
    found: list[tuple[int, str]] = []
    for label, pattern in SELECTION_STEPS:
        match = re.search(pattern, text, re.I)
        if match:
            found.append((match.start(), label))
    if not found:
        return [], Field()
    ordered = [label for _pos, label in sorted(found)]
    return ordered, Field(
        value=ordered,
        status=DISCLOSED,
        evidence=f"Found {len(ordered)} process step(s) in the description.",
    )


def _extract_documents(text: str) -> tuple[list[str], Field]:
    found: list[str] = []
    for label, pattern in DOCUMENT_TERMS:
        if re.search(pattern, text, re.I):
            found.append(label)
    if not found:
        return [], Field()
    return found, Field(value=found, status=DISCLOSED, evidence="Documents named in the description.")


def _extract_skills(
    required_text: str, preferred_text: str, synonyms: dict[str, list[str]]
) -> tuple[list[str], list[str]]:
    required = sorted(T.match_synonyms(required_text, synonyms).keys()) if synonyms else []
    preferred = sorted(
        set(T.match_synonyms(preferred_text or required_text, synonyms).keys()) - set(required)
    ) if synonyms else []
    # Skills that are not in the synonym map still appear verbatim in
    # sentences such as "Rust and COBOL are required." Capture the named
    # items so a missing requirement is reported instead of hidden.
    explicit_required, explicit_preferred = _explicit_skill_mentions(required_text, preferred_text)
    required = _merge_skill_names(required, explicit_required)
    preferred = _merge_skill_names(preferred, [s for s in explicit_preferred if s.lower() not in {r.lower() for r in required}])
    return required, preferred


SKILL_STOPWORDS = {
    "experience",
    "candidate",
    "candidates",
    "applicant",
    "applicants",
    "you",
    "we",
    "they",
    "degree",
    "years",
    "year",
    "work",
    "team",
    "role",
    "position",
    "skills",
    "knowledge",
    "expertise",
    "proficiency",
    "familiarity",
    "background",
    "understanding",
    "ability",
    "strong",
    "good",
    "excellent",
    "solid",
    "basic",
    "advanced",
    "hands-on",
    "hands on",
    "prior",
    "relevant",
    "professional",
    "industry",
}

SKILL_FUNCTION_WORDS = {
    "a",
    "an",
    "the",
    "and",
    "or",
    "of",
    "for",
    "to",
    "in",
    "on",
    "at",
    "as",
    "with",
    "by",
    "from",
    "is",
    "are",
    "was",
    "were",
    "be",
    "been",
    "have",
    "has",
    "had",
    "will",
    "would",
    "should",
    "must",
    "can",
    "may",
    "you",
    "your",
    "we",
    "our",
    "they",
    "their",
    "this",
    "that",
    "these",
    "those",
    "not",
    "no",
    "requirement",
    "requirements",
    "required",
    "preferred",
    "desirable",
    "ability",
    "judgment",
    "judgement",
    "candidate",
    "candidates",
    "applicant",
    "applicants",
    "role",
    "position",
    "job",
    "team",
    "work",
    "working",
    "responsible",
    "responsibilities",
    "plus",
    "nice",
    "strong",
    "good",
    "excellent",
    "solid",
    "basic",
    "advanced",
    "prior",
    "relevant",
    "professional",
    "industry",
    "experience",
    "knowledge",
    "skills",
    "skill",
    "expertise",
    "proficiency",
    "familiarity",
    "background",
    "understanding",
    "years",
    "year",
}

# Course/requirements words from non-English listings that would otherwise be
# mistaken for a skill name.
NON_SKILL_WORDS = {
    "requisitos",
    "requisiti",
    "exigences",
    "anforderungen",
    "habilidades",
    "conocimientos",
    "kenntnisse",
    "erfahrung",
    "experiencia",
    "competencies",
}


def _looks_like_skill(name: str) -> bool:
    if name.lower() in NON_SKILL_WORDS:
        return False
    tokens = re.findall(r"[a-z0-9+#.]+", name.lower())
    if not tokens or len(tokens) > 4:
        return False
    if any(token in SKILL_FUNCTION_WORDS for token in tokens):
        return False
    return True


SKILL_CLAUSE_RE = re.compile(
    r"([A-Za-z0-9+#./&()\- ]{2,80}?)\s*(?:are|is)?\s*"
    r"(required|mandatory|essential|must[-\s]?have|preferred|nice\s+to\s+have|a\s+plus|desirable)\b",
    re.I,
)


def _clean_skill_name(value: str) -> str:
    name = re.sub(r"\b(?:experience|knowledge|skills?)\s+(?:in|of|with)\b", "", value, flags=re.I)
    name = re.sub(r"\b(?:strong|good|excellent|solid|basic|advanced|hands[-\s]?on|prior|relevant|professional|industry)\b", "", name, flags=re.I)
    name = re.sub(r"^(?:and|or|with|in|of|the|a|an)\b", "", name.strip(), flags=re.I)
    while True:
        cleaned = re.sub(r"\b(?:and|or|with|in|of|the|a|an|is|are)\s*$", "", name.strip(), flags=re.I)
        if cleaned == name:
            break
        name = cleaned
    return re.sub(r"\s+", " ", name).strip(" .,;:-/&")


def _split_skill_list(value: str) -> list[str]:
    parts = re.split(r"\s*(?:,|;|/|&|\band\b|\bor\b)\s*", value)
    out: list[str] = []
    for part in parts:
        name = _clean_skill_name(part)
        if not name or len(name) < 2 or len(name) > 32:
            continue
        if name.lower() in SKILL_STOPWORDS:
            continue
        if not _looks_like_skill(name):
            continue
        if not re.search(r"[A-Za-z]", name):
            continue
        if re.search(r"\b(?:experience|years?|candidates?|applicants?)\b", name, re.I):
            continue
        out.append(name)
    return out


def _explicit_skill_mentions(required_text: str, preferred_text: str) -> tuple[list[str], list[str]]:
    required: list[str] = []
    preferred: list[str] = []

    def scan(text: str, bucket: list[str]) -> None:
        for match in SKILL_CLAUSE_RE.finditer(text or ""):
            keyword = match.group(2).lower()
            if keyword in {"preferred", "nice to have", "a plus", "desirable"}:
                continue
            for name in _split_skill_list(match.group(1)):
                bucket.append(name)

    scan(required_text, required)

    for match in SKILL_CLAUSE_RE.finditer(preferred_text or ""):
        keyword = match.group(2).lower()
        if keyword not in {"preferred", "nice to have", "a plus", "desirable"}:
            continue
        for name in _split_skill_list(match.group(1)):
            preferred.append(name)

    return _merge_skill_names([], required), _merge_skill_names([], preferred)


def _merge_skill_names(base: list[str], extra: list[str]) -> list[str]:
    merged = list(base)
    seen = {item.lower() for item in merged}
    for item in extra:
        if item.lower() not in seen:
            merged.append(item)
            seen.add(item.lower())
    return sorted(merged, key=str.lower)


def extract_requirements(
    text: str,
    *,
    title: str = "",
    deadline: datetime | None = None,
    employment_type: str = "",
    location: str = "",
    synonyms: dict[str, list[str]] | None = None,
) -> Requirements:
    """Extract what the listing actually says, with evidence for each field."""
    text = text or ""
    required_text, preferred_text = split_required_preferred(text)
    req = Requirements()

    req.degrees, req.degree = _extract_degrees(text)
    req.degree_only = _extract_degree_only(text)
    req.branches, req.branch_restriction = _extract_branches(text)
    req.batches, req.batch = _extract_batches(text)

    low, high, fresher = _experience_range(required_text, title)
    req.min_experience_years, req.max_experience_years = low, high
    req.fresher_friendly = fresher or bool(re.search(r"\bintern(?:ship)?\b", title, re.I))
    if low is not None:
        req.experience = Field(
            value={"min": low, "max": high},
            status=DISCLOSED,
            evidence=f"Required experience: {low:g}–{high:g} year(s)."
            if high is not None and high != low
            else f"Required experience: {low:g} year(s).",
        )
    elif fresher:
        req.experience = Field(value={"min": 0, "max": 0}, status=DISCLOSED, evidence="Fresher-friendly listing.")

    percent = re.search(
        r"(?:minimum|at\s+least|aggregate|marks?|percentage)[^.\n]{0,30}?(\d{2}(?:\.\d+)?)\s*%"
        r"|(\d{2}(?:\.\d+)?)\s*%\s*(?:aggregate|marks?|or\s+above|minimum)",
        text,
        re.I,
    )
    cgpa = re.search(r"(\d(?:\.\d+)?)\s*(?:cgpa|gpa)\b", text, re.I)
    if percent:
        value = float(percent.group(1) or percent.group(2))
        if 30 <= value <= 100:
            req.min_percentage = value
    if cgpa:
        value = float(cgpa.group(1))
        if 4 <= value <= 10:
            req.min_cgpa = value
    if req.min_percentage or req.min_cgpa:
        parts = []
        if req.min_percentage:
            parts.append(f"{req.min_percentage:g}%")
        if req.min_cgpa:
            parts.append(f"{req.min_cgpa:g} CGPA")
        req.marks = Field(value=" / ".join(parts), status=DISCLOSED, evidence="Academic threshold stated.")

    no_backlog = re.search(r"\bno\s+(?:active\s+|standing\s+)?(?:backlogs?|arrears?)\b", text, re.I)
    backlog_allowed = re.search(r"\bbacklogs?\s+(?:are\s+)?(?:allowed|permitted|acceptable)\b", text, re.I)
    if no_backlog:
        req.backlogs_allowed = False
        req.backlogs = Field(value=False, status=DISCLOSED, evidence=_snippet(text, no_backlog.start(), no_backlog.end()))
    elif backlog_allowed:
        req.backlogs_allowed = True
        req.backlogs = Field(value=True, status=DISCLOSED, evidence=_snippet(text, backlog_allowed.start(), backlog_allowed.end()))

    age_patterns = [
        r"maximum\s+age(?:\s+limit)?(?:\s+of|\s+is|:)?\s*(\d{2})",
        r"age\s+(?:limit|must\s+be|should\s+be)(?:\s+below|\s+under)?\s*(\d{2})",
        r"not\s+(?:be\s+)?(?:more|older)\s+than\s*(\d{2})\s*years",
        r"below\s*(\d{2})\s*years\s+of\s+age",
    ]
    for pattern in age_patterns:
        match = re.search(pattern, text, re.I)
        if match:
            req.age_limit = int(match.group(1))
            req.age = Field(value=req.age_limit, status=DISCLOSED, evidence=_snippet(text, match.start(), match.end()))
            break

    bond = re.search(r"(\d+|one|two|three)\s*(month|year)s?\s*(?:service\s*)?(?:bond|agreement)", text, re.I)
    if not bond:
        bond = re.search(r"bond\s*(?:of|for)?\s*(\d+|one|two|three)\s*(month|year)s?", text, re.I)
    if bond:
        words = {"one": 1, "two": 2, "three": 3}
        raw_amount = bond.group(1).lower()
        amount = words.get(raw_amount, None)
        if amount is None:
            try:
                amount = int(raw_amount)
            except ValueError:
                amount = 0
        req.bond_months = amount * 12 if bond.group(2).lower().startswith("year") else amount
        req.bond = Field(
            value=req.bond_months,
            status=DISCLOSED,
            evidence=_snippet(text, bond.start(), bond.end()),
        )

    fee = re.search(
        r"(?:application|registration|examination)\s+fee[^.\n]{0,40}?(?:₹|rs\.?|inr)\s*([\d,]+)",
        text,
        re.I,
    )
    if fee:
        req.application_fee = f"₹{fee.group(1)}"
        req.fee = Field(value=req.application_fee, status=DISCLOSED, evidence=_snippet(text, fee.start(), fee.end()))

    req.salary_text, req.salary = _extract_salary(text)
    req.deadline_field = _extract_deadline(text, deadline)
    req.deadline = req.deadline_field.value if req.deadline_field.disclosed else None
    req.work_mode, req.work_mode_field = _extract_work_mode(f"{location} {text}")
    req.employment_kind, req.employment = _extract_employment(f"{employment_type} {text}", employment_type)
    req.selection_steps, req.selection = _extract_selection(text)
    req.documents, req.documents_field = _extract_documents(text)
    req.required_skills, req.preferred_skills = _extract_skills(required_text, preferred_text, synonyms or {})

    req.mca_completed_required = bool(
        re.search(
            r"(?:completed|passed|qualified)\s+mca\b|\bmca\s*(?:\(\s*)?(?:completed|passed)\b"
            r"|\bmca\s*(?:degree\s*)?(?:is\s*)?(?:mandatory|required|must)\b",
            text,
            re.I,
        )
    )
    req.mca_pursuing_allowed = bool(
        re.search(
            r"\bmca\s*(?:pursuing|pursued|in\s+progress|final\s+year|appearing)\b"
            r"|\bpursuing\s+mca\b",
            text,
            re.I,
        )
    )
    return req
