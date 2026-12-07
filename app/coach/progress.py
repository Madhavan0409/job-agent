"""Progress, spaced repetition, weak-topic detection and daily goals."""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone
from typing import Any, Iterable

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.coach.models import (
    CodingSubmission,
    CurriculumTopic,
    InterviewAnswer,
    InterviewSession,
    KnowledgeScore,
    LearningProgress,
    LearningProfile,
    LearningSession,
    QuestionBankItem,
    RevisionItem,
    WeakTopic,
    utcnow,
)

PASS_SCORE = 60.0
WEAK_SCORE = 55.0
RESOLVE_SCORE = 70.0


# --------------------------------------------------------------------------
# Activity and streak
# --------------------------------------------------------------------------
def _today() -> date:
    return datetime.now(timezone.utc).date()


def record_activity(
    session: Session,
    profile: LearningProfile,
    *,
    minutes: float = 0.0,
    topics_learned: int = 0,
    questions_answered: int = 0,
    score: float | None = None,
    coding_passed: int = 0,
    revisions_done: int = 0,
    meta: dict[str, Any] | None = None,
) -> LearningProgress:
    today = _today()
    row = session.scalar(
        select(LearningProgress).where(
            LearningProgress.profile_id == profile.id,
            LearningProgress.activity_date == today,
        )
    )
    if row is None:
        goal = float((profile.schedule or {}).get("total_minutes", 180))
        row = LearningProgress(
            profile_id=profile.id, activity_date=today, goal_minutes=goal, meta={}
        )
        session.add(row)
        session.flush()

    row.minutes = round(row.minutes + max(0.0, minutes), 2)
    row.topics_learned += max(0, topics_learned)
    row.questions_answered += max(0, questions_answered)
    row.coding_passed += max(0, coding_passed)
    row.revisions_done += max(0, revisions_done)
    if score is not None:
        n = row.questions_answered
        row.avg_score = round(((row.avg_score * max(0, n - 1)) + score) / max(1, n), 2)
    if meta:
        merged = dict(row.meta or {})
        merged.update(meta)
        row.meta = merged

    # Streak: consecutive calendar days with any recorded minutes.
    if profile.last_active_on != today:
        if profile.last_active_on == today - timedelta(days=1):
            profile.streak_days += 1
        else:
            profile.streak_days = 1
        profile.last_active_on = today
    return row


def start_session(
    session: Session, profile: LearningProfile, mode: str, topic_id: int | None = None
) -> LearningSession:
    row = LearningSession(profile_id=profile.id, mode=mode, topic_id=topic_id)
    session.add(row)
    session.flush()
    return row


def finish_session(
    session: Session,
    row: LearningSession,
    *,
    questions_asked: int = 0,
    questions_answered: int = 0,
    score: float | None = None,
    notes: str = "",
) -> LearningSession:
    row.ended_at = utcnow()
    row.questions_asked = questions_asked
    row.questions_answered = questions_answered
    row.score = score
    row.notes = notes[:2000]
    delta = row.ended_at - row.started_at
    row.duration_minutes = round(max(delta.total_seconds() / 60, 0.0), 2)
    return row


# --------------------------------------------------------------------------
# Knowledge scores and weak topics
# --------------------------------------------------------------------------
def update_topic_result(
    session: Session,
    profile_id: int,
    topic_id: int,
    score: float,
    *,
    mistake: str = "",
    source: str = "",
) -> KnowledgeScore:
    score = max(0.0, min(100.0, float(score)))
    row = session.scalar(
        select(KnowledgeScore).where(
            KnowledgeScore.profile_id == profile_id, KnowledgeScore.topic_id == topic_id
        )
    )
    now = utcnow()
    if row is None:
        row = KnowledgeScore(
            profile_id=profile_id,
            topic_id=topic_id,
            score=round(score, 2),
            confidence=0.2,
            attempts=1,
            correct_streak=1 if score >= PASS_SCORE else 0,
            last_attempt_at=now,
        )
        session.add(row)
        session.flush()
    else:
        # Exponential moving average keeps history while reacting to recent work.
        row.score = round(0.65 * row.score + 0.35 * score, 2)
        row.attempts += 1
        row.correct_streak = row.correct_streak + 1 if score >= PASS_SCORE else 0
        row.confidence = round(min(1.0, 0.2 + row.attempts * 0.12), 2)
        row.last_attempt_at = now

    if row.score < WEAK_SCORE:
        _mark_weak(session, profile_id, topic_id, row.score, mistake=mistake, source=source)
    elif row.score >= RESOLVE_SCORE and row.correct_streak >= 2:
        weak = session.scalar(
            select(WeakTopic).where(
                WeakTopic.profile_id == profile_id, WeakTopic.topic_id == topic_id
            )
        )
        if weak and weak.status != "resolved":
            weak.status = "resolved"
            weak.severity = 0.0
            weak.reason = "Two consecutive passing attempts at or above 70."
    return row


