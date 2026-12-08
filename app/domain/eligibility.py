"""Eligibility engine.

Verdicts are exactly one of:

* ``ELIGIBLE`` - every disclosed mandatory criterion is satisfied.
* ``POTENTIALLY ELIGIBLE - VERIFY`` - nothing disclosed rules the candidate
  out, but at least one criterion is unknown or ambiguous.
* ``NOT ELIGIBLE`` - a disclosed mandatory criterion excludes the candidate.
* ``INSUFFICIENT INFORMATION`` - no usable job description or structured
  requirement was available to evaluate at all.

A missing fact is never treated as a pass, and an employer restriction is
never silently relaxed. Preference mismatches (location, unpaid work) are
reported as soft notes so they do not masquerade as legal ineligibility.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from app.domain import text as T
from app.domain.profile import Profile
from app.domain.requirements import Requirements

ELIGIBLE = "ELIGIBLE"
POTENTIALLY = "POTENTIALLY ELIGIBLE \u2014 VERIFY"
NOT_ELIGIBLE = "NOT ELIGIBLE"
INSUFFICIENT = "INSUFFICIENT INFORMATION"

PASS = "pass"
FAIL = "fail"
UNKNOWN = "unknown"
NOTE = "note"

FOREIGN_ONLY = (
    "usa only",
    "us only",
    "united states only",
    "europe only",
    "uk only",
    "canada only",
    "emea only",
    "remote (us)",
    "remote - us",
)


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


@dataclass
class CandidateFacts:
    degrees: list[str] = field(default_factory=list)
    completed_batches: list[int] = field(default_factory=list)
    pursuing_batches: list[int] = field(default_factory=list)
    years_experience: float = 0.0
    location: str = ""
    willing_relocate: bool = False
    willing_remote: bool = True
    marks_known: bool = False

    @property
    def all_batches(self) -> list[int]:
        return sorted(set(self.completed_batches + self.pursuing_batches))


def candidate_facts(profile: Profile) -> CandidateFacts:
    """Read facts from profile.yaml only. Nothing is inferred beyond the file."""
    candidate = (profile.raw or {}).get("candidate") or {}
    degrees: list[str] = []
    completed: list[int] = []
    pursuing: list[int] = []
    for entry in profile.education:
        degree = str(entry.get("degree") or "")
        status = str(entry.get("status") or "")
        year_text = str(entry.get("year") or "")
        if not degree:
            continue
        degrees.append(degree)
        years = [int(y) for y in re.findall(r"(20\d{2})", year_text)]
        if not years:
            continue
        if "pursu" in status.lower():
            pursuing.extend(years)
        elif "graduat" in status.lower() or "complet" in status.lower():
            completed.extend(years)

    answers = profile.answers or {}
    grad_year = str(answers.get("graduation_year") or "")
    for value in re.findall(r"(20\d{2})", grad_year):
        year = int(value)
        if year not in completed:
            completed.append(year)

    return CandidateFacts(
        degrees=degrees,
        completed_batches=sorted(completed),
        pursuing_batches=sorted(pursuing),
        years_experience=float(profile.years_experience or 0),
        location=str(candidate.get("location") or profile.location or ""),
        willing_relocate=bool(candidate.get("willing_relocate", False)),
        willing_remote=bool(candidate.get("willing_remote", True)),
        # profile.yaml currently has no marks/CGPA/backlog/age fields; keep
        # this False so the engine reports "unknown" instead of guessing.
        marks_known=bool(answers.get("marks") or answers.get("cgpa")),
    )


@dataclass
class EligibilityResult:
    verdict: str = POTENTIALLY
    reasons: list[str] = field(default_factory=list)
    checks: list[dict[str, Any]] = field(default_factory=list)

    def add(
        self,
        criterion: str,
        status: str,
        detail: str,
        *,
        hard: bool = False,
        blocking: bool | None = None,
    ) -> None:
        """Record one criterion.

        ``blocking`` controls whether the criterion can change the verdict.
        It defaults to True for FAIL/UNKNOWN and False for PASS/NOTE, so a
        preference note (relocation, unpaid) never masquerades as legal
        ineligibility.
        """
        if blocking is None:
            blocking = status in {FAIL, UNKNOWN}
        self.checks.append(
            {
                "criterion": criterion,
                "status": status,
                "detail": detail,
                "hard": hard,
                "blocking": blocking,
            }
        )
        if status in {FAIL, UNKNOWN, NOTE} and detail:
            self.reasons.append(detail)

    def finalise(self, *, insufficient: bool = False) -> "EligibilityResult":
        if any(c["status"] == FAIL for c in self.checks):
            self.verdict = NOT_ELIGIBLE
        elif insufficient:
            self.verdict = INSUFFICIENT
        elif any(c["status"] == UNKNOWN and c.get("blocking", True) for c in self.checks):
            self.verdict = POTENTIALLY
        else:
            self.verdict = ELIGIBLE
        return self

    def as_dict(self) -> dict[str, Any]:
        return {"verdict": self.verdict, "reasons": self.reasons, "checks": self.checks}


def _degree_check(req: Requirements, facts: CandidateFacts, result: EligibilityResult) -> None:
    degrees = set(req.degrees)
    has_bca_or_mca = bool(degrees & {"BCA", "MCA"})
    open_degree = bool(degrees & {"Any graduate", "Bachelor's"})
    engineering_only = req.degree_only.disclosed

    if req.mca_completed_required:
        result.add(
            "Degree",
            FAIL,
            "Requires a completed MCA; the profile states MCA is pursuing (expected 2027).",
            hard=True,
        )
        return

    if engineering_only:
        if has_bca_or_mca or open_degree:
            result.add(
                "Degree",
                PASS,
                "B.Tech-only wording, but the listing also names BCA/MCA/graduates.",
            )
        else:
            result.add(
                "Degree",
                FAIL,
                "Requires B.Tech/B.E./engineering graduates only; BCA/MCA are not accepted.",
                hard=True,
            )
        return

    if has_bca_or_mca:
        result.add("Degree", PASS, "Listing explicitly names BCA/MCA.")
        return

    if open_degree:
        result.add("Degree", PASS, "Open to any graduate or bachelor's degree.")
        return

    if req.branch_restriction.status == "disclosed" and req.branches:
        cs = {"computer science", "information technology"} & set(req.branches)
        if cs:
            result.add("Degree", PASS, f"Branch accepted: {', '.join(sorted(cs))}.")
        else:
            result.add(
                "Degree",
                FAIL,
                f"Restricted to branches {', '.join(sorted(req.branches))}; BCA is a computer applications degree, not an engineering branch.",
                hard=True,
            )
        return

    if "Master's" in degrees and not has_bca_or_mca:
        result.add(
            "Degree",
            UNKNOWN,
            "Master's degree requested; MCA is in progress, so completion cannot be claimed.",
        )
        return

    if degrees & {"B.Tech", "B.E"}:
        result.add(
            "Degree",
            UNKNOWN,
            "Engineering degree mentioned without an explicit BCA/MCA exemption; confirm whether computer applications graduates are accepted.",
        )
        return

    if degrees:
        result.add("Degree", UNKNOWN, f"Degree requirement stated as: {', '.join(sorted(degrees))}.")
        return

    result.add(
        "Degree",
        UNKNOWN,
        "No degree requirement disclosed.",
        blocking=False,
    )


def _batch_check(req: Requirements, facts: CandidateFacts, result: EligibilityResult) -> None:
    if not req.batches:
        return
    eligible = set(req.batches)
    matched = sorted(eligible & set(facts.all_batches))
    if matched:
        result.add("Batch", PASS, f"Batch {matched[0]} is in the eligible list ({sorted(eligible)}).")
        return
    result.add(
        "Batch",
        FAIL,
        f"Eligible batches are {sorted(eligible)}; the profile graduates BCA in 2025 and expects MCA in 2027.",
        hard=True,
    )


def _experience_check(req: Requirements, facts: CandidateFacts, result: EligibilityResult, title: str) -> None:
    intern_title = bool(re.search(r"\bintern(?:ship)?\b|\btrainee\b", title, re.I))
    minimum = req.min_experience_years

    if minimum is None:
        if req.fresher_friendly or intern_title:
            result.add("Experience", PASS, "Fresher/internship role with no experience requirement.")
        else:
            result.add("Experience", UNKNOWN, "Experience requirement not disclosed; verify before applying.")
        return

    if minimum <= 0:
        result.add("Experience", PASS, "Fresher-friendly (0 years required).")
        return

    if minimum <= 2:
        if facts.years_experience >= minimum:
            result.add("Experience", PASS, f"Requires {minimum:g} year(s); profile is within range.")
        else:
            result.add(
                "Experience",
                UNKNOWN,
                f"Requires {minimum:g}+ year(s); the profile has training/internship experience only. Confirm whether it counts.",
            )
        return

    result.add(
        "Experience",
        FAIL,
        f"Requires {minimum:g}+ years of professional experience; the candidate is a fresher.",
        hard=True,
    )


def _marks_check(req: Requirements, facts: CandidateFacts, result: EligibilityResult) -> None:
    if req.min_percentage is None and req.min_cgpa is None:
        return
    threshold = []
    if req.min_percentage is not None:
        threshold.append(f"{req.min_percentage:g}%")
    if req.min_cgpa is not None:
        threshold.append(f"{req.min_cgpa:g} CGPA")
    detail = f"Requires {' / '.join(threshold)}; marks are not recorded in profile.yaml."
    result.add("Marks", UNKNOWN if not facts.marks_known else PASS, detail)


def _backlog_check(req: Requirements, result: EligibilityResult) -> None:
    if req.backlogs_allowed is None:
        return
    if req.backlogs_allowed:
        result.add("Backlogs", PASS, "Backlogs are permitted.")
    else:
        result.add(
            "Backlogs",
            UNKNOWN,
            "Requires no active backlogs; the profile does not record backlog history.",
        )


def _age_check(req: Requirements, result: EligibilityResult) -> None:
    if req.age_limit is None:
        return
    result.add(
        "Age",
        UNKNOWN,
        f"Age limit is {req.age_limit}; date of birth is not in profile.yaml, so this cannot be verified.",
    )


def _location_check(
    location: str,
    work_mode: str,
    remote: bool,
    facts: CandidateFacts,
    result: EligibilityResult,
    description: str = "",
) -> None:
    mode_text = "" if work_mode in {"", "unknown"} else work_mode
    loc_text = T.normalize(f"{location} {mode_text}")
    full_text = T.normalize(f"{loc_text} {description[:1500]}")
    combined = loc_text or T.normalize(description[:400])
    home = T.normalize(facts.location) or "bengaluru"

    foreign = [marker for marker in FOREIGN_ONLY if marker in full_text]
    if foreign:
        result.add(
            "Location",
            FAIL,
            f"Remote role restricted to another region ({foreign[0]}); the candidate works from India.",
            hard=True,
        )
        return

    if work_mode == "remote" or remote or "remote" in combined:
        if facts.willing_remote:
            result.add("Location", PASS, "Remote role; the profile accepts remote work.")
        else:
            result.add("Location", NOTE, "Remote role, but the profile does not list remote work as acceptable.")
        return

    if "bengaluru" in combined or "bangalore" in combined:
        result.add("Location", PASS, "Bengaluru-based role.")
        return

    if any(city in combined for city in ("india", "hyderabad", "pune", "mumbai", "chennai", "delhi", "noida", "gurgaon", "gurugram", "kolkata")):
        if facts.willing_relocate:
            result.add("Location", PASS, "Role in another Indian city; the profile accepts relocation.")
        else:
            result.add(
                "Location",
                NOTE,
                f"Role is outside Bengaluru ({location or 'India'}); profile.yaml says relocation is not preferred.",
            )
        return

    if not combined.strip():
        result.add("Location", UNKNOWN, "Location not disclosed.")
        return

    result.add("Location", NOTE, f"Location '{location}' is outside the preferred area.")


def _deadline_check(deadline: datetime | None, result: EligibilityResult) -> None:
    if deadline is None:
        # Not disclosed is not the same as passed: it is reported, but it
        # does not make an otherwise eligible candidate ineligible.
        result.add(
            "Deadline",
            NOTE,
            "Application deadline: not disclosed.",
            blocking=False,
        )
        return
    if deadline < _now():
        result.add(
            "Deadline",
            FAIL,
            f"Application deadline passed ({deadline:%d %b %Y}).",
            hard=True,
        )
    else:
        result.add("Deadline", PASS, f"Deadline {deadline:%d %b %Y}.")


def _has_usable_evidence(requirements: Requirements, description: str) -> bool:
    """Is there anything real to evaluate?

    Short but meaningful descriptions stay evaluable (the tests and many
    feeds use them). Only an empty/placeholder description with no structured
    requirement is treated as insufficient information.
    """
    if len((description or "").strip()) >= 15:
        return True
    return bool(
        requirements.degrees
        or requirements.batches
        or requirements.min_experience_years is not None
        or requirements.required_skills
        or requirements.selection_steps
        or requirements.documents
        or requirements.deadline
    )


def evaluate_eligibility(
    *,
    requirements: Requirements,
    profile: Profile,
    title: str = "",
    location: str = "",
    remote: bool = False,
    work_mode: str = "unknown",
    deadline: datetime | None = None,
    unpaid: bool = False,
    description: str = "",
) -> EligibilityResult:
    facts = candidate_facts(profile)
    result = EligibilityResult()

    _degree_check(requirements, facts, result)
    _batch_check(requirements, facts, result)
    _experience_check(requirements, facts, result, title)
    _marks_check(requirements, facts, result)
    _backlog_check(requirements, result)
    _age_check(requirements, result)
    _location_check(
        location,
        work_mode or requirements.work_mode,
        remote,
        facts,
        result,
        description,
    )
    _deadline_check(deadline if deadline is not None else requirements.deadline, result)
    if unpaid:
        result.add("Paid", NOTE, "Unpaid opportunity; the search prefers paid roles.")

    insufficient = not _has_usable_evidence(requirements, description)
    if insufficient:
        result.add(
            "Job description",
            UNKNOWN,
            "No usable job description or structured requirements were available.",
        )
    return result.finalise(insufficient=insufficient)
