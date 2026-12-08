"""Test bootstrap: isolated data directory, no network, no live submissions."""

from __future__ import annotations

import os
import socket
import tempfile

# Must be set before any app import so the engine and settings use them.
_TMP = tempfile.mkdtemp(prefix="job-agent-tests-")
os.environ["JOB_AGENT_DATA_DIR"] = _TMP
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP}/test.db".replace("\\", "/")
os.environ["AGENT_LIVE_SUBMIT"] = "0"
os.environ["APP_SECRET_KEY"] = "test-secret"
os.environ["OLLAMA_HOST"] = "http://127.0.0.1:9"  # deliberately unreachable
os.environ["OLLAMA_TIMEOUT_SECONDS"] = "2"
os.environ["SMTP_ENABLED"] = "0"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.config import get_settings  # noqa: E402
from app.db.base import SessionLocal, engine, init_db  # noqa: E402
from app.db.models import Base  # noqa: E402


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.fixture(scope="session", autouse=True)
def _schema():
    init_db()
    yield


@pytest.fixture(scope="session", autouse=True)
def _cleanup_temp_dir():
    """Remove the per-run temporary data directory when the session ends."""
    yield
    import shutil

    engine.dispose()
    shutil.rmtree(_TMP, ignore_errors=True)


@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture()
def settings():
    return get_settings()


@pytest.fixture()
def session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()


@pytest.fixture()
def client():
    from app.api.main import app

    with TestClient(app) as test_client:
        yield test_client
