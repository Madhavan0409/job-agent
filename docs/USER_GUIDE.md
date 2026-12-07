# User guide

This guide assumes Windows 11 and a fresh clone. The app is cross-platform; only the PowerShell helpers are Windows-specific.

## 1. Install

```powershell
cd job-agent
powershell -ExecutionPolicy Bypass -File .\scripts\setup_windows.ps1
```

What it does:

1. Checks Python 3.11+.
2. Creates `.venv` with `--system-site-packages` so already-installed packages are reused (important on an 8 GB / low-disk laptop).
3. Installs `requirements.txt`.
4. Runs `playwright install chromium` (needed for PDF rendering and form filling).
5. Copies `.env.example` to `.env` and generates a random `APP_SECRET_KEY`.
6. Creates the SQLite schema.

If PowerShell blocks scripts, keep the `-ExecutionPolicy Bypass` flag. No admin rights are needed.

## 2. Fill in your profile (the most important step)

Open `config/profile.yaml`. Every generated sentence is built from this file. There is no hidden knowledge base.

```yaml
full_name: "Madhavan C"
email: "you@example.com"
phone: ""                    # leave empty → the agent asks instead of guessing
location: "Bengaluru, Karnataka, India"
years_experience: 0
education: [...]
skills: {...}
projects: [...]
internships: [...]
answers:
  highest_qualification: "BCA (Bachelor of Computer Applications); MCA pursuing"
  graduation_year: "2025"
  notice_period: "Immediate"
  availability: "Immediate"
  willing_to_relocate: "No"
  work_authorization: "Indian citizen, authorised to work in India"
```

Rules:

- Only put facts you can defend in an interview.
- If you add a phone number, it will be used for forms.
- Leave `expected_ctc` out of `answers`; it is deliberately an approval question.
- Add only real projects. The scorer matches project evidence, so invented projects would backfire.
- Run the truthfulness tests after editing: `python -m pytest tests/test_materials.py -q`.

## 3. Tune preferences

`config/preferences.yaml` controls:

```yaml
weights:
  skills: 0.30
  education: 0.15
  experience: 0.15
  projects: 0.20
  location: 0.10
  opportunity: 0.10
bands:
  high: 85
  approval: 70
daily:
  target: 25
  stale_days: 45
  min_score_to_prepare: 70
```

Weights must sum to **1.0**. The test suite checks this.

Role families and skill synonyms are also here. Add a synonym if a job uses a different spelling (“GenAI” vs “Generative AI”, “RAG” vs “retrieval-augmented generation”).

## 4. Choose sources and policy

`config/sources.yaml` has three parts.

**Automatic sources** — free public APIs/RSS only. Disable one by setting `enabled: false`. Add a company careers RSS feed under `custom_rss.feeds`.

**Manual search links** — Naukri, LinkedIn, Internshala, Wellfound, Indeed India, foundit. These are normal URLs opened by a human. The agent does not fetch, scrape, or submit to them.

**Platform policy and live submission** —

```yaml
platform_policy:
  default: "manual_only"
  domains:
    "localhost": { automation: "automated", reason: "local test harness" }

live_submit:
  enabled: false
  authorized_domains: []
```

Leave this as-is until you have read `docs/SECURITY.md` and tested the harness. Live submission also requires `AGENT_LIVE_SUBMIT=1` in `.env`. Both switches must agree.

## 5. Start the dashboard

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start.ps1 -Open
```

Or:

```powershell
python -m app.cli serve --port 8077
```

Open <http://127.0.0.1:8077/>.

| URL | Page |
|---|---|
| `/` | Dashboard: daily counts, source health, approvals |
| `/jobs` | Every stored listing |
| `/search` | Free-form recruitment search with A–F report |
| `/applications` | Drafts, status, approval queue |
| `/import` | Import one public job URL |
| `/coach` | Interview Coach |

The dashboard is local-only. It will refuse requests from other machines unless you set `ALLOW_REMOTE_UI=1`, which is not recommended.

## 6. Run the day

### Dry run (default)

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_daily.ps1
```

This discovers, verifies, scores, prepares materials, writes the report, and **never clicks Submit**. Forms are not even opened in dry-run mode.

Useful options:

