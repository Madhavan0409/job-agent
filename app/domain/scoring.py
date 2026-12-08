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
from app.domain.eligibility import ELIGIBLE, NOT_ELIGIBLE, evaluate_eligibility
from app.domain.profile import Profile
from app.domain.requirements import Requirements, extract_requirements

BAND_HIGH = "high_match"
BAND_APPROVAL = "approval_required"
BAND_LOW = "below_threshold"

SCORE_VERSION = "v3"

# Titles that are technical only in their marketing copy. A listing called
# "AI Content Writer" is not an AI engineering role.
NON_TECHNICAL_TITLE = re.compile(
    r"\b(writer|content\s+writer|copywriter|marketing|sales|business\s+development|"
    r"recruiter|talent\s+acquisition|graphic\s+designer|ui\s*/\s*ux|accountant|finance|"
    r"legal|customer\s+support|teacher|trainer|operations\s+executive)\b",
    re.I,
)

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
    work_mode: str = "unknown"
    company_domain: str = ""
    verification_level: str = "unverified"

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
    verdict: str = "POTENTIALLY ELIGIBLE — VERIFY"
    eligibility_reasons: list[str] = field(default_factory=list)
    eligibility_checks: list[dict[str, Any]] = field(default_factory=list)
    requirements: dict[str, Any] = field(default_factory=dict)
    missing_required_skills: list[str] = field(default_factory=list)
    preferred_skills: list[str] = field(default_factory=list)

    def sub_scores(self) -> dict[str, float]:
        """Named scores for the report.

        A mandatory eligibility failure is never outranked by a high skill
        score: the eligibility score is 0 for NOT ELIGIBLE regardless of the
        technical component.
        """
        eligibility = {"ELIGIBLE": 100.0, "NOT ELIGIBLE": 0.0}.get(self.verdict, 60.0)
        if self.verdict.startswith("INSUFFICIENT"):
            eligibility = 40.0
        return {
            "eligibility_match": eligibility,
            "technical_match": round(self.skills * 100, 1),
            "experience_match": round(self.experience * 100, 1),
            "location_match": round(self.location * 100, 1),
            "overall_suitability": round(self.total, 1),
        }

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
            "verdict": self.verdict,
            "eligibility_reasons": self.eligibility_reasons,
            "eligibility_checks": self.eligibility_checks,
            "requirements": self.requirements,
            "missing_required_skills": self.missing_required_skills,
            "preferred_skills": self.preferred_skills,
            "matched_skills": self.matched_skills,
            "matched_projects": self.matched_projects,
            "reasons": self.reasons,
            "blockers": self.blockers,
            "llm_used": self.llm_used,
            "model": self.model,
            "score_version": SCORE_VERSION,
            "sub_scores": self.sub_scores(),
        }


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def band_for(total: float, high: float | None = None, low: float | None = None) -> str:
    high = 85.0 if high is None else float(high)
    low = 70.0 if low is None else float(low)
    if total >= high:
        return BAND_HIGH
    if total >= low:
        return BAND_APPROVAL
    return BAND_LOW


