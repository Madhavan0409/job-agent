"""FastAPI routes for the AI Interview Coach UI and JSON API."""

from __future__ import annotations

import threading
import time
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.coach import company as company_tools
from app.coach import interviewer, prep as prep_tools, progress
from app.coach.coding import run_submission
from app.coach.content import EXERCISES, QUESTIONS, TOPICS
from app.coach.evaluation import DIMENSION_LABELS, evaluate_answer
from app.coach.integration import (
    build_plan,
    gap_analysis,
    plan_detail,
    prep_dashboard,
    refresh_plan_progress,
    sync_plans,
)
from app.coach.models import (
    CodingExercise,
    CodingSubmission,
    CompanyQuestion,
    CompanyResearch,
    CurriculumTopic,
    INTERVIEW_FORMATS,
    InterviewAnswer,
    InterviewSession,
    JobPreparationPlan,
    KnowledgeScore,
    LearningProfile,
    LearningSession,
    QuestionBankItem,
    RevisionItem,
    TRACKS,
    utcnow,
)
from app.coach.schedule import normalise_schedule
from app.coach.seed import get_or_create_profile, seed_all
from app.config import get_settings
from app.db.base import get_session
from app.db.models import DiscoveredJob, JobApplication
from app.domain.llm import OllamaClient

router = APIRouter(prefix="/coach")
_seed_lock = threading.Lock()
COACH_TEMPLATES = Path(__file__).parent / "templates"
API_TEMPLATES = Path(__file__).parent.parent / "api" / "templates"
templates = Jinja2Templates(directory=[str(COACH_TEMPLATES), str(API_TEMPLATES)])
templates.env.globals["TRACKS"] = TRACKS
templates.env.globals["INTERVIEW_FORMATS"] = INTERVIEW_FORMATS
templates.env.globals["today"] = date.today

_llm_cache: dict[str, Any] = {"at": 0.0, "value": "unknown"}


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def _score_class(score: Any) -> str:
    try:
        value = float(score)
    except (TypeError, ValueError):
        return "muted"
    if value >= 80:
        return "good"
    if value >= 60:
        return "warn"
    return "bad"


def _short_dt(value: Any) -> str:
    if value in (None, ""):
        return "—"
    if hasattr(value, "strftime"):
        return value.strftime("%d %b %H:%M")
    return str(value)[:16]


templates.env.filters["score_class"] = _score_class
templates.env.filters["short_dt"] = _short_dt
templates.env.filters["track_label"] = lambda key: TRACKS.get(str(key), str(key).replace("_", " ").title())
templates.env.filters["pct"] = lambda value: f"{float(value or 0):.0f}%"


def _model_status() -> str:
    if time.time() - float(_llm_cache["at"]) > 300:
        settings = get_settings()
        status = OllamaClient(settings).status()
        _llm_cache["value"] = (
            f"{settings.ollama_model} ready" if status.available else f"{settings.ollama_model}: {status.reason}"
        )
        _llm_cache["at"] = time.time()
    return str(_llm_cache["value"])


def _ctx(session: Session, request: Request, **extra: Any) -> dict[str, Any]:
    settings = get_settings()
    ctx: dict[str, Any] = {
        "request": request,
        "settings": settings,
        "target": settings.daily_target,
        "live_enabled": settings.live_submit_effective(),
        "db_kind": "SQLite" if settings.db_url.startswith("sqlite") else "PostgreSQL",
        "model_status": _model_status(),
        "running": False,
        "last_run": None,
        "msg": request.query_params.get("msg"),
        "msg_type": request.query_params.get("msg_type", "info"),
        "active": "coach",
    }
    ctx.update(extra)
    return ctx


def render(request: Request, name: str, context: dict[str, Any]):
    return templates.TemplateResponse(request, name, context)


def _redirect(url: str, msg: str = "", error: bool = False) -> RedirectResponse:
    separator = "&" if "?" in url else "?"
    if msg:
        from urllib.parse import quote

        url = f"{url}{separator}msg={quote(msg)}" + ("&msg_type=error" if error else "")
    return RedirectResponse(url, status_code=303)


def _profile(session: Session) -> LearningProfile:
    profile = get_or_create_profile(session)
    _ensure_content(session)
    return profile


def _ensure_content(session: Session) -> None:
    """Keep the curriculum in sync with the code, including after upgrades.

    Seeding is an idempotent upsert, but running it on every request would be
    wasteful, so it only runs when the stored topic or question count differs
    from the shipped content (for example after this release added tracks).
    Use ``python -m app.coach.cli seed`` after editing existing content.

    A lock plus a re-check prevents two concurrent requests from seeding at
    the same time and colliding on unique slugs.
    """
    from app.coach.content import EXERCISES, QUESTIONS, TOPICS

    def out_of_sync() -> bool:
        topic_count = session.scalar(select(func.count(CurriculumTopic.id))) or 0
        question_count = session.scalar(select(func.count(QuestionBankItem.id))) or 0
        exercise_count = session.scalar(select(func.count(CodingExercise.id))) or 0
        return (
            topic_count != len(TOPICS)
            or question_count != len(QUESTIONS)
            or exercise_count != len(EXERCISES)
        )

    if out_of_sync():
        with _seed_lock:
            if out_of_sync():
                seed_all(session)
    session.commit()


def _topic_by_slug(session: Session, slug: str) -> CurriculumTopic:
    topic = session.scalar(select(CurriculumTopic).where(CurriculumTopic.slug == slug))
    if topic is None:
        raise HTTPException(404, "Topic not found")
    return topic


def _knowledge_map(session: Session, profile_id: int) -> dict[int, KnowledgeScore]:
    rows = session.scalars(
        select(KnowledgeScore).where(KnowledgeScore.profile_id == profile_id)
    ).all()
    return {row.topic_id: row for row in rows}


def _next_task(session: Session, profile: LearningProfile, stats: dict[str, Any]) -> dict[str, Any]:
    due = progress.due_revisions(session, profile.id, limit=1)
    if due:
        return {
            "label": "Clear your due revision",
            "detail": due[0]["label"],
            "href": "/coach/revision",
        }
    weak = progress.weak_topic_rows(session, profile.id, limit=1)
    if weak:
        return {
            "label": "Fix your weakest topic",
            "detail": weak[0]["topic"].title,
            "href": f"/coach/learn/{weak[0]['topic'].slug}",
        }
    if stats["scored_topics"] < 1:
        return {
            "label": "Start with one topic",
            "detail": "Python data types and the object model",
            "href": "/coach/learn/python-data-types",
        }
    return {
        "label": "Run a short mock interview",
        "detail": "Technical screening, six questions",
        "href": "/coach/interview",
    }