```powershell
.\scripts\run_daily.ps1 -NoPdf              # faster
.\scripts\run_daily.ps1 -Llm                # optional qwen2.5:3b enrichment
.\scripts\run_daily.ps1 -Target 10          # lower the ceiling
.\scripts\run_daily.ps1 -NoDiscover         # re-score/prepare existing jobs
```

From the dashboard, **Run daily** starts the same pipeline in a background thread. The button is disabled while a run is active.

### Live run (only after reading the security guide)

```powershell
.\scripts\run_daily.ps1 -Live
```

Live still cannot submit anywhere unless the domain is `automated` **and** listed in `live_submit.authorized_domains`. The local harness is the only pre-authorised automated target.

## 7. Read the dashboard

| Area | Meaning |
|---|---|
| **Discovered today** | Active listings seen today. Includes labelled demo fixtures if you seeded them. |
| **Eligible** | Jobs that passed hard eligibility rules. |
| **High match / approval band** | Score ≥85 vs 70–84. |
| **Prepared today** | Applications with generated materials, toward the daily target. |
| **Submitted** | Only applications with confirmation evidence. |
| **Pending approvals** | Questions waiting for you: salary, legal declarations, unknown fields, CAPTCHA, submit confirmation. |
| **Manual handoffs** | Packages ready for you to apply yourself. |
| **Source health** | Last fetch status per feed. `empty` is normal for remote-only feeds some days. |
| **Manual search links** | Human search URLs for platforms that forbid automation. |

### Jobs

- Filter by title/company/description, band, and active/expired.
- Open a job to see the score breakdown, blockers, matched skills/projects, description, documents, and application history.
- **Re-score** recomputes after you change preferences.
- Unscored jobs show `unscored`, not a fake zero.

### Approvals

Each approval card shows the question, the proposed answer (if any), and a free-text box.

- **Approve** records your answer in `paused_state["approved_answers"]` and marks the question approved.
- **Reject** records the decision without supplying an answer.
- For a `confirm` approval, approving with the portal reference confirms the submission.
- For a CAPTCHA/login approval, complete the challenge yourself in a real browser, then resume from the job page.

The agent never fills a salary, legal declaration, background-check consent, relocation commitment, or demographic field without an explicit approval.

### Applications

Lists every tracked application with workflow, status, score, and a direct **Apply ↗** link. “Submitted” only appears with evidence; otherwise use the job page to confirm manually.

### Runs and reports

Every run is recorded with mode, status, counts, duration, error, and the latest Markdown report. Reports include the funnel, shortfall statement, prepared applications, pending approvals, and manual links.

## 8. Apply manually (the normal path)

1. Open a **ready for manual** application.
2. Download the resume, cover letter, and package from **Documents**.
3. Click **Open original ↗**.
4. Fill the employer’s form yourself. Use the package’s answer sheet; copy only what is true.
5. After submitting, return to the job page and click **Mark submitted & confirmed**, optionally pasting the reference.

This is deliberate. Most Indian job boards and many ATS platforms prohibit automation or require a logged-in human session.

## 9. Import a job URL

Dashboard → **Import URL**, or:

```powershell
python -m app.cli import "https://careers.example.com/jobs/12345"
```

The importer:

1. validates the URL;
2. checks `robots.txt`;
3. fetches one page politely;
4. reads schema.org `JobPosting` JSON-LD first, visible text second;
5. stores and scores it.

If the page is login-protected, CAPTCHA-protected, blocked by robots, or has no usable job data, it refuses and explains why.

## 10. Try the local ATS harness

```powershell
python -m app.cli demo
```

This starts the dashboard, seeds labelled fixtures, generates materials, and submits to a **simulated** employer form at `127.0.0.1`. Nothing leaves the machine. The run prints the application status and history, then stops the server unless `--serve` is passed.

Use it to verify:

- form label classification;
- resume upload;
- confirmation detection;
- approval creation;
- CAPTCHA pause (`/harness/<id>?captcha=1`);
- dry-run behaviour.

## 11. Schedule it

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_schedule.ps1 -Time 07:00
```

Check:

```powershell
Get-ScheduledTask -TaskName JobAgentDaily | Get-ScheduledTaskInfo
```

Remove:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\install_schedule.ps1 -Remove
```

