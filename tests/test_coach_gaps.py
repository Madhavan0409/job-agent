"""Skill-gap aggregation over stored job requirements."""

from __future__ import annotations

from types import SimpleNamespace

from app.coach.gaps import skill_gap_report
from app.coach.seed import seed_all
from app.db.models import DiscoveredJob


def test_skill_gap_report_counts_only_disclosed_skills(session):
    seed_all(session)
    for index, requirements in enumerate(
        [
            {"required_skills": ["RAG", "Python"], "preferred_skills": ["Docker"]},
            {"required_skills": ["RAG", "Kubernetes"]},
            {"required_skills": ["Quantum widgets"]},
            {},
        ]
    ):
        session.add(
            DiscoveredJob(
                source_key="test",
                url=f"https://example.com/job/{index}",
                url_hash=f"gap-hash-{index}",
                title=f"AI Engineer {index}",
                company="Acme",
                requirements=requirements,
                is_active=True,
            )
        )
    session.flush()

    report = skill_gap_report(session, SimpleNamespace(all_skills=["Python", "SQL"]))

    missing = {item["skill"]: item for item in report["missing"]}
    covered = {item["skill"] for item in report["covered"]}
    assert missing["RAG"]["jobs"] == 2
    assert missing["RAG"]["covered"] is False
    assert missing["RAG"]["topics"]
    assert "Python" in covered
    assert "Kubernetes" in missing
    # A skill with no authored topic is listed as uncovered, never invented.
    assert "Quantum widgets" in {item["skill"] for item in report["uncovered"]}
    # A listing with no requirements contributes nothing.
    assert report["jobs_scanned"] == 4


def test_gaps_page_renders(client):
    page = client.get("/coach/gaps")
    assert page.status_code == 200
    assert "Skill gaps" in page.text
    assert "Learn these next" in page.text
