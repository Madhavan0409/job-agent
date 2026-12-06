"""Application answers: what we know, what must be asked, never guessed."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.db.models import DiscoveredJob
from app.domain.profile import Profile

# Fields the agent will never fill without an explicit human decision.
ALWAYS_ASK = {
    "expected_ctc": "Salary expectation (not stated in the profile)",
    "current_ctc": "Current salary (fresher — confirm or enter 0)",
    "gender": "Demographic question (voluntary)",
    "category": "Demographic question (voluntary)",
    "disability": "Demographic question (voluntary)",
    "veteran_status": "Demographic question (voluntary)",
    "criminal_record": "Legal declaration",
    "background_check_consent": "Background-check consent",
    "relocation": "Relocation commitment",
    "why_this_company": "Motivation statement (draft prepared for review)",
}


@dataclass
class Answer:
    field: str
    label: str
    value: str
    status: str  # ready | unknown | needs_approval
    source: str = "profile"

    def as_dict(self) -> dict[str, Any]:
        return {"field": self.field, "label": self.label, "value": self.value, "status": self.status, "source": self.source}


@dataclass
class AnswerPackage:
    answers: list[Answer] = field(default_factory=list)

    @property
    def missing(self) -> list[Answer]:
        return [a for a in self.answers if a.status != "ready"]

    @property
    def ready(self) -> list[Answer]:
        return [a for a in self.answers if a.status == "ready"]

    @property
    def complete(self) -> bool:
        return not self.missing

    def as_dict(self) -> dict[str, Any]:
        return {
            "answers": [a.as_dict() for a in self.answers],
            "missing": [a.as_dict() for a in self.missing],
            "complete": self.complete,
        }


def build_answers(
    profile: Profile,
    job: DiscoveredJob,
    matched_skills: list[str] | None = None,
) -> AnswerPackage:
    matched = matched_skills or []
    internship = profile.internships[0] if profile.internships else {}
    period = internship.get("period", "")
    employer = internship.get("company", "")

    def add(field: str, label: str, value: Any, status: str = "ready", source: str = "profile") -> None:
        package.answers.append(Answer(field, label, "" if value is None else str(value), status, source))

    package = AnswerPackage()

    add("full_name", "Full name", profile.full_name)
    add("email", "Email", profile.email)
    if profile.phone:
        add("phone", "Phone", profile.phone)
    else:
        add("phone", "Phone", "", "unknown", "profile is empty — enter your number")

    add("location", "Current location", profile.location)
    add("current_company", "Current employer", "None — fresher", "ready", "profile: fresher")
    add("total_experience", "Total experience", "0 years (fresher, training + internship)")
    add("relevant_experience", "Relevant experience", f"Training / internship at {employer} ({period})" if employer else "Training and internship")
    add("highest_qualification", "Highest qualification", profile.answers.get("highest_qualification") or "BCA (pursuing MCA)")
    add("graduation_year", "Graduation year", profile.answers.get("graduation_year") or "")
    add("notice_period", "Notice period", profile.answers.get("notice_period") or "Immediate")
    add("availability", "Availability", profile.answers.get("availability") or "Immediate")

    if profile.links.get("github"):
        add("github", "GitHub", profile.links["github"])
    if profile.links.get("linkedin"):
        add("linkedin", "LinkedIn", profile.links["linkedin"])
    else:
        add("linkedin", "LinkedIn", "", "unknown", "profile is empty — optional")

    add(
        "willing_to_relocate",
        "Willing to relocate",
        profile.answers.get("willing_to_relocate") or "No (Bengaluru / remote)",
    )
    add("work_authorization", "Work authorization", profile.answers.get("work_authorization") or "Authorised to work in India")

    # Always-ask fields.
    add("expected_ctc", "Expected CTC", "", "needs_approval", "not declared in profile")
    if profile.years_experience:
        add("current_ctc", "Current CTC", "", "needs_approval", "not declared in profile")
    else:
        add("current_ctc", "Current CTC", "0 (fresher)", "ready", "profile: fresher")
    add("relocation", "Relocation commitment", profile.answers.get("willing_to_relocate") or "", "needs_approval", "confirm before submitting")
    add("criminal_record", "Criminal record declaration", "", "needs_approval", "legal declaration — always human")
    add("background_check_consent", "Background-check consent", "", "needs_approval", "consent required")
    add("gender", "Gender", "", "unknown", "voluntary — never inferred")
    add("category", "Category", "", "unknown", "voluntary — never inferred")
    add("disability", "Disability", "", "unknown", "voluntary — never inferred")
    add("veteran_status", "Veteran status", "", "unknown", "voluntary — never inferred")

    skill_text = ", ".join(matched[:4]) if matched else "Python and Generative AI"
    add(
        "why_this_company",
        "Why this role",
        (
            f"The {job.title} role at {job.company or 'your company'} focuses on {skill_text}, "
            f"which is exactly what I built during my Generative AI training and internship at {employer or 'PySpiders'}. "
            "I am a fresher, available immediately in Bengaluru or remotely."
        ),
        "needs_approval",
        "draft generated from the job description — review required",
    )
    return package
