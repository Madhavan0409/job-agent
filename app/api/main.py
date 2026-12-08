"""FastAPI application factory."""

from __future__ import annotations

import logging
import secrets
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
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
    async def access_guard(request: Request, call_next):
        """Refuse non-loopback clients unless explicitly allowed and authenticated.

        This dashboard can approve applications and read personal documents,
        so it must not be reachable from the network by default. Remote
        access requires ALLOW_REMOTE_UI=1 *and* REMOTE_UI_TOKEN; without a
        configured token it fails closed instead of exposing everything on
        the LAN.
        """
        import os

        client = request.client.host if request.client else ""
        if not client or client in LOCAL_HOSTS:
            return await call_next(request)

        if os.environ.get("ALLOW_REMOTE_UI", "0") != "1":
            return JSONResponse({"detail": "This dashboard is local-only."}, status_code=403)

        expected = os.environ.get("REMOTE_UI_TOKEN", "").strip()
        if not expected:
            return JSONResponse(
                {
                    "detail": (
                        "Remote access needs REMOTE_UI_TOKEN set on the server. "
                        "Refusing to expose the dashboard without one."
                    )
                },
                status_code=403,
            )

        supplied = request.query_params.get("token") or request.cookies.get("job_agent_remote") or ""
        authorization = request.headers.get("authorization", "")
        if authorization.lower().startswith("bearer "):
            supplied = authorization[7:].strip()
        if not supplied or not secrets.compare_digest(supplied, expected):
            return JSONResponse({"detail": "Invalid or missing access token."}, status_code=403)

        response = await call_next(request)
        if request.query_params.get("token"):
            response.set_cookie(
                "job_agent_remote",
                expected,
                httponly=True,
                samesite="lax",
                max_age=60 * 60 * 24 * 30,
            )
        return response

    @app.get("/manifest.webmanifest", include_in_schema=False)
    def manifest():
        return FileResponse(
            STATIC_DIR / "manifest.webmanifest", media_type="application/manifest+json"
        )

    @app.get("/sw.js", include_in_schema=False)
    def service_worker():
        return FileResponse(STATIC_DIR / "sw.js", media_type="application/javascript")

    app.include_router(router)
    app.include_router(coach_router)
    return app


app = create_app()