The task runs as you, needs the PC awake, and catches up after sleep (“start when available”). See `docs/SCHEDULING.md`.

## 12. Recruitment search

Open **Search** in the top navigation, or <http://127.0.0.1:8077/search>.

1. Set the role, location, experience band, internship/full-time, work mode,
   minimum salary and freshness. The filters at the top re-group the stored
   results without another network call.
2. Press **Run search** to perform a live dry research pass: public feeds,
   optional Adzuna/Jooble (when keys are set), employer careers pages and ATS
   boards. It never submits an application.
3. Read the A–F groups: eligible fresher roles, paid internships, potentially
   eligible (verify), experience required, upcoming/walk-ins, not eligible.
   Verdicts are `ELIGIBLE`, `POTENTIALLY ELIGIBLE — VERIFY`, or `NOT ELIGIBLE`,
   each with reasons.
4. Use **All 23 fields** on a job for dates, official URL, skills, salary,
   process, bond/fee and verification level.
5. Per job, **Prepare draft** writes the resume, cover letter and answers;
   **Approve** accepts the pending approval; **Mark manually applied** records
   an application you submitted yourself; **Save** and **Reject** are local
   bookkeeping.

A blocked source, missing API key or robots.txt refusal appears in **Source
health** as a failure. The report never claims a source succeeded when it did
not. Expired and duplicate listings are excluded before the report is built.

## 13. Interview coach

Open **Interview Coach** in the top navigation, or <http://127.0.0.1:8077/coach>.
Content is seeded on the first visit; nothing else is required.

1. **Dashboard** — the suggested next action is derived from overdue revisions,
   the weakest topic and the least-covered track. Start there each day.
2. **Learn** — read a topic, then write the answer yourself and submit it. The
   feedback lists what you covered, what was missing, and the model answer in
   three levels. "Mark studied" records the session and queues the topic for
   revision.
3. **Practice** — pick an exercise, run it, read the failing case, then read the
   complexity and interview narrative.
4. **Interview** — choose a format and a question count. Answer one question at
   a time; finish early if you want. The final page shows the score, the
   dimension breakdown and the transcript.
5. **Company** — paste a company name and, if you have them, its website and
   the job description. Everything without a source is labelled `PREDICTED`.
   Paste a candidate report to add `REPORTED` questions; they are never shown as
   official.
6. **Job plans** — after the agent records an application as
   `interview_scheduled`, press **Sync plans**. The plan lists the interview
   date, the missing skills and the priority topics.

If a plan is missing, the application is probably still in another status: the
coach deliberately does not treat a discovered job as an interview.

## 14. Troubleshooting

**No high matches.** Normal with global remote feeds. Use **Search** with a free-form request, open **Manual search links**, import specific job URLs, or widen role families/synonyms carefully. Do not lower the threshold just to hit 25.

**`ollama unreachable`.** Optional. Start Ollama (`ollama serve`) or ignore it. Deterministic scoring still works.

**PDF generation fails.** Run `python -m playwright install chromium`. The HTML resume is still produced.

**Port 8077 is busy.** `.\scripts\start.ps1 -Port 8080` or `python -m app.cli serve --port 8080`.

**Form pauses on CAPTCHA.** Expected. Complete it yourself, then resume. The agent will not solve or bypass it.

**“Submit was clicked but no confirmation was detected.”** Check your inbox/portal. If it truly submitted, confirm manually with the reference. The agent will not mark it submitted on a click alone.

**Wrong phone/CTC being asked repeatedly.** Add the real value to `config/profile.yaml` under `answers` (phone is a top-level field). Otherwise answer once per application.

**Database reset.** Stop the dashboard, move `%LOCALAPPDATA%\job-agent\job-agent.db` aside, then run `python -m app.cli init-db`. Generated documents remain on disk.

## 15. Maintenance

```powershell
python -m pytest -q                  # full suite, ~3-4 min
python -m app.cli status             # counts + last run
python -m app.cli report             # latest daily report
python -m app.cli reset-demo         # remove only demo/harness rows
python -m app.coach.cli stats        # coach progress as JSON
python -m app.coach.cli sync         # rebuild job preparation plans
```

Back up `%LOCALAPPDATA%\job-agent\job-agent.db` and `documents\` if you care about the history. They are intentionally outside the repo and outside OneDrive.
