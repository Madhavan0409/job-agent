"""Command line interface: python -m app.cli <command>."""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from dataclasses import replace
from pathlib import Path

from app.config import load_settings
from app.db.base import init_db, session_scope
from app.demo import ensure_harness_job, reset_demo, seed_fixture_jobs

log = logging.getLogger("app.cli")


def setup_logging(settings, verbose: bool = False) -> None:
    level = logging.DEBUG if verbose else getattr(logging, settings.log_level, logging.INFO)
    fmt = "%(asctime)s %(levelname)-7s %(name)s · %(message)s"
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]
    try:
        settings.logs_dir.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(settings.logs_dir / "agent.log", encoding="utf-8"))
    except OSError:
        pass
    logging.basicConfig(level=level, format=fmt, handlers=handlers, force=True)
    for noisy in ("httpx", "httpcore", "urllib3", "asyncio"):
        logging.getLogger(noisy).setLevel(logging.WARNING)


def _print(value) -> None:
    if isinstance(value, (dict, list)):
        print(json.dumps(value, indent=2, default=str))
    else:
        print(value)


# --------------------------------------------------------------------------
# Commands
# --------------------------------------------------------------------------
def cmd_init_db(args) -> int:
    init_db()
    print("Database ready:", load_settings().db_path)
    return 0


def cmd_discover(args) -> int:
    from app.discovery.service import run_discovery

    settings = load_settings()
    with session_scope() as session:
        stats = run_discovery(session, settings)
    _print(stats)
    return 0


def cmd_score(args) -> int:
    from app.domain.matching import run_matching
    from app.domain.profile import load_profile, sync_profile_to_db

    settings = load_settings()
    with session_scope() as session:
        profile = load_profile(settings)
        row = sync_profile_to_db(session, profile, settings)
        stats = run_matching(session, row, profile, settings, use_llm=args.llm, limit=args.limit)
    _print(stats)
    return 0


def cmd_verify(args) -> int:
    from app.discovery.service import deep_verify
    from app.db.models import DiscoveredJob
    from sqlalchemy import select

    settings = load_settings()
    with session_scope() as session:
        jobs = session.scalars(
            select(DiscoveredJob).where(DiscoveredJob.is_active.is_(True)).limit(args.limit)
        ).all()
        results = []
        for job in jobs:
            deep_verify(session, job, settings=settings)
            results.append({"id": job.id, "title": job.title[:50], "status": job.verification_status, "note": job.verification_note})
    _print(results)
    return 0


def cmd_run_daily(args) -> int:
    from app.pipeline import RunOptions, run_daily

    settings = load_settings()
    live = bool(args.live and settings.live_submit_effective())
    if args.live and not live:
        print("Live submission is not authorised (AGENT_LIVE_SUBMIT/live_submit config). Running in dry-run mode.")

    options = RunOptions(
        discover=not args.no_discover,
        use_llm=args.llm,
        dry_run=not live,
        prepare=not args.no_prepare,
        render_pdf=not args.no_pdf,
        target=args.target,
        max_prepare=args.max_prepare,
        verify_top=args.verify_top,
    )
    with session_scope() as session:
        stats = run_daily(session, settings, options)
    _print({k: v for k, v in stats.items() if k != "application_ids"})
    print(f"\nReport: {stats.get('report_path')}")
    return 0


def cmd_serve(args) -> int:
    import uvicorn

    settings = load_settings()
    print(f"Dashboard: http://{args.host}:{args.port}/  (Ctrl+C to stop)")
    uvicorn.run("app.api.main:app", host=args.host, port=args.port, log_level="warning", access_log=False)
    return 0


def cmd_seed_demo(args) -> int:
    from app.domain.matching import run_matching
    from app.domain.profile import load_profile, sync_profile_to_db

    settings = load_settings()
    with session_scope() as session:
        created = seed_fixture_jobs(session, settings)
        harness = ensure_harness_job(session, settings)
        profile = load_profile(settings)
        row = sync_profile_to_db(session, profile, settings)
        run_matching(session, row, profile, settings)
        print(f"Seeded {created} demo listing(s); harness job #{harness.id}.")
    return 0


def cmd_reset_demo(args) -> int:
    with session_scope() as session:
        result = reset_demo(session)
    _print(result)
    return 0


