"""Command line entry points for the coach.

Usage::

    python -m app.coach.cli seed
    python -m app.coach.cli sync
    python -m app.coach.cli research "Company" --website https://example.com
    python -m app.coach.cli stats
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from app.coach import progress
from app.coach.company import research_company
from app.coach.integration import sync_plans
from app.coach.seed import get_or_create_profile, seed_all
from app.db.base import init_db, session_scope


def _seed() -> None:
    init_db()
    with session_scope() as session:
        stats = seed_all(session)
    print(json.dumps(stats, indent=2))


def _sync() -> None:
    init_db()
    with session_scope() as session:
        profile = get_or_create_profile(session)
        result = sync_plans(session, profile)
    print(json.dumps(result, indent=2))


def _research(company: str, website: str, careers: str, jd: str, fetch: bool) -> None:
    init_db()
    with session_scope() as session:
        research = research_company(
            session,
            company,
            website=website,
            careers_url=careers,
            jd_text=jd,
            fetch=fetch,
        )
        payload = {
            "company": research.company,
            "status": research.status,
            "tech_stack": research.tech_stack,
            "sources": research.sources,
            "evidence_note": research.evidence_note,
        }
    print(json.dumps(payload, indent=2))


def _stats() -> None:
    init_db()
    with session_scope() as session:
        profile = get_or_create_profile(session)
        payload = {
            "stats": progress.dashboard_stats(session, profile),
            "tracks": progress.track_progress(session, profile.id),
            "weak_topics": [
                {"topic": row["topic"].title, "score": row["score"], "status": row["status"]}
                for row in progress.weak_topic_rows(session, profile.id, limit=20)
            ],
        }
    print(json.dumps(payload, indent=2))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.coach.cli", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("seed", help="Create or refresh curriculum, questions and exercises.")
    sub.add_parser("sync", help="Build preparation plans from discovered jobs and applications.")
    sub.add_parser("stats", help="Print the dashboard aggregates as JSON.")

    research = sub.add_parser("research", help="Research a company and classify the evidence.")
    research.add_argument("company")
    research.add_argument("--website", default="")
    research.add_argument("--careers", default="")
    research.add_argument("--jd", default="", help="Job description text or a path to a text file.")
    research.add_argument("--no-fetch", action="store_true", help="Do not perform network requests.")

    args = parser.parse_args(argv)
    if args.command == "seed":
        _seed()
    elif args.command == "sync":
        _sync()
    elif args.command == "stats":
        _stats()
    elif args.command == "research":
        jd_text = args.jd
        try:
            from pathlib import Path

            candidate = Path(args.jd)
            if args.jd and candidate.exists() and candidate.is_file():
                jd_text = candidate.read_text(encoding="utf-8", errors="replace")
        except OSError:
            jd_text = args.jd
        _research(args.company, args.website, args.careers, jd_text, not args.no_fetch)
    else:  # pragma: no cover - argparse enforces the choices
        parser.print_help()
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
