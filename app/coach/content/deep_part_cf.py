"""Deep-topic blueprints, batch CF: cloud/DevOps, system design and MLOps.

Six full-depth entries. Each follows the hand-written format: the mechanism,
real trade-offs, a runnable example with its exact output, a debugging case,
five answered follow-ups, a spoken answer and a project drill grounded in
this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ops-aws": {
        "depth": "full",
        "intro": (
            "In one sentence: AWS is a set of managed building blocks glued together by identity - "
            "and the IAM policy, not the service, decides who can touch what. This lesson maps "
            "services to use cases, walks the allow/deny evaluation a request actually goes "
            "through, runs a tiny policy evaluator, and drills what this repo would need to leave "
            "a laptop."
        ),
        "what": (
            "AWS offers on-demand compute (EC2), object storage (S3), functions (Lambda), managed "
            "databases (RDS), networking (VPC) and identity (IAM), among many other services. You "
            "pay per service and per usage. IAM decides which principal may call which action on "
            "which resource, optionally under conditions. The shared-responsibility model splits "
            "security: AWS secures the infrastructure, you secure configuration, identity, data "
            "and code."
        ),
        "why": (
            "Because 'put it on AWS' is not a design. Choosing S3 for documents and RDS for the "
            "database, or Lambda for a scheduled job and EC2 for stateful browser automation, "
            "changes cost, failure modes and security. IAM is the security core: a leaked key or "
            "an over-broad role turns every other control into decoration. Knowing the evaluation "
            "order - explicit deny wins, unmatched is denied - prevents both 'why is my policy not "
            "working' and the worse 'why is everything allowed'."
        ),
        "where": [
            "Hosting a FastAPI dashboard on EC2 or ECS behind a load balancer",
            "Generated PDFs and screenshots in S3 instead of a local folder",
            "A nightly report or notification as a scheduled Lambda",
            "PostgreSQL on RDS for multi-machine use instead of SQLite",
            "Secrets in Secrets Manager or SSM instead of a .env file",
            "Separate IAM roles for the app, CI and a human administrator",
        ],
        "how": [
            "Start from the workload: a long-running server, a short job, or stateful browser automation? That decides EC2/ECS versus Lambda.",
            "Put persistent data in managed storage: S3 for objects, RDS for relational state, never on an instance's local disk.",
            "Design the network: VPC, private subnets for the app and database, a public load balancer only where needed, least-privilege security groups.",
            "Give every workload an IAM role instead of a long-lived access key, and scope actions and resources.",
            "Read a policy like a query: principal, action, resource, condition. Explicit deny beats allow; anything unmatched is denied.",
            "Store secrets in Secrets Manager or SSM and reference them at runtime.",
            "Enable CloudTrail, CloudWatch logs and billing alarms from day one.",
            "Tag resources so cost can be attributed per feature instead of per account.",
        ],
        "tradeoffs": [
            "Managed vs self-hosted: RDS removes backups and patching but costs more and hides some knobs; SQLite on EBS is cheap but single-node.",
            "Serverless vs servers: Lambda scales to zero and bills per invocation, but has time and memory limits and cold starts; EC2 bills while idle but allows long, stateful work such as a browser.",
            "S3 vs a filesystem: S3 is durable, cheap and effectively unlimited, but it is whole-object storage, not a filesystem with locks and random writes.",
            "Region choice: latency, data residency and price differ, and cross-region data transfer is charged.",
            "Broad IAM vs velocity: wildcard policies are quick now and a breach later; scoped roles slow the first deploy.",
            "Spot vs on-demand: spot is cheap but interruptible - fine for batch, wrong for a dashboard with in-flight approvals.",
        ],
        "architecture": [
            "client -> Route 53 -> load balancer (public subnets) -> app on EC2/ECS (private subnets)",
            "app -> RDS (private) + S3 (documents, screenshots) + Secrets Manager",
            "IAM role -> instance or task credentials -> STS temporary session",
            "CloudTrail records API calls; CloudWatch collects logs and metrics; billing alarms watch spend",
            "VPC: internet gateway for public subnets, NAT for private egress, security groups as stateful firewalls",
        ],
        "worked_example": (
            "The demo has three statements. The first allows s3:GetObject and s3:PutObject on "
            "job-agent-docs/*. The second denies s3:PutObject on job-agent-docs/private/*. Reading "
            "report.pdf is allowed; writing it is allowed; writing private/key.txt matches both "
            "statements and the explicit deny wins; deleting report.pdf matches nothing and is "
            "implicitly denied; ec2:DescribeInstances is allowed on '*'. The last line shows that "
            "arn:aws:s3:::job-agent-docs/* does not match the bucket ARN itself - bucket-level "
            "actions need their own resource entry."
        ),
        "skeleton": """POLICIES = [
    {"effect": "Allow", "actions": ["s3:GetObject"], "resources": ["arn:aws:s3:::docs/*"]},
    {"effect": "Deny", "actions": ["s3:PutObject"], "resources": ["arn:aws:s3:::docs/private/*"]},
]

def evaluate(action, resource):
    # TODO: explicit deny wins, then any allow, else deny
    ...

# TODO: test read, write, private write, delete and an unrelated action
""",
        "implementation": """import fnmatch

POLICIES = [
    {
        "name": "allow-docs-read-write",
        "effect": "Allow",
        "actions": ["s3:GetObject", "s3:PutObject"],
        "resources": ["arn:aws:s3:::job-agent-docs/*"],
    },
    {
        "name": "protect-private",
        "effect": "Deny",
        "actions": ["s3:PutObject"],
        "resources": ["arn:aws:s3:::job-agent-docs/private/*"],
    },
    {
        "name": "allow-describe",
        "effect": "Allow",
        "actions": ["ec2:DescribeInstances"],
        "resources": ["*"],
    },
]


def matches(pattern, value):
    return fnmatch.fnmatchcase(value, pattern)


def evaluate(action, resource, policies=POLICIES):
    allowed = False
    for statement in policies:
        if not any(matches(p, action) for p in statement["actions"]):
            continue
        if not any(matches(r, resource) for r in statement["resources"]):
            continue
        if statement["effect"] == "Deny":
            return "DENY", statement["name"]
        allowed = True
    return ("ALLOW" if allowed else "DENY"), ("allow" if allowed else "implicit")


CASES = [
    ("s3:GetObject", "arn:aws:s3:::job-agent-docs/report.pdf"),
    ("s3:PutObject", "arn:aws:s3:::job-agent-docs/report.pdf"),
    ("s3:PutObject", "arn:aws:s3:::job-agent-docs/private/key.txt"),
    ("s3:DeleteObject", "arn:aws:s3:::job-agent-docs/report.pdf"),
    ("ec2:DescribeInstances", "arn:aws:ec2:ap-south-1:123456789012:instance/i-0abc"),
]

for action, resource in CASES:
    decision, reason = evaluate(action, resource)
    short = resource.split(":::")[-1]
    print(f"{action:22} {short:34} {decision:5} {reason}")

print("bucket object matches bucket/*:", matches("arn:aws:s3:::job-agent-docs/*", "arn:aws:s3:::job-agent-docs"))""",
        "line_notes": [
            "fnmatch is not IAM's matcher, but it shows the shape: wildcards apply to actions and resources.",
            "The loop keeps scanning after an Allow because a later Deny must still win; it returns immediately on Deny.",
            "Default deny is the final return: no matching Allow means denied even when no Deny exists.",
            "The private prefix is protected by an explicit Deny, not by the absence of an Allow - a broader Allow cannot override it.",
            "The last line shows ARN granularity: bucket/* covers objects, not the bucket resource itself.",
        ],
        "expected_output": """s3:GetObject           job-agent-docs/report.pdf          ALLOW allow
