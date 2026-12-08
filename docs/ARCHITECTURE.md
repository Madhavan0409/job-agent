# Architecture

The agent is a single Python process with three surfaces: a CLI, a local FastAPI dashboard, and a Playwright browser worker. SQLite is the source of truth. Everything is designed to work offline except discovery and verification, which call free public feeds.

## 1. Component map

```text
                    ┌─────────────────────────────┐
                    │  config/*.yaml + .env        │
                    │  profile, preferences,       │
                    │  sources, runtime flags      │
                    └──────────────┬──────────────┘
                                   │
   ┌───────────────┐    ┌──────────▼──────────┐    ┌─────────────────┐
   │ CLI           │───▶│ pipeline.py         │◀───│ FastAPI routes  │
   │ app/cli.py    │    │ daily orchestration │    │ app/api/        │
   └───────────────┘    └───┬──────┬──────┬───┘    └────────┬────────┘
                            │      │      │                 │
             ┌──────────────▼─┐ ┌──▼────┐ ┌▼──────────────┐ │
             │ discovery/     │ │domain/│ │materials/     │ │
             │ feeds, JSON-LD │ │score  │ │resume, letter │ │
             │ verify, links  │ │match  │ │answers, truth │ │
             └───────┬────────┘ └──┬────┘ └───────┬───────┘ │
                     │             │              │         │
                     └─────────────┴──────┬───────┴─────────┘
                                          │
                              ┌───────────▼───────────┐
                              │ apply/                │
                              │ policy + Playwright   │
                              │ form adapter + runner │
                              └───────────┬───────────┘
                                          │
                              ┌───────────▼───────────┐
                              │ tracking/             │
                              │ status machine,       │
                              │ approvals, reports    │
                              └───────────┬───────────┘
                                          │
                              ┌───────────▼───────────┐
                              │ SQLite + files        │
                              │ %LOCALAPPDATA%\job-   │
                              │ agent                 │
                              └───────────────────────┘
```

### Module responsibilities

| Module | Responsibility |
|---|---|
| `app/config.py` | Loads `.env` and YAML, resolves the data directory, exposes `Settings` and `preference()`. Live submission is effective only when env **and** YAML agree. |
| `app/db/base.py` | Engine, session factory, migration runner, health check. SQLite by default; PostgreSQL URL accepted. |
| `app/db/models.py` | Ten tables, status constants, allowed transitions. |
| `app/domain/profile.py` | Loads `profile.yaml`, flattens skills, syncs a `candidate_profiles` row. |
| `app/domain/scoring.py` | Pure scoring: hard blockers, six weighted components, reasons, matched skills/projects, band. |
| `app/domain/matching.py` | Scores active jobs into `job_match_scores`; optional LLM extraction. |
| `app/domain/text.py` | Normalisation, synonyms, experience parsing, HTML-to-text helpers. |
| `app/domain/llm.py` | Ollama client with timeout, RAM guard, circuit breaker; returns `unavailable` instead of raising. |
| `app/discovery/*` | Feed fetchers, JSON-LD parser, robots-aware URL import, HTTP verification, manual search links, upsert/dedupe. |
| `app/materials/*` | HTML resume/cover templates, PDF via Chromium, DOCX via python-docx, answer builder, truthfulness checker, package Markdown. |
| `app/apply/policy.py` | `decide_workflow()`: policy + live flags + eligibility + verification + score. |
| `app/apply/adapters/generic_form.py` | Playwright form filler: label classification, file upload, dry-run, CAPTCHA/login/closed/CAPTCHA detection, confirmation detection. |
| `app/apply/runner.py` | Combines answers + human-approved answers, calls the adapter, records evidence, creates approvals. |
| `app/tracking/service.py` | State machine, submission evidence, approvals, audit log, dashboard stats. |
| `app/tracking/reports.py` | Daily Markdown report, optional SMTP. |
| `app/pipeline.py` | Six-step daily run with per-job transactions. |
| `app/api/*` | Dashboard, JSON endpoints, local-only guard, ATS harness. |
| `app/recruitment/*` | Free-form request parsing and title expansion, employer/ATS discovery, Greenhouse/Lever/Ashby/SmartRecruiters/Workable adapters, A–F report, search orchestration. Mounted at `/search`. |
| `app/coach/*` | Additive interview coach: 16 tables in the same database, authored curriculum, rubric scoring, sandboxed exercise runner, evidence-labelled company research, plans built from `discovered_jobs` / `job_applications`. Mounted at `/coach`. |
| `app/demo.py` | Labelled fixture listings and the local harness job. |

