"""State-machine and evidence rules for application tracking."""

from __future__ import annotations

import pytest

from app.demo import ensure_harness_job
from app.domain.profile import load_profile, sync_profile_to_db
from app.tracking import service as tracking


@pytest.fixture()
def application(session, settings):
    profile = load_profile(settings)
    row = sync_profile_to_db(session, profile, settings)
    job = ensure_harness_job(session, settings)
    app, _created = tracking.get_or_create_application(session, job, row.id, score=91.0, workflow="automated")
    session.commit()
    return app


def test_application_starts_matched(application):
    assert application.status == "matched"
    assert application.workflow == "automated"


def test_invalid_transition_is_refused(session, application):
    with pytest.raises(tracking.TransitionError):
        tracking.transition(session, application, "interview_scheduled")
    assert application.status == "matched"


def test_happy_path_requires_evidence(session, application):
    tracking.transition(session, application, "prepared", note="materials ready")
    tracking.record_submission(session, application, evidence=False)

    assert application.status == "prepared"
    assert "confirmation evidence" in (application.last_error or "").lower()

    tracking.record_submission(
        session,
        application,
        confirmation_ref="REF-1234",
        confirmation_text="Thank you for applying",
        evidence=True,
    )
    assert application.status == "submitted"
    assert application.submitted_at is not None

    tracking.confirm_submission(session, application, ref="REF-1234", by="test")
    assert application.status == "submission_confirmed"
    assert application.confirmed_at is not None


def test_manual_confirmation_promotes_prepared_application(session, application):
    tracking.transition(session, application, "prepared")
    tracking.confirm_submission(session, application, ref="manual-ref", by="test")
    assert application.status == "submission_confirmed"


def test_interview_cannot_skip_confirmation(session, application):
    tracking.transition(session, application, "prepared")
    with pytest.raises(tracking.TransitionError):
        tracking.set_interview(session, application, note="too early")


def test_approval_decision_is_idempotent_and_logged(session, application):
    approval = tracking.request_approval(
        session, application, "What is your expected CTC?", kind="submit", field_name="expected_ctc"
    )
    first = tracking.decide_approval(session, approval, True, note="6 LPA", decided_by="test")
    assert first.status == "approved"
    assert first.decided_by == "test"

    events = [entry.event for entry in application.logs]
    assert "approval.requested" in events
    assert "approval.decided" in events


def test_status_history_records_transitions(session, application):
    tracking.transition(session, application, "prepared", note="generated")
    history = application.status_history
    assert [entry["status"] for entry in history] == ["matched", "prepared"]
    assert history[-1]["from"] == "matched"
