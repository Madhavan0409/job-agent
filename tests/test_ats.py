"""Public ATS adapters: parsing, pagination and honest failures."""

from __future__ import annotations

import pytest

from app.recruitment.ats import detect_ats, fetch_board


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code

    def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload


class FakeClient:
    def __init__(self, responses: dict[str, object]):
        self.responses = responses
        self.calls: list[tuple[str, dict]] = []

    def get(self, url, params=None, **_kwargs):
        self.calls.append((url, params or {}))
        for fragment, response in self.responses.items():
            if fragment in url:
                return response
        return FakeResponse(None, 404)


class FakeHttp:
    def __init__(self, responses):
        self._client = FakeClient(responses)


def test_detect_ats_from_public_urls():
    assert detect_ats("https://boards.greenhouse.io/acme/jobs/123").ats == "greenhouse"
    assert detect_ats("https://jobs.lever.co/acme/abc").ats == "lever"
    assert detect_ats("https://jobs.ashbyhq.com/acme/xyz").ats == "ashby"
    assert detect_ats("https://careers.smartrecruiters.com/Acme/123").ats == "smartrecruiters"
    assert detect_ats("https://apply.workable.com/acme/j/ABC/").ats == "workable"
    assert detect_ats("https://example.com/jobs/1") is None


def test_greenhouse_parsing():
    board = detect_ats("https://boards.greenhouse.io/acme")
    payload = {
        "jobs": [
            {
                "id": 1,
                "title": "AI Engineer",
                "absolute_url": "https://boards.greenhouse.io/acme/jobs/1",
                "location": {"name": "Bengaluru, India"},
                "content": "<p>Python and RAG</p>",
                "updated_at": "2026-01-01T10:00:00Z",
            }
        ]
    }
    http = FakeHttp({"boards-api.greenhouse.io": FakeResponse(payload)})
    result = fetch_board(board, http)
    assert result.ok
    assert result.retrieved == 1
    job = result.jobs[0]
    assert job.title == "AI Engineer"
    assert job.location == "Bengaluru, India"
    assert "Python and RAG" in job.description
    assert job.source_job_id == "1"


def test_lever_parsing_includes_lists_and_commitment():
    board = detect_ats("https://jobs.lever.co/acme")
    payload = [
        {
            "id": "abc",
            "text": "Data Analyst",
            "hostedUrl": "https://jobs.lever.co/acme/abc",
            "categories": {"location": "Bengaluru", "commitment": "Full-time"},
            "descriptionPlain": "SQL and Python",
            "lists": [{"text": "Build dashboards"}],
            "createdAt": 1767225600000,
        }
    ]
    http = FakeHttp({"api.lever.co": FakeResponse(payload)})
    result = fetch_board(board, http)
    assert result.ok
    assert result.jobs[0].employment_type == "Full-time"
    assert "Build dashboards" in result.jobs[0].description


def test_smartrecruiters_paginates_and_stops_on_short_page():
    board = detect_ats("https://careers.smartrecruiters.com/Acme")
    page_one = {
        "totalFound": 2,
        "content": [
            {
                "id": "1",
                "name": "ML Intern",
                "ref": "https://jobs.smartrecruiters.com/Acme/1",
                "location": {"city": "Bengaluru", "country": "India"},
                "releasedDate": "2026-01-02T00:00:00Z",
            },
            {
                "id": "2",
                "name": "Python Developer",
                "ref": "https://jobs.smartrecruiters.com/Acme/2",
                "location": {"city": "Bengaluru", "country": "India"},
            },
        ],
    }
    http = FakeHttp({"api.smartrecruiters.com": FakeResponse(page_one)})
    result = fetch_board(board, http)
    assert result.ok
    assert result.retrieved == 2
    assert result.pages == 1


def test_blocked_board_is_reported_as_failure():
    board = detect_ats("https://jobs.lever.co/acme")
    http = FakeHttp({"api.lever.co": FakeResponse({"error": "forbidden"}, 403)})
    result = fetch_board(board, http)
    assert result.ok is False
    assert "403" in result.error
    assert result.jobs == []


def test_malformed_payload_is_a_failure():
    board = detect_ats("https://boards.greenhouse.io/acme")
    http = FakeHttp({"boards-api.greenhouse.io": FakeResponse({"unexpected": True})})
    result = fetch_board(board, http)
    assert result.ok is False
    assert result.error


def test_ashby_skips_unlisted_jobs():
    board = detect_ats("https://jobs.ashbyhq.com/acme")
    payload = {
        "jobs": [
            {
                "id": "1",
                "title": "AI Engineer",
                "jobUrl": "https://jobs.ashbyhq.com/acme/1",
                "location": "Bengaluru",
                "isListed": True,
            },
            {
                "id": "2",
                "title": "Hidden Role",
                "jobUrl": "https://jobs.ashbyhq.com/acme/2",
                "isListed": False,
            },
        ]
    }
    http = FakeHttp({"api.ashbyhq.com": FakeResponse(payload)})
    result = fetch_board(board, http)
    assert result.ok
    assert [job.title for job in result.jobs] == ["AI Engineer"]