def _mark_weak(
    session: Session,
    profile_id: int,
    topic_id: int,
    score: float,
    *,
    mistake: str = "",
    source: str = "",
) -> WeakTopic:
    row = session.scalar(
        select(WeakTopic).where(WeakTopic.profile_id == profile_id, WeakTopic.topic_id == topic_id)
    )
    severity = round((WEAK_SCORE - score) / WEAK_SCORE, 3)
    now = utcnow()
    if row is None:
        row = WeakTopic(
            profile_id=profile_id,
            topic_id=topic_id,
            severity=severity,
            reason=f"Score {score:.0f}% is below the {WEAK_SCORE:.0f}% threshold.",
            evidence=[source] if source else [],
            recurring_mistakes=[mistake] if mistake else [],
            status="open",
            last_seen_at=now,
        )
        session.add(row)
    else:
        row.severity = max(row.severity, severity)
        row.status = "open" if row.status == "resolved" else row.status
        row.last_seen_at = now
        if source and source not in row.evidence:
            row.evidence = [*row.evidence, source][-20:]
        if mistake and mistake not in row.recurring_mistakes:
            row.recurring_mistakes = [*row.recurring_mistakes, mistake][-20:]
    session.flush()
    return row


def weak_topic_rows(session: Session, profile_id: int, limit: int = 10) -> list[dict[str, Any]]:
    rows = session.execute(
        select(WeakTopic, CurriculumTopic, KnowledgeScore)
        .join(CurriculumTopic, CurriculumTopic.id == WeakTopic.topic_id)
        .outerjoin(
            KnowledgeScore,
            (KnowledgeScore.topic_id == WeakTopic.topic_id)
            & (KnowledgeScore.profile_id == WeakTopic.profile_id),
        )
        .where(WeakTopic.profile_id == profile_id, WeakTopic.status != "resolved")
        .order_by(WeakTopic.severity.desc(), WeakTopic.last_seen_at.desc())
        .limit(limit)
    ).all()
    return [
        {
            "topic": topic,
            "severity": weak.severity,
            "reason": weak.reason,
            "status": weak.status,
            "mistakes": weak.recurring_mistakes,
            "score": score.score if score else 0.0,
            "attempts": score.attempts if score else 0,
        }
        for weak, topic, score in rows
    ]


# --------------------------------------------------------------------------
# Spaced repetition (SM-2 variant)
# --------------------------------------------------------------------------
def schedule_revision(
    session: Session,
    profile_id: int,
    item_type: str,
    item_id: int,
    *,
    due_at: datetime | None = None,
    note: str = "",
) -> RevisionItem:
    row = session.scalar(
        select(RevisionItem).where(
            RevisionItem.profile_id == profile_id,
            RevisionItem.item_type == item_type,
            RevisionItem.item_id == item_id,
        )
    )
    if row is None:
        row = RevisionItem(
            profile_id=profile_id,
            item_type=item_type,
            item_id=item_id,
            due_at=due_at or utcnow(),
            interval_days=1.0,
            ease=2.5,
            repetitions=0,
            status="due",
            note=note[:500],
        )
        session.add(row)
    else:
        if due_at and due_at < row.due_at:
            row.due_at = due_at
        if note:
            row.note = note[:500]
        row.status = "due" if row.due_at <= utcnow() else "scheduled"
    session.flush()
    return row


