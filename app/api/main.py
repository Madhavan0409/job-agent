"""FastAPI application factory."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.coach.routes import router as coach_router
from app.config import get_settings
from app.db.base import init_db, session_scope
from app.discovery.service import sync_sources

log = logging.getLogger(__name__)

STATIC_DIR = Path(__file__).parent / "static"
COACH_STATIC_DIR = Path(__file__).parent.parent / "coach" / "static"
LOCAL_HOSTS = {"127.0.0.1", "::1", "localhost", "testclient"}


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    settings.ensure_dirs()
    init_db()
    with session_scope() as session:
        sync_sources(session, settings)
    log.info("Job agent ready on http://%s:%s", settings.host, settings.port)
    yield


def create_app() -> FastAPI:
    app = FastAPI(title="Job Application Agent", version="1.0.0", lifespan=lifespan, docs_url=None, redoc_url=None)
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
    app.mount("/coach-static", StaticFiles(directory=str(COACH_STATIC_DIR)), name="coach-static")

    @app.middleware("http")
    async def local_only(request: Request, call_next):
        """Refuse non-loopback clients unless explicitly allowed.

        This dashboard can approve applications and read personal documents,
        so it must not be reachable from the network by default.
        """
        import os

        if os.environ.get("ALLOW_REMOTE_UI", "0") != "1":
            client = request.client.host if request.client else ""
            if client and client not in LOCAL_HOSTS:
                return JSONResponse({"detail": "This dashboard is local-only."}, status_code=403)
        return await call_next(request)

    app.include_router(router)
    app.include_router(coach_router)
    return app


app = create_app()
