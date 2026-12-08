"""FastAPI routes for the local dashboard and the ATS harness."""

from __future__ import annotations

import logging
import threading
import time
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.apply.policy import decide_workflow
from app.apply.runner import attempt_application
from app.config import Settings, get_settings
from app.db.base import get_session, healthcheck, session_scope
from app.db.models import (
    AgentRun,
    ApplicationApproval,
    ApplicationLog,
    AuthorisedAccount,
    DiscoveredJob,
    JobApplication,
    JobMatchScore,
    JobSource,
    RecruitmentMessage,
    ResumeVersion,
    SearchRun,
)
from app.demo import ensure_harness_job, harness_status
from app.discovery.manual_links import search_links
from app.discovery.service import upsert_job
from app.discovery.url_import import import_from_url
from app.domain.llm import OllamaClient
from app.domain.matching import run_matching
from app.domain.profile import (
    effective_profile,
    load_overrides,
    load_profile,
    reset_overrides,
    save_overrides,
    sync_profile_to_db,
)
from app.domain.scoring import SCORE_VERSION
from app.domain.text import clean_text
from app.integrations import gmail as gmail_tools
from app.integrations import portals as portal_tools
from app.materials.generator import generate_materials
from app.pipeline import RunOptions, run_daily
from app.recruitment.query import parse_search_request
from app.recruitment.report import GROUPS, JobRecord, build_shortlist, group_for, latest_score
from app.tracking import service as tracking

log = logging.getLogger(__name__)

router = APIRouter()
TEMPLATE_DIR = Path(__file__).parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATE_DIR))

_llm_cache: dict[str, Any] = {"at": 0.0, "value": "unknown"}
_run_state: dict[str, Any] = {"running": False, "started_at": None}
_run_lock = threading.Lock()


# --------------------------------------------------------------------------
# Template helpers
# --------------------------------------------------------------------------
def _chip(value: str | None) -> str:
    mapping = {
        "high_match": "good",
        "approval_required": "warn",
        "below_threshold": "muted",
        "ready_for_manual": "warn",
        "awaiting_approval": "warn",
        "awaiting_human_verification": "warn",
        "prepared": "",
        "submitted": "good",
        "submission_confirmed": "good",
        "interview_scheduled": "good",
        "failed": "bad",
        "rejected": "muted",
    }
    return mapping.get(str(value), "muted")


def _verify(value: str | None) -> str:
    return {
        "verified": "good",
        "verified_feed": "good",
        "expired": "bad",
        "unverified": "warn",
        "needs_review": "warn",
        "demo": "muted",
    }.get(str(value), "muted")


def _short_dt(value: Any) -> str:
    if value in (None, ""):
        return "â€”"
    if isinstance(value, str):
        try:
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return value[:16]
    if isinstance(value, datetime):
        return value.strftime("%d %b %H:%M")
    return str(value)


def _host(value: str | None) -> str:
    from urllib.parse import urlparse

    if not value:
        return ""
    return urlparse(value).netloc.replace("www.", "")


templates.env.filters["chip"] = _chip
templates.env.filters["verify"] = _verify
templates.env.filters["short_dt"] = _short_dt
templates.env.filters["host"] = _host


def _model_status(settings: Settings) -> str:
    if time.time() - float(_llm_cache["at"]) > 120:
        status = OllamaClient(settings).status()
        _llm_cache["value"] = (
            f"{settings.ollama_model} ready" if status.available else f"{settings.ollama_model}: {status.reason}"
        )
        _llm_cache["at"] = time.time()
    return str(_llm_cache["value"])


def is_running() -> bool:
    return bool(_run_state["running"])


def _ctx(session: Session, request: Request, **extra: Any) -> dict[str, Any]:
    settings = get_settings()
    last_run = session.scalar(select(AgentRun).order_by(AgentRun.started_at.desc()).limit(1))
    ctx: dict[str, Any] = {
        "request": request,
        "settings": settings,
        "target": settings.daily_target,
        "live_enabled": settings.live_submit_effective(),
        "db_kind": "SQLite" if settings.db_url.startswith("sqlite") else "PostgreSQL",
        "model_status": _model_status(settings),
        "running": is_running(),
        "last_run": last_run,
        "msg": request.query_params.get("msg"),
        "msg_type": request.query_params.get("msg_type", "info"),
        "active": "",
    }
    ctx.update(extra)
    return ctx


def _active_profile(session: Session):
    settings = get_settings()
    profile = load_profile(settings)
    row = sync_profile_to_db(session, profile, settings)
    session.commit()
    return row, profile


def _latest_documents(session: Session, job_id: int) -> list[ResumeVersion]:
    rows = session.scalars(
        select(ResumeVersion).where(ResumeVersion.job_id == job_id).order_by(ResumeVersion.created_at.desc())
    ).all()
    seen: set[str] = set()
    latest: list[ResumeVersion] = []
    for row in rows:
        if row.kind in seen:
            continue
        seen.add(row.kind)
        latest.append(row)
    order = {"resume": 0, "cover_letter": 1, "package": 2}
    return sorted(latest, key=lambda r: order.get(r.kind, 9))


def _redirect(url: str, msg: str = "", error: bool = False) -> RedirectResponse:
    separator = "&" if "?" in url else "?"
    if msg:
        url = f"{url}{separator}msg={msg}" + ("&msg_type=error" if error else "")
    return RedirectResponse(url, status_code=303)


def render(request: Request, name: str, context: dict[str, Any] | None = None, **kwargs: Any):
    """Starlette 1.x signature: TemplateResponse(request, name, context)."""
    return templates.TemplateResponse(request, name, context or {}, **kwargs)