def grade_revision(session: Session, row: RevisionItem, quality: int) -> RevisionItem:
    """SM-2 style update. quality: 0 (again) to 5 (perfect)."""
    quality = max(0, min(5, int(quality)))
    now = utcnow()
    row.last_reviewed_at = now
    row.last_result = "again" if quality < 3 else "good"

    if quality < 3:
        row.repetitions = 0
        row.lapses += 1
        row.interval_days = 1.0
        row.ease = max(1.3, row.ease - 0.2)
        row.status = "due"
        row.due_at = now + timedelta(days=1)
    else:
        row.repetitions += 1
        if row.repetitions == 1:
            row.interval_days = 1.0
        elif row.repetitions == 2:
            row.interval_days = 3.0
        else:
            row.interval_days = round(row.interval_days * row.ease, 1)
        row.interval_days = min(row.interval_days, 120.0)
        row.ease = max(
            1.3,
            min(2.8, row.ease + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))),
        )
        row.status = "scheduled"
        row.due_at = now + timedelta(days=row.interval_days)
    session.flush()
    return row


def due_revisions(session: Session, profile_id: int, limit: int = 20) -> list[dict[str, Any]]:
    rows = session.execute(
        select(RevisionItem, CurriculumTopic, QuestionBankItem)
        .outerjoin(
            CurriculumTopic,
            (RevisionItem.item_type == "topic") & (CurriculumTopic.id == RevisionItem.item_id),
        )
        .outerjoin(
            QuestionBankItem,
            (RevisionItem.item_type == "question") & (QuestionBankItem.id == RevisionItem.item_id),
        )
        .where(
            RevisionItem.profile_id == profile_id,
            RevisionItem.status != "done",
            RevisionItem.due_at <= utcnow(),
        )
        .order_by(RevisionItem.due_at.asc())
        .limit(limit)
    ).all()
    result = []
    for item, topic, question in rows:
        result.append(
            {
                "item": item,
                "label": topic.title if topic else (question.prompt[:90] if question else f"Item {item.item_id}"),
                "kind": item.item_type,
                "topic": topic,
                "question": question,
                "overdue_days": max(0, (utcnow() - item.due_at).days),
            }
        )
    return result


def revision_counts(session: Session, profile_id: int) -> dict[str, int]:
    due = session.scalar(
        select(func.count(RevisionItem.id)).where(
            RevisionItem.profile_id == profile_id,
            RevisionItem.status != "done",
            RevisionItem.due_at <= utcnow(),
        )
    )
    scheduled = session.scalar(
        select(func.count(RevisionItem.id)).where(
            RevisionItem.profile_id == profile_id, RevisionItem.status == "scheduled"
        )
    )
    lapses = session.scalar(
        select(func.sum(RevisionItem.lapses)).where(RevisionItem.profile_id == profile_id)
    )
    return {"due": int(due or 0), "scheduled": int(scheduled or 0), "lapses": int(lapses or 0)}


# --------------------------------------------------------------------------
# Dashboard aggregates
# --------------------------------------------------------------------------
def dashboard_stats(session: Session, profile: LearningProfile) -> dict[str, Any]:
    topic_total = session.scalar(select(func.count(CurriculumTopic.id))) or 0
    scored = session.scalar(
        select(func.count(KnowledgeScore.id)).where(
            KnowledgeScore.profile_id == profile.id, KnowledgeScore.attempts > 0
        )
    ) or 0
    avg_score = session.scalar(
        select(func.avg(KnowledgeScore.score)).where(KnowledgeScore.profile_id == profile.id)
    ) or 0.0
    sessions = session.scalar(
        select(func.count(InterviewSession.id)).where(
            InterviewSession.profile_id == profile.id, InterviewSession.status == "completed"
        )
    ) or 0
    interview_avg = session.scalar(
        select(func.avg(InterviewSession.score)).where(
            InterviewSession.profile_id == profile.id, InterviewSession.status == "completed"
        )
    ) or 0.0
    coding_total = session.scalar(select(func.count(CodingSubmission.id))) or 0
    coding_passed = session.scalar(
        select(func.count(CodingSubmission.id)).where(
            CodingSubmission.profile_id == profile.id, CodingSubmission.passed.is_(True)
        )
    ) or 0
    today = session.scalar(
        select(LearningProgress).where(
            LearningProgress.profile_id == profile.id,
            LearningProgress.activity_date == _today(),
        )
    )
    week_ago = utcnow() - timedelta(days=7)
    week_minutes = session.scalar(
        select(func.sum(LearningProgress.minutes)).where(
            LearningProgress.profile_id == profile.id,
            LearningProgress.activity_date >= week_ago.date(),
        )
    ) or 0.0

    return {
        "topic_total": int(topic_total),
        "scored_topics": int(scored),
        "coverage_pct": round(100 * scored / topic_total, 1) if topic_total else 0.0,
        "avg_knowledge": round(float(avg_score), 1),
        "interviews": int(sessions),
        "interview_avg": round(float(interview_avg), 1),
        "coding_total": int(coding_total),
        "coding_passed": int(coding_passed),
        "coding_rate": round(100 * coding_passed / coding_total, 1) if coding_total else 0.0,
        "today_minutes": round(float(today.minutes), 1) if today else 0.0,
        "today_goal": float(today.goal_minutes) if today else float((profile.schedule or {}).get("total_minutes", 180)),
        "week_minutes": round(float(week_minutes), 1),
        "streak_days": profile.streak_days,
        "revisions": revision_counts(session, profile.id),
    }


