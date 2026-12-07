# Recruitment intelligence: audit and plan

Working branch: `feature/recruitment-intelligence` (from `main`).

## Audit: actual bugs found

1. **Degree handling ignores MCA status.** `score_education()` returns 1.0 when
   "MCA" appears anywhere, even for "MCA completed required" or "MCA only".
   The candidate is *pursuing* MCA, so this silently claims a qualification.
2. **Degree restrictions are under-detected.** `DEGREE_STRICT_PATTERNS` only
   matches a few phrasings; "B.E only", "BE/BTech only", "B.Tech (CSE) only"
   and "engineering graduates only" pass, and a CS/IT branch mention gives
   0.95 even when the degree branch excludes computer applications.
3. **Preferred experience is treated as required.** "3+ years preferred" in a
   fresher-friendly JD creates a hard rejection because every sentence is
   scanned for years.
4. **"AI" anywhere in a title is enough for 0.8 relevance.** "AI Content
   Writer", "AI Sales Executive" and similar non-technical titles pass the
   relevance gate.
5. **Feed re-observation is recorded as full verification.** `upsert_job()`
   sets `verification_status = "verified"` when a listing is merely *seen in a
   feed*, so the dashboard's "verified jobs" count mixes secondary sources
   with official pages.
6. **Duplicate detection is exact-string only.** Company + title must match
   case-insensitively; "AI Engineer - Bengaluru" and "AI Engineer" are stored
   twice, and external IDs are not used.
7. **Deadlines are checked only at insert.** A job whose deadline passes while
   stored stays "active" and is reported until `expire_stale` runs.
8. **`parse_experience_years` newline split is dead code** after
   `normalize()` collapses newlines, so multi-line requirement blocks are
   parsed as one sentence.
9. **Score band thresholds are hardcoded** (85/70) instead of using
   `preferences.daily.min_score_to_*`, so a configured threshold is ignored.
10. **No eligibility verdict beyond `eligible/needs_review/rejected`**, so the
    report cannot distinguish "qualifies" from "check this criterion".

## Plan

- `app/domain/requirements.py`: deterministic extraction of degree, branch,
  batch, CGPA/percentage, backlogs, age, experience (required vs preferred),
  bond, fee, salary, deadline, selection steps, documents, skills.
- `app/domain/eligibility.py`: three-verdict engine with hard vs soft checks
  and explicit reasons (MCA pursuing vs completed, BCA acceptance, batches).
- `app/domain/scoring.py`: fix bugs 1â€“4, 9; add verdict, requirements and
  missing-required-skill reporting; score version `v2`.
- `app/domain/text.py`: fix experience parsing (preferred clauses, newlines),
  add required/preferred segmentation helpers.
- `app/discovery/service.py`: truthful verification levels, better dedupe
  (normalised title, location, external id), deadline expiry on refresh.
- `app/recruitment/`: role expansion, location rules, company registry,
  ATS adapters (Greenhouse, Lever, Ashby, SmartRecruiters, Workable),
  optional Adzuna/Jooble adapters, orchestration, markdown report.
- DB: additive columns on `discovered_jobs`, new `companies` and
  `search_runs` tables, idempotent migration `v2`.
- UI/API/CLI: `/search` page with filters and source health, JSON API,
  `python -m app.cli search`.
- Tests for every layer plus an offline end-to-end search, then a live dry run.

## Status: implemented

All ten audited bugs are fixed on this branch. The new capability lives in
`app/recruitment/` and `app/domain/requirements.py` + `eligibility.py`; the
existing weighted scoring (30/15/15/20/10/10) is preserved and extended with
verdict, reasons, checks and structured requirements.

Delivered:

- Free-form request parsing (`app/recruitment/query.py`) with dynamic title
  expansion from `config/preferences.yaml`, location rules, freshness,
  employment type, work mode, salary floor and job limit.
- Structured requirement extraction with evidence and an explicit
  `unverified`/`not disclosed` status.
- Three-verdict eligibility engine: `ELIGIBLE`,
  `POTENTIALLY ELIGIBLE — VERIFY`, `NOT ELIGIBLE`, with per-criterion reasons.
- Truthful verification levels: `official`, `public_api`, `secondary`,
  `unverified`; feed sightings are no longer called verified.
- Employer discovery from real job URLs, careers pages and ATS links found on
  listing pages; ATS adapters for Greenhouse, Lever, Ashby, SmartRecruiters
  and Workable.
- Optional key-gated Adzuna and Jooble adapters for India/city search.
- Additive DB migration v2 (`companies`, `search_runs`, verification and
  eligibility columns); no destructive changes.
- Markdown report with groups A–F, 23 fields per job, source health and
  manual search links; dashboard page, JSON API, CLI command and per-job
  prepare/approve/mark-applied/save/reject actions.
- Tests: 127 passing, including requirement extraction, eligibility verdicts,
  ATS adapters, report grouping, scoring regressions, source adapters, search
  service and search API.

## Live dry runs (7 Dec 2026)

These are real runs with no submit step and no credentials for Adzuna/Jooble:

| Request | Feed results | Suitable roles | Notes |
|---|---|---|---|
| AI Engineer / Bengaluru / fresher–2 yrs | 403 retrieved | 0 | Remotive robots-blocked; Adzuna/Jooble without keys; feeds are remote/global |
| Data Analyst / Bengaluru / fresher–2 yrs | 403 retrieved | 0 | Same source limits |
| Python Developer / Bengaluru / fresher–2 yrs | 403 retrieved | 0 | Same source limits; one remote Data Engineer listing correctly rejected as off-role/off-location |

The zero counts are real, not a build failure: the free feeds contain no
Bengaluru fresher AI/Data/Python roles on that date, and the two India-capable
APIs need free keys. The report states this and still emits manual search
links for Naukri, LinkedIn, Indeed, Internshala and Wellfound.

## Known limitations

- Company/ATS discovery needs a visible apply or ATS link on a listing page;
  aggregators that hide it produce an honest "no ATS board link found" row.
- `robots.txt` blocks Remotive's API from this network; the source is reported
  as failed rather than as an empty success.
- Adzuna and Jooble are implemented and tested but untested live here because
  no keys were provided.
- Manual sites are never scraped; the agent produces search URLs only.