def cmd_import(args) -> int:
    from app.db.models import DiscoveredJob
    from app.discovery.service import upsert_job
    from app.discovery.url_import import import_from_url
    from app.domain.matching import run_matching
    from app.domain.profile import load_profile, sync_profile_to_db

    settings = load_settings()
    result = import_from_url(args.url, settings)
    print(result.message)
    if not result.ok or not result.job:
        return 1
    with session_scope() as session:
        job, created = upsert_job(session, result.job, verification_status=result.verification, note=result.message)
        profile = load_profile(settings)
        row = sync_profile_to_db(session, profile, settings)
        run_matching(session, row, profile, settings, only_job_ids=[job.id])
        print(f"Job #{job.id} {'created' if created else 'updated'}: {job.title} at {job.company}")
        print(f"Open: http://{settings.host}:{settings.port}/jobs/{job.id}")
    return 0


def cmd_search(args) -> int:
    from app.db.base import session_scope
    from app.recruitment.query import parse_search_request
    from app.recruitment.service import SearchOptions, run_search

    settings = load_settings()
    employment = [p for p in (args.employment or "").split(",") if p] or None
    req = parse_search_request(
        args.query or "",
        settings.preferences,
        role=args.role or None,
        location=args.location or None,
        experience=args.experience or None,
        employment=employment,
        work_mode=args.work_mode or None,
        salary_min=args.salary_min,
        freshness_days=args.freshness,
        limit=args.limit,
    )
    options = SearchOptions(
        verify_top=args.verify_top,
        probe_careers=not args.no_careers,
        include_feeds=not args.offline,
        include_boards=not args.offline,
        include_web=not args.offline and not args.no_web,
        prepare=not args.no_prepare,
        prepare_limit=args.prepare_limit,
        dry_run=True,
    )
    with session_scope() as session:
        result = run_search(
            session,
            req,
            settings,
            options,
            adapters=[] if args.offline else None,
        )
        shortlist = result.pop("shortlist")
        payload = {
            "run_id": result["run_id"],
            "dry_run": result["dry_run"],
            "report_path": result["report_path"],
            "stats": result["stats"],
            "groups": {
                group: [record.as_dict() for record in records]
                for group, records in shortlist.grouped.items()
            },
            "notes": shortlist.notes,
        }

    if args.json:
        _print(payload)
    else:
        print(shortlist.markdown())
        print(f"\nReport written to {result['report_path']}")
    return 0


def cmd_status(args) -> int:
    from app.db.models import AgentRun, JobApplication
    from sqlalchemy import select
    from app.tracking.service import dashboard_stats

    settings = load_settings()
    with session_scope() as session:
        stats = dashboard_stats(session, settings.daily_target)
        last_run = session.scalar(select(AgentRun).order_by(AgentRun.started_at.desc()).limit(1))
        statuses = stats.pop("by_status")
        apps = session.scalars(select(JobApplication).order_by(JobApplication.updated_at.desc()).limit(5)).all()
    _print(
        {
            "stats": stats,
            "statuses": statuses,
            "last_run": {
                "id": last_run.id,
                "status": last_run.status,
                "started_at": last_run.started_at,
                "stats": last_run.stats,
            } if last_run else None,
            "recent_applications": [
                {"id": a.id, "title": a.job.title[:50], "status": a.status, "score": a.match_score} for a in apps
            ],
        }
    )
    return 0


def cmd_report(args) -> int:
    settings = load_settings()
    reports = sorted((settings.documents_dir / "reports").glob("daily-*.md")) if (settings.documents_dir / "reports").exists() else []
    if not reports:
        print("No reports yet. Run `python -m app.cli run-daily`.")
        return 1
    latest = reports[-1]
    print(latest.read_text(encoding="utf-8"))
    return 0


def cmd_links(args) -> int:
    from app.discovery.manual_links import search_links

    for link in search_links(load_settings()):
        print(f"{link['site']:22} {link['query']:28} {link['url']}")
    return 0


