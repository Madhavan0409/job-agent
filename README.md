# Job Application Agent + Interview Coach

**A free-first, local AI job-search and interview-preparation agent for a Bengaluru fresher.** It discovers public listings, rejects the ones that do not fit, scores the rest against a verified profile, drafts a tailored resume and cover letter, keeps a human in control of every submission, and coaches you for the interview afterwards.

Built for **Madhavan C** — BCA graduate, MCA (distance), Generative AI / Python / data projects — and designed to run on a normal Windows laptop with no paid APIs.

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-local%20dashboard-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![SQLite](https://img.shields.io/badge/SQLite-zero%20setup-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Playwright](https://img.shields.io/badge/Playwright-Chromium-2EAD33?logo=playwright&logoColor=white)](https://playwright.dev/)
[![Ollama](https://img.shields.io/badge/Ollama-optional-000000)](https://ollama.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![Dashboard](docs/screenshots/dashboard.png)

---

## Why this exists

Applying at volume is a data problem wrapped in a trust problem. Most “AI apply” tools either spray applications at jobs the candidate cannot do, or they break platform rules to automate sites that explicitly forbid it.

This agent takes the opposite position:

- **It would rather report 0 applications than invent 25.** The daily target is 25 *quality* applications. When fewer suitable roles exist, the report says the real number.
- **It never invents a skill, employer, metric, phone number, or eligibility fact.** Materials are assembled from `config/profile.yaml`; a truthfulness checker flags anything that looks embellished.
- **It never bypasses a CAPTCHA, login wall, OTP, MFA, anti-bot check, rate limit, or platform policy.** Naukri, LinkedIn, Indeed, Internshala and Wellfound are link-out only.
- **“Submitted” requires evidence.** A clicked Submit button is not a submission. The agent needs confirmation text/URL, or a human confirming it.
- **It runs locally.** SQLite, local files, local Ollama. No account, no subscription, no third-party browser service.

---

## What it does

| Stage | Behaviour |
|---|---|
| **Discover** | Pulls free public APIs/RSS (Remotive RSS, Jobicy, Himalayas, Arbeitnow, We Work Remotely, custom RSS) plus optional key-gated Adzuna and Jooble searches. Discovers employers from real job URLs, ATS boards and listing-page apply links. Deduplicates by URL, external id and normalised employer/title/location. |
| **Verify** | Deep-checks top candidates: HTTP status, redirects, closed/expired text, schema.org `JobPosting` data, robots.txt-aware import. Feed-only sightings stay `secondary`; ATS boards are `official`; a fetched page is `page_checked`. |
| **Score** | Deterministic, explainable score with hard eligibility blockers. Optional local LLM enriches extraction — it never overrides a blocker. |
| **Prepare** | Tailored resume (PDF + DOCX + HTML), cover letter (PDF + DOCX), application package Markdown, and a structured answer sheet. |
| **Decide** | Per-domain policy. Default is `manual_only`. Auto-submit needs score ≥ 85, verified listing, eligible candidate, known truthful answers, enabled live mode, and an explicitly authorised domain. |
| **Track** | Ten tracking tables (plus sixteen coach tables), a status machine, approval queue, audit log, daily Markdown report, optional SMTP summary. |
| **Hand off** | Pre-filled search links for platforms that forbid automation; a package and checklist for the rest. |

### Recruitment intelligence (free-form search)

`POST /search` (or `python -m app.cli search "AI Engineer / Bengaluru / Fresher-2 yrs / Internship + Full-time / All / Paid"`) runs a complete research pass:

1. **Parses the request**: role, city, experience band, internship/full-time, work mode, minimum salary and freshness. Unknown fields keep safe defaults.
2. **Expands titles dynamically** from `config/preferences.yaml` role families plus seniority/role modifiers. No employer or role list is hardcoded.
3. **Queries several sources in parallel by design**: public feeds, Adzuna/Jooble when keys are configured, ATS job URLs, and up to eight real listing pages for employer/ATS links. Every attempt gets a source-health row; a blocked or credential-less source is a failure, never a silent success.
4. **Extracts requirements with evidence** (`app/domain/requirements.py`): degrees, branches, batches, experience range, marks, backlogs, age, bond, fee, salary, deadline, work mode, selection steps, documents, required vs preferred skills, and MCA completed vs pursuing.
5. **Returns one of four verdicts**: `ELIGIBLE`, `POTENTIALLY ELIGIBLE - VERIFY` (unknown or ambiguous criteria), `NOT ELIGIBLE` (a disclosed hard requirement fails), `INSUFFICIENT INFORMATION` (no usable description or requirements). Preference mismatches are notes, not legal rejections. Each job also reports named eligibility, technical, experience and location scores alongside the overall score.
6. **Groups results A–F**: eligible fresher roles, paid internships, potentially eligible, experience-required, upcoming/walk-ins, not eligible. Every job shows 23 fields, including first discovered, last verified, posting date, deadline and official URL.
7. **Prepares drafts only**: resume, cover letter, answers, missing-information list and the approval queue. A search run is always a dry run; nothing is submitted.

Deduplication uses official URL hash, external id, normalised employer+title+location, and same-domain title matching. A listing whose deadline passed or that has not been seen for 45 days is deactivated before the report is built.

### Search dashboard

![Recruitment search dashboard](docs/screenshots/search.png)

*Captured from the running app with the bundled demo dataset
(`python -m app.cli seed-demo`). The header marks it `DRY RUN`; every job is
labelled as demo/fixture data. See [Limitations](#limitations) for the live
feed results on the same build.*


### Screenshots

| Jobs | A single job |
|---|---|
| ![Jobs](docs/screenshots/jobs.png) | ![Job detail](docs/screenshots/job-detail.png) |

| Applications | Local ATS harness |
|---|---|
| ![Applications](docs/screenshots/applications.png) | ![Harness](docs/screenshots/ats-harness.png) |

The screenshots come from the project running locally. Listings marked `(demo)` / `demo` are **synthetic fixtures**, included to exercise scoring and materials. They are not real openings. The live discovery numbers are reported separately below.

---

## Interview Coach

The same app also coaches you for the interviews that follow an application. It
is a separate module (`app/coach/`) sharing the agent's SQLite database, so a
job the agent discovered can become a preparation plan without any copy-paste.

![Coach dashboard](docs/screenshots/coach-dashboard.png)

- **566 authored topics across 37 tracks** (languages, CS fundamentals,
  frontend, mobile, data, ML, deep learning, NLP, computer vision, GenAI,
  agents, data engineering, cloud/DevOps, security, system design, testing,
  behavioural/HR). Each topic has an explanation,
  key points, interviewer expectations, common misconceptions, three answer
  levels (simple / interview-ready / advanced) and follow-ups.
- **8,466 questions**: 48 hand-written bank questions, nine grounded study
  variants per topic (define, checklist, misconception, scenario, expectation,
  failure modes, compare, debug, prerequisite link), and 3,159 applied
  Scenario Lab items. Each has three answer levels, must-mention points and
  follow-ups.
- **Scenario Lab**: 3,159 applied, multi-constraint problems (incidents,
  designs, trade-offs, stakeholder explanations, verification plans, track
  capstones, plus hand-written anchors) with rubric points, model answers and
  follow-ups. An **Applied scenario interview** format uses them in mocks.
  They are practice scenarios, never claimed as company-asked questions.
- **Labs**: a separate hands-on area with DSA implementation labs (what/why/how,
  trace tables, Python + C++ + Java side by side, interview prompts) and
  aptitude notes plus graded multiple-choice drills. Python runs in the sandbox;
  C++ and Java are shown for review.
- **Mentor**: an interactive lesson for every concept - introduction, architecture, core skeleton, complete implementation, line notes, expected output, task, common errors, modifications, independent challenge and interview questions. The lesson advances only when your code runs or your explanation scores; the last unfinished lesson resumes automatically.
- **Answer scoring** on a fixed rubric — technical 35%, conceptual 20%,
  practical 20%, clarity 15%, structure 10% — with hard caps so keyword-stuffed
  or very short answers cannot score well. Every score lists what you covered,
  what was missing and the model answer.
- **Runnable practice**: 70 coding/SQL/Java exercises executed in a child process
  (20 s timeout, in-memory SQLite for SQL, blocked system imports), with edge
  cases, complexity, an improved solution and a spoken narrative.
- **Mock interviews** in 14 formats (including Applied scenario and Mock DSA), plus a 15-question timed mock test. Every interview question has a collapsible hint ladder.
  Weak answers open weak-topic rows and schedule spaced revision (SM-2).
- **Company research** classified `VERIFIED` / `REPORTED` / `PREDICTED`, each
  with a source URL or an explicit "no source" label. Predicted questions come
  from the job description and are never presented as company-endorsed.
- **Dynamic role prep**: enter a company and role (for example Google, AI
  Developer) and the coach builds a concept plan from the authored curriculum,
  technical questions with full model answers, five behavioural questions with
  STAR guidance from your profile, and an explicit list of uncovered skills.
  Pasted candidate reports add `REPORTED` questions; only a fetched official
  page can add `VERIFIED` statements.
- **Job plans** are created only when an application is `interview_scheduled`.
  A discovered job is not treated as an interview.
- **Daily plan** of 3–4 hours (60/45/45/30/30 by default, adjustable) and a
  14-day activity history stored permanently in `learning_progress`.

| Learn a topic | Interview feedback |
|---|---|
| ![Topic](docs/screenshots/coach-learn-topic.png) | ![Feedback](docs/screenshots/coach-interview.png) |

| Coding practice | Company evidence |
|---|---|
| ![Practice](docs/screenshots/coach-practice.png) | ![Company](docs/screenshots/coach-company.png) |

Open <http://127.0.0.1:8077/coach> after `python -m app.cli serve`. Content is
seeded on first request. Full details: **[docs/COACH.md](docs/COACH.md)**.

The screenshots above were taken from a **throwaway demo database**
(`scripts/coach_demo.py`), so "Acme Analytics" is fictional; the scores are real
output from the rubric.

---

## Start the application

### Windows 11 (one-time setup)

Requirements: Python 3.11+ (tested on 3.14), Git, and about 1 GB of free disk. Playwright Chromium is about 300 MB; everything else is small.

```powershell
git clone https://github.com/Madhavan0409/job-agent.git
cd job-agent

powershell -ExecutionPolicy Bypass -File .\scripts\setup_windows.ps1
```

`setup_windows.ps1` creates a light `.venv` (reusing already-installed packages), installs the requirements, checks Chromium, generates `.env` with a random secret, and initialises SQLite.

### Start it (every time)

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1 -Open
```

Or, if you prefer the Python command directly:

```powershell
python -m app.cli serve --port 8077
```

Leave that terminal open. The dashboard binds to `127.0.0.1` only.

### Unix / manual

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
cp .env.example .env
python -m app.cli init-db
python -m app.cli serve
```

### What to open

| URL | Page | What it is for |
|---|---|---|
| <http://127.0.0.1:8077/> | Dashboard | Daily counts, source health, manual search links, approvals |
| <http://127.0.0.1:8077/jobs> | Jobs | Browse, filter and open every stored listing |
| <http://127.0.0.1:8077/search> | **Recruitment search** | Free-form role/city/experience search with A–F eligibility report |
| <http://127.0.0.1:8077/applications> | Applications | Prepared drafts, status history, approval queue |
| <http://127.0.0.1:8077/import> | Import URL | Score one public job URL you found yourself |
| <http://127.0.0.1:8077/coach> | **Interview Coach** | Learn, practice, mock interviews, company research, job plans |
| <http://127.0.0.1:8077/coach/scenarios> | **Scenario Lab** | Applied multi-constraint problems with rubric feedback |
| <http://127.0.0.1:8077/coach/mentor> | **Mentor** | Interactive per-concept lessons with code review and resume |
| <http://127.0.0.1:8077/runs> | Runs | History of discovery and search runs |

### Install it as an app

- **PC:** open the dashboard in Edge/Chrome and choose **Install**. A shortcut
  can also be created with `scripts\install_app_shortcut.ps1`.
- **Phone:** run the server on your Wi-Fi with `ALLOW_REMOTE_UI=1` and a
  `REMOTE_UI_TOKEN`, open `http://<pc-ip>:8077/?token=...`, then *Add to Home
  Screen*. Full details, including the HTTPS limitation and the Android Termux
  option, are in **[docs/APP.md](docs/APP.md)**.

### Use it

**1. Daily job pipeline.** Press **Run daily** on the dashboard, or run:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_daily.ps1
```

It discovers, verifies, scores, prepares drafts and writes a report. It is a dry run by default: no form is opened and nothing is submitted.

**2. Free-form recruitment search.** Open **Search**, leave the defaults or type a request such as `AI Engineer / Bengaluru / Fresher-2 yrs / Internship + Full-time / All / Paid`, then press **Run search**. The result groups jobs A–F, shows the 23 fields per job and the health of every source. Per job you can **Prepare draft**, **Approve**, **Save**, **Reject** or **Mark manually applied**. Preparation never submits.

**3. Interview Coach.** Open **Interview Coach**, then start with **Dashboard → Learn → Practice → Interview**. Content seeds itself on the first visit. Job plans appear only after an application reaches `interview_scheduled`; press **Sync plans** on the Job plans page.

**4. Demo in five minutes** (optional, clearly labelled fixtures):

```powershell
python -m app.cli demo
python -m app.cli seed-demo
python -m app.cli run-daily --no-discover --no-pdf --target 6
```

---

## How a daily run works

```text
06:59  Task Scheduler wakes the agent (scripts\install_schedule.ps1)
07:00  discover  → free APIs / RSS, dedupe by URL
07:00  expire    → deactivate listings not seen for 45 days
07:01  verify    → HTTP + schema.org checks on the strongest candidates
07:01  score     → hard blockers first, then weighted score
07:02  prepare   → 25/day max: resume, cover letter, answers, approvals
07:03  decide    → manual / assisted / automated per domain policy
07:04  track     → status history + audit log + Markdown report
07:05  report    → documents\reports\daily-YYYY-MM-DD-dry.md (+ optional email)
```

### Scoring

| Component | Weight | What it measures |
|---|---:|---|
| Technical skills | 30% | Overlap between the job text and the profile’s documented skills, including synonyms |
| Education | 15% | Degree-level compatibility, with hard blocks for “B.Tech only” style requirements |
| Experience eligibility | 15% | Fresher-friendly vs. years required; senior titles are a hard block |
| Projects | 20% | Evidence in the profile’s projects for the job’s stack |
| Location & type | 10% | Bengaluru / remote-India fit; foreign-only remote roles are blocked |
| Opportunity quality | 10% | Paid, full-time, fresher-relevant, not a scam/unpaid listing |

Bands: **85–100 high match**, **70–84 approval required**, **< 70 not prepared**. Hard eligibility failures (senior, unpaid, foreign-only, B.Tech-only, unrelated field) are rejected regardless of score.

Scores are deterministic and stored with their reasons and blockers, so you can audit every decision. Ollama (`qwen2.5:3b`) is optional: it helps extract fields from messy descriptions, is timeout/RAM guarded, and cannot override a blocker. The system works with Ollama off.

---

## Safety model

```text
                     ┌──────────────────────────────┐
  discovered job ───▶│ hard eligibility + score      │
                     └──────────────┬───────────────┘
                                    │
                     ┌──────────────▼───────────────┐
                     │ per-domain policy            │
                     │ default = manual_only        │
                     └──────┬───────────┬───────────┘
                            │           │
                 manual_only│           │automated (authorised)
                            ▼           ▼
                  handoff package    form filler
                  + search links     ├─ CAPTCHA → pause + ask human
                                     ├─ login   → pause + ask human
                                     ├─ closed  → reject listing
                                     ├─ unknown field → approval
                                     └─ submit  → require confirmation
```

- The dashboard binds to `127.0.0.1` and refuses non-loopback clients unless `ALLOW_REMOTE_UI=1` is set explicitly.
- Live submission is **off** by default (`AGENT_LIVE_SUBMIT=0`, `live_submit.enabled: false`, empty `authorized_domains`).
- Auto-submit is only allowed for the local test harness (`localhost` / `127.0.0.1`) or a domain you deliberately authorise in `config/sources.yaml`.
- Salary, notice-period buyout, relocation commitment, criminal-record declarations, background-check consent, and demographics are **always** human questions. The agent does not guess them.
- CAPTCHA or sign-in pages stop the run, save a screenshot, and create a human-verification approval. Nothing is bypassed.
- A submitted application is recorded only when confirmation text/URL is detected; otherwise it goes to `awaiting_approval` with the screenshot attached.
- Logs contain events, not passwords, cookies, or full page bodies.

Read **[docs/SECURITY.md](docs/SECURITY.md)** before enabling anything live.

---

## Measured results

### Live feed run — 6 December 2026

A full dry run against the free public sources, on this machine:

| Metric | Result |
|---|---:|
| Listings fetched | 395 |
| New listings stored | 375 |
| Scored | 375 |
| High match (≥85) | **0** |
| Approval band (70–84) | **0** |
| Below threshold (<70) | 90 |
| Hard-rejected | 285 |
| Applications prepared | **0** |
| Run time (no PDF) | 22.5 s |

This is the honest outcome: global remote feeds are dominated by senior, EU-only, US-only, unpaid, or unrelated roles. The top live listing scored **63.2** and was a German-language GenAI role in Munich. Rather than force 25 irrelevant applications, the agent prepared none and surfaced manual search links for India-specific boards.

The demo fixtures exist precisely so the scoring, document generation, approvals, and browser workflow can be demonstrated without pretending those listings are real.

### Automated browser verification

A Playwright end-to-end test drives the local ATS harness at `127.0.0.1`:

- detects the form, maps labels to profile fields
- uploads the generated resume
- fills approved free-text answers
- submits and detects the confirmation page and reference
- pauses on a simulated CAPTCHA instead of bypassing it
- never clicks Submit in dry-run mode

The combined suite is **270 passed** - see **[docs/TEST_RESULTS.md](docs/TEST_RESULTS.md)**.

---

## Discovery sources and platform policy

**Queried automatically** (public, free, no login): Remotive RSS, Jobicy API, Himalayas API, Arbeitnow API, We Work Remotely RSS, and any custom RSS feeds you add. The Remotive JSON API is blocked by `robots.txt`, so the RSS feed is used instead; a blocked source is recorded as a failure, not an empty success. Check your own configuration with `python -m app.cli sources --probe`.

**Optional India-capable search**: Adzuna and Jooble adapters support city queries and pagination. They need free API keys (`ADZUNA_APP_ID`/`ADZUNA_APP_KEY`, `JOOBLE_API_KEY`). Without keys the source-health table says “credentials missing”; the run continues.

**Employer discovery**: every run registers employers only from evidence — a job URL on the employer's own domain, an ATS link on a careers page, or an ATS/careers link found on a real listing page. Up to eight listing pages are sampled, one per employer, and all probes are rate-limited and robots-aware.

**Link-out only** (no scraping, no automation): Naukri, LinkedIn Jobs, Internshala, Wellfound, Indeed India, foundit. The dashboard generates normal human search URLs for these, using the same role queries. Their terms prohibit automated applications, and the agent respects that.

**URL import**: paste any public job URL. The importer checks `robots.txt`, fetches one page at a polite rate, reads schema.org `JobPosting` JSON-LD and visible text, then scores it. Login-protected or blocked pages are not fetched.

### Integrations (optional)

`/integrations` shows the real capability of every requested source and the optional Gmail connection.

- **Portal registry**: each portal is marked by its best *permitted* access (official API, authorised OAuth, public listings, user export, manual-assisted or not supported). A login page is never treated as an API.
- **Gmail (read-only)**: connect through Google's own OAuth consent screen with PKCE and the `gmail.readonly` scope. A scan reads only messages matching your query, parses company, role, status, interview date and instructions, and shows them for review. Nothing is saved until you tick the emails and confirm. You can disconnect and revoke at any time. The app never sees your password, never sends or deletes mail and stores the token outside Git in `%LOCALAPPDATA%\job-agent`.
- Without `GOOGLE_CLIENT_ID` the page says Gmail is not configured; nothing pretends to be connected.
- **Independent web discovery (optional, free)**: a self-hosted SearXNG instance (`SEARXNG_URL`) turns search results into employer/ATS board discovery. Without it the `web_search` source reports “not configured”; no search is claimed.
- **Notifications**: existing SMTP email, plus Telegram (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`) with per-vacancy deduplication.
- **Six-hour schedule**: `scripts\install_schedule.ps1 -EveryHours 6` registers a real repeating Windows task (`PT6H` repetition, verified with `Export-ScheduledTask`).

Full source notes: **[docs/SOURCES.md](docs/SOURCES.md)**.

---

## Project structure

```text
job-agent/
├─ app/
│  ├─ api/                 FastAPI app, routes, Jinja templates, CSS/JS
│  ├─ apply/               per-domain policy, Playwright form adapter, runner
│  ├─ coach/               interview coach: 16 tables, rubric, runner, plans
│  ├─ db/                  SQLAlchemy models, 26 tables (10 agent + 16 coach), migrations
│  ├─ discovery/           feeds, JSON-LD import, verification, manual links
│  ├─ domain/              profile, scoring, matching, text, optional Ollama
│  ├─ materials/           resume/cover templates, DOCX/PDF, answers, truthfulness
│  ├─ recruitment/         free-form search, ATS adapters, employer discovery, A–F report
│  ├─ tracking/            status machine, approvals, audit log, daily reports
│  ├─ pipeline.py          daily orchestration
│  ├─ demo.py              labelled fixtures + local ATS harness
│  └─ cli.py               run-daily, discover, score, demo, serve, …
├─ config/
│  ├─ profile.yaml         the only source of candidate facts
│  ├─ preferences.yaml     weights, thresholds, role taxonomy, synonyms
│  └─ sources.yaml         feeds, manual links, per-domain policy, live flags
├─ scripts/                setup, start, daily run, Task Scheduler
├─ tests/                  scoring, tracking, materials, API, recruitment, coach, Playwright E2E
└─ docs/                   architecture, user guide, coach, security, scheduling, results
```

Runtime state lives **outside Git and OneDrive**, in `%LOCALAPPDATA%\job-agent` by default: SQLite DB, generated documents, screenshots, logs, browser profiles.

---

## CLI

```text
python -m app.cli init-db        create tables / apply migrations
python -m app.cli discover       fetch free feeds only
python -m app.cli search "<free-form request>"
                                  dynamic role/location search, eligibility report and drafts
python -m app.cli score          score stored jobs (--llm to enrich)
python -m app.cli verify         deep-check job URLs (--limit N)
python -m app.cli run-daily      full pipeline; dry-run unless --live
python -m app.cli serve          local dashboard
python -m app.cli status         pipeline counts
python -m app.cli report         print the latest daily report
python -m app.cli links          print manual search links
python -m app.cli import <url>   import and score one public job
python -m app.cli seed-demo      load labelled demo listings
python -m app.cli reset-demo     delete demo/harness rows only
python -m app.cli demo           end-to-end run against the local ATS
```

### Scheduling

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_schedule.ps1 -Time 07:00
```

Registers a current-user Task Scheduler job with “start when available”. It runs dry by default. See **[docs/SCHEDULING.md](docs/SCHEDULING.md)**.

---

## Configuration

- **`config/profile.yaml`** — verified facts only: contact details, education, skills, projects, internships, links, answers. If a fact is not here, the agent asks rather than inventing it.
- **`config/preferences.yaml`** — weights (must sum to 1.0), bands, thresholds, role families, skill synonyms, location rules, daily limits.
- **`config/sources.yaml`** — feeds, custom RSS, manual search links, per-domain automation policy, live-submission authorisation, robots/rate limits.
- **`.env`** — runtime only (`HOST`, `PORT`, `AGENT_LIVE_SUBMIT`, Ollama, optional SMTP). Never commit it. `.env.example` documents every variable.

The current profile deliberately has **no phone number and no expected CTC**. Those become approval questions, not guesses. Add your real values in `config/profile.yaml` if you want fewer prompts.

---

## Limitations

- **Free feeds are mostly remote and global.** On 7 Dec 2026 the live AI Engineer / Bengaluru / fresher–2 years search returned **0 suitable roles** from feeds; Adzuna and Jooble were credential-blocked, so the report is honest about the gap. Configure their free keys for real Bengaluru coverage.
- **Company discovery depends on public evidence.** If an aggregator hides the apply link, the agent records “no ATS board link found” rather than guessing an employer domain or board token.
- **The agent cannot legally automate Naukri/LinkedIn/Indeed/Internshala/Wellfound**; it gives you search links instead. Expect many days where the suitable-listing count is below 25.
- **Live auto-submit is intentionally narrow.** Only an authorised domain with a simple, stable HTML form is supported by the generic adapter. Complex ATS flows (Workday, Greenhouse with custom questions, OTP-gated portals) fall back to manual/assisted.
- **The local harness is a test target, not an employer.** It proves browser mechanics; it does not prove compatibility with every real ATS.
- **Verification is best-effort.** A feed can be stale, a page can change after verification, or a listing can be fake. Always check before applying.
- **The LLM is optional and small.** `qwen2.5:3b` helps with extraction on an 8 GB machine; it is not trusted for eligibility or truthfulness.
- **No email inbox integration.** Recruiter replies and interview invites are tracked manually in the dashboard.
- **The coach's coding runner is best-effort isolation**, not a hardened sandbox, and its rubric is heuristic: it rewards structure and specificity but can misread a good answer that avoids the expected vocabulary. Company questions are labelled by evidence; only `VERIFIED` ones come from the company.
- **Windows-first scripts.** The Python app is cross-platform; Task Scheduler and PowerShell helpers are Windows-specific.

## Roadmap

- More ATS adapters and richer careers-page link extraction.
- Resume variant A/B tracking tied to interview outcomes.
- Follow-up reminders from a local `.eml`/IMAP read-only inbox.
- Postgres option for multi-machine use (schema already portable).

---

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [User guide](docs/USER_GUIDE.md)
- [Use it as an app on PC and mobile](docs/APP.md)
- [Interview coach](docs/COACH.md)
- [Security and privacy](docs/SECURITY.md)
- [Scheduling](docs/SCHEDULING.md)
- [Recruitment-intelligence plan and audit](docs/recruitment-plan.md)
- [Job sources and integration status](docs/SOURCES.md)
- [Test results](docs/TEST_RESULTS.md)

## Author

**Madhavan C** — BCA, MCA (distance), Bengaluru.
GitHub: [@Madhavan0409](https://github.com/Madhavan0409)

Licensed under the [MIT License](LICENSE).
