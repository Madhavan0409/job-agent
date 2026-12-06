"""Deterministic, weighted job matching (spec §7).

Weights: skills 30%, education 15%, experience 15%, projects 20%,
location 10%, opportunity 10%. The LLM may enrich extraction but never
creates a fact about the candidate and never overrides a hard blocker.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any

from app.domain import text as T
from app.domain.profile import Profile

BAND_HIGH = "high_match"
BAND_APPROVAL = "approval_required"
BAND_LOW = "below_threshold"

SCORE_VERSION = "v1"

INDIA_CITIES = [
    "bengaluru",
    "bangalore",
    "hyderabad",
    "pune",
    "mumbai",
    "chennai",
    "delhi",
    "noida",
    "gurgaon",
    "gurugram",
    "kolkata",
    "ahmedabad",
    "kochi",
    "coimbatore",
    "mysuru",
    "mysore",
    "trivandrum",
    "jaipur",
    "indore",
    "india",
]

DEGREE_STRICT_PATTERNS = [
    r"\bonly\s+b\.?\s?tech\b",
    r"\bb\.?\s?tech\s+only\b",
    r"\bmust\s+(?:have|hold)\s+(?:a\s+)?b\.?\s?tech\b",
    r"\bb\.?\s?e\.?\s*(?:/|or)\s*b\.?\s?tech\s+(?:is\s+)?(?:mandatory|required)\b",
]


@dataclass
class JobInput:
    title: str
    description: str = ""
    company: str = ""
    location: str = ""
    remote: bool = False
    salary_text: str = ""
    employment_type: str = ""
    experience_text: str = ""
    education_text: str = ""
    tags: list[str] = field(default_factory=list)
    posted_at: datetime | None = None
    deadline: datetime | None = None
    source_key: str = ""

    @property
    def full_text(self) -> str:
        return " ".join(
            part
            for part in [
                self.title,
                self.description,
                self.location,
                self.salary_text,
                self.employment_type,
                self.experience_text,
                self.education_text,
                " ".join(self.tags or []),
            ]
            if part
        )


@dataclass
class ScoreBreakdown:
    total: float = 0.0
    skills: float = 0.0
    education: float = 0.0
    experience: float = 0.0
    projects: float = 0.0
    location: float = 0.0
    opportunity: float = 0.0
    band: str = BAND_LOW
    eligibility: str = "needs_review"
    role_family: str = ""
    matched_skills: list[str] = field(default_factory=list)
    matched_projects: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)
    required_years: float | None = None
    llm_used: bool = False
    model: str = "deterministic"

    def as_dict(self) -> dict[str, Any]:
        return {
            "total_score": self.total,
            "skills_score": self.skills,
            "education_score": self.education,
            "experience_score": self.experience,
            "projects_score": self.projects,
            "location_score": self.location,
            "opportunity_score": self.opportunity,
            "band": self.band,
            "eligibility": self.eligibility,
            "matched_skills": self.matched_skills,
            "matched_projects": self.matched_projects,
            "reasons": self.reasons,
            "blockers": self.blockers,
            "llm_used": self.llm_used,
            "model": self.model,
            "score_version": SCORE_VERSION,
        }


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def band_for(total: float) -> str:
    if total >= 85:
        return BAND_HIGH
    if total >= 70:
        return BAND_APPROVAL
    return BAND_LOW


# --------------------------------------------------------------------------
# Component: role relevance
# --------------------------------------------------------------------------
def role_relevance(job: JobInput, prefs: dict[str, Any]) -> tuple[float, str, list[str]]:
    roles = prefs.get("roles") or {}
    title = T.normalize(job.title)
    description = T.normalize(job.description)

    for family, key in (("priority_1", "priority_1"), ("priority_2", "priority_2"), ("adjacent", "adjacent")):
        hits = T.contains_any(title, roles.get(key) or [])
        if hits:
            return 1.0, family, hits

    keyword_hits = T.contains_any(title, roles.get("title_keywords") or [])
    if keyword_hits:
        return 0.8, "keyword_title", keyword_hits

    desc_hits = T.contains_any(description, roles.get("title_keywords") or [])
    if len(desc_hits) >= 3:
        return 0.65, "keyword_description", desc_hits
    if len(desc_hits) >= 1:
        return 0.45, "weak_description", desc_hits
    return 0.0, "none", []


# --------------------------------------------------------------------------
# Component: skills
# --------------------------------------------------------------------------
def score_skills(
    job_text: str, profile: Profile, prefs: dict[str, Any]
) -> tuple[float, list[str], list[str]]:
    synonyms: dict[str, list[str]] = prefs.get("skill_synonyms") or {}
    known_map: dict[str, str] = {}
    for skill in profile.all_skills:
        known_map[skill.lower()] = skill
        known_map[re.split(r"\s*\(", skill)[0].strip().lower()] = skill
    core_map: dict[str, str] = {}
    for skill in profile.core_skills:
        core_map[skill.lower()] = skill
        core_map[re.split(r"\s*\(", skill)[0].strip().lower()] = skill

    found = T.match_synonyms(job_text, synonyms)
    matched = [known_map[skill.lower()] for skill in found if skill.lower() in known_map]
    matched_core = [skill for skill in matched if skill.lower() in core_map]

    if not matched:
        return 0.08, [], ["No overlap with the candidate's documented skills."]

    score = min(1.0, 0.12 + 0.12 * len(matched_core) + 0.05 * (len(matched) - len(matched_core)))
    reasons = [
        f"{len(matched_core)} core skill(s) matched: {', '.join(matched_core[:6])}"
        if matched_core
        else "Only working-level skills matched.",
        f"Total documented skills matched: {len(matched)}",
    ]
    return round(score, 3), matched, reasons


# --------------------------------------------------------------------------
# Component: education
# --------------------------------------------------------------------------
def score_education(job: JobInput, profile: Profile, prefs: dict[str, Any]) -> tuple[float, list[str], list[str], list[str]]:
    text = T.normalize(job.full_text)
    reasons: list[str] = []
    blockers: list[str] = []

    for pattern in DEGREE_STRICT_PATTERNS:
        if re.search(pattern, text):
            blockers.append("Listing requires B.Tech/B.E. only; candidate holds a BCA.")
            return 0.25, reasons, blockers, []

    accepted = [d.lower() for d in (prefs.get("eligibility", {}).get("accept_degrees") or [])]
    accepts_any = [d for d in accepted if d in text]
    mca_mentioned = "mca" in text
    bca_mentioned = "bca" in text
    cs_related = bool(re.search(r"computer science|information technology|computer applications|\bcs\b/?\bit\b", text))
    btech = bool(re.search(r"\bb\.?\s?tech\b|\bb\.?\s?e\b", text))
    masters_strict = bool(re.search(r"master'?s degree (is )?required|m\.?\s?tech (is )?(mandatory|required)", text))

    if masters_strict:
        score = 0.45
        reasons.append("Prefers a master's degree; candidate is pursuing MCA.")
    elif bca_mentioned or mca_mentioned:
        score = 1.0
        reasons.append("Listing explicitly accepts BCA/MCA.")
    elif accepts_any:
        score = 1.0
        reasons.append(f"Education requirement open to the candidate ({accepts_any[0]}).")
    elif cs_related:
        score = 0.95
        reasons.append("Requires a CS/IT-related degree; BCA qualifies.")
    elif btech:
        score = 0.75
        reasons.append("B.Tech is mentioned (not mandatory); BCA may still be considered.")
    elif re.search(r"bachelor'?s|graduate|degree", text):
        score = 0.9
        reasons.append("Requires a bachelor's degree; BCA satisfies this.")
    else:
        score = 0.8
        reasons.append("No explicit education requirement.")
    return score, reasons, blockers, []


# --------------------------------------------------------------------------
# Component: experience
# --------------------------------------------------------------------------
def score_experience(
    job: JobInput, profile: Profile, prefs: dict[str, Any], required_years: float | None
) -> tuple[float, list[str], list[str]]:
    max_years = float(prefs.get("eligibility", {}).get("max_required_experience_years", 2))
    reasons: list[str] = []
    blockers: list[str] = []

    years = required_years
    if years is None:
        years = T.parse_experience_years(job.description, job.title)
    if job.experience_text:
        parsed = T.parse_experience_years(job.experience_text, "")
        if parsed is not None and (years is None or parsed > years):
            years = parsed

    if years is None:
        score = 0.7
        reasons.append("Experience requirement not stated; verify before submitting.")
        return score, reasons, blockers

    if years <= 0:
        score = 1.0
        reasons.append("Fresher-friendly listing (0 years required).")
    elif years <= 1:
        score = 0.85
        reasons.append(f"Requires {years:g} year(s); fresher-adjacent, review required.")
    elif years <= max_years:
        score = 0.6
        reasons.append(f"Requires {years:g} years; candidate has training/internship experience only.")
    elif years <= max_years + 1:
        score = 0.2
        blockers.append(f"Requires {years:g} years of experience; candidate is a fresher.")
    else:
        score = 0.0
        blockers.append(f"Requires {years:g}+ years of experience; not a fresher role.")
    return score, reasons, blockers


# --------------------------------------------------------------------------
# Component: projects
# --------------------------------------------------------------------------
def score_projects(job_text: str, profile: Profile, prefs: dict[str, Any]) -> tuple[float, list[str], list[str]]:
    signals: dict[str, list[str]] = prefs.get("project_signals") or {}
    matched: dict[str, list[str]] = {}
    for project, keywords in signals.items():
        hits = T.contains_any(job_text, keywords)
        if hits:
            matched[project] = hits

    if not matched:
        return 0.15, [], ["No direct link between the job description and the candidate's projects."]

    score = min(1.0, 0.35 + 0.28 * len(matched))
    reasons = [f"{len(matched)} project(s) align with the description."]
    for project, hits in list(matched.items())[:3]:
        reasons.append(f"{project}: matched {', '.join(hits[:4])}")
    return round(score, 3), list(matched.keys()), reasons


# --------------------------------------------------------------------------
# Component: location
# --------------------------------------------------------------------------
def score_location(job: JobInput, prefs: dict[str, Any]) -> tuple[float, list[str], list[str]]:
    loc = T.normalize(job.location)
    combined = T.normalize(f"{job.location} {job.description[:1500]}")
    reasons: list[str] = []
    blockers: list[str] = []

    foreign_only = T.contains_any(combined, prefs.get("location", {}).get("foreign_markers") or [])
    if foreign_only:
        reasons.append(f"Remote role restricted to another region ({foreign_only[0]}).")
        return 0.1, reasons, blockers

    if "bengaluru" in loc or "bangalore" in loc:
        reasons.append("Based in Bengaluru (candidate's city).")
        return 1.0, reasons, blockers

    if "india" in loc:
        if job.remote or "remote" in loc:
            reasons.append("Remote role open to India.")
            return 1.0, reasons, blockers
        reasons.append("On-site role elsewhere in India.")
        return 0.55, reasons, blockers

    if job.remote or any(token in loc for token in ("remote", "anywhere", "worldwide", "global")):
        # Worldwide remote, candidate can work from Bengaluru.
        reasons.append("Remote role; candidate can work from Bengaluru.")
        return 0.85, reasons, blockers

    cities = [city for city in INDIA_CITIES if city in loc]
    if cities:
        reasons.append(f"India-based role in {cities[0]}; relocation not preferred.")
        return 0.5, reasons, blockers

    if not loc:
        reasons.append("Location not stated.")
        return 0.55, reasons, blockers

    reasons.append(f"Location '{job.location}' is outside the preferred area.")
    return 0.25, reasons, blockers


# --------------------------------------------------------------------------
# Component: opportunity quality
# --------------------------------------------------------------------------
def score_opportunity(job: JobInput, prefs: dict[str, Any]) -> tuple[float, list[str], list[str]]:
    opp = prefs.get("opportunity") or {}
    score = 0.0
    reasons: list[str] = []
    blockers: list[str] = []

    salary = T.normalize(job.salary_text)
    if salary and not any(x in salary for x in ("not disclosed", "unknown", "n/a")):
        score += 0.28
        reasons.append(f"Salary disclosed: {job.salary_text[:60]}")

    paid_hits = T.contains_any(job.full_text, opp.get("paid_markers") or [])
    if paid_hits:
        score += 0.15
        reasons.append("Compensation/stipend mentioned.")

    type_hits = T.contains_any(job.employment_type or job.full_text[:2000], opp.get("good_employment_types") or [])
    if type_hits:
        score += 0.18
        reasons.append(f"Employment type: {job.employment_type or type_hits[0]}.")

    if len(job.description or "") >= int(opp.get("min_description_chars", 400)):
        score += 0.15
        reasons.append("Detailed description (likely a real, specific role).")

    age = T.days_since(job.posted_at)
    if age is not None:
        if age <= 7:
            score += 0.14
            reasons.append(f"Posted {age} day(s) ago.")
        elif age <= 30:
            score += 0.06
            reasons.append(f"Posted {age} days ago.")

    if job.company:
        score += 0.1

    unpaid = T.contains_any(job.full_text, prefs.get("eligibility", {}).get("unpaid_markers") or [])
    if unpaid:
        blockers.append(f"Unpaid opportunity ({unpaid[0]}).")
        score = min(score, 0.2)

    if job.deadline and job.deadline < _now():
        blockers.append(f"Application deadline passed ({job.deadline:%d %b %Y}).")

    return round(min(1.0, max(0.1, score)), 3), reasons, blockers


# --------------------------------------------------------------------------
# Orchestration
# --------------------------------------------------------------------------
def score_job(
    job: JobInput,
    profile: Profile,
    prefs: dict[str, Any],
    llm_extra: dict[str, Any] | None = None,
    model: str = "deterministic",
) -> ScoreBreakdown:
    weights = prefs.get("weights") or {}
    w = {
        "skills": float(weights.get("skills", 0.30)),
        "education": float(weights.get("education", 0.15)),
        "experience": float(weights.get("experience", 0.15)),
        "projects": float(weights.get("projects", 0.20)),
        "location": float(weights.get("location", 0.10)),
        "opportunity": float(weights.get("opportunity", 0.10)),
    }
    total_weight = sum(w.values()) or 1.0

    job_text = job.full_text
    extra_skills: list[str] = []
    required_years: float | None = None
    if llm_extra:
        extra_skills = [s for s in (llm_extra.get("required_skills") or []) if isinstance(s, str)]
        if extra_skills:
            job_text += " " + " ".join(extra_skills)
        try:
            value = llm_extra.get("min_years")
            required_years = float(value) if value is not None else None
        except (TypeError, ValueError):
            required_years = None

    relevance, family, family_hits = role_relevance(job, prefs)
    blockers: list[str] = []

    skills, matched_skills, skill_reasons = score_skills(job_text, profile, prefs)
    education, edu_reasons, edu_blockers, _ = score_education(job, profile, prefs)
    experience, exp_reasons, exp_blockers = score_experience(job, profile, prefs, required_years)
    projects, matched_projects, project_reasons = score_projects(job_text, profile, prefs)
    location, loc_reasons, loc_blockers = score_location(job, prefs)
    opportunity, opp_reasons, opp_blockers = score_opportunity(job, prefs)

    blockers.extend(edu_blockers + exp_blockers + loc_blockers + opp_blockers)

    excluded = []
    title = T.normalize(job.title)
    for pattern in prefs.get("roles", {}).get("exclude_title_patterns") or []:
        if re.search(pattern, title):
            excluded.append(pattern)
    if excluded:
        blockers.append(f"Seniority mismatch: title '{job.title}' is above fresher level.")

    if relevance == 0.0:
        blockers.append("Not an AI / data / Python role (no relevant role keywords).")

    components = {
        "skills": skills,
        "education": education,
        "experience": experience,
        "projects": projects,
        "location": location,
        "opportunity": opportunity,
    }
    total = sum(components[k] * w[k] for k in components) / total_weight * 100
    # Role relevance is a gate multiplier: a Python role with zero relevance
    # should never outrank a genuine AI role.
    total = total * (0.6 + 0.4 * relevance)
    if blockers:
        total = min(total, 40.0)
    total = round(min(100.0, max(0.0, total)), 1)

    if blockers:
        eligibility = "rejected"
    elif experience == 0.7 or relevance <= 0.45:
        eligibility = "needs_review"
    else:
        eligibility = "eligible"

    reasons: list[str] = []
    reasons.extend(skill_reasons + edu_reasons + exp_reasons + project_reasons + loc_reasons + opp_reasons)
    if family_hits:
        reasons.append(f"Role family: {family} ({', '.join(family_hits[:3])}).")

    return ScoreBreakdown(
        total=total,
        skills=skills,
        education=education,
        experience=experience,
        projects=projects,
        location=location,
        opportunity=opportunity,
        band=band_for(total),
        eligibility=eligibility,
        role_family=family,
        matched_skills=matched_skills,
        matched_projects=matched_projects,
        reasons=reasons,
        blockers=blockers,
        required_years=required_years,
        llm_used=bool(llm_extra),
        model=model if llm_extra else "deterministic",
    )
