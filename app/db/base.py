"""Database engine, session factory and idempotent schema migrations."""

from __future__ import annotations

import logging
from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.config import get_settings
from app.db.models import Base

log = logging.getLogger(__name__)

_settings = get_settings()

connect_args = {"check_same_thread": False} if _settings.db_url.startswith("sqlite") else {}
_engine_kwargs: dict = {
    "connect_args": connect_args,
    "pool_pre_ping": True,
    "future": True,
}
if _settings.db_url.startswith("sqlite"):
    # A local SQLite app runs several background workers (daily pipeline,
    # search runs, dashboard requests). A fixed pool of 15 eventually runs
    # out and every later request times out; SQLite connections are cheap,
    # so open one per session instead.
    _engine_kwargs["poolclass"] = NullPool
engine = create_engine(_settings.db_url, **_engine_kwargs)

if _settings.db_url.startswith("sqlite"):

    @event.listens_for(engine, "connect")
    def _sqlite_pragmas(dbapi_connection, _record):  # pragma: no cover - driver hook
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA busy_timeout=30000")
        cursor.close()


SessionLocal = sessionmaker(bind=engine, expire_on_commit=False, future=True)


@contextmanager
def session_scope() -> Iterator[Session]:
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_session() -> Iterator[Session]:
    """FastAPI dependency."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


MIGRATIONS: list[tuple[int, str, str]] = [
    (1, "baseline_schema", "Initial schema: candidate profile, jobs, scores, applications, logs."),
    (2, "recruitment_intelligence", "Verification levels, structured requirements, eligibility verdicts, companies and search runs."),
    (3, "authorised_integrations", "Authorised accounts and reviewed recruitment messages (tables created by create_all)."),
]

# Additive columns for databases created before migration 2. CREATE TABLE
# already handles fresh databases, so this only touches existing tables.
COLUMN_MIGRATIONS: dict[str, dict[str, str]] = {
    "discovered_jobs": {
        "verification_level": "VARCHAR(30) NOT NULL DEFAULT 'unverified'",
        "company_domain": "VARCHAR(200) NOT NULL DEFAULT ''",
        "official_url": "TEXT NOT NULL DEFAULT ''",
        "work_mode": "VARCHAR(20) NOT NULL DEFAULT 'unknown'",
        "employment_kind": "VARCHAR(30) NOT NULL DEFAULT ''",
        "requirements": "JSON NOT NULL DEFAULT '{}'",
        "eligibility_verdict": "VARCHAR(40) NOT NULL DEFAULT 'POTENTIALLY ELIGIBLE — VERIFY'",
        "eligibility_reasons": "JSON NOT NULL DEFAULT '[]'",
        "search_query": "VARCHAR(300) NOT NULL DEFAULT ''",
        "saved_by_user": "BOOLEAN NOT NULL DEFAULT 0",
        "dismissed_by_user": "BOOLEAN NOT NULL DEFAULT 0",
        "last_updated_at": "DATETIME",
    },
    "job_match_scores": {
        "verdict": "VARCHAR(40) NOT NULL DEFAULT 'POTENTIALLY ELIGIBLE — VERIFY'",
        "eligibility_reasons": "JSON NOT NULL DEFAULT '[]'",
        "requirements": "JSON NOT NULL DEFAULT '{}'",
    },
    "curriculum_topics": {
        "meta": "JSON NOT NULL DEFAULT '{}'",
    },
    "question_bank": {
        "options": "JSON NOT NULL DEFAULT '[]'",
        "correct_index": "INTEGER",
    },
}


def _existing_columns(conn, table: str) -> set[str]:
    try:
        return {row[1] for row in conn.execute(text(f"PRAGMA table_info({table})"))}
    except Exception:  # noqa: BLE001 - PostgreSQL and other dialects
        rows = conn.execute(
            text(
                "SELECT column_name FROM information_schema.columns WHERE table_name = :t"
            ),
            {"t": table},
        )
        return {row[0] for row in rows}


def _apply_column_migrations(conn) -> list[str]:
    applied: list[str] = []
    for table, columns in COLUMN_MIGRATIONS.items():
        existing = _existing_columns(conn, table)
        if not existing:
            continue  # table does not exist yet; create_all handled it
        for name, ddl in columns.items():
            if name in existing:
                continue
            conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}"))
            applied.append(f"{table}.{name}")
    return applied


def init_db() -> None:
    """Create tables and record applied migration versions.

    There is one baseline migration today; later changes append entries to
    MIGRATIONS and are applied in order. Safe to call on every start.
    """
    # Import the coach models so their tables are part of Base.metadata.
    # The import is lazy: a job-agent-only deployment never needs it.
    from app.coach import models as _coach_models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    with engine.begin() as conn:
        applied_columns = _apply_column_migrations(conn)
        if applied_columns:
            log.info("Added %s column(s): %s", len(applied_columns), ", ".join(applied_columns))
        conn.execute(
            text(
                "CREATE TABLE IF NOT EXISTS schema_migrations ("
                "version INTEGER PRIMARY KEY, name TEXT NOT NULL, "
                "applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
            )
        )
        applied = {row[0] for row in conn.execute(text("SELECT version FROM schema_migrations"))}
        for version, name, description in MIGRATIONS:
            if version in applied:
                continue
            conn.execute(
                text("INSERT INTO schema_migrations (version, name) VALUES (:v, :n)"),
                {"v": version, "n": name},
            )
            log.info("Applied migration %s (%s): %s", version, name, description)


def healthcheck() -> bool:
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:  # pragma: no cover - defensive
        log.exception("Database healthcheck failed")
        return False