# --------------------------------------------------------------------------
# Dashboard
# --------------------------------------------------------------------------
@router.get("/")
def dashboard(request: Request, session: Session = Depends(get_session)):
    settings = get_settings()
    stats = tracking.dashboard_stats(session, settings.daily_target)
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=None)

    prepared_today = int(
        session.scalar(
            select(func.count()).select_from(JobApplication).where(JobApplication.created_at >= today)
        )
        or 0
    )
    approvals = session.scalars(
        select(ApplicationApproval).where(ApplicationApproval.status == "pending").order_by(ApplicationApproval.id.desc()).limit(8)
    ).all()
    manual_apps = session.scalars(
        select(JobApplication).where(JobApplication.status == "ready_for_manual").order_by(JobApplication.match_score.desc()).limit(8)
    ).all()
    recent_apps = session.scalars(select(JobApplication).order_by(JobApplication.updated_at.desc()).limit(8)).all()
    sources = session.scalars(select(JobSource).order_by(JobSource.name)).all()

    return render(request, 
        "dashboard.html",
        _ctx(
            session,
            request,
            active="dashboard",
            stats=stats,
            prepared_today=prepared_today,
            progress_pct=min(100, round(prepared_today / max(1, settings.daily_target) * 100)),
            approvals=approvals,
            manual_apps=manual_apps,
            recent_apps=recent_apps,
            sources=sources,
            search_links=search_links(settings, limit_per_site=2),
            now=datetime.now().strftime("%d %B %Y, %H:%M"),
        ),
    )


