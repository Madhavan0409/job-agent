# Interview Coach

A local interview-preparation and career-coaching module that lives inside the
Job Application Agent. It turns the jobs the agent already discovers into a
study plan, drills you on authored questions, scores your answers against a
fixed rubric, and keeps a permanent history of what you know and what you keep
getting wrong.

Everything runs on your machine: SQLite, FastAPI, Jinja, and an optional local
Ollama model. No paid API, no subscription, no telemetry.

![Coach dashboard](screenshots/coach-dashboard.png)

---

## 1. What it does

| Mode | Route | What happens |
|---|---|---|
| **Dashboard** | `/coach` | Daily plan, knowledge trend, weak topics, due revisions, upcoming interviews, recent mocks. |
| **Learn** | `/coach/learn` | 566 authored topics across 37 tracks. Each has an explanation, key points, interviewer expectations, misconceptions, real-work usage, and 3 answer levels. |
| **Scenarios** | `/coach/scenarios` | 3,159 applied problems with rubric feedback, model answers and follow-ups; filter by track, level or text. |
| **Labs** | `/coach/labs` | Practical DSA labs (trace, three-language implementations, interview prompts) and graded aptitude drills. |
| **Mentor** | `/coach/mentor` | Interactive lesson per concept: skeleton, implementation, explanation, task with code review, challenge and assessment. Progress requires evidence and resumes where you stopped. |
| **Skill gaps** | `/coach/gaps` | Skills stated in your stored job listings compared with your profile, ranked by demand and linked to authored topics. |
| **Revision** | `/coach/revision` | SM-2 style spaced repetition. Grade 0–5 after each recall; the next interval is scheduled from your grade. |
| **Practice** | `/coach/practice` | 70 runnable coding/SQL exercises with hidden-style tests, complexity notes and an interview narrative. |
| **Interview** | `/coach/interview` | Timed-format mock interviews: one question at a time, scored immediately, finalised with a summary and weak-topic extraction. Mock DSA uses the DSA, Advanced DSA and CS-fundamentals tracks, and every question has a hint ladder. |
| **Company** | `/coach/company` | Evidence-classified company research: `VERIFIED`, `REPORTED`, `PREDICTED`, each with a source URL or an explicit "no source" label. |
| **Weakness** | `/coach/weakness` | Open weak topics with the score that triggered them, sorted by severity. |
| **Explain my mistake** | `/coach/mistakes` | Recent low-scoring answers and failed submissions with the specific missing points. |
| **Quick revision** | `/coach/quick` | One screen with every question, keyword list and model answer, for last-minute review. |
| **Mock test** | `/coach/mock-test` | A 15-question mixed-track test that produces one score and a topic breakdown. |
| **Job plans** | `/coach/plan` | Per-job preparation plan built from the job description, with a 3-stage roadmap and gap analysis. |
| **Progress** | `/coach/progress` | Knowledge per track, score history, coding/SQL pass rate, revision health. |

The dashboard chooses a **next action** from your actual state (overdue
revision, weakest topic, lowest-coverage track) rather than replaying a fixed
script.

Content is either **authored** (hand-written explanations and bank questions)
or **generated from authored topics**: nine study angles per topic (explain,
checklist, misconception, scenario, expectation, failure modes, compare,
debug, prerequisite link) plus five applied Scenario Lab archetypes
(incident, design, trade-off, stakeholder, verify) and track capstones.
Generated answers only reuse the topic's own summary, explanation, key
points, misconceptions and expectations, and they are stored with
`source = generated_from_topic` or `generated_scenario`. Nothing is scraped
from question-sharing sites.

---

## 2. Architecture

```text
app/coach/
├─ models.py         16 tables (see below), shared with the job-agent SQLite DB
├─ content/
│  ├─ __init__.py    aggregates tracks, builds generated questions, runs validate()
│  ├─ python.py      Python topics, questions, exercises
│  ├─ sql.py         SQL topics, questions, exercises
│  ├─ data_science.py, machine_learning.py, generative_ai.py,
│  ├─ backend.py, projects.py
│  ├─ extended.py    17 extra track packs (languages, CS, AI/ML, data, ops, HR)
│  └─ generated.py   nine grounded study questions per authored topic
├─ seed.py           idempotent upsert of authored content
├─ schedule.py       daily block allocation (60/45/45/30/30 by default)
├─ progress.py       EMA knowledge, weak topics, SM-2, dashboard aggregates
├─ evaluation.py     deterministic rubric + bounded optional LLM refinement
├─ interviewer.py    session state machine (start → answer → finalise)
├─ coding.py         isolated runner: Python subprocess, in-memory SQLite, static checks
├─ company.py        evidence classification, SSRF-guarded page fetcher
├─ skills.py         JD → skill extraction and curriculum mapping
├─ integration.py    discovered_jobs / job_applications → preparation plans
├─ routes.py         all HTML pages and JSON endpoints under /coach
├─ cli.py            python -m app.coach.cli
└─ templates/        Jinja pages + coach_nav.html partial
```