def track_progress(session: Session, profile_id: int) -> list[dict[str, Any]]:
    rows = session.execute(
        select(
            CurriculumTopic.track,
            func.count(CurriculumTopic.id),
            func.avg(KnowledgeScore.score),
            func.count(KnowledgeScore.id),
        )
        .outerjoin(
            KnowledgeScore,
            (KnowledgeScore.topic_id == CurriculumTopic.id)
            & (KnowledgeScore.profile_id == profile_id),
        )
        .group_by(CurriculumTopic.track)
        .order_by(CurriculumTopic.track)
    ).all()
    out = []
    for track, total, avg, scored in rows:
        out.append(
            {
                "track": track,
                "total": int(total),
                "scored": int(scored or 0),
                "avg_score": round(float(avg or 0.0), 1),
                "coverage_pct": round(100 * (scored or 0) / total, 1) if total else 0.0,
            }
        )
    return out


def recent_mistakes(session: Session, profile_id: int, limit: int = 10) -> list[dict[str, Any]]:
    rows = session.execute(
        select(InterviewAnswer, InterviewSession)
        .join(InterviewSession, InterviewSession.id == InterviewAnswer.session_id)
        .where(InterviewSession.profile_id == profile_id, InterviewAnswer.score < PASS_SCORE)
        .order_by(InterviewAnswer.created_at.desc())
        .limit(limit)
    ).all()
    out = []
    for answer, interview in rows:
        out.append(
            {
                "prompt": answer.prompt,
                "score": answer.score,
                "missing": answer.missing_points,
                "incorrect": answer.incorrect_points,
                "corrections": answer.corrections,
                "format": interview.format,
                "when": answer.created_at,
            }
        )
    return out


def history_by_day(session: Session, profile_id: int, days: int = 14) -> list[dict[str, Any]]:
    since = _today() - timedelta(days=days - 1)
    rows = {
        row.activity_date: row
        for row in session.scalars(
            select(LearningProgress).where(
                LearningProgress.profile_id == profile_id,
                LearningProgress.activity_date >= since,
            )
        ).all()
    }
    out = []
    for offset in range(days):
        day = since + timedelta(days=offset)
        row = rows.get(day)
        goal = float(row.goal_minutes) if row else 180.0
        minutes = float(row.minutes) if row else 0.0
        out.append(
            {
                "date": day,
                "minutes": round(minutes, 1),
                "goal": goal,
                "pct": round(min(100, 100 * minutes / goal), 1) if goal else 0.0,
            }
        )
    return out


# --------------------------------------------------------------------------
# Small text helpers used by mistake tracking
# --------------------------------------------------------------------------
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def shortcut_mistakes(text: str, limit: int = 5) -> list[str]:
    """Extract short, actionable phrases from feedback for weak-topic storage."""
    parts: Iterable[str] = _SENTENCE_SPLIT.split(text or "")
    out = []
    for part in parts:
        cleaned = part.strip()
        if 15 <= len(cleaned) <= 240:
            out.append(cleaned)
        if len(out) >= limit:
            break
    return out
