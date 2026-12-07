"""Search-request parsing, dynamic role expansion and report grouping."""

from __future__ import annotations

from datetime import datetime, timedelta

from app.config import get_settings
from app.db.models import DiscoveredJob, JobMatchScore
from app.recruitment.query import expand_role, parse_search_request
from app.recruitment.report import (
    GROUP_A,
    GROUP_B,
    GROUP_C,
    GROUP_D,
    GROUP_F,
    JobRecord,
    group_for,
)


def _prefs():
    return get_settings().preferences


def test_free_form_request_is_parsed():
    req = parse_search_request(
        "AI Engineer / Bengaluru / Fresher-2 yrs / Internship + Full-time / All / Paid",
        _prefs(),
    )
    assert req.role == "AI Engineer"
    assert req.location == "Bengaluru"
    assert req.experience == "fresher_2"
    assert set(req.employment) == {"internship", "full_time"}
    assert req.work_mode == "all"
    assert req.paid_only is True


def test_request_defaults_and_explicit_arguments():
    req = parse_search_request("Data Analyst remote", _prefs())
    assert req.role == "Data Analyst"
    assert req.work_mode == "remote"
    assert req.experience == "fresher_2"

    explicit = parse_search_request(
        "",
        _prefs(),
        role="Python Developer",
        location="Hyderabad",
        experience="any",
        employment=["full_time"],
        work_mode="hybrid",
        salary_min=6.0,
        freshness_days=7,
        limit=25,
    )
    assert explicit.role == "Python Developer"
    assert explicit.location == "Hyderabad"
    assert explicit.experience == "any"
    assert explicit.employment == ["full_time"]
    assert explicit.work_mode == "hybrid"
    assert explicit.salary_min == 6.0
    assert explicit.freshness_days == 7
    assert explicit.limit == 25


def test_role_expansion_is_dynamic_for_arbitrary_titles():
    plan = expand_role("AI Engineer", _prefs())
    patterns = " | ".join(plan.title_patterns)
    assert "ai engineer" in patterns
    assert "junior ai engineer" in patterns
    assert "artificial intelligence" in patterns

    analyst = expand_role("Data Analyst", _prefs())
    assert any("data analyst" in p for p in analyst.title_patterns)
    assert any("data scientist" in p or "python" in p for p in analyst.title_patterns)

    # A title that is not in preferences still expands without hardcoding.
    exotic = expand_role("Rust Developer", _prefs())
    assert "rust developer" in exotic.title_patterns
    assert "junior rust developer" in exotic.title_patterns


def test_titles_match_synonyms_from_request():
    req = parse_search_request("ML Engineer in Bengaluru", _prefs())
    assert req.matches_title("Machine Learning Engineer")
    assert not req.matches_title("Graphic Designer")


def test_generic_role_words_do_not_match_every_engineering_title():
    req = parse_search_request("AI Engineer in Bengaluru", _prefs())
    assert req.matches_title("AI Engineer")
    assert req.matches_title("Machine Learning Engineer")
    assert not req.matches_title("Support Engineer, PAYGO")
    assert not req.matches_title("Staff Software Engineer")
    assert "engineer" not in req.role_plan.title_patterns
    assert "developer" not in req.role_plan.title_patterns


def test_location_matching():
    req = parse_search_request("AI Engineer in Bengaluru", _prefs())
    assert req.matches_location("Bengaluru, Karnataka", "on_site")
    assert req.matches_location("Bangalore", "")
    assert req.matches_location("Remote", "remote")
    assert not req.matches_location("Hyderabad", "on_site")


def test_city_request_rejects_remote_locked_to_another_region():
    req = parse_search_request("AI Engineer in Bengaluru", _prefs())
    assert req.matches_location("Remote - USA", "remote") is False
    assert req.matches_location("Remote - Europe", "remote") is False
    assert req.matches_location("Remote - India", "remote") is True
    assert req.matches_location("Remote", "remote") is True


def _job(**overrides) -> DiscoveredJob:
    base = dict(
        title="AI Engineer",
        company="Acme",
        location="Bengaluru",
        url="https://acme.example/jobs/1",
        url_hash="hash-1",
        source_key="test",
        description="Python and RAG",
        is_active=True,
        verification_status="verified_feed",
        verification_level="secondary",
        eligibility_verdict="ELIGIBLE",
        work_mode="on_site",
        employment_kind="full_time",
        requirements={},
        first_seen_at=datetime.now() - timedelta(days=1),
        last_seen_at=datetime.now(),
    )
    base.update(overrides)
    return DiscoveredJob(**base)


def test_grouping_rules():
    assert group_for(_job(), None) == GROUP_A
    assert group_for(_job(employment_kind="internship", title="AI Intern"), None) == GROUP_B
    assert group_for(_job(eligibility_verdict="POTENTIALLY ELIGIBLE — VERIFY"), None) == GROUP_C
    assert group_for(_job(eligibility_verdict="NOT ELIGIBLE"), None) == GROUP_F
    assert group_for(_job(is_active=False), None) == GROUP_F
    walk_in = _job(description="Walk-in interview on Saturday. Python.")
    assert group_for(walk_in, None) == "E. Upcoming / walk-ins"

    experienced = _job(
        requirements={"experience": {"value": {"min": 4, "max": 6}, "status": "disclosed"}},
    )
    assert group_for(experienced, None) == GROUP_D


def test_report_has_23_fields_and_explicit_gaps():
    job = _job(
        requirements={
            "required_skills": ["Python", "SQL"],
            "preferred_skills": ["Docker"],
            "selection_steps": ["Technical interview"],
            "documents": ["Resume/CV"],
        },
        official_url="https://acme.example/jobs/1",
    )
    score = JobMatchScore(total_score=91.0, band="high_match", verdict="ELIGIBLE")
    record = JobRecord(job=job, score=score, group=GROUP_A)
    fields = record.fields()
    assert len(fields) == 23
    labels = [label for label, _ in fields]
    assert "Eligibility verdict" in labels
    assert "Verification level" in labels
    assert "Last verified" in labels
    values = dict(fields)
    assert values["Salary / stipend"] == "Not disclosed"
    assert values["Deadline"] == "Not disclosed"
    assert values["Preferred skills"] == "Docker"


def test_report_markdown_states_when_nothing_suitable_is_found():
    from app.recruitment.report import group_for as _group_for  # noqa: F401
    from app.recruitment.report import build_shortlist

    job = _job(eligibility_verdict="NOT ELIGIBLE")
    shortlist = build_shortlist([job], request={"role": "AI Engineer"}, source_health=[])
    text = shortlist.markdown()
    assert "No suitable eligible role" in text
    assert "## F. Not eligible (1)" in text
    assert "| Source | Query |" in text