def cmd_demo(args) -> int:
    """End-to-end demonstration against the local ATS harness."""
    from app.db.models import DiscoveredJob, JobMatchScore, JobApplication
    from app.domain.matching import run_matching
    from app.domain.profile import load_profile, sync_profile_to_db
    from app.pipeline import RunOptions, run_daily
    from app.server import ServerThread
    from sqlalchemy import select

    settings = replace(load_settings(), port=args.port) if args.port else load_settings()
    init_db()
    server = ServerThread(settings.host, settings.port)
    if not server.start():
        print("Server failed to start")
        return 1
    print(f"Dashboard: {server.base_url}/")

    try:
        with session_scope() as session:
            seed_fixture_jobs(session, settings)
            harness = ensure_harness_job(session, settings)
            profile = load_profile(settings)
            row = sync_profile_to_db(session, profile, settings)
            run_matching(session, row, profile, settings)
            harness_id = harness.id
            score = session.scalar(
                select(JobMatchScore).where(JobMatchScore.job_id == harness_id).order_by(JobMatchScore.computed_at.desc()).limit(1)
            )
            print(f"Harness job #{harness_id} scored {score.total_score if score else 'n/a'} ({score.band if score else '-'})")

        print("Running pipeline against the local harness (dry_run=False, localhost only)…")
        with session_scope() as session:
            stats = run_daily(
                session,
                settings,
                RunOptions(
                    discover=False,
                    dry_run=False,
                    render_pdf=not args.no_pdf,
                    job_ids=[harness_id],
                    max_prepare=1,
                    verify_top=0,
                    target=1,
                ),
            )
        _print({k: v for k, v in stats.items() if k != "application_ids"})

        with session_scope() as session:
            app = session.scalar(select(JobApplication).where(JobApplication.job_id == harness_id))
            if app:
                print(
                    f"\nHarness application: status={app.status} workflow={app.workflow} "
                    f"attempts={app.attempts} ref={app.confirmation_ref or '-'}"
                )
                for entry in app.status_history:
                    print(f"  - {entry['status']}: {entry.get('note', '')}")
            print(f"\nOpen the dashboard: {server.base_url}/")
    finally:
        if args.serve:
            print("Serving until Ctrl+C…")
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                pass
        server.stop()
    return 0


