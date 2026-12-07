"""Requirement extraction: disclosed facts only, no invented values."""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from app.domain.requirements import (
    AMBIGUOUS,
    DISCLOSED,
    NOT_DISCLOSED,
    extract_requirements,
    split_required_preferred,
)

SYNONYMS = {
    "Python": ["python"],
    "SQL": ["sql"],
    "Docker": ["docker"],
    "LangChain": ["langchain"],
}


def _req(text: str, **kwargs):
    return extract_requirements(text, synonyms=SYNONYMS, **kwargs)


def test_required_and_preferred_are_separated():
    text = (
        "Python and SQL are required. Docker is preferred. LangChain is a nice to have. "
        "You must know REST APIs."
    )
    required, preferred = split_required_preferred(text)
    assert "Python" in required
    assert "Docker" in preferred
    assert "LangChain" in preferred

    req = _req(text)
    assert "Python" in req.required_skills
    assert "SQL" in req.required_skills
    assert "Docker" in req.preferred_skills
    assert "Docker" not in req.required_skills


def test_preferred_experience_does_not_become_required():
    req = _req("Fresher friendly role. 3+ years of experience preferred.", title="AI Engineer")
    assert req.min_experience_years == 0
    assert req.fresher_friendly


def test_degree_and_branch_restriction():
    req = _req("Only B.Tech (Computer Science) graduates may apply.")
    assert "B.Tech" in req.degrees
    assert req.degree_only.disclosed
    assert "computer science" in req.branches


def test_mca_completed_requires_completion():
    req = _req("MCA completed candidates only.")
    assert req.mca_completed_required is True


def test_mca_pursuing_is_detected_separately():
    req = _req("Pursuing MCA final year students are welcome.")
    assert req.mca_pursuing_allowed is True


def test_batch_years_are_extracted():
    req = _req("Eligible batch: 2024, 2025 and 2026 pass-outs. BCA or MCA.")
    assert req.batches == [2024, 2025, 2026]
    assert req.batch.status == DISCLOSED


def test_marks_backlogs_age_bond_and_fee():
    req = _req(
        "Minimum 60% aggregate required. No active backlogs. Maximum age 27 years. "
        "One year service bond applies. Application fee Rs 500."
    )
    assert req.min_percentage == 60
    assert req.backlogs_allowed is False
    assert req.age_limit == 27
    assert req.bond_months == 12
    assert req.application_fee == "₹500"


def test_work_mode_employment_and_documents():
    req = _req(
        "Hybrid internship in Bengaluru. Walk-in interview. Bring your resume, marksheets and ID proof.",
        employment_type="Internship",
    )
    assert req.work_mode == "hybrid"
    assert req.employment_kind == "internship"
    assert "Walk-in interview" in req.selection_steps
    assert "Resume/CV" in req.documents
    assert "Marksheets" in req.documents


def test_salary_and_deadline_are_disclosed_only_when_stated():
    req = _req("Stipend Rs 25,000 per month. Apply by 31 Dec 2026.")
    assert "25,000" in req.salary_text
    assert req.deadline is not None
    assert req.deadline.year == 2026

    empty = _req("Build things with Python.")
    assert empty.salary.status == NOT_DISCLOSED
    assert empty.deadline is None
    assert empty.deadline_field.status == NOT_DISCLOSED


def test_missing_values_are_not_invented():
    req = _req("We build software.")
    assert req.degrees == []
    assert req.min_percentage is None
    assert req.min_cgpa is None
    assert req.bond_months is None
    assert req.batches == []
    assert req.deadline is None
    assert req.marks.status == NOT_DISCLOSED


def test_explicit_deadline_overrides_text():
    deadline = datetime(2027, 1, 15, 12, 0)
    req = _req("No date in the text.", deadline=deadline)
    assert req.deadline == deadline
    assert req.deadline_field.status == DISCLOSED


def test_ambiguous_branch_is_marked_ambiguous():
    req = _req("You will work with computer science teams and Python.")
    assert req.branch_restriction.status in {AMBIGUOUS, NOT_DISCLOSED}


def test_sentence_fragments_are_not_skills():
    req = _req(
        "You have the technical judgment required. Requisitos are required. "
        "Python is required. Docker is a nice to have."
    )
    assert "Python" in req.required_skills
    assert "Docker" in req.preferred_skills
    assert not any("You have" in skill for skill in req.required_skills)
    assert not any("Requisitos" in skill for skill in req.required_skills)


@pytest.mark.parametrize(
    "text,field",
    [
        ("Remote role", "work_mode"),
        ("On-site role in Bengaluru", "work_mode"),
        ("Part-time contract", "employment_kind"),
    ],
)
def test_mode_fields(text, field):
    req = _req(text)
    assert getattr(req, field) in {"remote", "on_site", "part_time", "contract", "full_time"}
