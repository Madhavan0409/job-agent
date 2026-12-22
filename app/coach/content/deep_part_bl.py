"""Deep-topic blueprints, batch BL: IaC, CSRF, requirements, test fixtures,
HTML semantics and Compose recomposition.

Six full-depth entries from the technical tracks. Each follows the
hand-written format in ``deep_topics``: the mechanism, real trade-offs, a
runnable example with its exact output, a debugging case, five answered
follow-ups, a spoken answer and a project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ops-iac": {
        "depth": "full",
        "intro": (
            "In one sentence: infrastructure as code replaces 'run these commands on that "
            "server' with a declared desired state, a plan that shows the difference from "
            "reality, and an idempotent apply that converges to it. This lesson covers the "
            "mechanism, where it breaks, runnable code with its exact output, a drift "
            "debugging case and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Infrastructure as code (IaC) is the practice of describing infrastructure - "
            "networks, servers, databases, DNS, permissions, schedules - in versioned files "
            "that a tool reads, compares with the recorded and real state, and reconciles. "
            "The unit is a resource with a desired configuration; the tool's job is to "
            "compute the smallest set of changes that makes reality match the declaration. "
            "The state file is the tool's memory of what it created, not the truth about the "
            "world."
        ),
        "why": (
            "Hand-run commands are unversioned, unreviewable and unrepeatable: nobody knows "
            "what was done to production last month. IaC makes changes reviewable before they "
            "happen (the plan), repeatable across machines and environments, recoverable "
            "after disaster, and auditable in git. Idempotency means running it twice is "
            "safe - the second run does nothing - which is what makes automation "
            "trustworthy. The cost is that a wrong declaration becomes a wrong plan, and a "
            "stale state file becomes a confident lie."
        ),
        "where": [
            "Terraform/OpenTofu for cloud resources, DNS and permissions",
            "Kubernetes manifests, Helm charts and Kustomize overlays",
            "Ansible playbooks and cloud-init for machine configuration",
            "Docker Compose for a local topology",
            "Windows Task Scheduler or systemd units declared in scripts",
            "CI pipeline definitions (GitHub Actions and friends) as code",
        ],
        "how": [
            "Write the desired state as named resources with attributes.",
            "The tool parses the config and resolves references into a dependency graph.",
            "It loads the state backend - the mapping from a config name to a real resource id - and optionally refreshes reality.",
            "It diffs desired against current and produces a plan: create, update in place, replace, delete.",
            "A human reviews the plan: count, addresses, and every destructive action.",
            "Apply executes the plan in dependency order, writing new ids to state as it goes.",
            "The next plan is empty - convergence. A non-empty plan is new config or drift.",
            "In CI: plan on every pull request, apply only after merge, with a lock.",
        ],
        "tradeoffs": [
            "Declarative convergence vs imperative flexibility: declarative handles day-2 changes and drift; imperative scripts are better for one-off migrations and orchestration.",
            "State is powerful and dangerous: it maps names to real resources; lose it and the tool wants to create duplicates, leak it and it may expose secrets. A remote backend with locking and encryption is the team default.",
            "Plan size vs review quality: a huge plan hides one destructive line; small changes and clear addresses keep review honest.",
            "Immutable replace vs in-place update: replacement is cleaner but can mean downtime and data loss if the resource holds state.",
            "Drift detection vs noise: refreshing shows manual changes but is slow and can surprise you.",
            "Modules vs duplication: reusable modules encode policy but hide detail and need versioning.",
            "Secrets: variables and outputs end up in state; prefer secret-manager references and encrypt the backend.",
        ],
        "architecture": [
            "config: *.tf / manifests / playbooks - the desired state, versioned",
            "state backend: remote object storage plus a lock (for example S3 + DynamoDB, or a managed backend)",
            "provider plugins: translate resources into API calls",
            "plan graph: dependency order from references",
            "policy gate: lint, security scan, OPA/Conftest before apply",
            "apply runner: CI job with credentials, the lock and a human approval",
            "drift job: a scheduled plan that reports any non-empty diff",
        ],
        "worked_example": (
            "Desired declares web (port 8077, debug off) and worker (4 workers); reality has "
            "web with debug on and a legacy resource nobody remembers. The plan is: update "
            "web's debug, create worker, delete legacy - three actions, one destructive. "
            "Apply executes them and the second plan is empty. Then someone hotfixes web's "
            "port by hand: the next plan wants to change it back to 8077. That non-empty "
            "plan is drift, and the decision is whether to codify the manual change or let "
            "the tool revert it - never to edit the state file to make the plan quiet."
        ),
        "skeleton": """DESIRED = {
    "web": {"port": 8077, "debug": False},
    "worker": {"concurrency": 4},
}

ACTUAL = {
    "web": {"port": 8077, "debug": True},
    "legacy": {"enabled": True},
}

def plan(desired, actual):
    # TODO: create missing, update changed, delete extra
    ...

def apply(desired, actual):
    # TODO: execute the plan and return the converged actual
    ...
""",
        "implementation": """DESIRED = {
    "web": {"port": 8077, "debug": False},
    "worker": {"concurrency": 4},
}

ACTUAL = {
    "web": {"port": 8077, "debug": True},
    "legacy": {"enabled": True},
}


def plan(desired, actual):
    actions = []
    for name in sorted(desired):
        want = desired[name]
        have = actual.get(name)
        if have is None:
            actions.append(("create", name, dict(want)))
        else:
            changed = {k: v for k, v in want.items() if have.get(k) != v}
            if changed:
                actions.append(("update", name, changed))
    for name in sorted(actual):
        if name not in desired:
            actions.append(("delete", name, dict(actual[name])))
    return actions


def apply(desired, actual):
    for action, name, payload in plan(desired, actual):
        if action == "create":
            actual[name] = dict(payload)
        elif action == "update":
            actual[name].update(payload)
        else:
            del actual[name]
    return actual


print("initial plan:", plan(DESIRED, ACTUAL))
apply(DESIRED, ACTUAL)
print("after apply:", ACTUAL)
print("second plan:", plan(DESIRED, ACTUAL))
ACTUAL["web"]["port"] = 9999
print("drift plan:", plan(DESIRED, ACTUAL))
print("converged:", apply(DESIRED, ACTUAL) == DESIRED)""",
        "line_notes": [
            "plan() is pure: it reads both dicts and returns actions, which is why a plan can be tested and reviewed before anything changes.",
            "The update payload holds only the changed attributes, not the whole resource - the smallest diff is the safest plan.",
            "Deletion comes from resources present in reality but absent from desired; that is the line reviewers must see.",
            "sorted() makes the plan deterministic, so two runs on the same inputs print the same order.",
            "After apply, plan() is empty: convergence is the property that makes reruns safe.",
            "The drift check mutates ACTUAL behind the tool's back, exactly like a manual hotfix.",
        ],
        "expected_output": """initial plan: [('update', 'web', {'debug': False}), ('create', 'worker', {'concurrency': 4}), ('delete', 'legacy', {'enabled': True})]
