"""Daily report generation (Markdown) and optional free SMTP notification."""

from __future__ import annotations

import logging
import smtplib
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db.models import ApplicationApproval, JobApplication, JobMatchScore

log = logging.getLogger(__name__)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def daily_report(session: Session, run: dict[str, Any], settings: Settings | None = None) -> Path:
    settings = settings or get_settings()
    reports_dir = settings.documents_dir / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    date = _now().strftime("%Y-%m-%d")
    path = reports_dir / f"daily-{date}{'-dry' if run.get('dry_run') else ''}.md"

    target = int(run.get("target") or settings.daily_target)
    prepared = int(run.get("prepared", 0))
    shortfall = max(0, target - prepared)

    lines: list[str] = []
    lines.append(f"# Daily job application report — {date}")
    lines.append("")
    lines.append(f"- **Run:** #{run.get('run_id', 'n/a')} · {'DRY RUN' if run.get('dry_run') else 'LIVE'} · {run.get('started_at', '')}")
    lines.append(f"- **Duration:** {run.get('duration_seconds', 0):.1f}s")
    lines.append(f"- **Daily target:** {prepared}/{target} prepared applications")
    if shortfall:
        lines.append(
            f"- **Honest shortfall:** {shortfall} fewer than target. The agent does not manufacture "
            "or force irrelevant applications; see manual search links below."
        )
    lines.append("")

    discovery = run.get("discovery") or {}
    matching = run.get("matching") or {}
    lines.append("## Funnel")
    lines.append("")
    lines.append("| Stage | Count |")
    lines.append("|---|---|")
    lines.append(f"| Listings fetched from feeds | {discovery.get('fetched', 0)} |")
    lines.append(f"| New listings stored | {discovery.get('new', 0)} |")
    lines.append(f"| Listings scored | {matching.get('scored', 0)} |")
    lines.append(f"| High match (85+) | {matching.get('high', 0)} |")
    lines.append(f"| Approval band (70–84) | {matching.get('approval', 0)} |")
    lines.append(f"| Rejected by hard rules | {matching.get('rejected', 0)} |")
    lines.append(f"| Materials prepared | {prepared} |")
    lines.append(f"| Automated submissions | {run.get('automated_submitted', 0)} |")
    lines.append(f"| Awaiting your approval | {run.get('awaiting_approval', 0)} |")
    lines.append(f"| Manual application tasks | {run.get('manual_tasks', 0)} |")
    lines.append(f"| Failed / need review | {run.get('failed', 0)} |")
    lines.append("")

    app_ids = run.get("application_ids") or []
    if app_ids:
        rows = session.execute(
            select(JobApplication, JobMatchScore)
            .join(JobMatchScore, JobMatchScore.job_id == JobApplication.job_id)
            .where(JobApplication.id.in_(app_ids))
            .order_by(JobMatchScore.total_score.desc())
        ).all()
        lines.append("## Applications prepared this run")
        lines.append("")
        lines.append("| Score | Role | Company | Status | Workflow | Link |")
        lines.append("|---|---|---|---|---|---|")
        for application, score in rows:
            job = application.job
            lines.append(
                f"| {score.total_score:.1f} | {job.title[:50]} | {job.company[:30]} | "
                f"{application.status} | {application.workflow} | {job.url} |"
            )
        lines.append("")

    approvals = session.scalars(
        select(ApplicationApproval).where(ApplicationApproval.status == "pending").limit(30)
    ).all()
    if approvals:
        lines.append("## Questions waiting for you")
        lines.append("")
        for approval in approvals:
            lines.append(f"- [ ] {approval.question}  _(field: {approval.field_name or approval.kind})_")
        lines.append("")

    manual = session.scalars(
        select(JobApplication).where(JobApplication.status == "ready_for_manual").limit(30)
    ).all()
    if manual:
        lines.append("## Manual application handoffs")
        lines.append("")
        for application in manual:
            job = application.job
            lines.append(f"- **{job.title}** at {job.company} — {job.url}")
        lines.append("")

    if discovery.get("errors"):
        lines.append("## Source errors")
        lines.append("")
        for error in discovery["errors"]:
            lines.append(f"- `{error.get('source')}`: {error.get('error')}")
        lines.append("")

    if run.get("llm"):
        lines.append("## Local model")
        lines.append("")
        lines.append(f"- {run['llm']}")
        lines.append("")

    lines.append("## Next steps")
    lines.append("")
    lines.append("1. Open the dashboard at `http://127.0.0.1:%s/` and clear pending questions." % settings.port)
    lines.append("2. Review manual handoffs and submit them yourself, then confirm in the dashboard.")
    lines.append("3. Check the listing links before applying; feed data can lag behind the employer.")
    lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")
    log.info("Daily report written to %s", path)
    return path


def send_email(subject: str, body: str, settings: Settings | None = None) -> bool:
    """Optional free notification over your own SMTP account."""
    settings = settings or get_settings()
    if not settings.smtp_enabled:
        return False
    cfg = settings.smtp
    if not (cfg.get("host") and cfg.get("to")):
        log.info("SMTP enabled but host/to missing; skipping email")
        return False

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = cfg.get("from") or cfg.get("user")
    message["To"] = cfg["to"]
    message.set_content(body)

    try:
        with smtplib.SMTP(cfg["host"], int(cfg.get("port") or 587), timeout=30) as smtp:
            smtp.starttls()
            if cfg.get("user"):
                smtp.login(cfg["user"], cfg.get("password", ""))
            smtp.send_message(message)
        return True
    except Exception as exc:  # noqa: BLE001 - notification is best effort
        log.warning("Email notification failed: %s", type(exc).__name__)
        return False
