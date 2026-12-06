"""HTTP surface tests using FastAPI's TestClient."""

from __future__ import annotations


def test_dashboard_renders(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Job Agent" in response.text
    assert "daily target" in response.text.lower()


def test_health_reports_llm_state(client):
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["database"] == "sqlite"
    assert body["live_submit"] is False


def test_demo_seed_then_browse_jobs(client):
    response = client.post("/jobs/seed-demo", follow_redirects=True)
    assert response.status_code == 200

    listing = client.get("/jobs")
    assert listing.status_code == 200
    assert "Generative AI Developer" in listing.text

    api = client.get("/api/jobs").json()
    assert api
    assert any("score" in row for row in api)


def test_job_detail_and_missing_job(client):
    client.post("/jobs/seed-demo")
    rows = client.get("/api/jobs").json()
    job_id = rows[0]["id"]

    detail = client.get(f"/jobs/{job_id}")
    assert detail.status_code == 200
    assert "Match breakdown" in detail.text

    missing = client.get("/jobs/999999")
    assert missing.status_code == 404


def test_import_page_rejects_nothing_on_get(client):
    response = client.get("/import")
    assert response.status_code == 200
    assert "robots.txt" in response.text


def test_unknown_route_is_404(client):
    assert client.get("/definitely-not-a-page").status_code == 404


def test_stats_endpoint(client):
    body = client.get("/api/stats").json()
    assert "target" in body
    assert "by_status" in body
