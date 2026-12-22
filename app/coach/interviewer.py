"""Interview session state machine: one question at a time."""

from __future__ import annotations

import random
from datetime import timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.coach import progress
from app.coach.evaluation import DIMENSION_LABELS, evaluate_answer, summary_for_session
from app.coach.models import (
    CompanyQuestion,
    CurriculumTopic,
    InterviewAnswer,
    InterviewSession,
    INTERVIEW_FORMATS,
    LearningProfile,
    QuestionBankItem,
    utcnow,
)

SOURCE_BANK = "bank"
SOURCE_COMPANY = "company"


class InterviewError(ValueError):
    """Raised for invalid interview operations (shown to the user)."""


def _allowed_difficulties(target: str) -> list[str]:
    if target == "beginner":
        return ["beginner", "intermediate"]
    if target == "intermediate":
        return ["beginner", "intermediate", "advanced"]
    return ["intermediate", "advanced"]


def pick_questions(
    session: Session,
    format_key: str,
    *,
    company: str = "",
    count: int | None = None,
    seed: int | None = None,
) -> list[dict[str, Any]]:
    spec = INTERVIEW_FORMATS.get(format_key)
    if not spec:
        raise InterviewError(f"Unknown interview format: {format_key}")

    tracks = spec["tracks"]
    difficulties = _allowed_difficulties(spec["difficulty"])
    wanted = count or int(spec["questions"])
    rng = random.Random(seed)

    rows = session.execute(
        select(QuestionBankItem)
        .join(CurriculumTopic, CurriculumTopic.id == QuestionBankItem.topic_id)
        .where(
            CurriculumTopic.track.in_(tracks),
            QuestionBankItem.difficulty.in_(difficulties),
        )
    ).scalars().all()

    kinds = spec.get("kinds")
    if kinds:
        rows = [row for row in rows if row.kind in kinds]

    ordered = sorted(
        rows,
        key=lambda q: (difficulties.index(q.difficulty), len(q.prompt)),
    )
    if len(ordered) > wanted:
        # Keep a difficulty ramp: take from each band in proportion.
        bands: dict[str, list[QuestionBankItem]] = {d: [q for q in ordered if q.difficulty == d] for d in difficulties}
        picked: list[QuestionBankItem] = []
        while len(picked) < wanted and any(bands.values()):
            for level in difficulties:
                if bands[level] and len(picked) < wanted:
                    picked.append(bands[level].pop(rng.randrange(len(bands[level]))))
        ordered = picked

    selected = [{"source": SOURCE_BANK, "id": q.id} for q in ordered]

    if company:
        extras = session.execute(
            select(CompanyQuestion)
            .where(CompanyQuestion.company.ilike(f"%{company}%"))
            .order_by(CompanyQuestion.evidence.asc())
        ).scalars().all()
        for extra in extras[: max(1, wanted // 3)]:
            selected.insert(0, {"source": SOURCE_COMPANY, "id": extra.id})

    return selected[:wanted]


def create_interview(
    session: Session,
    profile: LearningProfile,
    format_key: str,
    *,
    mode: str = "practice",
    company: str = "",
    job_id: int | None = None,
    count: int | None = None,
    minutes: int | None = None,
    seed: int | None = None,
) -> InterviewSession:
    spec = INTERVIEW_FORMATS.get(format_key)
    if not spec:
        raise InterviewError(f"Unknown interview format: {format_key}")
    questions = pick_questions(session, format_key, company=company, count=count, seed=seed)
    if not questions:
        raise InterviewError("No questions are available for this format yet. Run the seeder first.")

    row = InterviewSession(
        profile_id=profile.id,
        format=format_key,
        mode=mode,
        company=company[:160],
        job_id=job_id,
        question_ids=questions,
        total_questions=len(questions),
        duration_limit_minutes=minutes if minutes is not None else int(spec["minutes"]),
    )
    session.add(row)
    session.flush()
    return row


def _load_question(session: Session, ref: dict[str, Any]) -> tuple[dict[str, Any], int | None, int | None]:
    if ref.get("source") == SOURCE_COMPANY:
        row = session.get(CompanyQuestion, int(ref["id"]))
        if row is None:
            raise InterviewError("This company question no longer exists.")
        payload = {
            "prompt": row.question,
            "simple_answer": row.expected_answer,
            "interview_answer": row.expected_answer,
            "advanced_answer": row.explanation or row.expected_answer,
            "interviewer_goal": "Assess the criteria listed for this question.",
            "keywords": row.evaluation_criteria or [],
            "must_mention": [],
            "avoid": row.common_mistakes or [],
            "common_wrong": row.common_mistakes or [],
            "example": row.example,
            "followups": row.followups or [],
            "kind": row.topic or "company",
            "difficulty": row.difficulty,
            "answer_structure": "definition-working-example",
            "evidence": row.evidence,
            "source_url": row.source_url,
        }
        return payload, None, row.id

    row = session.get(QuestionBankItem, int(ref["id"]))
    if row is None:
        raise InterviewError("This question no longer exists.")
    topic = session.get(CurriculumTopic, row.topic_id) if row.topic_id else None
    payload = {
        "prompt": row.prompt,
        "simple_answer": row.simple_answer,
        "interview_answer": row.interview_answer,
        "advanced_answer": row.advanced_answer,
        "interviewer_goal": row.interviewer_goal,
        "keywords": row.keywords or [],
        "must_mention": row.must_mention or [],
        "avoid": row.avoid or [],
        "common_wrong": row.common_wrong or [],
        "example": row.example,
        "followups": row.followups or [],
        "kind": row.kind,
        "difficulty": row.difficulty,
        "answer_structure": row.answer_structure,
        "topic": topic.title if topic else "",
        "track": topic.track if topic else "",
    }
    return payload, row.topic_id, None


def current_ref(interview: InterviewSession) -> dict[str, Any] | None:
    refs = interview.question_ids or []
    if interview.current_index >= len(refs):
        return None
    return refs[interview.current_index]


def current_question(session: Session, interview: InterviewSession) -> dict[str, Any] | None:
    ref = current_ref(interview)
    if not ref:
        return None
    payload, _, _ = _load_question(session, ref)
    payload["position"] = interview.current_index + 1
    payload["total"] = interview.total_questions
    payload["remaining_seconds"] = remaining_seconds(interview)
    return payload


def remaining_seconds(interview: InterviewSession) -> int | None:
    if not interview.duration_limit_minutes:
        return None
    ends = interview.started_at + timedelta(minutes=interview.duration_limit_minutes)
    return max(0, int((ends - utcnow()).total_seconds()))


def submit_answer(
    session: Session,
    interview: InterviewSession,
    answer_text: str,
    *,
    llm: Any | None = None,
) -> InterviewAnswer:
    if interview.status != "active":
        raise InterviewError("This interview is already complete.")
    if interview.duration_limit_minutes and remaining_seconds(interview) == 0:
        finalise(session, interview)
        raise InterviewError("Time is up. The session has been submitted.")

    ref = current_ref(interview)
    if not ref:
        finalise(session, interview)
        raise InterviewError("There is no question left to answer.")

    payload, topic_id, company_question_id = _load_question(session, ref)
    evaluation = evaluate_answer(payload, answer_text, llm=llm)
    score = evaluation.score

    answer = InterviewAnswer(
        session_id=interview.id,
        question_bank_id=ref["id"] if ref.get("source") == SOURCE_BANK else None,
        company_question_id=company_question_id,
        position=interview.current_index + 1,
        prompt=payload["prompt"],
        answer_text=(answer_text or "")[:20_000],
        score=score if score is not None else 0.0,
        dimension_scores=evaluation.dimensions,
        correct_points=evaluation.correct_points,
        missing_points=evaluation.missing_points,
        incorrect_points=evaluation.incorrect_points,
        corrections=evaluation.corrections,
        improved_answer=evaluation.improved_answer,
        followup=evaluation.followup,
        evaluator=evaluation.evaluator,
    )
    session.add(answer)

    if topic_id is not None and score is not None:
        mistake = (evaluation.missing_points or evaluation.incorrect_points or [""])[0]
        progress.update_topic_result(
            session,
            interview.profile_id,
            topic_id,
            score,
            mistake=str(mistake)[:300],
            source=f"interview:{interview.format}",
        )
        if score < 70:
            progress.schedule_revision(
                session,
                interview.profile_id,
                "topic",
                topic_id,
                due_at=utcnow() + timedelta(days=1),
                note="Weak interview answer",
            )
        if ref.get("source") == SOURCE_BANK:
            progress.schedule_revision(
                session,
                interview.profile_id,
                "question",
                int(ref["id"]),
                due_at=utcnow() + timedelta(days=1 if score < 70 else 4),
                note=f"Interview score {score:.0f}",
            )

    interview.current_index += 1
    transcript = list(interview.transcript or [])
    transcript.append(
        {
            "position": answer.position,
            "prompt": answer.prompt,
            "score": score,
            "evaluator": evaluation.evaluator,
            "answered_at": utcnow().isoformat(),
        }
    )
    interview.transcript = transcript

    progress.record_activity(
        session,
        session.get(LearningProfile, interview.profile_id),
        minutes=3.0,
        questions_answered=1,
        score=score,
        meta={"last_format": interview.format},
    )

    if interview.current_index >= interview.total_questions:
        finalise(session, interview)

    session.flush()
    return answer


def finalise(session: Session, interview: InterviewSession) -> InterviewSession:
    answers = session.scalars(
        select(InterviewAnswer)
        .where(InterviewAnswer.session_id == interview.id)
        .order_by(InterviewAnswer.position)
    ).all()
    # A self-check answer has no real score (score 0 is a placeholder), so it
    # must never be averaged in as if the candidate scored zero.
    scored = [answer for answer in answers if (answer.evaluator or "") != "self-check"]
    score, dims = summary_for_session(scored)
    interview.score = score if scored else None
    interview.dimension_scores = dims
    interview.status = "completed"
    interview.ended_at = utcnow()
    interview.summary = (
        build_summary(scored, dims, score)
        if scored
        else "No answers were scored: no judge model was available. Use the self-check checklist on each answer."
    )
    session.flush()
    return interview


def build_summary(answers: list[InterviewAnswer], dims: dict[str, float], score: float) -> str:
    if not answers:
        return "No answers were submitted."
    weakest_key = min(dims, key=dims.get)
    strongest_key = max(dims, key=dims.get)
    lines = [
        f"Overall score {score:.0f}/100 across {len(answers)} answers.",
        f"Strongest area: {DIMENSION_LABELS[strongest_key]} ({dims[strongest_key]:.0f}).",
        f"Priority improvement: {DIMENSION_LABELS[weakest_key]} ({dims[weakest_key]:.0f}).",
    ]
    low = [a for a in answers if a.score < 60]
    if low:
        lines.append(
            "Revisit: " + "; ".join(a.prompt[:70] for a in low[:3]) + "."
        )
    else:
        lines.append("Every answer cleared the 60-point bar. Raise difficulty or reduce preparation time.")
    return " ".join(lines)


def answer_payload(session: Session, answer: InterviewAnswer) -> dict[str, Any]:
    ref_row = None
    if answer.question_bank_id:
        ref_row = session.get(QuestionBankItem, answer.question_bank_id)
    topic = session.get(CurriculumTopic, ref_row.topic_id) if ref_row and ref_row.topic_id else None
    return {
        "answer": answer,
        "topic": topic,
        "simple_answer": ref_row.simple_answer if ref_row else answer.improved_answer,
        "interview_answer": answer.improved_answer,
        "advanced_answer": ref_row.advanced_answer if ref_row else "",
        "keywords": ref_row.keywords if ref_row else [],
        "interviewer_goal": ref_row.interviewer_goal if ref_row else "",
        "followup": answer.followup,
        "model_followups": (ref_row.followups if ref_row else []),
    }


def session_progress(interview: InterviewSession) -> int:
    if not interview.total_questions:
        return 0
    return int(100 * min(interview.current_index, interview.total_questions) / interview.total_questions)


def score_history(session: Session, profile_id: int, limit: int = 10) -> list[InterviewSession]:
    return session.scalars(
        select(InterviewSession)
        .where(
            InterviewSession.profile_id == profile_id,
            InterviewSession.status == "completed",
        )
        .order_by(InterviewSession.started_at.desc())
        .limit(limit)
    ).all()


def dimension_history(session: Session, profile_id: int, limit: int = 20) -> dict[str, float]:
    rows = session.scalars(
        select(InterviewSession)
        .where(
            InterviewSession.profile_id == profile_id,
            InterviewSession.status == "completed",
        )
        .order_by(InterviewSession.started_at.desc())
        .limit(limit)
    ).all()
    if not rows:
        return {key: 0.0 for key in DIMENSION_LABELS}
    totals = {key: 0.0 for key in DIMENSION_LABELS}
    for row in rows:
        for key in totals:
            totals[key] += float((row.dimension_scores or {}).get(key, 0.0))
    return {key: round(value / len(rows), 1) for key, value in totals.items()}
