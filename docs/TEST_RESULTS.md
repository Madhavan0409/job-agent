# Test results

Measured on 8 December 2026 on the development machine, after merging the
recruitment-intelligence and interview-coach branches:

| | |
|---|---|
| OS | Windows 11 |
| CPU / RAM | Intel Core i5, 11.9 GB reported (8 GB target class) |
| Python | 3.14.5 |
| Node (for Playwright) | 24.22.1 |
| Browser | Playwright Chromium 1255 |
| Database | SQLite |
| LLM | Ollama `qwen2.5:3b` available, disabled for deterministic runs |

## Automated suite

```powershell
python -m pytest -q
```

```text
344 passed, 13 warnings in 3440.61s (0:57:20)
```

The 13 warnings are a `langsmith` deprecation notice from the installed LangChain dependency, not from this project.

### What is covered

| File | Tests | What is asserted |
|---|---:|---|
| `tests/test_scoring.py` | 15 | Weights sum to 1.0; strong GenAI match is high; senior role rejected; unpaid/foreign role rejected; B.Tech-only requirement blocked; unrelated role scores low; band boundaries; experience parser; no invented skills. |
| `tests/test_tracking.py` | 7 | Application starts `matched`; invalid transitions refused; submission without evidence is **not** marked submitted; evidence path reaches `submitted` then `submission_confirmed`; manual confirmation; interview cannot skip confirmation; approvals are logged. |
| `tests/test_materials.py` | 7 | Profile is the only source; invented years/metrics/emails are flagged; clean profile text passes; salary/legal/consent/demographic fields require approval; phone is never invented. |
| `tests/test_api.py` | 7 | Dashboard renders; `/health` reports LLM and live state; demo seeding then job browsing; job detail and 404; import page; unknown route; stats endpoint. |
| `tests/test_apply_e2e.py` | 4 | Full Playwright submission to the local harness with confirmation; CAPTCHA pauses instead of bypassing; missing resume is refused; dry-run fills but never submits. |

### Recruitment intelligence (added 7 December 2026)

| File | Tests | What is asserted |
|---|---:|---|
| `tests/test_requirements.py` | 16 | Degree, branch, batch, experience, marks, backlog, bond, fee, salary, deadline, work mode, selection steps, documents and required-vs-preferred skill extraction, with evidence and unknown status. |
| `tests/test_eligibility.py` | 15 | Four verdicts; MCA pursuing vs completed; BCA acceptance; ambiguous criteria become `POTENTIALLY ELIGIBLE - VERIFY`; disclosed hard failures become `NOT ELIGIBLE`; a missing description with no requirements becomes `INSUFFICIENT INFORMATION`; a short but real description is still evaluated; preference mismatches stay notes. |
| `tests/test_ats.py` | 7 | Greenhouse, Lever, Ashby, SmartRecruiters and Workable URL parsing and board fetch/normalisation. |
| `tests/test_recruitment_report.py` | 10 | A–F grouping, 23 fields, source-health table, "nothing suitable" messaging and expired-listing exclusion. |
| `tests/test_scoring_regressions.py` | 17 | MCA status, branch restrictions, non-technical titles, relevant vs generic title tokens, required-vs-preferred skills, preference-driven bands, the current score version and named sub-scores. |
| `tests/test_search_service.py` | 13 | Request matching, location/remote rules, seniority and off-role rejection, unpaid filtering, dedupe, expiry and end-to-end service behaviour. |
| `tests/test_search_api.py` | 6 | Search page, JSON API, filters, prepare/approve/save/reject/mark-applied actions and no-submit guarantees. |
| `tests/test_sources.py` | 10 | Adzuna/Jooble key gating and parsing, adapter registration, generic RSS sources registered, employer discovery from listing pages, unusable RSS redirects reported as failures, and deep verification recording an employer URL after a redirect while never calling an aggregator redirect official. |
| `tests/test_profile_editor.py` | 4 | Local overrides merge over the canonical YAML without touching it; the profile page renders; saving writes overrides and reset removes them; an invalid email is rejected and nothing is written. |

### Interview coach (added 7 December 2026)