# --------------------------------------------------------------------------
# Parser
# --------------------------------------------------------------------------
def cmd_sources(args) -> int:
    import os

    from app.discovery.base import HttpClient
    from app.discovery.feeds import build_adapters

    settings = load_settings()
    rows = []
    for key, cfg in (settings.sources.get("sources") or {}).items():
        if not isinstance(cfg, dict):
            continue
        row = {
            "source": key,
            "enabled": bool(cfg.get("enabled")),
            "kind": cfg.get("kind", ""),
            "endpoint": cfg.get("endpoint") or (f"{len(cfg.get('feeds') or [])} feed(s)" if cfg.get("feeds") else ""),
        }
        if key == "adzuna" and not os.environ.get("ADZUNA_APP_ID"):
            row["fix"] = (
                "Free key: https://developer.adzuna.com/ then set ADZUNA_APP_ID and "
                "ADZUNA_APP_KEY in .env"
            )
        if key == "jooble" and not os.environ.get("JOOBLE_API_KEY"):
            row["fix"] = (
                "Free key: https://jooble.org/api/about then set JOOBLE_API_KEY in .env"
            )
        if key == "remotive":
            row["fix"] = "robots.txt blocks /api/*; use remotive_rss (the RSS feed is allowed)"
        rows.append(row)

    probe = []
    if args.probe:
        http = HttpClient(settings)
        for adapter in build_adapters(settings, http):
            try:
                jobs = adapter.fetch()
                probe.append(
                    {
                        "source": adapter.key,
                        "ok": True,
                        "retrieved": len(jobs),
                        "notes": adapter.notes[-2:],
                    }
                )
            except Exception as exc:  # noqa: BLE001 - diagnostics report failures
                probe.append(
                    {"source": adapter.key, "ok": False, "error": f"{type(exc).__name__}: {exc}"[:300]}
                )

    _print({"sources": rows, "probe": probe} if args.probe else {"sources": rows})
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="job-agent", description="Free-first AI job application agent")
    parser.add_argument("--verbose", action="store_true", help="debug logging")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init-db", help="create tables").set_defaults(func=cmd_init_db)
    sub.add_parser("discover", help="fetch free job feeds").set_defaults(func=cmd_discover)

    score = sub.add_parser("score", help="score stored jobs")
    score.add_argument("--llm", action="store_true", help="use local Ollama to enrich extraction")
    score.add_argument("--limit", type=int, default=None)
    score.set_defaults(func=cmd_score)

    verify = sub.add_parser("verify", help="deep-verify job URLs")
    verify.add_argument("--limit", type=int, default=10)
    verify.set_defaults(func=cmd_verify)

    run = sub.add_parser("run-daily", help="full daily pipeline")
    run.add_argument("--live", action="store_true", help="allow authorised live submissions")
    run.add_argument("--llm", action="store_true", help="use local Ollama")
    run.add_argument("--no-discover", action="store_true", help="skip feed discovery")
    run.add_argument("--no-prepare", action="store_true", help="score only, do not generate materials")
    run.add_argument("--no-pdf", action="store_true", help="skip PDF rendering (faster)")
    run.add_argument("--target", type=int, default=None)
    run.add_argument("--max-prepare", type=int, default=None)
    run.add_argument("--verify-top", type=int, default=6)
    run.set_defaults(func=cmd_run_daily)

    serve = sub.add_parser("serve", help="run the dashboard")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=None)
    serve.set_defaults(func=cmd_serve)

    demo = sub.add_parser("demo", help="end-to-end run against the local ATS harness")
    demo.add_argument("--port", type=int, default=None)
    demo.add_argument("--serve", action="store_true", help="keep the dashboard running afterwards")
    demo.add_argument("--no-pdf", action="store_true")
    demo.set_defaults(func=cmd_demo)

    seed = sub.add_parser("seed-demo", help="load labelled demo listings")
    seed.set_defaults(func=cmd_seed_demo)

    reset = sub.add_parser("reset-demo", help="delete demo/harness rows only")
    reset.set_defaults(func=cmd_reset_demo)

    imp = sub.add_parser("import", help="import a job from a public URL")
    imp.add_argument("url")
    imp.set_defaults(func=cmd_import)

    search = sub.add_parser("search", help="dynamic recruitment search with eligibility report")
    search.add_argument("query", nargs="?", default="", help="free-form request")
    search.add_argument("--role", default="")
    search.add_argument("--location", default="")
    search.add_argument("--experience", default="", choices=["fresher", "fresher_2", "one_three", "any"])
    search.add_argument("--employment", default="", help="internship,full_time")
    search.add_argument("--work-mode", default="", choices=["", "all", "remote", "hybrid", "on_site"])
    search.add_argument("--salary-min", type=float, default=None, help="minimum LPA")
    search.add_argument("--freshness", type=int, default=30, help="days")
    search.add_argument("--limit", type=int, default=50)
    search.add_argument("--verify-top", type=int, default=6)
    search.add_argument("--prepare-limit", type=int, default=5)
    search.add_argument("--no-prepare", action="store_true")
    search.add_argument("--no-careers", action="store_true", help="skip careers-page probing")
    search.add_argument("--no-web", action="store_true", help="skip the optional SearXNG web discovery")
    search.add_argument("--offline", action="store_true", help="no network; report stored jobs only")
    search.add_argument("--json", action="store_true")
    search.set_defaults(func=cmd_search)

    sub.add_parser("status", help="print pipeline status").set_defaults(func=cmd_status)
    sources = sub.add_parser("sources", help="show job sources and how to fix failures")
    sources.add_argument("--probe", action="store_true", help="fetch every enabled source now")
    sources.set_defaults(func=cmd_sources)
    sub.add_parser("report", help="print the latest daily report").set_defaults(func=cmd_report)
    sub.add_parser("links", help="print manual search links").set_defaults(func=cmd_links)
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, OSError):
            pass
    parser = build_parser()
    args = parser.parse_args(argv)
    settings = load_settings()
    setup_logging(settings, verbose=args.verbose)
    if args.command == "serve" and args.port:
        settings.port = args.port
    init_db()
    try:
        return int(args.func(args) or 0)
    except KeyboardInterrupt:
        print("\nStopped.")
        return 130
    except Exception as exc:  # noqa: BLE001 - CLI surface
        log.exception("Command failed")
        print(f"Error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
