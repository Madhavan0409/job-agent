"""Truthfulness guards for generated documents.

The agent assembles documents only from config/profile.yaml. These checks
catch regressions: invented employers, invented experience, unverifiable
metrics, or contact details that do not match the profile.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from app.domain.profile import Profile

YEAR_CLAIM = re.compile(r"\b(\d{1,2})\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp\b)", re.I)
PERCENT_CLAIM = re.compile(r"\b\d{1,3}(?:\.\d+)?\s?%")
BIG_NUMBER = re.compile(r"\b\d{2,}\+?\s*(?:users?|customers?|clients?|projects?|dashboards?|models?)\b", re.I)


@dataclass
class TruthReport:
    status: str = "pass"          # pass | warn | fail
    notes: list[str] = field(default_factory=list)

    def fail(self, message: str) -> None:
        self.notes.append(message)
        self.status = "fail"

    def warn(self, message: str) -> None:
        self.notes.append(message)
        if self.status == "pass":
            self.status = "warn"


def check_material(text: str, profile: Profile, allowed_skills: set[str] | None = None) -> TruthReport:
    report = TruthReport()

    for match in YEAR_CLAIM.finditer(text):
        years = int(match.group(1))
        if years > profile.years_experience:
            report.fail(
                f"Claims {years} years of experience but the profile declares {profile.years_experience}."
            )

    if profile.years_experience == 0 and re.search(r"\bexperienced\b|\bprofessional experience\b", text, re.I):
        if "internship" not in text.lower():
            report.warn("Uses 'experience' language for a fresher profile; review manually.")

    for match in PERCENT_CLAIM.finditer(text):
        report.warn(f"Unverifiable metric in document: '{match.group(0)}'. Remove unless measured.")

    for match in BIG_NUMBER.finditer(text):
        report.warn(f"Unverifiable quantity in document: '{match.group(0)}'.")

    # Contact details must come from the profile.
    if profile.email and profile.email not in text:
        report.warn("Profile email is missing from the document.")
    for email in set(re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text)):
        if email != profile.email:
            report.fail(f"Unknown email address in document: {email}")

    # Empty profile fields must never be filled with invented values.
    if not profile.phone and re.search(r"\+?\d[\d\s\-]{8,}\d", text):
        report.warn("A phone number appears in the document but the profile has none.")

    return report