# --------------------------------------------------------------------------
# Component: role relevance
# --------------------------------------------------------------------------
def role_relevance(
    job: JobInput, prefs: dict[str, Any], plan: dict[str, Any] | None = None
) -> tuple[float, str, list[str]]:
    roles = prefs.get("roles") or {}
    title = T.normalize(job.title)
    description = T.normalize(job.description)

    # A non-technical title cannot be rescued by the word "AI" in it.
    if NON_TECHNICAL_TITLE.search(title) and not re.search(
        r"\b(engineer|developer|scientist|analyst|architect|programmer|intern)\b", title
    ):
        return 0.0, "non_technical", []

    if plan:
        title_hits = T.contains_any(title, plan.get("title_patterns") or [])
        if title_hits:
            return 1.0, f"search:{plan.get('family', '')}", title_hits
        keyword_hits = T.contains_any(title, plan.get("keywords") or [])
        if keyword_hits:
            return 0.8, "search_keyword_title", keyword_hits
        desc_hits = T.contains_any(description, plan.get("title_patterns") or [])
        if len(desc_hits) >= 2:
            return 0.6, "search_description", desc_hits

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
    job_text: str,
    profile: Profile,
    prefs: dict[str, Any],
    required_skills: list[str] | None = None,
    preferred_skills: list[str] | None = None,
) -> tuple[float, list[str], list[str], list[str], list[str]]:
    """Return (score, matched, reasons, missing_required, preferred).

    Required and preferred skills are separated when the description marks
    them, so a "nice to have" tool never inflates the match and a missing
    required skill is named explicitly.
    """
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
        missing = sorted(set(required_skills or []))
        return (
            0.08,
            [],
            ["No overlap with the candidate's documented skills."]
            + ([f"Missing required skill(s): {', '.join(missing[:5])}"] if missing else []),
            missing,
            sorted(set(preferred_skills or [])),
        )

    score = min(1.0, 0.12 + 0.12 * len(matched_core) + 0.05 * (len(matched) - len(matched_core)))
    reasons = [
        f"{len(matched_core)} core skill(s) matched: {', '.join(matched_core[:6])}"
        if matched_core
        else "Only working-level skills matched.",
        f"Total documented skills matched: {len(matched)}",
    ]

    required = sorted(set(required_skills or []))
    # Compare canonical synonyms (what the listing asks for), not display
    # names, so "RAG" is not reported missing when the profile lists
    # "RAG (Retrieval-Augmented Generation)".
    matched_canonical = {name.lower() for name in found}
    missing = [skill for skill in required if skill.lower() not in matched_canonical]
    if required:
        coverage = (len(required) - len(missing)) / len(required)
        score *= 0.55 + 0.45 * coverage
        if missing:
            reasons.append(f"Missing required skill(s): {', '.join(missing[:5])}")
        else:
            reasons.append("All required skills are present in the profile.")
    preferred = sorted(set(preferred_skills or []) - set(required))
    if preferred:
        have = [s for s in preferred if s in matched]
        reasons.append(
            f"Preferred skills: {len(have)}/{len(preferred)} present"
            + (f" ({', '.join(have[:3])})" if have else "")
        )
    return round(score, 3), matched, reasons, missing, preferred