# --------------------------------------------------------------------------
# Jobs
# --------------------------------------------------------------------------
@router.get("/jobs")
def jobs(
    request: Request,
    q: str = "",
    band: str = "",
    state: str = "active",
    page: int = 1,
    session: Session = Depends(get_session),
):
    page_size = 100
    profile_row, _ = _active_profile(session)
    join = (
        (JobMatchScore.job_id == DiscoveredJob.id)
        & (JobMatchScore.profile_id == profile_row.id)
        & (JobMatchScore.score_version == SCORE_VERSION)
    )
    stmt = (
        select(DiscoveredJob, JobMatchScore)
        .outerjoin(JobMatchScore, join)
        .order_by(JobMatchScore.total_score.desc().nullslast(), DiscoveredJob.first_seen_at.desc())
    )
    count_stmt = (
        select(func.count(func.distinct(DiscoveredJob.id)))
        .select_from(DiscoveredJob)
        .outerjoin(JobMatchScore, join)
    )

    conditions = []
    if state == "active":
        conditions.append(DiscoveredJob.is_active.is_(True))
    elif state == "expired":
        conditions.append(DiscoveredJob.is_active.is_(False))
    if q:
        pattern = f"%{q.lower()}%"
        conditions.append(
            or_(
                func.lower(DiscoveredJob.title).like(pattern),
                func.lower(DiscoveredJob.company).like(pattern),
                func.lower(DiscoveredJob.description).like(pattern),
            )
        )
    if band == "high":
        conditions.append(JobMatchScore.total_score >= 85)
    elif band == "approval":
        conditions.append(JobMatchScore.total_score >= 70)
        conditions.append(JobMatchScore.total_score < 85)
    elif band == "low":
        conditions.append(or_(JobMatchScore.total_score < 70, JobMatchScore.id.is_(None)))
    for condition in conditions:
        stmt = stmt.where(condition)
        count_stmt = count_stmt.where(condition)

    total = session.scalar(count_stmt) or 0
    pages = max(1, (total + page_size - 1) // page_size)
    page = min(max(page, 1), pages)
    from urllib.parse import urlencode

    query_suffix = "&" + urlencode({"q": q, "band": band, "state": state})
    rows = [
        {"job": job, "score": score}
        for job, score in session.execute(
            stmt.offset((page - 1) * page_size).limit(page_size)
        ).all()
    ]
    return render(
        request,
        "jobs.html",
        _ctx(
            session,
            request,
            active="jobs",
            rows=rows,
            total=total,
            q=q,
            band=band,
            state=state,
            page=page,
            pages=pages,
            page_size=page_size,
            query_suffix=query_suffix,
        ),
    )


@router.post("/jobs/seed-demo")
def seed_demo(request: Request, session: Session = Depends(get_session)):
    from app.demo import seed_fixture_jobs

    created = seed_fixture_jobs(session)
    profile_row, profile = _active_profile(session)
    run_matching(session, profile_row, profile, get_settings())
    return _redirect("/jobs", f"Seeded {created} demo listing(s) and scored them." if created else "Demo listings already present.")


@router.get("/jobs/{job_id}")
def job_detail(job_id: int, request: Request, session: Session = Depends(get_session)):
    job = session.get(DiscoveredJob, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    profile_row, profile = _active_profile(session)
    score = session.scalar(
        select(JobMatchScore)
        .where(JobMatchScore.job_id == job.id, JobMatchScore.profile_id == profile_row.id)
        .order_by(JobMatchScore.computed_at.desc())
        .limit(1)
    )
    app = tracking.find_application(session, job.id, profile_row.id)
    approvals = (
        session.scalars(select(ApplicationApproval).where(ApplicationApproval.application_id == app.id, ApplicationApproval.status == "pending")).all()
        if app
        else []
    )
    documents = _latest_documents(session, job.id)
    weights = settings_weights()

    breakdown = [
        ("Technical skills", score.skills_score, weights["skills"]),
        ("Education", score.education_score, weights["education"]),
        ("Experience eligibility", score.experience_score, weights["experience"]),
        ("Projects", score.projects_score, weights["projects"]),
        ("Location & type", score.location_score, weights["location"]),
        ("Opportunity quality", score.opportunity_score, weights["opportunity"]),
    ] if score else []

    notes: list[str] = []
    for doc in documents:
        for note in doc.truthfulness_notes or []:
            if note not in notes:
                notes.append(note)

    return render(request, 
        "job_detail.html",
        _ctx(
            session,
            request,
            active="jobs",
            job=job,
            score=score,
            app=app,
            approvals=approvals,
            documents=documents,
            breakdown=breakdown,
            truthfulness_notes=notes,
        ),
    )


def settings_weights() -> dict[str, int]:
    prefs = get_settings().preferences.get("weights") or {}
    return {key: int(round(float(value) * 100)) for key, value in prefs.items()}


@router.post("/jobs/{job_id}/score")
def score_job_route(job_id: int, session: Session = Depends(get_session)):
    job = session.get(DiscoveredJob, job_id)
    if job is None:
        raise HTTPException(404, "Job not found")
    profile_row, profile = _active_profile(session)
    run_matching(session, profile_row, profile, get_settings(), only_job_ids=[job.id])
    return _redirect(f"/jobs/{job.id}", "Job re-scored.")


# --------------------------------------------------------------------------
# Applications & approvals
# --------------------------------------------------------------------------
@router.get("/applications")
def applications(request: Request, session: Session = Depends(get_session)):
    rows = session.scalars(select(JobApplication).order_by(JobApplication.updated_at.desc()).limit(300)).all()
    return render(request, "applications.html", _ctx(session, request, active="applications", rows=rows))


@router.post("/approvals/{approval_id}/decide")
def decide_approval(
    approval_id: int,
    decision: str = Form(...),
    value: str = Form(""),
    session: Session = Depends(get_session),
):
    approval = session.get(ApplicationApproval, approval_id)
    if approval is None:
        raise HTTPException(404, "Approval not found")
    application = session.get(JobApplication, approval.application_id)
    approved = decision == "approve"

    if approved and value and approval.field_name:
        state = dict(application.paused_state or {})
        answers = dict(state.get("approved_answers") or {})
        answers[approval.field_name] = value
        state["approved_answers"] = answers
        application.paused_state = state

    tracking.decide_approval(session, approval, approved, note=value, decided_by="dashboard")

    if application:
        if approval.kind == "confirm" and approved:
            tracking.confirm_submission(session, application, ref=value, by="dashboard")
        elif approval.kind == "submit":
            if approved:
                try:
                    tracking.transition(session, application, "ready_for_manual" if application.workflow == "manual" else "prepared", note="Approved in dashboard")
                except tracking.TransitionError:
                    pass
            else:
                try:
                    tracking.transition(session, application, "rejected", note="Rejected in dashboard")
                except tracking.TransitionError:
                    pass
        remaining = session.scalars(
            select(ApplicationApproval).where(
                ApplicationApproval.application_id == application.id,
                ApplicationApproval.status == "pending",
            )
        ).all()
        if not remaining and application.status == "awaiting_approval":
            try:
                tracking.transition(
                    session,
                    application,
                    "ready_for_manual" if application.workflow == "manual" else "prepared",
                    note="All questions answered",
                )
            except tracking.TransitionError:
                pass

    session.commit()
    return _redirect(f"/jobs/{application.job_id}" if application else "/")


@router.post("/applications/{application_id}/approve")
def approve_application(application_id: int, session: Session = Depends(get_session)):
    application = session.get(JobApplication, application_id)
    if application is None:
        raise HTTPException(404, "Application not found")
    for approval in session.scalars(
        select(ApplicationApproval).where(ApplicationApproval.application_id == application.id, ApplicationApproval.status == "pending")
    ).all():
        tracking.decide_approval(session, approval, True, note="bulk approve", decided_by="dashboard")
    if application.status == "awaiting_approval":
        tracking.transition(session, application, "ready_for_manual" if application.workflow == "manual" else "prepared", note="Approved in dashboard")
    session.commit()
    return _redirect(f"/jobs/{application.job_id}", "Application approved.")


@router.post("/applications/{application_id}/reject")
def reject_application(application_id: int, session: Session = Depends(get_session)):
    application = session.get(JobApplication, application_id)
    if application is None:
        raise HTTPException(404, "Application not found")
    tracking.transition(session, application, "rejected", note="Rejected in dashboard")
    session.commit()
    return _redirect(f"/jobs/{application.job_id}", "Application rejected.")


@router.post("/applications/{application_id}/confirm")
def confirm_application(
    application_id: int,
    ref: str = Form(""),
    session: Session = Depends(get_session),
):
    application = session.get(JobApplication, application_id)
    if application is None:
        raise HTTPException(404, "Application not found")
    if application.status == "prepared":
        tracking.record_submission(session, application, confirmation_ref=ref or "manual", confirmation_text="Confirmed manually in dashboard.")
    tracking.confirm_submission(session, application, ref=ref, by="dashboard")
    session.commit()
    return _redirect(f"/jobs/{application.job_id}", "Submission confirmed.")


@router.post("/applications/{application_id}/interview")
def interview(application_id: int, session: Session = Depends(get_session)):
    application = session.get(JobApplication, application_id)
    if application is None:
        raise HTTPException(404, "Application not found")
    try:
        tracking.set_interview(session, application, note="Marked from dashboard")
    except tracking.TransitionError as exc:
        session.rollback()
        return _redirect(f"/jobs/{application.job_id}", str(exc), error=True)
    session.commit()
    return _redirect(f"/jobs/{application.job_id}", "Interview recorded.")


@router.post("/applications/{application_id}/resume")
def resume_automation(application_id: int, session: Session = Depends(get_session)):
    application = session.get(JobApplication, application_id)
    if application is None:
        raise HTTPException(404, "Application not found")
    job = application.job
    profile_row, profile = _active_profile(session)
    score = session.scalar(
        select(JobMatchScore).where(JobMatchScore.job_id == job.id, JobMatchScore.profile_id == profile_row.id).limit(1)
    )
    if score is None:
        return _redirect(f"/jobs/{job.id}", "No score available; re-score first.", error=True)

    generated = generate_materials(session, job, profile_row.id, profile, score, get_settings())
    decision = decide_workflow(job.url, score.total_score, score.eligibility, job.verification_status, get_settings())
    if not decision.can_submit:
        return _redirect(f"/jobs/{job.id}", f"Automation not allowed: {decision.reason}", error=True)

    outcome = attempt_application(
        session,
        application,
        generated.answers,
        decision,
        generated.resume.file_path if generated.resume else None,
        allow_submit=get_settings().live_submit_effective() or "127.0.0.1" in job.url or "localhost" in job.url,
        settings=get_settings(),
        score=score,
    )
    session.commit()
    return _redirect(f"/jobs/{job.id}", f"Automation resumed: {outcome.status} â€” {outcome.message}", error=outcome.status in {"error", "unknown_fields"})


# --------------------------------------------------------------------------
# Downloads, runs, activity
# --------------------------------------------------------------------------
@router.get("/downloads/{document_id}")
def download(document_id: int, session: Session = Depends(get_session)):
    document = session.get(ResumeVersion, document_id)
    if document is None:
        raise HTTPException(404, "Document not found")
    path = Path(document.file_path)
    settings = get_settings()
    try:
        path.resolve().relative_to(settings.data_dir.resolve())
    except ValueError:
        raise HTTPException(403, "Document is outside the agent data directory")
    if not path.exists():
        raise HTTPException(404, "File missing on disk")
    media = {
        ".pdf": "application/pdf",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".md": "text/markdown",
        ".html": "text/html",
    }.get(path.suffix.lower(), "application/octet-stream")
    return FileResponse(str(path), filename=path.name, media_type=media)


@router.get("/runs")
def runs(request: Request, session: Session = Depends(get_session)):
    rows = session.scalars(select(AgentRun).order_by(AgentRun.started_at.desc()).limit(50)).all()
    last_report = ""
    last_report_path = ""
    if rows and rows[0].report_path and Path(rows[0].report_path).exists():
        last_report_path = rows[0].report_path
        last_report = Path(rows[0].report_path).read_text(encoding="utf-8")[-6000:]
    return render(request, 
        "runs.html", _ctx(session, request, active="runs", runs=rows, last_report=last_report, last_report_path=last_report_path)
    )


@router.get("/activity")
def activity(request: Request, session: Session = Depends(get_session)):
    entries = session.scalars(select(ApplicationLog).order_by(ApplicationLog.created_at.desc()).limit(150)).all()
    return render(request, "activity.html", _ctx(session, request, active="activity", entries=entries))


@router.post("/run/daily")
def trigger_run(background: BackgroundTasks, request: Request):
    settings = get_settings()
    if is_running():
        return _redirect("/", "A run is already in progress.")

    def job() -> None:
        with _run_lock:
            _run_state["running"] = True
            _run_state["started_at"] = datetime.now()
        try:
            with session_scope() as session:
                run_daily(
                    session,
                    get_settings(),
                    RunOptions(discover=True, dry_run=not settings.live_submit_effective()),
                )
        except Exception:  # noqa: BLE001
            log.exception("Background daily run failed")
        finally:
            _run_state["running"] = False

    background.add_task(job)
    return _redirect("/", "Daily run started. Refresh in a minute.")


# --------------------------------------------------------------------------
# Import
# --------------------------------------------------------------------------
@router.get("/import")
def import_page(request: Request, session: Session = Depends(get_session)):
    return render(request, "import.html", _ctx(session, request, active="import", result=None, url=""))


@router.post("/import")
def import_submit(request: Request, url: str = Form(...), session: Session = Depends(get_session)):
    result = import_from_url(url, get_settings())
    job_id = None
    if result.ok and result.job:
        row, _created = upsert_job(session, result.job, verification_status=result.verification, note=result.message)
        session.commit()
        profile_row, profile = _active_profile(session)
        run_matching(session, profile_row, profile, get_settings(), only_job_ids=[row.id])
        job_id = row.id
        return _redirect(f"/jobs/{job_id}", "Job imported and scored.")
    return render(request, 
        "import.html",
        _ctx(
            session,
            request,
            active="import",
            url=url,
            result={"ok": result.ok, "message": result.message, "job_id": job_id},
        ),
    )


# --------------------------------------------------------------------------
# ATS harness (local test target)
# --------------------------------------------------------------------------
@router.get("/harness/{job_id}")
def harness(job_id: int, request: Request, captcha: int = 0, closed: int = 0, session: Session = Depends(get_session)):
    job = session.get(DiscoveredJob, job_id)
    if job is None:
        raise HTTPException(404, "Harness job not found. Run `python -m app.cli demo` first.")
    return render(request, 
        "harness.html",
        {"request": request, "job": job, "captcha": bool(captcha), "closed": bool(closed)},
    )


@router.post("/harness/{job_id}/submit")
async def harness_submit(
    job_id: int,
    request: Request,
    full_name: str = Form(""),
    email: str = Form(""),
    phone: str = Form(""),
    location: str = Form(""),
    total_experience: str = Form(""),
    current_company: str = Form(""),
    notice_period: str = Form(""),
    expected_ctc: str = Form(""),
    linkedin: str = Form(""),
    github: str = Form(""),
    why_this_company: str = Form(""),
    privacy: str = Form(""),
    resume: UploadFile | None = File(None),
    session: Session = Depends(get_session),
):
    job = session.get(DiscoveredJob, job_id)
    if job is None:
        raise HTTPException(404, "Harness job not found")

    missing = [
        name
        for name, value in {
            "full_name": full_name,
            "email": email,
            "total_experience": total_experience,
            "resume": resume.filename if resume else "",
        }.items()
        if not str(value).strip()
    ]
    if missing:
        return render(request, 
            "harness.html",
            {"request": request, "job": job, "captcha": False, "closed": False, "error": f"Missing required fields: {', '.join(missing)}"},
            status_code=400,
        )

    reference = f"HARNESS-{job.id}-{uuid.uuid4().hex[:6].upper()}"
    log.info(
        "Harness submission %s for job %s (%s, %s, exp=%s, file=%s)",
        reference, job.id, clean_text(full_name), clean_text(email), total_experience, resume.filename if resume else "-",
    )
    return render(request, "harness_success.html", {"request": request, "job": job, "reference": reference})


# --------------------------------------------------------------------------
# JSON API + health
# --------------------------------------------------------------------------
@router.get("/health")
def health():
    settings = get_settings()
    status = OllamaClient(settings).status(refresh=True)
    return JSONResponse(
        {
            "ok": healthcheck(),
            "database": "sqlite" if settings.db_url.startswith("sqlite") else "postgres",
            "llm": {"available": status.available, "reason": status.reason, "models": status.models, "free_ram_mb": status.free_ram_mb},
            "live_submit": settings.live_submit_effective(),
            "daily_target": settings.daily_target,
        }
    )


@router.get("/api/stats")
def api_stats(session: Session = Depends(get_session)):
    return tracking.dashboard_stats(session, get_settings().daily_target)


@router.get("/api/jobs")
def api_jobs(limit: int = 50, session: Session = Depends(get_session)):
    rows = session.scalars(
        select(DiscoveredJob).where(DiscoveredJob.is_active.is_(True)).order_by(DiscoveredJob.first_seen_at.desc()).limit(min(limit, 200))
    ).all()
    return [
        {
            "id": job.id,
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "url": job.url,
            "source": job.source_key,
            "verification": job.verification_status,
            "posted_at": job.posted_at.isoformat() if job.posted_at else None,
            "score": job.scores[0].total_score if job.scores else None,
        }
        for job in rows
    ]


# --------------------------------------------------------------------------
# Recruitment search (dynamic role/location, company discovery, eligibility)
# --------------------------------------------------------------------------
def _parse_salary(value: str) -> float | None:
    import re

    match = re.search(r"(\d+(?:\.\d+)?)", value or "")
    return float(match.group(1)) if match else None


def _job_kind(job: DiscoveredJob) -> str:
    text = f"{job.employment_kind} {job.employment_type} {job.title}".lower()
    if "intern" in text:
        return "internship"
    if "trainee" in text:
        return "trainee"
    if "contract" in text:
        return "contract"
    if "part" in text and "time" in text:
        return "part_time"
    if "full" in text and "time" in text:
        return "full_time"
    return job.employment_kind or ""


def _filtered_records(
    session: Session,
    req,
    *,
    eligibility: str = "",
    verification: str = "",
    include_expired: bool = False,
    limit: int = 200,
) -> list[JobRecord]:
    profile_row, _profile = _active_profile(session)
    stmt = (
        select(DiscoveredJob, JobMatchScore)
        .outerjoin(
            JobMatchScore,
            (JobMatchScore.job_id == DiscoveredJob.id)
            & (JobMatchScore.profile_id == profile_row.id)
            & (JobMatchScore.score_version == SCORE_VERSION),
        )
        .order_by(JobMatchScore.total_score.desc().nullslast(), DiscoveredJob.last_seen_at.desc())
        .limit(1000)
    )
    if not include_expired:
        stmt = stmt.where(DiscoveredJob.is_active.is_(True))

    records: list[JobRecord] = []
    for job, score in session.execute(stmt).all():
        if job.dismissed_by_user:
            continue
        if req.role and not req.matches_title(job.title):
            continue
        if req.location and not req.matches_location(job.location or "", job.work_mode or ""):
            continue
        if req.employment:
            kind = _job_kind(job)
            if kind and kind != "trainee" and kind not in set(req.employment):
                continue
            if kind == "trainee" and not ({"internship", "full_time"} & set(req.employment)):
                continue
        if req.work_mode != "all" and req.work_mode not in (job.work_mode or ""):
            continue
        if req.salary_min is not None:
            salary = _parse_salary(job.salary_text or "")
            if salary is not None and salary < req.salary_min:
                continue
        if req.freshness_days:
            cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=req.freshness_days)
            if job.last_seen_at and job.last_seen_at < cutoff:
                continue
        if eligibility and (job.eligibility_verdict or "") != eligibility:
            continue
        if verification and (job.verification_level or "") != verification:
            continue
        record = JobRecord(job=job, score=score)
        record.group = group_for(
            job,
            score,
            float(get_settings().preference("eligibility", "max_required_experience_years", default=2)),
        )
        records.append(record)
        if len(records) >= limit:
            break
    return records


@router.get("/search")
def search_page(
    request: Request,
    role: str = "AI Engineer",
    location: str = "Bengaluru",
    experience: str = "fresher_2",
    employment: str = "internship,full_time",
    work_mode: str = "all",
    salary_min: str = "",
    freshness: int = 30,
    eligibility: str = "",
    verification: str = "",
    session: Session = Depends(get_session),
):
    prefs = get_settings().preferences
    employment_list = [part.strip() for part in employment.split(",") if part.strip()]
    req = parse_search_request(
        role=role,
        prefs=prefs,
        location=location,
        experience=experience,
        employment=employment_list,
        work_mode=work_mode,
        salary_min=_parse_salary(salary_min) if salary_min else None,
        freshness_days=freshness,
        limit=200,
    )
    records = _filtered_records(
        session, req, eligibility=eligibility, verification=verification
    )

    grouped = {group: [] for group in GROUPS}
    for record in records:
        grouped.setdefault(record.group, []).append(record)
    for values in grouped.values():
        values.sort(key=lambda rec: -(rec.score.total_score if rec.score else 0))

    latest_run = session.scalar(select(SearchRun).order_by(SearchRun.id.desc()).limit(1))
    source_health = (latest_run.stats or {}).get("source_health", []) if latest_run else []

    counts = {group: len(values) for group, values in grouped.items()}
    stats = {
        "total": len(records),
        "eligible": sum(1 for rec in records if rec.job.eligibility_verdict == "ELIGIBLE"),
        "potentially": sum(
            1 for rec in records if (rec.job.eligibility_verdict or "").startswith("POTENTIALLY")
        ),
        "not_eligible": sum(1 for rec in records if rec.job.eligibility_verdict == "NOT ELIGIBLE"),
        "internships": sum(1 for rec in records if _job_kind(rec.job) == "internship"),
        "verified": sum(
            1
            for rec in records
            if (rec.job.verification_level or "") in {"official", "page_checked", "public_api"}
        ),
    }
    return render(
        request,
        "search.html",
        _ctx(
            session,
            request,
            active="search",
            role=role,
            location=location,
            experience=experience,
            employment=",".join(employment_list),
            work_mode=work_mode,
            salary_min=salary_min,
            freshness=freshness,
            eligibility=eligibility,
            verification=verification,
            role_plan=req.role_plan.as_dict(),
            groups=[{"name": group, "records": grouped.get(group, [])} for group in GROUPS],
            counts=counts,
            stats=stats,
            latest_run=latest_run,
            source_health=source_health,
            manual_links=(latest_run.stats or {}).get("manual_links", []) if latest_run else [],
        ),
    )


def _run_search_job(
    payload: dict[str, Any],
    *,
    offline: bool = False,
) -> dict[str, Any]:
    from app.recruitment.service import SearchOptions, run_search

    settings = get_settings()
    req = parse_search_request(
        payload.get("query") or "",
        prefs=settings.preferences,
        role=payload.get("role") or None,
        location=payload.get("location") or None,
        experience=payload.get("experience") or None,
        employment=payload.get("employment") or None,
        work_mode=payload.get("work_mode") or None,
        salary_min=payload.get("salary_min"),
        freshness_days=int(payload.get("freshness_days") or payload.get("freshness") or 30),
        limit=int(payload.get("limit") or 50),
    )
    options = SearchOptions(
        verify_top=int(payload.get("verify_top") or 0) if offline else int(payload.get("verify_top") or 6),
        probe_careers=not offline and bool(payload.get("probe_careers", True)),
        include_feeds=not offline,
        include_boards=not offline,
        prepare=bool(payload.get("prepare", True)),
        prepare_limit=int(payload.get("prepare_limit") or 5),
        dry_run=True,
    )
    with session_scope() as session:
        result = run_search(
            session, req, settings, options, adapters=[] if offline else None
        )
        shortlist = result.pop("shortlist")
        return {
            "ok": True,
            "run_id": result["run_id"],
            "report_path": result["report_path"],
            "stats": result["stats"],
            "groups": {
                group: [record.as_dict() for record in records]
                for group, records in shortlist.grouped.items()
            },
            "notes": shortlist.notes,
            "source_health": result["stats"].get("source_health", []),
        }


@router.post("/search/run")
def search_run(
    request: Request,
    background: BackgroundTasks,
    query: str = Form(""),
    role: str = Form(""),
    location: str = Form("Bengaluru"),
    experience: str = Form("fresher_2"),
    employment: str = Form("internship,full_time"),
    work_mode: str = Form("all"),
    salary_min: str = Form(""),
    freshness: int = Form(30),
    prepare: str = Form("on"),
):
    payload = {
        "query": query,
        "role": role or None,
        "location": location,
        "experience": experience,
        "employment": [p for p in employment.split(",") if p],
        "work_mode": work_mode,
        "salary_min": _parse_salary(salary_min) if salary_min else None,
        "freshness_days": freshness,
        "prepare": bool(prepare),
    }

    def job() -> None:
        try:
            _run_search_job(payload, offline=False)
        except Exception:  # noqa: BLE001 - background task must log, not crash
            log.exception("Search run failed")

    background.add_task(job)
    return _redirect(
        f"/search?role={role}&location={location}&experience={experience}&employment={employment}&work_mode={work_mode}",
        "Search started. Refresh in a minute for results.",
    )


@router.get("/api/search")
def api_search(
    role: str = "",
    location: str = "Bengaluru",
    experience: str = "fresher_2",
    employment: str = "internship,full_time",
    work_mode: str = "all",
    salary_min: str = "",
    freshness: int = 30,
    eligibility: str = "",
    verification: str = "",
    include_expired: int = 0,
    session: Session = Depends(get_session),
):
    req = parse_search_request(
        role=role,
        prefs=get_settings().preferences,
        location=location,
        experience=experience,
        employment=[p for p in employment.split(",") if p],
        work_mode=work_mode,
        salary_min=_parse_salary(salary_min) if salary_min else None,
        freshness_days=freshness,
        limit=200,
    )
    records = _filtered_records(
        session,
        req,
        eligibility=eligibility,
        verification=verification,
        include_expired=bool(include_expired),
    )
    return {
        "request": req.as_dict(),
        "count": len(records),
        "jobs": [record.as_dict() for record in records],
    }


@router.post("/api/search/run")
def api_search_run(payload: dict[str, Any] | None = None):
    payload = payload or {}
    return JSONResponse(_run_search_job(payload, offline=bool(payload.get("offline", True))))


@router.post("/jobs/{job_id}/save")
def toggle_save(job_id: int, session: Session = Depends(get_session)):
    job = session.get(DiscoveredJob, job_id)
    if job is None:
        raise HTTPException(404, "Job not found")
    job.saved_by_user = not job.saved_by_user
    session.commit()
    return _redirect("/search", "Saved." if job.saved_by_user else "Removed from saved.")


@router.post("/jobs/{job_id}/dismiss")
def toggle_dismiss(job_id: int, session: Session = Depends(get_session)):
    job = session.get(DiscoveredJob, job_id)
    if job is None:
        raise HTTPException(404, "Job not found")
    job.dismissed_by_user = not job.dismissed_by_user
    session.commit()
    return _redirect("/search", "Rejected and hidden." if job.dismissed_by_user else "Restored.")


@router.post("/jobs/{job_id}/prepare")
def prepare_one(job_id: int, session: Session = Depends(get_session)):
    from app.pipeline import RunOptions, _prepare_one

    job = session.get(DiscoveredJob, job_id)
    if job is None:
        raise HTTPException(404, "Job not found")
    profile_row, profile = _active_profile(session)
    score = session.scalar(
        select(JobMatchScore)
        .where(
            JobMatchScore.job_id == job.id,
            JobMatchScore.profile_id == profile_row.id,
            JobMatchScore.score_version == SCORE_VERSION,
        )
        .limit(1)
    )
    if score is None:
        run_matching(session, profile_row, profile, get_settings(), only_job_ids=[job.id])
        session.flush()
        score = session.scalar(
            select(JobMatchScore)
            .where(
                JobMatchScore.job_id == job.id,
                JobMatchScore.profile_id == profile_row.id,
                JobMatchScore.score_version == SCORE_VERSION,
            )
            .limit(1)
        )
    if score is None:
        return _redirect("/search", "Could not score this job.", error=True)
    try:
        outcome = _prepare_one(
            session,
            job,
            score,
            profile,
            profile_row.id,
            get_settings(),
            RunOptions(dry_run=True, prepare=True, render_pdf=False, verify_top=0),
            0,
        )
    except Exception as exc:  # noqa: BLE001 - surface the error in the UI
        session.rollback()
        return _redirect("/search", f"Preparation failed: {exc}", error=True)
    session.commit()
    return _redirect(
        f"/jobs/{job.id}",
        f"Prepared ({outcome.get('status', 'draft')}); approval is still required.",
    )


@router.post("/jobs/{job_id}/mark-applied")
def mark_applied(job_id: int, session: Session = Depends(get_session)):
    job = session.get(DiscoveredJob, job_id)
    if job is None:
        raise HTTPException(404, "Job not found")
    profile_row, _profile = _active_profile(session)
    application, _created = tracking.get_or_create_application(
        session, job, profile_row.id, workflow="manual", score=0.0
    )
    try:
        if application.status in {"matched", "discovered", "verified"}:
            tracking.transition(session, application, "prepared", note="Marked manually applied", source="human")
        tracking.transition(session, application, "submitted", note="Applied manually by the candidate", source="human")
    except tracking.TransitionError as exc:
        session.rollback()
        return _redirect("/search", str(exc), error=True)
    session.commit()
    return _redirect("/applications", "Recorded as manually applied. Add the confirmation reference when you have it.")


@router.post("/jobs/{job_id}/approve")
def approve_for_job(job_id: int, session: Session = Depends(get_session)):
    job = session.get(DiscoveredJob, job_id)
    if job is None:
        raise HTTPException(404, "Job not found")
    profile_row, _profile = _active_profile(session)
    application = tracking.find_application(session, job.id, profile_row.id)
    if application is None:
        return _redirect("/search", "Prepare this job first; there is nothing to approve.", error=True)
    approvals = session.scalars(
        select(ApplicationApproval).where(
            ApplicationApproval.application_id == application.id,
            ApplicationApproval.status == "pending",
        )
    ).all()
    if not approvals:
        return _redirect("/search", "No pending approval for this job.", error=True)
    for approval in approvals:
        tracking.decide_approval(
            session,
            approval,
            approved=True,
            note="Approved in the search dashboard.",
            decided_by="dashboard",
        )
    session.commit()
    return _redirect(
        "/applications",
        "Approved. Nothing is submitted until you explicitly submit or apply manually.",
    )


# --------------------------------------------------------------------------
# Integrations: portal capabilities and the optional Gmail read-only account
# --------------------------------------------------------------------------
def _integration_context(
    session: Session,
    request: Request,
    **extra: Any,
) -> dict[str, Any]:
    accounts = session.scalars(
        select(AuthorisedAccount).order_by(AuthorisedAccount.id.desc())
    ).all()
    gmail_account = next(
        (a for a in accounts if a.provider == "gmail" and a.status == "connected"), None
    )
    messages = session.scalars(
        select(RecruitmentMessage).order_by(RecruitmentMessage.id.desc()).limit(20)
    ).all()
    last = session.scalar(
        select(RecruitmentMessage).order_by(RecruitmentMessage.retrieved_at.desc()).limit(1)
    )
    context = _ctx(
        session,
        request,
        active="integrations",
        portals=portal_tools.PORTALS,
        portal_summary=portal_tools.summary(),
        gmail_configured=gmail_tools.is_configured(),
        gmail_status=gmail_tools.token_status(),
        gmail_account=gmail_account,
        messages=messages,
        saved_count=session.scalar(select(func.count(RecruitmentMessage.id))) or 0,
        interview_count=session.scalar(
            select(func.count(RecruitmentMessage.id)).where(
                RecruitmentMessage.status == "interview"
            )
        ) or 0,
        last_retrieval=last.retrieved_at if last else None,
        scan_records=None,
        query=gmail_tools.DEFAULT_QUERY,
        redirect_uri=gmail_tools.oauth_config()["redirect_uri"],
    )
    context.update(extra)
    return context


@router.get("/integrations")
def integrations_page(request: Request, session: Session = Depends(get_session)):
    return render(request, "integrations.html", _integration_context(session, request))


@router.get("/integrations/gmail/connect")
def gmail_connect(request: Request):
    try:
        state, challenge = gmail_tools.new_state()
        url = gmail_tools.authorization_url(state, challenge)
    except gmail_tools.GmailError as exc:
        return _redirect("/integrations", str(exc), error=True)
    return RedirectResponse(url, status_code=303)


@router.get("/integrations/gmail/callback")
def gmail_callback(
    request: Request,
    code: str = "",
    state: str = "",
    error: str = "",
    session: Session = Depends(get_session),
):
    if error:
        return _redirect("/integrations", f"Google returned: {error}", error=True)
    verifier = gmail_tools.consume_state(state)
    if not verifier:
        return _redirect(
            "/integrations", "Invalid or expired OAuth state. Try connecting again.", error=True
        )
    if not code:
        return _redirect("/integrations", "Google returned no authorisation code.", error=True)
    try:
        token = gmail_tools.exchange_code(code, verifier)
        token["email"] = gmail_tools.account_email(token["access_token"])
    except gmail_tools.GmailError as exc:
        return _redirect("/integrations", str(exc), error=True)
    gmail_tools.save_token(token)
    account = session.scalar(
        select(AuthorisedAccount).where(
            AuthorisedAccount.provider == "gmail",
            AuthorisedAccount.account_email == token["email"],
        )
    ) or AuthorisedAccount(provider="gmail", account_email=token["email"])
    account.scopes = token.get("scopes") or gmail_tools.SCOPES
    account.token_path = str(gmail_tools.token_path())
    account.status = "connected"
    account.revoked_at = None
    session.add(account)
    session.commit()
    return _redirect(
        "/integrations",
        f"Gmail connected read-only for {token['email']}. Nothing is saved until you review a scan.",
    )


@router.post("/integrations/gmail/scan")
def gmail_scan(
    request: Request,
    query: str = Form(""),
    limit: int = Form(25),
    session: Session = Depends(get_session),
):
    try:
        records = gmail_tools.scan(query.strip(), max(1, min(limit, 50)))
    except gmail_tools.GmailError as exc:
        return _redirect("/integrations", str(exc), error=True)
    return render(
        request,
        "integrations.html",
        _integration_context(
            session,
            request,
            scan_records=records,
            query=query or gmail_tools.DEFAULT_QUERY,
        ),
    )


@router.post("/integrations/gmail/save")
def gmail_save(
    request: Request,
    message_ids: list[str] = Form([]),
    session: Session = Depends(get_session),
):
    if not message_ids:
        return _redirect("/integrations", "Select at least one email to save.", error=True)
    saved = 0
    for message_id in message_ids[:50]:
        try:
            parsed = gmail_tools.parse_recruitment_email(gmail_tools.fetch_one(message_id))
        except gmail_tools.GmailError as exc:
            return _redirect("/integrations", str(exc), error=True)
        exists = session.scalar(
            select(RecruitmentMessage).where(
                RecruitmentMessage.source == "gmail",
                RecruitmentMessage.external_id == parsed["external_id"],
            )
        )
        if exists:
            continue
        session.add(
            RecruitmentMessage(
                source="gmail",
                external_id=parsed["external_id"],
                thread_id=parsed["thread_id"],
                company=parsed["company"],
                job_title=parsed["job_title"],
                status=parsed["status"],
                interview_at=(
                    datetime.fromisoformat(parsed["interview_at"])
                    if parsed["interview_at"]
                    else None
                ),
                subject=parsed["subject"],
                snippet=parsed["snippet"],
                source_url=parsed["source_url"],
                saved=True,
                meta=parsed,
            )
        )
        saved += 1
    session.commit()
    return _redirect("/integrations", f"Saved {saved} reviewed recruitment email(s).")


@router.post("/integrations/gmail/disconnect")
def gmail_disconnect(session: Session = Depends(get_session)):
    revoked = gmail_tools.revoke()
    accounts = session.scalars(
        select(AuthorisedAccount).where(AuthorisedAccount.provider == "gmail")
    ).all()
    for account in accounts:
        account.status = "revoked"
        account.revoked_at = datetime.now(timezone.utc).replace(tzinfo=None)
    session.commit()
    note = "Access revoked at Google and the local token deleted." if revoked else "Local token deleted."
    return _redirect("/integrations", f"Gmail disconnected. {note}")


# --------------------------------------------------------------------------
# Profile editor (writes gitignored overrides, never the canonical YAML)
# --------------------------------------------------------------------------
def _education_year(education: list[dict[str, Any]], key: str) -> str:
    for row in education:
        if key in str(row.get("degree", "")).upper():
            return str(row.get("year") or "")
    return ""


def _profile_values(profile) -> dict[str, Any]:
    mca_status = "Pursuing"
    for row in profile.education:
        degree = str(row.get("degree", "")).upper()
        if "MCA" in degree or "MASTER" in degree:
            mca_status = str(row.get("status") or "Pursuing")
            break
    candidate = profile.raw.get("candidate") or {}
    relocate = candidate.get("willing_relocate")
    if relocate is None:
        relocate = str(profile.answers.get("willing_to_relocate", "No")).lower().startswith("y")
    return {
        "full_name": profile.full_name,
        "headline": profile.headline,
        "email": profile.email,
        "phone": profile.phone,
        "location": profile.location,
        "notice_period": str(profile.answers.get("notice_period") or ""),
        "skills_core": ", ".join(profile.core_skills),
        "expected_ctc": str(profile.answers.get("expected_ctc") or ""),
        "current_ctc": str(profile.answers.get("current_ctc") or ""),
        "bca_year": _education_year(profile.education, "BCA"),
        "mca_status": mca_status,
        "mca_year": _education_year(profile.education, "MCA"),
        "remote": bool(candidate.get("willing_remote", True)),
        "relocate": bool(relocate),
    }


@router.get("/profile")
def profile_editor(request: Request, session: Session = Depends(get_session)):
    import yaml

    profile = load_profile()
    overrides = load_overrides()
    return render(
        request,
        "profile.html",
        _ctx(
            session,
            request,
            active="profile",
            values=_profile_values(profile),
            overrides=overrides,
            overrides_text=yaml.safe_dump(overrides, sort_keys=False) if overrides else "",
            error="",
        ),
    )


@router.post("/profile")
def profile_save(
    request: Request,
    full_name: str = Form(""),
    headline: str = Form(""),
    email: str = Form(""),
    phone: str = Form(""),
    location: str = Form(""),
    notice_period: str = Form(""),
    skills_core: str = Form(""),
    expected_ctc: str = Form(""),
    current_ctc: str = Form(""),
    bca_year: str = Form(""),
    mca_status: str = Form("Pursuing"),
    mca_year: str = Form(""),
    remote: str = Form(""),
    relocate: str = Form(""),
    session: Session = Depends(get_session),
):
    import re

    values = {
        "full_name": full_name.strip(),
        "headline": headline.strip(),
        "email": email.strip(),
        "phone": phone.strip(),
        "location": location.strip(),
        "notice_period": notice_period.strip(),
        "skills_core": skills_core.strip(),
        "expected_ctc": expected_ctc.strip(),
        "current_ctc": current_ctc.strip(),
        "bca_year": bca_year.strip(),
        "mca_status": mca_status if mca_status in {"Pursuing", "Completed"} else "Pursuing",
        "mca_year": mca_year.strip(),
        "remote": bool(remote),
        "relocate": bool(relocate),
    }
    error = ""
    if not values["full_name"]:
        error = "A full name is required."
    elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", values["email"]):
        error = "Enter a valid email address."
    if error:
        return render(
            request,
            "profile.html",
            _ctx(
                session,
                request,
                active="profile",
                values=values,
                overrides=load_overrides(),
                overrides_text="",
                error=error,
            ),
        )

    overrides = load_overrides()
    candidate = overrides.setdefault("candidate", {})
    candidate.update(
        {
            "full_name": values["full_name"],
            "headline": values["headline"],
            "email": values["email"],
            "phone": values["phone"],
            "location": values["location"],
            "willing_remote": values["remote"],
            "willing_relocate": values["relocate"],
        }
    )
    candidate.setdefault("skills", {})["core"] = [
        skill.strip() for skill in values["skills_core"].split(",") if skill.strip()
    ]
    answers = candidate.setdefault("answers", {})
    answers["notice_period"] = values["notice_period"]
    answers["expected_ctc"] = values["expected_ctc"] or None
    answers["current_ctc"] = values["current_ctc"] or None
    answers["willing_to_relocate"] = "Yes" if values["relocate"] else "No"

    current = effective_profile()
    education = [dict(row) for row in (current.get("candidate", {}).get("education") or [])]
    for row in education:
        degree = str(row.get("degree", "")).upper()
        if "BCA" in degree:
            row["status"] = "Graduated"
            if values["bca_year"]:
                row["year"] = values["bca_year"]
        elif "MCA" in degree or "MASTER" in degree:
            row["status"] = values["mca_status"]
            if values["mca_year"]:
                row["year"] = values["mca_year"]
    candidate["education"] = education

    save_overrides(overrides)
    profile = load_profile()
    sync_profile_to_db(session, profile)
    session.commit()
    return _redirect(
        "/profile",
        "Profile saved to config/profile.local.yaml. Unknown values stay empty.",
    )


@router.post("/profile/reset")
def profile_reset(session: Session = Depends(get_session)):
    reset_overrides()
    profile = load_profile()
    sync_profile_to_db(session, profile)
    session.commit()
    return _redirect("/profile", "Local overrides removed; using config/profile.yaml.")
