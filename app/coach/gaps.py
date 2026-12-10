"""Skill gaps: what the discovered jobs ask for vs what the profile has.

Only skills actually stated in a stored job description are counted. A job
that discloses nothing contributes nothing - the report never invents a
requirement to make the gap list look fuller.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.coach import skills as skill_tools
from app.coach.models import LearningProfile
from app.db.models import DiscoveredJob

FUNCTION_WORDS = {
    "where", "and", "or", "with", "for", "the", "a", "an", "to", "of", "in",
    "on", "is", "are", "must", "should", "will", "can", "required", "preferred",
    "plus", "etc", "as", "by", "at", "from", "this", "that",
    "qualifications", "qualification", "responsibilities", "requirements",
    "outlined", "below", "remote", "friendly", "travel", "benefits",
    "description", "overview", "summary", "duties", "apply",
}


ALLOWED_SHORT = {"ai", "ml", "go", "r", "c", "cp", "js", "ts", "qa", "bi", "ci", "cd", "ux", "ui", "5g", "3d"}


def _plausible_skill(name: str) -> bool:
    """Drop sentence fragments captured by explicit-mention extraction."""
    if not name or name.count("(") != name.count(")") or name.rstrip().endswith("("):
        return False
    words = re.findall(r"[A-Za-z0-9+#.]+", (name or "").lower())
    if not words or len(words) > 3:
        return False
    if any(len(word) <= 2 and word not in ALLOWED_SHORT for word in words):
        return False
    return not any(word in FUNCTION_WORDS for word in words)


def skill_gap_report(
    session: Session,
    profile: LearningProfile | Any,
    *,
    limit: int = 40,
) -> dict[str, Any]:
    jobs = session.execute(
        select(DiscoveredJob.requirements, DiscoveredJob.company, DiscoveredJob.source_key)
        .where(DiscoveredJob.is_active.is_(True))
    ).all()

    required: Counter = Counter()
    preferred: Counter = Counter()
    companies: dict[str, set[str]] = defaultdict(set)
    for requirements, company, source_key in jobs:
        req = requirements or {}
        for skill in req.get("required_skills") or []:
            name = str(skill).strip()
            if name and _plausible_skill(name):
                required[name] += 1
                companies[name].add(company or source_key or "")
        for skill in req.get("preferred_skills") or []:
            name = str(skill).strip()
            if name and _plausible_skill(name):
                preferred[name] += 1

    have = {str(skill).lower() for skill in getattr(profile, "all_skills", []) or []}
    from app.coach.models import CurriculumTopic

    topics = session.scalars(select(CurriculumTopic)).all()
    items: list[dict[str, Any]] = []
    for skill, count in required.most_common():
        matched = skill_tools.topics_for_skills(session, [skill], topics=topics)[:2]
        items.append(
            {
                "skill": skill,
                "jobs": count,
                "preferred": preferred.get(skill, 0),
                "covered": skill.lower() in have,
                "companies": sorted(name for name in companies[skill] if name)[:4],
                "topics": [
                    {"slug": topic.slug, "title": topic.title, "track": topic.track}
                    for topic in matched
                ],
            }
        )

    missing = [item for item in items if not item["covered"]]
    covered = [item for item in items if item["covered"]]
    uncovered = [item for item in items if not item["topics"]]
    return {
        "jobs_scanned": len(jobs),
        "skills_seen": len(required),
        "missing": missing[:limit],
        "covered": covered[:limit],
        "uncovered": uncovered[:200],
        "missing_total": len(missing),
        "covered_total": len(covered),
        "uncovered_total": len(uncovered),
    }