# --------------------------------------------------------------------------
# Component: education
# --------------------------------------------------------------------------
def score_education(
    job: JobInput,
    profile: Profile,
    prefs: dict[str, Any],
    requirements: Requirements | None = None,
) -> tuple[float, list[str], list[str], list[str]]:
    text = T.normalize(job.full_text)
    reasons: list[str] = []
    blockers: list[str] = []
    req = requirements or extract_requirements(
        job.full_text, title=job.title, synonyms=prefs.get("skill_synonyms") or {}
    )
    degrees = set(req.degrees)

    for pattern in DEGREE_STRICT_PATTERNS:
        if re.search(pattern, text):
            blockers.append("Listing requires B.Tech/B.E. only; candidate holds a BCA.")
            return 0.25, reasons, blockers, []

    if req.mca_completed_required:
        blockers.append(
            "Listing requires a completed MCA; the candidate is pursuing MCA (expected 2027)."
        )
        reasons.append("MCA is in progress, so a completed-MCA requirement is not satisfied.")
        return 0.2, reasons, blockers, []

    if req.degree_only.disclosed:
        if degrees & {"BCA", "MCA", "Any graduate", "Bachelor's"}:
            reasons.append("B.Tech-only wording, but BCA/MCA/graduates are also named.")
            return 1.0, reasons, blockers, []
        blockers.append(
            "Requires B.Tech/B.E./engineering graduates only; BCA/MCA are not accepted."
        )
        return 0.2, reasons, blockers, []

    if req.branch_restriction.status == "disclosed" and req.branches:
        if {"computer science", "information technology"} & set(req.branches):
            reasons.append("CS/IT branch accepted; BCA is a computer applications degree.")
            return 0.95, reasons, blockers, []
        blockers.append(
            f"Degree restricted to {', '.join(req.branches)} branches; BCA is not an engineering branch."
        )
        return 0.2, reasons, blockers, []

    accepted = [d.lower() for d in (prefs.get("eligibility", {}).get("accept_degrees") or [])]
    accepts_any = [d for d in accepted if d in text]
    bca_mentioned = "bca" in text
    mca_mentioned = "mca" in text
    cs_related = bool(
        re.search(r"computer science|information technology|computer applications|\bcs\b/?\bit\b", text)
    )
    btech = bool(re.search(r"\bb\.?\s?tech\b|\bb\.?\s?e\b", text))
    masters_strict = bool(
        re.search(r"master'?s degree (is )?required|m\.?\s?tech (is )?(mandatory|required)", text)
    )

    if bca_mentioned or mca_mentioned:
        score = 1.0
        reasons.append("Listing explicitly accepts BCA/MCA.")
    elif accepts_any:
        score = 1.0
        reasons.append(f"Education requirement open to the candidate ({accepts_any[0]}).")
    elif masters_strict:
        score = 0.45
        reasons.append("Prefers a master's degree; candidate is pursuing MCA.")
    elif cs_related:
        score = 0.85
        reasons.append("CS/IT-related degree mentioned; BCA is related but branch wording needs checking.")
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
    job: JobInput,
    profile: Profile,
    prefs: dict[str, Any],
    required_years: float | None,
    requirements: Requirements | None = None,
) -> tuple[float, list[str], list[str]]:
    max_years = float(prefs.get("eligibility", {}).get("max_required_experience_years", 2))
    reasons: list[str] = []
    blockers: list[str] = []

    years = required_years
    if years is None and requirements is not None:
        years = requirements.min_experience_years
    if years is None:
        years = T.parse_experience_years(job.description, job.title)
    if job.experience_text:
        parsed = T.parse_experience_years(job.experience_text, "")
        if parsed is not None and (years is None or parsed > years):
            years = parsed
    if years is None:
        years = requirements.min_experience_years if requirements is not None else None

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
def score_location(
    job: JobInput, prefs: dict[str, Any], profile: Profile | None = None
) -> tuple[float, list[str], list[str]]:
    loc = T.normalize(job.location)
    combined = T.normalize(f"{job.location} {job.work_mode} {job.description[:1500]}")
    reasons: list[str] = []
    blockers: list[str] = []
    remote = bool(job.remote or job.work_mode == "remote")

    willing_relocate = False
    if profile is not None:
        candidate = (profile.raw or {}).get("candidate") or {}
        willing_relocate = bool(candidate.get("willing_relocate", False))

    foreign_only = T.contains_any(combined, prefs.get("location", {}).get("foreign_markers") or [])
    if foreign_only:
        reasons.append(f"Remote role restricted to another region ({foreign_only[0]}).")
        return 0.1, reasons, blockers

    if "bengaluru" in loc or "bangalore" in loc:
        reasons.append("Based in Bengaluru (candidate's city).")
        return 1.0, reasons, blockers

    if "india" in loc:
        if remote:
            reasons.append("Remote role open to India.")
            return 1.0, reasons, blockers
        if willing_relocate:
            reasons.append("On-site role elsewhere in India; the profile accepts relocation.")
            return 0.7, reasons, blockers
        reasons.append("On-site role elsewhere in India; relocation is not preferred.")
        return 0.45, reasons, blockers

    if remote or any(token in loc for token in ("remote", "anywhere", "worldwide", "global")):
        reasons.append("Remote role; candidate can work from Bengaluru.")
        return 0.85, reasons, blockers

    cities = [city for city in INDIA_CITIES if city in loc]
    if cities:
        reasons.append(f"India-based role in {cities[0]}; relocation not preferred.")
        return 0.45, reasons, blockers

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
def _thresholds(prefs: dict[str, Any]) -> tuple[float, float]:
    daily = prefs.get("daily") or {}
    high = float(daily.get("min_score_to_autosubmit", 85))
    low = float(daily.get("min_score_to_prepare", 70))
    if low > high:
        low, high = high, low
    return high, low


