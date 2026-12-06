"""Apply runner: turn a decision + answers into browser actions and DB updates."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from app.apply.adapters.generic_form import FillResult, fill_application_form
from app.apply.policy import AutomationDecision
from app.config import Settings, get_settings
from app.db.models import JobApplication, JobMatchScore
from app.materials.answers import AnswerPackage
from app.tracking import service as tracking

log = logging.getLogger(__name__)

ANSWER_TO_FIELD = {
    "willing_to_relocate": "relocate",
    "why_this_company": "why_this_company",
}


@dataclass
class ApplyOutcome:
    status: str
    message: str = ""
    workflow: str = "manual"
    screenshot: str = ""
    unknown: list[str] = field(default_factory=list)
    confirmation_ref: str = ""
    submitted: bool = False


def values_from_answers(answers: AnswerPackage) -> dict[str, str]:
    values: dict[str, str] = {}
    for answer in answers.ready:
        key = ANSWER_TO_FIELD.get(answer.field, answer.field)
        if answer.value:
            values[key] = answer.value
    # "0 years" is a truthful answer but forms expect a number.
    if "total_experience" in values:
        values["total_experience"] = "0"
    if "current_ctc" in values and values["current_ctc"].startswith("0"):
        values["current_ctc"] = "0"
    return values


def _safe_transition(session: Session, application: JobApplication, status: str, note: str, source: str = "agent") -> None:
    try:
        tracking.transition(session, application, status, note=note, source=source)
    except tracking.TransitionError as exc:
        log.warning("Transition skipped: %s", exc)
        tracking.log_event(session, application, "status.skipped", str(exc), level="warning")


def attempt_application(
    session: Session,
    application: JobApplication,
    answers: AnswerPackage,
    decision: AutomationDecision,
    resume_path: str | Path | None,
    allow_submit: bool,
    settings: Settings | None = None,
    score: JobMatchScore | None = None,
) -> ApplyOutcome:
    settings = settings or get_settings()
    job = application.job

    if decision.workflow == "manual" or not decision.can_submit:
        return ApplyOutcome(
            "manual_handoff",
            decision.reason,
            workflow="manual",
        )

    live = bool(allow_submit and decision.can_submit)
    values = values_from_answers(answers)

    # Answers approved by the human since the last attempt must be used.
    approved = (application.paused_state or {}).get("approved_answers") or {}
    for field_name, answer in approved.items():
        if str(answer).strip():
            values[str(field_name)] = str(answer)

    result: FillResult = fill_application_form(
        url=job.url,
        values=values,
        resume_path=resume_path,
        screenshot_dir=settings.screenshots_dir,
        live=live,
        label=f"job-{job.id}",
        require_resume=bool(resume_path),
    )
    application.attempts = (application.attempts or 0) + 1

    if result.status == "submitted":
        tracking.record_submission(
            session,
            application,
            confirmation_ref=result.confirmation_ref or f"{job.company or 'employer'}-{job.id}",
            confirmation_text=result.confirmation_text,
            evidence=True,
        )
        tracking.request_approval(
            session,
            application,
            question="Confirm this application was really submitted (check your inbox / portal).",
            kind="confirm",
            proposed_answer=result.confirmation_ref,
        )
        return ApplyOutcome("submitted", result.message, "automated", result.screenshot, confirmation_ref=result.confirmation_ref, submitted=True)

    if result.status in {"blocked_captcha", "blocked_login"}:
        state = dict(application.paused_state or {})
        state.update(
            {
                "url": result.url or job.url,
                "screenshot": result.screenshot,
                "filled": result.filled,
                "unknown": result.unknown,
                "reason": result.status,
            }
        )
        application.paused_state = state
        _safe_transition(session, application, "awaiting_human_verification", result.message)
        tracking.request_approval(
            session,
            application,
            question=(
                "Human verification required: complete the CAPTCHA or sign in manually, then resume."
                if result.status == "blocked_captcha"
                else "Sign-in required: log in manually in the opened browser, then resume."
            ),
            kind="verification",
            proposed_answer=result.url or job.url,
        )
        return ApplyOutcome(result.status, result.message, "assisted", result.screenshot)

    if result.status == "closed":
        job.is_active = False
        job.verification_status = "expired"
        job.verification_note = result.message
        application.last_error = result.message
        _safe_transition(session, application, "rejected", "Listing closed before submission")
        return ApplyOutcome("closed", result.message, "manual", result.screenshot)

    if result.status == "unknown_fields":
        application.last_error = result.message
        for field_name in result.unknown:
            tracking.request_approval(
                session,
                application,
                question=f"The form asks for '{field_name}', which is not in the profile.",
                kind="answer",
                field_name=field_name,
            )
        _safe_transition(session, application, "awaiting_approval", result.message)
        return ApplyOutcome("unknown_fields", result.message, decision.workflow, result.screenshot, result.unknown)

    if result.status == "dry_run":
        application.last_error = ""
        tracking.log_event(session, application, "apply.dry_run", result.message, meta={"filled": result.filled})
        return ApplyOutcome("dry_run", result.message, "automated", result.screenshot)

    # error
    application.last_error = result.message[:2000]
    tracking.log_event(session, application, "apply.error", result.message, level="error")
    _safe_transition(session, application, "failed", result.message)
    return ApplyOutcome("error", result.message, decision.workflow, result.screenshot)
