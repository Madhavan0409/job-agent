"""Regression tests for the bugs found during the recruitment-intelligence audit."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from app.domain.profile import load_profile
from app.domain.scoring import JobInput, band_for, score_job
from app.domain.text import parse_experience_years


@pytest.fixture(scope="module")
def profile():
    return load_profile()


@pytest.fixture(scope="module")
def prefs():
    from app.config import get_settings

    return get_settings().preferences


def _job(**overrides) -> JobInput:
    base = dict(
        title="AI Engineer",
        description=(
            "Python, RAG, FastAPI and SQL. Fresher friendly, 0-1 years. "
            "BCA or MCA welcome. Bengaluru on-site."
        ),
        company="Acme",
        location="Bengaluru, India",
        employment_type="Full-time",
        salary_text="₹6 LPA",
        posted_at=datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=1),
    )
    base.update(overrides)
    return JobInput(**base)


def test_score_version_is_current(profile, prefs):
    from app.domain.scoring import SCORE_VERSION

    result = score_job(_job(), profile, prefs)
    assert result.as_dict()["score_version"] == SCORE_VERSION


def test_named_sub_scores_are_reported(profile, prefs):
    result = score_job(_job(), profile, prefs)
    sub = result.as_dict()["sub_scores"]
    assert set(sub) == {
        "eligibility_match",
        "technical_match",
        "experience_match",
        "location_match",
        "overall_suitability",
    }
    assert 0 <= sub["overall_suitability"] <= 100
    assert 0 <= sub["eligibility_match"] <= 100


def test_completed_mca_requirement_is_not_treated_as_satisfied(profile, prefs):
    job = _job(description="MCA completed candidates only. 0-1 years. Python.")
    result = score_job(job, profile, prefs)
    assert result.eligibility == "rejected"
    assert result.verdict == "NOT ELIGIBLE"
    assert any("MCA" in blocker for blocker in result.blockers)


@pytest.mark.parametrize(
    "wording",
    [
        "We require B.Tech only. 0-1 years. Python.",
        "BE/BTech only. Fresher friendly. Python.",
        "Only engineering graduates may apply. Python.",
        "B.Tech (CSE) only. 0-1 years.",
    ],
)
def test_engineering_only_wordings_block(profile, prefs, wording):
    result = score_job(_job(description=wording), profile, prefs)
    assert result.eligibility == "rejected"
    assert result.verdict == "NOT ELIGIBLE"


def test_bca_or_mca_listing_is_not_blocked(profile, prefs):
    result = score_job(_job(), profile, prefs)
    assert result.eligibility == "eligible"
    assert result.verdict == "ELIGIBLE"
    assert not result.blockers


def test_preferred_experience_does_not_reject_a_fresher(profile, prefs):
    job = _job(description="Python and SQL required. 3+ years of experience preferred. BCA welcome.")
    result = score_job(job, profile, prefs)
    assert not any("years of experience" in blocker for blocker in result.blockers)
    assert result.eligibility in {"eligible", "needs_review"}


def test_non_technical_ai_title_is_not_relevant(profile, prefs):
    result = score_job(
        _job(title="AI Content Writer", description="Write marketing copy about AI. Python not required."),
        profile,
        prefs,
    )
    assert result.eligibility == "rejected"
    assert result.total < 40


def test_missing_required_skill_is_named(profile, prefs):
    job = _job(description="Rust and COBOL are required. 0-1 years. BCA welcome.")
    result = score_job(job, profile, prefs)
    assert "Rust" in result.missing_required_skills
    assert any("Missing required skill" in reason for reason in result.reasons)


def test_preferred_skill_does_not_create_a_missing_required(profile, prefs):
    job = _job(description="Python and SQL are required. Docker is a nice to have. BCA welcome. 0-1 years.")
    result = score_job(job, profile, prefs)
    assert "Docker" in result.preferred_skills
    assert "Docker" not in result.missing_required_skills
    assert not result.blockers


def test_band_thresholds_accept_overrides():
    assert band_for(84.0) == "approval_required"
    assert band_for(84.0, high=90, low=60) == "approval_required"
    assert band_for(90.0, high=90, low=60) == "high_match"
    assert band_for(59.0, high=90, low=60) == "below_threshold"


def test_passed_deadline_is_a_blocker(profile, prefs):
    past = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=2)
    result = score_job(_job(deadline=past), profile, prefs)
    assert result.eligibility == "rejected"
    assert result.verdict == "NOT ELIGIBLE"
    assert any("deadline" in blocker.lower() for blocker in result.blockers)


def test_multiline_experience_block_is_parsed():
    text = "Requirements:\n3+ years of experience in Python\nStrong SQL"
    assert parse_experience_years(text, "Data Analyst") == 3.0


def test_company_experience_is_ignored():
    assert parse_experience_years("Our team has 10+ years of experience. Freshers welcome.", "") == 0.0


def test_requirements_are_exposed_with_evidence(profile, prefs):
    result = score_job(_job(), profile, prefs)
    req = result.requirements
    assert req["required_skills"]
    assert req["degree"]["status"] == "disclosed"
    assert req["work_mode"] in {"on_site", "remote", "hybrid", "unknown"}
    assert result.eligibility_checks
