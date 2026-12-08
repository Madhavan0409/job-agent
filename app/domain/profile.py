"""Candidate profile loading from config/profile.yaml.

Optional local overrides live in ``config/profile.local.yaml`` (gitignored)
so the commented canonical file is never rewritten by the UI. The merge is
deep and the overrides are the only thing the profile editor writes.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import CONFIG_DIR, Settings, get_settings
from app.db.models import CandidateProfile

log = logging.getLogger(__name__)

OVERRIDES_PATH = CONFIG_DIR / "profile.local.yaml"


def _merge(base: Any, extra: Any) -> Any:
    if isinstance(base, dict) and isinstance(extra, dict):
        merged = dict(base)
        for key, value in extra.items():
            merged[key] = _merge(base.get(key), value)
        return merged
    return extra


def load_overrides(path: Path | None = None) -> dict[str, Any]:
    target = path or OVERRIDES_PATH
    if not target.exists():
        return {}
    try:
        data = yaml.safe_load(target.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        log.warning("Could not read profile overrides: %s", type(exc).__name__)
        return {}
    return data if isinstance(data, dict) else {}


def save_overrides(data: dict[str, Any], path: Path | None = None) -> Path:
    target = path or OVERRIDES_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        "# Local profile overrides written by the Profile page.\n"
        "# Gitignored. Delete this file to return to config/profile.yaml.\n"
        + yaml.safe_dump(data, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    return target


def reset_overrides(path: Path | None = None) -> bool:
    target = path or OVERRIDES_PATH
    try:
        target.unlink()
        return True
    except FileNotFoundError:
        return False


def effective_profile(settings: Settings | None = None) -> dict[str, Any]:
    settings = settings or get_settings()
    return _merge(settings.profile or {}, load_overrides())


@dataclass
class Profile:
    """Lightweight view over the YAML profile used by the scoring engine."""

    raw: dict[str, Any]
    full_name: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""
    headline: str = ""
    education: list[dict[str, Any]] = field(default_factory=list)
    skills: dict[str, list[str]] = field(default_factory=dict)
    projects: list[dict[str, Any]] = field(default_factory=list)
    links: dict[str, str] = field(default_factory=dict)
    answers: dict[str, Any] = field(default_factory=dict)
    internships: list[dict[str, Any]] = field(default_factory=list)
    years_experience: int = 0

    @property
    def core_skills(self) -> list[str]:
        return list(self.skills.get("core") or [])

    @property
    def working_skills(self) -> list[str]:
        return list(self.skills.get("working") or [])

    @property
    def all_skills(self) -> list[str]:
        return self.core_skills + self.working_skills

    @property
    def project_names(self) -> list[str]:
        return [p.get("name", "") for p in self.projects if p.get("name")]

    @property
    def known_skill_terms(self) -> set[str]:
        terms: set[str] = set()
        for group in self.skills.values():
            terms.update(str(s).lower() for s in group)
        return terms

    def answer(self, key: str) -> Any:
        return self.answers.get(key)


def load_profile(settings: Settings | None = None) -> Profile:
    settings = settings or get_settings()
    raw = effective_profile(settings)
    candidate = raw.get("candidate") or {}
    experience = candidate.get("experience") or {}
    return Profile(
        raw=raw,
        full_name=candidate.get("full_name", ""),
        email=candidate.get("email", ""),
        phone=candidate.get("phone", ""),
        location=candidate.get("location", ""),
        headline=candidate.get("headline", ""),
        education=candidate.get("education") or [],
        skills=candidate.get("skills") or {},
        projects=candidate.get("projects") or [],
        links=candidate.get("links") or {},
        answers=candidate.get("answers") or {},
        internships=experience.get("internships") or [],
        years_experience=int(experience.get("total_professional_years") or 0),
    )


def sync_profile_to_db(session: Session, profile: Profile, settings: Settings | None = None) -> CandidateProfile:
    """Upsert the active candidate profile row from YAML."""
    settings = settings or get_settings()
    row = session.scalars(
        select(CandidateProfile).where(CandidateProfile.email == profile.email, CandidateProfile.is_active.is_(True))
    ).first()
    if row is None:
        row = CandidateProfile(full_name=profile.full_name, email=profile.email)
        session.add(row)

    row.full_name = profile.full_name
    row.phone = profile.phone
    row.location = profile.location
    row.headline = profile.headline
    row.education = profile.education
    row.skills = profile.skills
    row.projects = profile.projects
    row.links = profile.links
    row.answers = profile.answers
    row.raw_profile = profile.raw
    row.is_active = True
    session.flush()
    log.debug("Synced profile %s (id=%s)", row.email, row.id)
    return row