# --------------------------------------------------------------------------
# Dashboard
# --------------------------------------------------------------------------
@router.get("")
@router.get("/")
def dashboard(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    stats = progress.dashboard_stats(session, profile)
    tracks = progress.track_progress(session, profile.id)
    due = progress.due_revisions(session, profile.id, limit=6)
    weak = progress.weak_topic_rows(session, profile.id, limit=5)
    prep = prep_dashboard(session, profile)
    sessions = interviewer.score_history(session, profile.id, limit=5)
    schedule = profile.schedule or {}
    blocks = schedule.get("blocks") or []
    ctx = _ctx(
        session,
        request,
        profile=profile,
        stats=stats,
        tracks=tracks,
        due=due,
        weak=weak,
        prep=prep,
        sessions=sessions,
        blocks=blocks,
        next_task=_next_task(session, profile, stats),
        history=progress.history_by_day(session, profile.id, days=14),
    )
    return render(request, "dashboard.html", ctx)


# --------------------------------------------------------------------------
# Learn mode
# --------------------------------------------------------------------------
@router.get("/learn")
def learn(
    request: Request,
    track: str = "",
    level: str = "",
    q: str = "",
    session: Session = Depends(get_session),
):
    profile = _profile(session)
    stmt = select(CurriculumTopic).order_by(CurriculumTopic.order_index)
    if track in TRACKS:
        stmt = stmt.where(CurriculumTopic.track == track)
    if level in {"beginner", "intermediate", "advanced"}:
        stmt = stmt.where(CurriculumTopic.level == level)
    if q.strip():
        like = f"%{q.strip()}%"
        stmt = stmt.where(CurriculumTopic.title.ilike(like) | CurriculumTopic.summary.ilike(like))
    topics = session.scalars(stmt).all()
    scores = _knowledge_map(session, profile.id)
    counts = session.execute(
        select(CurriculumTopic.track, func.count(CurriculumTopic.id)).group_by(CurriculumTopic.track)
    ).all()
    ctx = _ctx(
        session,
        request,
        profile=profile,
        topics=topics,
        scores=scores,
        track=track,
        level=level,
        q=q,
        counts=dict(counts),
    )
    return render(request, "learn.html", ctx)


@router.get("/learn/{slug}")
def topic_detail(
    slug: str,
    request: Request,
    q: int | None = None,
    reveal: int = 0,
    include_generated: int = 0,
    session: Session = Depends(get_session),
):
    profile = _profile(session)
    topic = _topic_by_slug(session, slug)
    statement = select(QuestionBankItem).where(QuestionBankItem.topic_id == topic.id)
    if not include_generated:
        # Template-generated practice is hidden by default; the deep,
        # authored questions are what you see first.
        statement = statement.where(
            QuestionBankItem.source.notin_(["generated_from_topic", "generated_scenario"])
        )
    questions = session.scalars(
        statement.order_by(QuestionBankItem.difficulty, QuestionBankItem.id)
    ).all()
    selected = None
    if questions:
        selected = next((item for item in questions if item.id == q), questions[0])
    score = session.scalar(
        select(KnowledgeScore).where(
            KnowledgeScore.profile_id == profile.id, KnowledgeScore.topic_id == topic.id
        )
    )
    exercises = session.scalars(
        select(CodingExercise).where(CodingExercise.track == topic.track).limit(3)
    ).all()

    recent = session.scalars(
        select(LearningSession)
        .where(
            LearningSession.profile_id == profile.id,
            LearningSession.topic_id == topic.id,
            LearningSession.mode == "learn",
        )
        .order_by(LearningSession.started_at.desc())
        .limit(3)
    ).all()
    attempts = [
        row.meta for row in recent if (row.meta or {}).get("question_id") == (selected.id if selected else None)
    ]

    ctx = _ctx(
        session,
        request,
        profile=profile,
        topic=topic,
        questions=questions,
        selected=selected,
        score=score,
        exercises=exercises,
        attempts=attempts,
        reveal=bool(reveal),
        include_generated=include_generated,
        evaluation=None,
        submitted_answer="",
        prev_topic=session.scalar(
            select(CurriculumTopic)
            .where(CurriculumTopic.order_index < topic.order_index)
            .order_by(CurriculumTopic.order_index.desc())
        ),
        next_topic=session.scalar(
            select(CurriculumTopic)
            .where(CurriculumTopic.order_index > topic.order_index)
            .order_by(CurriculumTopic.order_index.asc())
        ),
    )
    return render(request, "topic.html", ctx)


@router.post("/learn/{slug}/answer")
def topic_answer(
    slug: str,
    request: Request,
    question_id: int = Form(...),
    answer: str = Form(""),
    session: Session = Depends(get_session),
):
    profile = _profile(session)
    topic = _topic_by_slug(session, slug)
    question = session.get(QuestionBankItem, question_id)
    if question is None or question.topic_id != topic.id:
        raise HTTPException(404, "Question not found for this topic")

    llm = OllamaClient(get_settings())
    from app.coach.judge import get_judge

    evaluation = evaluate_answer(question, answer, judge=get_judge())
    mistake = (evaluation.missing_points or evaluation.incorrect_points or [""])[0]

    if evaluation.score is not None:
        progress.update_topic_result(
            session, profile.id, topic.id, evaluation.score, mistake=str(mistake)[:300], source="learn"
        )
        progress.schedule_revision(
            session,
            profile.id,
            "question",
            question.id,
            due_at=utcnow(),
            note=f"Learn-mode score {evaluation.score:.0f}",
        )
    progress.schedule_revision(
        session,
        profile.id,
        "topic",
        topic.id,
        due_at=utcnow(),
        note=f"Studied {topic.title}",
    )
    progress.record_activity(
        session,
        profile,
        minutes=4.0,
        questions_answered=1,
        score=evaluation.score,
        meta={"mode": "learn", "topic": topic.slug},
    )
    session.add(
        LearningSession(
            profile_id=profile.id,
            mode="learn",
            topic_id=topic.id,
            started_at=utcnow(),
            ended_at=utcnow(),
            duration_minutes=4.0,
            questions_asked=1,
            questions_answered=1,
            score=evaluation.score,
            meta={
                "question_id": question.id,
                "answer": answer[:4000],
                "evaluation": evaluation.as_dict(),
            },
        )
    )
    session.commit()

    questions = session.scalars(
        select(QuestionBankItem)
        .where(QuestionBankItem.topic_id == topic.id)
        .order_by(QuestionBankItem.difficulty, QuestionBankItem.id)
    ).all()
    score = session.scalar(
        select(KnowledgeScore).where(
            KnowledgeScore.profile_id == profile.id, KnowledgeScore.topic_id == topic.id
        )
    )
    ctx = _ctx(
        session,
        request,
        profile=profile,
        topic=topic,
        questions=questions,
        selected=question,
        score=score,
        exercises=[],
        attempts=[],
        reveal=True,
        evaluation=evaluation,
        submitted_answer=answer,
        prev_topic=None,
        next_topic=None,
        scroll="answer",
    )
    return render(request, "topic.html", ctx)


@router.post("/learn/{slug}/complete")
def topic_complete(slug: str, session: Session = Depends(get_session)):
    profile = _profile(session)
    topic = _topic_by_slug(session, slug)
    minutes = float(topic.est_minutes or 25)
    progress.record_activity(session, profile, minutes=minutes, topics_learned=1, meta={"mode": "learn"})
    progress.schedule_revision(
        session,
        profile.id,
        "topic",
        topic.id,
        due_at=utcnow() + timedelta(days=1),
        note="Marked studied",
    )
    progress.update_topic_result(session, profile.id, topic.id, 60.0, source="learn-complete")
    session.commit()
    return _redirect(f"/coach/learn/{slug}", "Marked as studied. Revision scheduled for tomorrow.")


# --------------------------------------------------------------------------
# Revision, weakness and mistakes
# --------------------------------------------------------------------------
@router.get("/revision")
def revision(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    due = progress.due_revisions(session, profile.id, limit=30)
    upcoming = session.scalars(
        select(RevisionItem)
        .where(
            RevisionItem.profile_id == profile.id,
            RevisionItem.status == "scheduled",
        )
        .order_by(RevisionItem.due_at)
        .limit(20)
    ).all()
    weak = progress.weak_topic_rows(session, profile.id, limit=12)
    mistakes = progress.recent_mistakes(session, profile.id, limit=10)
    counts = progress.revision_counts(session, profile.id)
    ctx = _ctx(
        session,
        request,
        profile=profile,
        due=due,
        upcoming=upcoming,
        weak=weak,
        mistakes=mistakes,
        counts=counts,
    )
    return render(request, "revision.html", ctx)


@router.post("/revision/{item_id}/grade")
def revision_grade(
    item_id: int,
    quality: int = Form(...),
    session: Session = Depends(get_session),
):
    profile = _profile(session)
    item = session.get(RevisionItem, item_id)
    if item is None or item.profile_id != profile.id:
        raise HTTPException(404, "Revision item not found")
    progress.grade_revision(session, item, quality)
    progress.record_activity(session, profile, minutes=3.0, revisions_done=1)
    session.commit()
    return _redirect("/coach/revision", "Revision rescheduled.")


@router.get("/weakness")
def weakness(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    weak = progress.weak_topic_rows(session, profile.id, limit=20)
    topics = [row["topic"] for row in weak]
    questions = []
    if topics:
        questions = session.scalars(
            select(QuestionBankItem)
            .where(QuestionBankItem.topic_id.in_([t.id for t in topics]))
            .order_by(QuestionBankItem.difficulty)
            .limit(20)
        ).all()
    ctx = _ctx(session, request, profile=profile, weak=weak, questions=questions)
    return render(request, "weakness.html", ctx)


@router.get("/mistakes")
def mistakes(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    ctx = _ctx(
        session,
        request,
        profile=profile,
        mistakes=progress.recent_mistakes(session, profile.id, limit=30),
        weak=progress.weak_topic_rows(session, profile.id, limit=10),
    )
    return render(request, "mistakes.html", ctx)


# --------------------------------------------------------------------------
# Practice mode
# --------------------------------------------------------------------------
@router.get("/practice")
def practice(request: Request, track: str = "", session: Session = Depends(get_session)):
    profile = _profile(session)
    stmt = select(CodingExercise).order_by(CodingExercise.track, CodingExercise.difficulty)
    if track:
        stmt = stmt.where(CodingExercise.track == track)
    exercises = session.scalars(stmt).all()
    submissions = session.scalars(
        select(CodingSubmission)
        .where(CodingSubmission.profile_id == profile.id)
        .order_by(CodingSubmission.created_at.desc())
        .limit(40)
    ).all()
    latest: dict[int, CodingSubmission] = {}
    for sub in submissions:
        latest.setdefault(sub.exercise_id, sub)
    ctx = _ctx(
        session,
        request,
        profile=profile,
        exercises=exercises,
        latest=latest,
        track=track,
        submissions=submissions[:10],
    )
    return render(request, "practice.html", ctx)


@router.get("/practice/{slug}")
def exercise_detail(
    slug: str,
    request: Request,
    session: Session = Depends(get_session),
):
    profile = _profile(session)
    exercise = session.scalar(select(CodingExercise).where(CodingExercise.slug == slug))
    if exercise is None:
        raise HTTPException(404, "Exercise not found")
    last = session.scalar(
        select(CodingSubmission)
        .where(
            CodingSubmission.exercise_id == exercise.id,
            CodingSubmission.profile_id == profile.id,
        )
        .order_by(CodingSubmission.created_at.desc())
    )
    ctx = _ctx(
        session,
        request,
        profile=profile,
        exercise=exercise,
        code=last.code if last else exercise.starter_code,
        result=None,
        last=last,
        revealed=request.query_params.get("reveal") == "1",
    )
    return render(request, "exercise.html", ctx)


@router.post("/practice/{slug}/run")
def exercise_run(
    slug: str,
    request: Request,
    code: str = Form(""),
    session: Session = Depends(get_session),
):
    profile = _profile(session)
    exercise = session.scalar(select(CodingExercise).where(CodingExercise.slug == slug))
    if exercise is None:
        raise HTTPException(404, "Exercise not found")
    result = run_submission(exercise, code)
    submission = CodingSubmission(
        exercise_id=exercise.id,
        profile_id=profile.id,
        code=code[:20_000],
        passed=result.passed,
        tests_passed=result.tests_passed,
        tests_total=result.tests_total,
        output=result.output[:4000],
        error=result.error[:2000],
        duration_ms=result.duration_ms,
        score=result.score,
        feedback=result.feedback,
    )
    session.add(submission)
    progress.record_activity(
        session,
        profile,
        minutes=8.0,
        coding_passed=1 if result.passed else 0,
        meta={"exercise": exercise.slug},
    )
    if exercise.track in TRACKS:
        topic = session.scalar(
            select(CurriculumTopic)
            .where(CurriculumTopic.track == exercise.track, CurriculumTopic.is_core.is_(True))
            .order_by(CurriculumTopic.order_index)
        )
        if topic:
            progress.update_topic_result(
                session,
                profile.id,
                topic.id,
                result.score,
                mistake="" if result.passed else "Coding exercise failed; review edge cases.",
                source="practice",
            )
    session.commit()
    ctx = _ctx(
        session,
        request,
        profile=profile,
        exercise=exercise,
        code=code,
        result=result.as_dict(),
        last=submission,
        revealed=request.query_params.get("reveal") == "1",
    )
    return render(request, "exercise.html", ctx)


# --------------------------------------------------------------------------
# Interview mode
# --------------------------------------------------------------------------
@router.get("/interview")
def interview_home(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    history = session.scalars(
        select(InterviewSession)
        .where(
            InterviewSession.profile_id == profile.id,
            InterviewSession.mode != "learn",
        )
        .order_by(InterviewSession.started_at.desc())
        .limit(12)
    ).all()
    active = [row for row in history if row.status == "active"]
    scheduled = session.scalars(
        select(JobApplication)
        .where(
            JobApplication.status == "interview_scheduled",
            JobApplication.interview_at.is_not(None),
        )
        .order_by(JobApplication.interview_at)
        .limit(6)
    ).all()
    jobs: list[dict[str, Any]] = []
    for application in scheduled:
        job = session.get(DiscoveredJob, application.job_id)
        if job:
            jobs.append({"application": application, "job": job})
    companies = company_tools.list_companies(session)
    ctx = _ctx(
        session,
        request,
        profile=profile,
        history=history,
        active=active,
        jobs=jobs,
        companies=companies,
        dims=interviewer.dimension_history(session, profile.id),
        formats=INTERVIEW_FORMATS,
    )
    return render(request, "interview.html", ctx)


@router.post("/interview/start")
def interview_start(
    request: Request,
    format: str = Form("technical_screen"),
    mode: str = Form("practice"),
    company: str = Form(""),
    job_id: str = Form(""),
    count: str = Form(""),
    session: Session = Depends(get_session),
):
    profile = _profile(session)
    try:
        parsed_job = int(job_id) if job_id.strip() else None
    except ValueError:
        parsed_job = None
    try:
        parsed_count = int(count) if count.strip() else None
    except ValueError:
        parsed_count = None
    try:
        row = interviewer.create_interview(
            session,
            profile,
            format,
            mode="timed" if format == "mock_test" else mode,
            company=company.strip(),
            job_id=parsed_job,
            count=parsed_count,
        )
    except interviewer.InterviewError as exc:
        return _redirect("/coach/interview", str(exc), error=True)
    session.commit()
    return _redirect(f"/coach/interview/{row.id}")


@router.get("/interview/{session_id}")
def interview_session_view(
    session_id: int,
    request: Request,
    session: Session = Depends(get_session),
):
    profile = _profile(session)
    interview = session.get(InterviewSession, session_id)
    if interview is None or interview.profile_id != profile.id:
        raise HTTPException(404, "Interview not found")

    if interview.status == "active" and interviewer.current_ref(interview) is None:
        interviewer.finalise(session, interview)
        session.commit()

    question = interviewer.current_question(session, interview) if interview.status == "active" else None
    answers = session.scalars(
        select(InterviewAnswer)
        .where(InterviewAnswer.session_id == interview.id)
        .order_by(InterviewAnswer.position)
    ).all()
    last = answers[-1] if answers else None
    detail = interviewer.answer_payload(session, last) if last else None
    ctx = _ctx(
        session,
        request,
        profile=profile,
        interview=interview,
        question=question,
        answers=answers,
        last=last,
        detail=detail,
        pct=interviewer.session_progress(interview),
        remaining=interviewer.remaining_seconds(interview),
    )
    return render(request, "session.html", ctx)


@router.post("/interview/{session_id}/answer")
def interview_answer(
    session_id: int,
    answer: str = Form(""),
    session: Session = Depends(get_session),
):
    profile = _profile(session)
    interview = session.get(InterviewSession, session_id)
    if interview is None or interview.profile_id != profile.id:
        raise HTTPException(404, "Interview not found")
    llm = OllamaClient(get_settings())
    try:
        interviewer.submit_answer(session, interview, answer, llm=llm if llm.available else None)
    except interviewer.InterviewError as exc:
        session.commit()
        return _redirect(f"/coach/interview/{session_id}", str(exc), error=True)
    session.commit()
    return _redirect(f"/coach/interview/{session_id}#last-answer")


@router.post("/interview/{session_id}/finish")
def interview_finish(session_id: int, session: Session = Depends(get_session)):
    profile = _profile(session)
    interview = session.get(InterviewSession, session_id)
    if interview is None or interview.profile_id != profile.id:
        raise HTTPException(404, "Interview not found")
    interviewer.finalise(session, interview)
    session.commit()
    return _redirect(f"/coach/interview/{session_id}")


# --------------------------------------------------------------------------
# Company mode
# --------------------------------------------------------------------------
@router.get("/company")
def company_home(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    companies = company_tools.list_companies(session)
    counts = {
        row.id: company_tools.evidence_counts(
            session.scalars(select(CompanyQuestion).where(CompanyQuestion.company_research_id == row.id)).all()
        )
        for row in companies
    }
    ctx = _ctx(session, request, profile=profile, companies=companies, counts=counts)
    return render(request, "company.html", ctx)


@router.post("/company/research")
def company_research_route(
    request: Request,
    company: str = Form(...),
    website: str = Form(""),
    careers_url: str = Form(""),
    jd_text: str = Form(""),
    fetch: str = Form(""),
    session: Session = Depends(get_session),
):
    _profile(session)
    try:
        research = company_tools.research_company(
            session,
            company,
            website=website.strip(),
            careers_url=careers_url.strip(),
            jd_text=jd_text.strip(),
            fetch=bool(fetch),
        )
    except ValueError as exc:
        return _redirect("/coach/company", str(exc), error=True)
    session.commit()
    return _redirect(
        f"/coach/company/{research.slug}",
        f"Research status: {research.status}. Evidence labels are shown on every question.",
    )


@router.get("/company/{slug}")
def company_detail(slug: str, request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    research = session.scalar(select(CompanyResearch).where(CompanyResearch.slug == slug))
    if research is None:
        raise HTTPException(404, "Company not found")
    questions = company_tools.company_questions(session, research.id)
    plan = prep_tools.latest_plan(session, research.id)
    ctx = _ctx(
        session,
        request,
        profile=profile,
        research=research,
        questions=questions,
        counts=company_tools.evidence_counts(questions),
        plan=plan,
        question_links=prep_tools.manual_question_links(
            research.company, plan.role if plan else ""
        ),
    )
    return render(request, "company_detail.html", ctx)


@router.post("/company/{slug}/prep")
def company_prep(
    slug: str,
    request: Request,
    role: str = Form(...),
    jd_text: str = Form(""),
    report_text: str = Form(""),
    source_url: str = Form(""),
    fetch: str = Form(""),
    max_questions: int = Form(20),
    session: Session = Depends(get_session),
):
    _profile(session)
    research = session.scalar(select(CompanyResearch).where(CompanyResearch.slug == slug))
    if research is None:
        raise HTTPException(404, "Company not found")
    try:
        plan = prep_tools.build_role_prep(
            session,
            research.company,
            role,
            jd_text=jd_text.strip(),
            report_text=report_text.strip(),
            source_url=source_url.strip(),
            fetch=bool(fetch),
            max_questions=max(1, min(int(max_questions or 20), 40)),
        )
    except ValueError as exc:
        return _redirect(f"/coach/company/{slug}", str(exc), error=True)
    session.commit()
    return _redirect(
        f"/coach/company/{slug}",
        (
            f"Prep for {plan.role}: {plan.created_questions} predicted question(s), "
            f"{len(plan.concepts)} concept(s), {len(plan.gaps)} uncovered skill(s). "
            "No company question bank was claimed."
        ),
    )


@router.post("/company/{slug}/reported")
def company_reported(
    slug: str,
    request: Request,
    source_url: str = Form(""),
    text: str = Form(""),
    session: Session = Depends(get_session),
):
    _profile(session)
    research = session.scalar(select(CompanyResearch).where(CompanyResearch.slug == slug))
    if research is None:
        raise HTTPException(404, "Company not found")
    try:
        result = company_tools.add_reported_experience(
            session, research.company, source_url.strip(), text.strip()
        )
    except ValueError as exc:
        return _redirect(f"/coach/company/{slug}", str(exc), error=True)
    session.commit()
    return _redirect(
        f"/coach/company/{slug}",
        f"Saved {result['created']} REPORTED question(s). They are not company-verified.",
    )


# --------------------------------------------------------------------------
# Scenario Lab: applied, multi-constraint practice with rubric feedback
# --------------------------------------------------------------------------
def _scenario_question(session: Session, question_id: int) -> QuestionBankItem:
    question = session.get(QuestionBankItem, question_id)
    if question is None or question.kind != "scenario_lab":
        raise HTTPException(404, "Scenario not found")
    return question


@router.get("/scenarios")
def scenarios_home(
    request: Request,
    track: str = "",
    difficulty: str = "",
    q: str = "",
    include_generated: int = 0,
    session: Session = Depends(get_session),
):
    profile = _profile(session)
    statement = select(QuestionBankItem).where(QuestionBankItem.kind == "scenario_lab")
    if not include_generated:
        statement = statement.where(QuestionBankItem.source != "generated_scenario")
    if track or difficulty:
        statement = statement.join(
            CurriculumTopic, CurriculumTopic.id == QuestionBankItem.topic_id
        )
    if track:
        statement = statement.where(CurriculumTopic.track == track)
    if difficulty:
        statement = statement.where(QuestionBankItem.difficulty == difficulty)
    if q:
        statement = statement.where(QuestionBankItem.prompt.ilike(f"%{q}%"))
    rows = session.scalars(statement.order_by(QuestionBankItem.id).limit(200)).all()
    total = (
        session.scalar(
            select(func.count(QuestionBankItem.id)).where(
                QuestionBankItem.kind == "scenario_lab"
            )
        )
        or 0
    )
    ctx = _ctx(
        session,
        request,
        profile=profile,
        rows=rows,
        total=total,
        filters={"track": track, "difficulty": difficulty, "q": q},
        include_generated=include_generated,
    )
    return render(request, "scenarios.html", ctx)


@router.get("/scenarios/{question_id}")
def scenario_detail(
    question_id: int, request: Request, session: Session = Depends(get_session)
):
    profile = _profile(session)
    question = _scenario_question(session, question_id)
    topic = session.get(CurriculumTopic, question.topic_id) if question.topic_id else None
    ctx = _ctx(
        session,
        request,
        profile=profile,
        question=question,
        topic=topic,
        evaluation=None,
        submitted_answer="",
    )
    return render(request, "scenario_detail.html", ctx)


@router.post("/scenarios/{question_id}/answer")
def scenario_answer(
    question_id: int,
    request: Request,
    answer: str = Form(""),
    session: Session = Depends(get_session),
):
    profile = _profile(session)
    question = _scenario_question(session, question_id)
    topic = session.get(CurriculumTopic, question.topic_id) if question.topic_id else None

    from app.coach.judge import get_judge

    evaluation = evaluate_answer(question, answer, judge=get_judge())
    mistake = (evaluation.missing_points or evaluation.incorrect_points or [""])[0]
    if topic is not None and evaluation.score is not None:
        progress.update_topic_result(
            session,
            profile.id,
            topic.id,
            evaluation.score,
            mistake=str(mistake)[:300],
            source="scenario",
        )
    progress.record_activity(
        session,
        profile,
        minutes=6.0,
        questions_answered=1,
        score=evaluation.score,
        meta={"mode": "scenario", "question": question.slug},
    )
    session.commit()
    ctx = _ctx(
        session,
        request,
        profile=profile,
        question=question,
        topic=topic,
        evaluation=evaluation,
        submitted_answer=answer,
    )
    return render(request, "scenario_detail.html", ctx)


# --------------------------------------------------------------------------
# Plans, schedule, progress, projects, quick revision
# --------------------------------------------------------------------------
@router.get("/plan")
def plan_home(
    request: Request,
    plan_id: int | None = None,
    session: Session = Depends(get_session),
):
    profile = _profile(session)
    refresh_plan_progress(session, profile)
    session.commit()
    prep = prep_dashboard(session, profile)
    selected = None
    if plan_id:
        selected = session.get(JobPreparationPlan, plan_id)
    elif prep["plans"]:
        selected = prep["plans"][0]
    detail = plan_detail(session, selected) if selected else None
    jobs = session.scalars(
        select(DiscoveredJob).where(DiscoveredJob.is_active.is_(True)).order_by(DiscoveredJob.last_seen_at.desc()).limit(30)
    ).all()
    ctx = _ctx(
        session,
        request,
        profile=profile,
        prep=prep,
        selected=selected,
        detail=detail,
        jobs=jobs,
        blocks=(profile.schedule or {}).get("blocks", []),
        total_minutes=(profile.schedule or {}).get("total_minutes", 0),
    )
    return render(request, "plan.html", ctx)


@router.post("/plan/sync")
def plan_sync(session: Session = Depends(get_session)):
    profile = _profile(session)
    result = sync_plans(session, profile)
    session.commit()
    return _redirect(
        "/coach/plan",
        f"Synced {result['jobs_seen']} job(s): {result['created']} new plan(s), "
        f"{result['updated']} refreshed, {result['interviews']} interview(s).",
    )


@router.post("/plan/job/{job_id}")
def plan_for_job(job_id: int, session: Session = Depends(get_session)):
    profile = _profile(session)
    job = session.get(DiscoveredJob, job_id)
    if job is None:
        raise HTTPException(404, "Job not found")
    plan = build_plan(session, job, profile)
    session.commit()
    return _redirect(f"/coach/plan?plan_id={plan.id}", "Preparation plan created from the job description.")


@router.post("/schedule")
def update_schedule(
    request: Request,
    learn: int = Form(60),
    coding: int = Form(45),
    practical: int = Form(45),
    interview: int = Form(30),
    revision: int = Form(30),
    session: Session = Depends(get_session),
):
    profile = _profile(session)
    profile.schedule = normalise_schedule(
        {
            "blocks": [
                {"key": "learn", "minutes": learn},
                {"key": "coding", "minutes": coding},
                {"key": "practical", "minutes": practical},
                {"key": "interview", "minutes": interview},
                {"key": "revision", "minutes": revision},
            ]
        }
    )
    session.commit()
    return _redirect("/coach/plan", "Daily schedule updated.")


@router.get("/progress")
def progress_page(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    stats = progress.dashboard_stats(session, profile)
    ctx = _ctx(
        session,
        request,
        profile=profile,
        stats=stats,
        tracks=progress.track_progress(session, profile.id),
        weak=progress.weak_topic_rows(session, profile.id, limit=12),
        history=progress.history_by_day(session, profile.id, days=14),
        dims=interviewer.dimension_history(session, profile.id),
        sessions=interviewer.score_history(session, profile.id, limit=10),
        mistakes=progress.recent_mistakes(session, profile.id, limit=10),
        attempts=session.scalar(
            select(func.count(InterviewAnswer.id))
            .join(InterviewSession, InterviewSession.id == InterviewAnswer.session_id)
            .where(InterviewSession.profile_id == profile.id)
        ) or 0,
        coding_total=stats["coding_total"],
    )
    return render(request, "progress.html", ctx)


@router.get("/projects")
def projects_mode():
    return RedirectResponse("/coach/learn?track=projects", status_code=307)


@router.get("/quick")
def quick_revision(
    request: Request,
    track: str = "",
    session: Session = Depends(get_session),
):
    profile = _profile(session)
    stmt = select(CurriculumTopic).order_by(CurriculumTopic.order_index)
    if track in TRACKS:
        stmt = stmt.where(CurriculumTopic.track == track)
    topics = session.scalars(stmt).all()
    questions = session.scalars(
        select(QuestionBankItem).order_by(QuestionBankItem.topic_id, QuestionBankItem.difficulty).limit(200)
    ).all()
    by_topic: dict[int, list[QuestionBankItem]] = {}
    for question in questions:
        by_topic.setdefault(question.topic_id, []).append(question)
    ctx = _ctx(
        session,
        request,
        profile=profile,
        topics=topics,
        by_topic=by_topic,
        track=track,
    )
    return render(request, "quick.html", ctx)


@router.get("/mock-test")
def mock_test(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    ctx = _ctx(session, request, profile=profile, format=INTERVIEW_FORMATS["mock_test"])
    return render(request, "mock_test.html", ctx)


# --------------------------------------------------------------------------
# JSON API (for the job agent, scripts or a future frontend)
# --------------------------------------------------------------------------
@router.get("/api/stats")
def api_stats(session: Session = Depends(get_session)):
    profile = _profile(session)
    return JSONResponse(
        {
            "profile_id": profile.id,
            "stats": progress.dashboard_stats(session, profile),
            "tracks": progress.track_progress(session, profile.id),
            "revisions": progress.revision_counts(session, profile.id),
        }
    )


@router.get("/api/topics")
def api_topics(track: str = "", session: Session = Depends(get_session)):
    _ensure_content(session)
    stmt = select(CurriculumTopic).order_by(CurriculumTopic.order_index)
    if track in TRACKS:
        stmt = stmt.where(CurriculumTopic.track == track)
    rows = session.scalars(stmt).all()
    return JSONResponse(
        [
            {
                "slug": row.slug,
                "title": row.title,
                "track": row.track,
                "level": row.level,
                "summary": row.summary,
                "est_minutes": row.est_minutes,
            }
            for row in rows
        ]
    )


@router.get("/api/topics/{slug}")
def api_topic(slug: str, session: Session = Depends(get_session)):
    _ensure_content(session)
    topic = _topic_by_slug(session, slug)
    questions = session.scalars(
        select(QuestionBankItem).where(QuestionBankItem.topic_id == topic.id)
    ).all()
    return JSONResponse(
        {
            "slug": topic.slug,
            "title": topic.title,
            "track": topic.track,
            "level": topic.level,
            "explanation": topic.explanation,
            "key_points": topic.key_points,
            "misconceptions": topic.misconceptions,
            "expectations": topic.expectations,
            "real_world": topic.real_world,
            "questions": [
                {
                    "id": q.id,
                    "prompt": q.prompt,
                    "difficulty": q.difficulty,
                    "simple_answer": q.simple_answer,
                    "interview_answer": q.interview_answer,
                    "advanced_answer": q.advanced_answer,
                    "followups": q.followups,
                }
                for q in questions
            ],
        }
    )


@router.get("/api/due")
def api_due(limit: int = 20, session: Session = Depends(get_session)):
    profile = _profile(session)
    rows = progress.due_revisions(session, profile.id, limit=min(limit, 100))
    return JSONResponse(
        [
            {
                "id": row["item"].id,
                "type": row["item"].item_type,
                "label": row["label"],
                "due_at": row["item"].due_at.isoformat(),
                "overdue_days": row["overdue_days"],
            }
            for row in rows
        ]
    )


@router.post("/api/answer")
async def api_answer(request: Request, session: Session = Depends(get_session)):
    payload = await request.json()
    question_id = payload.get("question_id")
    if not question_id:
        raise HTTPException(400, "question_id is required")
    question = session.get(QuestionBankItem, int(question_id))
    if question is None:
        raise HTTPException(404, "Question not found")
    evaluation = evaluate_answer(question, str(payload.get("answer", "")))
    return JSONResponse(evaluation.as_dict())


@router.post("/api/sync")
def api_sync(session: Session = Depends(get_session)):
    profile = _profile(session)
    result = sync_plans(session, profile)
    session.commit()
    return JSONResponse(result)


@router.get("/api/health")
def api_health(session: Session = Depends(get_session)):
    return JSONResponse(
        {
            "status": "ok",
            "topics": session.scalar(select(func.count(CurriculumTopic.id))) or 0,
            "questions": session.scalar(select(func.count(QuestionBankItem.id))) or 0,
            "exercises": session.scalar(select(func.count(CodingExercise.id))) or 0,
            "companies": session.scalar(select(func.count(CompanyResearch.id))) or 0,
            "plans": session.scalar(select(func.count(JobPreparationPlan.id))) or 0,
            "content_modules": {
                "topics": len(TOPICS),
                "questions": len(QUESTIONS),
                "exercises": len(EXERCISES),
            },
        }
    )


# --------------------------------------------------------------------------
# Labs: practical DSA and aptitude
# --------------------------------------------------------------------------
@router.get("/labs")
def labs_home(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    counts = {
        track: session.scalar(
            select(func.count(CurriculumTopic.id)).where(CurriculumTopic.track == track)
        )
        or 0
        for track in ("dsa", "aptitude")
    }
    aptitude_questions = session.scalar(
        select(func.count(QuestionBankItem.id)).where(QuestionBankItem.kind == "aptitude")
    ) or 0
    scenario_questions = session.scalar(
        select(func.count(QuestionBankItem.id)).where(QuestionBankItem.kind == "scenario_lab")
    ) or 0
    exercises = session.scalar(select(func.count(CodingExercise.id))) or 0
    ctx = _ctx(
        session,
        request,
        profile=profile,
        counts=counts,
        aptitude_questions=aptitude_questions,
        scenario_questions=scenario_questions,
        exercises=exercises,
    )
    return render(request, "labs.html", ctx)


def _aptitude_set(session: Session, limit: int = 10, kind: str = "aptitude") -> list[QuestionBankItem]:
    return session.scalars(
        select(QuestionBankItem)
        .where(QuestionBankItem.kind == kind)
        .order_by(QuestionBankItem.id)
        .limit(limit)
    ).all()


@router.get("/labs/aptitude")
def aptitude_quiz(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    questions = _aptitude_set(session, kind="aptitude")
    ctx = _ctx(
        session,
        request,
        profile=profile,
        questions=questions,
        results=None,
        score=None,
        ids=",".join(str(q.id) for q in questions),
        kind="aptitude",
        quiz_title="Aptitude test",
    )
    return render(request, "aptitude_quiz.html", ctx)


@router.post("/labs/aptitude")
async def aptitude_submit(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    form = await request.form()
    ids = [int(part) for part in str(form.get("ids", "")).split(",") if part.strip().isdigit()]
    questions = [
        q for q in (session.get(QuestionBankItem, qid) for qid in ids) if q is not None
    ]
    results = []
    correct = 0
    for question in questions:
        chosen = form.get(f"q_{question.id}")
        chosen_index = int(chosen) if str(chosen or "").isdigit() else None
        options = question.options or []
        is_correct = chosen_index is not None and chosen_index == question.correct_index
        correct += int(is_correct)
        results.append(
            {
                "question": question,
                "chosen": options[chosen_index] if chosen_index is not None and chosen_index < len(options) else "Not answered",
                "correct": options[question.correct_index] if question.correct_index is not None and question.correct_index < len(options) else "",
                "is_correct": is_correct,
            }
        )
    score = round(100 * correct / len(questions), 1) if questions else 0.0
    ctx = _ctx(
        session,
        request,
        profile=profile,
        questions=questions,
        results=results,
        score=score,
        ids=",".join(str(q.id) for q in questions),
        kind="aptitude",
        quiz_title="Aptitude test",
    )
    return render(request, "aptitude_quiz.html", ctx)


@router.get("/labs/verbal")
def verbal_quiz(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    questions = _aptitude_set(session, kind="verbal")
    ctx = _ctx(
        session,
        request,
        profile=profile,
        questions=questions,
        results=None,
        score=None,
        ids=",".join(str(q.id) for q in questions),
        kind="verbal",
        quiz_title="Verbal ability test",
    )
    return render(request, "aptitude_quiz.html", ctx)


@router.post("/labs/verbal")
async def verbal_submit(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    form = await request.form()
    ids = [int(part) for part in str(form.get("ids", "")).split(",") if part.strip().isdigit()]
    questions = [q for q in (session.get(QuestionBankItem, qid) for qid in ids) if q is not None]
    results = []
    correct = 0
    for question in questions:
        chosen = form.get(f"q_{question.id}")
        chosen_index = int(chosen) if str(chosen or "").isdigit() else None
        options = question.options or []
        is_correct = chosen_index is not None and chosen_index == question.correct_index
        correct += int(is_correct)
        results.append(
            {
                "question": question,
                "chosen": options[chosen_index] if chosen_index is not None and chosen_index < len(options) else "Not answered",
                "correct": options[question.correct_index] if question.correct_index is not None and question.correct_index < len(options) else "",
                "is_correct": is_correct,
            }
        )
    score = round(100 * correct / len(questions), 1) if questions else 0.0
    ctx = _ctx(
        session,
        request,
        profile=profile,
        questions=questions,
        results=results,
        score=score,
        ids=",".join(str(q.id) for q in questions),
        kind="verbal",
        quiz_title="Verbal ability test",
    )
    return render(request, "aptitude_quiz.html", ctx)


@router.get("/gaps")
def gaps_page(request: Request, session: Session = Depends(get_session)):
    from app.coach.gaps import skill_gap_report
    from app.domain.profile import load_profile

    profile = _profile(session)
    candidate = load_profile(get_settings())
    report = skill_gap_report(session, candidate)
    ctx = _ctx(session, request, profile=profile, report=report)
    return render(request, "gaps.html", ctx)


@router.get("/coverage")
def coverage_page(request: Request, session: Session = Depends(get_session)):
    from app.coach.coverage import coverage_report

    profile = _profile(session)
    report = coverage_report(TOPICS)
    ctx = _ctx(session, request, profile=profile, report=report)
    return render(request, "coverage.html", ctx)


@router.get("/labs/reasoning")
def reasoning_quiz(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    questions = _aptitude_set(session, kind="logical_reasoning")
    ctx = _ctx(
        session,
        request,
        profile=profile,
        questions=questions,
        results=None,
        score=None,
        ids=",".join(str(q.id) for q in questions),
        kind="logical_reasoning",
        quiz_title="Logical reasoning test",
    )
    return render(request, "aptitude_quiz.html", ctx)


@router.post("/labs/reasoning")
async def reasoning_submit(request: Request, session: Session = Depends(get_session)):
    profile = _profile(session)
    form = await request.form()
    ids = [int(part) for part in str(form.get("ids", "")).split(",") if part.strip().isdigit()]
    questions = [q for q in (session.get(QuestionBankItem, qid) for qid in ids) if q is not None]
    results = []
    correct = 0
    for question in questions:
        chosen = form.get(f"q_{question.id}")
        chosen_index = int(chosen) if str(chosen or "").isdigit() else None
        options = question.options or []
        is_correct = chosen_index is not None and chosen_index == question.correct_index
        correct += int(is_correct)
        results.append(
            {
                "question": question,
                "chosen": options[chosen_index] if chosen_index is not None and chosen_index < len(options) else "Not answered",
                "correct": options[question.correct_index] if question.correct_index is not None and question.correct_index < len(options) else "",
                "is_correct": is_correct,
            }
        )
    score = round(100 * correct / len(questions), 1) if questions else 0.0
    ctx = _ctx(
        session,
        request,
        profile=profile,
        questions=questions,
        results=results,
        score=score,
        ids=",".join(str(q.id) for q in questions),
        kind="logical_reasoning",
        quiz_title="Logical reasoning test",
    )
    return render(request, "aptitude_quiz.html", ctx)


# --------------------------------------------------------------------------
# Mentor: one concept at a time, evidence before progress
# --------------------------------------------------------------------------
def _mentor_context(
    session: Session,
    request: Request,
    profile,
    topic,
    *,
    review=None,
    code: str = "",
    answer: str = "",
):
    from app.coach import mentor, workspace

    lesson_session = mentor.start_or_resume(session, profile, topic)
    exercise = mentor.pick_exercise(session, topic)
    related = session.scalars(
        select(QuestionBankItem)
        .where(QuestionBankItem.topic_id == topic.id)
        .order_by(QuestionBankItem.id)
        .limit(12)
    ).all()
    blueprint = mentor.blueprint_for(topic, exercise, questions=list(related))
    files = workspace.write_lesson(topic, blueprint, exercise)
    summary = mentor.progress_summary(lesson_session)
    return _ctx(
        session,
        request,
        profile=profile,
        topic=topic,
        lesson_session=lesson_session,
        exercise=exercise,
        blueprint=blueprint,
        files=sorted(files),
        summary=summary,
        review=review,
        code=code,
        answer=answer,
    )


@router.get("/mentor")
def mentor_home(request: Request, q: str = "", session: Session = Depends(get_session)):
    from app.coach import mentor, mentor_routing

    profile = _profile(session)
    open_session = mentor.latest_open(session, profile.id)
    resume_topic = (
        session.get(CurriculumTopic, open_session.topic_id)
        if open_session and open_session.topic_id
        else None
    )
    intent, subject, results = "", "", []
    if q.strip():
        intent, subject = mentor_routing.parse(q)
        results = mentor_routing.find_topics(session, subject)
    ctx = _ctx(
        session,
        request,
        profile=profile,
        open_session=open_session,
        resume_topic=resume_topic,
        q=q,
        intent=intent,
        subject=subject,
        results=results,
    )
    return render(request, "mentor.html", ctx)


@router.get("/mentor/{slug}")
def mentor_lesson(slug: str, request: Request, session: Session = Depends(get_session)):
    from app.coach import mentor

    profile = _profile(session)
    topic = mentor.topic_by_slug(session, slug)
    if topic is None:
        raise HTTPException(404, "Concept not found")
    ctx = _mentor_context(session, request, profile, topic)
    return render(request, "mentor_lesson.html", ctx)


@router.post("/mentor/{slug}")
def mentor_action(
    slug: str,
    request: Request,
    action: str = Form(""),
    code: str = Form(""),
    answer: str = Form(""),
    session: Session = Depends(get_session),
):
    from app.coach import mentor

    profile = _profile(session)
    topic = mentor.topic_by_slug(session, slug)
    if topic is None:
        raise HTTPException(404, "Concept not found")

    if action == "reset":
        lesson_session = mentor.start_or_resume(session, profile, topic)
        lesson_session.meta = {"stage": "task1", "passed": {}, "history": []}
        lesson_session.ended_at = None
        session.commit()
        return _redirect(f"/coach/mentor/{slug}", "Lesson reset to the first task.")

    review = None
    lesson_session = mentor.start_or_resume(session, profile, topic)
    if action == "code":
        exercise = mentor.pick_exercise(session, topic)
        review = mentor.review_code(lesson_session, exercise, code)
    elif action == "explain":
        llm = OllamaClient(get_settings())
        review = mentor.review_explanation(
            lesson_session, topic, answer, llm=llm if llm.available else None
        )
    else:
        return _redirect(f"/coach/mentor/{slug}", "Choose a task first.", error=True)

    session.commit()
    ctx = _mentor_context(
        session, request, profile, topic, review=review, code=code, answer=answer
    )
    return render(request, "mentor_lesson.html", ctx)


@router.get("/mentor/{slug}/file/{name:path}")
def mentor_file(slug: str, name: str, session: Session = Depends(get_session)):
    from fastapi.responses import FileResponse

    from app.coach import workspace

    path = workspace.read_file(slug, name)
    if path is None:
        raise HTTPException(404, "File not found")
    return FileResponse(path, filename=path.name)