The module is **additive**. It registers its tables through the existing
`init_db()`, mounts one router in `app/api/main.py`, and adds a single nav link
plus a `{% block head %}` hook to `base.html`. No existing table, route or
template behaviour was changed.

### Data model

Fifteen tables, all prefixed conceptually with `coach_` in code but named as
specified:

| Table | Purpose |
|---|---|
| `learning_profiles` | One learner: target role/company, daily minutes, schedule blocks, timezone. |
| `curriculum_topics` | Authored topic: track, difficulty, explanation, key points, 3 answer levels, tags. |
| `learning_sessions` | A study event (learn / practice / revision) with duration and outcome. |
| `question_bank` | Authored questions: prompt, level, must-mention, keywords, avoid list, model answers, follow-ups. |
| `company_question_bank` | Company questions with `VERIFIED` / `REPORTED` / `PREDICTED` evidence and source URLs. |
| `interview_sessions` | A mock interview: format, mode, company, question order, score, summary. |
| `interview_answers` | One answer: text, 5 dimension scores, matched/missing points, model answer shown. |
| `coding_exercises` | Exercise definition: harness, cases, starter code, solution, complexity, narrative. |
| `coding_submissions` | Every run: code, pass/fail per case, output, error, duration, score, feedback. |
| `revision_schedule` | SM-2 state: ease, interval, repetitions, lapses, due date. |
| `knowledge_scores` | Per-topic EMA knowledge score with attempt count and last evidence. |
| `weak_topics` | Open/resolved weaknesses with the triggering score and reason. |
| `company_research` | Company dossier: status, sources, tech stack, process notes, evidence note. |
| `job_preparation_plans` | Plan per discovered job: status, interview time, roadmap, priority topics, progress. |
| `learning_progress` | One row per day: minutes, topics, questions, coding passes, revisions, average score. |

Indexes cover the hot paths (`profile_id + activity_date`, `topic_id`,
`session_id`, `due_at`, `company`, `job_id`), and unique constraints prevent
duplicate questions, scores and plans.

---

## 3. How answers are scored

Five dimensions with fixed weights:

| Dimension | Weight | Signals |
|---|---|---|
| Technical correctness | 35% | Coverage of must-mention concepts, penalties for wrong claims and absolutes. |
| Conceptual understanding | 20% | Causal connectives ("because", "so that"), mechanism markers. |
| Practical knowledge | 20% | Project/example markers, numbers, tool names, trade-off language. |
| Clarity | 15% | Sentence length, filler ratio, repeated words, grammar rules. |
| Structure | 10% | Definition → mechanism → example → limitation ordering. |

The rubric is deterministic and explainable: every score comes with
`correct_points`, `missing_points`, `notes`, and the model answer. Caps stop
memorisation from scoring well:

- under 15 words → capped at 25;
- under 35 words → capped at 55;
- key concepts missing → capped at 60;
- keyword-stuffed (high coverage, no connectives, no example) → capped at 65;
- no concrete example under 80 words → capped at 75.

Negated claims are handled: "it does **not** remove hallucination" is not
penalised as if you had claimed it does.

An optional Ollama pass (`qwen2.5:3b` by default) can add short qualitative
notes, but it is bounded: it cannot lift an answer above the deterministic
caps, and the final score is always recomputed from the five weighted
dimensions. With no Ollama running, every feature still works.

The session score is the **mean of the per-answer scores**, so a session built
from thin answers cannot be inflated by averaging uncapped dimensions.

![Interview feedback](screenshots/coach-interview.png)

---

## 4. Coding and SQL runner

`/coach/practice/<slug>` runs your code in a child process:

- Python: `python -I -S` in a temporary directory, 20 s timeout, no network
  modules, blocked imports (`os`, `sys`, `subprocess`, `socket`, `shutil`,
  `ctypes`, `multiprocessing`, `threading`, `urllib`, `requests`, `httpx`,
  `pickle`, `marshal`, `importlib`), blocked `eval`/`exec`/`open`/`pathlib`,
  and a static scan before execution.