s3:PutObject           job-agent-docs/report.pdf          ALLOW allow
s3:PutObject           job-agent-docs/private/key.txt     DENY  protect-private
s3:DeleteObject        job-agent-docs/report.pdf          DENY  implicit
ec2:DescribeInstances  arn:aws:ec2:ap-south-1:123456789012:instance/i-0abc ALLOW allow
bucket object matches bucket/*: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A deployed task gets AccessDenied writing to S3 although the policy grants "
            "s3:PutObject. Read the error's action and resource ARN first, not the service name. "
            "Common causes, in order of likelihood: the role attached to the task is not the role "
            "you edited; the resource ARN is wrong (missing /*, wrong bucket, wrong account); an "
            "explicit Deny in a permissions boundary or service control policy overrides the "
            "Allow; the code calls a different API than you think (large uploads use "
            "CreateMultipartUpload and UploadPart); or a VPC endpoint policy denies the request. "
            "Diagnose with CloudTrail - it shows the principal, action, resource and error for the "
            "actual call - then reproduce with the same role. Never fix it by adding '*': that "
            "hides the cause and widens the blast radius."
        ),
        "followups": [
            {
                "q": "S3 is object storage - why not put the SQLite database there?",
                "a": "S3 stores whole objects and supports GET/PUT of a complete key; SQLite needs byte-range random writes and file locking on a real filesystem. Hosting the DB file on S3 (or a synced OneDrive folder) invites corruption. SQLite belongs on local disk or EBS, and multi-machine use switches to PostgreSQL through DATABASE_URL. S3 is right for generated PDFs, screenshots and exports.",
            },
            {
                "q": "When is Lambda the wrong choice for this app's daily pipeline?",
                "a": "The pipeline discovers, scores, verifies and prepares applications, can take minutes and needs Chromium plus persistent browser profiles. Lambda has execution-time and memory limits, cold starts, and no durable local disk. A container on ECS or EC2 - or a scheduled Windows task - fits better. Lambda is fine for the nightly report, a notification, or a small enrichment job.",
            },
            {
                "q": "How do you give the app S3 access without a secret?",
                "a": "Attach an IAM role to the instance or task. The SDK obtains short-lived credentials from the instance metadata service or STS, rotates them automatically, and CloudTrail attributes calls to the role session. No key goes into .env, and revoking access means editing the role, not hunting for copies of a secret.",
            },
            {
                "q": "Where is the shared-responsibility line for this dashboard?",
                "a": "AWS secures the data centres, hardware and network fabric. You secure IAM, OS and runtime patching, the app's access guard, secrets, the data in S3 and RDS, and whether the dashboard is reachable. AWS being compliant does not make your app compliant: a public bucket full of resumes is your breach, not AWS's.",
            },
            {
                "q": "Why are billing alarms part of architecture, not accounting?",
                "a": "Pay-per-use means a retry storm, a forgotten instance, a NAT gateway or cross-region transfer spends real money quietly. A budget alarm turns cost into an observed signal, and tags attribute it to a feature. The same telemetry that finds a slow endpoint finds a runaway loop.",
            },
        ],
        "spoken_answer": (
            "AWS is a set of managed services - compute, storage, databases, networking, "
            "identity - billed by usage, and the shared-responsibility model means I own the "
            "configuration, identity, data and code. For this job agent I would map the FastAPI "
            "dashboard to a small container service, the SQLite file to RDS PostgreSQL because "
            "DATABASE_URL is already supported, the generated documents and screenshots to S3, "
            "secrets to Secrets Manager, and everything behind private subnets with one narrow "
            "load balancer. IAM is the part I would get right first: a role per workload, no "
            "long-lived keys, actions and resources scoped. I read a policy as: explicit deny "
            "wins, then any allow, otherwise deny - and I prove it with CloudTrail, not by adding "
            "a wildcard. Cost and security are both observability problems: tags, budgets, "
            "CloudTrail and logs from day one."
        ),
        "project_drill": [
            {
                "q": "This repo runs locally and has no AWS code. If you deployed it, which services would you use and which state must leave the machine?",
                "a": "A container service (ECS or EC2) for the FastAPI app, RDS PostgreSQL for the database because app/config.py already accepts DATABASE_URL, S3 for generated documents and screenshots (today they are local directories under JOB_AGENT_DATA_DIR), Secrets Manager for APP_SECRET_KEY and the remote UI token, and IAM roles for each. The browser profiles and cookies are node-local state and belong on persistent disk, not in an image.",
            },
            {
                "q": "Why is S3 the right home for generated resumes and screenshots, but a bad home for the SQLite database?",
                "a": "Resumes and screenshots are write-once, read-whole objects: PUT and GET are all they need, and S3 gives durability and cheap storage. SQLite needs random-access writes and file locking, which object storage does not provide; syncing the DB file through OneDrive or S3 risks corruption. app/db/base.py keeps SQLite on a local path and supports PostgreSQL for anything shared.",
            },
            {
                "q": "app/config.py keeps runtime state outside Git and OneDrive in JOB_AGENT_DATA_DIR. What does that map to on AWS?",
                "a": "It separates durable data from disposable code. On AWS: RDS for the relational DB, S3 for documents and screenshots, EBS or EFS for the browser profiles and cookies that must survive restarts, and instance-local disk for caches and temp files. The principle - never bake state into the image or the repo - is the same one the local layout already follows.",
            },
            {
                "q": "Why does the shared-responsibility model matter for this app's browser automation?",
                "a": "AWS protects the hypervisor and network, but the browser runs as your process with your cookies and your logged-in sessions. Patching Chromium, isolating the profile, limiting what the automation can submit, and protecting the stored cookies are your job. A managed service does not make an over-privileged automation safe.",
            },
            {
                "q": "The app binds HOST=127.0.0.1 by default and app/api/main.py refuses non-loopback clients without a token. What changes on EC2?",
                "a": "Inside a container 127.0.0.1 is the container itself, so a published port reaches nothing - the server must bind 0.0.0.0. But the access guard exists because the dashboard can approve applications and read personal documents: set ALLOW_REMOTE_UI=1 and REMOTE_UI_TOKEN, put it behind a security group restricted to your IP or an authenticated proxy, and never expose port 8077 directly to the internet. The safest deployment keeps it loopback and uses SSH port forwarding.",
            },
        ],
        "exercise": (
            "Run the policy evaluator unchanged. Then add a statement allowing s3:DeleteObject "
            "on job-agent-docs/tmp/* and check both a tmp object and a normal object. Finally "
            "remove the private Deny and re-run - explain why the result changes even though no "
            "Allow was edited."
        ),
        "common_errors": [
            "Treating S3 as a filesystem with folders and locks.",
            "Using long-lived access keys instead of IAM roles.",
            "Adding wildcard actions or resources to make AccessDenied go away.",
            "Assuming an Allow overrides an explicit Deny or a permissions boundary.",
            "Forgetting that a stopped EC2 instance still bills its EBS volumes.",
            "Exposing a dashboard that can approve applications because 'it is on a private subnet'.",
        ],
        "modifications": [
            "Add a condition that only allows requests over TLS and discuss how condition keys change evaluation.",
            "Split the broad S3 policy into read and write statements and check that no case changes.",
            "Add a permissions boundary containing a Deny and show that it still wins.",
            "Change the bucket name in one statement and watch the implicit deny appear.",
        ],
        "challenge": (
            "Write the least-privilege policy set this repo would need on AWS: S3 for documents "
            "and screenshots, RDS for the database, Secrets Manager for the app secret, and "
            "CloudWatch logs - then justify every remaining wildcard, or remove it."
        ),
        "interview": [
            {"q": "Map this workload to AWS services and justify each choice.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How does IAM evaluate an allow, a deny and no match?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What belongs in S3 and what belongs in a database?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ops-tracing": {
        "depth": "full",
        "intro": (
            "In one sentence: a trace is a tree of timed spans for one request, and its value comes "
            "from showing where the time actually went - not from having more logs. This lesson "
            "builds span trees, computes self time, finds the uninstrumented gap, and shows why "
            "tail sampling keeps the traces head sampling throws away."
        ),
        "what": (
            "Distributed tracing follows one request across services as spans. A span has an id, "
            "a parent id, a service, an operation, a start and end, a status and attributes. The "
            "root span is the request; children are the calls it made - database queries, HTTP "
            "calls, queue publishes, LLM calls. Trace context (trace id and span id) is propagated "
            "in headers and message metadata so work in another process joins the same tree."
        ),
        "why": (
            "Because logs tell you that something happened and metrics tell you that it is slow on "
            "average, while a trace tells you which step of which request was slow. Without it, a "
            "5-second request becomes guesswork: blame the LLM, or the database, or the network? "
            "Span trees also expose gaps - a parent with a large self time is work you have not "
            "instrumented - and sampling makes the difference between affordable observability "
            "and a bill that grows with traffic."
        ),
        "where": [
            "Debugging a slow checkout across API, database and a downstream service",
            "Following an async job from the HTTP request through a queue to the worker",
            "Attributing latency to retrieval, model, tool or parser in an LLM app",
            "Finding which of many downstream calls dominates a page load",
            "Proving a retry or a timeout happened inside one request",
            "Correlating logs across services with one trace id",
        ],
        "how": [
            "Start a trace at the edge: generate a trace id and a root span for the request.",
            "Create a child span around every outbound call and every significant internal step.",
            "Propagate the trace context in HTTP headers and in queue message metadata.",
            "Record attributes that explain the span: route, status, row counts, model name, chunk ids - never secrets or raw PII.",
            "End spans with a status; mark errors explicitly instead of hiding them in log text.",
            "Compute self time per span (duration minus instrumented children) to find missing instrumentation.",
            "Sample: head sampling at the edge for volume, tail sampling at the collector to keep errors and slow traces.",
            "Store, index by trace id and service, and set retention; link logs to the trace id.",
        ],
        "tradeoffs": [
            "Head vs tail sampling: head is cheap and stateless but drops rare errors; tail keeps what matters but buffers the whole trace and needs a collector.",
            "Span granularity: fine spans explain more but add overhead and noise; coarse spans are cheap but hide the culprit.",
            "Attribute richness vs privacy and cost: every attribute is stored and can leak; redact and keep ids rather than payloads.",
            "Synchronous export vs batching: batching is cheap but can lose the last spans on a crash; sync is reliable but adds latency.",
            "Full tracing vs metrics: traces explain one request, metrics explain the population; you need both and they answer different questions.",
            "Clock-based trees vs parent ids: timestamps look intuitive but skew breaks nesting; ids are authoritative.",
        ],
        "architecture": [
            "instrumented service: spans + context propagation -> exporter",
            "collector: receive, batch, tail-sample, redact -> backend",
            "trace store: spans indexed by trace id and service, with retention",
            "metrics derived from spans: request rate, error rate, p95 by operation",
            "logs: correlated to the trace id, not a replacement for it",
        ],
        "worked_example": (
            "The demo has two traces. In t-8842 the gateway takes 430 ms; its children sum to "
            "420 ms, so self time is 10 ms, and the hottest leaf is the ranker at 220 ms. In "
            "t-8843 the gateway takes 5200 ms but its children sum to 1196 ms - self time 4004 ms "
            "- which is the signature of uninstrumented work or a missing span, not of a slow "
            "child. Head sampling at 10% drops both traces (their hashed buckets are 72 and 22); "
            "tail sampling still keeps t-8843 because it contains an error and is slow, and drops "
            "the healthy t-8842. That is the whole argument for tail sampling: the trace you need "
            "is the rare one."
        ),
        "skeleton": """def build_tree(spans):
    # TODO: parent id -> children, roots have no parent
    ...

def self_time(span, children):
    # TODO: duration minus instrumented children
    ...

def head_sample(trace_id, rate=10):
    # TODO: deterministic hash bucket
    ...

# TODO: print the tree with durations and self times
# TODO: print which trace tail sampling would keep
""",
        "implementation": """import zlib
from dataclasses import dataclass


@dataclass
class Span:
    span_id: str
    parent: str
    service: str
    operation: str
    start: int
    end: int
    status: str = "ok"

    @property
    def duration(self):
        return self.end - self.start


TRACES = {
    "t-8842": [
        Span("a1", "", "gateway", "GET /checkout", 0, 430),
        Span("a2", "a1", "auth", "verify token", 5, 40),
        Span("a3", "a1", "catalog", "search products", 40, 190),
        Span("a4", "a3", "db", "SELECT products", 60, 170),
        Span("a5", "a1", "ranker", "rank results", 190, 410),
        Span("a6", "a1", "web", "render page", 410, 425),
    ],
    "t-8843": [
        Span("b1", "", "gateway", "POST /apply", 0, 5200, "error"),
        Span("b2", "b1", "auth", "verify token", 4, 30),
        Span("b3", "b1", "matcher", "score job", 30, 900),
        Span("b4", "b3", "llm", "extract requirements", 100, 880, "error"),
        Span("b5", "b1", "writer", "render resume", 900, 1200),
    ],
}


def children(spans, span):
    return [s for s in spans if s.parent == span.span_id]


def tree_lines(spans, span=None, depth=0):
    nodes = [s for s in spans if not s.parent] if span is None else [span]
    lines = []
    for node in nodes:
        self_time = node.duration - sum(child.duration for child in children(spans, node))
        lines.append(
            f"{'  ' * depth}{node.service:8} {node.operation:22} {node.duration:5} ms"
            f"  self {self_time:5} ms  {node.status}"
        )
        for child in children(spans, node):
            lines.extend(tree_lines(spans, child, depth + 1))
    return lines


def hottest(spans):
    scored = []
    for span in spans:
        self_time = span.duration - sum(child.duration for child in children(spans, span))
        scored.append((self_time, span.span_id, span.service, span.operation))
    return max(scored)


def head_sample(trace_id, rate=10):
    return zlib.crc32(trace_id.encode()) % 100 < rate


def tail_sample(spans, slow_ms=1000):
    if any(s.status == "error" for s in spans):
        return True, "error"
    total = max(s.end for s in spans)
    if total >= slow_ms:
        return True, "slow"
    return False, ""


for trace_id, spans in TRACES.items():
    print(f"trace {trace_id}  total {max(s.end for s in spans)} ms")
    for line in tree_lines(spans):
        print("  " + line)
    self_time, span_id, service, operation = hottest(spans)
    print(f"  hottest self time: {service} {operation} {self_time} ms (span {span_id})")
    print(f"  head sample @10%: {head_sample(trace_id)}  tail sample: {tail_sample(spans)}")""",
        "line_notes": [
            "Each span stores parent ids, not nested objects: the tree is derived, so a missing parent is visible instead of silent.",
            "duration is end minus start - the only per-span number a trace really needs.",
            "Self time subtracts only instrumented children, so a large value points at work that has no span yet.",
            "The root is the span with no parent; a trace with two roots is two traces that failed to propagate context.",
            "crc32 makes the sampling decision deterministic for a trace id, so the same trace is sampled the same way everywhere.",
            "Tail sampling looks at the finished trace: status first, then total duration - the decision happens after the evidence exists.",
        ],
        "expected_output": """trace t-8842  total 430 ms
  gateway  GET /checkout            430 ms  self    10 ms  ok
    auth     verify token              35 ms  self    35 ms  ok
    catalog  search products          150 ms  self    40 ms  ok
      db       SELECT products          110 ms  self   110 ms  ok
    ranker   rank results             220 ms  self   220 ms  ok
    web      render page               15 ms  self    15 ms  ok
  hottest self time: ranker rank results 220 ms (span a5)
  head sample @10%: False  tail sample: (False, '')
trace t-8843  total 5200 ms
  gateway  POST /apply             5200 ms  self  4004 ms  error
    auth     verify token              26 ms  self    26 ms  ok
    matcher  score job                870 ms  self    90 ms  ok
      llm      extract requirements     780 ms  self   780 ms  error
    writer   render resume            300 ms  self   300 ms  ok
  hottest self time: gateway POST /apply 4004 ms (span b1)
  head sample @10%: False  tail sample: (True, 'error')""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A trace says a request took 5.2 s but the sum of its child spans is 1.2 s. Do not "
            "guess at the LLM: compute self time per span. The gateway has 4 s unaccounted for, "
            "which points at a gap in instrumentation - an uninstrumented call, connection setup, "
            "serialization, or waiting on a lock - not at a slow child. Add a span around the "
            "suspected region, redeploy, and compare. If self time is small but the tree is deep, "
            "the culprit is a slow leaf instead. Also check clock skew: spans from hosts with "
            "unsynchronised clocks can nest impossibly, which is why the tree should be built from "
            "parent ids, never timestamp containment."
        ),
        "followups": [
            {
                "q": "Why propagate context through a queue as well as HTTP?",
                "a": "A consumer runs later, in another process, often on another host. Without the trace context in the message metadata its span starts a new trace and the async work is disconnected from the request that caused it. The same applies to scheduled jobs and background threads: the trace is only as complete as the propagation.",
            },
            {
                "q": "Head sampling versus tail sampling - when do you choose each?",
                "a": "Head sampling decides at the start of the request: cheap, stateless, easy at the edge, but a rare error is dropped with the same probability as a boring request. Tail sampling buffers the whole trace and decides at the end, so it can keep every error and every slow trace, at the cost of memory and a collector in the pipeline. Many systems do both: head-sample at the edge, tail-sample within the retained set.",
            },
            {
                "q": "Why is a large self time suspicious rather than good?",
                "a": "Self time is duration minus the durations of instrumented children. A large value means time you cannot attribute - a missing span or overhead outside children such as serialization, locks or connection setup. It is a to-do list for instrumentation, not a performance win.",
            },
            {
                "q": "What is the difference between a trace and a log?",
                "a": "A log is an event with a timestamp and fields; a trace is a causal tree with durations and parent-child relationships. Logs answer 'what happened', traces answer 'where did the time go'. The useful combination is a trace id in every log line, so you can jump from one to the other.",
            },
            {
                "q": "Why not trace everything?",
                "a": "Volume, cost and privacy: attributes can contain PII or secrets, storage grows with traffic, and most traces are uninteresting. Sample, redact at the storage boundary, set retention, and always keep errors and slow traces. Tracing everything is as unhelpful as logging everything - the signal is in selection.",
            },
        ],
        "spoken_answer": (
            "A trace is a tree of spans for one request: each span has an id, a parent, a "
            "service, an operation, a start and end, a status and attributes, and the context "
            "travels with the request through HTTP headers and queue metadata. I build the tree "
            "from parent ids, then compute self time - duration minus instrumented children - "
            "because a big self time means missing instrumentation, not a slow child. I sample "
            "smartly: head sampling at the edge to control volume, tail sampling at the collector "
            "to keep every error and slow trace. Attributes are redacted before storage. In this "
            "repo the closest thing is ApplicationLog plus AgentRun stats, which is logging, not "
            "tracing - there are no span ids, durations or propagation - so the honest answer is "
            "that tracing would be new instrumentation."
        ),
        "project_drill": [
            {
                "q": "This repo has no OpenTelemetry; the closest thing is ApplicationLog (event, level, message, meta, created_at) in app/db/models.py. What is missing to call it a trace?",
                "a": "No trace id or span id, no parent relationship, no per-step duration, no context propagation and no sampling. It records what happened to an application, in order, which is a log. It cannot answer where a request spent its time or join work across processes.",
            },
            {
                "q": "app/pipeline.py logs a failed job with log.exception and stores a 2000-char traceback in ApplicationLog.meta. How would you turn the per-job loop into spans?",
                "a": "One root span for the run, a child per stage (discover, expire, match, verify, prepare, report) and a child per candidate job. The `session.begin_nested()` block around `_prepare_one` is the natural span boundary: it already scopes one job's work and rolls back on failure. Attributes: job id, score, workflow, outcome; status error on exception.",
            },
            {
                "q": "app/tracking/service.py log_event takes an optional application and writes level, event and meta. How does that support correlation today?",
                "a": "application_id is the only durable correlation key, and meta carries source, approval id or kind. That joins events for one application, but nothing joins them to the HTTP request or pipeline run that caused them - you grep by time and message. A trace id in meta would close that gap without changing the table shape.",
            },
            {
                "q": "app/domain/llm.py keeps calls and failures counters on OllamaClient. Is that a trace or a metric?",
                "a": "A metric: two process-local counters with no per-request latency, token count, model version or trace id. They reset on restart and cannot tell you which request was slow or why. Useful as a health signal, useless as an explanation.",
            },
            {
                "q": "Why store AgentRun.stats as JSON in app/db/models.py?",
                "a": "It is the run-level summary - counts, durations, report path - a coarse trace root without children. It is good for trends across runs and for the daily report, but it cannot explain the one slow job inside the run; that still needs per-job spans or logs.",
            },
        ],
        "exercise": (
            "Run the trace tree unchanged. Then add a slow serialization span as a child of the "
            "gateway and re-run: does the gateway's self time drop? Then change the head-sampling "
            "rate to 25 and explain which traces are kept and why tail sampling still differs."
        ),
        "common_errors": [
            "Treating logs as traces and claiming latency per step is visible.",
            "Not propagating context through queues or background jobs.",
            "Building the tree from timestamps instead of parent ids.",
            "Keeping only head-sampled traces and then wondering why errors are rare.",
            "Storing raw prompts, headers or tokens in span attributes without redaction.",
            "Instrumenting every function instead of the meaningful boundaries.",
        ],
        "modifications": [
            "Add an orphan span whose parent does not exist and make the tree builder report it.",
            "Compute exclusive time from the union of child intervals instead of the sum - what changes when children overlap?",
            "Add tail-sampling rules: keep errors, keep the slowest 1%, keep 5% of the rest.",
            "Add a queue-consumer span whose parent is the producer span and watch the trace cross the boundary.",
        ],
        "challenge": (
            "Instrument this repo's daily pipeline with a minimal span model - no OpenTelemetry: "
            "a run root, stage spans, job spans and LLM spans, stored so one slow run can be "
            "explained without reading logs. State what you sample and what you redact."
        ),
        "interview": [
            {"q": "Design tracing for a request that crosses an API, a queue and a worker.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Head vs tail sampling - when do you choose each?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you debug a slow request with a trace?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ops-queues": {
        "depth": "full",
        "intro": (
            "In one sentence: a queue gives you at-least-once delivery, so the consumer - not the "
            "broker - must make processing idempotent. This lesson simulates visibility timeouts, "
            "redelivery, duplicates and a dead-letter queue, and runs the same workload with and "
            "without an idempotency key."
        ),
        "what": (
            "A message queue is a durable buffer between producers and consumers. The broker "
            "stores messages, delivers them to consumers, hides an in-flight message for a "
            "visibility timeout, and redelivers it if the consumer does not acknowledge in time. "
            "At-least-once is the normal guarantee: a message is never lost, but it can be "
            "delivered more than once. Some systems add ordering per partition or per key. "
            "Exactly-once effects, when they exist, come from deduplication in the consumer."
        ),
        "why": (
            "Queues decouple slow or bursty work from the request path, absorb load, enable "
            "retries and fan-out. They also move the failure modes: duplicates after a crash, "
            "out-of-order redelivery, poison messages that retry forever, and lag that grows "
            "silently while the dashboard is green. Idempotency and a dead-letter queue are what "
            "turn a queue from a toy into a reliable system - and they are exactly what an "
            "interviewer probes."
        ),
        "where": [
            "Sending application emails and Telegram notifications asynchronously",
            "Running browser-based application preparation in a worker instead of the request thread",
            "Scraping and verification jobs with per-source rate limits",
            "Retrying LLM enrichment without blocking discovery",
            "Fan-out of one new job to scoring, materials and tracking",
            "Scheduled maintenance: expire stale listings, reconcile approvals",
        ],
        "how": [
            "Publish a message with a stable key and a payload that names the work (a job id), not a copy of mutable state.",
            "The consumer receives it and the broker starts the visibility timer.",
            "Do the work and commit the side effect and the dedupe record in one transaction.",
            "Acknowledge only after the commit - an ack before commit loses work on a crash.",
            "If the consumer crashes or times out, the broker redelivers; the dedupe record makes the retry a no-op.",
            "Bound the retries and route poison messages to a dead-letter queue with the last error.",
            "Monitor lag (published minus settled), DLQ depth, retry rate and processing time - not just queue length.",
        ],
        "tradeoffs": [
            "At-least-once plus an idempotent consumer versus 'exactly-once': the first is simple and robust; exactly-once delivery is not a real broker guarantee, exactly-once effects are.",
            "Visibility timeout short vs long: too short duplicates work while the first consumer is still running; too long delays retries after a crash.",
            "Ordering vs throughput: strict order needs one consumer or partitioning by key; parallel consumers reorder.",
            "Queue vs synchronous call: a queue hides latency and failures but makes results eventual and harder to test.",
            "DLQ vs infinite retry: a DLQ stops the poison loop but needs an owner and a replay path.",
            "Batch acks vs per-message: fewer round trips, more duplicates on partial failure.",
        ],
        "architecture": [
            "producer -> broker (durable queue or log) -> consumer group -> ack",
            "visibility timeout: in-flight message hidden, redelivered on timeout",
            "dedupe store: message id -> committed result",
            "dead-letter queue: messages over max receives, with error metadata",
            "lag = published - settled (acked or dead-lettered); alert on it and on DLQ depth",
        ],
        "worked_example": (
            "The simulation publishes three messages. m1 succeeds at t=0. m2 charges at t=1 and "
            "then crashes before ack; the broker hides it for three ticks and redelivers at t=4. "
            "Without dedupe the charge happens twice - effects [101, 102, 102]. With a dedupe key "
            "committed alongside the side effect, the retry prints 'duplicate skipped' and the "
            "effects are [101, 102]. m3 always fails: it is received at t=2 and t=5, and the third "
            "receive exceeds max_receives, so it is dead-lettered at t=8. Lag is zero after the "
            "drain because the DLQ counts as settled - which is exactly why DLQ depth must be "
            "alerted on separately."
        ),
        "skeleton": """class Broker:
    def __init__(self, visibility=3, max_receives=2):
        self.messages = []
        self.dlq = []

    def poll(self, now):
        # TODO: skip done and invisible messages
        # TODO: count receives, dead-letter over the max
        # TODO: start the visibility timer
        ...

    def ack(self, message):
        ...

# TODO: run a consumer that crashes after the side effect
# TODO: run the same consumer with an idempotency key
""",
        "implementation": """class Message:
    def __init__(self, mid, payload):
        self.mid = mid
        self.payload = payload
        self.receives = 0
        self.visible_at = 0
        self.done = False


class Broker:
    def __init__(self, visibility=3, max_receives=2):
        self.messages = []
        self.dlq = []
        self.visibility = visibility
        self.max_receives = max_receives
        self.published = 0
        self.settled = 0

    def publish(self, mid, payload):
        self.messages.append(Message(mid, payload))
        self.published += 1

    def poll(self, now):
        for message in self.messages:
            if message.done or message.visible_at > now:
                continue
            message.receives += 1
            if message.receives > self.max_receives:
                message.done = True
                self.dlq.append(message)
                self.settled += 1
                print(f"t={now} {message.mid} receive #{message.receives} > max -> dead-letter")
                continue
            message.visible_at = now + self.visibility
            return message
        return None

    def ack(self, message):
        message.done = True
        self.settled += 1


def consume(dedupe):
    broker = Broker(visibility=3, max_receives=2)
    for mid, payload in [("m1", 101), ("m2", 102), ("m3", 103)]:
        broker.publish(mid, payload)
    effects = []
    committed = set()
    now = 0
    while now <= 12:
        message = broker.poll(now)
        if message is None:
            now += 1
            continue
        try:
            if message.mid == "m3":
                raise RuntimeError("poison payload")
            if dedupe and message.mid in committed:
                print(f"t={now} {message.mid} attempt {message.receives}: duplicate skipped")
            elif message.mid == "m2" and message.receives == 1:
                effects.append(message.payload)
                committed.add(message.mid)  # committed together with the side effect
                raise RuntimeError("worker crashed before ack")
            else:
                effects.append(message.payload)
                committed.add(message.mid)
                print(f"t={now} {message.mid} attempt {message.receives}: processed {message.payload}")
            broker.ack(message)
        except RuntimeError as exc:
            print(f"t={now} {message.mid} attempt {message.receives}: {exc}")
        now += 1
    print("side effects:", effects)
    print("dead letters:", [m.mid for m in broker.dlq])
    print("lag:", broker.published - broker.settled, "dlq:", len(broker.dlq))


print("-- consumer without dedupe --")
consume(dedupe=False)
print("-- consumer with an idempotency key --")
consume(dedupe=True)""",
        "line_notes": [
            "visible_at implements the visibility timeout: the message is not lost, just hidden while one consumer works on it.",
            "receives is incremented before the max check, so a poison message is dead-lettered on the third delivery, not the second.",
            "The dedupe check happens before the side effect, and committed is updated in the same branch as the effect - the atomicity is the point.",
            "Ack happens only after the work succeeds; a crash before ack leaves the message in flight for redelivery.",
            "The DLQ counts as settled, so lag is zero - but dlq depth is one: two different alerts.",
            "m3 is retried at t=2 and t=5, three ticks apart because of the visibility timeout.",
        ],
        "expected_output": """-- consumer without dedupe --
t=0 m1 attempt 1: processed 101
t=1 m2 attempt 1: worker crashed before ack
t=2 m3 attempt 1: poison payload
t=4 m2 attempt 2: processed 102
t=5 m3 attempt 2: poison payload
t=8 m3 receive #3 > max -> dead-letter
side effects: [101, 102, 102]
dead letters: ['m3']
lag: 0 dlq: 1
-- consumer with an idempotency key --
t=0 m1 attempt 1: processed 101
t=1 m2 attempt 1: worker crashed before ack
t=2 m3 attempt 1: poison payload
t=4 m2 attempt 2: duplicate skipped
t=5 m3 attempt 2: poison payload
t=8 m3 receive #3 > max -> dead-letter
side effects: [101, 102]
dead letters: ['m3']
lag: 0 dlq: 1""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A nightly consumer double-charges a customer after a worker restart, while the "
            "queue metrics look healthy: lag is zero and there are no errors. Diagnose from the "
            "consumer side. Find the message id in the logs and count how many times the handler "
            "ran. Check whether the ack happens before or after the external side effect, and "
            "whether the dedupe record is written in the same transaction as the effect. The "
            "usual causes: ack-before-commit, a dedupe key stored after the charge (so a crash in "
            "between loses it), a visibility timeout shorter than the work (two consumers run "
            "concurrently), or a poison message silently retried without a DLQ. Fix the ordering "
            "first - commit, then ack - make the external call idempotent with a provider key, and "
            "set the visibility timeout above the p99 processing time. Replay the message in "
            "staging and assert exactly one charge."
        ),
        "followups": [
            {
                "q": "Why is exactly-once delivery a myth, and what do you do instead?",
                "a": "A broker cannot know whether the consumer processed a message before crashing - the ack may be lost after the work. You get at-least-once delivery and build exactly-once effects with an idempotency key committed atomically with the side effect, plus a dedupe check on redelivery. The guarantee moves from the transport to the consumer's transaction.",
            },
            {
                "q": "What is a visibility timeout and how do you choose it?",
                "a": "The period a received message is hidden from other consumers. Choose it above the p99 processing time with margin: too short duplicates concurrent work, too long delays retries after a crash. For long tasks, extend it while working or split the task into smaller messages.",
            },
            {
                "q": "Why does an idempotency key have to be committed with the side effect?",
                "a": "If you charge first and record the key later, a crash in between leaves a charge with no record, so the retry charges again. One transaction - or an outbox - makes the effect and the record atomic. Storing the key before the effect is also wrong: a failed charge would be recorded as done.",
            },
            {
                "q": "What belongs in a dead-letter queue, and what do you monitor?",
                "a": "Messages that exceeded max receives, with the last error, attempt count and original metadata. Monitor DLQ depth, age and the replay procedure; a DLQ nobody watches is a data-loss queue with extra steps.",
            },
            {
                "q": "How is queue lag different from queue length?",
                "a": "Length is the messages currently waiting; lag is published minus settled and includes in-flight and unacknowledged work. Lag reflects whether consumers keep up; length can look fine while a stuck consumer holds messages invisible.",
            },
        ],
        "spoken_answer": (
            "A queue decouples producers from consumers and gives at-least-once delivery: "
            "messages can be redelivered after a crash or a visibility timeout. So the consumer "
            "must be idempotent - the dedupe key is committed in the same transaction as the "
            "side effect, and the ack happens after the commit. I bound retries and send poison "
            "messages to a DLQ, and I monitor lag, DLQ depth and processing time, not just queue "
            "length. In the demo the same crash charges twice without dedupe and once with it, and "
            "the poison message dead-letters after the third receive. In this repo the pipeline is "
            "a synchronous loop and the ATS fetcher retries in-process, so neither is durable "
            "delivery - a real queue would be new infrastructure."
        ),
        "project_drill": [
            {
                "q": "The daily pipeline in app/pipeline.py is a synchronous loop, not a queue. What breaks first under load?",
                "a": "A long discovery or browser phase blocks the scheduler or request; a stage exception aborts the whole run (only per-job failures are caught); there is no retry of a failed stage and no backpressure. A queue would turn stages into independently retryable work with a bounded concurrency.",
            },
            {
                "q": "app/recruitment/ats.py retries GETs with time.sleep(1.5 * (attempt + 1)) and gives up after RETRIES. How is that different from a broker retry?",
                "a": "It is in-process and not durable: a crash loses the attempt, nothing is redelivered, and there is no DLQ. It is appropriate for a transient 429 or 5xx within one request; it is not delivery. A broker retry survives the process and can be replayed.",
            },
            {
                "q": "app/pipeline.py calls run_matching with commit_every=100. Why does that matter for consumers?",
                "a": "Each commit releases SQLite's write lock; one long transaction would block approvals and dashboard writes with 'database is locked'. Batched commits are the queue-world trade-off between throughput and ack granularity: a crash replays at most the uncommitted batch.",
            },
            {
                "q": "app/tracking/service.py request_approval returns an existing pending approval for the same application, kind and field. What is the queue analogy?",
                "a": "A dedupe key scoped to the domain object: a retried request does not create a second pending row. It is not keyed by message id, so two different messages asking the same question still collapse - which is desirable here, and a reminder that the key must be chosen to match the business operation.",
            },
            {
                "q": "ApplicationLog is the audit trail. What would a queue-based version need in meta?",
                "a": "Message id, attempt count, trace id, consumer name and duration - so a duplicate or a poison message can be reconstructed from the log instead of guessed. Today the log records the event but not the delivery that caused it.",
            },
        ],
        "exercise": (
            "Run both consumers. Then set the visibility timeout to 1 and explain the new "
            "duplicate deliveries; set max_receives to 1 and watch m3 dead-letter sooner. "
            "Finally, move the dedupe write after the crash point and watch the idempotent "
            "version charge twice."
        ),
        "common_errors": [
            "Acking before the side effect commits.",
            "Assuming the broker delivers exactly once.",
            "Storing the idempotency key after the external call instead of with it.",
            "A visibility timeout shorter than the job.",
            "Retrying a poison message forever instead of dead-lettering it.",
            "Alerting on queue length only and ignoring lag and DLQ depth.",
        ],
        "modifications": [
            "Add a second consumer and show two in-flight deliveries when the visibility timeout is too short.",
            "Add retry backoff so the poison message is dead-lettered later.",
            "Add an outbox: the producer writes the message in the same transaction as the state change.",
            "Make the dedupe store bounded (keep the last N keys) and discuss why that breaks exactly-once effects.",
        ],
        "challenge": (
            "Turn this repo's preparation step into a queue consumer: one message per candidate "
            "job, idempotent by job id, a visibility timeout above the browser time, a DLQ for "
            "poison jobs and a lag metric. Write the dedupe transaction and the replay procedure."
        ),
        "interview": [
            {"q": "How do you handle duplicates in an at-least-once queue?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is a visibility timeout and how do you size it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you not use a queue?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-search": {
        "depth": "full",
        "intro": (
            "In one sentence: search is a pipeline - ingest, index, retrieve, rank, serve - and "
            "relevance is a measured property, not a feeling. This lesson builds an inverted "
            "index with positions, ranks with TF-IDF, adds phrase and typo handling, evaluates "
            "precision and recall on labelled queries, and shows what an incremental reindex "
            "actually touches."
        ),
        "what": (
            "A search system parses documents into terms, stores an index mapping terms to "
            "documents (and positions), accepts a query, retrieves candidates, ranks them by a "
            "relevance score, and serves a paginated result. The inverted index is the core: "
            "term -> postings. Ranking is a separate layer - TF-IDF, BM25, a learned ranker or "
            "business rules. Evaluation compares ranked results with labelled query-document "
            "pairs."
        ),
        "why": (
            "Because a LIKE '%term%' query works until the corpus grows, and then it is a full "
            "scan with no ranking, no phrase support and no typo tolerance. Knowing the split "
            "between retrieval and ranking tells you where a bug is: bad candidates is an index "
            "problem, bad order is a ranking problem. And without relevance evaluation you "
            "cannot tell whether a change helped or just felt better."
        ),
        "where": [
            "Product search over a catalogue",
            "Log search across services",
            "Internal document search over a handbook",
            "Job search over discovered listings",
            "Code search over a repository",
            "Support-ticket search",
        ],
        "how": [
            "Ingest: parse, normalise, and keep metadata such as source, timestamp and permissions.",
            "Tokenise: lowercase, split, optionally stem and drop stopwords.",
            "Index: term -> postings with term frequency and positions; store field lengths.",
            "Retrieve: intersect or union the postings for query terms, applying cheap metadata filters first.",
            "Rank: score with TF-IDF or BM25 and tie-break deterministically by id.",
            "Add phrase queries with positions, then typo tolerance by expanding to near terms.",
            "Serve: cache hot queries, paginate with a stable sort, return snippets.",
            "Evaluate on a labelled set with precision@k and recall@k, and inspect the disagreements.",
            "Refresh: incrementally reindex changed documents; rebuild periodically to repair drift.",
        ],
        "tradeoffs": [
            "Index size vs query speed: positions enable phrase queries but grow the index.",
            "Recall vs precision: more candidates (OR, higher k) improves recall but costs ranking time and adds noise.",
            "Freshness vs cost: reindex on every change is fresh but expensive; a batch rebuild is cheap but stale.",
            "Lexical vs embeddings: BM25 matches exact ids and codes, vectors match paraphrase; hybrid retrieval is the common answer.",
            "Typo tolerance vs precision: edit distance one finds 'enginer' but also unrelated near-words.",
            "Cache vs correctness: cached results are fast but must be invalidated when documents change.",
            "Sharding vs latency: more shards parallelise work but scatter-gather adds tail latency.",
        ],
        "architecture": [
            "ingest: fetcher -> parser -> normaliser -> indexer",
            "index: inverted index (term -> doc ids + positions) + forward store (doc -> fields) + optional vectors",
            "query: parser -> filters -> retrieval -> ranking -> pagination -> snippets",
            "serving: cache -> shards -> merge top-k",
            "evaluation: labelled queries -> metrics -> regression dashboard",
        ],
        "worked_example": (
            "The demo indexes four short documents. 'python engineer' scores docs 1 and 2 highest "
            "because both contain both terms; docs 3 and 4 contain only engineer, whose idf is "
            "lower because it appears in four documents. The phrase query 'backend engineer' "
            "matches docs 1 and 4, and reversing the words - 'engineer backend' - matches nothing, "
            "which is exactly what positions buy. 'enginer' is corrected to 'engineer' by edit "
            "distance. On labelled queries precision@2 is 1.0 twice and 0.5 for 'engineer sql': "
            "the rare term sql puts doc 2 first, but doc 1 fills the second slot without being "
            "relevant - a ranking problem, not a retrieval one. Finally, reindexing one changed "
            "document touches 4 terms out of 14 and produces exactly the same index as a full "
            "rebuild."
        ),
        "skeleton": """import math
from collections import defaultdict

DOCS = {1: "Python FastAPI backend engineer", 2: "Python data engineer with SQL"}


def tokenize(text):
    # TODO: lowercase and split into terms
    ...


class Index:
    def add(self, doc_id, text):
        # TODO: term -> {doc_id: [positions]}
        ...

    def remove(self, doc_id):
        # TODO: delete every posting for this document
        ...

    def search(self, query):
        # TODO: score with tf * idf, sort by (-score, doc_id)
        ...


# TODO: phrase query using positions
# TODO: typo correction with edit distance
# TODO: precision@k and recall@k on labelled queries""",
        "implementation": """import math
import re
from collections import defaultdict

DOCS = {
    1: "Python FastAPI backend engineer",
    2: "Python data engineer with SQL",
    3: "Frontend React engineer",
    4: "Backend engineer writing Go",
}


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


class Index:
    def __init__(self):
        self.postings = defaultdict(dict)
        self.lengths = {}

    def add(self, doc_id, text):
        tokens = tokenize(text)
        self.lengths[doc_id] = len(tokens)
        for position, term in enumerate(tokens):
            self.postings[term].setdefault(doc_id, []).append(position)

    def remove(self, doc_id):
        for term in list(self.postings):
            self.postings[term].pop(doc_id, None)
            if not self.postings[term]:
                del self.postings[term]
        self.lengths.pop(doc_id, None)

    def search(self, query):
        scores = defaultdict(float)
        total_docs = len(self.lengths)
        for term in tokenize(query):
            docs = self.postings.get(term, {})
            if not docs:
                continue
            idf = math.log((total_docs + 1) / (len(docs) + 1)) + 1
            for doc_id, positions in docs.items():
                scores[doc_id] += len(positions) * idf
        ranked = sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))
        return [(doc_id, round(score, 3)) for doc_id, score in ranked]

    def phrase(self, query):
        terms = tokenize(query)
        candidates = set(self.postings.get(terms[0], {}))
        for term in terms[1:]:
            candidates &= set(self.postings.get(term, {}))
        hits = []
        for doc_id in sorted(candidates):
            for start in self.postings[terms[0]][doc_id]:
                if all(start + offset in self.postings[t][doc_id] for offset, t in enumerate(terms)):
                    hits.append(doc_id)
                    break
        return hits


def edit_distance(a, b):
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def correct(term, vocabulary):
    return min(vocabulary, key=lambda word: (edit_distance(term, word), word))


index = Index()
for doc_id, text in DOCS.items():
    index.add(doc_id, text)

print("python engineer ->", index.search("python engineer"))
print("phrase 'backend engineer' ->", index.phrase("backend engineer"))
print("phrase 'engineer backend' ->", index.phrase("engineer backend"))

vocabulary = sorted(index.postings)
typo = "enginer"
fixed = correct(typo, vocabulary)
print(f"{typo!r} corrected to {fixed!r} ->", index.search(fixed))

LABELS = {"python engineer": {1, 2}, "backend engineer": {1, 4}, "engineer sql": {2}}
for query, relevant in LABELS.items():
    ranked = [doc_id for doc_id, _ in index.search(query)][:2]
    hits = len(set(ranked) & relevant)
    print(f"{query:18} top2={ranked} precision={hits / len(ranked):.2f} recall={hits / len(relevant):.2f}")

updated = "Python analytics engineer with SQL and pandas"
before = {term: dict(docs) for term, docs in index.postings.items()}
index.remove(2)
index.add(2, updated)
after = {term: dict(docs) for term, docs in index.postings.items()}

rebuilt = Index()
for doc_id, text in {**DOCS, 2: updated}.items():
    rebuilt.add(doc_id, text)

changed = sum(1 for term in set(before) | set(after) if before.get(term) != after.get(term))
print("incremental == full rebuild:", after == dict(rebuilt.postings))
print(f"terms changed by reindexing one document: {changed} of {len(set(before) | set(after))}")""",
        "line_notes": [
            "Postings store positions, not just counts: that is what makes phrase queries possible.",
            "idf is log((N+1)/(df+1))+1, so a term present in every document contributes almost nothing.",
            "Ranking sorts by (-score, doc_id): the id tie-break makes results reproducible.",
            "The phrase check requires consecutive offsets, which is why 'backend engineer' and 'engineer backend' differ.",
            "The typo corrector is edit distance over the vocabulary - fine here, but it would need a better index for a large vocabulary.",
            "The evaluation line separates precision (returned results that were relevant) from recall (relevant documents that were returned).",
            "Incremental reindex removes the old postings first; forgetting remove leaves ghost entries.",
        ],
        "expected_output": """python engineer -> [(1, 2.511), (2, 2.511), (3, 1.0), (4, 1.0)]
phrase 'backend engineer' -> [1, 4]
phrase 'engineer backend' -> []
'enginer' corrected to 'engineer' -> [(1, 1.0), (2, 1.0), (3, 1.0), (4, 1.0)]
python engineer    top2=[1, 2] precision=1.00 recall=1.00
backend engineer   top2=[1, 4] precision=1.00 recall=1.00
engineer sql       top2=[2, 1] precision=0.50 recall=1.00
incremental == full rebuild: True
terms changed by reindexing one document: 4 of 14""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports that searching for a product name returns nothing, while the same "
            "document is findable by another word. Reproduce with the exact query and inspect in "
            "order: (1) tokenisation - does the query term survive lowercasing and stopword "
            "removal the same way the document did? (2) the postings - is the term in the index "
            "at all? (3) retrieval - do the query terms intersect postings that exist? (4) "
            "ranking - do candidates exist but get cut off by top-k? (5) serving - a stale cache "
            "or a shard missing the document? A quick check: query a term you know is in the "
            "document. If that works it is analysis or ranking; if not it is the index or the "
            "shard. Do not lower the threshold before you know which stage fails."
        ),
        "followups": [
            {
                "q": "Why TF-IDF and not just count matches?",
                "a": "Counts favour long documents and common terms. IDF discounts terms that appear everywhere, so a rare matching term is worth more, and length normalisation (as in BM25) further corrects for document length. The core idea is that a match on 'kubernetes' is more informative than a match on 'engineer'.",
            },
            {
                "q": "When do you need an embedding index on top?",
                "a": "When users paraphrase ('work from home' vs 'remote'), when the vocabulary is open, or when queries and documents use different words. Keep lexical search for ids, codes and exact names; hybrid retrieval gets both. Vectors alone lose exact-match precision, lexical alone loses paraphrase.",
            },
            {
                "q": "How do you evaluate search without click logs?",
                "a": "Build a labelled set: sample real queries and annotate the relevant document ids, or have domain experts write query-document pairs. Measure precision@k and recall@k, then inspect the disagreements. Click logs are biased by position and by what was shown, so they are a supplement, not ground truth.",
            },
            {
                "q": "Why index positions if they grow the index?",
                "a": "Phrase queries and proximity ranking need them: without positions, 'backend engineer' matches any document containing both words anywhere. If you never need phrases, drop positions and save space - but decide deliberately, because adding them later means a full reindex.",
            },
            {
                "q": "What makes incremental reindexing dangerous?",
                "a": "Deletes and updates: you must remove the old postings before adding the new ones, and a crash between the two leaves ghosts or missing terms. Idempotent per-document updates plus a periodic full rebuild are the standard defence; the rebuild also repairs drift from bugs in the incremental path.",
            },
        ],
        "spoken_answer": (
            "Search is a pipeline: ingest and normalise documents, build an inverted index "
            "mapping each term to document ids and positions, retrieve candidates for a query, "
            "rank them, and serve paginated results. Ranking is separate from retrieval, so when "
            "results are bad I check whether the right documents were even candidates before "
            "touching the score. Positions give phrase queries and proximity; idf gives rare "
            "terms weight; a deterministic tie-break makes results reproducible. I evaluate with "
            "a labelled query set and precision@k and recall@k, because 'feels better' is not a "
            "measurement. Updates are incremental but verified against a full rebuild. In this "
            "repo the /jobs endpoint uses LIKE over title, company and description with a separate "
            "count query - fine at SQLite scale, but it is a filter, not search."
        ),
        "project_drill": [
            {
                "q": "app/api/routes.py /jobs does %q% LIKE over title, company and description with a separate count query. Why is that not search at scale?",
                "a": "A leading wildcard cannot use a normal index, so it scans; there is no ranking beyond the match score order, no phrase semantics, no typo tolerance and no relevance evaluation. It is a filter over a small table. The separate count query is correct - both statements share the same conditions - but it doubles the scan.",
            },
            {
                "q": "app/recruitment/query.py parse_search_request expands roles with acronym pairs and modifiers. Is that retrieval or ranking?",
                "a": "Neither - it is query understanding. It turns a free-form request into title patterns and keywords, which are then matched with boolean contains_any. That improves recall (more ways to name the same role) but produces no score, so it cannot order results by relevance.",
            },
            {
                "q": "Why does /jobs clamp the page to [1, pages] and reuse the same conditions for count and select?",
                "a": "The total must describe exactly the rows the select can return; if the conditions diverge, pagination lies. Clamping avoids an empty page after a filter change or a stale bookmark. It is the same discipline as keeping index and forward store consistent.",
            },
            {
                "q": "The JobMatchScore join filters score_version == SCORE_VERSION in app/api/routes.py. What does that have to do with search freshness?",
                "a": "Several score versions can exist per job. Without the filter the join multiplies rows and can show a stale score - the search analogue of a document indexed twice under different versions. One current version per key is the invariant.",
            },
            {
                "q": "How would you add typo tolerance to this repo's search without a search engine?",
                "a": "Normalise the query, then expand each token to vocabulary terms within edit distance one, or add a synonym/alias map - query.py already does exactly that for locations ('banglore' -> Bengaluru). For titles and companies a small alias table is cheaper and more precise than general edit distance.",
            },
        ],
        "exercise": (
            "Run the index unchanged. Then add a fifth document and re-run the labelled "
            "evaluation: which query's precision drops, and why? Then update an existing "
            "document through remove + add and confirm the incremental index equals a rebuild."
        ),
        "common_errors": [
            "Using %term% LIKE and calling it search.",
            "Forgetting to remove old postings on update.",
            "Ranking without a deterministic tie-break.",
            "Judging relevance by eye without a labelled set.",
            "Ignoring tokenisation mismatches between query and documents.",
            "Treating embeddings as a replacement for lexical search instead of a complement.",
        ],
        "modifications": [
            "Add stopword removal and compare the rankings.",
            "Switch to BM25 with a length-normalisation parameter and see which query changes.",
            "Add a metadata filter (only frontend documents) before retrieval and measure the effect.",
            "Add a synonym map ('remote' -> 'work from home') and re-run the evaluation.",
        ],
        "challenge": (
            "Design search for the job listings in this repo - title, company, description and "
            "location, with filters for band and state. Define the index, the ranking, the "
            "evaluation set, and how you would reindex when a listing changes. Then explain why "
            "the current LIKE endpoint is acceptable at the current scale."
        ),
        "interview": [
            {"q": "Design search for a product catalogue: what are the stages and where do you shard?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you measure whether a search change improved relevance?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is an inverted index fast for a term query but slow for a substring query?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-payments": {
        "depth": "full",
        "intro": (
            "In one sentence: payments is a correctness problem wearing a latency costume - a "
            "double-entry ledger, idempotency keys and reconciliation matter more than "
            "micro-optimisation. This lesson posts balanced entries in minor units, loses a "
            "provider response and retries safely, shows why floats lie, and reconciles the "
            "provider against the ledger."
        ),
        "what": (
            "A payment system moves money between accounts by recording entries. A double-entry "
            "ledger records each transaction as entries that sum to zero: a debit on one account "
            "and a matching credit on another. Integer minor units (paise, cents) avoid binary "
            "floating-point error. An idempotency key makes a mutating call safe to retry. "
            "Reconciliation compares the internal ledger with the external provider's settlement "
            "and explains every difference."
        ),
        "why": (
            "Because money errors are not fixed by a retry. A lost response after a successful "
            "charge, a retried request that charges twice, a float rounding that loses a paisa per "
            "transaction, or an unrecorded settlement all produce balances that lie. The interview "
            "question is usually 'design a payment system', and the expected answer is correctness "
            "first - ledger, idempotency, audit, reconciliation - and throughput second."
        ),
        "where": [
            "Checkout charges and refunds",
            "Wallet transfers between users",
            "Subscription billing and invoices",
            "Marketplace payouts to sellers",
            "Provider settlement reconciliation",
            "Internal credit systems (points, credits)",
        ],
        "how": [
            "Represent money as integer minor units with a currency; never float.",
            "Model accounts and an append-only ledger; every transaction's entries sum to zero.",
            "Accept an idempotency key per client operation and store it with the result in the same transaction as the entries.",
            "Call the provider with its own idempotency key; on timeout retry with the same key instead of assuming failure.",
            "Record the provider reference on the transaction; never mark money moved without evidence.",
            "Commit local state and the idempotency record atomically; use an outbox if the provider call must be separate.",
            "Reconcile daily: provider charges against ledger entries by reference, and investigate every difference.",
            "Keep an audit trail: who, what, when, and the redacted provider payload.",
            "Expose balances as a derived view, not as a mutable column you trust.",
        ],
        "tradeoffs": [
            "Consistency vs availability: a balance check must see the latest committed entries; a payment is not the place for read-your-own-writes eventually.",
            "Synchronous provider call vs outbox: sync is simpler but a timeout leaves ambiguity; the outbox is more moving parts but recoverable.",
            "Idempotency storage vs cost: keep keys long enough to cover retries and the provider's window, not forever.",
            "Append-only ledger vs mutation: history is auditable but grows; snapshot balances periodically.",
            "Reserve funds vs charge later: a hold prevents overspend but needs expiry and release paths.",
            "Reconciliation frequency vs cost: more often catches drift sooner, but provider APIs have rate limits.",
        ],
        "architecture": [
            "client -> payment API (idempotency key) -> transaction service",
            "ledger: accounts + append-only entries (sum zero per transaction)",
            "provider adapter: charge/refund with the provider idempotency key -> provider reference",
            "outbox -> worker -> provider; retries reuse the key",
            "reconciliation job: provider settlement vs ledger by reference",
            "audit log: request, decision, redacted provider payload, actor",
        ],
        "worked_example": (
            "The demo shows 0.1 + 0.2 printing 0.30000000000000004 and a loop of ten 0.1 additions "
            "ending at 0.9999999999999999, while integer paise add exactly. It then charges 4999 "
            "with an idempotency key: the provider records ch_1 and the response is lost. The "
            "retry with the same key returns ch_1 instead of charging again - one provider charge, "
            "two calls. The ledger posts txn-1 once and the second post is a replay. Reconciliation "
            "finds a provider charge ch_9 of 1299 with no ledger entry, reports the 1299 delta, and "
            "the delta closes to zero after the correcting entry."
        ),
        "skeleton": """@dataclass(frozen=True)
class Entry:
    account: str
    amount: int  # minor units, signed

class Ledger:
    def post(self, key, txn, entries):
        # TODO: replay if the key was seen
        # TODO: reject entries that do not sum to zero
        ...

# TODO: simulate a provider that charges and then times out
# TODO: retry with the same key and show one charge
# TODO: reconcile the provider against the ledger""",
        "implementation": """from dataclasses import dataclass


@dataclass(frozen=True)
class Entry:
    account: str
    amount: int  # minor units (paise); every transaction sums to zero


class Ledger:
    def __init__(self):
        self.entries = []
        self.keys = {}

    def post(self, key, txn, entries):
        if key in self.keys:
            return f"replay {self.keys[key]}"
        if sum(entry.amount for entry in entries) != 0:
            raise ValueError("unbalanced transaction")
        self.entries.extend(entries)
        self.keys[key] = txn
        return f"posted {txn}"

    def balance(self, account):
        return sum(e.amount for e in self.entries if e.account == account)

    def invariant(self):
        return sum(e.amount for e in self.entries)


class Provider:
    \"\"\"Idempotent charge endpoint: the same key never charges twice.\"\"\"

    def __init__(self):
        self.charges = {}
        self.calls = 0

    def charge(self, key, amount):
        self.calls += 1
        if key in self.charges:
            return f"replay {self.charges[key][0]}"
        charge_id = f"ch_{len(self.charges) + 1}"
        self.charges[key] = (charge_id, amount)
        raise TimeoutError(f"response lost after charging {charge_id}")


print("-- money as float --")
print("0.1 + 0.2 =", 0.1 + 0.2, "equal to 0.3?", 0.1 + 0.2 == 0.3)
total = 0.0
for _ in range(10):
    total += 0.1
print("ten additions of 0.1 =", total)
print("10 + 20 paise =", 10 + 20, "(exact integers)")

print("-- charge with a lost response --")
provider = Provider()
ledger = Ledger()
key = "order-77"
for attempt in (1, 2):
    try:
        print(f"attempt {attempt}:", provider.charge(key, 4999))
    except TimeoutError as exc:
        print(f"attempt {attempt}: timeout: {exc}")
print("provider charges:", len(provider.charges), "total:", sum(a for _, a in provider.charges.values()), "calls:", provider.calls)

entries = [Entry("user:42", -4999), Entry("merchant:7", 4799), Entry("fees", 200)]
print("ledger:", ledger.post(key, "txn-1", entries))
print("ledger:", ledger.post(key, "txn-1", entries))
print("ledger invariant (sum of all entries):", ledger.invariant())

print("-- reconciliation --")
provider_charges = {"ch_1": 4999, "ch_9": 1299}
ledger_refs = {"ch_1"}  # provider reference booked with txn-1
ledger_total = ledger.balance("merchant:7") + ledger.balance("fees")
print(f"provider {sum(provider_charges.values())} vs ledger {ledger_total} -> delta {sum(provider_charges.values()) - ledger_total}")
print("missing in ledger:", sorted(set(provider_charges) - ledger_refs))
print("missing at provider:", sorted(ledger_refs - set(provider_charges)))
ledger.post("ch_9", "txn-9", [Entry("user:99", -1299), Entry("merchant:7", 1299)])
ledger_refs.add("ch_9")
ledger_total = ledger.balance("merchant:7") + ledger.balance("fees")
print(f"after posting ch_9: delta {sum(provider_charges.values()) - ledger_total}")""",
        "line_notes": [
            "Every Entry is signed and each transaction must sum to zero - the ledger invariant.",
            "post() checks the idempotency key first: a replay returns the original transaction.",
            "The provider stores charges by key, so the retry is a replay rather than a second charge.",
            "The TimeoutError is raised after the provider recorded the charge: the worst case, not the easy one.",
            "Reconciliation compares provider references, not amounts alone - a matching amount can still be the wrong charge.",
            "The float loop is the class of bug that integer minor units prevent.",
        ],
        "expected_output": """-- money as float --
0.1 + 0.2 = 0.30000000000000004 equal to 0.3? False
ten additions of 0.1 = 0.9999999999999999
10 + 20 paise = 30 (exact integers)
-- charge with a lost response --
attempt 1: timeout: response lost after charging ch_1
attempt 2: replay ch_1
provider charges: 1 total: 4999 calls: 2
ledger: posted txn-1
ledger: replay txn-1
ledger invariant (sum of all entries): 0
-- reconciliation --
provider 6298 vs ledger 4999 -> delta 1299
missing in ledger: ['ch_9']
missing at provider: []
after posting ch_9: delta 0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A customer is charged twice for one order. Start from the provider dashboard: are "
            "there two distinct charge ids or one? If two, the client sent two different "
            "idempotency keys (or none) - check the API logs per attempt. If one, the provider is "
            "fine and the ledger has a duplicate entry - check the unique constraint on the "
            "provider reference. The usual root causes: a fresh key per retry, the key stored "
            "after the charge instead of with it, an at-least-once queue delivering the request "
            "twice without dedupe, or a timeout treated as a failure. Fix: one key per client "
            "operation, persisted before the first attempt, and the key + entries + provider "
            "reference written in one transaction. Then reconcile the affected orders and refund "
            "the duplicate with its own audit trail - never delete ledger rows."
        ),
        "followups": [
            {
                "q": "Why double-entry instead of a balance column?",
                "a": "Every movement has a counterpart, so the sum of all entries is always zero and a missing or duplicated entry is detectable. A mutable balance column can drift silently and has no history. The ledger is the source of truth and balances are derived views.",
            },
            {
                "q": "Where exactly should the idempotency key be stored?",
                "a": "In the same database transaction as the side effect, with a unique constraint on the key, so a retry either sees the stored result or its insert conflicts. If the external call must be separate, use an outbox record keyed the same way and let the worker finish it.",
            },
            {
                "q": "A provider times out - did the charge happen?",
                "a": "You do not know. Retry with the same idempotency key: the provider returns the original result if it did charge. Never assume failure and never generate a new key. If the provider has no idempotency support, reconcile by an order reference before retrying.",
            },
            {
                "q": "How do you handle refunds and partial captures?",
                "a": "As new ledger transactions against the original charge, never edits. The provider reference links them, and reconciliation matches the net. Partial captures need the authorised, captured and refunded amounts tracked separately so the remaining amount is explicit.",
            },
            {
                "q": "Why is reconciliation not optional?",
                "a": "The ledger only knows what it recorded. Provider fees, failed writes, out-of-band refunds and retries create differences that only a comparison with the provider can find. A daily delta with an owner and an explanation for each item is the control; an unexplained delta is a bug or fraud.",
            },
        ],
        "spoken_answer": (
            "I treat payments as a correctness system. Money is integer minor units, never "
            "float, and every movement is a balanced double-entry transaction in an append-only "
            "ledger. Every mutating call takes an idempotency key that is stored in the same "
            "transaction as the entries, and the provider call uses its own key: if the response "
            "is lost I retry with the same key and get the original result instead of a second "
            "charge. I never mark money moved without provider evidence, and I reconcile the "
            "provider settlement against the ledger by reference every day. The demo shows a "
            "timeout followed by a replay - one charge, two calls - and a reconciliation delta "
            "that closes after the missing entry is posted. In this repo there is no payment "
            "code, but the application state machine and its approval dedupe follow the same "
            "invariants."
        ),
        "project_drill": [
            {
                "q": "This repo has no payments code. The closest correctness-critical flow is the application state machine in app/tracking/service.py. How is a status transition like a ledger entry?",
                "a": "Both are append-only records of state changes with an audit trail: transition() validates against TRANSITIONS, appends to status_history and writes an ApplicationLog row. The current status is a derived view of the history. A ledger is the same shape with a stricter invariant - every transaction sums to zero.",
            },
            {
                "q": "record_submission refuses to mark an application submitted without confirmation evidence. Why is that a payments-style invariant?",
                "a": "It refuses to record an external side effect without evidence. In payments you reconcile with the provider instead of trusting your own request log; here the confirmation reference or page text is the evidence. Marking submitted on a click alone would be the equivalent of recording a charge you never confirmed.",
            },
            {
                "q": "request_approval dedupes pending approvals by (application, kind, field). What is the payment analogue?",
                "a": "An idempotency key scoped to the business operation: a retried request must not create a second pending approval, just as a retried charge must not create a second charge. The subtlety is the key's scope - two different questions about the same application are different operations and must not collapse.",
            },
            {
                "q": "SearchRun.salary_min is a Float in app/db/models.py. Why is that a smell for money?",
                "a": "Binary floats cannot represent most decimal amounts exactly, so comparisons and sums drift. It is a filter bound rather than a balance, so the risk is smaller, but the type is still wrong for money: store minor units as an integer, or a Decimal if the database supports it.",
            },
            {
                "q": "How would you add an idempotency key to POST /jobs/{job_id}/approve in app/api/routes.py?",
                "a": "Accept a client key, store it with the decision in a row with a unique constraint, and return the stored result on replay. The approval status change and the key insert must be one transaction; otherwise a crash between them either loses the decision or allows a duplicate. The same pattern as a charge endpoint, with an approval instead of money.",
            },
        ],
        "exercise": (
            "Run the ledger unchanged. Then remove the idempotency check in Ledger.post and "
            "re-run: which lines change? Add a deliberately unbalanced transaction and confirm "
            "it raises instead of posting. Finally, add a provider charge that differs by one "
            "paisa from its ledger entry and decide whether reconciliation should match it."
        ),
        "common_errors": [
            "Storing money as float.",
            "Generating a new idempotency key on retry.",
            "Marking a payment successful without provider evidence.",
            "Mutating ledger rows instead of appending corrections.",
            "Trusting the request log instead of reconciling with the provider.",
            "Posting the ledger entry and the provider reference in separate transactions.",
        ],
        "modifications": [
            "Add a refund transaction and reconcile the net.",
            "Simulate a unique constraint: a second post with the same key but different entries must not apply.",
            "Add a fee split and check the invariant after every transaction.",
            "Add a settlement file with a duplicate charge id and decide how reconciliation reports it.",
        ],
        "challenge": (
            "Design the payment flow for a paid feature of this job agent (say, priority "
            "applications): the ledger accounts, the idempotent charge endpoint, the provider "
            "retry path, the reconciliation report and the audit trail. Then list the three "
            "failures you would test first."
        ),
        "interview": [
            {"q": "Design a payment system: what are the core components and invariants?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you make a charge retry safe?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why not use a float for money, and what do you use instead?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "mlops-llm-observability": {
        "depth": "full",
        "intro": (
            "In one sentence: an LLM request is a chain of steps, and observability means recording "
            "each step - prompt, output, tokens, latency, cost, error - so a wrong answer can be "
            "attributed to retrieval, the model, a tool or the parser. This lesson instruments a "
            "RAG request, redacts what must not be stored, aggregates by prompt version and finds "
            "a p95 regression."
        ),
        "what": (
            "LLM observability is tracing plus evaluation plus cost accounting for model "
            "applications. Each request is a trace: retrieval spans, model spans, tool spans and "
            "parsing spans, each with inputs, outputs, token counts, latency, status and "
            "attributes. Aggregates group by prompt version, model, feature and user segment. "
            "Samples are kept for offline evaluation. Redaction protects PII and secrets before "
            "anything is stored."
        ),
        "why": (
            "Because a bad answer is not one bug. It can be retrieval returning the wrong chunk, a "
            "prompt regression, a model change, a tool error or a parser dropping a field. Without "
            "per-step spans and versions you cannot tell which, and you end up blaming the model by "
            "default. Token and latency per step are also the cost model: one expensive feature "
            "can dominate the bill while the average looks fine."
        ),
        "where": [
            "Debugging a wrong answer from a RAG assistant",
            "Cost attribution per product feature",
            "Comparing prompt v12 with v13 before shipping",
            "Detecting a model or provider regression",
            "Auditing tool calls for failures",
            "Keeping redacted samples for an eval set",
        ],
        "how": [
            "Generate one request id and propagate it through retrieval, model, tool and parse calls.",
            "Wrap each step in a span: name, start/end, status, attributes (model, prompt version, chunk ids), token counts.",
            "Record the outcome (answered, refused, error) and any user feedback.",
            "Redact PII, secrets and full prompts before storage; keep hashes or redacted samples.",
            "Aggregate by prompt version, model and feature: count, p50/p95 latency, tokens, cost, error rate.",
            "Detect regressions by comparing versions on the same eval set, not just production traffic.",
            "Keep error and slow samples for offline review, linked to the trace.",
            "Set retention and access control on the stored traces.",
        ],
        "tradeoffs": [
            "Full prompts vs redacted samples: full prompts debug better and leak more; redact and keep hashes.",
            "Trace everything vs sample: full fidelity is expensive and mostly boring; sample, but always keep errors and slow traces.",
            "More attributes vs cardinality: user id and request id are high-cardinality - keep them in the trace, not in metric labels.",
            "Online vs offline evaluation: online sees the real distribution, offline has ground truth; you need both.",
            "Cost per token vs latency: a bigger model may answer in fewer tokens; measure both.",
            "Storing raw outputs vs derived scores: raw is flexible and risky; derived is safe and loses re-evaluation.",
        ],
        "architecture": [
            "instrumentation: spans around retrieve / llm / tool / parse, with a request id",
            "redaction: PII and secret filters before the storage boundary",
            "store: trace store (spans) + eval store (samples, labels) + metrics",
            "aggregation: group by prompt version, model, feature and segment",
            "evaluation: offline set -> judge or human -> regression gate",
            "dashboards and alerts: p95 latency, error rate, cost and quality per version",
        ],
        "worked_example": (
            "The demo traces one RAG request: retrieve 120 ms, llm 1800 ms with 2100 tokens, "
            "tool.verify 80 ms with an error, parse 40 ms with a retry - 2040 ms and $0.0021 in "
            "total. Storing the attributes shows why redaction is mandatory: the query contains an "
            "email and the prompt contains an email and an API key, both replaced before storage. "
            "Then, over 20 synthetic requests per prompt version, v13 has p95 3700 ms against "
            "v12's 2700 ms - a 37% regression - and costs 9.1% more. Keeping only errors and slow "
            "requests retains 14 samples out of 40 instead of everything."
        ),
        "skeleton": """@dataclass
class Span:
    name: str
    start: int
    end: int
    tokens: int = 0
    status: str = "ok"

# TODO: record a span per retrieve / llm / tool / parse step
# TODO: redact emails and keys before storing attributes
# TODO: aggregate p95 latency and cost per prompt version
# TODO: keep error and slow samples for offline review""",
        "implementation": """import math
import re
import statistics
from dataclasses import dataclass, field


@dataclass
class Span:
    name: str
    start: int
    end: int
    tokens: int = 0
    status: str = "ok"
    attrs: dict = field(default_factory=dict)

    @property
    def latency(self):
        return self.end - self.start

    @property
    def cost_micros(self):
        return self.tokens  # $1 per million tokens = 1 micro-dollar per token


TRACE = [
    Span("retrieve", 0, 120, attrs={"chunks": "5", "query": "contact ada@example.com"}),
    Span("llm", 120, 1920, tokens=2100, attrs={"model": "qwen2.5:3b", "prompt": "user ada@example.com key sk-live-abc123"}),
    Span("tool.verify", 1920, 2000, status="error", attrs={"url": "https://example.test"}),
    Span("parse", 2000, 2040, status="retry"),
]

PATTERNS = [
    (re.compile(r"[\\w.+-]+@[\\w-]+\\.[\\w.]+"), "[EMAIL]"),
    (re.compile(r"\\bsk-[A-Za-z0-9-]+\\b"), "[REDACTED_KEY]"),
    (re.compile(r"\\+?\\d[\\d -]{8,}\\d"), "[PHONE]"),
]


def redact(text):
    for pattern, replacement in PATTERNS:
        text = pattern.sub(replacement, text)
    return text


print("trace r-1 prompt=v12")
for span in TRACE:
    print(
        f"  {span.name:12} {span.start:4}-{span.end:4} {span.latency:5} ms"
        f"  tokens {span.tokens:5}  ${span.cost_micros / 1e6:.4f}  {span.status}"
    )
total = max(s.end for s in TRACE)
print(f"  total {total} ms, {sum(s.tokens for s in TRACE)} tokens, ${sum(s.cost_micros for s in TRACE) / 1e6:.4f}, {sum(s.status == 'error' for s in TRACE)} error")

for span in TRACE:
    for key, value in span.attrs.items():
        print(f"  store {span.name}.{key} = {redact(value)!r}")

print("-- aggregates over 20 requests per prompt version --")
VERSIONS = {
    "v12": ([1800 + i * 50 for i in range(20)], [2000 + (i % 5) * 100 for i in range(20)]),
    "v13": ([1900 + i * 100 for i in range(20)], [2200 + (i % 5) * 100 for i in range(20)]),
}


def p95(values):
    ordered = sorted(values)
    return ordered[math.ceil(0.95 * len(ordered)) - 1]


summary = {}
for version, (latencies, tokens) in VERSIONS.items():
    summary[version] = (p95(latencies), sum(tokens))
    print(
        f"{version}: n={len(latencies)} p50={statistics.median(latencies):.0f} ms"
        f" p95={p95(latencies)} ms cost=${sum(tokens) / 1e6:.4f}"
    )
print(f"p95 regression: {(summary['v13'][0] / summary['v12'][0] - 1) * 100:.1f}%")
print(f"cost regression: {(summary['v13'][1] / summary['v12'][1] - 1) * 100:.1f}%")

kept = []
for version, (latencies, _tokens) in VERSIONS.items():
    for i, latency in enumerate(latencies):
        reasons = []
        if i % 7 == 0:
            reasons.append("error")
        if latency >= 3000:
            reasons.append("slow")
        if reasons:
            kept.append((version, i, latency, "+".join(reasons)))
print("samples kept:", len(kept), "(errors or slow)")
shown = set()
for sample in kept:
    if sample[3] in shown:
        continue
    shown.add(sample[3])
    print("  keep", sample)""",
        "line_notes": [
            "Each span records its own start and end, so latency per step comes from intervals, not from log order.",
            "cost_micros is integer micro-dollars - one per token at $1 per million - so totals do not drift.",
            "Redaction runs at the storage boundary; the in-memory prompt stays intact for in-process debugging only.",
            "p95 uses nearest rank: with 20 samples it is the 19th value, not the maximum - sample size matters.",
            "The version aggregates compare like with like: same request count, different latency and token distributions.",
            "Samples are kept by reason (error, slow), not randomly - tail sampling again.",
        ],
        "expected_output": """trace r-1 prompt=v12
  retrieve        0- 120   120 ms  tokens     0  $0.0000  ok
  llm           120-1920  1800 ms  tokens  2100  $0.0021  ok
  tool.verify  1920-2000    80 ms  tokens     0  $0.0000  error
  parse        2000-2040    40 ms  tokens     0  $0.0000  retry
  total 2040 ms, 2100 tokens, $0.0021, 1 error
  store retrieve.chunks = '5'
  store retrieve.query = 'contact [EMAIL]'
  store llm.model = 'qwen2.5:3b'
  store llm.prompt = 'user [EMAIL] key [REDACTED_KEY]'
  store tool.verify.url = 'https://example.test'
-- aggregates over 20 requests per prompt version --
v12: n=20 p50=2275 ms p95=2700 ms cost=$0.0440
v13: n=20 p50=2850 ms p95=3700 ms cost=$0.0480
p95 regression: 37.0%
cost regression: 9.1%
samples kept: 14 (errors or slow)
  keep ('v12', 0, 1800, 'error')
  keep ('v13', 11, 3000, 'slow')
  keep ('v13', 14, 3300, 'error+slow')""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A RAG answer is wrong and slow. The trace, not the logs, separates the causes: "
            "retrieval at 120 ms with 5 chunks is healthy; the llm span at 1.8 s and 2100 tokens is "
            "normal for the model; the tool span is an error and the parse span retried. So the "
            "wrong answer may come from the failed tool, not the model - and the latency is a slow "
            "model plus a retry. Compare the same request across prompt versions: if v13 has the "
            "same retrieval but a higher p95 and a lower eval score, the prompt regressed. If "
            "retrieval recall is low, no prompt can help. Attribute before optimising: a bigger "
            "model would not fix a failed tool call."
        ),
        "followups": [
            {
                "q": "What is the difference between observability and evaluation here?",
                "a": "Observability tells you what happened on real traffic - spans, tokens, errors, latency; evaluation tells you whether the output was good against labels or a judge. Observability finds the suspicious requests, evaluation decides whether a change is an improvement.",
            },
            {
                "q": "Why aggregate by prompt version and not just overall?",
                "a": "Overall metrics mix versions: a regression in v13 can hide behind v12's volume. Per-version comparison is what attributes a change to a prompt, a model or a feature - and it is why the version must be stored on every request.",
            },
            {
                "q": "What should never be stored in a span attribute?",
                "a": "Raw secrets, API keys, passwords, auth headers and full PII. Redact at the boundary, keep hashes or ids for correlation, and set retention and access control. A trace store is a new copy of your data and inherits every obligation the original has.",
            },
            {
                "q": "How do you keep cost down while tracing?",
                "a": "Sample at the edge, keep errors and slow traces at the collector, store token counts and metadata instead of full prompts, aggregate early, and set retention per signal. Cost is an observability design constraint, not an afterthought.",
            },
            {
                "q": "Why is p95 with 20 samples not really p95?",
                "a": "Nearest-rank p95 on 20 points is the 19th value - one sample away from the maximum - so it is highly variable. Percentiles need volume to be stable; report p50 alongside and do not over-read a small-sample p95.",
            },
        ],
        "spoken_answer": (
            "An LLM request is a chain: retrieve, call the model, maybe call a tool, parse the "
            "output. I trace every step with a span - latency, tokens, cost, status, model and "
            "prompt version - propagate one request id, and redact PII and secrets before storing "
            "anything. Then I aggregate by prompt version and segment: p50 and p95 latency, cost, "
            "error rate, and a quality score from an eval set. That separates a retrieval problem "
            "from a prompt regression from a tool failure. I sample hard, but keep every error and "
            "slow trace. In this repo the LLM client keeps only calls and failures counters, and "
            "JobMatchScore stores llm_used and model per job - useful attribution, but no tokens, "
            "latency or prompt version, so per-feature cost and regressions are still invisible."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py keeps calls and failures counters on OllamaClient. What is missing for per-feature cost attribution?",
                "a": "No token counts, no model or prompt-version labels, no per-request span and no latency. The counters reset with the process and cannot be split by feature. You would need each call to emit a span with feature, model, tokens and duration, then aggregate.",
            },
            {
                "q": "JobMatchScore.llm_used and .model are persisted per score in app/db/models.py. Why is that better than a log line?",
                "a": "They are queryable and joinable to the job and profile, survive restarts, and give the model dimension for free - you can ask which model scored what. It is still incomplete: no prompt version, token count or latency, so quality and cost regressions are not attributable.",
            },
            {
                "q": "app/coach/judge.py has provider, model and timeout config and returns normalised points. What would you trace per judge call?",
                "a": "Provider, model, prompt version, input and output tokens, latency, parse failure, verdict counts (correct/wrong/missing) and the question id - with the candidate answer redacted or hashed. That is enough to separate a model change from a prompt change from a parsing bug.",
            },
            {
                "q": "Why is the 'auto' fallback from Ollama to an OpenAI-compatible endpoint an observability problem?",
                "a": "The same request can silently use a different provider and model. If that is not recorded, a quality or latency change cannot be attributed - you will blame the prompt when the model changed. get_judge tries Ollama first and falls back, so the chosen provider must be part of the trace.",
            },
            {
                "q": "ApplicationLog.meta could store raw prompts. What must happen before it does?",
                "a": "Redaction of PII and secrets, a retention policy, and access control - the dashboard already reads personal documents, so logs must not widen the exposure. A hash plus a redacted sample is usually enough; raw prompts only in a controlled, short-lived store.",
            },
        ],
        "exercise": (
            "Run the trace unchanged. Then add a second tool call and recompute the total and "
            "the cost. Remove the redaction and observe what would be stored - write the rule "
            "you would enforce in code review. Finally, set v13 latencies equal to v12 and "
            "confirm the regression disappears."
        ),
        "common_errors": [
            "Logging only the final answer and calling it observability.",
            "Storing raw prompts with PII or keys.",
            "Aggregating across prompt versions and blaming the model.",
            "Using averages for latency instead of percentiles.",
            "Recording a retried parse as a success with no trace of the retry.",
            "No retention or access control on trace storage.",
        ],
        "modifications": [
            "Add a user-segment dimension and compare cost per segment.",
            "Add a judge score per request and correlate it with latency.",
            "Add tail sampling that keeps every error and every trace above 3 s.",
            "Add a model change to v13 and see how attribution becomes ambiguous without a version label.",
        ],
        "challenge": (
            "Instrument this repo's coach judge and job enrichment with a minimal trace model: "
            "request id, provider/model, prompt version, tokens, latency, parse outcome, redacted "
            "input, and a per-version dashboard. Then define which samples you keep and where "
            "redaction happens."
        ),
        "interview": [
            {"q": "How do you debug a wrong answer from an LLM application?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What do you log for an LLM request, and what do you redact?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you decide whether a prompt change is better?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