## 2. Daily pipeline

`pipeline.run_daily()` writes an `agent_runs` row before doing anything, so failures are visible.

1. **Load profile** — parse `profile.yaml`, sync `candidate_profiles`.
2. **Discover** — for each enabled source: fetch, parse, canonicalise URL, upsert. Dedupe uses SHA-256 of the canonical URL. Existing rows update `last_seen_at`; missing rows are not deleted.
3. **Expire** — deactivate jobs not seen for `daily.stale_days` (45). Verified jobs become `expired`.
4. **Score** — score every active job that has no score for the current profile/version. Persist components, reasons, blockers, matched skills/projects, eligibility, band.
5. **Verify top N** — deep-check the strongest candidates only (politeness). Examples: HTTP 404/410, closed phrases, expired schema validity, redirects to home pages.
6. **Prepare up to target** — select active, scored, eligible, un-applied jobs with score ≥ `min_score_to_prepare` (70). For each:
   - decide workflow;
   - create `job_applications` (`matched`);
   - generate materials;
   - transition to `prepared`;
   - create approvals for every missing/unsafe answer;
   - if auto-submit is allowed **and** the run is live, fill/submit;
   - otherwise route to `awaiting_approval` or `ready_for_manual`.
7. **Report** — write `documents/reports/daily-YYYY-MM-DD[-dry].md`, update the run, optionally email.

Each job runs inside a savepoint. A failure is logged and counted, and the savepoint is rolled back so a half-written application cannot persist; the rest of the run continues. The target is a ceiling, never a quota to fake.

## 3. Database schema

All tables include `created_at`/`updated_at` where useful.

| Table | Purpose |
|---|---|
| `candidate_profiles` | Snapshot of the YAML profile (name, email, location, skills JSON, projects JSON, links, answers). |
| `discovered_jobs` | One row per canonical URL. Title, company, location, remote flag, salary text, description, tags, source, verification status/note, HTTP status, posted/first-seen/last-seen, active flag. |
| `job_sources` | Feed/API registry with enabled state, last run, counts, last error. |
| `job_match_scores` | One score per job/profile/version: six components, total, band, eligibility, matched skills/projects, blockers, reasons, model. |
| `resume_versions` | Generated documents: kind (`resume`, `cover_letter`, `package`), path, extracted text, skills highlighted, truthfulness status/notes. |
| `job_applications` | Workflow, status, match score, resume/cover IDs, attempts, confirmation reference/text, paused state, last error, interview time, status history. Unique per job/profile. |
| `application_approvals` | Human questions: `kind` (`submit`, `answer`, `verification`, `confirm`), field, proposed answer, status, decision, note, who/when. |
| `application_logs` | Append-only audit trail: level, event, message, metadata. No credentials. |
| `recruiter_followups` | Optional follow-up reminders per application. |
| `agent_runs` | Run type, dry/live, status, stats JSON, report path, error, duration. |
| `companies` | Employers discovered from real job URLs, careers pages or ATS links; domain, careers URL, ATS type/token, status and last probe. |
| `search_runs` | Free-form search request, parsed filters, counts, source-health rows and report path. |
| `coach_*` (16 tables) | Curriculum topics/questions/exercises, study progress, revision queue, mock sessions/answers, weak topics, company evidence, role prep plans, job plans and 14-day history. Additive; existing agent tables are untouched. |

### Status machine

```text
discovered → verified → matched → prepared
                                  ├─→ awaiting_approval ─→ prepared / ready_for_manual / rejected
                                  ├─→ awaiting_human_verification ─→ prepared / ready_for_manual
                                  └─→ ready_for_manual ─→ submitted ─→ submission_confirmed
                                                                  └─→ interview_scheduled
submitted ─→ failed / interview_scheduled
prepared / matched → failed
rejected → prepared        (human re-opens)
failed   → prepared / rejected
```

`submitted` is only reachable with evidence (`record_submission(evidence=True)`) or an explicit human confirmation. `submission_confirmed` is always a human/portal confirmation.

## 4. Scoring contract

`score_job()` is pure and deterministic. It always returns:

