"""Eligibility engine verdicts."""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from app.domain.eligibility import (
    ELIGIBLE,
    INSUFFICIENT,
    NOT_ELIGIBLE,
    POTENTIALLY,
    evaluate_eligibility,
)
from app.domain.profile import load_profile
from app.domain.requirements import Requirements, extract_requirements


@pytest.fixture(scope="module")
def profile():
    return load_profile()


def _run(text: str, profile, **kwargs):
    req = extract_requirements(text, title=kwargs.pop("title", "AI Engineer"), synonyms={})
    kwargs.setdefault("location", "Bengaluru")
    kwargs.setdefault("description", text)
    return evaluate_eligibility(requirements=req, profile=profile, **kwargs)


def test_bca_mca_listing_is_eligible(profile):
    result = _run("BCA or MCA graduates welcome. Fresher friendly. Bengaluru.", profile)
    assert result.verdict == ELIGIBLE
    assert not any(check["status"] in {"fail", "unknown"} for check in result.checks)


def test_btech_only_is_not_eligible(profile):
    result = _run("Only B.Tech graduates may apply. Fresher friendly.", profile)
    assert result.verdict == NOT_ELIGIBLE
    assert any("B.Tech" in reason for reason in result.reasons)


def test_completed_mca_requirement_fails_for_pursuing_candidate(profile):
    result = _run("MCA completed candidates only. 0-1 years.", profile)
    assert result.verdict == NOT_ELIGIBLE
    assert any("MCA" in reason for reason in result.reasons)


def test_masters_requested_is_potential_not_pass(profile):
    result = _run("Master's degree required. Fresher friendly.", profile)
    assert result.verdict == POTENTIALLY
    assert any("Master" in reason for reason in result.reasons)


def test_batch_mismatch_is_not_eligible(profile):
    result = _run("Eligible batch: 2030 only. Fresher friendly.", profile)
    assert result.verdict == NOT_ELIGIBLE
    assert any("Batch" in reason or "batch" in reason for reason in result.reasons)


def test_pursuing_batch_counts_for_that_year(profile):
    # MCA is expected in 2027, so a 2027 batch requirement is satisfiable.
    result = _run("Eligible batch: 2027. BCA or MCA. Fresher friendly.", profile)
    assert result.verdict == ELIGIBLE


def test_high_experience_is_not_eligible(profile):
    result = _run("5+ years of experience required. Bengaluru.", profile)
    assert result.verdict == NOT_ELIGIBLE
    assert any("years" in reason for reason in result.reasons)


def test_passed_deadline_is_not_eligible(profile):
    past = datetime.now() - timedelta(days=3)
    req = extract_requirements("BCA or MCA welcome. Fresher friendly. Bengaluru.", deadline=past, synonyms={})
    result = evaluate_eligibility(requirements=req, profile=profile, deadline=past, description="BCA or MCA welcome. Fresher friendly. Bengaluru.")
    assert result.verdict == NOT_ELIGIBLE
    assert any("deadline" in reason.lower() for reason in result.reasons)


def test_foreign_only_remote_is_not_eligible(profile):
    result = _run("Remote role, USA only. Fresher friendly. Python.", profile)
    assert result.verdict == NOT_ELIGIBLE


def test_undisclosed_marks_make_it_potential(profile):
    result = _run("Minimum 75% aggregate required. BCA welcome. Fresher friendly.", profile)
    assert result.verdict == POTENTIALLY
    assert any("profile.yaml" in reason or "Marks" in reason for reason in result.reasons)


def test_unknown_criteria_never_pass(profile):
    result = _run("Build software with Python.", profile)
    assert result.verdict == POTENTIALLY


def test_unpaid_is_a_note_not_a_legal_rejection(profile):
    result = _run("BCA or MCA welcome. Fresher friendly. Bengaluru.", profile, unpaid=True)
    assert result.verdict == ELIGIBLE
    assert any("Unpaid" in reason for reason in result.reasons)


def test_every_check_has_a_status_and_blocking_flag(profile):
    result = _run("BCA welcome. Bengaluru.", profile)
    assert result.checks
    for check in result.checks:
        assert check["status"] in {"pass", "fail", "unknown", "note"}
        assert "blocking" in check


def test_missing_information_is_its_own_verdict(profile):
    result = evaluate_eligibility(
        requirements=Requirements(),
        profile=profile,
        location="Bengaluru",
        description="",
    )
    assert result.verdict == INSUFFICIENT
    assert any("No usable job description" in reason for reason in result.reasons)


def test_a_short_but_real_description_is_still_evaluated(profile):
    result = _run("BCA or MCA. Fresher friendly. Bengaluru.", profile)
    assert result.verdict != INSUFFICIENT
