"""Materials must be assembled from the profile, never embellished."""

from __future__ import annotations

import pytest

from app.demo import ensure_harness_job
from app.domain.profile import load_profile
from app.materials.answers import build_answers
from app.materials.truthfulness import check_material


@pytest.fixture(scope="module")
def profile():
    return load_profile()


def test_profile_is_the_only_source(profile):
    assert profile.full_name == "Madhavan C"
    assert profile.email == "cmadhavan38@gmail.com"
    assert profile.years_experience == 0


def test_invented_experience_is_flagged(profile):
    report = check_material("I have 5 years of experience building production LLM platforms.", profile)
    assert report.status == "fail"
    assert any("experience" in note.lower() for note in report.notes)


def test_invented_metrics_are_flagged(profile):
    report = check_material("Improved accuracy by 40% and served 1200 users.", profile)
    assert report.status in {"warn", "fail"}
    assert report.notes


def test_wrong_email_is_flagged(profile):
    report = check_material("Contact me at someone.else@example.com for details.", profile)
    assert report.status == "fail"


def test_clean_profile_text_passes(profile):
    text = (
        f"{profile.full_name} — BCA graduate pursuing MCA. Python, SQL, FastAPI, "
        "LangChain and Power BI. Built a RAG document question-answering system. "
        f"Email: {profile.email}. Fresher, available immediately in Bengaluru."
    )
    report = check_material(text, profile)
    assert report.status == "pass", report.notes


def test_always_ask_fields_need_approval(profile, session, settings):
    job = ensure_harness_job(session, settings)
    package = build_answers(profile, job, matched_skills=["Python", "RAG"])
    by_field = {answer.field: answer for answer in package.answers}

    assert by_field["expected_ctc"].status == "needs_approval"
    assert by_field["criminal_record"].status == "needs_approval"
    assert by_field["background_check_consent"].status == "needs_approval"
    assert by_field["why_this_company"].status == "needs_approval"
    assert by_field["gender"].status == "unknown"
    assert not package.complete


def test_answers_never_invent_phone(profile, session, settings):
    job = ensure_harness_job(session, settings)
    package = build_answers(profile, job)
    phone = next(answer for answer in package.answers if answer.field == "phone")
    if profile.phone:
        assert phone.value == profile.phone
    else:
        assert phone.status == "unknown"
        assert phone.value == ""