- SQL: a fresh **in-memory** SQLite database per run, 6 s timeout, write and
  DDL statements rejected.
- Static tracks (e.g. design questions): structural checks with explicit
  required constructs.

Each submission stores per-case results, output, error, duration and a score,
and the page shows the edge cases, complexity, an improved solution and a
spoken interview narrative.

**This is best-effort isolation, not a hardened sandbox.** It is designed for
running your own exercises on your own machine. Do not paste untrusted code
from the internet into it.

![Coding practice](screenshots/coach-practice.png)

---

## 5. Company research and evidence rules

The coach never invents company questions and never claims an official answer
key. Every company question carries one of three labels:

- **VERIFIED** — published by the company (careers page, engineering blog,
  official process description), with the source URL.
- **REPORTED** — pasted by you from a candidate report, labelled as
  candidate-reported and **not** company-endorsed.
- **PREDICTED** — generated from the job description and the curriculum. It is
  a study prompt, not a claim about the company.

The fetcher only follows same-origin public HTML links (max 4 pages, 500 KB,
10 s), refuses loopback/private IPs, non-HTTP schemes and non-standard ports,
and records failures instead of guessing. When nothing can be fetched, the page
says "evidence unavailable" and shows only the JD-derived predictions.

Platform policy: Glassdoor, LeetCode, Blind and LinkedIn require login and
forbid automated access, so the coach never scrapes them - paste the question
text into the reported-experience form instead. Reddit and public blogs can be
fetched from a URL only when `robots.txt` allows it. The company page also
generates normal search links for those platforms so you can read them
yourself. No company question is ever presented as official without a
company-owned source.

![Company research](screenshots/coach-company.png)

### Dynamic role prep (company + role)

`/coach/company/{slug}` has a **Build a role prep pack** form (CLI:
`python -m app.coach.cli prep "Google" --role "AI Developer"`). Given a
company and a role, optionally a job description, an official URL and a pasted
candidate report, it produces:

1. **Concepts to learn** — ranked authored topics, balanced across tracks
   (max 4 per track), each with level, estimated minutes and a link to the
   full lesson. Generic role families (AI/ML, data analyst, data engineer,
   Python/backend, frontend, DevOps) add canonical skills; no employer list is
   hardcoded.
2. **Technical questions with answers** — one or two authored bank questions
   per concept, with the full interview answer, follow-ups, common mistakes
   and must-mention criteria. When a topic has no bank question, a question is
   derived from the authored explanation and key points instead of inventing
   content.
3. **Behavioural questions** — five role templates with STAR guidance
   grounded in `config/profile.yaml` projects. If the profile has no project
   for a skill, the guidance says so honestly.
4. **Gaps** — skills with no authored topic anywhere in the curriculum are
   listed as gaps, never filled with fabricated lessons.
5. **Reported questions** — only the questions actually present in the text
   you pasted, labelled REPORTED with your source URL.
6. **Verified statements** — only when the official URL was fetched and it
   documents the process.

A company's real question bank is not public. The pack therefore never says
"Google asked this"; it says which items are predicted practice, which came
from your report and which (if any) a company page proved.

![Dynamic role prep](screenshots/coach-prep.jpeg)

---

## 6. Job Agent integration

The coach reads the agent's existing tables directly:

1. `discovered_jobs` + `job_applications` are scanned by `/coach/plan/sync`.
2. The job description is parsed into skills (`skills.py`), then mapped to
   curriculum topics.
3. A gap analysis lists matched and missing skills with a coverage percentage.
4. A `job_preparation_plans` row is created or updated per job.

Rules:

- A **discovered job is not an interview.** Only `status ==
  "interview_scheduled"` (with `interview_at`) creates an interview plan,
  revision items and countdown; otherwise the plan stays in `preparing` with a
  note saying no interview is scheduled.
- Plan progress is recomputed from `knowledge_scores` for the priority topics.
- No application is created, modified or submitted by the coach.

---

## 7. Daily plan

Default 3–4 hour allocation, adjustable in the UI or with `POST /coach/schedule`:

| Block | Minutes | Mode |
|---|---|---|
| Learn concepts | 60 | learn |
| Coding and SQL practice | 45 | practice |
| Data Science / AI practical | 45 | practice |
| Interview questions | 30 | interview |
| Revision and communication | 30 | revision |

`learning_progress` stores one row per day, so the 14-day chart is real history,
not an estimate. The streak counts consecutive days with recorded activity.

---

## 8. Setup

The coach ships with the agent; no extra install.

