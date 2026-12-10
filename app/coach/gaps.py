"""Skill gaps: what the discovered jobs ask for vs what the profile has.

Only skills actually stated in a stored job description are counted. A job
that discloses nothing contributes nothing - the report never invents a
requirement to make the gap list look fuller.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.coach import skills as skill_tools
from app.coach.models import LearningProfile
from app.db.models import DiscoveredJob


def skill_gap_report(
    session: Session,
    profile: LearningProfile | Any,
    *,
    limit: int = 40,
) -> dict[str, Any]:
    jobs = session.scalars(
        select(DiscoveredJob).where(DiscoveredJob.is_active.is_(True))
    ).all()

    required: Counter = Counter()
    preferred: Counter = Counter()
    companies: dict[str, set[str]] = defaultdict(set)
    for job in jobs:
        req = job.requirements or {}
        for skill in req.get("required_skills") or []:
            name = str(skill).strip()
            if name:
                required[name] += 1
                companies[name].add(job.company or job.source_key or "")
        for skill in req.get("preferred_skills") or []:
            name = str(skill).strip()
            if name:
                preferred[name] += 1

    have = {str(skill).lower() for skill in getattr(profile, "all_skills", []) or []}
    items: list[dict[str, Any]] = []
    for skill, count in required.most_common():
        topics = skill_tools.topics_for_skills(session, [skill])[:2]
        items.append(
            {
                "skill": skill,
                "jobs": count,
                "preferred": preferred.get(skill, 0),
                "covered": skill.lower() in have,
                "companies": sorted(name for name in companies[skill] if name)[:4],
                "topics": [
                    {"slug": topic.slug, "title": topic.title, "track": topic.track}
                    for topic in topics
                ],
            }
        )

    missing = [item for item in items if not item["covered"]]
    covered = [item for item in items if item["covered"]]
    return {
        "jobs_scanned": len(jobs),
        "skills_seen": len(required),
        "missing": missing[:limit],
        "covered": covered[:limit],
        "missing_total": len(missing),
        "covered_total": len(covered),
    }
