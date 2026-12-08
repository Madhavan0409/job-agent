"""SQLAlchemy models for the job application agent (10 tables)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=utcnow, onupdate=utcnow, nullable=False
    )


# --------------------------------------------------------------------------
# 1. candidate_profiles
# --------------------------------------------------------------------------
class CandidateProfile(TimestampMixin, Base):
    __tablename__ = "candidate_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(200), nullable=False)
    phone: Mapped[str] = mapped_column(String(40), default="")
    location: Mapped[str] = mapped_column(String(200), default="")
    headline: Mapped[str] = mapped_column(String(200), default="")
    education: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    skills: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    projects: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)
    links: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    answers: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    raw_profile: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    scores: Mapped[list["JobMatchScore"]] = relationship(back_populates="profile")


# --------------------------------------------------------------------------
# 2. job_sources
# --------------------------------------------------------------------------
class JobSource(TimestampMixin, Base):
    __tablename__ = "job_sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    key: Mapped[str] = mapped_column(String(60), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    kind: Mapped[str] = mapped_column(String(30), nullable=False)  # api | rss | manual | import
    base_url: Mapped[str] = mapped_column(String(500), default="")
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    automation_policy: Mapped[str] = mapped_column(String(20), default="manual_only")
    notes: Mapped[str] = mapped_column(Text, default="")
    last_run_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_status: Mapped[str] = mapped_column(String(40), default="")
    last_error: Mapped[str] = mapped_column(Text, default="")
    jobs_seen: Mapped[int] = mapped_column(Integer, default=0)


# --------------------------------------------------------------------------
# 3. discovered_jobs
# --------------------------------------------------------------------------
class DiscoveredJob(TimestampMixin, Base):
    __tablename__ = "discovered_jobs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_key: Mapped[str] = mapped_column(String(60), index=True, nullable=False)
    source_job_id: Mapped[str] = mapped_column(String(200), default="")
    url: Mapped[str] = mapped_column(Text, nullable=False)
    url_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)

    company: Mapped[str] = mapped_column(String(200), default="")
    title: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, default="")
    location: Mapped[str] = mapped_column(String(300), default="")
    remote: Mapped[bool] = mapped_column(Boolean, default=False)
    salary_text: Mapped[str] = mapped_column(String(300), default="")
    employment_type: Mapped[str] = mapped_column(String(120), default="")
    experience_text: Mapped[str] = mapped_column(String(200), default="")
    education_text: Mapped[str] = mapped_column(String(300), default="")
    tags: Mapped[list[str]] = mapped_column(JSON, default=list)

    posted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    deadline: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    verification_status: Mapped[str] = mapped_column(String(30), default="unverified", index=True)
    # How strong the evidence is: official | public_api | secondary | page_checked | unverified
    verification_level: Mapped[str] = mapped_column(String(30), default="unverified", index=True)
    verification_note: Mapped[str] = mapped_column(Text, default="")
    verified_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    http_status: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Recruitment intelligence (added in migration v2).
    company_domain: Mapped[str] = mapped_column(String(200), default="")
    official_url: Mapped[str] = mapped_column(Text, default="")
    work_mode: Mapped[str] = mapped_column(String(20), default="unknown")  # remote|hybrid|on_site|unknown
    employment_kind: Mapped[str] = mapped_column(String(30), default="")  # internship|full_time|...
    requirements: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    eligibility_verdict: Mapped[str] = mapped_column(
        String(40), default="POTENTIALLY ELIGIBLE — VERIFY", index=True
    )
    eligibility_reasons: Mapped[list[str]] = mapped_column(JSON, default=list)
    search_query: Mapped[str] = mapped_column(String(300), default="")
    saved_by_user: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    dismissed_by_user: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    last_updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    raw: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    first_seen_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    scores: Mapped[list["JobMatchScore"]] = relationship(
        back_populates="job", cascade="all, delete-orphan"
    )
    application: Mapped["JobApplication | None"] = relationship(
        back_populates="job", uselist=False, cascade="all, delete-orphan"
    )
    documents: Mapped[list["ResumeVersion"]] = relationship(
        back_populates="job", cascade="all, delete-orphan"
    )


# --------------------------------------------------------------------------
# 4. job_match_scores
# --------------------------------------------------------------------------
class JobMatchScore(Base):
    __tablename__ = "job_match_scores"
    __table_args__ = (UniqueConstraint("job_id", "profile_id", "score_version", name="uq_score_version"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("discovered_jobs.id", ondelete="CASCADE"), index=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("candidate_profiles.id", ondelete="CASCADE"), index=True)

    total_score: Mapped[float] = mapped_column(Float, default=0.0)
    skills_score: Mapped[float] = mapped_column(Float, default=0.0)
    education_score: Mapped[float] = mapped_column(Float, default=0.0)
    experience_score: Mapped[float] = mapped_column(Float, default=0.0)
    projects_score: Mapped[float] = mapped_column(Float, default=0.0)
    location_score: Mapped[float] = mapped_column(Float, default=0.0)
    opportunity_score: Mapped[float] = mapped_column(Float, default=0.0)

    band: Mapped[str] = mapped_column(String(20), default="below_threshold")
    eligibility: Mapped[str] = mapped_column(String(20), default="needs_review")
    verdict: Mapped[str] = mapped_column(String(40), default="POTENTIALLY ELIGIBLE — VERIFY")
    eligibility_reasons: Mapped[list[str]] = mapped_column(JSON, default=list)
    requirements: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    matched_skills: Mapped[list[str]] = mapped_column(JSON, default=list)
    matched_projects: Mapped[list[str]] = mapped_column(JSON, default=list)
    reasons: Mapped[list[str]] = mapped_column(JSON, default=list)
    blockers: Mapped[list[str]] = mapped_column(JSON, default=list)

    llm_used: Mapped[bool] = mapped_column(Boolean, default=False)
    model: Mapped[str] = mapped_column(String(120), default="deterministic")
    score_version: Mapped[str] = mapped_column(String(20), default="v1")
    computed_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    job: Mapped[DiscoveredJob] = relationship(back_populates="scores")
    profile: Mapped[CandidateProfile] = relationship(back_populates="scores")


# --------------------------------------------------------------------------
# 5. resume_versions
# --------------------------------------------------------------------------
class ResumeVersion(Base):
    __tablename__ = "resume_versions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("discovered_jobs.id", ondelete="CASCADE"), index=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("candidate_profiles.id", ondelete="CASCADE"))

    kind: Mapped[str] = mapped_column(String(30), default="resume")  # resume|cover_letter|answers|package
    format: Mapped[str] = mapped_column(String(20), default="pdf")
    file_path: Mapped[str] = mapped_column(Text, default="")
    content_hash: Mapped[str] = mapped_column(String(64), default="")
    content_text: Mapped[str] = mapped_column(Text, default="")
    keywords: Mapped[list[str]] = mapped_column(JSON, default=list)
    truthfulness: Mapped[str] = mapped_column(String(20), default="pass")
    truthfulness_notes: Mapped[list[str]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    job: Mapped[DiscoveredJob] = relationship(back_populates="documents")


# --------------------------------------------------------------------------
# 6. job_applications
# --------------------------------------------------------------------------
class JobApplication(TimestampMixin, Base):
    __tablename__ = "job_applications"
    __table_args__ = (UniqueConstraint("job_id", "profile_id", name="uq_one_application_per_job"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("discovered_jobs.id", ondelete="CASCADE"), index=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("candidate_profiles.id", ondelete="CASCADE"))
    resume_id: Mapped[int | None] = mapped_column(ForeignKey("resume_versions.id"), nullable=True)
    cover_letter_id: Mapped[int | None] = mapped_column(ForeignKey("resume_versions.id"), nullable=True)

    workflow: Mapped[str] = mapped_column(String(20), default="manual")  # automated|assisted|manual
    status: Mapped[str] = mapped_column(String(40), default="discovered", index=True)
    status_history: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list)

    match_score: Mapped[float] = mapped_column(Float, default=0.0)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    confirmation_ref: Mapped[str] = mapped_column(String(200), default="")
    confirmation_text: Mapped[str] = mapped_column(Text, default="")
    interview_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    attempts: Mapped[int] = mapped_column(Integer, default=0)
    last_error: Mapped[str] = mapped_column(Text, default="")
    next_action: Mapped[str] = mapped_column(String(300), default="")
    paused_state: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)

    job: Mapped[DiscoveredJob] = relationship(back_populates="application")
    approvals: Mapped[list["ApplicationApproval"]] = relationship(
        back_populates="application", cascade="all, delete-orphan"
    )
    logs: Mapped[list["ApplicationLog"]] = relationship(
        back_populates="application", cascade="all, delete-orphan"
    )
    followups: Mapped[list["RecruiterFollowup"]] = relationship(
        back_populates="application", cascade="all, delete-orphan"
    )


# --------------------------------------------------------------------------
# 7. application_approvals
# --------------------------------------------------------------------------
class ApplicationApproval(Base):
    __tablename__ = "application_approvals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    application_id: Mapped[int] = mapped_column(
        ForeignKey("job_applications.id", ondelete="CASCADE"), index=True
    )
    kind: Mapped[str] = mapped_column(String(30), default="submit")
    question: Mapped[str] = mapped_column(Text, nullable=False)
    proposed_answer: Mapped[str] = mapped_column(Text, default="")
    field_name: Mapped[str] = mapped_column(String(120), default="")
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    decided_by: Mapped[str] = mapped_column(String(60), default="")
    note: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    application: Mapped[JobApplication] = relationship(back_populates="approvals")


# --------------------------------------------------------------------------
# 8. application_logs
# --------------------------------------------------------------------------
class ApplicationLog(Base):
    __tablename__ = "application_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    application_id: Mapped[int | None] = mapped_column(
        ForeignKey("job_applications.id", ondelete="CASCADE"), nullable=True, index=True
    )
    level: Mapped[str] = mapped_column(String(20), default="info")
    event: Mapped[str] = mapped_column(String(80), default="")
    message: Mapped[str] = mapped_column(Text, default="")
    meta: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)

    application: Mapped[JobApplication | None] = relationship(back_populates="logs")


# --------------------------------------------------------------------------
# 9. recruiter_followups
# --------------------------------------------------------------------------
class RecruiterFollowup(Base):
    __tablename__ = "recruiter_followups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    application_id: Mapped[int] = mapped_column(
        ForeignKey("job_applications.id", ondelete="CASCADE"), index=True
    )
    channel: Mapped[str] = mapped_column(String(30), default="email")
    direction: Mapped[str] = mapped_column(String(10), default="outbound")  # outbound|inbound
    contact: Mapped[str] = mapped_column(String(200), default="")
    subject: Mapped[str] = mapped_column(String(300), default="")
    body: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(30), default="drafted")
    sent_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    response_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    follow_up_due: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    application: Mapped[JobApplication] = relationship(back_populates="followups")


# --------------------------------------------------------------------------
# 10. agent_runs
# --------------------------------------------------------------------------
class AgentRun(Base):
    __tablename__ = "agent_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_type: Mapped[str] = mapped_column(String(40), default="daily", index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="running")
    dry_run: Mapped[bool] = mapped_column(Boolean, default=True)
    stats: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    report_path: Mapped[str] = mapped_column(Text, default="")
    error: Mapped[str] = mapped_column(Text, default="")


# --------------------------------------------------------------------------
# 11. companies (recruitment intelligence)
# --------------------------------------------------------------------------
class Company(TimestampMixin, Base):
    """Employer discovered from a real URL, plus the ATS board it uses.

    Rows are only created from evidence (a job URL, an ATS link on a careers
    page). Company domains are never guessed from a company name.
    """

    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), default="", index=True)
    domain: Mapped[str] = mapped_column(String(200), default="", index=True)
    careers_url: Mapped[str] = mapped_column(Text, default="")
    ats_type: Mapped[str] = mapped_column(String(30), default="")  # greenhouse|lever|ashby|smartrecruiters|workable
    ats_token: Mapped[str] = mapped_column(String(200), default="")
    source_url: Mapped[str] = mapped_column(Text, default="")
    discovered_from: Mapped[str] = mapped_column(String(60), default="")
    status: Mapped[str] = mapped_column(String(30), default="discovered", index=True)
    jobs_seen: Mapped[int] = mapped_column(Integer, default=0)
    last_checked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_error: Mapped[str] = mapped_column(Text, default="")
    notes: Mapped[str] = mapped_column(Text, default="")
    raw: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


# --------------------------------------------------------------------------
# 12. search_runs (recruitment intelligence)
# --------------------------------------------------------------------------
class SearchRun(Base):
    __tablename__ = "search_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    role: Mapped[str] = mapped_column(String(200), default="")
    location: Mapped[str] = mapped_column(String(200), default="")
    experience: Mapped[str] = mapped_column(String(40), default="")
    employment: Mapped[str] = mapped_column(String(120), default="")
    work_mode: Mapped[str] = mapped_column(String(20), default="all")
    salary_min: Mapped[float | None] = mapped_column(Float, nullable=True)
    freshness_days: Mapped[int] = mapped_column(Integer, default=30)
    limit_count: Mapped[int] = mapped_column(Integer, default=50)
    status: Mapped[str] = mapped_column(String(20), default="running", index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    stats: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    report_path: Mapped[str] = mapped_column(Text, default="")
    error: Mapped[str] = mapped_column(Text, default="")


# Application statuses understood by the state machine.
STATUSES = [
    "discovered",
    "verified",
    "matched",
    "prepared",
    "awaiting_approval",
    "awaiting_human_verification",
    "ready_for_manual",
    "submitted",
    "submission_confirmed",
    "rejected",
    "failed",
    "interview_scheduled",
]

ACTIVE_STATUSES = [
    "prepared",
    "awaiting_approval",
    "awaiting_human_verification",
    "ready_for_manual",
    "submitted",
]

TERMINAL_STATUSES = ["submission_confirmed", "rejected", "failed", "interview_scheduled"]

# Allowed transitions. Anything else raises in tracking.service.
TRANSITIONS: dict[str, set[str]] = {
    "discovered": {"verified", "matched", "rejected", "failed"},
    "verified": {"matched", "rejected", "failed"},
    "matched": {"prepared", "rejected", "failed", "awaiting_approval"},
    "prepared": {"awaiting_approval", "ready_for_manual", "awaiting_human_verification", "submitted", "failed"},
    "awaiting_approval": {"prepared", "ready_for_manual", "rejected", "awaiting_human_verification", "submitted", "failed"},
    "awaiting_human_verification": {"prepared", "ready_for_manual", "failed", "rejected"},
    "ready_for_manual": {"submitted", "rejected", "failed"},
    "submitted": {"submission_confirmed", "failed", "interview_scheduled"},
    "submission_confirmed": {"interview_scheduled"},
    "interview_scheduled": set(),
    "rejected": {"prepared"},
    "failed": {"prepared", "rejected"},
}


# ---------------------------------------------------------------------------
# Authorised integrations (additive; created by create_all)
# ---------------------------------------------------------------------------
class AuthorisedAccount(TimestampMixin, Base):
    """A user-authorised external account (currently Gmail only).

    The OAuth token itself is stored on disk outside Git, never in this table.
    """

    __tablename__ = "authorised_accounts"
    __table_args__ = (
        UniqueConstraint("provider", "account_email", name="uq_account_provider_email"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    provider: Mapped[str] = mapped_column(String(40), index=True, default="gmail")
    account_email: Mapped[str] = mapped_column(String(320), default="")
    scopes: Mapped[list[str]] = mapped_column(JSON, default=list)
    token_path: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(20), default="connected", index=True)
    connected_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class RecruitmentMessage(TimestampMixin, Base):
    """One reviewable recruitment email extracted from an authorised inbox."""

    __tablename__ = "recruitment_messages"
    __table_args__ = (
        UniqueConstraint("source", "external_id", name="uq_message_source_external"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source: Mapped[str] = mapped_column(String(40), default="gmail", index=True)
    external_id: Mapped[str] = mapped_column(String(200), default="")
    thread_id: Mapped[str] = mapped_column(String(200), default="")
    company: Mapped[str] = mapped_column(String(200), default="")
    job_title: Mapped[str] = mapped_column(String(200), default="")
    status: Mapped[str] = mapped_column(String(30), default="unknown", index=True)
    interview_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    subject: Mapped[str] = mapped_column(Text, default="")
    snippet: Mapped[str] = mapped_column(Text, default="")
    source_url: Mapped[str] = mapped_column(Text, default="")
    company_id: Mapped[int | None] = mapped_column(
        ForeignKey("companies.id", ondelete="SET NULL"), nullable=True
    )
    job_id: Mapped[int | None] = mapped_column(
        ForeignKey("discovered_jobs.id", ondelete="SET NULL"), nullable=True
    )
    retrieved_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    saved: Mapped[bool] = mapped_column(Boolean, default=False)
    meta: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