```powershell
cd job-agent
python -m app.cli init-db      # creates the coach tables alongside the agent's
python -m app.cli serve        # http://127.0.0.1:8077/coach
```

Content is seeded lazily on the first coach request (566 topics, 8,466 questions,
70 exercises) and is idempotent, so re-running never duplicates rows.

Optional local model:

```powershell
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

If Ollama is absent the coach silently uses the deterministic path.

### Separate database for demos

```powershell
$env:JOB_AGENT_DATA_DIR="$env:TEMP\coach-demo"
python -m app.cli init-db
python scripts\coach_demo.py
python -m app.cli serve --port 8092
```

`scripts/coach_demo.py` builds a throwaway database by calling the same
functions the HTTP routes call. The screenshots in this document were taken
from that demo database, which is why the company and job names are fictional
("Acme Analytics"). The numbers in them are produced by the real scorer.

### CLI

```text
python -m app.coach.cli seed      create or refresh curriculum, questions, exercises
python -m app.coach.cli sync      build plans from discovered jobs and applications
python -m app.coach.cli stats     print dashboard aggregates as JSON
python -m app.coach.cli research  "Acme Analytics" --website https://acme.example \
                                  --jd path\to\jd.txt
```

---

## 9. JSON API

| Endpoint | Method | Returns |
|---|---|---|
| `/coach/api/health` | GET | Counts of topics, questions, exercises, companies, plans. |
| `/coach/api/stats` | GET | Dashboard aggregates. |
| `/coach/api/topics` | GET | Topic list, optional `?track=`. |
| `/coach/api/topics/{slug}` | GET | Topic, questions, exercises, history. |
| `/coach/api/due` | GET | Due revision items. |
| `/coach/api/answer` | POST | `{question_id, answer}` → score, dimensions, feedback. |
| `/coach/api/sync` | POST | Rebuild plans from the job agent's tables. |

All endpoints are local-only and unauthenticated, like the rest of the
dashboard. Bind to `127.0.0.1` (the default) rather than `0.0.0.0`.

---

## 10. Tests

```powershell
python -m pytest tests -q
```

131 tests pass, of which 91 are coach tests:

| File | Tests | Covers |
|---|---|---|
| `test_coach_content.py` | 13 | Track integrity, required fields, 3 answer levels, unique slugs. |
| `test_coach_evaluation.py` | 11 | Weights, caps, memorisation resistance, negation handling, LLM bounds. |
| `test_coach_coding.py` | 27 | Python/SQL/static harnesses, blocked code, failing cases, scoring. |
| `test_coach_interview.py` | 8 | Start/answer/finalise, weak topics, revisions, company questions. |
| `test_coach_company.py` | 9 | Evidence labels, SSRF refusal, reported experiences, upserts. |
| `test_coach_integration.py` | 7 | Skill extraction, gap analysis, `interview_scheduled` gate, plan progress. |
| `test_coach_progress.py` | 7 | EMA knowledge, weak topics, SM-2 scheduling, dashboard stats. |
| `test_coach_api.py` | 9 | Every page renders, forms work, JSON endpoints, 404s. |

`scripts/coach_smoke.py` re-checks every page against a running server.

---

## 11. Limitations

- **The coding runner is not a security boundary.** It is best-effort
  isolation for your own code. Blocked patterns are a guardrail, not a
  guarantee.
- **The rubric is heuristic.** It rewards structure and specificity; it can
  still misread a genuinely good answer that avoids the expected vocabulary.
  Read the feedback, not just the number.
- **The LLM is optional and small.** `qwen2.5:3b` adds notes, never the score.
  It is not used to invent company facts.
- **Company research is only as good as the evidence you give it.** Without a
  website or a pasted report, everything is `PREDICTED` from the job
  description, and the page says so.
- **Reported-question extraction is sentence-based.** It keeps the text you
  pasted, so a sentence that mixes context with a question is stored whole
  rather than rewritten.
- **No official answer keys.** The three answer levels are authored study
  material, not employer statements.
- **No multi-user auth.** It is a personal, local tool.
- **No interview audio.** Answers are typed; speaking practice is a habit the
  UI prompts but does not measure.

## 12. Roadmap

- Whisper-based spoken-answer transcription and pacing feedback.
- Resume-to-JD rewriting inside the plan page, reusing `app/materials/`.
- Exportable weekly coaching report (Markdown/PDF).
- Per-company question sets imported from saved reports with deduplication.
- Optional Postgres backend for the shared schema.

---

Back to the [project README](../README.md) · [User guide](USER_GUIDE.md) ·
[Architecture](ARCHITECTURE.md)