| File | Tests | What is asserted |
|---|---:|---|
| `tests/test_coach_content.py` | 42 | 566 topics / 8,466 questions / 70 exercises validate; every topic has three answer levels; slugs unique; tracks consistent; the prerequisite graph is closed and acyclic; generated questions are labelled and grounded; 2,000+ scenarios are labelled, complete and unique; every track has scenarios. |
| `tests/test_coach_evaluation.py` | 11 | Weights sum to 1.0; strong answer scores ≥ 75; thin answer capped at 25; keyword stuffing capped; negated wrong claims are not penalised; LLM cannot lift a capped score. |
| `tests/test_coach_coding.py` | 59 | Python, SQL and static harnesses; blocked imports/`eval`/`open`; wrong answers fail; per-case results; in-memory SQL with write statements rejected; retrieval, recall@k, embedding normalisation, attention, prompt budgeting, BM25, RRF, JSON parsing, PII redaction, memory trimming, softmax, cross-entropy, MLP forward, TF-IDF, bigram smoothing and edit distance reference solutions all pass. |
| `tests/test_coach_interview.py` | 8 | Start/answer/finalise state machine; scores and dimensions persisted; weak topics and revisions created; no answers accepted after completion. |
| `tests/test_coach_company.py` | 9 | Private/loopback/file URLs refused; JD-only research yields `PREDICTED` only; reported experiences labelled and sourced; upsert, not duplicate. |
| `tests/test_coach_integration.py` | 7 | Skill extraction and topic mapping; a discovered job is **not** an interview; `interview_scheduled` creates the plan and revisions; plan progress follows knowledge scores. |
| `tests/test_coach_progress.py` | 7 | EMA knowledge updates; weak-topic thresholds; SM-2 intervals and lapses; dashboard aggregates and 14-day history. |
| `tests/test_coach_api.py` | 9 | Every coach page renders; topic answer form returns rubric feedback; coding run returns test results; interview and company flows over HTTP; JSON endpoints; 404s. |
| `tests/test_coach_prep.py` | 10 | Company+role prep maps AI roles to GenAI concepts; identical concepts for the same role at another company; every generated question is PREDICTED with a non-empty answer; only pasted text becomes REPORTED; no VERIFIED claim without a fetched page; uncovered skills are gaps, not invented lessons; repeating a prep creates no duplicates; platform search links are generated without scraping; the latest plan renders over HTTP. |
| `tests/test_coach_scenarios.py` | 4 | The Scenario Lab list and detail pages render; submitting an answer returns rubric feedback and the model answer; an unknown scenario is a 404; the Applied scenario interview format selects only `scenario_lab` questions. |
| `tests/test_coach_labs.py` | 7 | DSA labs have what/why/how, a mnemonic, a trace and Python + C++ + Java implementations with evidence-labelled prompts; aptitude questions have four options and a valid answer; the Labs page and DSA topic page render; a 5-of-10 aptitude submission grades to 50.0% with explanations; the verbal bank has valid options and its test page renders; the mock DSA interview selects only DSA-family questions and shows the hint ladder. |
| `tests/test_coach_gaps.py` | 2 | Skill gaps count only disclosed requirements, rank RAG across two jobs, mark Python as covered, link authored topics and ignore listings with no requirements; the gaps page renders. |
| `tests/test_mentor.py` | 10 | Every one of the 566 concepts has a complete 16-part blueprint with a beginner reading guide, glossary, practice steps, an honest depth label and line explanations carrying a 'why'; a lesson session is created once and resumes; code tasks advance only when the code passes; the first step checks only the first case while the challenge checks all; explanations advance only above the rubric threshold; reading never completes a lesson; intent routing; topic search; workspace files generated with allowlisted downloads; mentor pages and code review over HTTP. |
| `tests/test_coach_coverage.py` | 3 | Every roadmap item has an authored or planned status with a topic slug when authored; known concepts (Transformers, Vectors) are matched while unbuilt ones (PyTorch, Q-learning) stay planned; the coverage page renders. |
| `tests/test_integrations.py` | 14 | Every requested portal is registered with a valid, permitted status; login-gated portals are never marked available; PKCE/state/read-only OAuth URL and refusal without a client id; token exchange success and HTTP failure; token stored outside the repo and deleted; interview, rejection and unknown emails parsed without invented fields; a scan shows a review list without saving; saving selected emails; disconnect; the integrations page. |
| `tests/test_websearch.py` | 5 | Unconfigured SearXNG is reported, not claimed; queries cover Bengaluru and remote India; search results are parsed; ATS boards from results are fetched; a search failure is reported. |
| `tests/test_telegram.py` | 4 | Unconfigured Telegram is skipped; a message is sent once per key; HTTP errors are not reported as sent; new-job alerts use the vacancy URL as the dedupe key. |

