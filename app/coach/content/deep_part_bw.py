"""Deep-topic blueprints, batch BW.

These blueprints are merged into ``DEEP_BLUEPRINTS`` by ``deep_topics`` when
this module is imported, so this file imports nothing from the app: it is pure
data plus runnable, stdlib-only lesson code.

Topics: shell scripting, metrics and alerting, dependency and supply-chain
security, choosing a database, security testing and experiment tracking with
MLflow. Every ``project_drill`` cites files that exist in this repository.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ops-shell": {
        "depth": "full",
        "intro": (
            "Shell scripting is the glue layer of operations: a text file that launches "
            "processes, wires their streams together and returns one exit status. This "
            "blueprint goes past the syntax - quoting, set -euo pipefail, traps, retries "
            "and exit codes - with a runnable model, a real repo script to drill on and "
            "the follow-ups an interviewer will ask."
        ),
        "what": (
            "A shell script is a file of commands executed by an interpreter (sh, bash, "
            "zsh) in a child process. Every command returns an exit status: 0 means "
            "success, 1-255 means some kind of failure. stdout and stderr are separate "
            "streams, and a pipe connects one process's stdout to the next one's stdin. "
            "Quoting decides whether a value is one word or several and whether glob "
            "characters are expanded."
        ),
        "why": (
            "Almost every deployment path runs through a shell: CI steps, container "
            "entrypoints, cron jobs, backup and migration wrappers. The bugs are "
            "expensive because they are silent - an unquoted variable breaks on a path "
            "with a space, a pipeline hides the failing producer, set -e does not fire "
            "where people assume it does. Correct quoting and exit codes are the "
            "difference between a deploy that failed and a deploy that only looked green."
        ),
        "where": [
            "CI/CD steps that install, test and deploy",
            "Container entrypoints and health-gate wrappers",
            "Cron jobs for backups, reports and cleanup",
            "Local developer tooling around a Python or Node app",
        ],
        "how": [
            "Start with a shebang (#!/usr/bin/env bash) and a one-line purpose comment.",
            "Turn on strict mode early: set -euo pipefail, and know its exceptions.",
            "Quote every expansion: \"$var\", \"$@\", \"$(command)\".",
            "Parse options before positionals; support -- as the end of options.",
            "Validate dependencies (command -v python) and required variables (${VAR:?message}).",
            "Put work in small functions with clear inputs and return codes.",
            "Register cleanup with trap cleanup EXIT so temp files die on any path.",
            "Create temp files with mktemp, never a fixed /tmp/name.",
            "Log to stderr, keep stdout for machine-readable output, and never log secrets.",
            "Exit with the real status: propagate the child's code, do not always exit 0.",
        ],
        "tradeoffs": [
            "Bash features vs POSIX sh portability: arrays and [[ ]] are convenient but not in sh; Alpine containers only have ash.",
            "set -e safety vs surprise: it is disabled in conditions and pipelines without pipefail, so critical steps still need || exit 1.",
            "Shell vs Python: shell is best for process orchestration, Python for parsing, JSON and real data structures.",
            "Fast fail vs retry: a flaky network call wants retries with backoff; a validation error should stop immediately.",
            "Verbose (set -x) vs quiet: great for debugging, dangerous when arguments contain tokens.",
            "One big script vs many small ones: one file is easy to run, many functions are easy to test.",
        ],
        "architecture": [
            "entrypoint: shebang -> parse args -> validate tools and env -> work -> trap cleanup -> exit status",
            "failure path: any untested non-zero command stops the script (set -e) -> EXIT trap runs -> non-zero exit",
            "observability: human logs on stderr, data on stdout, the command echoed before destructive steps",
        ],
        "worked_example": (
            "scripts/coach_smoke.py in this repo is the shell contract written in Python: "
            "it takes the base URL as argv[1] (default http://127.0.0.1:8091), polls "
            "/coach/api/health until it answers 200 or 60 seconds pass, GETs twelve coach "
            "pages, prints status plus byte count for each, and finally exits 1 if any page "
            "failed - or raises SystemExit('server did not become ready') if health never "
            "came up. The model below keeps the two behaviours that matter: a retrying "
            "health gate and one final exit code the caller can trust."
        ),
        "skeleton": """# A health-gate script, modeled in Python.
import shlex

RESPONSES = {"api": [503, 200], "coach": [200]}
CALLS = {"api": 0, "coach": 0}


def curl_status(service):
    # TODO: return the next simulated HTTP status


def wait_for(service, attempts=3):
    # TODO: retry until 200, print each attempt, return 0 or 1


def cleanup(path):
    # TODO: print the trap line with a safely quoted path


def main(argv):
    # TODO: parse a base URL and --dry-run, run the gate, return an exit code


try:
    code = main(["coach_smoke.sh", "http://127.0.0.1:8091"])
finally:
    cleanup("/tmp/smoke notes")
print("exit:", code)
print("dry exit:", main(["coach_smoke.sh", "--dry-run"]))

# TODO: word-splitting and pipefail demos
""",
        "implementation": """# A health-gate script, modeled in Python so it runs anywhere.
# The shell rules: quote every variable, set -euo pipefail, return meaningful
# exit codes, clean up in a trap, and retry before giving up.
import shlex

RESPONSES = {"api": [503, 200], "coach": [200]}
CALLS = {"api": 0, "coach": 0}


def curl_status(service):
    codes = RESPONSES[service]
    i = CALLS[service]
    CALLS[service] += 1
    return codes[min(i, len(codes) - 1)]


def wait_for(service, attempts=3):
    for attempt in range(1, attempts + 1):
        code = curl_status(service)
        print(f"{service}: attempt {attempt} -> {code}")
        if code == 200:
            return 0
    print(f"{service}: giving up")
    return 1


def cleanup(path):
    print(f"trap: removing {shlex.quote(path)}")


def main(argv):
    flags = [arg for arg in argv[1:] if arg.startswith("--")]
    positional = [arg for arg in argv[1:] if not arg.startswith("--")]
    base = positional[0] if positional else "http://127.0.0.1:8091"
    dry_run = "--dry-run" in flags
    print("health:", shlex.quote(base + "/coach/api/health"))
    if dry_run:
        print("dry run: no requests")
        return 0
    failures = [service for service in ("api", "coach") if wait_for(service)]
    print("failures:", " ".join(failures) or "none")
    return 1 if failures else 0


try:
    code = main(["coach_smoke.sh", "http://127.0.0.1:8091"])
finally:
    cleanup("/tmp/smoke notes")
print("exit:", code)
print("dry exit:", main(["coach_smoke.sh", "--dry-run"]))

# Word splitting: an unquoted variable loses its spaces, a quoted one does not.
files = "release notes.txt"
print("unquoted words:", len(files.split()))
print("quoted:", shlex.split(shlex.quote(files)))


def pipeline(_producer_ok, consumer_ok):
    return 0 if consumer_ok else 1


def pipeline_pipefail(producer_ok, consumer_ok):
    return 0 if producer_ok and consumer_ok else 1


producer_ok, consumer_ok = False, True
print("without pipefail:", pipeline(producer_ok, consumer_ok))
print("with pipefail:", pipeline_pipefail(producer_ok, consumer_ok))
""",
        "line_notes": [
            "wait_for returns an exit code instead of raising: the caller decides whether a failure is fatal, exactly like a shell function returning 1.",
            "shlex.quote is the Python equivalent of wrapping a variable in single quotes, so the path with a space stays one word.",
            "The finally block is trap EXIT: cleanup runs on success and on failure.",
            "Flags are filtered out before choosing the base URL - argument order is not option order.",
            "pipeline returns the consumer's status; pipeline_pipefail returns non-zero if any stage failed. That is precisely what set -o pipefail changes.",
        ],
        "expected_output": """health: http://127.0.0.1:8091/coach/api/health
