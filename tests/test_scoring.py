"""Tests for the deterministic matching engine and hard eligibility rules."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from app.domain.profile import load_profile
from app.domain.scoring import JobInput, score_job, band_for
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
        title="Generative AI Developer",
        description=(
            "Build RAG applications with Python, LangChain, embeddings and vector search. "
            "Fresher friendly, 0-1 years of experience. BCA or MCA welcome. FastAPI and SQL required."
        ),
        company="Acme",
        location="Bengaluru, Karnataka, India",
        employment_type="Full-time",
        salary_text="₹5 LPA",
        posted_at=datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=2),
    )
    base.update(overrides)
    return JobInput(**base)


def test_weights_sum_to_one(prefs):
    assert sum(float(v) for v in prefs["weights"].values()) == pytest.approx(1.0)


def test_strong_genai_match_is_high(profile, prefs):
    result = score_job(_job(), profile, prefs)
    assert result.total >= 85, result.reasons
    assert result.band == "high_match"
    assert result.eligibility == "eligible"
    assert "RAG (Retrieval-Augmented Generation)" in result.matched_skills
    assert not result.blockers


def test_senior_role_is_rejected(profile, prefs):
    job = _job(
        title="Senior Machine Learning Engineer",
        description="6+ years of experience required. Lead the ML platform and mentor engineers.",
    )
    result = score_job(job, profile, prefs)
    assert result.eligibility == "rejected"
    assert result.total <= 40
    assert any("senior" in blocker.lower() or "years" in blocker.lower() for blocker in result.blockers)


def test_unpaid_and_foreign_role_is_rejected(profile, prefs):
    job = _job(
        title="AI Intern",
        location="Remote, USA only",
        salary_text="Unpaid",
        description="Unpaid internship, no stipend. Remote within the United States only. 0-1 years.",
    )
    result = score_job(job, profile, prefs)
    assert result.eligibility == "rejected"
    assert result.blockers


def test_btech_only_requirement_blocks(profile, prefs):
    job = _job(description="We require B.Tech only. 0-1 years. Python and LLM experience.")
    result = score_job(job, profile, prefs)
    assert result.eligibility == "rejected"
    assert any("b.tech" in blocker.lower() for blocker in result.blockers)


def test_unrelated_job_has_no_relevance(profile, prefs):
    job = _job(
        title="Graphic Designer",
        description="Design marketing collateral in Photoshop and Illustrator. 2 years of experience.",
    )
    result = score_job(job, profile, prefs)
    assert result.eligibility == "rejected"
    assert result.total < 40


def test_band_thresholds():
    assert band_for(85) == "high_match"
    assert band_for(84.9) == "approval_required"
    assert band_for(70) == "approval_required"
    assert band_for(69.9) == "below_threshold"


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Fresher friendly role", 0.0),
        ("0-1 years of experience", 0.0),
        ("Minimum 1 year of experience required", 1.0),
        ("2+ years of experience in Python", 2.0),
        ("Candidates need 5 years of experience", 5.0),
        ("No experience requirement stated", None),
        ("Our team has 10+ years of experience building products", None),
    ],
)
def test_parse_experience_years(text, expected):
    assert parse_experience_years(text, "AI Engineer") == expected


def test_candidate_never_gains_unlisted_skills(profile, prefs):
    job = _job(description="Expert in Rust, Go, Kubernetes, Terraform and COBOL. 0 years. Python a plus.")
    result = score_job(job, profile, prefs)
    assert "Rust" not in result.matched_skills
    assert "Kubernetes" not in result.matched_skills
