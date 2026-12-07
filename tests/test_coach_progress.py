"""Progress, weak-topic and spaced-repetition behaviour."""

from __future__ import annotations

from datetime import timedelta

from sqlalchemy import select

from app.coach import progress
from app.coach.models import (
    CurriculumTopic,
    KnowledgeScore,
    LearningProgress,
    RevisionItem,
    WeakTopic,
    utcnow,
)
from app.coach.seed import get_or_create_profile, seed_all


def _seeded(session):
    stats = seed_all(session)
    assert stats["topics_total"] >= 83
    profile = get_or_create_profile(session)
    topic = session.scalar(select(CurriculumTopic).order_by(CurriculumTopic.order_index))
    return profile, topic


def test_seed_is_idempotent(session):
    first = seed_all(session)
    second = seed_all(session)
    assert second["topics_created"] == 0
    assert second["questions_created"] == 0
    assert second["exercises_created"] == 0
    assert second["topics_updated"] == first["topics_total"]
    assert session.scalar(select(KnowledgeScore.id)) is None


def test_activity_accumulates_and_updates_streak(session):
    profile, _ = _seeded(session)
    progress.record_activity(session, profile, minutes=30, questions_answered=1, score=80)
    progress.record_activity(session, profile, minutes=45, topics_learned=1, questions_answered=1, score=60)
    row = session.scalar(select(LearningProgress))
    assert row.minutes == 75
    assert row.questions_answered == 2
    assert row.topics_learned == 1
    assert 60 <= row.avg_score <= 80
    assert profile.streak_days == 1

    profile.last_active_on = utcnow().date() - timedelta(days=1)
    progress.record_activity(session, profile, minutes=10)
    assert profile.streak_days == 2


def test_low_score_creates_and_high_scores_resolve_weak_topic(session):
    profile, topic = _seeded(session)

    progress.update_topic_result(session, profile.id, topic.id, 40.0, mistake="Missed the mechanism.")
    weak = session.scalar(select(WeakTopic))
    assert weak is not None
    assert weak.status == "open"
    assert "Missed the mechanism." in weak.recurring_mistakes

    for _ in range(3):
        progress.update_topic_result(session, profile.id, topic.id, 95.0)

    session.refresh(weak)
    score = session.scalar(select(KnowledgeScore).where(KnowledgeScore.topic_id == topic.id))
    assert score.score >= 70
    assert score.correct_streak >= 2
    assert weak.status == "resolved"
    assert progress.weak_topic_rows(session, profile.id) == []


def test_revision_interval_grows_and_lapses_reset(session):
    profile, topic = _seeded(session)
    item = progress.schedule_revision(session, profile.id, "topic", topic.id, due_at=utcnow())
    assert item.status == "due"

    progress.grade_revision(session, item, 5)
    assert item.repetitions == 1
    assert item.interval_days == 1.0
    assert item.status == "scheduled"

    progress.grade_revision(session, item, 5)
    assert item.repetitions == 2
    assert item.interval_days == 3.0

    progress.grade_revision(session, item, 5)
    assert item.interval_days > 3.0
    grown = item.interval_days

    progress.grade_revision(session, item, 0)
    assert item.repetitions == 0
    assert item.interval_days == 1.0
    assert item.lapses == 1
    assert grown > 3.0


def test_due_revisions_returns_only_due_items(session):
    profile, topic = _seeded(session)
    progress.schedule_revision(session, profile.id, "topic", topic.id, due_at=utcnow() - timedelta(days=2))
    due = progress.due_revisions(session, profile.id)
    assert len(due) == 1
    assert due[0]["topic"].id == topic.id
    assert due[0]["overdue_days"] >= 1

    item = session.scalar(select(RevisionItem))
    progress.grade_revision(session, item, 5)
    assert progress.due_revisions(session, profile.id) == []


def test_dashboard_stats_has_expected_shape(session):
    profile, topic = _seeded(session)
    progress.record_activity(session, profile, minutes=20)
    progress.update_topic_result(session, profile.id, topic.id, 72.0)
    stats = progress.dashboard_stats(session, profile)
    for key in (
        "topic_total",
        "scored_topics",
        "coverage_pct",
        "avg_knowledge",
        "interviews",
        "coding_rate",
        "today_minutes",
        "week_minutes",
        "streak_days",
        "revisions",
    ):
        assert key in stats
    assert stats["scored_topics"] == 1
    assert stats["coverage_pct"] > 0
    assert set(stats["revisions"]) == {"due", "scheduled", "lapses"}


def test_track_progress_covers_every_track(session):
    profile, topic = _seeded(session)
    progress.update_topic_result(session, profile.id, topic.id, 80.0)
    rows = progress.track_progress(session, profile.id)
    tracks = {row["track"] for row in rows}
    assert {"python", "sql", "generative_ai", "backend", "projects"} <= tracks
    assert any(row["scored"] == 1 for row in rows)
