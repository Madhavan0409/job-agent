"""Database models for the AI Interview Coach.

The coach is a second agent, but it deliberately shares the job agent's
SQLite database. That makes the integration honest and cheap: a
``discovered_jobs`` row *is* the job the coach prepares for, and an
``interview_scheduled`` application *is* the interview on the dashboard.

All tables are additive. Nothing here modifies or deletes an existing
job-agent table.
"""

from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)


# --------------------------------------------------------------------------
# 1. learning_profiles
# --------------------------------------------------------------------------
class LearningProfile(TimestampMixin, Base):
    __tablename__ = "learning_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    candidate_key: Mapped[str] = mapped_column(String(80), unique=True, default="default", nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), default="")
    target_role: Mapped[str] = mapped_column(String(160), default="Data Science / Generative AI fresher")
    current_level: Mapped[str] = mapped_column(String(20), default="beginner")
    weekly_hours: Mapped[float] = mapped_column(Float, default=21.0)
    # Daily plan blocks, see app/coach/schedule.py.
    schedule: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    preferences: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    streak_days: Mapped[int] = mapped_column(Integer, default=0)
    last_active_on: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    sessions: Mapped[list["LearningSession"]] = relationship(back_populates="profile")
    scores: Mapped[list["KnowledgeScore"]] = relationship(back_populates="profile")


# --------------------------------------------------------------------------
# 2. curriculum_topics
# --------------------------------------------------------------------------
class CurriculumTopic(TimestampMixin, Base):
    __tablename__ = "curriculum_topics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    track: Mapped[str] = mapped_column(String(40), index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    level: Mapped[str] = mapped_column(String(20), default="beginner", index=True)
    summary: Mapped[str] = mapped_column(Text, default="")
    explanation: Mapped[str] = mapped_column(Text, default="")
    key_points: Mapped[list[str]] = mapped_column(JSON, default=list)
    misconceptions: Mapped[list[str]] = mapped_column(JSON, default=list)
    expectations: Mapped[list[str]] = mapped_column(JSON, default=list)
    real_world: Mapped[list[str]] = mapped_column(JSON, default=list)
    prerequisites: Mapped[list[str]] = mapped_column(JSON, default=list)
    meta: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    est_minutes: Mapped[int] = mapped_column(Integer, default=25)
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    is_core: Mapped[bool] = mapped_column(Boolean, default=True)

    questions: Mapped[list["QuestionBankItem"]] = relationship(
        back_populates="topic", cascade="all, delete-orphan"
    )