api: attempt 1 -> 503
api: attempt 2 -> 200
coach: attempt 1 -> 200
failures: none
trap: removing '/tmp/smoke notes'
exit: 0
health: http://127.0.0.1:8091/coach/api/health
dry run: no requests
dry exit: 0
unquoted words: 2
quoted: ['release notes.txt']
without pipefail: 0
with pipefail: 1""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A CI step runs `curl -fsS $URL | tee health.log` and checks only the "
            "pipeline status. When the URL is unreachable curl exits 7, but tee exits 0, "
            "so the pipeline reports success and the deploy continues with a stale log. "
            "Why: without pipefail a pipeline's status is the last command's status. Fix: "
            "`set -o pipefail`, or read ${PIPESTATUS[0]} in bash. The repo avoids the same "
            "class of bug in scripts/coach_smoke.py by collecting failures and exiting 1 "
            "instead of merely printing status codes; and an unquoted $JOB_AGENT_DATA_DIR "
            "containing a space would split into two arguments before Python ever sees it."
        ),
        "followups": [
            {
                "q": "Why does set -e not always stop the script?",
                "a": "It is ignored in contexts the shell is already testing: a command in an if/while condition, a stage of && or ||, a negated command with !, and (in some shells) commands inside command substitution. Critical steps still need an explicit `|| exit 1`.",
            },
            {
                "q": "What does set -o pipefail change?",
                "a": "Without it a pipeline returns the last command's status, so `false | true` is 0. With it the pipeline returns the first non-zero status, so the same pipeline is 1. That is what makes `curl | tee` safe to check.",
            },
            {
                "q": "Why quote every variable expansion?",
                "a": "An unquoted expansion is split on IFS and glob-expanded. `rm -rf $DIR` with DIR='/tmp/old backups' becomes two arguments, and `[ -n $NAME ]` becomes a syntax error when NAME is empty. \"$var\" stays one word.",
            },
            {
                "q": "What is a trap and when do you use one?",
                "a": "A handler for a signal or shell event, most often `trap cleanup EXIT`. It removes temp directories, kills child processes or restores state whether the script succeeded, failed or was interrupted - the same idea as finally in Python.",
            },
            {
                "q": "What exit codes should a script return?",
                "a": "0 on success, 1 for a generic failure, 2 for usage errors, and distinct codes for distinct failure classes if callers need to branch. Values above 255 wrap around. CI only checks non-zero, but cron alerts and humans read the code.",
            },
        ],
        "spoken_answer": (
            "I treat a shell script as a small program with a contract: it takes quoted "
            "arguments, validates its environment, does one job, cleans up in a trap and "
            "returns the real exit status. I start with a shebang and set -euo pipefail, I "
            "quote every expansion, and I never trust a pipeline's status without pipefail "
            "or PIPESTATUS. Retries belong only around genuinely transient steps such as a "
            "health check; validation failures stop immediately. In this repo the smoke "
            "script shows the contract: it polls /coach/api/health, reports each page, and "
            "exits non-zero if anything failed, so CI can trust it. For anything involving "
            "parsing or data structures I switch to Python and keep the shell for process "
            "orchestration."
        ),
        "project_drill": [
            {
                "q": "scripts/coach_smoke.py takes the base URL as argv[1] and defaults to http://127.0.0.1:8091. What must a shell wrapper do to preserve that contract?",
                "a": "Pass the URL as one quoted argument - `python scripts/coach_smoke.py \"$BASE\"` - and forward the exit code with `exec python ...` or `exit $?`. Do not re-parse the URL in shell; the script already owns the default and the health path.",
            },
            {
                "q": "scripts/coach_demo.py documents a PowerShell invocation that sets JOB_AGENT_DATA_DIR to a temp directory before running. Why set it per command instead of exporting it globally?",
                "a": "The demo intentionally writes to a throwaway database. A per-command assignment scopes the change to that process tree, and app/config.py reads the variable when settings are built, so the demo cannot touch the real %LOCALAPPDATA% data directory that the dashboard uses.",
            },
            {
                "q": "app/config.py reads environment variables and .env.example documents them. How should a shell script load that configuration safely?",
                "a": "Export only what you need, or let Python's dotenv loader read the file. Never `source .env` blindly - it executes whatever the file contains. Quote values, fail on missing required ones with ${VAR:?VAR is required}, and keep secrets out of set -x output.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a third service that always returns "
            "500 and predict the failures line and exit code before running. Then add "
            "--attempts 5 and explain why the api attempts do not become 5."
        ),
        "common_errors": [
            "Writing [ $NAME = x ] without quotes; an empty NAME becomes a syntax error.",
            "Parsing ls output instead of using globs or find -print0.",
            "Ignoring that cd can fail, so later commands run in the wrong directory.",
            "Leaking secrets through set -x or into a log file that gets committed.",
        ],
        "modifications": [
            "Add a --service api filter and keep the exit-code semantics.",
            "Replace the retry loop with exponential backoff and print the delay.",
            "Make the trap also remove a temp directory created with mktemp.",
        ],
        "challenge": (
            "Write both a bash and a PowerShell wrapper that starts the dashboard, waits on "
            "/coach/api/health, runs scripts/coach_smoke.py and always kills the server - "
            "preserving the smoke test's exit code. Explain why `trap ... EXIT` and "
            "try/finally are the same idea."
        ),
        "interview": [
            {"q": "How do you make a shell script safe to run in CI?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between set -e and set -o pipefail?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle cleanup when a script fails halfway?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "ops-metrics": {
        "depth": "full",
        "intro": (
            "A metric is a number with a timestamp and labels; an alert is a query that "
            "wakes someone up. This topic covers the four golden signals, the difference "
            "between an average and a tail, why histograms are not counters, and how to "
            "alert on an error budget instead of on every error - with a runnable model "
            "that shows each point."
        ),
        "what": (
            "Metrics are cheap numeric time series (counters only go up, gauges go up and "
            "down, histograms record a distribution in buckets). A monitoring system "
            "scrapes or receives them, stores them with labels, and evaluates queries and "
            "alert rules over windows. Logs and traces explain a single event; metrics tell "
            "you that something is wrong and how much."
        ),
        "why": (
            "You cannot debug a production system you cannot see. Metrics detect user pain "
            "before tickets do, show whether a change helped, drive capacity and autoscaling, "
            "and give a postmortem evidence instead of a story. Good alerting also protects "
            "the on-call human: too many low-value pages train people to ignore them."
        ),
        "where": [
            "Dashboards for latency, error rate, saturation and traffic",
            "Paging on SLO burn rate or on symptoms users feel",
            "Autoscaling and capacity planning",
            "Postmortems and before/after comparisons of a release",
        ],
        "how": [
            "Instrument at the boundaries: HTTP handlers, DB calls, queue consumers, outbound APIs.",
            "Pick the four golden signals: latency, traffic, errors, saturation.",
            "Keep labels low-cardinality: route template, status class, method - never user ids or raw URLs.",
            "Use histograms for latency, not a single average; choose buckets around your SLO.",
            "Define an SLO (for example 99% of requests under 300 ms over 30 days) and derive the error budget.",
            "Alert on multi-window burn rate, not on a single threshold crossing.",
            "Separate symptom alerts (users hurt) from cause alerts (disk full) and keep cause alerts for capacity.",
            "Every alert needs a runbook link, an owner and a silence policy.",
            "Watch for retries and health checks that make the numbers look better than reality.",
        ],
        "tradeoffs": [
            "Mean vs percentile: the mean hides the slow tail; p95/p99 show it but are noisy at low traffic.",
            "Histogram vs summary: histograms aggregate across instances, summaries do not; summaries give exact quantiles per instance.",
            "Cardinality vs detail: a user_id label makes every question answerable and the TSDB explode.",
            "Per-error alerts vs burn-rate alerts: 40 pages vs 1 page for the same incident.",
            "Deep health checks vs shallow: a deep check that touches the DB can turn a slow DB into a restart loop.",
            "Retention vs cost: raw high-resolution series are expensive; downsample old data.",
        ],
        "architecture": [
            "emit: app/DB/queue expose counters, gauges and histograms on an endpoint (or push to an agent)",
            "collect: scrape every 15-60s -> TSDB with labels -> query language -> dashboards and alert rules",
            "act: alertmanager groups, deduplicates, silences and routes to email/Telegram/on-call; logs and traces give the detail",
        ],
        "worked_example": (
            "Ten request latencies in milliseconds: 120, 130, 140, 150, 160, 170, 180, 190, "
            "200, 2500. The mean is 394.0 ms - it looks acceptable. The p95 is 2500 ms: one "
            "slow request in ten. The histogram (100, 200, 500, 1000, 5000) shows 9 requests "
            "at or under 200 ms and 10 at or under 5000 ms, so the tail is visible in the "
            "buckets even though it disappears in the average. With a 99% SLO, 40 errors in "
            "1000 requests is a 4% error rate and a burn rate of 4 - four times the budget "
            "spend that keeps you inside 30 days - while 3 errors is a burn of 0.3 and pages "
            "nobody."
        ),
        "skeleton": """# Metrics that page someone: golden signals, percentiles, burn rate.
LATENCIES = [120, 130, 140, 150, 160, 170, 180, 190, 200, 2500]
BUCKETS = [100, 200, 500, 1000, 5000]


def histogram(values, buckets):
    # TODO: cumulative counts: how many values are <= each bucket


def percentile(values, q):
    # TODO: sort and pick the nearest rank


# TODO: print mean, p50/p95 and the histogram

SLO = 0.99


def budget(requests, errors):
    # TODO: error rate, burn rate, page yes/no


# TODO: print a quiet hour and a bad hour

# TODO: compare per-error pages with burn-rate pages

LABELS = {"route": 12, "status": 4, "user_id": 500}
# TODO: multiply label values to show cardinality

# TODO: shallow vs deep health check

# TODO: show that a retried call reports 100% success but 3 attempts
""",
        "implementation": """# Metrics that page someone: golden signals, percentiles, burn rate.
LATENCIES = [120, 130, 140, 150, 160, 170, 180, 190, 200, 2500]
BUCKETS = [100, 200, 500, 1000, 5000]


def histogram(values, buckets):
    counts = {str(b): sum(1 for value in values if value <= b) for b in buckets}
    counts["+Inf"] = len(values)
    return counts


def percentile(values, q):
    ordered = sorted(values)
    index = min(len(ordered) - 1, int(q / 100 * len(ordered)))
    return ordered[index]


print("mean:", sum(LATENCIES) / len(LATENCIES))
print("p50:", percentile(LATENCIES, 50), "p95:", percentile(LATENCIES, 95))
print("histogram:", histogram(LATENCIES, BUCKETS))

SLO = 0.99


def budget(requests, errors):
    error_rate = errors / requests
    burn = error_rate / (1 - SLO)
    return f"error_rate={error_rate:.1%} burn={burn:.1f} page={burn > 2}"


print("quiet hour:", budget(1000, 3))
print("bad hour:  ", budget(1000, 40))


def alerts(errors, mode):
    if mode == "per-error":
        return errors
    return 1 if errors / 1000 / (1 - SLO) > 2 else 0


print("pages per-error:", alerts(40, "per-error"), "pages burn-rate:", alerts(40, "burn-rate"))

LABELS = {"route": 12, "status": 4, "user_id": 500}
series = 1
for value in LABELS.values():
    series *= value
print("series with user_id:", series, "without:", series // LABELS["user_id"])


def shallow():
    return True


BACKEND = {"db": False}


def deep():
    return all(BACKEND.values())


print("shallow:", shallow(), "deep:", deep())


def attempt_summary(attempts):
    tries = 0
    for outcome in attempts:
        tries += 1
        if outcome == "ok":
            return {"success_rate": 1.0, "attempts": tries}


print("retried call:", attempt_summary(["fail", "fail", "ok"]))
""",
        "line_notes": [
            "Histogram buckets are cumulative (value <= bucket), matching Prometheus le semantics; the +Inf bucket always equals the count.",
            "The mean is computed over all values, which is exactly why the 2500 ms outlier gets diluted to 394 ms.",
            "Burn rate divides the observed error rate by the budget rate (1 - SLO); 1.0 spends the whole 30-day budget in 30 days.",
            "The per-error alert returns 40 pages for the same incident the burn-rate rule pages once.",
            "Labels multiply: adding a 500-value user_id to 12 routes and 4 statuses takes 48 series to 24000.",
        ],
        "expected_output": """mean: 394.0
p50: 170 p95: 2500
histogram: {'100': 0, '200': 9, '500': 9, '1000': 9, '5000': 10, '+Inf': 10}
quiet hour: error_rate=0.3% burn=0.3 page=False
bad hour:   error_rate=4.0% burn=4.0 page=True
pages per-error: 40 pages burn-rate: 1
series with user_id: 24000 without: 48
shallow: True deep: False
retried call: {'success_rate': 1.0, 'attempts': 3}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The latency dashboard is green - mean 394 ms - while users complain about a "
            "slow checkout. Why: the mean is dominated by the many fast requests, and the "
            "one 2500 ms request barely moves it. The p95 and the 5000 ms bucket show the "
            "tail immediately. A second, subtler case: an HTTP client retries three times "
            "and the service records only the final outcome, so the success dashboard says "
            "100% while the dependency saw three failures per request. Record attempts as "
            "well as outcomes. In this repo the same honesty shows up in "
            "app/tracking/reports.py, which prints an explicit shortfall instead of "
            "rounding a missed target up, and in scripts/coach_smoke.py, which prints the "
            "health payload and every page status instead of a single 'ok'."
        ),
        "followups": [
            {
                "q": "Why not alert on CPU above 80%?",
                "a": "CPU is a cause, not a symptom: a busy service can be healthy and an idle one can be broken. Page on user-visible symptoms (error rate, latency versus SLO); keep CPU alerts for capacity warnings that are not urgent.",
            },
            {
                "q": "How do you compute p95 across multiple instances?",
                "a": "You cannot average per-instance p95s. With histograms, sum the cumulative bucket counts across instances and compute the quantile from the merged buckets. That is why histograms are preferred for aggregation.",
            },
            {
                "q": "What is a burn rate and why multi-window?",
                "a": "Burn rate = observed error rate / (1 - SLO). A 2x burn spends the 30-day budget in 15 days. A long window catches persistent problems, a short window catches fast ones and makes the alert reset quickly; firing on both reduces flapping and false pages.",
            },
            {
                "q": "What is cardinality and why does it cost money?",
                "a": "Each unique label combination is a separate time series. A user_id or full URL label multiplies series by thousands, increasing memory, disk and query time. Keep labels bounded and move high-cardinality detail to logs or traces.",
            },
            {
                "q": "Why can a deep health check be dangerous?",
                "a": "If it checks the database and the database slows down, every probe times out, the orchestrator restarts the app, and the restart stampede makes the database worse. Use a shallow liveness check plus a separate readiness check that fails closed without restarting.",
            },
        ],
        "spoken_answer": (
            "I start from the four golden signals - latency, traffic, errors and saturation "
            "- and instrument at the boundaries with low-cardinality labels. Latency goes "
            "into histograms, not averages, because one slow request in ten disappears in "
            "a mean of 394 ms but is obvious at p95. I define an SLO and alert on "
            "multi-window burn rate: a 4% error rate against a 99% SLO is a burn of 4, "
            "while per-error alerting would send forty pages for the same incident. Alerts "
            "must be symptoms users feel, with a runbook and an owner; causes like disk "
            "usage are capacity warnings. Finally I check that retries and deep health "
            "checks are not flattering the numbers - record attempts, not just outcomes."
        ),
        "project_drill": [
            {
                "q": "scripts/coach_smoke.py prints the JSON from /coach/api/health and a status plus byte count per page. Turn that into a metric. Which type is each part?",
                "a": "Page status is a counter of successes/failures per route; response bytes are a gauge or a histogram; health payload fields (like a topic count) are gauges. The exit code stays the alert: non-zero means at least one page failed.",
            },
            {
                "q": "app/db/base.py exposes healthcheck() as SELECT 1. Is that a shallow or a deep check, and what would you add?",
                "a": "It is a liveness check on the connection - shallow but fast. A readiness check could also verify that migrations are applied (the schema_migrations rows) and that a simple read on a real table works, while staying cheap enough to run often.",
            },
            {
                "q": "app/tracking/reports.py writes a daily Markdown report with run id, duration, target and an explicit shortfall. Why is that better than a success percentage alone?",
                "a": "It records the context needed to act: how many applications were prepared against the target, and why the number is short. A success percentage hides whether the agent stopped early, was blocked, or found nothing relevant - the same reason an alert needs a runbook, not just a threshold.",
            },
            {
                "q": "app/coach/coverage.py reports authored and planned counts over a roadmap. What is the metric, and what would a bad alert look like?",
                "a": "Coverage is a gauge (authored / total per roadmap area). A bad alert would page when a single item is planned; a useful one would track the trend and warn when a whole area has zero authored topics, since that is the actionable gap.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a 300 ms bucket and explain what "
            "changes in the histogram but not in the mean. Then set SLO to 0.95 and predict "
            "which of the two hours now pages."
        ),
        "common_errors": [
            "Alerting on CPU or memory instead of on user-visible symptoms.",
            "Putting user_id, request_id or the raw URL in a metric label.",
            "Using the mean latency for an SLO or a dashboard headline.",
            "Letting retries and health checks hide errors from the error-rate metric.",
        ],
        "modifications": [
            "Add a 300 ms bucket and a p99 line, then explain the difference from p95.",
            "Make budget() return a dict and format it in the caller, so the logic is testable.",
            "Add a multi-window rule: page only if both the 5-minute and the 1-hour burn exceed 2.",
        ],
        "challenge": (
            "Given a week of per-minute request and error counts, implement the multi-window "
            "burn-rate rule for a 99.9% SLO (fast: 2% budget in 1 hour; slow: 5% in 6 hours), "
            "and compare how many times it pages versus a fixed 5%-error-rate threshold."
        ),
        "interview": [
            {"q": "What are the golden signals and how do you instrument them?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you design alerting so on-call is sustainable?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why are percentiles better than averages for latency?", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
    "sec-dependency": {
        "depth": "full",
        "intro": (
            "Supply-chain security is about everything that gets code into your process "
            "besides the code you wrote: packages, their dependencies, the build backend "
            "that runs on install, the index they come from, the lockfile, the CI token and "
            "the container base image. This blueprint shows where trust enters, how an "
            "audit actually works, and how this repo handles requirements, secrets and "
            "tokens."
        ),
        "what": (
            "A software supply chain is the set of sources, transformations and artifacts "
            "between a maintainer's commit and your running program. Attacks target any "
            "link: a hijacked package, a typosquatted name, a malicious install script, a "
            "compromised CI action, a leaked publish token or a tampered wheel. Defence is "
            "a combination of pinning, provenance, least privilege and monitoring - not a "
            "single scanner."
        ),
        "why": (
            "A dependency runs with your permissions: it can read your environment, your "
            "files and your tokens. One compromised transitive package can reach every "
            "secret in CI. Install scripts execute before you ever import the package, and "
            "a version range silently accepts whatever was published this morning. Pinning "
            "plus hashes plus a reviewed update process turns an unbounded risk into a "
            "small, auditable diff."
        ),
        "where": [
            "Python/Node packages and their transitive dependencies",
            "Container base images and OS packages",
            "CI/CD actions, plugins and pre-commit hooks",
            "Model weights and datasets downloaded from hubs",
        ],
        "how": [
            "Minimise dependencies: every package is an attack surface and a maintenance cost.",
            "Pin exact versions in the lockfile, not only in the manifest, and commit the lock.",
            "Install with hashes (pip --require-hashes) so a changed wheel is rejected.",
            "Use one trusted index (or a private mirror) via index-url; extra-index-url re-opens dependency confusion.",
            "Prefer wheels and reviewed changelogs; read the diff of an update, not only its version number.",
            "Run an automated audit (pip-audit, Dependabot, OSV) and triage advisories with a deadline.",
            "Generate an SBOM so you can answer 'are we affected?' in minutes.",
            "Give CI tokens the smallest scope and shortest life; never commit publish credentials.",
            "Keep secrets out of the repo and out of logs; rotate anything that leaked.",
            "Verify provenance where available (sigstore, trusted publishing) before you trust an artifact.",
        ],
        "tradeoffs": [
            "Pinning vs patching: exact pins are reproducible but freeze known CVEs until you update deliberately.",
            "Hashes vs convenience: --require-hashes blocks tampering and also blocks casual edits to requirements.",
            "Private mirror vs public index: a mirror is controlled but becomes stale or a single point of failure.",
            "Auto-update bots vs review: bots keep you current, humans still need to read the diff.",
            "Minimal dependencies vs features: fewer packages mean more code you own.",
            "Vendoring vs freshness: a vendored copy cannot be hijacked upstream but stops receiving fixes.",
        ],
        "architecture": [
            "sources: public index / private mirror / git URL -> resolver -> lockfile with versions and hashes",
            "build: wheel or sdist -> build backend runs -> artifact store -> deploy; audit and SBOM at this boundary",
            "runtime: process env with least-privilege secrets; tokens stored outside the repo; logs redacted",
        ],
        "worked_example": (
            "Audit this repo's requirements lines: fastapi==0.162.0, SQLAlchemy==2.1.6 and "
            "pytest==9.2.0 are exact pins, while PyYAML>=6.0.2 is an open range - any newer "
            "release satisfies it. Against a toy advisory feed, the pinned pytest version is "
            "flagged and the rest are not. For dependency confusion, a private package at "
            "6.0.2 and a public one at 6.0.3: with --extra-index-url pip considers both and "
            "picks 6.0.3 from the public index, while index-url alone picks 6.0.2 from the "
            "private one. Finally, --require-hashes accepts the wheel whose sha256 matches "
            "the requirement line and rejects the tampered bytes."
        ),
        "skeleton": """# Audit a requirements file: pinning, advisories, confusion, hashes.
import hashlib
import re

REQUIREMENTS = \"\"\"fastapi==0.162.0
SQLAlchemy==2.1.6
PyYAML>=6.0.2
pytest==9.2.0
\"\"\"
ADVISORIES = {"pytest": {"9.2.0": "CVE-2026-0002"}}
LINE = re.compile(r"^(?P<name>[A-Za-z0-9_.-]+)\\s*(?P<op>==|>=|<=|>|<)?\\s*(?P<version>[0-9.]*)$")


def parse(text):
    # TODO: return name/op/version as a dict, or None


def version_key(version):
    # TODO: '6.0.10' must sort after '6.0.9'


def audit(name, version):
    # TODO: look the exact version up in ADVISORIES


# TODO: print each requirement with pinned= and audit=
# TODO: show what extra-index-url chooses vs index-url
# TODO: check a wheel hash against a --hash=sha256 line
""",
        "implementation": """# Audit a requirements file: pinning, advisories, confusion, hashes.
import hashlib
import re

REQUIREMENTS = \"\"\"fastapi==0.162.0
SQLAlchemy==2.1.6
PyYAML>=6.0.2
pytest==9.2.0
\"\"\"
ADVISORIES = {
    "pytest": {"9.2.0": "CVE-2026-0002"},
    "PyYAML": {"5.4.0": "CVE-2020-14343"},
}
LINE = re.compile(r"^(?P<name>[A-Za-z0-9_.-]+)\\s*(?P<op>==|>=|<=|>|<)?\\s*(?P<version>[0-9.]*)$")


def parse(text):
    match = LINE.match(text.strip())
    return match.groupdict() if match else None


def version_key(version):
    return tuple(int(part) for part in version.split("."))


def audit(name, version):
    return ADVISORIES.get(name, {}).get(version or "", "no known advisory")


for row in (parse(line) for line in REQUIREMENTS.strip().splitlines()):
    pinned = row["op"] == "=="
    print(f"{row['name']:12} {row['op'] or '-':2} {row['version'] or '-':8} pinned={pinned} audit={audit(row['name'], row['version'])}")

# Dependency confusion: with --extra-index-url pip considers both indexes and
# keeps the highest version, whichever index it came from.
private, public = "6.0.2", "6.0.3"
print("extra-index-url picks:", max([private, public], key=version_key))
print("index-url only picks:", private)

# Hash pinning: --require-hashes refuses a wheel whose bytes changed.
wheel = b"wheel:demo-1.0"
digest = hashlib.sha256(wheel).hexdigest()
line = f"demo-pkg==1.0 --hash=sha256:{digest}"
print("good wheel accepted:", f"sha256:{hashlib.sha256(wheel).hexdigest()}" in line)
print("tampered wheel accepted:", f"sha256:{hashlib.sha256(b'wheel:demo-1.1').hexdigest()}" in line)
""",
        "line_notes": [
            "parse() keeps the operator: == is a pin, >= is a range, and the difference is the whole audit.",
            "version_key() compares tuples of ints, so 6.0.10 sorts after 6.0.9 - string comparison would not.",
            "audit() matches the exact installed version; a range has no single version to audit, which is itself the finding.",
            "The confusion demo models pip's resolver: it sees both indexes and keeps the highest version, not the private one.",
            "The hash check is byte-level: a rebuilt or tampered wheel has a different sha256 and --require-hashes refuses it.",
        ],
        "expected_output": """fastapi      == 0.162.0  pinned=True audit=no known advisory
SQLAlchemy   == 2.1.6    pinned=True audit=no known advisory
PyYAML       >= 6.0.2    pinned=False audit=no known advisory
pytest       == 9.2.0    pinned=True audit=CVE-2026-0002
extra-index-url picks: 6.0.3
index-url only picks: 6.0.2
good wheel accepted: True
tampered wheel accepted: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A build works locally and installs a different package in CI. The cause is "
            "usually an unpinned or ranged requirement plus an extra index: PyYAML>=6.0.2 "
            "in this repo's requirements.txt can resolve to a release published after the "
            "local install, and with --extra-index-url a public package can shadow the "
            "private one at a higher version. Diagnose by printing `pip freeze` in both "
            "places and diffing; fix by committing a lock with hashes and using a single "
            "index-url. A second failure mode is a leaked secret: .env, OAuth tokens and "
            "databases are gitignored here precisely because a token in Git history is "
            "forever - rotate, do not just delete the file."
        ),
        "followups": [
            {
                "q": "What is dependency confusion and how do you prevent it?",
                "a": "An attacker publishes a public package with the same name as your private one and a higher version. If pip is configured with --extra-index-url it may choose the public package. Prevent it with a single index-url (or explicit index priority), scoped package names, and hashes pinned to the expected artifacts.",
            },
            {
                "q": "Why pin transitive dependencies too?",
                "a": "You only declare direct dependencies; the resolver pulls transitive ones. A compromised or broken transitive release changes your build even though your requirements.txt did not change. A lockfile records the whole resolved graph.",
            },
            {
                "q": "What does --require-hashes buy you?",
                "a": "Every requirement must have a hash and every downloaded artifact must match it, so a tampered wheel, a MITM, or an unexpected version is rejected before install. It also forces you to update hashes deliberately when you upgrade.",
            },
            {
                "q": "What is an SBOM and when is it useful?",
                "a": "A Software Bill of Materials lists the components and versions in an artifact. When a new CVE drops you can answer 'are we affected, and where?' in minutes instead of grepping environments, and you can ship it to customers who ask.",
            },
            {
                "q": "How do you keep CI publish tokens from becoming the weakest link?",
                "a": "Use short-lived trusted publishing or OIDC instead of long-lived tokens, scope them to a single package, keep them in the CI secret store (never the repo or logs), require review for workflow changes, and rotate immediately if a log or artifact leaks one.",
            },
        ],
        "spoken_answer": (
            "I think of the supply chain as every link between a maintainer's commit and my "
            "process: package indexes, transitive dependencies, build backends that run on "
            "install, CI actions, container images and tokens. I minimise dependencies, "
            "commit a lockfile with hashes, install with --require-hashes from one "
            "index-url so dependency confusion cannot pick a public package, run an audit "
            "and keep an SBOM so a new CVE is a query instead of an investigation. Secrets "
            "stay out of the repo - this repo gitignores .env and OAuth tokens and stores "
            "the Gmail token outside the project - and CI tokens are short-lived and "
            "least-privilege. Updates are reviewed diffs, not blind version bumps."
        ),
        "project_drill": [
            {
                "q": "requirements.txt pins most packages with == but has PyYAML>=6.0.2. What is the risk and what would you change?",
                "a": "A range accepts any newer release, so two installs a week apart can differ and a bad release is picked up automatically. Pin it exactly and let an update bot propose a reviewed bump, or commit a lockfile that records the resolved version and hash.",
            },
            {
                "q": ".gitignore excludes .env, .env.* except .env.example, OAuth token files and *.db. Why is that the real first line of defence?",
                "a": "Secrets and personal data in Git history are effectively permanent - deleting the file in a later commit does not remove it from history. Ignoring them prevents the mistake; .env.example documents the variable names without values so onboarding still works.",
            },
            {
                "q": "tests/test_integrations.py checks the Gmail token round-trip through save/load/delete and that it lives outside the repo. Why is that a security test and not just a unit test?",
                "a": "It asserts the storage location and deletion behaviour of a credential - the properties that decide whether a token can leak into a commit or linger after disconnect. A regression there is a security regression even though the test looks ordinary.",
            },
            {
                "q": ".env.example tells users to generate APP_SECRET_KEY with secrets.token_urlsafe(32), while tests/conftest.py sets a fixed test-secret. Why keep those different?",
                "a": "Production must use a random, secret value; a fixed one would let anyone forge cookies. Tests need determinism, so they set a known value in an isolated environment - the distinction is exactly 'never use the test value in production'.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add `pyyaml==5.4.0` to "
            "REQUIREMENTS and predict the audit column. Then add a second advisory for a "
            "version that only satisfies the >= range and explain why the audit cannot see "
            "it."
        ),
        "common_errors": [
            "Assuming a pinned requirements.txt pins transitive dependencies too.",
            "Using --extra-index-url with a private index and no hash pinning.",
            "Committing .env 'just for CI' or echoing tokens in debug logs.",
            "Installing a package update without reading its changelog or diff.",
        ],
        "modifications": [
            "Add hash checking for every line in REQUIREMENTS and fail when one is missing.",
            "Add a typosquat check: flag names within edit distance 1 of a popular package.",
            "Print a simple SBOM (name, version, sha256) as JSON for the parsed requirements.",
        ],
        "challenge": (
            "Design a CI supply-chain policy for this repo: which index, which lockfile, "
            "which audit tool, which token scope, and what blocks a merge versus what only "
            "warns. Justify each choice with the attack it stops."
        ),
        "interview": [
            {"q": "How do you secure a Python or Node dependency chain?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is dependency confusion and how do you detect it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you respond when a CVE drops in a transitive dependency?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-db-choice": {
        "depth": "full",
        "intro": (
            "Choosing a database is really four questions: what are the access patterns, "
            "what consistency do you need, how much data and concurrency will there be, "
            "and who operates it. This blueprint walks the decision, then proves the "
            "smaller ones - index versus scan, SQLite versus Postgres, WAL writer "
            "contention, transactions - against the actual database layer of this repo."
        ),
        "what": (
            "A database is a data model plus a query model plus a storage engine plus a "
            "transaction and replication story: relational (SQLite, PostgreSQL), document "
            "(MongoDB), key-value (Redis), search (OpenSearch) and analytical warehouses "
            "each optimise different access patterns. 'Choosing' means matching those "
            "properties to the workload and to the team that has to run them."
        ),
        "why": (
            "The data store is the hardest component to replace: schemas leak into code, "
            "migrations are risky, and a wrong choice shows up as locked writes or slow "
            "queries months later. Getting it right early - and knowing when a single "
            "SQLite file is genuinely enough - saves both money and incidents."
        ),
        "where": [
            "A local desktop agent storing one user's jobs and progress",
            "A multi-user dashboard needing concurrent writers",
            "A search feature over documents or listings",
            "An analytics workload over historical rows",
        ],
        "how": [
            "List entities and the exact queries (read/write, by key, by range, by text).",
            "Estimate volume: rows per day, total size, read/write ratio and peak concurrency.",
            "Decide consistency and transaction needs: money and approvals want ACID; feeds can tolerate lag.",
            "Default to a relational store unless there is a proven reason not to.",
            "Add specialised stores only for a real gap: search, cache, analytics.",
            "Design indexes from the queries, and verify with the query plan.",
            "Plan operations: backup, restore, migrations, monitoring and who is on call.",
            "Load-test the realistic worst case and record the numbers.",
        ],
        "tradeoffs": [
            "SQLite vs PostgreSQL: SQLite is zero-ops and fast locally but allows one writer; Postgres handles concurrent writers and remote clients.",
            "Normalised vs JSON columns: normalised updates one copy and enforces constraints; JSON keeps a whole document in one row but duplicates data and cannot enforce structure.",
            "Relational vs document: relations and joins vs aggregate-shaped documents; most apps are both.",
            "One database vs polyglot: fewer stores mean fewer failure modes and backups; specialised stores mean better search or cache.",
            "Managed vs self-hosted: managed buys backups and failover at a cost; self-hosted needs an operator.",
            "Strong vs eventual consistency: correctness vs latency and availability under partition.",
        ],
        "architecture": [
            "app -> repository layer (SQLAlchemy sessions) -> engine -> database file or server",
            "background workers share the same database; SQLite in WAL mode gives concurrent readers and one writer with a busy timeout",
            "operations: schema migrations on start, backups, healthcheck, and a documented restore procedure",
        ],
        "worked_example": (
            "Looking up user777@example.com in 1000 rows: a full scan touches 778 rows "
            "before it finds the match, an index lookup touches one key. On this repo's "
            "shape - a single user, a local dashboard plus background workers - SQLite wins "
            "because writes are rare and zero-ops matters; a team dashboard with eight "
            "concurrent writers and remote clients points at PostgreSQL. Four concurrent "
            "SQLite writers with a 0.5 s busy timeout hit 'database is locked'; with 30 s "
            "they all commit. And a transfer that fails midway rolls back to the original "
            "balances, which is the whole reason to use a transactional store."
        ),
        "skeleton": """# Choose a database from the workload, then prove the smaller decisions.
import copy

ROWS = [{"id": i, "email": f"user{i}@example.com"} for i in range(1000)]
BY_EMAIL = {row["email"]: row for row in ROWS}
TARGET = "user777@example.com"


def scan(table, column, value):
    # TODO: count every row touched, return (row, touched)


def index_lookup(index, value):
    # TODO: return (row, 1)


# TODO: print scan vs index cost

def choose(needs):
    # TODO: Postgres for multiple writers or remote clients, else SQLite


# TODO: print the choice for a local agent and a team dashboard

# TODO: simulate WAL writer contention with different busy timeouts

ACCOUNTS = {"alice": 100, "bob": 50}


def transfer(conn, source, target, amount, fail=False):
    # TODO: debit, maybe raise, credit


# TODO: show commit and rollback results
""",
        "implementation": """# Choose a database from the workload, then prove the smaller decisions.
import copy

ROWS = [
    {"id": i, "email": f"user{i}@example.com", "city": ["pune", "chennai", "remote"][i % 3]}
    for i in range(1000)
]
BY_EMAIL = {row["email"]: row for row in ROWS}
TARGET = "user777@example.com"


def scan(table, column, value):
    touched = 0
    for row in table:
        touched += 1
        if row[column] == value:
            return row, touched
    return None, touched


def index_lookup(index, value):
    return index.get(value), 1


hit_scan, touched_scan = scan(ROWS, "email", TARGET)
hit_index, touched_index = index_lookup(BY_EMAIL, TARGET)
print("scan found:", hit_scan["id"], "rows touched:", touched_scan)
print("index found:", hit_index["id"], "lookups:", touched_index)
print("write cost: scan adds nothing, index pays one dict update per insert")


def choose(needs):
    if needs["writers"] > 1 or needs["remote"]:
        return "PostgreSQL"
    return "SQLite"


for name, needs in [
    ("local desktop agent", {"writers": 1, "remote": False}),
    ("team dashboard", {"writers": 8, "remote": True}),
]:
    print(f"{name:20} -> {choose(needs)}")

# SQLite in WAL mode: readers never block, but writers take turns.
def writers(concurrent, busy_timeout):
    waited = round((concurrent - 1) * 0.2, 1)
    return "all committed" if waited <= busy_timeout else "database is locked"


print("4 writers, 0.5s timeout:", writers(4, 0.5))
print("4 writers, 30s timeout:", writers(4, 30))

ACCOUNTS = {"alice": 100, "bob": 50}


def transfer(conn, source, target, amount, fail=False):
    conn[source] -= amount
    if fail:
        raise RuntimeError("check constraint failed")
    conn[target] += amount


for fail in (False, True):
    conn = copy.deepcopy(ACCOUNTS)
    try:
        transfer(conn, "alice", "bob", 30, fail)
        print("commit:", conn)
    except RuntimeError as exc:
        print("rollback:", exc, "->", ACCOUNTS)
""",
        "line_notes": [
            "The scan counts every row it inspects, including the one that matches; the index performs a single key lookup.",
            "An index is not free: every insert and update has to maintain it - the classic read/write trade-off.",
            "choose() encodes requirements, not brand preference: concurrent writers or remote clients push you from SQLite to Postgres.",
            "The WAL model is honest about SQLite's limit: many readers, one writer, and a busy timeout that decides whether you wait or fail.",
            "The rollback branch proves atomicity: the in-memory connection never partially applies a failed transfer.",
        ],
        "expected_output": """scan found: 777 rows touched: 778
index found: 777 lookups: 1
write cost: scan adds nothing, index pays one dict update per insert
local desktop agent  -> SQLite
team dashboard       -> PostgreSQL
4 writers, 0.5s timeout: database is locked
4 writers, 30s timeout: all committed
commit: {'alice': 70, 'bob': 80}
rollback: check constraint failed -> {'alice': 100, 'bob': 50}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The dashboard intermittently fails with 'database is locked'. This repo's "
            "app/db/base.py already encodes two fixes: SQLite runs in WAL mode with "
            "PRAGMA busy_timeout=30000, so a writer waits instead of failing immediately, "
            "and it uses NullPool because a fixed pool of 15 connections was eventually "
            "exhausted by the background workers (daily pipeline, search runs, dashboard "
            "requests) - every later request timed out. The remaining causes are long "
            "write transactions holding the single writer lock, or a second process "
            "writing the same file. Diagnose by logging transaction duration and checking "
            "for concurrent writers; fix by shortening writes, batching, or moving to "
            "PostgreSQL when concurrency genuinely exceeds one writer."
        ),
        "followups": [
            {
                "q": "When is SQLite the right choice?",
                "a": "Single-user or embedded apps, read-heavy workloads, local-first tools, tests and prototypes: zero operations, one file, full SQL and ACID. It stops being right when you need many concurrent writers, remote clients, or replication and failover.",
            },
            {
                "q": "When would you use a JSON column instead of a table?",
                "a": "For opaque, rarely queried payloads that belong to one row - a raw API response, flexible profile metadata - where you do not need constraints or joins on the fields. If you filter or aggregate on it often, promote those fields to real columns.",
            },
            {
                "q": "What does an index cost?",
                "a": "Extra storage and extra work on every insert, update and delete, plus maintenance during vacuum. It speeds the queries that use it and does nothing for the rest; unused indexes are pure cost.",
            },
            {
                "q": "Why does the repo use NullPool for SQLite?",
                "a": "SQLite connections are cheap and a pooled fixed-size set was exhausted by concurrent workers, causing timeouts. NullPool opens one connection per session, matching SQLite's actual concurrency model instead of pretending it is a network database.",
            },
            {
                "q": "How do you change the schema safely in production?",
                "a": "Versioned migrations applied in order: add columns and backfill in batches, keep old code working during the deploy (expand/contract), create indexes concurrently, and have a tested rollback plus a backup. This repo keeps a schema_migrations table and additive column migrations in app/db/base.py.",
            },
        ],
        "spoken_answer": (
            "I choose a database from the workload, not from hype. First the access "
            "patterns and queries, then volume and concurrency, then consistency and "
            "transactions, then who operates it. Most apps should start relational: for a "
            "single-user local agent SQLite is excellent - one file, ACID, zero ops - and "
            "this repo uses it with WAL and a 30-second busy timeout, and NullPool because "
            "pooled connections were exhausted. The moment you need many concurrent "
            "writers, remote clients or replication, PostgreSQL is the next step. I add "
            "specialised stores only for a real gap - search, cache, analytics - and I "
            "design indexes from actual queries, verifying with the query plan."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py builds the engine from settings.db_url and switches defaults when the URL starts with sqlite. Why is that abstraction useful?",
                "a": "The same SQLAlchemy models run on SQLite locally and PostgreSQL when DATABASE_URL points at a server. Only the engine options differ: SQLite gets check_same_thread=False, NullPool and PRAGMAs; Postgres gets a real pool. The application code stays dialect-neutral.",
            },
            {
                "q": "app/db/models.py stores fields such as education, skills and links as JSON columns. What does that buy and what does it give up?",
                "a": "It keeps flexible, document-shaped profile data in one row without a schema migration per field. It gives up per-field constraints, indexing and joins - so anything you filter on regularly should become a column, which is exactly what the additive COLUMN_MIGRATIONS in base.py do when a field becomes important.",
            },
            {
                "q": "app/db/base.py has both a schema_migrations table and COLUMN_MIGRATIONS that run ALTER TABLE. Why two mechanisms?",
                "a": "The migrations table records which named changes were applied; COLUMN_MIGRATIONS handles the concrete case of adding columns to databases created before the change, idempotently (it checks PRAGMA table_info first). Fresh databases get the columns from create_all and skip the ALTER.",
            },
            {
                "q": "app/config.py defaults the data directory to %LOCALAPPDATA%/job-agent instead of the repo. Why does that matter for a database-backed app?",
                "a": "It keeps the SQLite file, documents and logs out of Git and out of OneDrive sync: no accidental commits of personal data, and no file-locking surprises from a sync client. The .env.example documents DATABASE_URL for a custom path or Postgres.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change TARGET to the last user and "
            "predict the scan cost. Then flip writers to 2 for the desktop scenario and see "
            "which database choose() returns - and whether that is really necessary."
        ),
        "common_errors": [
            "Choosing a database before writing down the queries.",
            "Assuming SQLite handles many concurrent writers well.",
            "Adding indexes for every column and slowing writes down.",
            "Using a JSON column for fields you then filter on in every request.",
        ],
        "modifications": [
            "Add a range query (users between two ids) and show why the email index does not help it.",
            "Make choose() return a reason string alongside the database name.",
            "Model a retry with a longer busy timeout and show when 'locked' becomes 'committed'.",
        ],
        "challenge": (
            "Take the repo's own tables from app/db/models.py, list the top five queries the "
            "dashboard must run, and propose the indexes. Then argue when you would migrate "
            "from SQLite to PostgreSQL and what the migration plan would be."
        ),
        "interview": [
            {"q": "How do you choose between SQLite, PostgreSQL and MongoDB?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When does an index hurt?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "How do you scale writes on a relational database?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "test-security": {
        "depth": "full",
        "intro": (
            "Security testing is ordinary testing aimed at the failure modes an attacker "
            "cares about: who is allowed in, what happens with hostile input, whether a "
            "secret can leak, whether a sandbox can be escaped. This blueprint turns the "
            "repo's real security tests into a model you can run, and shows why a test "
            "that only checks the happy path proves almost nothing."
        ),
        "what": (
            "Security testing asserts properties of trust boundaries: authentication "
            "(who are you), authorisation (may you do this to this object), input handling "
            "(injection, traversal, deserialisation), secret handling (storage, logs, "
            "transport), isolation (sandbox, least privilege) and dependency integrity. It "
            "combines example-based negative tests, property and fuzz testing, static "
            "analysis and dependency audits."
        ),
        "why": (
            "Functional tests ask 'does it work?'; security tests ask 'does it fail safely "
            "when someone tries to make it fail?'. The dangerous bugs - a missing token "
            "check, an IDOR, an unescaped query, a secret in a log - pass every happy-path "
            "test. Writing the attack as a test turns a one-time audit into a regression "
            "guard."
        ),
        "where": [
            "Unit tests for policy functions (can this domain submit?)",
            "API tests with hostile clients, wrong tokens and malformed payloads",
            "Sandbox tests for code execution (imports, file access, SQL writes)",
            "Dependency audits and secret scanning in CI",
        ],
        "how": [
            "Threat-model first: assets (tokens, personal data, ability to submit), actors and entry points.",
            "Test the deny path before the allow path: default must be 403/400, not 200.",
            "Test authorisation per object, not just per route (user A cannot read B's record).",
            "Throw malformed and malicious input at every parser: quotes, paths, huge values, unicode.",
            "Assert side effects, not only status codes: no file created, no row written, no secret logged.",
            "Test that secrets never appear in responses, logs or error messages.",
            "Test sandbox restrictions explicitly: dangerous imports, file reads, multi-statement SQL.",
            "Fuzz the parsers and property-test the invariants.",
            "Run dependency audit and secret scanning in CI, and fail the build on findings.",
            "Keep payloads in named fixtures so a failure says which attack got through.",
        ],
        "tradeoffs": [
            "Risk-based vs exhaustive: you cannot test everything; cover the assets that matter first.",
            "Real services vs fakes: real ones find real bugs but are slow and flaky; fakes are fast but can lie.",
            "Blocking vs warning: a blocking audit stops bad merges and also stops work on a bad day.",
            "Fuzzing time vs coverage: a minute per PR finds shallow bugs, a corpus and hours find deeper ones.",
            "Timing tests are inherently flaky - assert constant-time comparison structurally, not by measuring.",
            "Security UX vs strictness: overly strict rules push people to disable the check.",
        ],
        "architecture": [
            "layers: unit policy tests -> API integration tests with TestClient and hostile clients -> sandbox/execution tests -> dependency and secret scans in CI",
            "each layer answers a different question; none replaces another",
            "a finding becomes a named regression test plus a fix, never a skipped test",
        ],
        "worked_example": (
            "The remote-access gate in this repo has four cases: remote off -> 403, remote "
            "on without a configured token -> 403, wrong token -> 403, correct token -> "
            "200. All four pass in the model. The path-traversal check normalises "
            "'docs/../../.env' and '/etc/passwd' and returns None because both escape "
            "/srv/job-agent - while 'report.md' resolves inside it. A SQL payload "
            "x' OR '1'='1 is interpolated by the unsafe query and carried as a parameter by "
            "the safe one. Finally the log check finds the raw token and stops finding it "
            "after redaction."
        ),
        "skeleton": """# Security tests assert the failure mode, not the happy path.
import hmac
import posixpath

TOKEN = "s3cret-token"


def remote_allowed(allow_remote, configured, provided):
    # TODO: remote off -> False; no configured token -> False;
    # otherwise compare in constant time


CASES = [
    ("remote off", False, TOKEN, TOKEN, 403),
    ("remote on, no token set", True, "", TOKEN, 403),
    ("wrong token", True, TOKEN, "wrong", 403),
    ("right token", True, TOKEN, TOKEN, 200),
]
# TODO: run every case and print PASS/FAIL


def safe_join(root, name):
    # TODO: normalise and return None when the path escapes root


# TODO: try report.md, ../.env, docs/../../.env, /etc/passwd

# TODO: compare string-interpolated SQL with parameterised SQL

LOG = "auth ok token=s3cret-token user=alice"
# TODO: show that the raw log leaks the token and the redacted one does not
""",
        "implementation": """# Security tests assert the failure mode, not the happy path.
import hmac
import posixpath

TOKEN = "s3cret-token"


def remote_allowed(allow_remote, configured, provided):
    if not allow_remote or not configured:
        return False
    return hmac.compare_digest(configured, provided or "")


CASES = [
    ("remote off", False, TOKEN, TOKEN, 403),
    ("remote on, no token set", True, "", TOKEN, 403),
    ("wrong token", True, TOKEN, "wrong", 403),
    ("right token", True, TOKEN, TOKEN, 200),
]
for name, allow, configured, provided, want in CASES:
    got = 200 if remote_allowed(allow, configured, provided) else 403
    print(f"{name:24} want={want} got={got} {'PASS' if got == want else 'FAIL'}")


def safe_join(root, name):
    full = posixpath.normpath(posixpath.join(root, name))
    return full if full == root or full.startswith(root + "/") else None


for name in ("report.md", "../.env", "docs/../../.env", "/etc/passwd"):
    print(f"{name:18} -> {safe_join('/srv/job-agent', name)}")


def query_unsafe(title):
    return f"SELECT * FROM jobs WHERE title = '{title}'"


def query_safe(title):
    return "SELECT * FROM jobs WHERE title = ?", (title,)


payload = "x' OR '1'='1"
print("unsafe:", query_unsafe(payload))
print("safe:  ", query_safe(payload))

LOG = "auth ok token=s3cret-token user=alice"


def leaks(line, secret):
    return secret in line


print("raw log leaks:", leaks(LOG, TOKEN))
print("redacted leaks:", leaks(LOG.replace(TOKEN, "***"), TOKEN))
""",
        "line_notes": [
            "remote_allowed is deny-by-default: both guards return False before any comparison.",
            "hmac.compare_digest compares in constant time, so a wrong token does not leak its prefix through timing.",
            "The case table states the expected status for each scenario - a test is an expectation, not just an observation.",
            "safe_join normalises first and then checks the prefix, which is what catches ../ and absolute paths.",
            "The SQL pair shows the same payload harmless as data and dangerous as code - that is the definition of injection.",
        ],
        "expected_output": """remote off               want=403 got=403 PASS
remote on, no token set  want=403 got=403 PASS
wrong token              want=403 got=403 PASS
right token              want=200 got=200 PASS
report.md          -> /srv/job-agent/report.md
../.env            -> None
docs/../../.env    -> None
/etc/passwd        -> None
unsafe: SELECT * FROM jobs WHERE title = 'x' OR '1'='1'
safe:   ('SELECT * FROM jobs WHERE title = ?', ("x' OR '1'='1",))
raw log leaks: True
redacted leaks: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A test named test_remote_access passes because it asserts status_code == 200 "
            "for a valid token - and never checks the wrong one. The feature is broken: a "
            "wrong token also returns 200, and the suite is green. Why: the test encoded "
            "the happy path as the whole contract. tests/test_app_shell.py does it right: "
            "it asserts 403 with remote access off, 403 without a configured token, 403 for "
            "a wrong token, and only then 200 with a cookie. The same discipline appears in "
            "tests/test_coach_coding.py - dangerous imports, file access and SQL writes are "
            "asserted to be blocked - and in tests/test_integrations.py, where the OAuth "
            "token must live outside the repo and be deletable."
        ),
        "followups": [
            {
                "q": "How do you test authorisation, not just authentication?",
                "a": "Create two users and two objects, then assert that user A gets 403/404 for B's object on every verb, and that an admin can do what the policy says. Route-level auth tests miss object-level IDOR bugs, so the test must name the object.",
            },
            {
                "q": "When do you fuzz instead of writing example tests?",
                "a": "When the input space is large and the property is simple - a parser never crashes, a decoder round-trips, a sanitiser output never escapes its directory. Examples document known attacks; fuzzing finds the ones you did not think of.",
            },
            {
                "q": "How do you test that secrets do not leak?",
                "a": "Give the code a known fake secret, exercise success and error paths, and assert it appears in no response body, log record or raised exception. Also scan the repo history in CI - a test cannot see what was committed last year.",
            },
            {
                "q": "What makes a sandbox test meaningful?",
                "a": "It must attempt the escape, not just run benign code: import a dangerous module, read a file, write SQL, start a process, and assert the attempt is blocked with a clear reason. A sandbox test that only runs print(1) tests nothing.",
            },
            {
                "q": "How do you keep security tests from becoming flaky?",
                "a": "Avoid timing assertions - test constant-time comparison by structure or code review, not by measuring nanoseconds. Use fixed clocks, fakes instead of live services, and deterministic payloads; quarantine any test that depends on the network.",
            },
        ],
        "spoken_answer": (
            "Security testing starts from a threat model, not from a checklist. I list the "
            "assets - tokens, personal data, the ability to submit applications - the actors "
            "and the entry points, and write the attack as a test: remote access off must "
            "be 403, a wrong token must be 403, a path like ../.env must not resolve outside "
            "the root, a SQL payload must stay data, and a token must never reach a log. I "
            "assert side effects, not just status codes, and I include sandbox escape "
            "attempts and dependency audits. This repo does exactly that: test_app_shell.py "
            "tests the remote gate in both directions, test_coach_coding.py tests blocked "
            "imports and file access, test_integrations.py tests token storage. Every finding "
            "becomes a named regression test."
        ),
        "project_drill": [
            {
                "q": "tests/test_app_shell.py simulates a remote client with TestClient(app, client=('192.168.1.50', 5000)). Why not just call the route?",
                "a": "The guard depends on the client address, not on the path. Faking the client tuple exercises the real middleware decision - remote vs localhost - so the test proves the deny-by-default behaviour instead of bypassing it.",
            },
            {
                "q": "tests/test_coach_coding.py asserts that os.system, socket imports, open('secret.txt') and DELETE FROM orders are blocked. What is the security boundary being tested?",
                "a": "The coding sandbox: submitted learner code is untrusted and must not touch the network, the filesystem or write to the database. The tests attempt each escape and assert a blocked result with feedback - a meaningful sandbox test tries the attack.",
            },
            {
                "q": "app/apply/policy.py requires a domain policy, live submission enabled, an authorised domain, a score threshold, a verified listing, an eligible candidate and truthful answers before an application can be submitted. How would you test it?",
                "a": "As a decision table: start from a configuration where everything passes, then flip one condition at a time and assert can_submit is False with the expected reason. The default (manual-only) case and the localhost test-harness exception deserve their own tests.",
            },
            {
                "q": ".env.example says remote access is off by default and a token is mandatory if enabled. Why is that a better default than a password-only UI?",
                "a": "The dashboard can read documents and approve applications, so exposure must be opt-in and authenticated. Defaulting to localhost-only means a misconfiguration does not silently publish personal data; enabling remote access requires a deliberate token, on a trusted network.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then remove the `not configured` guard and "
            "predict which case fails. Then change safe_join to check startswith(root) "
            "without the trailing slash and find an input that escapes."
        ),
        "common_errors": [
            "Testing only the happy path and calling the route 'secured'.",
            "Asserting a status code without checking that no side effect happened.",
            "Using a real secret in a test fixture and committing it.",
            "Timing assertions that flake instead of structural constant-time checks.",
        ],
        "modifications": [
            "Add an IDOR case: user A requests user B's record and must get 403.",
            "Replace the log check with a scan over a list of log lines and report the first leak.",
            "Add a fuzz loop over random path segments asserting safe_join never escapes the root.",
        ],
        "challenge": (
            "Write a threat model for the remote dashboard feature in this repo (assets, "
            "actors, entry points, mitigations) and turn each mitigation into one named "
            "automated test. Which threats cannot be tested automatically, and why?"
        ),
        "interview": [
            {"q": "How do you test authentication and authorisation?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between SAST, DAST and fuzzing?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you test a code-execution sandbox?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "mlops-mlflow": {
        "depth": "full",
        "intro": (
            "MLflow is an experiment tracker: every run records its parameters, metrics, "
            "artifacts and metadata, so you can compare runs and reproduce the one that "
            "won. This blueprint covers what belongs in a run, how the tracking server and "
            "model registry fit together, and how this repo's answer-set evaluation would "
            "look instrumented - including the trap of comparing runs that changed two "
            "things at once."
        ),
        "what": (
            "MLflow has four pieces: Tracking (experiments, runs, params, metrics, "
            "artifacts), Projects (packaging runnable code), Models (a standard model "
            "format) and the Model Registry (named models, versions and aliases). A run is "
            "one execution with a unique id; everything you log is attached to it and "
            "visible in the UI or through the API."
        ),
        "why": (
            "Without tracking, an evaluation becomes a number in a terminal: nobody knows "
            "which prompt, model, temperature or dataset produced it, and comparing two "
            "weeks apart is guesswork. With tracking, 'the judge scored 0.74' becomes a run "
            "you can filter, diff, reproduce and promote - and a regression is visible "
            "before it ships."
        ),
        "where": [
            "Prompt and judge evaluation (the answer set in this repo)",
            "RAG index experiments: chunk size, k, embedding model",
            "Fine-tuning runs: data version, hyperparameters, checkpoints",
            "Model promotion: from experiment to a served endpoint",
        ],
        "how": [
            "Create one experiment per question (for example answer-eval) and name runs meaningfully.",
            "Log params - what you set: model, judge provider, k, prompt version, temperature.",
            "Log metrics - what you measured: mean score, pass rate, per-category scores, latency, cost.",
            "Log artifacts - predictions, per-answer JSON, config files, error samples - not only aggregates.",
            "Tag the git commit, dataset hash and environment so the run is reproducible.",
            "Use nested runs for a sweep: a parent for the sweep, one child per configuration.",
            "Change one variable per run, or you cannot attribute the difference.",
            "Compare runs in the UI by metric, then promote the model via the registry alias.",
            "Never log secrets or personal data; log the model name, not the API key.",
        ],
        "tradeoffs": [
            "Autolog vs manual: autolog captures everything and drowns you; manual logging is deliberate but easy to forget.",
            "Local file store vs tracking server: a server enables sharing and a registry but adds a service to operate.",
            "Log everything vs signal: artifacts are cheap until they are terabytes; metrics are cheap until they are high-cardinality.",
            "Registry aliases vs stages: aliases (champion) are flexible; stages are coarse and deprecated in newer MLflow.",
            "Custom dashboard vs MLflow UI: the UI is free, a dashboard is tailored but another system.",
            "Experiment tracking vs plain CSV: CSV is zero-dependency, MLflow gives lineage, artifacts and a registry.",
        ],
        "architecture": [
            "client: training or evaluation script -> mlflow.log_param/metric/artifact calls",
            "server: tracking server -> backend store (SQL database: runs, params, metrics) + artifact store (local dir, S3, GCS)",
            "consumers: UI for comparison, registry aliases for serving, CI job that promotes only when the metric improves",
        ],
        "worked_example": (
            "Three answer-set runs: r1 (rubric judge, qwen2.5:3b, k=3) scores 0.61; r2 "
            "(same, but gpt-4o-mini) scores 0.74; r3 (gpt-4o-mini and k=5) scores 0.79. The "
            "param diff between r1 and r2 is exactly one key - model - so the gain is "
            "attributable. Between r2 and r3 it is also one key - k - so that gain is "
            "attributable too. But if r3 had changed model and k together, the 0.79 could "
            "not be attributed to either. Promotion is a rule: promote a candidate only if "
            "it beats the champion by a margin (0.02 here) - and the artifact hash shows "
            "that r1 and r2 logged identical evaluation data, which is what makes the "
            "comparison fair."
        ),
        "skeleton": """# A tiny experiment tracker: params, metrics, artifacts, comparison.
import hashlib

RUNS = []


def log_run(experiment, params, metrics, artifact):
    # TODO: build a run id, store copies of params/metrics and an artifact hash


base = {"judge": "rubric", "model": "qwen2.5:3b", "k": 3}
# TODO: log three runs changing one thing at a time, then one that changes two


def changed(before, after):
    # TODO: return only the params whose values differ


# TODO: print run ids and means, the best run, and the param diffs
# TODO: promote only when the mean improves by a margin
# TODO: compare artifact hashes
""",
        "implementation": """# A tiny experiment tracker: params, metrics, artifacts, comparison.
import hashlib

RUNS = []


def log_run(experiment, params, metrics, artifact):
    run_id = hashlib.sha1(f"{experiment}:{len(RUNS)}".encode()).hexdigest()[:8]
    RUNS.append(
        {
            "id": run_id,
            "experiment": experiment,
            "params": dict(params),
            "metrics": dict(metrics),
            "artifact": hashlib.sha256(artifact.encode()).hexdigest()[:10],
        }
    )
    return RUNS[-1]


base = {"judge": "rubric", "model": "qwen2.5:3b", "k": 3}
r1 = log_run("answer-eval", base, {"mean": 0.61, "pass_rate": 0.50}, '{"n": 12}')
r2 = log_run("answer-eval", {**base, "model": "gpt-4o-mini"}, {"mean": 0.74, "pass_rate": 0.75}, '{"n": 12}')
r3 = log_run("answer-eval", {**base, "model": "gpt-4o-mini", "k": 5}, {"mean": 0.79, "pass_rate": 0.83}, '{"n": 12}')

print("runs:", [(run["id"], run["metrics"]["mean"]) for run in RUNS])
print("best:", max(RUNS, key=lambda run: run["metrics"]["mean"])["id"])


def changed(before, after):
    keys = set(before["params"]) | set(after["params"])
    return {
        key: (before["params"].get(key), after["params"].get(key))
        for key in sorted(keys)
        if before["params"].get(key) != after["params"].get(key)
    }


print("r1 -> r2 changed:", changed(r1, r2))
print("r2 -> r3 changed:", changed(r2, r3))
print("r2 gain is attributable:", len(changed(r1, r2)) == 1)
print("r3 gain is attributable:", len(changed(r2, r3)) == 1)


def promote(candidate, champion, min_gain=0.02):
    return candidate["metrics"]["mean"] >= champion["metrics"]["mean"] + min_gain


print("promote r2 over r1:", promote(r2, r1))
print("promote r3 over r2:", promote(r3, r2))
print("artifacts equal:", r1["artifact"] == r2["artifact"], r2["artifact"])
""",
        "line_notes": [
            "log_run copies params and metrics, so a later mutation of the caller's dict cannot rewrite history.",
            "The artifact is hashed, not stored: the hash proves two runs evaluated the same data without duplicating it.",
            "changed() sorts keys so the diff is stable and readable in a terminal or a CI log.",
            "Attribution is a one-line check: a gain is attributable only when exactly one param differs.",
            "promote() encodes a policy (margin, not just improvement) instead of a human decision made in a hurry.",
        ],
        "expected_output": """runs: [('e1e77b75', 0.61), ('190c53ee', 0.74), ('7b6cf7c4', 0.79)]
best: 7b6cf7c4
r1 -> r2 changed: {'model': ('qwen2.5:3b', 'gpt-4o-mini')}
r2 -> r3 changed: {'k': (3, 5)}
r2 gain is attributable: True
r3 gain is attributable: True
promote r2 over r1: True
promote r3 over r2: True
artifacts equal: True adff6dac41""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A teammate reports that the new model is better: 0.79 versus 0.74. You open the "
            "runs and find the second one changed both model and k (3 -> 5). The metric "
            "improved, but the comparison is confounded - maybe k did all the work. MLflow "
            "shows the params side by side, but only if people log them and look. The "
            "discipline is one variable per run, or a sweep with nested runs. In this repo "
            "scripts/run_answer_set.py prints per-answer scores and a category summary but "
            "keeps no history and records no judge model in a durable place - app/coach/"
            "judge.py reads COACH_JUDGE_MODEL from the environment - so two runs a week "
            "apart are not comparable unless you save that environment yourself."
        ),
        "followups": [
            {
                "q": "What is the difference between a param, a metric and an artifact?",
                "a": "A param is an input you chose (model, k, learning rate) and is recorded once per run; a metric is a measured number (score, latency, loss) logged as a step-indexed series; an artifact is a file (predictions, model weights, config, plot). Params explain, metrics compare, artifacts reproduce and debug.",
            },
            {
                "q": "What would you log for an LLM evaluation run?",
                "a": "Params: judge provider and model, prompt version, temperature, k, dataset version. Metrics: mean score, pass rate, per-category scores, cost and latency. Artifacts: per-answer JSON with question, answer, score, judge rationale, and the config file. Tags: git sha and dataset hash. Never the API key.",
            },
            {
                "q": "How does MLflow help reproducibility?",
                "a": "It ties params, metrics, artifacts and code metadata to one run id, so you can find the exact configuration behind a number and re-run it. It does not capture your code or data automatically - you log the git sha and dataset hash yourself, which is why the discipline matters.",
            },
            {
                "q": "What is the model registry for?",
                "a": "It gives a model a name, immutable versions and aliases (champion, challenger) so serving systems resolve an alias instead of a path. Promotion becomes an auditable action - version 7 became champion after its run beat the margin - instead of copying files around.",
            },
            {
                "q": "When is a tracking server overkill?",
                "a": "For a solo project on one machine, a local file store (mlruns/) and the UI are enough. You add a server when several people or CI need to share runs and artifacts, and you need a registry or remote artifact storage - then you also own its backup and upgrades.",
            },
        ],
        "spoken_answer": (
            "MLflow is how I make an evaluation a fact instead of a memory. Each run logs "
            "params - model, judge, k, prompt version - metrics such as mean score and pass "
            "rate, and artifacts like per-answer predictions and the config, plus tags for "
            "the git commit and dataset hash. That makes two runs comparable and "
            "reproducible: I can diff params, see that r2 changed only the model, and trust "
            "that the gain is attributable - if it had changed model and k together, I "
            "would not. I use nested runs for a sweep, the registry with aliases for "
            "promotion, and a rule like 'promote only if the mean improves by 0.02'. In "
            "this repo the answer-set script already prints real scores; instrumenting it "
            "with MLflow would put the judge model and per-answer results into history "
            "instead of a terminal scrollback."
        ),
        "project_drill": [
            {
                "q": "scripts/run_answer_set.py prints judge, model and per-answer scores but stores nothing. Sketch the MLflow instrumentation.",
                "a": "At start: mlflow.set_experiment('answer-eval'); with mlflow.start_run(): log params from judge_config() (provider, model, base_url presence - never the key), log the count of answers. Per answer: log a metric or append to an artifact JSON. At the end: log mean score per category, the pass condition, and the artifact file. Tag the git sha.",
            },
            {
                "q": "app/coach/evaluation.py recomputes the final score from five weighted dimensions even when an LLM refines feedback. How does that affect what you track?",
                "a": "Track the rubric score and the LLM's contribution separately (for example rubric-only versus refined), because they answer different questions. If you log only the final number you cannot tell whether a model change improved the judge or just its wording.",
            },
            {
                "q": "app/coach/judge.py configures the judge from environment variables (COACH_JUDGE_PROVIDER, MODEL, BASE_URL, API_KEY, TIMEOUT). What belongs in MLflow params and what must never be?",
                "a": "Log provider, model and timeout as params; log whether a custom endpoint was used as a boolean or hostname. Never log the API key or the full base URL if it embeds credentials. The environment is part of the experiment, but only the non-secret part.",
            },
            {
                "q": "requirements.txt has no mlflow. What does adding it imply?",
                "a": "A deliberate dependency: pin it, check its transitive tree, and decide whether you need the full package (with the UI) or mlflow-skinny for a client. It also implies a place to store mlruns/ - outside the repo, like the database, or a tracking server - so run artifacts do not end up committed.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then log a fourth run that changes model "
            "and k together and check the attributable flags. Then lower min_gain to 0.0 "
            "and explain why 'any improvement' is a risky promotion rule."
        ),
        "common_errors": [
            "Comparing runs that changed several parameters at once.",
            "Logging only the aggregate metric and not the per-item artifact.",
            "Logging the API key or user data as a parameter.",
            "Keeping mlruns/ inside the Git repository.",
        ],
        "modifications": [
            "Add a 'tags' field for git sha and dataset hash, and print it with each run.",
            "Group a three-configuration sweep under one parent run.",
            "Add a promotion rule that also requires a minimum number of evaluated answers.",
        ],
        "challenge": (
            "Design the tracking schema for this repo's judge calibration: experiments, "
            "params, metrics, artifacts and the promotion rule. Then argue whether the "
            "answer set itself should be versioned with DVC, Git or MLflow artifacts."
        ),
        "interview": [
            {"q": "What do you track for a machine-learning experiment and why?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you decide which model version to promote?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you keep LLM evaluation runs reproducible?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
