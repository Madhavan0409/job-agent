# Job sources: what is integrated, what is not

Status legend:

- **INTEGRATED (live)** - the retrieval worked against the real service in this environment.
- **ADAPTER (fixture-tested)** - code and tests exist, but live retrieval was not verified here.
- **CONFIGURED** - the adapter exists but needs a free API key from you.
- **LINK-OUT ONLY** - no permitted automated access; the app generates a normal search URL.
- **NOT INTEGRATED** - a public path may exist, but nothing is enabled until it is tested.
- **UNAVAILABLE** - no public API for this use, or access requires a partner agreement.

The rule is simple: a source is never reported as searched when the request failed.

## A. Employer career pages

| Source | Status | Notes |
|---|---|---|
| Employer career sites | INTEGRATED | The company registry probes public careers paths, follows same-origin links, respects robots.txt and records failures. |
| Official job/company pages for interview research | INTEGRATED | Fetched only when you supply a URL; same-origin, public HTML, max 4 pages, 500 KB, 10 s. |

## B. Applicant tracking systems

| ATS | Status | Public endpoint used | Notes |
|---|---|---|---|
| Greenhouse | ADAPTER (fixture-tested) | `boards-api.greenhouse.io/v1/boards/{token}/jobs` | Public board API. |
| Lever | ADAPTER (fixture-tested) | `api.lever.co/v0/postings/{token}` | Public board API. |
| Ashby | ADAPTER (fixture-tested) | `api.ashbyhq.com/posting-api/job-board/{token}` | Public posting API. |
| SmartRecruiters | ADAPTER (fixture-tested) | `api.smartrecruiters.com/v1/companies/{token}/postings` | Paginated public API. |
| Workable | ADAPTER (fixture-tested) | `apply.workable.com/api/v1/widget/accounts/{token}` | Public widget API. |
| Workday | NOT INTEGRATED | Per-tenant CXS endpoint (`/{tenant}/{site}/jobs`) | Host, tenant and site differ per employer; no tenant was verified here, so it is not enabled. |
| iCIMS | NOT INTEGRATED | Per-employer career site | No single public unauthenticated API. |
| Oracle Recruiting | NOT INTEGRATED | Per-tenant Oracle Cloud site | Requires tenant-specific endpoints. |
| SAP SuccessFactors | NOT INTEGRATED | Per-tenant career site | Requires tenant-specific endpoints; often OData with auth. |

## C. Job portals

| Portal | Status | Reason |
|---|---|---|
| LinkedIn Jobs | LINK-OUT ONLY | Jobs API is partner/enterprise only; scraping violates the terms. |
| Indeed | LINK-OUT ONLY | Publisher API requires approval; scraping violates the terms. |
| Naukri | LINK-OUT ONLY | No public search API; scraping violates the terms. |
| Internshala | LINK-OUT ONLY | No public API; login-gated. |
| Wellfound | LINK-OUT ONLY | No public API; login-gated. |
| Cutshort | LINK-OUT ONLY | No public API; login-gated. |
| foundit (Monster) | LINK-OUT ONLY | Partner APIs only. |
| Shine | LINK-OUT ONLY | No public API. |
| Glassdoor | LINK-OUT ONLY | No public jobs API; login walls; scraping prohibited. |
| Hirist | LINK-OUT ONLY | No public API. |
| Instahyre | LINK-OUT ONLY | No public API; login-gated. |
| Freshersworld | LINK-OUT ONLY | No public API. |
| Unstop | LINK-OUT ONLY | No public API; login-gated. |

Link-out means the dashboard builds a normal human search URL. The app does not fetch, log in to, or automate these sites.

## D. Search APIs

| API | Status | Free tier / auth | Notes |
|---|---|---|---|
| Adzuna | INTEGRATED (live, with your key) | Free developer key: `ADZUNA_APP_ID`, `ADZUNA_APP_KEY` | India country code and city queries; paginated. 150 listings retrieved for one AI Engineer / Bengaluru search. Free quota is limited (about 25 calls/day), so pages are capped. Commercial use needs their terms. |
| Jooble | INTEGRATED (live, with your key) | Free key: `JOOBLE_API_KEY` | POST search; paginated. City queries with no results fall back to India-wide once. Free quota is about 100 calls/day. |
| Brave Search API | NOT INTEGRATED | Key, free tier with limits | Could add India-wide discovery; not enabled until tested. |
| SearXNG (self-hosted) | NOT INTEGRATED HERE | No key; set `SEARXNG_URL` to your instance | Free metasearch. The adapter is implemented and tested with fixtures; no instance was configured in this environment, so it reports "not configured" rather than claiming a search. |
| Tavily | NOT INTEGRATED | Key, tiered plans | General web search; not a job source by itself. |
| Google Programmable Search | NOT INTEGRATED | Key + search engine id, limited free quota | Could target career pages; not enabled until tested. |

Without a key, Adzuna and Jooble are reported as *credentials missing* in Source health, never as an empty success.

## E. Interview intelligence

| Source | Status | How it is used |
|---|---|---|
| Company-owned pages | INTEGRATED (when you supply a URL) | Statements that the company publishes can be labelled VERIFIED. |
| Public interview blogs | Supported via the fetcher | Fetched only when robots.txt allows; stored as REPORTED. |
| Reddit | Manual link / paste | Public JSON exists, but automated access is restricted; the app generates a search link and accepts pasted text. |
| Glassdoor | Manual link / paste | Login walls and prohibited scraping. |
| Technical communities, candidate discussions | Manual link / paste | Same policy. |

Interview questions are always classified:

- **VERIFIED** - published by the company itself, with the source URL.
- **REPORTED** - from material you supplied or a legally fetched public page; not company-endorsed.
- **PREDICTED** - generated practice from the role, JD and curriculum; never presented as asked.

## F. Free job feeds

| Feed | Status |
|---|---|
| Jobicy API | INTEGRATED (live) |
| Himalayas API | INTEGRATED (live) |
| Arbeitnow API | INTEGRATED (live) |
| We Work Remotely RSS | INTEGRATED (live) |
| Custom RSS | INTEGRATED (configured by you) |
| Remotive API | Blocked by robots.txt in this environment; the API source is disabled and reported as a failure if enabled |
| Remotive RSS (`/remote-jobs/feed`) | INTEGRATED (live) — not blocked by robots.txt |
| Custom company/board RSS feeds | INTEGRATED (live) — each feed is probed separately; failures are reported per feed |

Check your own configuration any time with `python -m app.cli sources --probe`.

## G. Authorised accounts

| Source | Status | Notes |
|---|---|---|
| Gmail | AUTHORISED_OAUTH_AVAILABLE | Google OAuth 2.0 with PKCE and the read-only `gmail.readonly` scope. Optional; implemented and mock-tested, live use needs `GOOGLE_CLIENT_ID`. Tokens are stored outside Git in `%LOCALAPPDATA%\job-agent`. The app cannot send, delete or modify mail. |
