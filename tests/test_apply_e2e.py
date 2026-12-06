"""End-to-end browser test against the local ATS harness.

This is the only place the agent is allowed to submit automatically: the
target is a simulated form on 127.0.0.1 served by this project.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from app.apply.adapters.generic_form import fill_application_form
from app.apply.policy import AutomationDecision, decide_workflow
from app.apply.runner import attempt_application
from app.config import get_settings
from app.db.models import ApplicationApproval, JobApplication
from app.demo import ensure_harness_job
from app.domain.profile import load_profile, sync_profile_to_db
from app.materials.answers import build_answers
from app.materials.generator import generate_materials
from app.server import ServerThread
from app.tracking import service as tracking
from tests.conftest import free_port


@pytest.fixture()
def harness(session, settings):
    port = free_port()
    local = replace(settings, port=port)
    server = ServerThread("127.0.0.1", port)
    assert server.start(), "local harness server did not start"

    profile = load_profile(local)
    row = sync_profile_to_db(session, profile, local)
    job = ensure_harness_job(session, local)
    session.commit()

    yield server, local, profile, row, job

    server.stop()


def _decision(job) -> AutomationDecision:
    decision = decide_workflow(job.url, 91.0, "eligible", "verified", get_settings())
    assert decision.can_submit, decision.reason
    assert decision.workflow == "automated"
    return decision


def test_automated_submission_with_confirmation(harness, session):
    _server, local, profile, row, job = harness
    app, _ = tracking.get_or_create_application(session, job, row.id, score=91.0, workflow="automated")
    tracking.transition(session, app, "prepared", note="test")

    materials = generate_materials(session, job, row.id, profile, None, local, render_pdf=False)
    assert materials.resume is not None

    # A human-approved free-text answer is merged into the form values.
    app.paused_state = {"approved_answers": {"why_this_company": "I build RAG assistants and want to grow here."}}
    session.flush()

    outcome = attempt_application(
        session,
        app,
        build_answers(profile, job, matched_skills=["Python", "RAG"]),
        _decision(job),
        materials.resume.file_path,
        allow_submit=True,
        settings=local,
    )

    assert outcome.status == "submitted", outcome.message
    assert app.status == "submitted"
    assert app.attempts == 1
    assert app.confirmation_ref
    assert "thank you" in (app.confirmation_text or "").lower()
    assert app.confirmation_text is not None

    pending = session.query(ApplicationApproval).filter_by(application_id=app.id, status="pending").all()
    assert any(item.kind == "confirm" for item in pending)


def test_captcha_pauses_instead_of_bypassing(harness, session):
    server, local, profile, row, job = harness
    job.url = f"{server.base_url}/harness/{job.id}?captcha=1"
    session.flush()

    app, _ = tracking.get_or_create_application(session, job, row.id, score=91.0, workflow="automated")
    tracking.transition(session, app, "prepared", note="test")

    materials = generate_materials(session, job, row.id, profile, None, local, render_pdf=False)

    outcome = attempt_application(
        session,
        app,
        build_answers(profile, job),
        _decision(job),
        materials.resume.file_path,
        allow_submit=True,
        settings=local,
    )

    assert outcome.status == "blocked_captcha"
    assert app.status == "awaiting_human_verification"
    assert app.status != "submitted"
    assert (app.paused_state or {}).get("reason") == "blocked_captcha"

    approvals = session.query(ApplicationApproval).filter_by(application_id=app.id).all()
    assert any(item.kind == "verification" for item in approvals)


def test_runner_refuses_without_resume(harness, session):
    _server, local, profile, row, job = harness
    app, _ = tracking.get_or_create_application(session, job, row.id, score=91.0, workflow="automated")
    tracking.transition(session, app, "prepared")

    outcome = attempt_application(
        session,
        app,
        build_answers(profile, job),
        _decision(job),
        resume_path=None,
        allow_submit=True,
        settings=local,
    )

    assert outcome.status in {"manual_handoff", "unknown_fields"}
    assert app.status != "submitted"


def test_dry_run_never_clicks_submit(harness, session):
    _server, local, profile, row, job = harness
    result = fill_application_form(
        job.url,
        {"full_name": "Test Candidate", "email": profile.email, "total_experience": "0"},
        None,
        local.screenshots_dir,
        live=False,
        label="dry-run",
        require_resume=False,
    )
    assert result.status == "dry_run"
    assert "nothing was submitted" in result.message.lower()
    assert not result.confirmation_ref