# --------------------------------------------------------------------------
# 3. learning_sessions
# --------------------------------------------------------------------------
class LearningSession(Base):
    __tablename__ = "learning_sessions"
    __table_args__ = (Index("ix_learning_sessions_profile_started", "profile_id", "started_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("learning_profiles.id", ondelete="CASCADE"), index=True)
    mode: Mapped[str] = mapped_column(String(30), default="learn", index=True)
    topic_id: Mapped[int | None] = mapped_column(
        ForeignKey("curriculum_topics.id", ondelete="SET NULL"), nullable=True
    )
    started_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    duration_minutes: Mapped[float] = mapped_column(Float, default=0.0)
    questions_asked: Mapped[int] = mapped_column(Integer, default=0)
    questions_answered: Mapped[int] = mapped_column(Integer, default=0)
    score: Mapped[float | None] = mapped_column(Float, nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    meta: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)

    profile: Mapped[LearningProfile] = relationship(back_populates="sessions")


# --------------------------------------------------------------------------
# 4. question_bank
# --------------------------------------------------------------------------
class QuestionBankItem(TimestampMixin, Base):
    __tablename__ = "question_bank"
    __table_args__ = (Index("ix_question_bank_topic_kind", "topic_id", "kind"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    topic_id: Mapped[int | None] = mapped_column(
        ForeignKey("curriculum_topics.id", ondelete="SET NULL"), nullable=True, index=True
    )
    slug: Mapped[str] = mapped_column(String(160), unique=True, nullable=False, index=True)
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    kind: Mapped[str] = mapped_column(String(30), default="concept", index=True)
    difficulty: Mapped[str] = mapped_column(String(20), default="beginner", index=True)
    simple_answer: Mapped[str] = mapped_column(Text, default="")
    interview_answer: Mapped[str] = mapped_column(Text, default="")
    advanced_answer: Mapped[str] = mapped_column(Text, default="")
    interviewer_goal: Mapped[str] = mapped_column(Text, default="")
    keywords: Mapped[list[str]] = mapped_column(JSON, default=list)
    must_mention: Mapped[list[str]] = mapped_column(JSON, default=list)
    avoid: Mapped[list[str]] = mapped_column(JSON, default=list)
    common_wrong: Mapped[list[str]] = mapped_column(JSON, default=list)
    example: Mapped[str] = mapped_column(Text, default="")
    followups: Mapped[list[str]] = mapped_column(JSON, default=list)
    answer_structure: Mapped[str] = mapped_column(String(40), default="definition-working-example")
    source: Mapped[str] = mapped_column(String(80), default="authored")
    options: Mapped[list[str]] = mapped_column(JSON, default=list)
    correct_index: Mapped[int | None] = mapped_column(Integer, nullable=True)

    topic: Mapped[CurriculumTopic | None] = relationship(back_populates="questions")


# --------------------------------------------------------------------------
# 5. company_question_bank
# --------------------------------------------------------------------------
class CompanyQuestion(TimestampMixin, Base):
    __tablename__ = "company_question_bank"
    __table_args__ = (Index("ix_company_question_company", "company", "evidence"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_research_id: Mapped[int | None] = mapped_column(
        ForeignKey("company_research.id", ondelete="CASCADE"), nullable=True, index=True
    )
    company: Mapped[str] = mapped_column(String(160), nullable=False)
    question: Mapped[str] = mapped_column(Text, nullable=False)
    evidence: Mapped[str] = mapped_column(String(20), default="PREDICTED", index=True)
    source_url: Mapped[str] = mapped_column(Text, default="")
    source_kind: Mapped[str] = mapped_column(String(40), default="")
    difficulty: Mapped[str] = mapped_column(String(20), default="intermediate")
    topic: Mapped[str] = mapped_column(String(120), default="")
    expected_answer: Mapped[str] = mapped_column(Text, default="")
    explanation: Mapped[str] = mapped_column(Text, default="")
    example: Mapped[str] = mapped_column(Text, default="")
    followups: Mapped[list[str]] = mapped_column(JSON, default=list)
    common_mistakes: Mapped[list[str]] = mapped_column(JSON, default=list)
    evaluation_criteria: Mapped[list[str]] = mapped_column(JSON, default=list)
    retrieved_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    research: Mapped["CompanyResearch | None"] = relationship(back_populates="questions")


# --------------------------------------------------------------------------
# 6. interview_sessions
# --------------------------------------------------------------------------
class InterviewSession(Base):
    __tablename__ = "interview_sessions"
    __table_args__ = (Index("ix_interview_sessions_profile_started", "profile_id", "started_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("learning_profiles.id", ondelete="CASCADE"), index=True)
    format: Mapped[str] = mapped_column(String(40), default="technical_screen", index=True)
    mode: Mapped[str] = mapped_column(String(20), default="practice")
    company: Mapped[str] = mapped_column(String(160), default="")
    job_id: Mapped[int | None] = mapped_column(
        ForeignKey("discovered_jobs.id", ondelete="SET NULL"), nullable=True, index=True
    )
    status: Mapped[str] = mapped_column(String(20), default="active", index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    question_ids: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    current_index: Mapped[int] = mapped_column(Integer, default=0)
    total_questions: Mapped[int] = mapped_column(Integer, default=0)
    duration_limit_minutes: Mapped[int] = mapped_column(Integer, default=0)
    score: Mapped[float | None] = mapped_column(Float, nullable=True)
    dimension_scores: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    summary: Mapped[str] = mapped_column(Text, default="")
    transcript: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)

    answers: Mapped[list["InterviewAnswer"]] = relationship(
        back_populates="session", cascade="all, delete-orphan", order_by="InterviewAnswer.position"
    )


# --------------------------------------------------------------------------
# 7. interview_answers
# --------------------------------------------------------------------------
class InterviewAnswer(Base):
    __tablename__ = "interview_answers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    session_id: Mapped[int] = mapped_column(
        ForeignKey("interview_sessions.id", ondelete="CASCADE"), index=True
    )
    question_bank_id: Mapped[int | None] = mapped_column(
        ForeignKey("question_bank.id", ondelete="SET NULL"), nullable=True
    )
    company_question_id: Mapped[int | None] = mapped_column(
        ForeignKey("company_question_bank.id", ondelete="SET NULL"), nullable=True
    )
    position: Mapped[int] = mapped_column(Integer, default=0)
    prompt: Mapped[str] = mapped_column(Text, default="")
    answer_text: Mapped[str] = mapped_column(Text, default="")
    score: Mapped[float] = mapped_column(Float, default=0.0)
    dimension_scores: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    correct_points: Mapped[list[str]] = mapped_column(JSON, default=list)
    missing_points: Mapped[list[str]] = mapped_column(JSON, default=list)
    incorrect_points: Mapped[list[str]] = mapped_column(JSON, default=list)
    corrections: Mapped[list[str]] = mapped_column(JSON, default=list)
    improved_answer: Mapped[str] = mapped_column(Text, default="")
    followup: Mapped[str] = mapped_column(Text, default="")
    evaluator: Mapped[str] = mapped_column(String(40), default="rubric")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)

    session: Mapped[InterviewSession] = relationship(back_populates="answers")


# --------------------------------------------------------------------------
# 8. coding_exercises
# --------------------------------------------------------------------------
class CodingExercise(TimestampMixin, Base):
    __tablename__ = "coding_exercises"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(140), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    track: Mapped[str] = mapped_column(String(40), default="python", index=True)
    difficulty: Mapped[str] = mapped_column(String(20), default="beginner", index=True)
    prompt: Mapped[str] = mapped_column(Text, default="")
    starter_code: Mapped[str] = mapped_column(Text, default="")
    entrypoint: Mapped[str] = mapped_column(String(80), default="solve")
    harness: Mapped[str] = mapped_column(String(20), default="python")  # python|sql|static
    setup_sql: Mapped[str] = mapped_column(Text, default="")
    cases: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    solution_code: Mapped[str] = mapped_column(Text, default="")
    explanation: Mapped[str] = mapped_column(Text, default="")
    complexity: Mapped[str] = mapped_column(Text, default="")
    interview_narrative: Mapped[str] = mapped_column(Text, default="")
    tags: Mapped[list[str]] = mapped_column(JSON, default=list)
    est_minutes: Mapped[int] = mapped_column(Integer, default=20)


# --------------------------------------------------------------------------
# 9. coding_submissions
# --------------------------------------------------------------------------
class CodingSubmission(Base):
    __tablename__ = "coding_submissions"
    __table_args__ = (Index("ix_coding_submissions_profile_created", "profile_id", "created_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    exercise_id: Mapped[int] = mapped_column(
        ForeignKey("coding_exercises.id", ondelete="CASCADE"), index=True
    )
    profile_id: Mapped[int] = mapped_column(ForeignKey("learning_profiles.id", ondelete="CASCADE"), index=True)
    code: Mapped[str] = mapped_column(Text, default="")
    passed: Mapped[bool] = mapped_column(Boolean, default=False)
    tests_passed: Mapped[int] = mapped_column(Integer, default=0)
    tests_total: Mapped[int] = mapped_column(Integer, default=0)
    output: Mapped[str] = mapped_column(Text, default="")
    error: Mapped[str] = mapped_column(Text, default="")
    duration_ms: Mapped[int] = mapped_column(Integer, default=0)
    score: Mapped[float] = mapped_column(Float, default=0.0)
    feedback: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)

    exercise: Mapped["CodingExercise"] = relationship()


# --------------------------------------------------------------------------
# 10. revision_schedule
# --------------------------------------------------------------------------
class RevisionItem(TimestampMixin, Base):
    __tablename__ = "revision_schedule"
    __table_args__ = (
        UniqueConstraint("profile_id", "item_type", "item_id", name="uq_revision_item"),
        Index("ix_revision_due", "profile_id", "status", "due_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("learning_profiles.id", ondelete="CASCADE"), index=True)
    item_type: Mapped[str] = mapped_column(String(20), default="topic", index=True)  # topic|question|exercise|mistake
    item_id: Mapped[int] = mapped_column(Integer, nullable=False)
    due_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
    interval_days: Mapped[float] = mapped_column(Float, default=1.0)
    ease: Mapped[float] = mapped_column(Float, default=2.5)
    repetitions: Mapped[int] = mapped_column(Integer, default=0)
    lapses: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(20), default="due", index=True)
    last_reviewed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_result: Mapped[str] = mapped_column(String(20), default="")
    note: Mapped[str] = mapped_column(Text, default="")


# --------------------------------------------------------------------------
# 11. knowledge_scores
# --------------------------------------------------------------------------
class KnowledgeScore(TimestampMixin, Base):
    __tablename__ = "knowledge_scores"
    __table_args__ = (UniqueConstraint("profile_id", "topic_id", name="uq_knowledge_score"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("learning_profiles.id", ondelete="CASCADE"), index=True)
    topic_id: Mapped[int] = mapped_column(
        ForeignKey("curriculum_topics.id", ondelete="CASCADE"), index=True
    )
    score: Mapped[float] = mapped_column(Float, default=0.0)
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    correct_streak: Mapped[int] = mapped_column(Integer, default=0)
    last_attempt_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    profile: Mapped[LearningProfile] = relationship(back_populates="scores")


# --------------------------------------------------------------------------
# 12. weak_topics
# --------------------------------------------------------------------------
class WeakTopic(TimestampMixin, Base):
    __tablename__ = "weak_topics"
    __table_args__ = (UniqueConstraint("profile_id", "topic_id", name="uq_weak_topic"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("learning_profiles.id", ondelete="CASCADE"), index=True)
    topic_id: Mapped[int] = mapped_column(
        ForeignKey("curriculum_topics.id", ondelete="CASCADE"), index=True
    )
    severity: Mapped[float] = mapped_column(Float, default=0.5)
    reason: Mapped[str] = mapped_column(Text, default="")
    evidence: Mapped[list[str]] = mapped_column(JSON, default=list)
    recurring_mistakes: Mapped[list[str]] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(20), default="open", index=True)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)


# --------------------------------------------------------------------------
# 13. company_research
# --------------------------------------------------------------------------
class CompanyResearch(TimestampMixin, Base):
    __tablename__ = "company_research"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company: Mapped[str] = mapped_column(String(160), nullable=False)
    slug: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    website: Mapped[str] = mapped_column(Text, default="")
    careers_url: Mapped[str] = mapped_column(Text, default="")
    domain: Mapped[str] = mapped_column(String(160), default="")
    summary: Mapped[str] = mapped_column(Text, default="")
    products: Mapped[list[str]] = mapped_column(JSON, default=list)
    tech_stack: Mapped[list[str]] = mapped_column(JSON, default=list)
    interview_rounds: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    sources: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    notes: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(20), default="unresearched", index=True)
    evidence_note: Mapped[str] = mapped_column(Text, default="")
    fetched_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    questions: Mapped[list[CompanyQuestion]] = relationship(
        back_populates="research", cascade="all, delete-orphan"
    )


# --------------------------------------------------------------------------
# 14. job_preparation_plans
# --------------------------------------------------------------------------
class JobPreparationPlan(TimestampMixin, Base):
    __tablename__ = "job_preparation_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_id: Mapped[int] = mapped_column(
        ForeignKey("discovered_jobs.id", ondelete="CASCADE"), unique=True, index=True
    )
    company: Mapped[str] = mapped_column(String(200), default="")
    title: Mapped[str] = mapped_column(String(300), default="")
    jd_text: Mapped[str] = mapped_column(Text, default="")
    required_skills: Mapped[list[str]] = mapped_column(JSON, default=list)
    matched_skills: Mapped[list[str]] = mapped_column(JSON, default=list)
    missing_skills: Mapped[list[str]] = mapped_column(JSON, default=list)
    roadmap: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    priority_topics: Mapped[list[str]] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(30), default="preparing", index=True)
    interview_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    progress_pct: Mapped[float] = mapped_column(Float, default=0.0)
    notes: Mapped[str] = mapped_column(Text, default="")


# --------------------------------------------------------------------------
# 15. learning_progress
# --------------------------------------------------------------------------
class LearningProgress(Base):
    __tablename__ = "learning_progress"
    __table_args__ = (UniqueConstraint("profile_id", "activity_date", name="uq_progress_day"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("learning_profiles.id", ondelete="CASCADE"), index=True)
    activity_date: Mapped[date] = mapped_column(Date, default=date.today, index=True)
    minutes: Mapped[float] = mapped_column(Float, default=0.0)
    goal_minutes: Mapped[float] = mapped_column(Float, default=180.0)
    topics_learned: Mapped[int] = mapped_column(Integer, default=0)
    questions_answered: Mapped[int] = mapped_column(Integer, default=0)
    avg_score: Mapped[float] = mapped_column(Float, default=0.0)
    coding_passed: Mapped[int] = mapped_column(Integer, default=0)
    revisions_done: Mapped[int] = mapped_column(Integer, default=0)
    meta: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=utcnow, onupdate=utcnow, nullable=False
    )


# --------------------------------------------------------------------------
# 16. role_prep_plans
# --------------------------------------------------------------------------
class RolePrepPlan(TimestampMixin, Base):
    """One dynamic company+role preparation pack.

    Concepts point at authored curriculum topics. Questions generated for
    the pack live in ``company_question_bank`` and are always PREDICTED
    unless the user supplied a report (REPORTED) or a company page proved a
    statement (VERIFIED).
    """

    __tablename__ = "role_prep_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    company_research_id: Mapped[int] = mapped_column(
        ForeignKey("company_research.id", ondelete="CASCADE"), index=True
    )
    company: Mapped[str] = mapped_column(String(160), default="")
    role: Mapped[str] = mapped_column(String(160), default="")
    jd_text: Mapped[str] = mapped_column(Text, default="")
    skills: Mapped[list[str]] = mapped_column(JSON, default=list)
    concepts: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    gaps: Mapped[list[str]] = mapped_column(JSON, default=list)
    notes: Mapped[list[str]] = mapped_column(JSON, default=list)
    created_questions: Mapped[int] = mapped_column(Integer, default=0)
    reported_questions: Mapped[int] = mapped_column(Integer, default=0)
    verified_rounds: Mapped[int] = mapped_column(Integer, default=0)


# --------------------------------------------------------------------------
# Convenience indexes / constants
# --------------------------------------------------------------------------
EVIDENCE_LEVELS = ("VERIFIED", "REPORTED", "PREDICTED")

TRACKS: dict[str, str] = {
    "python": "Python",
    "sql": "SQL",
    "data_science": "Data Science",
    "machine_learning": "Machine Learning",
    "generative_ai": "Generative AI",
    "backend": "Python Backend",
    "projects": "Project Interviews",
    "java": "Java",
    "javascript": "JavaScript / TypeScript",
    "go": "Go",
    "systems": "C++ / C# / Rust",
    "cs_fundamentals": "CS Fundamentals",
    "frontend": "Frontend",
    "mobile": "Mobile",
    "deep_learning": "Deep Learning",
    "nlp": "NLP",
    "computer_vision": "Computer Vision",
    "ai_agents": "AI Agents",
    "data_engineering": "Data Engineering",
    "cloud_devops": "Cloud & DevOps",
    "security": "Security",
    "system_design": "System Design",
    "testing": "Testing & Quality",
    "behavioural": "Behavioural & HR",
    "blockchain": "Blockchain",
    "game_dev": "Game Development",
    "embedded": "Embedded Systems",
    "dsa": "DSA",
    "advanced_dsa": "Advanced DSA",
    "math_stats": "Mathematics & Statistics",
    "multimodal": "Multimodal AI",
    "reinforcement_learning": "Reinforcement Learning",
    "mlops": "MLOps & LLMOps",
    "speech_audio": "Speech & Audio",
    "professional_skills": "Professional Skills",
    "aptitude": "Aptitude",
    "logical_reasoning": "Logical Reasoning",
    "verbal": "Verbal Ability",
}

INTERVIEW_FORMATS: dict[str, dict[str, Any]] = {
    "technical_screen": {
        "label": "Technical screening round",
        "tracks": ["python", "sql", "generative_ai", "backend"],
        "difficulty": "beginner",
        "questions": 6,
        "minutes": 20,
    },
    "basic_technical": {
        "label": "Basic technical interview",
        "tracks": ["python", "sql", "data_science"],
        "difficulty": "beginner",
        "questions": 6,
        "minutes": 25,
    },
    "intermediate_technical": {
        "label": "Intermediate technical interview",
        "tracks": ["python", "sql", "machine_learning", "generative_ai"],
        "difficulty": "intermediate",
        "questions": 7,
        "minutes": 35,
    },
    "advanced_technical": {
        "label": "Advanced technical interview",
        "tracks": ["python", "machine_learning", "generative_ai", "backend"],
        "difficulty": "advanced",
        "questions": 7,
        "minutes": 45,
    },
    "coding": {
        "label": "Coding interview",
        "tracks": ["python"],
        "difficulty": "intermediate",
        "questions": 5,
        "minutes": 40,
    },
    "sql": {
        "label": "SQL interview",
        "tracks": ["sql"],
        "difficulty": "intermediate",
        "questions": 6,
        "minutes": 30,
    },
    "machine_learning": {
        "label": "Machine learning interview",
        "tracks": ["machine_learning", "data_science"],
        "difficulty": "intermediate",
        "questions": 6,
        "minutes": 30,
    },
    "generative_ai": {
        "label": "Generative AI interview",
        "tracks": ["generative_ai"],
        "difficulty": "intermediate",
        "questions": 6,
        "minutes": 30,
    },
    "project": {
        "label": "Project-based interview",
        "tracks": ["projects", "generative_ai", "data_science"],
        "difficulty": "intermediate",
        "questions": 6,
        "minutes": 35,
    },
    "system_design": {
        "label": "System design interview",
        "tracks": ["backend", "generative_ai"],
        "difficulty": "advanced",
        "questions": 5,
        "minutes": 40,
    },
    "hr": {
        "label": "HR and communication round",
        "tracks": ["projects"],
        "difficulty": "beginner",
        "questions": 6,
        "minutes": 25,
    },
    "mock_test": {
        "label": "Timed mock test",
        "tracks": ["python", "sql", "data_science", "machine_learning", "generative_ai", "backend"],
        "difficulty": "intermediate",
        "questions": 15,
        "minutes": 30,
    },
    "applied_scenario": {
        "label": "Applied scenario interview",
        "tracks": [
            "python", "sql", "data_science", "machine_learning", "generative_ai",
            "backend", "projects", "java", "javascript", "go", "systems",
            "cs_fundamentals", "frontend", "mobile", "deep_learning", "nlp",
            "computer_vision", "ai_agents", "data_engineering", "cloud_devops",
            "security", "system_design", "testing", "behavioural",
        ],
        "difficulty": "intermediate",
        "questions": 5,
        "minutes": 40,
        "kinds": ["scenario_lab"],
    },
    "dsa_mock": {
        "label": "Mock DSA interview",
        "tracks": ["dsa", "advanced_dsa", "cs_fundamentals"],
        "difficulty": "intermediate",
        "questions": 3,
        "minutes": 45,
    },
}