def score_job(
    job: JobInput,
    profile: Profile,
    prefs: dict[str, Any],
    llm_extra: dict[str, Any] | None = None,
    model: str = "deterministic",
    plan: dict[str, Any] | None = None,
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

    synonyms = prefs.get("skill_synonyms") or {}
    requirements = extract_requirements(
        job.description,
        title=job.title,
        deadline=job.deadline,
        employment_type=job.employment_type,
        location=job.location,
        synonyms=synonyms,
    )
    if job.work_mode and job.work_mode != "unknown":
        requirements.work_mode = job.work_mode

    job_text = job.full_text
    extra_skills: list[str] = []
    required_years: float | None = None
    if llm_extra:
        # LLM output may add detail but never removes a deterministic fact.
        extra_skills = [s for s in (llm_extra.get("required_skills") or []) if isinstance(s, str)]
        if extra_skills:
            job_text += " " + " ".join(extra_skills)
            for skill in extra_skills:
                if skill not in requirements.required_skills:
                    requirements.required_skills.append(skill)
        try:
            value = llm_extra.get("min_years")
            candidate_years = float(value) if value is not None else None
        except (TypeError, ValueError):
            candidate_years = None
        if candidate_years is not None:
            if requirements.min_experience_years is None:
                requirements.min_experience_years = candidate_years
            required_years = max(requirements.min_experience_years, candidate_years)

    relevance, family, family_hits = role_relevance(job, prefs, plan)
    blockers: list[str] = []

    skills, matched_skills, skill_reasons, missing_skills, preferred_skills = score_skills(
        job_text,
        profile,
        prefs,
        required_skills=requirements.required_skills,
        preferred_skills=requirements.preferred_skills,
    )
    education, edu_reasons, edu_blockers, _ = score_education(job, profile, prefs, requirements)
    experience, exp_reasons, exp_blockers = score_experience(
        job, profile, prefs, required_years, requirements
    )
    projects, matched_projects, project_reasons = score_projects(job_text, profile, prefs)
    location, loc_reasons, loc_blockers = score_location(job, prefs, profile)
    opportunity, opp_reasons, opp_blockers = score_opportunity(job, prefs)

    eligibility_result = evaluate_eligibility(
        requirements=requirements,
        profile=profile,
        title=job.title,
        location=job.location,
        remote=job.remote,
        work_mode=job.work_mode,
        deadline=job.deadline,
        description=job.description,
    )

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

    # A deterministic NOT ELIGIBLE verdict caps the score below the prepare
    # threshold, so an ineligible listing can never enter the approval queue.
    if eligibility_result.verdict == NOT_ELIGIBLE:
        blockers.append("Hard eligibility criterion failed (see eligibility reasons).")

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

    if eligibility_result.verdict == NOT_ELIGIBLE or blockers:
        eligibility = "rejected"
    elif (
        eligibility_result.verdict != ELIGIBLE
        or experience == 0.7
        or relevance <= 0.45
        or missing_skills
    ):
        eligibility = "needs_review"
    else:
        eligibility = "eligible"

    high, low = _thresholds(prefs)

    reasons: list[str] = []
    reasons.extend(skill_reasons + edu_reasons + exp_reasons + project_reasons + loc_reasons + opp_reasons)
    if family_hits:
        reasons.append(f"Role family: {family} ({', '.join(family_hits[:3])}).")
    if missing_skills:
        reasons.append(f"Missing required skills: {', '.join(missing_skills[:6])}.")

    return ScoreBreakdown(
        total=total,
        skills=skills,
        education=education,
        experience=experience,
        projects=projects,
        location=location,
        opportunity=opportunity,
        band=band_for(total, high, low),
        eligibility=eligibility,
        role_family=family,
        matched_skills=matched_skills,
        matched_projects=matched_projects,
        reasons=reasons,
        blockers=blockers,
        required_years=(
            required_years
            if required_years is not None
            else requirements.min_experience_years
        ),
        llm_used=bool(llm_extra),
        model=model if llm_extra else "deterministic",
        verdict=eligibility_result.verdict,
        eligibility_reasons=eligibility_result.reasons,
        eligibility_checks=eligibility_result.checks,
        requirements=requirements.as_dict(),
        missing_required_skills=missing_skills,
        preferred_skills=preferred_skills,
    )