- `total` 0–100
- `band`: `high_match` / `approval_required` / `below_threshold`
- `eligibility`: `eligible` / `needs_review` / `rejected` (legacy dashboard view)
- `verdict`: `ELIGIBLE` / `POTENTIALLY ELIGIBLE — VERIFY` / `NOT ELIGIBLE` / `INSUFFICIENT INFORMATION`
- `sub_scores`: named eligibility, technical, experience, location and overall scores
- `eligibility_reasons` and `eligibility_checks`: per-criterion evidence
- `requirements`: the extracted structured requirements
- `blockers`: hard reasons
- `reasons`: positive/negative explanations
- `matched_skills`, `matched_projects`

Hard blockers include: senior/lead/principal titles, experience requirement above the profile, unpaid roles, foreign-only remote roles, explicit “B.Tech only” requirements, and no role relevance at all. A blocker sets `eligibility=rejected`; the pipeline never prepares rejected jobs.

Weights live in `config/preferences.yaml` and must sum to 1.0 (a test enforces this). The LLM is only allowed to enrich extracted fields before scoring; it cannot add skills to the candidate or remove a blocker.

## 5. Application workflow

`decide_workflow(url, score, eligibility, verification, settings)`:

1. Resolve the longest matching domain policy; unknown domains use `manual_only`.
2. `manual_only` → manual handoff.
3. `assisted` → browser opens, human completes verification/login; no auto-submit.
4. `automated` → require:
   - local harness, or live submission enabled **and** domain authorised;
   - eligibility not rejected;
   - verification `verified`;
   - score ≥ threshold (85).
5. Only then may the adapter click Submit.

The generic adapter:

- classifies fields by `name`, `id`, `aria-label`, `placeholder`, `<label for>`, ancestor label, and preceding label;
- fills text/email/tel/number/url/textarea/select/checkbox/radio;
- uploads the generated resume;
- stops on CAPTCHA/login/closed page markers;
- in dry-run, fills and screenshots but never clicks Submit;
- after Submit, polls for confirmation text/URL for 15 seconds and extracts a reference;
- returns a structured `FillResult` with status, filled fields, unknown fields, screenshot, final URL, confirmation evidence.

The runner merges human-approved answers from `application.paused_state["approved_answers"]` into the next attempt. CAPTCHA/login pauses preserve those answers.

## 6. Documents and truthfulness

Materials are rendered from `profile.yaml` only:

- `resume.html` → print-quality HTML → PDF via Chromium → DOCX via python-docx.
- `cover_letter.html` → same.
- `package.md.j2` → human-readable application package with score, workflow, link, answers and warnings.

`check_material()` scans generated text for:

- claimed years > profile years;
- invented percentage metrics and large user/customer counts;
- email addresses that are not the profile’s;
- phone numbers when the profile has none;
- “experienced” language for a fresher (warning).

The report status (`pass`/`warn`/`fail`) and notes are stored on `resume_versions`, and the dashboard surfaces them.

## 7. Data locations

| Data | Default location |
|---|---|
| SQLite DB | `%LOCALAPPDATA%\job-agent\job-agent.db` (override `DATABASE_URL`) |
| Generated documents | `%LOCALAPPDATA%\job-agent\documents\job_<id>_<company>\` |
| Daily reports | `%LOCALAPPDATA%\job-agent\documents\reports\` |
| Screenshots | `%LOCALAPPDATA%\job-agent\screenshots\` |
| Logs | `%LOCALAPPDATA%\job-agent\logs\agent.log` |
| Browser profiles | `%LOCALAPPDATA%\job-agent\browser\` |

Nothing runtime-related is inside the repository. `.gitignore` also blocks `.env`, databases, PDFs, DOCX and logs as a second line of defence.

## 8. Design trade-offs

- **SQLite over Postgres** — zero setup and zero cost; the schema is portable if a server is needed later.
- **Deterministic scoring over embeddings** — explainable and testable on 8 GB RAM. Embeddings would add a model download and opaque decisions.
- **Local LLM optional** — the app must not fail when Ollama is missing or slow.
- **Manual links over scraping** — respects platform terms; the cost is coverage.
- **Local-only dashboard** — it can read personal documents and approve applications, so network exposure is off by default.
- **Generic form adapter over per-ATS integrations** — one tested adapter covers simple forms; complex ATS flows deliberately fall back to a human.