A running-server check (`python scripts/coach_smoke.py`) requested all 12 coach
pages plus the topic detail page and received HTTP 200 with HTML for each.

### End-to-end detail

The browser tests start the real FastAPI app in a background thread on a free loopback port and drive the real harness page with Playwright Chromium.

1. **`test_automated_submission_with_confirmation`**
   - creates a harness job and an application;
   - generates resume/cover/package;
   - injects one human-approved free-text answer;
   - fills 9 fields, uploads the resume;
   - clicks Submit, detects the “Thank you for applying” page;
   - asserts status `submitted`, non-empty reference, confirmation text, and a pending `confirm` approval.
2. **`test_captcha_pauses_instead_of_bypassing`**
   - opens `/harness/<id>?captcha=1`;
   - asserts `blocked_captcha`, status `awaiting_human_verification`, no submission, and a `verification` approval.
3. **`test_runner_refuses_without_resume`**
   - asserts the runner cannot claim a submission without a resume file.
4. **`test_dry_run_never_clicks_submit`**
   - asserts `dry_run` status and “Nothing was submitted”.

The harness is labelled in the UI: **“LOCAL ATS TEST HARNESS … No real company is involved.”** No third-party form was contacted during tests.

## Live discovery smoke test

```powershell
python -m app.cli run-daily --no-pdf --target 6 --max-prepare 6 --verify-top 4
```

| Metric | Result |
|---|---:|
| Sources responded | Remotive, Jobicy, Himalayas, Arbeitnow, We Work Remotely, custom RSS |
| Listings fetched | 395 |
| New stored | 375 |
| Updated | 20 |
| Scored | 375 |
| High match (≥85) | 0 |
| Approval band (70–84) | 0 |
| Low (<70) | 90 |
| Hard-rejected | 285 |
| Prepared | 0 |
| Duration | 22.5 s |

This is the correct outcome for a Bengaluru fresher against global remote feeds. The highest live score was **63.2** for a German-language GenAI role in Munich. No application was forced. This result is also documented in the README rather than hidden.

### Source observations

- Arbeitnow returned mostly EU on-site roles; many were location-ineligible.
- Jobicy and Himalayas returned remote roles, often senior or restricted to other regions.
- Remotive reported `empty` on this run (valid API response, no matching category payload).
- One custom RSS URL returned an empty document and was logged as a parse error; it did not stop the run.
- We Work Remotely returned 25 listings.

## Demo fixture run

```powershell
python -m app.cli seed-demo
python -m app.cli run-daily --no-discover --target 6 --max-prepare 6 --verify-top 0
```

- 6 labelled fixtures loaded, 5 eligible after hard rules.
- Materials generated for 5; 1 fell into the approval band (82.7).
- 0 automated submissions (dry run).
- Reports written for each run.

The fixture listings are explicitly marked `demo` / `DEMO FIXTURE — synthetic listing, not a real opening` in the database, dashboard and package.

## Screenshot verification

All screenshots in `docs/screenshots/` were captured from the running app at 2× device scale:

| File | Page |
|---|---|
| `dashboard.png` | Live + demo data, approvals, source health, manual links |
| `jobs.png` | Scored listing table with demo and live rows |
| `job-detail.png` | Score breakdown, documents, approvals, history |
| `applications.png` | Tracked applications and statuses |
| `runs.png` | Run history and the latest Markdown report |
| `ats-harness.png` | The local, clearly labelled ATS form |

Each was opened once and checked for layout, clipping and readable text.

## What is not tested (by design)

- **Real third-party submissions.** No Naukri, LinkedIn, Indeed, Internshala, Wellfound, Workday, Greenhouse or Lever submission was attempted. Their terms and the live-submission allow-list both forbid it in the default configuration.
- **CAPTCHA solving / OTP / MFA.** Deliberately unsupported.
- **Every possible ATS layout.** The generic adapter is tested against the local harness; complex forms fall back to manual.
- **Long-running scheduler behaviour.** The Task Scheduler script was inspected and the daily command was run manually; multi-day unattended operation was not simulated.
- **Ollama output quality.** The LLM path is optional; deterministic tests run with Ollama unreachable to prove graceful fallback.
- **Email delivery.** SMTP is optional and was not configured.

## Reproduce

```powershell
python -m app.cli init-db
python -m pytest -q
python -m app.cli demo
```

`pytest` uses a temporary data directory and sets `AGENT_LIVE_SUBMIT=0`; it cannot touch real runtime data or submit to a third party.