after apply: {'web': {'port': 8077, 'debug': False}, 'worker': {'concurrency': 4}}
second plan: []
drift plan: [('update', 'web', {'port': 8077})]
converged: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "`terraform plan` says 'No changes' but the server behaves differently. Separate "
            "the three states first: configuration (what you declared), state (what the tool "
            "remembers) and reality (what is running). A clean plan with wrong behaviour "
            "usually means reality drifted but state was not refreshed, or you are planning "
            "against the wrong workspace or backend - a plan against the wrong state file "
            "always looks clean. Run a refresh/plan, compare the resource address and "
            "attributes, and check the backend before touching anything. Do not 'fix' it by "
            "editing state by hand: import the real resource, change the config, and let the "
            "plan show the change. If the plan wants to destroy and recreate a database "
            "because an immutable attribute changed, stop and read every line; a moved block "
            "or a two-step migration is safer than apply."
        ),
        "followups": [
            {
                "q": "Why is an idempotent apply better than a shell script that creates resources?",
                "a": "A shell script encodes steps, so rerunning it repeats side effects: the second run fails on an existing resource or duplicates it. Apply encodes the end state: it compares and acts only on the difference, so the second run is a no-op and a partial failure can be retried. The script is still right for one-time bootstrapping that has no provider - which is exactly what scripts/setup_windows.ps1 is.",
            },
            {
                "q": "Why keep state in a remote backend with locking?",
                "a": "State is the mapping from a name in config to a real resource id. If two engineers apply with different local copies, both think they own the resource and one plan is wrong; a lock serialises applies. A remote backend also gives CI one source of truth, encryption at rest, versioning for rollback and access control. Local state is fine for one developer until the first second machine.",
            },
            {
                "q": "What is drift, and what do you do about it?",
                "a": "Drift is a difference between declared state and reality caused by changes outside the tool - a hotfix, a console click, an expiring certificate. Detect it with a scheduled plan, then choose: codify the manual change in config if it was right, or let apply revert it if it was not. Never silence the plan by editing state; that hides the divergence until the next real change.",
            },
            {
                "q": "When would you deliberately use an imperative script instead?",
                "a": "One-time bootstrap (create the state bucket, the first account, the local venv), data migrations that must run exactly once, and orchestration across systems with no provider. The healthy pattern is imperative bootstrap then declarative steady state. This repo shows both: setup_windows.ps1 bootstraps, install_schedule.ps1 converges the scheduled task.",
            },
            {
                "q": "How do you keep secrets out of IaC?",
                "a": "Do not put literal secrets in variables, outputs or resource arguments that end up in state. Reference a secret manager (or read an env var at apply time through a provider), mark values sensitive so plans do not print them, encrypt the state backend and restrict who can read it, and rotate anything that has ever been in state. Some resources store the secret in state even when the config only references it.",
            },
        ],
        "spoken_answer": (
            "Infrastructure as code is a convergence loop: I declare resources, the tool "
            "loads its state, compares with reality, and shows me a plan before it changes "
            "anything. Apply executes that plan and records the result, so a second run is a "
            "no-op. The state file is the dangerous part - it maps names to real resources and "
            "may contain secrets - so teams keep it remote, locked and encrypted. I review the "
            "plan for destructive actions, and when reality diverges I treat it as drift: "
            "either codify the change or let the tool revert it, never edit state by hand. "
            "Imperative scripts remain right for one-time bootstrap, which is why this repo "
            "has both a setup script and an idempotent scheduled-task script."
        ),
        "project_drill": [
            {
                "q": "scripts/install_schedule.ps1 calls Register-ScheduledTask -Force with a task name, action, trigger and settings. How is that declarative convergence rather than a shell script?",
                "a": "The desired end state is the task definition; -Force replaces the existing task with that definition, so running it twice leaves one task instead of a duplicate. Idempotency comes from addressing the resource by name and applying the full spec, not from a Test-Path check first. What it does not do is remove tasks you no longer declare - like a plan that only creates and updates - so cleanup stays manual.",
            },
            {
                "q": "scripts/setup_windows.ps1 is a bootstrap script. Which steps are idempotent and which are not?",
                "a": "Idempotent by intent: it creates .venv only if missing, copies .env only if absent, and generates the secret only when it creates the file. Not convergent: pip install runs every time (it can upgrade and silently change the environment), the Playwright check reruns, and nothing is ever removed. That is acceptable for one-time bootstrap but is exactly why it is not a provisioning tool: rerunning can change versions behind your back.",
            },
            {
                "q": "config/*.yaml is desired configuration read at runtime while .env overrides it. How is that like config versus state?",
                "a": "The YAML files are the declared configuration - profile, preferences, sources - and they are versioned. .env is environment-specific input, and app/config.py loads it with override=False so a real environment variable wins over the file. Live submission even needs both keys to agree (AGENT_LIVE_SUBMIT and live_submit.enabled), which is a plan gate: declared intent alone cannot take the dangerous action.",
            },
            {
                "q": "docs/ARCHITECTURE.md keeps runtime data in %LOCALAPPDATA%/job-agent instead of the repository. Why is that an IaC principle?",
                "a": "Because state and data are not configuration. The SQLite database, generated documents and browser profiles are mutable artefacts of running the system; committing them would be committing state, with personal data in it. The repo stays declarative and shareable, the machine keeps the runtime state - the same split as an IaC repo versus its remote state backend.",
            },
            {
                "q": "There is no Terraform, Dockerfile or CI workflow in this repo. If you had to deploy it tomorrow, what would you codify first?",
                "a": "First the runtime contract: a pinned Python environment and the variables listed in .env.example, ideally a container image built once and referenced by digest. Then the service definition (port 8077, loopback-only, a scheduled task or systemd unit), then a health check against /health, and only then storage location and backup. The scheduled-task script is the existing model: one named resource, one desired definition, rerunnable.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a 'cache' resource with {'ttl': 60} "
            "to DESIRED and predict the new plan before running. Then change ACTUAL['worker'] "
            "by hand and explain why the next plan reports it."
        ),
        "common_errors": [
            "Editing the state file to silence a plan",
            "Applying without reading the destructive actions",
            "Storing state only in git or only on one laptop",
            "Using one workspace/state file for dev and production",
            "Referencing 'latest' tags so a plan cannot be reproduced",
            "Putting secrets in variables and assuming they are hidden",
            "Running apply in parallel without a lock",
        ],
        "modifications": [
            "Add a 'protect' set so plan() refuses to delete protected resources.",
            "Add dependency ordering so a new web resource waits for the database.",
            "Make apply() return the executed actions and assert the second plan is empty.",
        ],
        "challenge": (
            "Extend the reconciler with create-before-delete ordering, and write a test "
            "showing that a rename becomes a replace (delete plus create) unless you declare "
            "it as a move."
        ),
        "interview": [
            {"q": "What problem does IaC solve, and what does it not solve?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you manage Terraform state for a team?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "A plan wants to recreate production. What do you do?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sec-csrf": {
        "depth": "full",
        "intro": (
            "In one sentence: CSRF makes the victim's browser send an authenticated request "
            "the user never intended, and the defence is to require something a cross-site "
            "attacker cannot supply. This lesson covers the mechanism, token designs and "
            "their trade-offs, runnable validation code with its exact output, a real 403 "
            "debugging case and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Cross-Site Request Forgery is an attack where a malicious page causes the "
            "victim's browser to send a state-changing request to another origin. The "
            "browser attaches ambient credentials - cookies, HTTP auth, client certificates, "
            "even a trusted network position - and the server sees a valid-looking request "
            "from a real session. The attacker cannot read the response because of the "
            "same-origin policy, but the side effect (change email, approve an application, "
            "transfer money) has already happened."
        ),
        "why": (
            "Authentication answers 'who is this?', not 'did they intend this?'. A cookie is "
            "attached by the browser, not chosen by the user, so possession of the session is "
            "not proof of intent. The defence is to require something the attacker's "
            "cross-site page cannot supply: an unpredictable token tied to the session, a "
            "header that triggers a CORS preflight, or a cookie the browser will not send "
            "cross-site."
        ),
        "where": [
            "HTML form POSTs on cookie-authenticated sites",
            "Admin panels and dashboards",
            "OAuth connect/callback flows, where the 'state' parameter is the CSRF token",
            "JSON APIs that authenticate from cookies instead of an Authorization header",
            "Local dashboards exposed on a LAN with a token cookie",
        ],
        "how": [
            "Never mutate state on GET or HEAD; use POST, PUT, PATCH or DELETE.",
            "Set session cookies HttpOnly, Secure under HTTPS, and SameSite=Lax or Strict.",
            "Issue an unpredictable synchronizer token bound to the session; embed it in forms or a header.",
            "Validate it server-side with compare_digest on every unsafe method, and rotate it at login and logout.",
            "Alternatively require a custom header (X-CSRF-Token) for JS clients: cross-origin forms cannot set it and CORS preflight blocks the rest.",
            "Check Origin/Referer as defence in depth, never as the only check.",
            "Re-authenticate for sensitive operations.",
            "Remember that XSS defeats CSRF tokens: the attacker is already same-origin.",
        ],
        "tradeoffs": [
            "Synchronizer token: strong and server-validated, but needs state, template integration and a shared session store.",
            "Double-submit cookie: stateless, but the cookie must be readable by JS (not HttpOnly), and a subdomain or network attacker can set cookies - sign the token.",
            "SameSite=Lax: nearly free and stops cross-site POSTs, but top-level GET navigation still sends the cookie, so never mutate on GET. Strict breaks inbound links and OAuth callbacks.",
            "Per-request one-time tokens: strongest against replay, but break multi-tab and the back button.",
            "Origin check: simple, but proxies and some clients omit Referer - treat it as secondary.",
            "Custom header: clean for fetch-based APIs, useless for plain HTML forms.",
        ],
        "architecture": [
            "browser: a form carries a hidden token, or JS sends a header",
            "cookie: HttpOnly + SameSite=Lax session id",
            "server middleware: reject unsafe methods without a valid token for the session",
            "token store: session record, or a signed double-submit cookie",
            "origin check: compare Origin with the expected host",
            "sensitive action: re-auth or an explicit confirmation",
            "tests: a cross-site form harness that must fail",
        ],
        "worked_example": (
            "A form carries nonce-1 signed over session-42. Replaying it in another session "
            "fails because the MAC input includes the session id. Tampering with the nonce "
            "fails because the MAC no longer matches. An empty token fails before any "
            "comparison. The double-submit variant only compares two cookie values - it "
            "defends only if the attacker can neither set nor read the cookie, which is why "
            "HttpOnly and the SameSite story matter."
        ),
        "skeleton": """import hashlib
import hmac

SECRET = b"demo-server-secret"
SESSION = "session-42"

def issue(session_id, nonce):
    # TODO: HMAC the session and nonce, return "nonce.mac"
    ...

def check(session_id, token):
    # TODO: parse, recompute, compare in constant time
    ...

def double_submit(cookie, form):
    # TODO: compare the two values in constant time
    ...
""",
        "implementation": """import hashlib
import hmac

SECRET = b"demo-server-secret"
SESSION = "session-42"


def issue(session_id, nonce):
    msg = f"{session_id}:{nonce}".encode()
    mac = hmac.new(SECRET, msg, hashlib.sha256).hexdigest()[:16]
    return f"{nonce}.{mac}"


def check(session_id, token):
    nonce, _, mac = token.partition(".")
    if not nonce or not mac:
        return False
    expected = issue(session_id, nonce).partition(".")[2]
    return hmac.compare_digest(mac, expected)


def double_submit(cookie, form):
    return bool(cookie) and hmac.compare_digest(cookie, form)


token = issue(SESSION, "nonce-1")
print("valid:", check(SESSION, token))
print("replayed in another session:", check("session-99", token))
print("tampered:", check(SESSION, "nonce-2" + token[7:]))
print("missing:", check(SESSION, ""))
print("double-submit match:", double_submit(token, token))
print("double-submit mismatch:", double_submit(token, "nonce-9.aaaa"))""",
        "line_notes": [
            "The MAC input is session_id:nonce, so a token issued for one session cannot be replayed in another.",
            "The nonce makes each token unique; a counter or timestamp would be predictable and need server-side storage.",
            "compare_digest avoids leaking the position of the first mismatch through timing.",
            "partition handles malformed input without raising; the guard rejects missing parts before comparing.",
            "Double-submit compares two copies of one value; it works only when the attacker can neither read nor set the cookie.",
            "The secret is fixed here for reproducible output; in real code it comes from the environment and is never printed.",
        ],
        "expected_output": """valid: True
replayed in another session: False
tampered: False
missing: False
double-submit match: True
double-submit mismatch: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports that every form returns 403 after logging in from a second tab. "
            "Reproduce with the exact cookies and form first: the token is probably one-time "
            "or was rotated at login, so the older tab holds a stale token. Check whether the "
            "token store is per-session or per-request, whether a load balancer shares it, and "
            "whether the form was cached. The opposite bug is worse: the token exists but the "
            "attack still works because the server validates the token from the cookie instead "
            "of the submitted field (an unsigned double-submit), or accepts it in the URL, "
            "where it leaks through Referer and logs. Diagnose by sending the same request "
            "four ways - no token, valid token, token from another session, cookie only - and "
            "by inspecting SameSite and Origin on a cross-site request. Fix the validation "
            "path first, then rotate tokens, and keep SameSite as defence in depth."
        ),
        "followups": [
            {
                "q": "Why doesn't CSRF protection help against XSS?",
                "a": "XSS runs in your origin, so it can read the token from the page or call the same APIs the user can. CSRF assumes the attacker can read or set nothing in your origin. Against XSS you need output encoding, CSP and no dangerous sinks - a CSRF token is not a mitigation.",
            },
            {
                "q": "Is SameSite=Lax enough on its own?",
                "a": "It covers the common cross-site POST, because Lax cookies are not sent on cross-site subresource or POST requests. It is not enough alone: top-level GET navigations still carry the cookie, so any state change on GET is still vulnerable; older browsers and some clients differ; and same-site subdomains can still forge requests. Use Lax plus tokens plus correct methods.",
            },
            {
                "q": "Why tie the token to the session instead of using one global token?",
                "a": "A global token is known to anyone who can obtain one - the attacker opens your page, reads the token and includes it in the forged request. Binding to the session or user means the attacker's token does not validate against the victim's session. Per-request binding goes further but costs multi-tab usability.",
            },
            {
                "q": "When is CSRF not relevant?",
                "a": "When credentials are not ambient: a JS client sending Authorization: Bearer from memory is not attached automatically by the browser, so a cross-site form cannot send it. The moment you store that token in a cookie and authenticate from the cookie, CSRF is back. Non-browser clients are out of scope too.",
            },
            {
                "q": "How do you protect a JSON API?",
                "a": "Require a custom header such as X-CSRF-Token (or Content-Type: application/json) that a cross-origin form cannot set; the browser preflights and your CORS policy can reject the origin. Combine with SameSite cookies and a session-bound token. Do not rely on 'JSON is not form-encodable' alone - no-cors fetch can still send text/plain.",
            },
        ],
        "spoken_answer": (
            "CSRF is about ambient authority: the browser sends the user's cookie for me, so a "
            "request from another site looks authenticated. The fix is to demand evidence of "
            "intent that the attacker's page cannot produce - a session-bound synchronizer "
            "token in a hidden field or header, validated on every unsafe method with a "
            "constant-time compare, plus SameSite cookies and no state changes on GET. "
            "Double-submit is the stateless variant, but it needs a signed, readable cookie and "
            "care with subdomains. SameSite alone is not enough because top-level GETs still "
            "send the cookie. And none of it protects against XSS, which runs in the same "
            "origin and can read the token."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py sets the remote-access cookie with httponly=True and samesite='lax'. What does each flag buy, and what does HttpOnly cost?",
                "a": "HttpOnly keeps JavaScript from reading the cookie, so XSS cannot steal it - good for a session credential. SameSite=Lax stops the browser sending it on cross-site POSTs, which is the main CSRF vector. The cost: a double-submit scheme needs a readable cookie, so you would split into an HttpOnly session cookie plus a separate non-HttpOnly CSRF cookie, or use a synchronizer token.",
            },
            {
                "q": "app/api/routes.py has state-changing POST forms - /run/daily (line 605), /approvals/{id}/decide (line 417) - with no CSRF token. Why is that defensible today, and when does it stop?",
                "a": "The dashboard is loopback-only by default, guarded by the middleware in main.py, and there is no login cookie for a cross-site page to ride. The remote cookie is Lax, so a cross-site POST does not carry it. It stops being defensible as soon as remote access is enabled with a cookie-based credential, or a reverse proxy adds ambient auth: then a forged POST from a page the user visits could approve applications, so add a synchronizer token.",
            },
            {
                "q": "docs/SECURITY.md section 9 says there is no login and recommends a VPN or authenticated reverse proxy for remote access. How does that change the CSRF threat model?",
                "a": "Proxy or basic auth makes the browser attach those credentials automatically, so CSRF can ride them even without an app cookie. The token becomes more important, not less. The app's guard checks a Bearer header or the remote cookie, and a cross-site form can send neither - but basic auth added by a proxy would be sent, which is why the proxy layer must not be the only defence.",
            },
            {
                "q": "The OAuth connect and callback are GET routes that mutate state (routes.py lines 1245 and 1255). Is that a CSRF bug?",
                "a": "OAuth deliberately uses a top-level GET redirect, so 'never mutate on GET' has a designed exception. The protection is the state parameter: gmail_tools.new_state() creates it and consume_state(state) rejects an unknown or expired value on callback, which stops an attacker injecting their own code. It is a CSRF token for the OAuth flow. The callback also writes a token file, so the state check plus the local-only guard are the two gates.",
            },
            {
                "q": "templates/base.html posts the daily-run form with no hidden input. What would the minimal fix look like in this codebase?",
                "a": "A context processor that issues a per-session token (an HMAC of session id and nonce using settings.secret_key), a hidden input in every form or a small Jinja macro, and a middleware or dependency that rejects unsafe methods when the token is missing or wrong. Validate against the session, not against a cookie copy, and rotate at login. app/config.py already exposes secret_key from APP_SECRET_KEY; nothing currently issues CSRF tokens, so this would be new code.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change SESSION to 'session-99' when checking the "
            "good token and explain which line makes it fail. Then implement a signed "
            "double-submit token and list the two conditions under which it is weaker than "
            "the synchronizer token."
        ),
        "common_errors": [
            "Accepting the token from the cookie instead of the submitted field",
            "Checking the token on some routes only",
            "Using one token forever, never rotating after login",
            "Mutating state on GET 'because it is just a link'",
            "Setting SameSite=None to make an embed work",
            "Believing a CSRF token protects against XSS",
            "Logging tokens in URLs or error pages",
        ],
        "modifications": [
            "Add token rotation after a simulated login and print the old and new check results.",
            "Add an Origin check and show which requests it rejects.",
            "Make the token one-time and show the multi-tab failure it creates.",
        ],
        "challenge": (
            "Implement signed double-submit: the cookie is not HttpOnly, but the token is an "
            "HMAC bound to a session value. Write the four-case matrix (valid, missing, "
            "cross-session, tampered) and explain which case each layer catches."
        ),
        "interview": [
            {"q": "What is CSRF and how do you prevent it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is SameSite not a complete defence?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How does OAuth state relate to CSRF?", "company": "Google", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-requirements": {
        "depth": "full",
        "intro": (
            "In one sentence: requirements analysis turns an ambiguous request into a "
            "scoped, measurable contract - functional behaviour, numeric qualities, fixed "
            "constraints and explicit non-goals - before any design decision. This lesson "
            "covers the method, the trade-offs, runnable estimation code with its exact "
            "output, a debugging case and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Requirements analysis is the discipline of turning an ambiguous request into a "
            "scoped, measurable contract before designing: who the user is, which behaviours "
            "are functional requirements, which qualities are non-functional requirements "
            "with numbers, which decisions are fixed constraints, what is explicitly out of "
            "scope, and how acceptance will be observed. In a system-design interview it is "
            "the first five to ten minutes that decide whether the rest is relevant."
        ),
        "why": (
            "Most design failures are scope failures, not coding failures: the system is fast "
            "for the wrong workload, secure against the wrong attacker, or solves a problem "
            "nobody had. Unmeasured NFRs ('should be fast', 'highly available') cannot be "
            "tested or traded off, and hidden constraints (must run locally, must cost zero) "
            "can invalidate a whole architecture. Writing assumptions down makes them "
            "reviewable and lets you change one number and watch the design change."
        ),
        "where": [
            "System-design interviews",
            "Product specs and API contracts",
            "Architecture decision records",
            "ML and data project scoping",
            "Incident reviews and service-level objectives",
            "Personal projects deciding what not to build",
        ],
        "how": [
            "Restate the problem in one sentence and name the user.",
            "Ask only questions that change the design: scale, read/write ratio, latency and availability, consistency, cost, security/privacy, platform, timeline.",
            "Classify every statement: functional (does X), non-functional (X at a measurable quality), constraint (fixed tech/budget/legal limit) or non-goal (explicitly not Y).",
            "Turn each NFR into an acceptance criterion with workload, percentile and threshold.",
            "Do a back-of-the-envelope estimate: QPS, storage per day/year, bandwidth, cost - with every assumption written next to its number.",
            "Prioritise must/should/could and identify the one or two genuinely hard parts.",
            "Freeze v1 scope, list what you cut, and design against the numbers.",
            "Revisit when a measurement contradicts an assumption.",
        ],
        "tradeoffs": [
            "Asking questions vs proceeding: too many stalls, too few designs the wrong system; ask only decision-changing ones.",
            "Over-specification vs vagueness: precise NFRs are testable but expensive to gather; vague ones are cheap and useless.",
            "Latency vs consistency vs availability vs cost: you cannot maximise all four - say which you picked and why.",
            "Local-first vs cloud: privacy, cost and simplicity vs reach and scale.",
            "MVP scope vs future: a narrow shipped slice beats a perfect stalled design, but only if the hard part is in the slice.",
            "Real workload vs synthetic benchmark: realistic data finds the bottleneck, synthetic finds the ceiling.",
        ],
        "architecture": [
            "problem statement and users",
            "requirements table: id, kind, statement, metric, priority, owner",
            "assumptions and non-goals",
            "capacity estimate feeding the component diagram",
            "interfaces and API contract",
            "acceptance tests traceable to requirement ids",
            "ADRs for each decision that is hard to reverse",
        ],
        "worked_example": (
            "100,000 daily users each create 20 job records of 4 KB. Writes are 2,000,000 / "
            "86,400 = 23.15/s on average; at a 5x peak that is 115.7/s; storage is 8 GB/day, "
            "about 2,920 GB/year. At a 10:1 read ratio the peak is 1,157 reads/s. Those "
            "numbers say storage growth is a retention question while the read peak is what "
            "shapes caching and indexes. Change 100,000 users to 1,000 and everything shrinks "
            "100x - which is why stating the assumption matters more than the arithmetic."
        ),
        "skeleton": """REQUIREMENTS = [
    {"id": "R1", "text": "Import a job URL", "kind": "functional", "metric": None},
    {"id": "R2", "text": "Dashboard p95 under 300 ms at 1k jobs", "kind": "nfr", "metric": "300 ms p95"},
    {"id": "R3", "text": "Works offline except discovery", "kind": "constraint", "metric": None},
    {"id": "R4", "text": "Should be fast", "kind": "nfr", "metric": None},
]

def audit(rows):
    # TODO: flag NFRs without a metric
    ...

def capacity(dau, actions, bytes_per, peak_factor):
    # TODO: average writes/s, peak writes/s, GB per day
    ...
""",
        "implementation": """REQUIREMENTS = [
    {"id": "R1", "text": "Import a job URL", "kind": "functional", "metric": None},
    {"id": "R2", "text": "Dashboard p95 under 300 ms at 1k jobs", "kind": "nfr", "metric": "300 ms p95"},
    {"id": "R3", "text": "Works offline except discovery", "kind": "constraint", "metric": None},
    {"id": "R4", "text": "Should be fast", "kind": "nfr", "metric": None},
    {"id": "R5", "text": "No API keys for default sources", "kind": "constraint", "metric": None},
]


def audit(rows):
    problems = []
    for row in rows:
        if row["kind"] == "nfr" and not row["metric"]:
            problems.append(f"{row['id']}: unmeasurable NFR: {row['text']}")
    return problems


def capacity(dau, actions, bytes_per, peak_factor):
    writes = dau * actions / 86_400
    return writes, writes * peak_factor, dau * actions * bytes_per / 1e9


print("requirements:", len(REQUIREMENTS))
print("kinds:", {kind: sum(r["kind"] == kind for r in REQUIREMENTS) for kind in ("functional", "nfr", "constraint")})
for problem in audit(REQUIREMENTS):
    print(problem)
avg, peak, gb = capacity(100_000, 20, 4_000, 5)
print(f"avg writes: {avg:.2f}/s")
print(f"peak writes: {peak:.1f}/s")
print(f"storage per day: {gb:.1f} GB")
print(f"one year: {gb * 365:.0f} GB")
print(f"peak reads at 10:1: {peak * 10:.0f}/s")""",
        "line_notes": [
            "Each requirement carries an id so a design decision and a test can cite it.",
            "kind separates what the system does from how well and from fixed constraints; they fail differently.",
            "The audit flags only one class of problem - an NFR with no metric. It cannot tell whether a metric is the right one.",
            "Capacity is a one-line model; the value is in the assumptions, not the decimal places.",
            "Peak factor matters because provisioned capacity follows the peak, not the average.",
            "Using decimal GB here prevents the classic 1,000 versus 1,024 confusion; state the unit you chose.",
        ],
        "expected_output": """requirements: 5
kinds: {'functional': 1, 'nfr': 2, 'constraint': 2}
R4: unmeasurable NFR: Should be fast
avg writes: 23.15/s
peak writes: 115.7/s
storage per day: 8.0 GB
one year: 2920 GB
peak reads at 10:1: 1157/s""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The interview goes badly and it feels like the interviewer moved the goalposts. "
            "Usually you started designing before scope was agreed: you sharded a database "
            "for 1,000 users, or ignored that the data must stay local. Replay the first five "
            "minutes: which question did you answer without asking? Did you write any number "
            "down? Did you say what you were not building? Fix it live by restating the "
            "requirement, stating assumptions explicitly, and asking 'does that change your "
            "priorities?' before redesigning. The same failure in a real project shows up as "
            "a feature that satisfies the letter of the ticket and not the need - the fix is "
            "an acceptance criterion agreed before implementation, not a rewrite after."
        ),
        "followups": [
            {
                "q": "How do you resolve two requirements that conflict?",
                "a": "Make the conflict explicit and hand the trade-off to the person who owns it: 'local-only privacy' and 'reachable from a phone' cannot both be maximised. Offer options with consequences, record the decision in an ADR, and scope the compromise (LAN-only with a token, for example). Silently dropping one requirement is how systems end up neither secure nor usable.",
            },
            {
                "q": "Why percentiles instead of average latency?",
                "a": "The average hides the tail users feel: one 10-second request among a hundred fast ones looks fine on average. p95/p99 describe the slowest experience and are what timeouts, retries and SLOs should be set against. Always state the percentile and the workload, because p99 at 10 requests is not the same measurement as p99 at 10 million.",
            },
            {
                "q": "What is an explicit non-goal, and why write one?",
                "a": "A non-goal is a scope decision written down: 'no multi-user accounts in v1', 'no mobile app'. It prevents gold-plating, makes the boundary reviewable and tells the reader which questions not to ask. Most scope creep is a goal nobody had decided against.",
            },
            {
                "q": "How do you estimate when you know nothing about the domain?",
                "a": "Bound it with ranges and analogues, write each assumption next to its number, and do a sensitivity check: which assumption would have to be wrong to change the architecture? If the answer is 'scale by 100x', the design must degrade gracefully; if it is 'never', optimise for simplicity. The estimate's job is to expose the assumption, not to be right.",
            },
            {
                "q": "When do you stop asking clarifying questions in an interview?",
                "a": "When the next question would not change what you draw. State the remaining assumption out loud ('I will assume reads dominate and strong consistency is not required'), get a nod or correction, and proceed. Continuing to ask reads as stalling; proceeding silently reads as ignoring requirements.",
            },
        ],
        "spoken_answer": (
            "I treat requirements as a contract I write before designing. I restate the "
            "problem in one sentence, ask only questions that change the design, and sort the "
            "answers into functional requirements, non-functional requirements with numbers, "
            "constraints and explicit non-goals. Then I do a rough capacity estimate so the "
            "architecture is driven by a number instead of a feeling, and I say which "
            "assumptions the estimate rests on. The output is a short list of acceptance "
            "criteria plus the one or two hard parts I intend to design around. If a later "
            "measurement contradicts an assumption, I revisit the scope instead of patching "
            "the design."
        ),
        "project_drill": [
            {
                "q": "docs/ARCHITECTURE.md section 8 lists SQLite over Postgres, deterministic scoring over embeddings, an optional local LLM and manual links over scraping. What requirement is behind each choice?",
                "a": "SQLite: zero setup and zero cost for a single-user local app. Deterministic scoring: explainability and testability on 8 GB RAM. Optional LLM: the system must not fail when Ollama is missing or slow. Manual links: respect platform terms at the cost of coverage. Each is a constraint or NFR winning over a capability - exactly the trade-off a requirements section should make explicit.",
            },
            {
                "q": "The dashboard is local-only and app/api/main.py enforces it with middleware that fails closed. How does that connect requirements to code?",
                "a": "It is an NFR - confidentiality of personal documents - turned into a mechanism (loopback-only, 403 otherwise, token required for remote) and a testable behaviour. The doc says the dashboard can read documents and approve applications; the code refuses non-loopback clients by default. A requirement that never becomes a check is a wish.",
            },
            {
                "q": "app/domain/requirements.py returns not_disclosed or ambiguous instead of guessing a missing CGPA or deadline. Why is that the same discipline as requirements analysis?",
                "a": "Because extracting a requirement must not invent one. Each Field carries value, status and evidence, so a consumer can distinguish 'the job said 3 years' from 'we assumed 3 years'. Guessing feels helpful and silently turns an assumption into a hard blocker; this repo keeps the distinction visible - the same reason a design doc separates stated requirements from assumptions.",
            },
            {
                "q": "config/preferences.yaml weights sum to 1.0 and tests/test_scoring.py asserts it. Why is that better than a comment saying the weights should sum to 1?",
                "a": "A comment cannot fail. The test turns a numeric invariant into an enforced contract: adding a component without adjusting the others breaks CI instead of quietly skewing every score. Requirements with numbers deserve executable checks.",
            },
            {
                "q": "docs/ARCHITECTURE.md says the daily target is 'a ceiling, never a quota to fake'. What requirement failure does that sentence prevent?",
                "a": "Goodhart's law: once the application count is the target, inflating it becomes the goal - spam applications, fake submissions. The sentence defines the metric's role (capacity, not obligation) and pairs with evidence rules that only count confirmed submissions. It is a requirement about how the system may behave, not about what it outputs.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then rewrite R4 as a measurable NFR (workload, "
            "percentile, threshold) and re-run the audit. Then change the capacity assumption "
            "from 100,000 users to 1,000 and decide which architectural component you would "
            "remove first."
        ),
        "common_errors": [
            "Designing before agreeing on scope",
            "Accepting 'fast' or 'scalable' as a requirement",
            "Forgetting the read/write ratio and the peak factor",
            "Mixing constraints (fixed) with preferences (negotiable)",
            "Never writing assumptions down",
            "Optimising a component that is not the bottleneck",
            "Treating an estimate as a commitment",
        ],
        "modifications": [
            "Add a priority field and print only must-have unmeasurable NFRs.",
            "Add a read/write ratio parameter and show when reads dominate.",
            "Add a cost line using a per-GB price you state as an assumption.",
        ],
        "challenge": (
            "Take one feature of this repo (the coach dashboard), write its requirements "
            "table with three functional, three non-functional and two constraint rows, "
            "estimate its data volume, and identify which requirement would change the "
            "design if it were 100x larger."
        ),
        "interview": [
            {"q": "How do you start a system design interview?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle conflicting requirements?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Estimate storage and QPS for this system.", "company": "Flipkart", "evidence": "COMMON PATTERN"},
        ],
    },
    "test-fixtures": {
        "depth": "full",
        "intro": (
            "In one sentence: a fixture is a named setup-and-teardown provider with a scope, "
            "and pytest builds them as a dependency graph so each test gets exactly the "
            "isolation it asks for. This lesson covers the mechanism, scope trade-offs, "
            "runnable resolution code with its exact output, a real leak debugging case and "
            "the follow-ups an interviewer will ask."
        ),
        "what": (
            "A test fixture is a named setup (and teardown) provider that a test requests by "
            "parameter name. pytest builds a dependency graph: a fixture can depend on other "
            "fixtures, each is cached for its scope (function, class, module, package, "
            "session), and teardown runs in reverse creation order. autouse fixtures apply "
            "without being requested. The point is not 'less code' - it is isolation with "
            "intent: every test starts from a known state and expensive resources are shared "
            "deliberately."
        ),
        "why": (
            "Shared global setup leaks state between tests and turns failures into "
            "order-dependent mysteries. Explicit fixtures make dependencies visible, let one "
            "test override a single piece, and put teardown next to setup. Scopes are the "
            "speed/isolation dial: a session-scoped engine saves minutes, a session-scoped "
            "mutable dict causes bugs that appear only when the suite runs together."
        ),
        "where": [
            "Database engine and session per test",
            "HTTP test client with lifespan",
            "Temporary directories and environment variables",
            "Factory functions for domain objects",
            "Browser and page objects for end-to-end tests",
            "Monkeypatched external services",
        ],
        "how": [
            "Define @pytest.fixture with the narrowest scope that is correct.",
            "Request dependencies as parameters; pytest resolves them first.",
            "Use yield to split setup and teardown; teardown runs even if the test fails.",
            "Keep shared fixtures in conftest.py (nearest wins) or a plugin.",
            "Use autouse=True only for truly global invariants such as env vars or a DB reset.",
            "Prefer factory fixtures over mutable shared objects.",
            "Override a fixture per module, or use parametrize(indirect=True) for variants.",
            "Inspect with pytest --setup-show; use tmp_path instead of hand-made directories.",
        ],
        "tradeoffs": [
            "Function scope: perfect isolation, slow when setup is expensive.",
            "Session scope: fast, but any mutable state is shared - only for immutable or externally managed resources.",
            "Autouse: convenient, hides cost and dependencies; explicit is better for anything not universal.",
            "Drop/create per test: simple and correct, slower than rollback.",
            "Transaction rollback: fast, but breaks when code commits or uses several connections.",
            "Real service vs fake: fidelity vs speed and determinism.",
            "Fixture magic vs a plain helper: fixtures compose with pytest, helpers are easier to read in one file.",
        ],
        "architecture": [
            "root conftest.py: env, engine, session, client",
            "pytest plugin layer: tmp_path, monkeypatch, capsys",
            "fixture graph resolved per test item: session cache, then module, then function",
            "teardown stack in reverse creation order",
            "test -> fixture -> application code",
            "markers and parametrisation select variants",
        ],
        "worked_example": (
            "Two tests need a db and a client. The session-scoped tmpdir is created once. "
            "For test_a, db is created, then client (which depends on db), then another "
            "fixture other reuses the same db. Teardown of test_a removes other, then client, "
            "then db - reverse creation - while tmpdir survives. Test_b creates a fresh db and "
            "client but reuses the same tmpdir. That is the whole design: share what is "
            "immutable and expensive, isolate what mutates."
        ),
        "skeleton": """FIXTURES = {
    "tmpdir": {"scope": "session", "deps": (), "make": lambda deps: "tmp:/test-run"},
    "db": {"scope": "function", "deps": ("tmpdir",), "make": lambda deps: f"db({deps['tmpdir']})"},
    "client": {"scope": "function", "deps": ("db",), "make": lambda deps: f"client({deps['db']})"},
}

def resolve(name, test_id):
    # TODO: cache by scope, resolve dependencies first
    ...

def teardown(test_id):
    # TODO: remove function-scoped entries in reverse order
    ...
""",
        "implementation": """FIXTURES = {
    "tmpdir": {"scope": "session", "deps": (), "make": lambda deps: "tmp:/test-run"},
    "db": {"scope": "function", "deps": ("tmpdir",), "make": lambda deps: f"db({deps['tmpdir']})"},
    "client": {"scope": "function", "deps": ("db",), "make": lambda deps: f"client({deps['db']})"},
    "other": {"scope": "function", "deps": ("db",), "make": lambda deps: f"other({deps['db']})"},
}

CACHE = {}
CREATED = []


def resolve(name, test_id):
    spec = FIXTURES[name]
    scope = "session" if spec["scope"] == "session" else test_id
    key = (scope, name)
    if key in CACHE:
        return CACHE[key]
    deps = {dep: resolve(dep, test_id) for dep in spec["deps"]}
    value = spec["make"](deps)
    CACHE[key] = value
    CREATED.append((key, value))
    return value


def teardown(test_id):
    removed = []
    for key, value in list(reversed(CREATED)):
        if key[0] != test_id:
            continue
        removed.append(value)
        CREATED.remove((key, value))
        del CACHE[key]
    return removed


print("test_a client:", resolve("client", "test_a"))
print("test_a db again:", resolve("db", "test_a"))
print("test_a other:", resolve("other", "test_a"))
print("teardown a:", teardown("test_a"))
print("test_b client:", resolve("client", "test_b"))
print("session cache:", [key for key in CACHE if key[0] == "session"])
print("teardown b:", teardown("test_b"))""",
        "line_notes": [
            "Dependencies resolve before the fixture that needs them - the graph, not declaration order, decides.",
            "The cache key includes the scope: a function fixture is rebuilt per test id, a session fixture once.",
            "CREATED preserves creation order so teardown can reverse it; that guarantees a client is torn down before its db.",
            "teardown iterates over a copy because it mutates CREATED - a classic concurrent-modification bug.",
            "The session fixture survives teardown on purpose; its owner is the whole run.",
            "The value is opaque here, but in a real suite it would be an engine, a session or a client with a close method.",
        ],
        "expected_output": """test_a client: client(db(tmp:/test-run))
test_a db again: db(tmp:/test-run)
test_a other: other(db(tmp:/test-run))
teardown a: ['other(db(tmp:/test-run))', 'client(db(tmp:/test-run))', 'db(tmp:/test-run)']
test_b client: client(db(tmp:/test-run))
session cache: [('session', 'tmpdir')]
teardown b: ['client(db(tmp:/test-run))', 'db(tmp:/test-run)']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Tests pass one by one and fail in the suite, or a Windows temp directory cannot "
            "be deleted. Read the failure order first: a session-scoped fixture returning a "
            "mutable object (a dict, a client with cookies, a SQLAlchemy session) accumulates "
            "state across tests. Run pytest --setup-show -p no:randomly to see creation order, "
            "then bisect by running the suspected pair alone. On Windows, a rmtree "
            "PermissionError usually means the SQLite engine still holds the file handle - "
            "dispose the engine before removing the directory, which is exactly why "
            "tests/conftest.py's cleanup disposes first. Never fix this with a sleep; fix the "
            "lifetime."
        ),
        "followups": [
            {
                "q": "Why is a session-scoped fixture dangerous when it returns mutable state?",
                "a": "Every test shares the same object: a cached dict, an open session with pending changes, a client with cookies. Tests then depend on execution order and pass alone but fail together. Session scope is for immutable or externally managed resources such as an engine or a temp root; per-test state belongs in function-scoped fixtures or factories.",
            },
            {
                "q": "What does yield mean inside a fixture?",
                "a": "Everything before yield is setup, everything after is teardown; pytest runs teardown even when the test fails or errors. Teardown happens in reverse creation order, so a client closes before the database it depends on. If setup before yield raises, the test is marked errored and that fixture's teardown is skipped.",
            },
            {
                "q": "Why use `with TestClient(app)` instead of returning `TestClient(app)` directly?",
                "a": "The context manager runs the ASGI lifespan: startup (init_db, sync_sources) before the first request and shutdown at the end. Without it, startup handlers may not run and resources are not released. It is the same rule as any resource fixture: acquire, yield, release.",
            },
            {
                "q": "How do you choose between function and session scope?",
                "a": "Estimate cost times isolation. Something expensive and immutable - an engine, a browser binary, a temp root - can be session-scoped. Something that changes per test - rows, cookies, monkeypatched env - must be function-scoped or reset. If a session fixture is mutated, either make it immutable or add an explicit reset in a function fixture.",
            },
            {
                "q": "When is autouse the wrong tool?",
                "a": "When it hides a dependency or a cost. clean_db autouse is defensible: every test needs a clean database and forgetting it is a bug. An autouse fixture that starts a browser or seeds 10,000 rows makes every test pay, including the ones that do not need it. Prefer explicit request unless forgetting the fixture would silently corrupt results.",
            },
        ],
        "spoken_answer": (
            "Fixtures are pytest's dependency-injection system for tests. Each fixture has a "
            "scope and can depend on others; pytest resolves the graph, caches per scope, and "
            "tears down in reverse order. I use function scope for anything mutable, session "
            "scope only for expensive immutable resources, and autouse sparingly - usually "
            "just environment setup and a database reset. In this repo, conftest sets the "
            "environment before importing the app because settings and the engine are bound "
            "at import, creates the schema once, resets the database per test, and wraps the "
            "TestClient in its lifespan context. When a test only fails in the suite, I look "
            "for a session fixture leaking state or a missing teardown before I touch the "
            "test."
        ),
        "project_drill": [
            {
                "q": "tests/conftest.py sets JOB_AGENT_DATA_DIR, DATABASE_URL and APP_SECRET_KEY before importing app. Why must they come first?",
                "a": "app.config.get_settings is lru_cached and the SQLAlchemy engine binds DATABASE_URL when the module is imported. Setting env later leaves the app pointing at the real database and data directory - tests would write to your actual job-agent data. The file's comment says exactly this; the ordering is the fixture.",
            },
            {
                "q": "The _schema fixture is session-scoped autouse and clean_db is function-scoped autouse. Why both?",
                "a": "_schema creates the tables once per run (init_db) - expensive and only needed once. clean_db then drops and recreates all tables per test, which is the isolation step. With only _schema, rows would leak between tests; with only clean_db, every test would pay engine setup for no benefit. Two scopes, two jobs.",
            },
            {
                "q": "Why does the session fixture roll back and close in a finally block instead of committing?",
                "a": "Tests should leave no trace: rollback discards uncommitted work even when the test fails, and close releases the connection. If a test does commit, clean_db drops the tables before the next test anyway. The finally guarantees cleanup on exceptions - a fixture that only cleans up on success is worse than none.",
            },
            {
                "q": "The client fixture yields inside `with TestClient(app)`. What would break if it were a plain return?",
                "a": "The lifespan would not be driven: startup (init_db, sync_sources) would not run before the first request and shutdown would not run after the last. Some resources would leak and some tests would hit an uninitialised database. The with-block is the teardown.",
            },
            {
                "q": "The session-scoped _cleanup_temp_dir disposes the engine before rmtree. Why does the order matter?",
                "a": "On Windows an open SQLite file handle prevents deletion, so rmtree raises PermissionError. engine.dispose() closes pooled connections, then the directory can be removed. It also shows why cleanup is session-scoped: it must run after every test that used the database, at the end of the run.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a module-scoped 'config' fixture that db "
            "depends on and predict the cache keys. Then make tmpdir function-scoped and "
            "explain which output line changes."
        ),
        "common_errors": [
            "Shared mutable session fixtures",
            "Missing teardown (no yield/finally)",
            "Setting environment variables after the app import",
            "Autouse fixtures doing expensive work for every test",
            "Depending on test order",
            "Cleanup that only runs on success",
            "Deleting temp directories before disposing the database engine",
        ],
        "modifications": [
            "Add a scope-mismatch fixture where a session fixture depends on a function fixture, and print why pytest would reject it.",
            "Add teardown logging and show reverse order.",
            "Add a factory fixture that returns a fresh dict per call.",
        ],
        "challenge": (
            "Implement a minimal fixture runner with parametrised fixtures and finalizers, "
            "and prove with a test that a failing test still runs its teardown in reverse "
            "order."
        ),
        "interview": [
            {"q": "How do you isolate tests that share a database?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between fixture scope and test order?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you debug a test that only fails in the suite?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "fe-html-semantics": {
        "depth": "full",
        "intro": (
            "In one sentence: semantic HTML picks elements for what content means, so the "
            "browser, assistive technology and keyboard users get structure and behaviour "
            "that CSS alone can never add. This lesson covers the mechanism, the trade-offs, "
            "a runnable stdlib audit with its exact output, a real accessibility debugging "
            "case and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Semantic HTML is choosing elements for what the content means - header, nav, "
            "main, footer, section, article, h1-h6, table, form, label, button, a - instead of "
            "using divs styled to look right. The browser, screen readers, search engines and "
            "keyboard users get structure and behaviour for free; CSS can restyle anything, "
            "but it cannot add meaning or keyboard behaviour that the element never had."
        ),
        "why": (
            "Accessibility is the immediate reason: assistive technology navigates by "
            "landmarks and headings, forms need labels, images need alternatives. But it also "
            "pays off in maintainability (a table is a table), SEO, progressive enhancement "
            "(details/summary works without JS) and less ARIA - the first rule of ARIA is not "
            "to use it when native HTML already says it. Div soup works visually and fails "
            "everywhere else."
        ),
        "where": [
            "Server-rendered Jinja templates",
            "React and Vue components",
            "Documentation and READMEs",
            "Email templates",
            "Dashboards and data tables",
            "Forms and file uploads",
        ],
        "how": [
            "Start with one h1 per page, then h2/h3 in order; never choose a level for font size.",
            "Add landmarks: header, nav, main, footer; give repeated navs an aria-label.",
            "Use native controls: button for actions, a[href] for navigation, input/select/textarea inside a form with a label.",
            "Use table only for tabular data, with caption, thead and th scope.",
            "Give images a meaningful alt, or alt='' when decorative; icon buttons need a name.",
            "Use lists for lists, details/summary for disclosure, dialog for modals, fieldset/legend for groups.",
            "Keep DOM order equal to reading and focus order; CSS may move things visually but not semantically.",
            "Test with the keyboard only, the accessibility tree, and a screen reader; automated tools catch only part of it.",
        ],
        "tradeoffs": [
            "Extra wrappers vs flat markup: semantic elements can add nodes - use them where they carry meaning, not as decoration.",
            "Native vs ARIA: native gives behaviour and semantics; ARIA gives only semantics and can lie.",
            "details/summary vs custom JS: free keyboard and state, limited styling; custom gives design control at the cost of correctness.",
            "Table for data vs CSS grid: tables are right for tabular relationships and wrong for layout.",
            "Heading hierarchy vs visual design: style the heading, do not demote it.",
            "Server-rendered semantics vs client rendering: semantics must survive hydration.",
        ],
        "architecture": [
            "document: lang, title, landmarks",
            "outline: h1 -> h2 -> h3",
            "forms: form -> label -> input -> error text",
            "tables: caption, thead, th scope, tbody",
            "media: alt and captions",
            "interactive: button, a, details, dialog",
            "ARIA only for gaps: role, aria-label, aria-current, aria-live",
        ],
        "worked_example": (
            "The demo page has header/nav/footer but no main; headings jump from h1 to h3; an "
            "image has no alt; an anchor has no href; a text input has no label. Visually it "
            "may look complete. The audit reports five issues, each mapping to a different "
            "user failure: no landmark to skip to content, a confused outline, a missing "
            "image alternative, a non-focusable 'link', and an unlabelled field. Fixing them "
            "is mostly deleting divs and adding the element that already means what you want."
        ),
        "skeleton": """from html.parser import HTMLParser

PAGE = (
    '<html lang="en"><body>'
    '<header><nav><a href="/">Home</a></nav></header>'
    '<div class="wrap"><h1>Jobs</h1><h3>Filters</h3></div>'
    '</body></html>'
)

class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        # TODO: collect landmarks, headings and issues

    def handle_starttag(self, tag, attrs):
        # TODO: check img alt, anchor href, input label, landmarks
        ...

audit = Audit()
audit.feed(PAGE)
# TODO: report heading jumps and a missing main
""",
        "implementation": """from html.parser import HTMLParser

PAGE = (
    '<html lang="en"><body>'
    '<header><nav><a href="/">Home</a></nav></header>'
    '<div class="wrap">'
    '<h1>Jobs</h1>'
    '<h3>Filters</h3>'
    '<img src="logo.png">'
    '<form method="post"><input name="q"><button>Search</button></form>'
    '<a href="/jobs">Jobs</a>'
    '<a>Broken link</a>'
    '</div>'
    '<footer>Local only</footer>'
    '</body></html>'
)


class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.landmarks = []
        self.headings = []
        self.issues = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in {"header", "nav", "main", "footer"}:
            self.landmarks.append(tag)
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self.headings.append(int(tag[1]))
        if tag == "img" and "alt" not in attrs:
            self.issues.append("img without alt")
        if tag == "a" and "href" not in attrs:
            self.issues.append("a without href (use button)")
        if tag == "input" and "name" in attrs:
            self.issues.append("input needs a label or aria-label")


audit = Audit()
audit.feed(PAGE)
for prev, cur in zip(audit.headings, audit.headings[1:]):
    if cur > prev + 1:
        audit.issues.append(f"heading jump h{prev} -> h{cur}")
if "main" not in audit.landmarks:
    audit.issues.append("missing main landmark")

print("landmarks:", audit.landmarks)
print("headings:", audit.headings)
for issue in audit.issues:
    print("issue:", issue)
print("issues:", len(audit.issues))""",
        "line_notes": [
            "HTMLParser is a tokenizer, not a tree: this audit only needs start tags in document order.",
            "Landmarks are collected so you can see what is present, not only what is missing.",
            "Heading jumps compare consecutive levels; the outline is a sequence here, not a tree.",
            "An a without href is not a link: not focusable, no role, no Enter key.",
            "The input check is deliberately naive - it does not see a wrapping label, so a real audit needs the DOM and the accessibility API.",
            "Counting issues at the end makes regressions visible; a linter without a baseline gets ignored.",
        ],
        "expected_output": """landmarks: ['header', 'nav', 'footer']
headings: [1, 3]
issue: img without alt
issue: input needs a label or aria-label
issue: a without href (use button)
issue: heading jump h1 -> h3
issue: missing main landmark
issues: 5""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A screen-reader user says the page is 'just a wall of links' and keyboard focus "
            "disappears after the header. The markup probably uses divs with click handlers "
            "and CSS that visually reorders content. Diagnose in the accessibility tree, not "
            "the screenshot: is there a main landmark? do headings exist and ascend? are "
            "interactive things focusable with a role and a name? does tab order follow "
            "reading order? Fix the native elements first (button, a, label, main), remove "
            "tabindex=0 from non-interactive divs, align DOM order with visual order, and only "
            "then add ARIA for the remaining gaps. A screenshot cannot tell you any of this."
        ),
        "followups": [
            {
                "q": "Is ARIA better than native HTML?",
                "a": "No: the first rule of ARIA is that native HTML is already better. A button has focus, Enter/Space activation, a disabled state and a role; role='button' tabindex='0' reproduces some of it and forgets the rest. Use ARIA only when no native element expresses the pattern, and never to patch a div that should have been a button.",
            },
            {
                "q": "When is a div the right choice?",
                "a": "When you need a generic grouping or a hook for layout and there is no meaning to express - a flex row wrapper, a modal overlay. The mistake is using a div where an element already exists. Ask: would a screen reader or the browser benefit from a different element? If yes, use it; if no, div is honest.",
            },
            {
                "q": "Why does heading order matter if CSS controls the size?",
                "a": "Because headings are navigation, not typography: screen readers list and jump between them, and the outline describes the document. Choosing h4 because it is smaller creates a fake structure; style an h2 small instead. Visual and semantic are independent controls.",
            },
            {
                "q": "Link or button?",
                "a": "A link goes somewhere (it has a URL): it can be opened in a new tab, copied and bookmarked. A button does something on the current page (submit, toggle, delete). The wrong choice breaks right-click, middle-click, Enter and the announced role. Style a link like a button if you must, but keep the element.",
            },
            {
                "q": "How do you test semantics?",
                "a": "Keyboard only: can you reach and operate everything in a sensible order? Then the accessibility tree in devtools to see roles and names, then a screen reader for the real experience. Automated linters (axe, Lighthouse) catch missing alt/labels and contrast but not confusing flow. Add an HTML validator for duplicate ids and nesting errors.",
            },
        ],
        "spoken_answer": (
            "Semantic HTML means using the element that already means what I want: header, "
            "nav, main, footer for landmarks, headings in order for the outline, button for "
            "actions and anchors for navigation, label for every input, table with scope for "
            "tabular data. The browser gives behaviour and assistive tech gives navigation for "
            "free, and I write less ARIA. The trade-offs are mostly styling: native elements "
            "are harder to restyle, so people replace them with divs and then reimplement "
            "keyboard handling badly. I test with the keyboard first, then the accessibility "
            "tree, then a screen reader; automated tools only catch part of it."
        ),
        "project_drill": [
            {
                "q": "app/api/templates/base.html has header and nav but wraps content in div.wrap and the footer in div.footer. What is lost?",
                "a": "A main landmark and a footer landmark: screen-reader users get skip-to-content and landmark navigation from them, and neither div provides it. The nav also has no accessible name beyond its links, and the active page is only a CSS class - aria-current='page' would expose it. The visual design would not change at all if the divs became main and footer.",
            },
            {
                "q": "dashboard.html and jobs.html tables use tr/th without thead or scope. What does that cost?",
                "a": "A header row in the body is not programmatically associated with the cells: a screen reader may read '85' without saying which column it is in. thead plus th scope='col' (or scope='row') gives the association. The coach dashboard at app/coach/templates/dashboard.html already uses thead - the inconsistency suggests drift, not a design decision.",
            },
            {
                "q": "The nav in base.html marks the active page only with class='active'. Why is aria-current better?",
                "a": "The class is a styling hook; assistive tech does not interpret it. aria-current='page' announces 'current page' on the link, and CSS can style [aria-current='page'] instead - one attribute for both audiences. Duplicated state (class plus attribute) should be generated from the same template variable.",
            },
            {
                "q": "mentor_lesson.html uses details/summary for answers. Why is that better than a div plus JavaScript?",
                "a": "Native disclosure is keyboard operable, announced as a disclosure, keeps its state, works without JavaScript and survives find-in-page. A div needs a role, tabindex, key handlers and aria-expanded, and still often gets it wrong. The styling is limited - that is the real trade-off.",
            },
            {
                "q": "base.html renders flash messages into a plain div. When would it need role='status' or aria-live?",
                "a": "If the message appears dynamically after page load, a live region announces it; on a full page render it is just content and is read in order, so a plain div is acceptable. Adding aria-live indiscriminately can cause double announcements. The right question is whether the text changes without a page load.",
            },
        ],
        "exercise": (
            "Small step: run the audit. Then fix the PAGE string - add main, change h3 to h2, "
            "add alt, turn the anchor into a button - and confirm the issue count drops to "
            "zero. Then wrap the input in a label and explain why the naive linter still "
            "complains."
        ),
        "common_errors": [
            "Clickable divs instead of buttons",
            "Anchors without href for actions",
            "Inputs without labels (a placeholder is not a label)",
            "Heading levels chosen for font size",
            "Multiple h1s or skipped levels without a reason",
            "Tables for layout, or data tables without headers",
            "Alt text that repeats the caption or says 'image of'",
            "aria-hidden on focusable content",
            "Removing the outline without a visible focus style",
            "CSS order that contradicts DOM order",
        ],
        "modifications": [
            "Add duplicate-id detection.",
            "Add a check for empty link text (icon-only links).",
            "Track the heading outline and print it as a tree.",
            "Check that the html element has lang.",
        ],
        "challenge": (
            "Take one real template from this repo, audit it by hand against the five rules "
            "(landmark, heading, control, label, alt), fix the cheapest issue, and prove with "
            "keyboard-only navigation that the fix helps."
        ),
        "interview": [
            {"q": "What is semantic HTML and why does it matter?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you use ARIA instead of native elements?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you test accessibility?", "company": "Google", "evidence": "COMMON PATTERN"},
        ],
    },
    "mob-android-compose": {
        "depth": "full",
        "intro": (
            "In one sentence: Compose is a declarative Android UI toolkit where composables "
            "read state, the runtime records those reads, and only the scopes whose state "
            "changed are recomposed. This lesson covers the mechanism, stability and effect "
            "trade-offs, runnable recomposition code with its exact output, a jank debugging "
            "case and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Jetpack Compose is Android's declarative UI toolkit: you write composable "
            "functions that describe the UI for the current state, and the runtime works out "
            "what changed. It records which state each composable read; when a value changes, "
            "only the scopes that read it are scheduled for recomposition, and the resulting "
            "tree is diffed into UI nodes. remember keeps a value across recomposition, "
            "rememberSaveable survives configuration changes, and state hoisting keeps "
            "components stateless and testable."
        ),
        "why": (
            "Imperative view code makes you mutate every widget by hand and keep those "
            "mutations in sync with data - the classic bug is a counter shown in two places "
            "where only one is updated. Declarative UI makes state the single source of "
            "truth: render = f(state). The costs move elsewhere: stability and recomposition "
            "performance, effect lifetimes, state ownership and saving. Understanding "
            "recomposition is what separates 'it works' from 'it is smooth'."
        ),
        "where": [
            "Android app UI on phones, foldables, Wear OS and TV",
            "Compose Multiplatform for desktop and iOS",
            "Design-system components",
            "Forms and chat interfaces with streaming state",
            "Dashboards with lists and animated counters",
        ],
        "how": [
            "A composable emits UI; the runtime builds a composition tree with groups.",
            "State reads inside a composable are recorded for that group's scope.",
            "A write to snapshot state invalidates its readers, and recomposition is scheduled for the next frame.",
            "Recomposition re-executes only invalidated scopes; unchanged groups can be skipped.",
            "remember(key) caches values across recomposition; a key change resets them.",
            "rememberSaveable persists through activity recreation via the saved instance state.",
            "Hoist state: the caller owns the value, the child takes value plus an event lambda.",
            "Derive values with derivedStateOf so readers invalidate only when the result changes.",
            "Key side effects: LaunchedEffect(key), DisposableEffect(key); never launch work directly in composition.",
            "Lists use stable keys so identity follows the item, not the position.",
        ],
        "tradeoffs": [
            "Declarative simplicity vs recomposition cost: reading state too high in the tree recomposes too much.",
            "remember vs rememberSaveable: cheap vs survives process death, but requires a saveable type.",
            "State hoisting vs prop drilling: stateless and testable vs more parameters.",
            "Immutable data vs mutable performance: stable immutable types enable skipping, but copying costs; persistent collections help.",
            "LazyColumn vs Column: virtualisation vs simplicity.",
            "Effects vs direct calls: correct lifecycle vs boilerplate.",
            "AndroidView interop vs Compose-native: reuse vs purity.",
        ],
        "architecture": [
            "UI layer: composables and previews",
            "state holder: ViewModel with UiState (StateFlow or mutableStateOf)",
            "data layer: repositories and use cases",
            "one-way flow: UI event -> ViewModel -> new state -> recomposition",
            "effects: LaunchedEffect for suspend work, DisposableEffect for listeners",
            "navigation and saved state",
        ],
        "worked_example": (
            "Three scopes read count, a derived parity and filter. Changing count 0 to 1 "
            "invalidates counter (raw state) and parity (even to odd). Changing 1 to 3 "
            "invalidates counter again but not parity, because derived(3) is still odd - that "
            "is the point of derivedStateOf. Changing filter touches only filter_label. No "
            "global screen recomposition is needed."
        ),
        "skeleton": """STATE = {"count": 0, "filter": "all"}
READERS = {}
SCOPES = {}
LOG = []

def remember(fn):
    # TODO: record what each scope reads
    ...

def read(reads, key):
    # TODO: record a raw state read
    ...

def derived(reads, key, compute):
    # TODO: record the computed value
    ...

def set_state(key, value):
    # TODO: invalidate only interested scopes
    ...
""",
        "implementation": """STATE = {"count": 0, "filter": "all"}
READERS = {}
SCOPES = {}
LOG = []


def remember(fn):
    name = fn.__name__

    def run():
        reads = READERS.setdefault(name, [])
        reads.clear()
        LOG.append(f"compose {name}")
        return fn(reads)

    SCOPES[name] = run
    return run


def read(reads, key):
    reads.append(("key", key, None, None))
    return STATE[key]


def derived(reads, key, compute):
    value = compute(STATE[key])
    reads.append(("derived", key, value, compute))
    return value


def set_state(key, value):
    STATE[key] = value
    for name, reads in list(READERS.items()):
        dirty = any(
            dep == key and (kind == "key" or compute(value) != old)
            for kind, dep, old, compute in reads
        )
        if dirty:
            LOG.append(f"invalidate {name}")
            SCOPES[name]()


@remember
def counter(reads):
    return f"count={read(reads, 'count')}"


@remember
def parity(reads):
    return derived(reads, "count", lambda n: "even" if n % 2 == 0 else "odd")


@remember
def filter_label(reads):
    return f"filter={read(reads, 'filter')}"


print(counter())
print(parity())
print(filter_label())
LOG.clear()
set_state("count", 1)
print("count 0->1:", LOG)
LOG.clear()
set_state("count", 3)
print("count 1->3:", LOG)
LOG.clear()
set_state("filter", "remote")
print("filter:", LOG)""",
        "line_notes": [
            "READERS stores what each scope actually read, not what it might read; that is the basis of fine-grained recomposition.",
            "remember stands in for Compose's remember: it associates a read set with a stable scope name across recompositions.",
            "derived stores the computed value and its function so invalidation can compare old and new.",
            "A raw state read always invalidates, even if the UI would look identical - the runtime cannot know.",
            "set_state recomposes immediately for a readable demo; real Compose schedules work on the next frame.",
            "This model recomposes whole functions; Compose's groups can skip much finer.",
        ],
        "expected_output": """count=0
even
filter=all
count 0->1: ['invalidate counter', 'compose counter', 'invalidate parity', 'compose parity']
count 1->3: ['invalidate counter', 'compose counter']
filter: ['invalidate filter_label', 'compose filter_label']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Scrolling stutters and the Layout Inspector shows the whole screen recomposing. "
            "The usual causes: a fast-changing state (scroll offset, animation value) read "
            "high in the tree; unstable parameters (a List, an inline lambda, a mutable data "
            "class) making children unskippable; heavy work (sorting, formatting, regex) done "
            "directly in composition; or LaunchedEffect(Unit) capturing the first value "
            "forever. Diagnose with recomposition counts and composition tracing before "
            "changing code. Fix by moving the read down to the smallest scope, wrapping a "
            "derived value in derivedStateOf, using immutable or persistent collections and "
            "stable keys, remembering expensive computations, and keying effects on the "
            "values they use. Re-measure after each change - premature 'optimisation' can "
            "make the tree less stable."
        ),
        "followups": [
            {
                "q": "What exactly triggers recomposition?",
                "a": "A state read inside a scope, followed by a write to that state, marks the scope invalid. Compose schedules it, and when it runs it may skip groups whose inputs are unchanged. It is not 'the screen re-renders': it is per-scope invalidation plus skipping. That is why where you read state matters as much as what it is.",
            },
            {
                "q": "Why does remember not survive a configuration change?",
                "a": "remember lives in the composition, which is discarded when the activity is recreated (rotation, theme change, process death). rememberSaveable writes into the saved instance state bundle so the value is restored. Use remember for derived or cached values and rememberSaveable for user input and UI state that must survive.",
            },
            {
                "q": "What is state hoisting and why do it?",
                "a": "Moving state up to the caller and passing the value plus an event lambda down. The child becomes stateless and reusable, the state has one owner, and it is testable without a UI. The cost is more parameters (prop drilling), which is often worth it; use a ViewModel when the state is screen-level.",
            },
            {
                "q": "Why can an equal List parameter still cause recomposition?",
                "a": "Compose's skipping relies on stable types and equals. List is an interface with unknown implementations, so the compiler marks it unstable and treats the parameter as changed on every recomposition. immutableListOf or a stable data class with stable fields fixes it. It is a performance detail, not a correctness one.",
            },
            {
                "q": "LaunchedEffect vs DisposableEffect?",
                "a": "LaunchedEffect starts a coroutine tied to the composition and a key; a key change cancels and restarts it - use it for suspend work such as collecting a flow. DisposableEffect is for setup and cleanup that is not suspendable, with onDispose for removing listeners or closing resources. Both run after a successful composition, never during it.",
            },
        ],
        "spoken_answer": (
            "Compose is declarative: a composable describes UI for the current state, and the "
            "runtime tracks which state each scope read. When state changes, only the readers "
            "are invalidated and recomposed, and unchanged groups can be skipped. remember "
            "keeps values across recomposition, rememberSaveable survives rotation, and "
            "hoisting state keeps components stateless. The performance bugs come from "
            "reading fast-changing state too high, unstable parameters such as List or "
            "inline lambdas, heavy work in composition, and effects with the wrong keys. I "
            "debug them with recomposition counts and tracing, then move reads down, derive "
            "values, stabilise data and re-measure - never guess."
        ),
        "project_drill": [
            {
                "q": "app/coach/static/coach.js updates the countdown by mutating node.textContent and classList every second. How would Compose express the same UI?",
                "a": "remaining becomes state (var remaining by remember { mutableIntStateOf(...) }), a LaunchedEffect decrements it, and the text and colour are pure expressions of it. Only the composables that read it recompose; no node is mutated by hand. The imperative version has two sources of truth - the number and the DOM - which is exactly the bug Compose removes.",
            },
            {
                "q": "The Tab handler in coach.js writes area.value and selectionStart directly. What is the Compose equivalent, and why is direct mutation a bug there?",
                "a": "A Compose TextField is hoisted: you pass a TextFieldValue and receive onValueChange, then produce the new value (text plus selection) yourself. Mutating the underlying editor state directly fights the recomposition model - the next recomposition can overwrite your change and the state and UI disagree. The JS code has the same smell: it reaches into the DOM instead of owning the value.",
            },
            {
                "q": "base.html is server-rendered: every form POST returns a whole new page. What does Compose do differently?",
                "a": "A full response replaces the document, so all UI state not in the URL or saved state is lost. Compose keeps the composition alive and recomposes only affected scopes, so scroll position, focus and in-progress input survive a state change. Both models are valid - server rendering is simpler and stateless - but the debugging mental model differs.",
            },
            {
                "q": "mentor_lesson.html hides answers inside details. What is the Compose equivalent, and why rememberSaveable?",
                "a": "var expanded by rememberSaveable { mutableStateOf(false) } toggled by a clickable header. rememberSaveable because the expansion should survive rotation and process death - it is user-visible state, not a cache. A plain remember would reset on every configuration change, the Compose version of losing the open/closed state on refresh.",
            },
            {
                "q": "coach.js adds beforeunload and beforeprint listeners with no removal. How does Compose's DisposableEffect make the cleanup explicit?",
                "a": "DisposableEffect(Unit) { window.addEventListener(...); onDispose { window.removeEventListener(...) } } ties registration to composition: when the composable leaves, cleanup runs. The JS code registers once for the page lifetime, which happens to be fine there; the moment the same code runs in a component that mounts and unmounts (or a SPA), the missing removal becomes a leak and a stale handler.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the parity selector to a raw read of count "
            "and predict which log lines change for count 1->3. Then add an animation scope "
            "that reads a rapidly changing 'frame' state and explain why reading it in the "
            "parent is a performance bug."
        ),
        "common_errors": [
            "Reading fast-changing state in a high-level composable",
            "Doing heavy work directly in a composable body",
            "Using LaunchedEffect(Unit) when it depends on a parameter",
            "Forgetting keys in LazyColumn",
            "Mutating state directly instead of through a snapshot write",
            "Confusing remember with rememberSaveable",
            "Unstable parameters (List, lambdas, mutable classes)",
            "Launching a coroutine outside a lifecycle-aware scope",
            "Hoisting too little (duplicated state) or too much (prop drilling)",
        ],
        "modifications": [
            "Add a 'frame' state read by a parent and show that the whole tree recomposes.",
            "Replace the raw count read in parity with derived and show the skipped recomposition.",
            "Add a remember-style cache for an expensive computation and count how many times it runs.",
        ],
        "challenge": (
            "Implement a LazyColumn-style window over 1,000 items that composes only the "
            "visible ten plus overscan, and show that scrolling one item composes one new "
            "item and disposes one - with stable keys, reordering moves state instead of "
            "losing it."
        ),
        "interview": [
            {"q": "What is recomposition and how do you debug it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is state hoisting?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is a List parameter unstable in Compose?", "company": "Google", "evidence": "COMMON PATTERN"},
        ],
    },
}
