"""Portal capability registry.

This records what is actually possible for each portal, not what a login
page suggests. Only entries with an official, permitted retrieval method can
ever be marked available; everything else stays manual-assisted or
unsupported. No credentials are stored here.
"""

from __future__ import annotations

from dataclasses import dataclass

OFFICIAL_API_AVAILABLE = "OFFICIAL_API_AVAILABLE"
AUTHORISED_OAUTH_AVAILABLE = "AUTHORISED_OAUTH_AVAILABLE"
PUBLIC_ACCESS_AVAILABLE = "PUBLIC_ACCESS_AVAILABLE"
USER_EXPORT_SUPPORTED = "USER_EXPORT_SUPPORTED"
MANUAL_ASSISTED_ACCESS = "MANUAL_ASSISTED_ACCESS"
NOT_SUPPORTED = "NOT_SUPPORTED"

STATUSES = (
    OFFICIAL_API_AVAILABLE,
    AUTHORISED_OAUTH_AVAILABLE,
    PUBLIC_ACCESS_AVAILABLE,
    USER_EXPORT_SUPPORTED,
    MANUAL_ASSISTED_ACCESS,
    NOT_SUPPORTED,
)


@dataclass(frozen=True)
class PortalCapability:
    key: str
    name: str
    status: str
    oauth: bool = False
    public_listings: bool = False
    export: bool = False
    notes: str = ""
    docs: str = ""


PORTALS: list[PortalCapability] = [
    PortalCapability(
        "linkedin", "LinkedIn", MANUAL_ASSISTED_ACCESS,
        notes="Jobs API is partner/enterprise only. Scraping and automated applications violate the terms. Use manual search links.",
    ),
    PortalCapability(
        "naukri", "Naukri", MANUAL_ASSISTED_ACCESS,
        notes="No public search API. Login walls and automated-access restrictions. Manual search and paste only.",
    ),
    PortalCapability(
        "indeed", "Indeed", MANUAL_ASSISTED_ACCESS,
        notes="Publisher/partner API requires approval. Public scraping is not permitted. Manual search links only.",
    ),
    PortalCapability(
        "glassdoor", "Glassdoor", MANUAL_ASSISTED_ACCESS,
        notes="No public jobs API; login walls; scraping prohibited. Interview reports can be pasted manually as REPORTED.",
    ),
    PortalCapability(
        "internshala", "Internshala", MANUAL_ASSISTED_ACCESS,
        notes="No public API; account-gated. Manual search links.",
    ),
    PortalCapability(
        "wellfound", "Wellfound", MANUAL_ASSISTED_ACCESS,
        notes="No public API; account-gated. Manual search links.",
    ),
    PortalCapability(
        "cutshort", "Cutshort", MANUAL_ASSISTED_ACCESS,
        notes="No public API; account-gated. Manual search links.",
    ),
    PortalCapability(
        "foundit", "Foundit (Monster)", MANUAL_ASSISTED_ACCESS,
        notes="Partner APIs only. Manual search links.",
    ),
    PortalCapability(
        "shine", "Shine", MANUAL_ASSISTED_ACCESS,
        notes="No public API. Manual search links.",
    ),
    PortalCapability(
        "hirist", "Hirist", MANUAL_ASSISTED_ACCESS,
        notes="No public API. Manual search links.",
    ),
    PortalCapability(
        "instahyre", "Instahyre", MANUAL_ASSISTED_ACCESS,
        notes="No public API; account-gated. Manual search links.",
    ),
    PortalCapability(
        "freshersworld", "Freshersworld", MANUAL_ASSISTED_ACCESS,
        notes="No public API. Manual search links.",
    ),
    PortalCapability(
        "unstop", "Unstop", MANUAL_ASSISTED_ACCESS,
        notes="No public API; account-gated. Manual search links.",
    ),
    PortalCapability(
        "adzuna", "Adzuna", OFFICIAL_API_AVAILABLE,
        notes="Official search API with a free developer key (ADZUNA_APP_ID, ADZUNA_APP_KEY). Supports India and city queries.",
        docs="https://developer.adzuna.com/",
    ),
    PortalCapability(
        "jooble", "Jooble", OFFICIAL_API_AVAILABLE,
        notes="Official search API with a free key (JOOBLE_API_KEY).",
        docs="https://jooble.org/api/about",
    ),
    PortalCapability(
        "gmail", "Gmail", AUTHORISED_OAUTH_AVAILABLE,
        oauth=True,
        notes="Google OAuth 2.0 with PKCE and the read-only gmail.readonly scope. Optional; you can disconnect and revoke at any time.",
        docs="https://developers.google.com/gmail/api/auth/scopes",
    ),
    PortalCapability(
        "greenhouse", "Greenhouse", PUBLIC_ACCESS_AVAILABLE,
        public_listings=True,
        notes="Public board API. Adapter implemented and fixture-tested.",
    ),
    PortalCapability(
        "lever", "Lever", PUBLIC_ACCESS_AVAILABLE,
        public_listings=True,
        notes="Public postings API. Adapter implemented and fixture-tested.",
    ),
    PortalCapability(
        "ashby", "Ashby", PUBLIC_ACCESS_AVAILABLE,
        public_listings=True,
        notes="Public job-board API. Adapter implemented and fixture-tested.",
    ),
    PortalCapability(
        "smartrecruiters", "SmartRecruiters", PUBLIC_ACCESS_AVAILABLE,
        public_listings=True,
        notes="Public postings API. Adapter implemented and fixture-tested.",
    ),
    PortalCapability(
        "workable", "Workable", PUBLIC_ACCESS_AVAILABLE,
        public_listings=True,
        notes="Public widget API. Adapter implemented and fixture-tested.",
    ),
    PortalCapability(
        "workday", "Workday", NOT_SUPPORTED,
        notes="Per-tenant CXS endpoint; no tenant verified here, so it is not enabled.",
    ),
    PortalCapability(
        "icims", "iCIMS", NOT_SUPPORTED,
        notes="Per-employer career site; no single public unauthenticated API.",
    ),
    PortalCapability(
        "oracle", "Oracle Recruiting", NOT_SUPPORTED,
        notes="Tenant-specific Oracle Cloud endpoints.",
    ),
    PortalCapability(
        "successfactors", "SAP SuccessFactors", NOT_SUPPORTED,
        notes="Tenant-specific career sites, often with authenticated OData.",
    ),
    PortalCapability(
        "reddit", "Reddit", MANUAL_ASSISTED_ACCESS,
        notes="Public JSON exists but automated access is restricted. The app generates search links and accepts pasted text.",
    ),
]

BY_KEY = {portal.key: portal for portal in PORTALS}


def summary() -> dict[str, int]:
    counts = {status: 0 for status in STATUSES}
    for portal in PORTALS:
        counts[portal.status] = counts.get(portal.status, 0) + 1
    return counts
