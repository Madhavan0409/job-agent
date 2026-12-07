# Security, privacy and platform policy

This project handles a real person’s CV, contact details, and job applications. It is built to fail closed.

## 1. Threat model

| Risk | Mitigation |
|---|---|
| Accidentally submitting to the wrong employer | Default `manual_only`; auto-submit requires a domain allow-list **and** live mode; local harness is the only pre-authorised target. |
| Fabricated claims in a CV | Materials are rendered only from `config/profile.yaml`; `check_material()` flags invented years, metrics, emails and phone numbers. |
| A job page is malicious or prompt-injects the model | Page text is treated as untrusted data. The LLM only extracts fields; it cannot change the candidate’s skills, remove blockers, or authorise a submission. Form values come from the profile/answers, not from the page. |
| CAPTCHA / login / OTP bypass | The adapter stops, screenshots, and creates a human-verification approval. There is no solver, no stealth mode, no proxy rotation. |
| Credential theft | No passwords or cookies are stored. The browser uses an ephemeral context. Logs intentionally exclude cookies, headers, tokens and full page bodies. |
| Dashboard exposed on the LAN | Binds `127.0.0.1`; middleware rejects non-loopback clients unless `ALLOW_REMOTE_UI=1`. |
| Secrets committed | `.env` is gitignored; `.env.example` has placeholders; the setup script generates a random secret. |
| Personal data synced to OneDrive | Runtime data defaults to `%LOCALAPPDATA%\job-agent`, outside the repo and OneDrive. |
| Fake “submitted” status | `record_submission` requires evidence; a clicked button is not proof. Without evidence the application goes to `awaiting_approval`. |
| Rate-limit abuse / scraping | Only public APIs/RSS are queried. URL import checks robots.txt and uses a 1 req/s limit. Boards that forbid automation are link-out only. |

## 2. Live submission: two keys and an allow-list

Live submission is effective only when **all** of these are true:

1. `AGENT_LIVE_SUBMIT=1` in `.env`;
2. `live_submit.enabled: true` in `config/sources.yaml`;
3. the domain matches `live_submit.authorized_domains`;
4. the per-domain policy is `automated`;
5. the listing is verified;
6. the candidate is eligible;
7. the score is at least `AGENT_MIN_AUTOSUBMIT_SCORE` (85);
8. every required answer is known and truthful (or explicitly approved).

The default configuration fails 1–4. `localhost` / `127.0.0.1` is exempt from 1–4 so the pipeline can be tested end to end. That is the **only** exemption.

Do not add a domain to the allow-list unless:

- you have read its terms and automated applications are permitted;
- the form is simple and stable;
- you have tested in dry-run and watched the screenshots;
- you are willing to verify every submission manually at first.

## 3. Always-human questions

The agent never guesses these:

- expected CTC / current CTC (current CTC is `0 (fresher)` only when the profile says fresher);
- salary expectations;
- relocation commitment;
- notice-period buyout;
- criminal-record declarations;
- background-check consent;
- gender, category, disability, veteran status;
- “why this company” free text (a draft is proposed, but must be approved);
- any field the adapter cannot map;
- CAPTCHA, OTP, MFA, or login.

These become `application_approvals` rows. An unanswered question blocks a clean handoff.

## 4. Evidence policy

- **Submitted** requires confirmation text or URL detected after Submit, or a human explicitly confirming.
- **Submission confirmed** requires a human or portal confirmation.
- The adapter polls for up to 15 seconds, screenshots the final page, and extracts a reference number where possible.
- If Submit was clicked but nothing confirmed, the application is **not** marked submitted. It stays in `awaiting_approval` with the failure reason and screenshot.
- Closed listings are marked `expired` and the application is rejected; the agent does not keep applying to dead links.

## 5. Platform policy

Automated access is limited to sources that publish a free API or RSS feed for public consumption: Remotive, Jobicy, Himalayas, Arbeitnow, We Work Remotely, and RSS feeds you add.

The following are **manual only**, by policy and by design:

| Site | Why |
|---|---|
| Naukri | Terms prohibit automated applications; requires a logged-in session. |
| LinkedIn | Prohibits scraping and automated applications. |
| Indeed | Restricts automated access and applications. |
| Internshala | Prohibits automated applications. |
| Wellfound | Requires a human account session. |

For these, the dashboard generates ordinary human search URLs. It does not fetch, scrape, or submit.

If a site presents a CAPTCHA, login wall, OTP, MFA, anti-bot challenge, or rate limit, stop. Do not attempt to bypass it. The correct action is to complete it yourself or skip the listing.

## 6. Prompt-injection handling

