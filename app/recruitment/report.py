"""Shortlist report: groups A–F, 23 fields per job, honest gaps.

Every field that the listing does not state is rendered as ``Not disclosed``
or ``Could not verify``. A missing date, salary, fee or test pattern is
never filled in with a plausible-looking guess.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Iterable

from app.db.models import DiscoveredJob, JobMatchScore

GROUP_A = "A. Eligible fresher roles"
GROUP_B = "B. Paid internships"
GROUP_C = "C. Potentially eligible — verify"
GROUP_D = "D. Experience required"
GROUP_E = "E. Upcoming / walk-ins"
GROUP_F = "F. Not eligible"

GROUPS = [GROUP_A, GROUP_B, GROUP_C, GROUP_D, GROUP_E, GROUP_F]

NOT_DISCLOSED = "Not disclosed"


def _eligibility_pct(verdict: str) -> int:
    """Coarse 0-100 view of the verdict for the one-line score summary."""
    if verdict == "ELIGIBLE":
        return 100
    if verdict == "NOT ELIGIBLE":
        return 0
    if (verdict or "").startswith("INSUFFICIENT"):
        return 40
    return 60


def _pct(value: Any) -> str:
    try:
        return f"{float(value) * 100:.0f}"
    except (TypeError, ValueError):
        return "n/a"
COULD_NOT_VERIFY = "Could not verify"

WALK_IN_RE = re.compile(r"\bwalk[\s-]?in\b|\bhiring\s+(?:event|drive)\b|\bcampus\s+drive\b|\bjob\s+fair\b", re.I)


def _now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _fmt_date(value: datetime | None) -> str:
    return f"{value:%Y-%m-%d}" if value else NOT_DISCLOSED


def _fmt_dt(value: datetime | None) -> str:
    return f"{value:%Y-%m-%d %H:%M} UTC" if value else NOT_DISCLOSED


def _join(values: Any, empty: str = NOT_DISCLOSED) -> str:
    if isinstance(values, (list, tuple)):
        items = [str(v) for v in values if str(v).strip()]
        return ", ".join(items) if items else empty
    text = str(values or "").strip()
    return text or empty


def _field_status(requirements: dict[str, Any], key: str) -> str:
    value = requirements.get(key) or {}
    return str(value.get("status") or "not_disclosed")


def latest_score(job: DiscoveredJob) -> JobMatchScore | None:
    if not job.scores:
        return None
    return max(job.scores, key=lambda row: row.id or 0)


@dataclass
class JobRecord:
    job: DiscoveredJob
    score: JobMatchScore | None = None
    group: str = GROUP_C

    # -- 23 report fields -------------------------------------------------
    def fields(self) -> list[tuple[str, str]]:
        job = self.job
        req = job.requirements or {}
        score = self.score
        experience = req.get("experience") or {}
        if experience.get("status") == "disclosed" and isinstance(experience.get("value"), dict):
            low = experience["value"].get("min")
            high = experience["value"].get("max")
            if low is None:
                exp_text = NOT_DISCLOSED
            elif high and high != low:
                exp_text = f"{low:g}–{high:g} years"
            else:
                exp_text = f"{low:g} year(s)"
        elif req.get("fresher_friendly"):
            exp_text = "Fresher friendly"
        else:
            exp_text = NOT_DISCLOSED

        salary = req.get("salary") or {}
        salary_text = str(salary.get("value") or job.salary_text or "").strip()

        process_parts: list[str] = []
        steps = req.get("selection_steps") or []
        if steps:
            process_parts.append("Process: " + " → ".join(str(s) for s in steps))
        documents = req.get("documents") or []
        if documents:
            process_parts.append("Documents: " + ", ".join(str(d) for d in documents))
        if req.get("bond_months"):
            process_parts.append(f"Bond: {req['bond_months']} month(s)")
        if req.get("application_fee"):
            process_parts.append(f"Fee: {req['application_fee']}")
        process = "; ".join(process_parts) or NOT_DISCLOSED

        mode = (job.work_mode or "unknown").replace("_", " ")
        mode_text = NOT_DISCLOSED if mode in {"", "unknown"} else mode.title()

        reasons = list(job.eligibility_reasons or (score.eligibility_reasons if score else []) or [])
        verdict = job.eligibility_verdict or (score.verdict if score else NOT_DISCLOSED)

        return [
            ("Title", job.title or NOT_DISCLOSED),
            ("Company", job.company or NOT_DISCLOSED),
            ("Location", job.location or NOT_DISCLOSED),
            ("Work mode", mode_text),
            ("Employment type", _join(job.employment_kind or job.employment_type)),
            ("Experience required", exp_text),
            ("Salary / stipend", salary_text or NOT_DISCLOSED),
            ("Eligibility verdict", verdict),
            ("Eligibility reasons", _join(reasons)),
            ("Verification level", (job.verification_level or "unverified").replace("_", " ").title()),
            ("Verification note", job.verification_note or NOT_DISCLOSED),
            ("Source", job.source_key or NOT_DISCLOSED),
            ("Listing URL", job.official_url or job.url or NOT_DISCLOSED),
            ("Official careers URL", job.official_url or COULD_NOT_VERIFY),
            ("Posted date", _fmt_date(job.posted_at)),
            ("Deadline", _fmt_date(job.deadline)),
            ("First discovered", _fmt_dt(job.first_seen_at)),
            ("Last verified", _fmt_dt(job.verified_at or job.last_seen_at)),
            ("Last updated", _fmt_dt(job.last_updated_at or job.last_seen_at)),
            ("Required skills", _join(req.get("required_skills"))),
            ("Preferred skills", _join(req.get("preferred_skills"))),
            (
                "Match score",
                (
                    f"{score.total_score:.1f} / 100 ({score.band})"
                    f" \u00b7 eligibility {_eligibility_pct(verdict)}"
                    f" \u00b7 technical {_pct(score.skills_score)}"
                    f" \u00b7 experience {_pct(score.experience_score)}"
                    f" \u00b7 location {_pct(score.location_score)}"
                    if score
                    else NOT_DISCLOSED
                ),
            ),
            ("Process, documents, bond, fee", process),
        ]

    def as_dict(self) -> dict[str, Any]:
        return {
            "job_id": self.job.id,
            "group": self.group,
            "score": round(self.score.total_score, 1) if self.score else None,
            "band": self.score.band if self.score else "",
            "verdict": self.job.eligibility_verdict,
            "fields": {label: value for label, value in self.fields()},
            "url": self.job.url,
            "saved": bool(self.job.saved_by_user),
            "dismissed": bool(self.job.dismissed_by_user),
        }

    def markdown(self) -> str:
        lines = [f"#### {self.job.title} — {self.job.company or NOT_DISCLOSED}", ""]
        for label, value in self.fields():
            if label == "Title" or label == "Company":
                continue
            lines.append(f"- **{label}:** {value}")
        lines.append("")
        return "\n".join(lines)


def group_for(job: DiscoveredJob, score: JobMatchScore | None, max_years: float = 2.0) -> str:
    """Place a listing in exactly one group."""
    if not job.is_active or job.verification_status == "expired":
        return GROUP_F

    text = f"{job.title} {job.description[:1500]}"
    if WALK_IN_RE.search(text):
        return GROUP_E

    required_years = None
    req = job.requirements or {}
    experience = req.get("experience") or {}
    if experience.get("status") == "disclosed" and isinstance(experience.get("value"), dict):
        required_years = experience["value"].get("min")
    if required_years is None and score is not None:
        stored = (score.requirements or {}).get("experience") or {}
        if stored.get("status") == "disclosed" and isinstance(stored.get("value"), dict):
            required_years = stored["value"].get("min")

    if required_years is not None and required_years > max_years:
        return GROUP_D

    verdict = job.eligibility_verdict or (score.verdict if score else "")
    kind = f"{job.employment_kind} {job.employment_type} {job.title}".lower()
    internship = "intern" in kind or "trainee" in kind

    if verdict == "NOT ELIGIBLE":
        return GROUP_F
    if internship:
        return GROUP_B
    if verdict == "ELIGIBLE":
        return GROUP_A
    return GROUP_C


@dataclass
class Shortlist:
    request: dict[str, Any] = field(default_factory=dict)
    grouped: dict[str, list[JobRecord]] = field(default_factory=lambda: {g: [] for g in GROUPS})
    source_health: list[dict[str, Any]] = field(default_factory=list)
    manual_links: list[dict[str, str]] = field(default_factory=list)
    stats: dict[str, Any] = field(default_factory=dict)
    generated_at: datetime = field(default_factory=_now)
    notes: list[str] = field(default_factory=list)

    @property
    def total(self) -> int:
        return sum(len(records) for records in self.grouped.values())

    def add(self, record: JobRecord) -> None:
        self.grouped.setdefault(record.group, []).append(record)

    def sort(self) -> None:
        def key(record: JobRecord) -> tuple[int, float]:
            fresh = 0
            if record.job.last_updated_at and (_now() - record.job.last_updated_at) <= timedelta(days=3):
                fresh = 1
            if record.job.first_seen_at and (_now() - record.job.first_seen_at) <= timedelta(days=3):
                fresh = 1
            return (-fresh, -(record.score.total_score if record.score else 0.0))

        for group in self.grouped.values():
            group.sort(key=key)

    def as_dict(self) -> dict[str, Any]:
        return {
            "request": self.request,
            "generated_at": self.generated_at.isoformat(),
            "total": self.total,
            "stats": self.stats,
            "groups": {
                group: [record.as_dict() for record in records]
                for group, records in self.grouped.items()
            },
            "source_health": self.source_health,
            "manual_links": self.manual_links,
            "notes": self.notes,
        }

    def markdown(self) -> str:
        req = self.request
        lines: list[str] = []
        lines.append(f"# Job search report — {req.get('role', '')}")
        lines.append("")
        lines.append(
            f"**Request:** role `{req.get('role', '')}`, location `{req.get('location', '')}`, "
            f"experience `{req.get('experience', '')}`, employment `{', '.join(req.get('employment') or [])}`, "
            f"work mode `{req.get('work_mode', 'all')}`, paid only `{req.get('paid_only')}`, "
            f"freshness `{req.get('freshness_days', 30)} days`, limit `{req.get('limit', 50)}`."
        )
        lines.append("")
        lines.append(f"**Generated:** {self.generated_at:%Y-%m-%d %H:%M} UTC")
        lines.append("")

        counts = {group: len(records) for group, records in self.grouped.items()}
        lines.append("| Group | Count |")
        lines.append("|---|---|")
        for group in GROUPS:
            lines.append(f"| {group} | {counts.get(group, 0)} |")
        lines.append(f"| **Total** | **{self.total}** |")
        lines.append("")

        if not self.grouped.get(GROUP_A) and not self.grouped.get(GROUP_B):
            lines.append(
                "> No suitable eligible role or paid internship was found for this request. "
                "Groups C–F list what was seen and why it did not qualify."
            )
            lines.append("")

        if self.notes:
            for note in self.notes:
                lines.append(f"> {note}")
            lines.append("")

        for group in GROUPS:
            records = self.grouped.get(group) or []
            lines.append(f"## {group} ({len(records)})")
            lines.append("")
            if not records:
                lines.append("_None._")
                lines.append("")
                continue
            for record in records:
                lines.append(record.markdown())

        lines.append("## Source health")
        lines.append("")
        lines.append(
            "| Source | Query | Success | Retrieved | New | Duplicates | Relevant | Verified | Errors |"
        )
        lines.append("|---|---|---|---|---|---|---|---|---|")
        if not self.source_health:
            lines.append("| _No source was queried_ | | | | | | | | |")
        for row in self.source_health:
            lines.append(
                "| {source} | {query} | {success} | {retrieved} | {new} | {duplicates} | {relevant} | {verified} | {errors} |".format(
                    source=row.get("source", ""),
                    query=row.get("query", ""),
                    success="yes" if row.get("success") else "no",
                    retrieved=row.get("retrieved", 0),
                    new=row.get("new", 0),
                    duplicates=row.get("duplicates", 0),
                    relevant=row.get("relevant", 0),
                    verified=row.get("verified", 0),
                    errors="; ".join(row.get("errors") or []) or "—",
                )
            )
        lines.append("")

        if self.manual_links:
            lines.append("## Manual review links")
            lines.append("")
            lines.append(
                "These sites prohibit automated access. The links open a normal human search; "
                "nothing is scraped or auto-submitted."
            )
            lines.append("")
            for link in self.manual_links:
                lines.append(f"- [{link.get('name', 'Search')}]({link.get('url', '')}) — {link.get('note', '')}")
            lines.append("")

        lines.append("## Method and limitations")
        lines.append("")
        lines.append(
            "- Only free public APIs, RSS feeds, public ATS boards and public careers pages are read."
        )
        lines.append(
            "- A source is listed as successful only when its request returned data; "
            "blocked or failed sources are reported as failures."
        )
        lines.append(
            "- Eligibility is deterministic and based on `config/profile.yaml`; "
            "unknown criteria produce `POTENTIALLY ELIGIBLE — VERIFY`, never a pass."
        )
        lines.append(
            "- Nothing is submitted automatically. Prepared applications wait in the approval queue."
        )
        lines.append("")
        return "\n".join(lines)


def build_shortlist(
    jobs: Iterable[DiscoveredJob],
    *,
    request: dict[str, Any],
    max_years: float = 2.0,
    source_health: list[dict[str, Any]] | None = None,
    manual_links: list[dict[str, str]] | None = None,
    stats: dict[str, Any] | None = None,
    notes: list[str] | None = None,
) -> Shortlist:
    shortlist = Shortlist(
        request=request,
        source_health=source_health or [],
        manual_links=manual_links or [],
        stats=stats or {},
        notes=notes or [],
    )
    for job in jobs:
        if job.dismissed_by_user:
            continue
        score = latest_score(job)
        shortlist.add(JobRecord(job=job, score=score, group=group_for(job, score, max_years)))
    shortlist.sort()
    return shortlist
