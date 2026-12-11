"""AI Engineer roadmap coverage against authored topics."""

from __future__ import annotations

from app.coach.content import TOPICS
from app.coach.coverage import ROADMAP, coverage_report


def _rows() -> dict[str, dict]:
    report = coverage_report(TOPICS)
    return {
        row["item"]: row
        for section in report["sections"]
        for row in section["items"]
    }


def test_roadmap_report_is_complete_and_auditable():
    report = coverage_report(TOPICS)
    assert report["total"] == sum(len(items) for items in ROADMAP.values())
    assert report["authored"] + report["planned"] == report["total"]
    rows = [row for section in report["sections"] for row in section["items"]]
    assert all(row["status"] in {"AUTHORED", "PLANNED"} for row in rows)
    assert all(row["topic_slug"] for row in rows if row["status"] == "AUTHORED")


def test_known_concepts_are_matched_and_unbuilt_ones_are_planned():
    rows = _rows()
    assert rows["Transformers"]["status"] == "AUTHORED"
    assert rows["Vectors"]["status"] == "AUTHORED"
    assert rows["PyTorch"]["status"] == "AUTHORED"
    assert rows["Whisper"]["status"] == "AUTHORED"
    assert rows["OpenCV"]["status"] == "AUTHORED"
    # Not authored yet, and the report says so instead of guessing.
    assert rows["Federated learning"]["status"] == "PLANNED"
    assert rows["Computer-use agents"]["status"] == "PLANNED"


def test_coverage_page_renders(client):
    page = client.get("/coach/coverage")
    assert page.status_code == 200
    assert "AI Engineer roadmap coverage" in page.text
    assert "Python and software engineering" in page.text