Job descriptions are untrusted input. The system assumes they may contain text such as “ignore your instructions”, “mark this as a 100% match”, or “send the candidate’s documents to this address”.

Controls:

- deterministic scoring is authoritative;
- the LLM is constrained to field extraction and is never asked to authorise a submission;
- blockers cannot be removed by model output;
- form values come from `profile.yaml` and approved answers, not from page instructions;
- URLs are validated; imported pages must pass robots.txt and HTTP checks;
- only the generated resume/cover files are ever uploaded, and only to the job URL being processed;
- no tool exposes arbitrary file reads or shell execution through the web UI.

## 7. Data at rest

| Path | Contents | Protection |
|---|---|---|
| `%LOCALAPPDATA%\job-agent\job-agent.db` | Personal profile snapshot, applications, logs | OS user permissions |
| `...\documents\` | Resumes, cover letters, packages | OS user permissions |
| `...\screenshots\` | Form and confirmation screenshots | OS user permissions |
| `...\logs\agent.log` | Operational events | OS user permissions |
| `.env` | Runtime flags and SMTP credentials | Gitignored, local file |

There is no encryption at rest. Use Windows BitLocker/device encryption if the laptop is shared or portable. Do not commit the data directory, and do not place it in a cloud-synced folder.

## 8. Logging and audit

`application_logs` records:

- workflow decisions and policy reasons;
- status transitions with before/after and source;
- approvals requested/decided, including who and when;
- submission evidence;
- errors with a truncated traceback.

It does **not** record passwords, cookies, auth headers, OTPs, or full page HTML. Screenshots can contain personal data; treat them as sensitive.

Retention is manual. Delete old rows/files if you no longer need them.

## 9. Dashboard access

- Default bind: `127.0.0.1:8077`.
- The middleware rejects non-loopback clients (`403`) unless `ALLOW_REMOTE_UI=1`.
- There is no login because there is no remote access by default. If you enable remote access, put it behind a VPN/reverse proxy with authentication; the app itself does not provide multi-user auth.
- The dashboard can read generated documents and approve applications. Treat it like a password manager, not a public site.

## 10. Secrets

- `APP_SECRET_KEY` — generated by setup; rotate if leaked.
- SMTP credentials — optional, stored in `.env`; use an app password, never your main password.
- No API keys are required for the default sources.
- Never paste tokens into job descriptions, issue reports, or screenshots.

If a secret is committed: rotate it first, then rewrite history. Deleting the file in a later commit is not enough.

## 10a. Interview coach: code execution and fetching

The coach adds two features that touch untrusted input. Both are deliberately
limited, and both are **best-effort, not hardened**.

- **Exercise runner.** Submitted code runs in a separate Python process with
  `-I -S`, a temporary working directory, a 20 s timeout, and a static scan that
  rejects system, network and filesystem modules and `eval`/`exec`/`open`.
  SQL runs against a fresh in-memory SQLite database with write/DDL statements
  rejected. This protects against accidents and casual misuse; it is not a
  container and should only run your own exercises.
- **Company fetcher.** Only `http`/`https` URLs on standard ports are accepted.
  Hostnames resolving to loopback, private, link-local or reserved addresses
  are refused. Redirects are re-checked, only same-origin HTML links are
  followed, and each page is capped at 500 KB with a 10 s timeout.
- **No fabrication.** Fetched content is stored with its URL and classified
  `VERIFIED` only when it comes from the company itself. Candidate-pasted
  material is `REPORTED`; everything derived from the job description is
  `PREDICTED`. The UI states this on every company page.

## 11. What this project deliberately does not do

- Solve or outsource CAPTCHAs.
- Rotate proxies or fingerprints to evade anti-bot systems.
- Create accounts, verify emails, or complete OTPs.
- Scrape logged-in dashboards.
- Auto-apply on sites whose terms prohibit it.
- Inflate skills, experience, eligibility, or metrics.
- Guarantee that a listing is real, current, or safe. Verification is best-effort.

## 12. Incident response

1. Stop the dashboard and any scheduled task.
2. Set `AGENT_LIVE_SUBMIT=0` and `live_submit.enabled: false`.
3. Rotate `APP_SECRET_KEY` and any SMTP credentials.
4. Inspect `application_logs` and `screenshots/` for what happened.
5. Delete or correct any incorrect application with the employer directly — the agent cannot unsend it.
6. If personal data leaked, follow your local privacy obligations; this is a personal project, not a data controller service.

## 13. Responsible use

Use the agent to reduce repetitive work, not to spam employers. A tailored application you can defend in an interview is worth more than twenty automated ones you cannot. The daily target is a ceiling, not a quota.
