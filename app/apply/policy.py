"""Per-platform automation policy: what the agent is allowed to do.

Default is manual-only. Automated submission requires ALL of:
  * the domain policy says "automated",
  * live submission is enabled in config *and* environment,
  * the domain is explicitly authorised by the operator,
  * score >= threshold, listing verified, candidate eligible,
  * every required answer is known and truthful.

localhost/127.0.0.1 is the local test harness: it may submit so the
pipeline can be verified end-to-end without touching a third party.
"""

from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urlparse

from app.config import Settings

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


@dataclass
class AutomationDecision:
    workflow: str          # automated | assisted | manual
    can_submit: bool
    reason: str
    policy: str
    requires_approval: bool = True


def host_of(url: str) -> str:
    try:
        return (urlparse(url).hostname or "").lower()
    except ValueError:
        return ""


def is_local(url: str) -> bool:
    return host_of(url) in LOCAL_HOSTS


def policy_for(url: str, settings: Settings) -> tuple[str, str]:
    host = host_of(url)
    domains = settings.platform_policy.get("domains") or {}
    # Longest suffix match, e.g. "in.indeed.com" -> "indeed.com".
    for candidate in sorted(domains, key=len, reverse=True):
        if host == candidate or host.endswith("." + candidate):
            entry = domains[candidate] or {}
            return entry.get("automation", "manual_only"), entry.get("reason", "")
    return settings.platform_policy.get("default", "manual_only"), "No explicit policy: default is manual-only."


def decide_workflow(
    url: str,
    score: float,
    eligibility: str,
    verification_status: str,
    settings: Settings,
    min_score: int | None = None,
) -> AutomationDecision:
    policy, reason = policy_for(url, settings)
    threshold = min_score or settings.min_autosubmit_score
    local = is_local(url)

    approved_domains = [d.lower() for d in (settings.live_submit.get("authorized_domains") or [])]
    host = host_of(url)
    domain_authorized = any(host == d or host.endswith("." + d) for d in approved_domains)
    live_ok = settings.live_submit_effective() and domain_authorized

    if policy == "manual_only":
        return AutomationDecision(
            "manual", False, reason or "Platform is manual-only.", policy,
        )

    if policy == "assisted":
        return AutomationDecision(
            "assisted", False, reason or "Human verification required.", policy,
        )

    # policy == automated
    if not local:
        if not settings.live_submit_effective():
            return AutomationDecision(
                "manual", False,
                "Live submission is disabled in configuration (dry-run mode).",
                policy,
            )
        if not domain_authorized:
            return AutomationDecision(
                "manual", False,
                f"{host} is not in live_submit.authorized_domains.",
                policy,
            )
        if not live_ok:  # defensive
            return AutomationDecision("manual", False, "Live submission is not authorised.", policy)

    if eligibility == "rejected":
        return AutomationDecision("manual", False, "Listing fails a hard eligibility rule.", policy)
    if verification_status != "verified":
        return AutomationDecision(
            "manual", False,
            f"Listing is {verification_status}; verify manually before applying.",
            policy,
        )
    if score < threshold:
        return AutomationDecision(
            "assisted", False,
            f"Score {score:.1f} is below the auto-submit threshold ({threshold}). Approval required.",
            policy,
        )
    return AutomationDecision(
        "automated", True,
        "High-confidence match on an automation-permitted platform." if not local else
        "Local test harness: automated submission permitted for verification.",
        policy,
        requires_approval=False,
    )
