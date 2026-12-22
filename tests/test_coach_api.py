"""HTTP smoke tests for the coach UI and JSON API."""

from __future__ import annotations

from app.coach.content import EXERCISES


def test_dashboard_renders_and_seeds_content(client):
    response = client.get("/coach")
    assert response.status_code == 200
    assert "Interview preparation dashboard" in response.text
    assert "Daily plan" in response.text or "daily plan" in response.text

    health = client.get("/coach/api/health").json()
    assert health["status"] == "ok"
    assert health["topics"] >= 380
    assert health["questions"] >= 3000
    assert health["exercises"] >= 20


def test_content_syncs_after_an_upgrade(session):
    from sqlalchemy import func, select

    from app.coach.content import TOPICS
    from app.coach.models import CodingExercise, CurriculumTopic
    from app.coach.routes import _ensure_content
    from app.coach.seed import seed_all

    seed_all(session)
    session.flush()
    session.delete(session.scalar(select(CurriculumTopic)))
    session.delete(session.scalar(select(CodingExercise)))
    session.flush()
    _ensure_content(session)
    assert session.scalar(select(func.count(CurriculumTopic.id))) == len(TOPICS)


def test_learn_pages_render(client):
    listing = client.get("/coach/learn")
    assert listing.status_code == 200

    topics = client.get("/coach/api/topics").json()
    assert topics
    slug = topics[0]["slug"]

    detail = client.get(f"/coach/learn/{slug}")
    assert detail.status_code == 200
    assert "Explanation" in detail.text
    assert "Interview-ready answer" in detail.text
    assert "Common wrong answers" in detail.text


def test_topic_answer_post_returns_rubric_feedback(client):
    topics = client.get("/coach/api/topics").json()
    slug = topics[0]["slug"]
    detail = client.get(f"/coach/api/topics/{slug}").json()
    question = detail["questions"][0]
    response = client.post(
        f"/coach/learn/{slug}/answer",
        data={
            "question_id": question["id"],
            "answer": (
                "This concept matters because it changes how memory and speed behave. For example, in my "
                "project I used it directly and measured the difference. However, it has a trade-off when the "
                "input grows very large."
            ),
        },
    )
    assert response.status_code == 200
    assert "Feedback" in response.text
    assert (
        "What you got right" in response.text
        or "What was missing" in response.text
        or "Self-check" in response.text
    )


def test_practice_page_and_runner(client):
    listing = client.get("/coach/practice")
    assert listing.status_code == 200
    exercise = next(e for e in EXERCISES if e["slug"] == "py-two-sum")
    page = client.get("/coach/practice/py-two-sum")
    assert page.status_code == 200
    assert "Your code" in page.text

    result = client.post(
        "/coach/practice/py-two-sum/run",
        data={"code": exercise["solution_code"]},
    )
    assert result.status_code == 200
    assert "all tests passed" in result.text


def test_interview_flow_over_http(client):
    home = client.get("/coach/interview")
    assert home.status_code == 200

    started = client.post(
        "/coach/interview/start",
        data={"format": "technical_screen", "mode": "practice", "count": "2"},
        follow_redirects=False,
    )
    assert started.status_code == 303
    location = started.headers["location"]

    page = client.get(location)
    assert page.status_code == 200
    assert "Question 1 of 2" in page.text

    answer = client.post(
        f"{location}/answer",
        data={
            "answer": (
                "A list is mutable and a tuple is immutable. Tuples can be hashed when their contents are "
                "hashable, so they work as dictionary keys. For example, coordinates are naturally tuples, "
                "while a list of rows is usually mutable. However, immutability is a guarantee about the "
                "container, not necessarily about nested objects."
            )
        },
        follow_redirects=False,
    )
    assert answer.status_code == 303
    feedback = client.get(answer.headers["location"])
    assert feedback.status_code == 200
    assert "Feedback on question 1" in feedback.text
    assert "Model answer" in feedback.text


def test_company_research_over_http(client):
    home = client.get("/coach/company")
    assert home.status_code == 200

    created = client.post(
        "/coach/company/research",
        data={
            "company": "Acme Analytics",
            "website": "",
            "careers_url": "",
            "jd_text": "Python, SQL, machine learning and RAG with LangChain and embeddings.",
        },
        follow_redirects=False,
    )
    assert created.status_code == 303
    page = client.get(created.headers["location"])
    assert page.status_code == 200
    assert "Acme Analytics" in page.text
    assert "PREDICTED" in page.text
    assert "No official site" in page.text


def test_plan_progress_and_schedule_pages(client):
    for path in ("/coach/plan", "/coach/progress", "/coach/revision", "/coach/weakness", "/coach/mistakes", "/coach/quick", "/coach/mock-test"):
        response = client.get(path)
        assert response.status_code == 200, path

    updated = client.post(
        "/coach/schedule",
        data={"learn": 75, "coding": 45, "practical": 45, "interview": 30, "revision": 30},
        follow_redirects=False,
    )
    assert updated.status_code == 303


def test_json_answer_endpoint(client):
    topics = client.get("/coach/api/topics").json()
    detail = client.get(f"/coach/api/topics/{topics[0]['slug']}").json()
    question = detail["questions"][0]
    response = client.post(
        "/coach/api/answer",
        json={
            "question_id": question["id"],
            "answer": "It is a concept. For example, it is used in production. However, it has limits.",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["score"] is None or 0 <= body["score"] <= 100
    assert body["dimensions"] == {} or set(body["dimensions"]) == {"technical", "conceptual", "practical", "clarity", "structure"}


def test_unknown_topic_is_404(client):
    assert client.get("/coach/learn/not-a-real-topic").status_code == 404
    assert client.get("/coach/practice/not-a-real-exercise").status_code == 404
    assert client.get("/coach/company/not-a-real-company").status_code == 404
