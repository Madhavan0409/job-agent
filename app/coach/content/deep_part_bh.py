"""Deep-topic blueprints, batch BH: CI/CD, TLS, authorization, chat design,
end-to-end tests and forms.

Six full-depth entries from the technical tracks. Each follows the
hand-written format: the mechanism, real trade-offs, a runnable example with
its exact output, a debugging case, five answered follow-ups, a spoken answer
and a project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ops-cicd": {
        "depth": "full",
        "intro": (
            "In one sentence: CI turns every change into a tested, immutable artifact, and CD "
            "promotes that exact artifact through environments with gates and a rollback path. "
            "This lesson goes past the definition: stage order, cache correctness, a runnable "
            "pipeline with its exact output, a stale-cache debugging case and the follow-ups an "
            "interviewer will ask."
        ),
        "what": (
            "Continuous integration (CI) is the practice of merging small changes often and proving "
            "each one with automated checks - lint, type-check, unit tests, integration tests, build, "
            "security scan - on a clean machine. Continuous delivery (CD) keeps every green build "
            "releasable; continuous deployment releases it automatically after the gates. The "
            "artifact is the unit of truth: it is built once, identified by a digest, and promoted, "
            "not rebuilt for each environment."
        ),
        "why": (
            "The pipeline is the only place that sees every change on a neutral machine. It removes "
            "'works on my machine', makes the dependency set explicit, produces an audit trail, and "
            "caps the cost of a bad change by catching it before users do. A tested rollback path "
            "turns deployment from a gamble into a reversible operation."
        ),
        "where": [
            "Pull-request checks: lint, types, unit tests",
            "Merge queue and default-branch builds",
            "Release and environment promotion (staging to production)",
            "Scheduled jobs, like this repository's daily run",
            "Infrastructure changes and container image builds",
            "Dependency and secret scanning",
        ],
        "how": [
            "Trigger on pull requests and on the default branch; pin the toolchain version.",
            "Restore caches keyed by every input (lockfile hash, Python version), never by branch name.",
            "Run fast checks first: lint, types, unit tests - fail in minutes.",
            "Run integration tests with real services or faithful fakes; keep them deterministic.",
            "Build once and record the artifact digest.",
            "Scan the artifact: dependencies, secrets, container layers.",
            "Deploy to staging and run smoke or end-to-end tests against it.",
            "Promote the same digest to production behind an approval gate.",
            "Observe, then keep it or roll back to the recorded previous digest.",
        ],
        "tradeoffs": [
            "Speed vs confidence: fast checks give feedback; slow suites give certainty. Run both, in that order.",
            "Cache hit vs correctness: a cache is an optimization and must be safe to miss; a key that ignores an input serves stale results.",
            "Build once vs environment-specific config: keep the artifact identical and inject configuration at deploy time.",
            "All tests vs affected tests: running only what changed is faster but needs a correct dependency graph.",
            "Manual approval vs throughput: approve risky production deploys, automate staging and rollback.",
            "Parallelism vs flakiness: more workers finish sooner but expose shared-state races.",
            "Artifact retention vs storage cost: keep release artifacts and their provenance, prune the rest.",
        ],
        "architecture": [
            "trigger -> checkout -> restore cache -> fast checks -> integration -> build artifact (digest) -> scan -> store",
            "promotion: staging (auto) -> smoke -> approval -> production -> monitor -> keep or rollback",
            "the artifact digest is the id carried by every environment, log line and deploy record",
        ],
        "worked_example": (
            "A change touches app/main.py. The pipeline restores a dependency cache keyed by the "
            "lockfile hash - a hit, so installs take seconds. Unit tests pass. The build produces "
            "digest d1. Staging deploys d1 and the smoke test passes. A production deploy is "
            "requested without approval and is refused, and the log records the block. With "
            "approval, d1 goes to production. A later change builds d2, deploys it, and on-call "
            "rolls back to d1 from the recorded history. Nothing is rebuilt during the rollback."
        ),
        "skeleton": """import hashlib

SOURCE = {"app/main.py": "print('hi')", "app/domain/score.py": "BASE = 60"}
LOCK = "fastapi==0.115 pytest==8.3"


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()[:8]


def source_digest(source):
    # TODO: stable digest over sorted file names and contents
    pass


class Pipeline:
    def __init__(self):
        self.cache = {}
        self.artifact = None
        self.released = {}
        self.log = []

    def stage(self, name, fn, cache_key=None):
        # TODO: return cached value on hit, otherwise run and remember
        pass

    def test(self):
        # TODO: cache key must cover lockfile AND source
        pass

    def build(self):
        # TODO: build once, remember the digest
        pass

    def deploy(self, env, approve):
        # TODO: refuse without approval; record the previous release
        pass

    def rollback(self, env):
        # TODO: restore the previous release
        pass
""",
        "implementation": """import hashlib

SOURCE = {"app/main.py": "print('hi')", "app/domain/score.py": "BASE = 60"}
LOCK = "fastapi==0.115 pytest==8.3"


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()[:8]


def source_digest(source):
    payload = "|".join(f"{name}:{body}" for name, body in sorted(source.items()))
    return digest(payload)


class Pipeline:
    def __init__(self):
        self.cache = {}
        self.artifact = None
        self.released = {}
        self.history = {}
        self.log = []

    def stage(self, name, fn, cache_key=None):
        if cache_key is not None and cache_key in self.cache:
            value = self.cache[cache_key]
            self.log.append(f"{name}: cache hit {value}")
            return value
        value = fn()
        self.log.append(f"{name}: ran {value}")
        if cache_key is not None:
            self.cache[cache_key] = value
        return value

    def test(self):
        key = digest(LOCK + source_digest(SOURCE))
        return self.stage("test", lambda: "42 passed", cache_key=key)

    def build(self):
        key = source_digest(SOURCE)
        self.artifact = self.stage("build", lambda: key, cache_key=key)
        return self.artifact

    def deploy(self, env, approve):
        if self.artifact is None:
            raise RuntimeError("nothing to deploy")
        if not approve:
            self.log.append(f"deploy:{env}: blocked, approval missing")
            return None
        previous = self.released.get(env)
        self.history.setdefault(env, []).append(previous)
        self.released[env] = self.artifact
        self.log.append(f"deploy:{env}: {self.artifact} (previous {previous or 'none'})")
        return self.artifact

    def rollback(self, env):
        history = self.history.get(env) or []
        if not history:
            self.log.append(f"rollback:{env}: nothing to roll back")
            return None
        self.released[env] = history.pop()
        self.log.append(f"rollback:{env}: restored {self.released[env] or 'none'}")
        return self.released[env]


p = Pipeline()
p.test()
p.test()
first = p.build()
p.deploy("staging", approve=True)
p.deploy("prod", approve=False)
p.deploy("prod", approve=True)
SOURCE["app/main.py"] = "print('bye')"
second = p.build()
p.deploy("prod", approve=True)
p.rollback("prod")
print("artifact changed:", first != second)
for line in p.log:
    print(line)""",
        "line_notes": [
            "The cache key is a hash of every input; a key that ignores one serves stale results (see the debugging case).",
            "test() keys on the lockfile and the source digest, so a source change invalidates it.",
            "build() records the digest; deploy() only promotes it and never rebuilds.",
            "deploy() refuses without approval but still logs the attempt - that is what an audit trail needs.",
            "history is a stack per environment, so rollback restores exactly the previous release.",
            "The log is the pipeline's user interface: every cache hit, block and promotion is visible.",
        ],
        "expected_output": """artifact changed: True
test: ran 42 passed
test: cache hit 42 passed
build: ran e4dfb81c
deploy:staging: e4dfb81c (previous none)
deploy:prod: blocked, approval missing
deploy:prod: e4dfb81c (previous none)
build: ran 5786bdf2
deploy:prod: 5786bdf2 (previous e4dfb81c)
rollback:prod: restored e4dfb81c""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The pipeline was green but production broke: the cache key was the branch name, so a "
            "stale environment was restored after requirements changed, and tests ran against old "
            "dependencies. Diagnose by comparing the cache key inputs with the files that affect "
            "install (lockfile, Python version, OS), and print the resolved package versions at the "
            "start of every job. Reproduce with a no-cache run. Fix: key on the lockfile hash plus "
            "the interpreter version, verify after restore (freeze and compare), and add a scheduled "
            "no-cache run. Never share a cache across untrusted branches - a poisoned cache is a "
            "supply-chain attack."
        ),
        "followups": [
            {
                "q": "Why build once and promote instead of rebuilding per environment?",
                "a": "A rebuild can pick different transitive dependencies or toolchain versions, so staging would test a different binary than production ships. Promote by digest and inject configuration at deploy time; then what you tested is exactly what runs.",
            },
            {
                "q": "How do you make a build cache safe?",
                "a": "Key it on every input that affects the output (lockfile, interpreter, OS), make a miss correct and merely slower, and verify after restore. Never share a cache across untrusted branches, because a poisoned cache executes attacker-controlled code in your pipeline.",
            },
            {
                "q": "What belongs in the fast stage?",
                "a": "Anything that fails often and cheaply: lint, type checks, unit tests. Slow integration and end-to-end stages run after, and only where they add signal. Aim for minutes of feedback in the common case.",
            },
            {
                "q": "How do you roll back when a database migration already ran?",
                "a": "Separate schema changes from code with expand/contract: deploy a backwards-compatible schema, then code, then remove old columns later. The old code must still run against the new schema. If it cannot, roll forward with a fix instead of pretending rollback is possible.",
            },
            {
                "q": "What is the difference between continuous delivery and continuous deployment?",
                "a": "Delivery keeps every green build releasable, but a human decides when. Deployment releases automatically after the gates. The pipeline is nearly the same; deployment needs stronger automated verification, faster rollback and better observability, because no human is watching each step.",
            },
        ],
        "spoken_answer": (
            "I treat the pipeline as the product's evidence trail. Every change runs on a clean "
            "machine through fast checks first, then integration tests, and the build produces one "
            "immutable artifact identified by a digest. That digest, not a branch name, is what gets "
            "promoted to staging and then production behind an approval gate, so what was tested is "
            "exactly what ships. Caches are keyed on every input and a cache miss only costs time. "
            "Every deploy records the previous release, so rollback is a promotion of a known-good "
            "digest, not a rebuild. And I keep -Live style flags out of CI: in this repo the daily "
            "script can only submit for real when both the environment and config enable it, and a "
            "CI job must never set those."
        ),
        "project_drill": [
            "Open scripts/run_daily.ps1: it assembles the app.cli run-daily flags, picks .venv Python when present, tees output to a dated log under the local app data directory and exits with the CLI's code. That exit code is the pipeline gate.",
            "Sketch a PR pipeline for this repo: cache pip on a hash of requirements.txt, run the pytest suite in tests/, and only then run the coach smoke script scripts/coach_smoke.py.",
            "Keep -Live out of CI: scripts/run_daily.ps1 states that -Live only matters when AGENT_LIVE_SUBMIT=1 and config/sources.yaml enables live submit. A CI job must never set either.",
            "Read docs/TEST_RESULTS.md and turn its contents into a published test-report artifact instead of a file humans forget to update.",
            "Add a rollback rehearsal: tag the previous release, redeploy it, and write down the exact commands. A rollback path that has never been executed is a hope, not a plan.",
        ],
        "exercise": (
            "Add a deployment-window gate: production deploys are blocked outside 10:00-18:00 IST "
            "unless a --force flag is passed, and a forced deploy records who bypassed the window. "
            "Prove both paths in the pipeline log."
        ),
        "common_errors": [
            "Caching by branch name, or by lockfile only, so a dependency change reuses stale packages.",
            "Rebuilding the artifact inside the deploy job.",
            "Deploying on every branch push instead of on a gated main branch.",
            "Using mutable 'latest' tags instead of an immutable digest.",
            "Tests that depend on order or on a shared database and pass only on the developer machine.",
            "No rollback rehearsal; the first rollback happens during an incident.",
            "Treating a green pipeline as proof of correctness rather than as evidence.",
        ],
        "modifications": [
            "Add a nightly no-cache run that would have caught the stale-cache bug.",
            "Make deploy() take an approver and print it in the log.",
            "Add a canary step: release to 10% and require a flat error rate before promoting.",
            "Persist the pipeline log as artifact metadata so a deploy can be audited by digest.",
            "Fail the build when the frozen dependency list differs from the lockfile after install.",
        ],
        "challenge": (
            "Design a pipeline for a repo whose full test run takes 40 minutes. Get pull-request "
            "feedback under five minutes without letting the slow tests stop being merge-blocking."
        ),
        "interview": [
            {"q": "Walk me through your CI/CD pipeline.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you roll back a bad deploy when a migration already ran?", "company": "Razorpay", "evidence": "COMMON PATTERN"},
            {"q": "What do you cache in CI and how do you know it is safe?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sec-tls": {
        "depth": "full",
        "intro": (
            "In one sentence: TLS gives a connection three guarantees - the server is who its "
            "certificate says, nobody on the path can read the bytes, and nobody can change them "
            "unnoticed. This lesson goes past the padlock: the chain of trust, the validity checks "
            "people forget, a runnable verifier with its exact output, an expiry debugging case and "
            "the follow-ups an interviewer will ask."
        ),
        "what": (
            "TLS (Transport Layer Security) runs above TCP and below the application. A handshake "
            "authenticates the server (optionally the client), negotiates keys, and then every record "
            "is encrypted and integrity-protected with symmetric keys. HTTPS is HTTP over TLS; the "
            "same protocol protects email, databases and service-to-service traffic (mTLS)."
        ),
        "why": (
            "Without it, anyone on the path - cafe Wi-Fi, a transparent proxy, a compromised router - "
            "can read tokens and passwords and modify responses. Certificates also tell the browser it "
            "is talking to the real shop.example, not a DNS-poisoned impostor. Integrity matters as "
            "much as secrecy: an attacker who can flip one byte of a download can change code."
        ),
        "where": [
            "Browsers and HTTPS APIs",
            "Database and cache connections",
            "Internal service-to-service traffic (mTLS)",
            "Email (SMTPS / STARTTLS)",
            "Package downloads and container registries",
            "Webhook delivery",
        ],
        "how": [
            "Client sends ClientHello: versions, cipher suites, SNI hostname.",
            "Server presents its certificate chain (leaf plus intermediates).",
            "Client validates: chain to a trusted root, hostname/SAN match, validity window, key usage, revocation (best effort).",
            "ECDHE establishes a shared secret; the certificate proves the server holds the matching key.",
            "Both sides derive symmetric session keys; Finished messages verify the handshake.",
            "Records are protected with AEAD (AES-GCM or ChaCha20-Poly1305) and sequence numbers against replay.",
            "Later connections resume a session to skip the expensive part.",
            "HTTPS adds HSTS so the browser refuses to downgrade; a proxy terminates TLS at a boundary you control.",
        ],
        "tradeoffs": [
            "Termination at the edge vs end-to-end: a proxy sees plaintext, so its logs and operators join the trust boundary.",
            "Pinning resists a compromised CA but breaks on rotation; keep a backup pin or do not pin casually.",
            "HSTS prevents downgrade but can lock users out if HTTPS breaks; start with a short max-age.",
            "Long-lived certificates fail less but leak longer; short-lived ones need automation.",
            "mTLS authenticates services but adds distribution and rotation work.",
            "Session resumption cuts latency but weakens forward secrecy if misconfigured.",
            "Strict protocol versions are safer but break old clients; measure before dropping them.",
        ],
        "architecture": [
            "browser -> edge proxy (TLS termination, HSTS) -> app on loopback",
            "certificate authority -> leaf certificate + intermediates -> server; client trusts a root store",
            "automation (ACME) renews certificates; expiry monitoring alerts before midnight",
        ],
        "worked_example": (
            "A browser opens https://shop.example. The certificate names shop.example and chains to "
            "a root in the trust store. Signature, hostname and dates all pass, so the page loads. "
            "The certificate expires at midnight; at 00:01 the same request fails with a validity "
            "error - the signature is still fine, but the certificate is no longer valid. Because "
            "HSTS was set, the browser shows the error and does not silently fall back to http, so "
            "the outage is visible instead of a silent downgrade."
        ),
        "skeleton": """import hashlib
import hmac

CA_KEY = b"toy-ca-key"
NOW = 1_800_000_000


def sign(issuer, san, not_before, not_after, key=CA_KEY):
    # TODO: bind issuer, san and validity window with an HMAC
    pass


def matches(host, san):
    # TODO: one-label wildcard rule
    pass


def verify(cert, host, trusted, now=NOW):
    # TODO: return every failed check as a reason
    pass


class Browser:
    def __init__(self):
        self.hsts = set()

    def get(self, url, cert):
        # TODO: HSTS before the request, then verify
        pass


def client_ip(peer, forwarded=None):
    # TODO: trust X-Forwarded-For only from a loopback proxy
    pass
""",
        "implementation": """import hashlib
import hmac

CA_KEY = b"toy-ca-key"
NOW = 1_800_000_000


def sign(issuer, san, not_before, not_after, key=CA_KEY):
    body = f"{issuer}|{san}|{not_before}|{not_after}"
    tag = hmac.new(key, body.encode(), hashlib.sha256).hexdigest()[:10]
    return {"issuer": issuer, "san": san, "not_before": not_before,
            "not_after": not_after, "sig": tag}


def matches(host, san):
    if san.startswith("*."):
        suffix = san[1:]
        prefix = host[:-len(suffix)] if host.endswith(suffix) else ""
        return bool(prefix) and "." not in prefix
    return host == san


def verify(cert, host, trusted, now=NOW):
    reasons = []
    body = f"{cert['issuer']}|{cert['san']}|{cert['not_before']}|{cert['not_after']}"
    expected = hmac.new(CA_KEY, body.encode(), hashlib.sha256).hexdigest()[:10]
    if not hmac.compare_digest(expected, cert["sig"]):
        reasons.append("bad signature")
    if cert["issuer"] not in trusted:
        reasons.append("issuer not trusted")
    if not cert["not_before"] <= now <= cert["not_after"]:
        reasons.append("outside validity window")
    if not matches(host, cert["san"]):
        reasons.append(f"hostname {host} != {cert['san']}")
    return reasons


class Browser:
    def __init__(self):
        self.hsts = set()

    def get(self, url, cert):
        scheme, _, rest = url.partition("://")
        host = rest.split("/")[0]
        if scheme == "http" and host in self.hsts:
            return f"blocked: {host} is HSTS-only; upgrade to https"
        if scheme == "http":
            return f"plain http to {host}: no encryption"
        reasons = verify(cert, host, {"Toy Root CA"})
        if reasons:
            return f"TLS failed for {host}: {', '.join(reasons)}"
        return f"200 OK over TLS from {host}"


def client_ip(peer, forwarded=None):
    if peer in {"127.0.0.1", "::1"} and forwarded:
        return forwarded.split(",")[0].strip()
    return peer


good = sign("Toy Root CA", "shop.example", NOW - 60, NOW + 60)
wildcard = sign("Toy Root CA", "*.shop.example", NOW - 60, NOW + 60)
expired = sign("Toy Root CA", "shop.example", NOW - 120, NOW - 60)
wrong_host = sign("Toy Root CA", "other.example", NOW - 60, NOW + 60)
rogue = sign("Evil CA", "shop.example", NOW - 60, NOW + 60)
tampered = dict(good, san="evil.example")

b = Browser()
print(b.get("http://shop.example", good))
print(b.get("https://shop.example", good))
b.hsts.add("shop.example")
print(b.get("http://shop.example", good))
print(b.get("https://api.shop.example", wildcard))
print(b.get("https://shop.example", expired))
print(b.get("https://shop.example", wrong_host))
print(b.get("https://shop.example", rogue))
print(b.get("https://shop.example", tampered))
print(client_ip("127.0.0.1", "203.0.113.9, 10.0.0.2"))
print(client_ip("203.0.113.50", "1.2.3.4"))""",
        "line_notes": [
            "sign() binds issuer, SAN and validity window with an HMAC; real TLS uses a public-key signature over the certificate.",
            "verify() checks signature, issuer, window and hostname separately, so the failure reason is precise.",
            "matches() implements one-label wildcards: *.shop.example matches api.shop.example, not shop.example or a.b.shop.example.",
            "HSTS is enforced before any request; a plain http request to an HSTS host never leaves the browser.",
            "client_ip() trusts X-Forwarded-For only from a loopback proxy; otherwise any client could spoof its address.",
            "All checks must pass; the order only affects diagnostics, not security.",
        ],
        "expected_output": """plain http to shop.example: no encryption
200 OK over TLS from shop.example
blocked: shop.example is HSTS-only; upgrade to https
200 OK over TLS from api.shop.example
TLS failed for shop.example: outside validity window
TLS failed for shop.example: hostname shop.example != other.example
TLS failed for shop.example: issuer not trusted
TLS failed for shop.example: bad signature, hostname shop.example != evil.example
203.0.113.9
203.0.113.50""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Users report certificate errors on one machine and only for api.shop.example. The "
            "certificate works in other browsers. Check, in order: does the SAN include the API "
            "hostname or only the apex? Is the intermediate included in the chain (some clients "
            "fetch it, some do not)? Is the machine's clock wrong - expiry is just a date comparison "
            "with the local clock? Is a corporate proxy substituting its own root, trusted on "
            "managed machines but not this one? Diagnose with a TLS client that prints the chain and "
            "the verification result. Fix the missing intermediate or SAN; never 'fix' it by "
            "disabling verification."
        ),
        "followups": [
            {
                "q": "What exactly does a certificate prove?",
                "a": "That the holder of the private key matching the certificate's public key was authenticated by the issuer, and that the issuer asserts the binding to the names in the SAN. It does not prove the site is honest or bug-free.",
            },
            {
                "q": "Why is HSTS needed if users type https?",
                "a": "Because the first request can be http: users type a bare domain, or follow an http link. HSTS tells the browser to upgrade and refuse downgrade for future requests. It only takes effect after one successful HTTPS response, which is why preload lists exist.",
            },
            {
                "q": "Does TLS use symmetric or asymmetric encryption?",
                "a": "Both. Asymmetric cryptography (certificates, ECDHE signatures) authenticates the server and agrees on a key; the bulk data is encrypted with symmetric AEAD keys derived from that. Asymmetric operations are slow and size-limited.",
            },
            {
                "q": "What is mTLS and when would you use it?",
                "a": "The client also presents a certificate, so both ends authenticate. It is useful for service-to-service traffic inside a mesh or for B2B APIs. The costs are distribution, rotation and revocation; it complements authorization, it does not replace it.",
            },
            {
                "q": "Is HTTPS enough to secure my web app?",
                "a": "No. It protects the transport. It does not stop XSS, broken authorization, injection or a leaked secret. The padlock says the connection is private and the server is who it claims; it says nothing about the application.",
            },
        ],
        "spoken_answer": (
            "TLS gives confidentiality, integrity and server authentication on the wire. The "
            "handshake presents a certificate chain, and the client checks four things that people "
            "often collapse into one: the signature chains to a trusted root, the hostname is in the "
            "SAN, the dates are valid, and the issuer is trusted. Then ECDHE agrees on a key and the "
            "records are protected with symmetric AEAD. In practice I terminate TLS at a proxy I "
            "control, set HSTS, and never trust forwarded headers except from that proxy. I also "
            "treat HTTPS as transport security only: authorization, XSS and injection are separate "
            "problems. When a certificate fails for one user, I check SAN, intermediates, clock and "
            "proxy root before touching anything."
        ),
        "project_drill": [
            "Read docs/SECURITY.md sections 1, 9 and 10: the dashboard binds 127.0.0.1, non-loopback clients get 403 unless ALLOW_REMOTE_UI=1, and there is no login. TLS is therefore a proxy concern and loopback is the app's own boundary.",
            "Grep app/api/main.py and app/server.py for host and forwarded-header handling. Write down which address the app trusts and what it does with X-Forwarded-For - do not assume it trusts it.",
            "Design the deployment: a reverse proxy terminates TLS with HSTS and forwards to 127.0.0.1:8077 while the app keeps rejecting non-loopback peers. Draw where plaintext exists at each hop.",
            "Add a test in tests/test_api.py that sends a spoofed X-Forwarded-For from a non-loopback client and asserts the header does not grant remote access.",
            "Read .env.example (never real values) and explain why APP_SECRET_KEY is not a TLS key: one signs app-level state, the other binds a hostname to a public key.",
        ],
        "exercise": (
            "Implement the trust boundary for this dashboard: TLS at a reverse proxy with HSTS, the "
            "app bound to loopback, ALLOW_REMOTE_UI off. List every place a client IP is read and "
            "prove each one cannot be spoofed."
        ),
        "common_errors": [
            "Checking only the padlock instead of the hostname and chain.",
            "Disabling certificate verification to make an error go away.",
            "Missing intermediate certificate: works in one browser, fails in another.",
            "Trusting X-Forwarded-For from any peer.",
            "Pinning without a backup pin, so rotation bricks the app.",
            "Setting a long HSTS max-age before every subdomain is reliably HTTPS.",
            "Believing HTTPS secures the application itself (authorization, XSS, injection remain).",
        ],
        "modifications": [
            "Add wildcard tests, including a.b.shop.example, which must fail.",
            "Add revocation: a set of revoked serial numbers checked in verify().",
            "Print days remaining in the validity window.",
            "Enforce HSTS upgrade before the request, never after.",
            "Return all failure reasons rather than the first, for better diagnostics.",
        ],
        "challenge": (
            "Design certificate rotation for 200 internal services using mTLS, zero downtime and "
            "24-hour certificate lifetimes."
        ),
        "interview": [
            {"q": "What happens between typing https:// and the first byte?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you debug a certificate error only one user sees?", "company": "Zoho", "evidence": "COMMON PATTERN"},
            {"q": "Where do you terminate TLS and what does that imply for trust?", "company": "Razorpay", "evidence": "COMMON PATTERN"},
        ],
    },
    "sec-authz": {
        "depth": "full",
        "intro": (
            "In one sentence: authentication says who you are; authorization decides, for every "
            "request, whether this actor may do this action on this resource - and the default must "
            "be no. This lesson goes past the definition: RBAC versus ABAC versus ReBAC, the "
            "object-level checks that stop IDOR, a runnable policy engine with its exact output, a "
            "privilege-escalation debugging case and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Authorization is the enforcement of access policy. A request has an actor (user or "
            "service), an action (read, update, delete, share) and a resource (a document, an "
            "organization, an endpoint). A policy maps that triple to allow or deny. It is enforced "
            "server-side at every entry point, not in the UI."
        ),
        "why": (
            "Broken access control is the top web risk because it is easy to get subtly wrong: a role "
            "check without an ownership check lets any logged-in user read someone else's data by "
            "changing an id (IDOR). Getting it right protects user data, limits the blast radius of a "
            "compromised account, and implements least privilege."
        ),
        "where": [
            "API endpoints and admin dashboards",
            "Document and file access",
            "Multi-tenant SaaS data",
            "Internal tools and support consoles",
            "Database row-level security",
            "Cloud IAM policies",
        ],
        "how": [
            "Authenticate the actor and attach a trusted identity to the request.",
            "Load the resource by id, server-side.",
            "Evaluate the policy for (actor, action, resource); deny by default.",
            "Enforce at one choke point (dependency or middleware), and filter in queries too.",
            "Return 403 when authenticated but forbidden; 404 when existence itself is sensitive.",
            "Log the decision with actor, action, resource and reason.",
            "Test the matrix: each role x action x ownership, including negative cases.",
            "Review admin overrides: they should be scoped and audited, not an early global return.",
        ],
        "tradeoffs": [
            "RBAC is simple but roles explode; ABAC is expressive but harder to reason about; ReBAC fits sharing but needs a graph.",
            "A central policy engine is consistent but adds a service and latency; inline checks are fast but easy to forget.",
            "Deny-by-default is safe but slows new features until someone writes the rule.",
            "403 is honest; 404 hides existence. Choose per resource sensitivity.",
            "Coarse roles are opaque; fine-grained permissions are many rows to manage.",
            "Database row security is defense in depth but can surprise ORM queries.",
            "A global admin bypass is convenient and dangerous; scope it by tenant and log it.",
        ],
        "architecture": [
            "request -> authenticate -> load resource -> policy decision point -> allow or deny -> handler",
            "policy store (roles, relationships, attributes) plus an audit log of decisions",
            "tests as a matrix over actors x actions x resources",
        ],
        "worked_example": (
            "doc-1 is private and owned by alice; doc-2 is public and owned by bob; carol is an admin "
            "of the acme org; dave is a viewer. bob can read doc-2 because it is public, but not "
            "doc-1 because he is neither owner nor admin. carol can delete doc-1 because she is an "
            "admin of its org, but not doc-3, which belongs to globex. dave cannot update anything "
            "because viewers cannot write. A request to 'publish' is denied because no rule exists: "
            "deny by default."
        ),
        "skeleton": """DOCS = {
    "doc-1": {"owner": "alice", "visibility": "private", "org": "acme"},
    "doc-2": {"owner": "bob", "visibility": "public", "org": "acme"},
    "doc-3": {"owner": "alice", "visibility": "private", "org": "globex"},
}
ACTORS = {
    "alice": {"role": "member", "orgs": {"acme"}},
    "bob": {"role": "member", "orgs": {"acme"}},
    "carol": {"role": "admin", "orgs": {"acme"}},
    "dave": {"role": "viewer", "orgs": {"acme"}},
}

RULES = {
    # TODO: one predicate per action, deny by default
}


def authorize(actor_id, action, doc_id):
    # TODO: load, find rule, explain the decision
    pass
""",
        "implementation": """DOCS = {
    "doc-1": {"owner": "alice", "visibility": "private", "org": "acme"},
    "doc-2": {"owner": "bob", "visibility": "public", "org": "acme"},
    "doc-3": {"owner": "alice", "visibility": "private", "org": "globex"},
}
ACTORS = {
    "alice": {"id": "alice", "role": "member", "orgs": {"acme"}},
    "bob": {"id": "bob", "role": "member", "orgs": {"acme"}},
    "carol": {"id": "carol", "role": "admin", "orgs": {"acme"}},
    "dave": {"id": "dave", "role": "viewer", "orgs": {"acme"}},
}

RULES = {
    "read": lambda a, d: d["visibility"] == "public"
    or d["owner"] == a["id"]
    or (a["role"] == "admin" and d["org"] in a["orgs"]),
    "update": lambda a, d: d["owner"] == a["id"] and a["role"] != "viewer",
    "delete": lambda a, d: d["owner"] == a["id"]
    or (a["role"] == "admin" and d["org"] in a["orgs"]),
    "share": lambda a, d: d["owner"] == a["id"],
}


def authorize(actor_id, action, doc_id):
    actor = ACTORS[actor_id]
    doc = DOCS[doc_id]
    rule = RULES.get(action)
    if rule is None:
        return "deny (no rule: default deny)"
    if not rule(actor, doc):
        return "deny"
    if action in {"update", "delete", "share"} and doc["owner"] != actor["id"]:
        return "allow (admin override)"
    return "allow"


for actor, action, doc in [
    ("alice", "read", "doc-1"),
    ("bob", "read", "doc-1"),
    ("bob", "read", "doc-2"),
    ("bob", "delete", "doc-1"),
    ("carol", "delete", "doc-1"),
    ("carol", "delete", "doc-3"),
    ("dave", "update", "doc-2"),
    ("alice", "share", "doc-1"),
    ("alice", "publish", "doc-1"),
]:
    print(f"{actor} {action} {doc}: {authorize(actor, action, doc)}")

print("naive bob delete doc-1:", "allow" if ACTORS["bob"]["role"] in {"member", "admin"} else "deny")""",
        "line_notes": [
            "Rules are keyed by action and default-deny when absent: a new action is closed until someone opens it.",
            "Ownership is checked against the loaded resource, never against a client-supplied owner field.",
            "Admin is scoped by org, not global; a global admin flag is how one tenant reads another.",
            "The naive check at the end trusts the role alone - exactly the IDOR bug.",
            "Returning a reason string makes the audit log and the tests readable.",
        ],
        "expected_output": """alice read doc-1: allow
bob read doc-1: deny
bob read doc-2: allow
bob delete doc-1: deny
carol delete doc-1: allow (admin override)
carol delete doc-3: deny
dave update doc-2: deny
alice share doc-1: allow
alice publish doc-1: deny (no rule: default deny)
naive bob delete doc-1: allow""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A support engineer opens a customer's invoice by editing the URL from /invoices/1041 to "
            "/invoices/1042. The endpoint checks `if user.role in ('member', 'admin')` and loads the "
            "invoice by id - authentication without authorization. Diagnose by writing the failing "
            "test first (bob GETs alice's invoice and expects 403 or 404), then grepping every "
            "handler that takes an id for a role-only check. Fix: load the invoice, assert the tenant "
            "matches and, for sensitive actions, ownership; centralise it in a dependency; add the "
            "matrix test. Also check list endpoints - filtering is the other half of the same bug."
        ),
        "followups": [
            {
                "q": "RBAC, ABAC or ReBAC - how do you choose?",
                "a": "Start with RBAC if roles are few and stable. Move to ABAC when decisions depend on attributes (tenant, clearance, time, resource state). Use ReBAC when sharing is a graph (owner, team, folder inheritance). Most real systems mix: roles for coarse capability, relationships for per-resource access.",
            },
            {
                "q": "Why is hiding a button in the UI not authorization?",
                "a": "Because the UI is client-controlled: anyone can replay the request with curl or edit the JavaScript. The server must enforce every action on every request; the UI only makes the allowed path pleasant.",
            },
            {
                "q": "When do you return 403 instead of 404?",
                "a": "403 says 'you may not', which is fine when the resource's existence is already public to the caller (a shared org, an admin console). 404 is safer when existence itself leaks information (another tenant's invoice id). Be consistent per resource and document the choice.",
            },
            {
                "q": "How do you handle admin access?",
                "a": "Make it explicit and scoped: an admin of an org, with the org checked on every resource, and every action logged. Avoid `if is_admin: return True` at the top of a handler, which silently crosses tenants and is impossible to audit.",
            },
            {
                "q": "How do you test authorization?",
                "a": "Build a matrix of actors x actions x resources with expected decisions, including negative cases, and run it against the policy and the HTTP layer. Test list endpoints for leaked rows, and test that a resource id from another tenant yields 403/404 rather than data.",
            },
        ],
        "spoken_answer": (
            "Authorization is a decision about a triple: who, what action, on which resource. I "
            "authenticate first, then load the resource server-side and evaluate a policy that is "
            "deny-by-default. Ownership and tenant checks happen against the loaded row, never "
            "against ids sent by the client - that is what prevents IDOR. I enforce it in one choke "
            "point but also filter in queries, because list endpoints leak too. Admin bypasses are "
            "scoped and audited, not global. And I test the matrix, especially the denials, because "
            "the happy path is the only part that ever gets tested by accident."
        ),
        "project_drill": [
            "Read app/apply/policy.py: policy_for() does a longest-suffix domain match, decide_workflow() returns manual, assisted or automated, and localhost is the only exemption from the live-submit gates. This is authorization for an action (submit), not just authentication.",
            "Read app/domain/eligibility.py: a missing fact becomes UNKNOWN, never PASS; a FAIL wins over insufficient information; preference mismatches are NOTE and non-blocking. Compare it with an authorization policy that silently relaxes on missing data - it must not.",
            "Trace decide_workflow for a remote URL with score 91, eligibility eligible and verification verified, first with live submit off and then on. Write the expected decision and reason before running it.",
            "Read tests/test_eligibility.py and tests/test_scoring.py, then add a matrix test: for each policy (manual_only, assisted, automated) x local/remote x live on/off, assert can_submit.",
            "The dashboard has no login and binds loopback: explain why the network is the authorization boundary, and list exactly what breaks if ALLOW_REMOTE_UI=1 is set (docs/SECURITY.md section 9).",
        ],
        "exercise": (
            "Write a policy matrix test for a document service: 4 actors x 4 actions x 3 resources "
            "= 48 cases, each with an expected allow or deny. Then make one rule stricter and watch "
            "exactly the intended cases flip."
        ),
        "common_errors": [
            "Checking the role but not ownership or tenant (IDOR).",
            "Filtering in the UI but not in the API.",
            "Trusting a user or tenant id from the request body.",
            "A global `if admin: allow` that crosses tenants.",
            "Forgetting list endpoints, which leak rows without opening a detail page.",
            "Denying with a 500 or an exception instead of a clean 403/404.",
            "Testing only the happy path (owner can read) and never the negative cases.",
        ],
        "modifications": [
            "Add an org-admin scope and prove a globex admin cannot touch acme documents.",
            "Return a decision object with a reason and log it.",
            "Move the rules to a data file and keep the engine generic.",
            "Add list_docs(actor) that filters in the query and test it against the matrix.",
            "Count denies per actor to spot scanning.",
        ],
        "challenge": (
            "Design sharing for a document app: owners can share with a user, a team, or make it "
            "public; revocation must take effect immediately; an admin can audit but not silently "
            "read everything. Which model, which data, which tests?"
        ),
        "interview": [
            {"q": "How do you prevent IDOR?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you design permissions for multi-tenant SaaS?", "company": "Razorpay", "evidence": "COMMON PATTERN"},
            {"q": "When would you return 404 instead of 403?", "company": "Google", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-chat": {
        "depth": "full",
        "intro": (
            "In one sentence: chat looks simple - send a message, show it - but the hard parts are "
            "ordering, exactly-once-looking delivery and fan-out at scale. This lesson goes past the "
            "definition: sequence numbers, idempotency keys, at-least-once delivery with dedupe, a "
            "runnable message store with its exact output, a duplicate-message debugging case and "
            "the follow-ups an interviewer will ask."
        ),
        "what": (
            "A chat system accepts messages from clients, assigns an authoritative order per "
            "conversation, stores them durably, delivers them to members (online over WebSocket, "
            "offline through push), tracks read state and serves history with pagination. Group chat "
            "multiplies delivery but keeps the same per-conversation order."
        ),
        "why": (
            "Users notice duplicates, missing messages and reordering immediately, and trust in a "
            "chat app is fragile. The design also teaches a general lesson: client clocks and retries "
            "are unreliable, so the server must own sequence and idempotency."
        ),
        "where": [
            "Customer support chat",
            "Team messaging",
            "In-app notifications",
            "Coach and mentor conversations",
            "Live comments and event streams",
        ],
        "how": [
            "The client generates a message id and sends it; retries reuse the same id.",
            "The server dedupes by (conversation, client id) and appends with a per-conversation sequence number in one transaction.",
            "Persist before acknowledging; the ack returns the authoritative sequence number.",
            "Fan out: write to each member's inbox or publish to a per-conversation stream.",
            "Deliver online over WebSocket, offline through push notifications.",
            "The client renders by sequence, dedupes, and reconciles optimistic messages by client id.",
            "Paginate history by sequence cursor, not offset - offsets drift as messages arrive.",
            "Store read state as 'read up to sequence' per user; unread is a count after that mark.",
            "Keep presence and typing ephemeral, separate from messages, and allow them to be lossy.",
        ],
        "tradeoffs": [
            "Fan-out on write (per-recipient inbox) vs on read (pull from the conversation): write cost vs read latency.",
            "Strong per-conversation ordering vs availability: one leader per conversation is simple but hot; multi-region order needs consensus or timestamp tie-breakers.",
            "At-least-once plus dedupe vs exactly-once: the first is achievable; the second is an illusion across a network.",
            "Keeping messages forever vs retention: cost vs compliance and user expectations.",
            "Offset pagination is simple but drifts; cursor pagination is stable but cannot jump pages.",
            "Optimistic UI feels fast but needs reconciliation and failure handling.",
            "Read receipts are a write per read; batch them.",
        ],
        "architecture": [
            "client -> gateway (WebSocket) -> message service -> conversation log (append, sequence) -> fan-out -> inbox or streams -> clients",
            "presence and typing: an ephemeral store, no durability",
            "history: the log indexed by conversation and sequence; read state per (user, conversation)",
            "offline: durable inbox plus a push provider",
        ],
        "worked_example": (
            "alice sends 'hi' with client id a-1. The network times out after the server stored it, "
            "so her client retries a-1. The server finds the key, returns the original sequence 1 and "
            "stores nothing new. bob replies and gets sequence 2. alice sends again and gets 3. bob "
            "opens the chat, pages after 0 with limit 2 and gets sequences 1-2 with cursor 2; the next "
            "page returns 3 and no cursor. Bob's unread count was 2 (alice's 1 and 3), then he reads "
            "up to 2 and it becomes 1."
        ),
        "skeleton": """MEMBERS = {"c1": {"alice", "bob"}}


class Chat:
    def __init__(self):
        self.seq = {}
        self.messages = []
        self.by_client_id = {}
        self.inboxes = {}
        self.read_up_to = {}

    def send(self, conv, sender, client_id, text):
        # TODO: idempotent append with a per-conversation sequence
        pass

    def page(self, conv, after=0, limit=2):
        # TODO: cursor pagination by sequence
        pass

    def mark_read(self, user, conv, upto):
        # TODO: high-water mark
        pass

    def unread(self, user, conv):
        # TODO: count messages after the mark, excluding own
        pass
""",
        "implementation": """MEMBERS = {"c1": {"alice", "bob"}, "c2": {"bob", "carol"}}


class Chat:
    def __init__(self):
        self.seq = {}
        self.messages = []
        self.by_client_id = {}
        self.inboxes = {}
        self.read_up_to = {}

    def send(self, conv, sender, client_id, text):
        key = (conv, client_id)
        if key in self.by_client_id:
            return self.by_client_id[key], "duplicate"
        self.seq[conv] = self.seq.get(conv, 0) + 1
        msg = {"conv": conv, "seq": self.seq[conv], "from": sender,
               "text": text, "cid": client_id}
        self.messages.append(msg)
        self.by_client_id[key] = msg
        for member in sorted(MEMBERS[conv]):
            if member != sender:
                self.inboxes.setdefault(member, []).append(msg)
        return msg, "stored"

    def page(self, conv, after=0, limit=2):
        rows = [m for m in self.messages if m["conv"] == conv and m["seq"] > after]
        page = rows[:limit]
        cursor = page[-1]["seq"] if len(rows) > limit else None
        return page, cursor

    def mark_read(self, user, conv, upto):
        key = (user, conv)
        self.read_up_to[key] = max(self.read_up_to.get(key, 0), upto)

    def unread(self, user, conv):
        last = self.read_up_to.get((user, conv), 0)
        return sum(
            1 for m in self.messages
            if m["conv"] == conv and m["seq"] > last and m["from"] != user
        )


chat = Chat()
for conv, sender, cid, text in [
    ("c1", "alice", "a-1", "hi"),
    ("c1", "alice", "a-1", "hi"),
    ("c1", "bob", "b-1", "hello"),
    ("c1", "alice", "a-2", "are you there?"),
]:
    msg, state = chat.send(conv, sender, cid, text)
    print(f"{state}: seq={msg['seq']} text={msg['text']}")

page1, cursor = chat.page("c1", after=0, limit=2)
print("page 1:", [m["seq"] for m in page1], "cursor:", cursor)
page2, cursor2 = chat.page("c1", after=cursor, limit=2)
print("page 2:", [m["seq"] for m in page2], "cursor:", cursor2)
print("bob unread:", chat.unread("bob", "c1"))
chat.mark_read("bob", "c1", 2)
print("bob unread after read:", chat.unread("bob", "c1"))
delivered = chat.inboxes["bob"] + chat.inboxes["bob"][-1:]
print("delivered:", len(delivered), "unique:", len({m["seq"] for m in delivered}))""",
        "line_notes": [
            "The dedupe key is (conversation, client id): the same text twice with different ids is two messages, which is correct.",
            "The sequence counter is per conversation and assigned by the server; client timestamps are display-only.",
            "send() returns the stored message even on a duplicate, so the client can reconcile its optimistic bubble.",
            "Pagination is by sequence cursor; an offset would skip or repeat messages as new ones arrive.",
            "Read state is a high-water mark, not a set of ids, which keeps storage bounded.",
            "The inbox may contain duplicates; the client dedupes by sequence, which is why delivery can be at-least-once.",
        ],
        "expected_output": """stored: seq=1 text=hi
duplicate: seq=1 text=hi
stored: seq=2 text=hello
stored: seq=3 text=are you there?
page 1: [1, 2] cursor: 2
page 2: [3] cursor: None
bob unread: 2
bob unread after read: 1
delivered: 3 unique: 2""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user sees the same message twice. The sender retried after a timeout and the server "
            "had no dedupe key, so both requests appended. Diagnose by logging the client message id "
            "and the assigned sequence for every append: duplicates show two sequences for one "
            "client id. Fix: a unique constraint on (conversation_id, client_id), return the existing "
            "row on conflict, and keep the retry. Do not fix it by disabling retries - then messages "
            "are lost instead. Also check the renderer: it may append the same sequence from both the "
            "optimistic bubble and the socket echo."
        ),
        "followups": [
            {
                "q": "How do you order messages two users sent at the same time?",
                "a": "The server assigns a per-conversation sequence inside a transaction, and clients render by that number. Client clocks are not authoritative - they disagree and can be changed. If you need a global order across regions, use a consensus-backed log or a timestamp with an explicit tie-breaker, not wall clocks alone.",
            },
            {
                "q": "Can you guarantee exactly-once delivery?",
                "a": "Not across an unreliable network: an ack can be lost after the work is done. You get at-least-once delivery plus idempotent consumers, which looks exactly-once to the user. The dedupe key must be generated by the sender and persisted with the message.",
            },
            {
                "q": "How do you scale a very hot group chat?",
                "a": "Shard by conversation, append to a log, and fan out through streams. Small groups can fan out on write; huge groups fan out on read or use a broadcast tree so the writer does not touch ten thousand inboxes. Batch writes and let clients pull history by cursor.",
            },
            {
                "q": "How does history pagination work?",
                "a": "Page by sequence cursor: fetch limit+1 rows after the cursor, return the first limit and a cursor if there is more. It is stable under concurrent inserts, unlike offsets, and the client can request older pages by passing the oldest sequence.",
            },
            {
                "q": "What about offline and multi-device?",
                "a": "Each device has a durable inbox and syncs from the last acknowledged sequence. Push notifications only wake the device. Read state is per user and replicated across devices; presence is best-effort. On reconnect the client sends its last sequence and receives the gap.",
            },
        ],
        "spoken_answer": (
            "The core of chat is a per-conversation append log with a server-assigned sequence "
            "number. Clients send a client-generated id, the server dedupes on it, appends and "
            "returns the sequence; retries are safe because the key is the same. Delivery is "
            "at-least-once to each member's inbox or stream, and clients dedupe by sequence. History "
            "is paginated by cursor, read state is a high-water mark, and presence is ephemeral. "
            "Fan-out and storage are the scale decisions: fan out on write for small groups, on read "
            "for huge ones, and shard by conversation. In this repo, the mentor keeps its history in "
            "a JSON meta column on a learning session, which works until two requests write at once - "
            "then you need a lock or an append table."
        ),
        "project_drill": [
            "Read app/coach/mentor.py: a mentor session is a learning_sessions row with mode='mentor' and state in the meta JSON column, with history capped at MAX_HISTORY. That is a chat log without sequence numbers - find how entries are ordered and what happens if two requests arrive at once.",
            "Read _record() in app/coach/mentor.py: it copies meta, appends an entry and writes the whole JSON back. Explain the lost-update race and the smallest fix (row lock, compare-and-set, or an append table).",
            "Read app/coach/routes.py for the mentor endpoints and list every place a client-supplied value could create a second session or a duplicate history entry.",
            "Look at LearningSession in app/db/models.py and propose an idempotency key column for a mentor message plus the unique constraint it needs.",
            "Write a test in tests/test_coach_api.py: post the same message twice with one client id and assert one history entry; post twice with two ids and assert two.",
        ],
        "exercise": (
            "Add an offline inbox to the Chat class: messages stored while a user is offline are "
            "delivered in sequence order on reconnect, duplicates are dropped, and the read "
            "high-water mark survives. Prove it with a scripted scenario."
        ),
        "common_errors": [
            "Trusting client timestamps for ordering.",
            "Retrying without an idempotency key, creating duplicates.",
            "Offset pagination for a feed that grows at the head.",
            "Storing read receipts as one row per message instead of a high-water mark.",
            "Treating presence or typing as durable state.",
            "Claiming exactly-once instead of implementing dedupe.",
            "Loading the entire conversation to render the last page.",
        ],
        "modifications": [
            "Add a since parameter and deliver only messages after the client's last sequence.",
            "Batch read receipts and compute the unread count from one query.",
            "Add a per-conversation lock and simulate two concurrent sends.",
            "Persist the outbox and replay it after a crash.",
            "Add message editing and deletion as tombstones that keep the sequence.",
        ],
        "challenge": (
            "Design group chat for 10,000-member groups across two regions: where is order decided, "
            "how does fan-out work, and what does a client do when it reconnects after losing the "
            "socket?"
        ),
        "interview": [
            {"q": "Design a WhatsApp-style chat system.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you prevent duplicate messages on retry?", "company": "Flipkart", "evidence": "COMMON PATTERN"},
            {"q": "How do you paginate chat history?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "test-e2e": {
        "depth": "full",
        "intro": (
            "In one sentence: an end-to-end test drives the real product through its real boundary - "
            "browser, HTTP, database - and asserts what a user would see, so it catches the wiring "
            "bugs unit tests cannot. This lesson goes past the definition: what belongs at this "
            "layer, waiting without sleeping, idempotency and failure paths, a runnable harness with "
            "its exact output, a flaky-test debugging case and the follow-ups an interviewer will ask."
        ),
        "what": (
            "An end-to-end test starts the whole system (or a faithful harness), performs a user "
            "journey, and checks the observable outcome. It is the slowest, most expensive and least "
            "precise layer, so it should cover a few critical journeys rather than every branch."
        ),
        "why": (
            "Unit tests pass while the app is broken because a route is not registered, a template "
            "field is wrong, a migration is missing or a browser event never fires. End-to-end is the "
            "only layer that proves the pieces are wired together. Because it is expensive, each test "
            "must be worth its cost: a critical path, a real failure mode, an assertion on "
            "user-visible state."
        ),
        "where": [
            "Signup and login",
            "Checkout and payment",
            "File upload and download",
            "Approval gates before an irreversible action",
            "Onboarding flows",
            "Post-deploy smoke tests",
        ],
        "how": [
            "Choose one critical journey with a clear user-visible success.",
            "Seed known data; never depend on existing state.",
            "Start the app in a disposable environment (temp database, fixed clock where possible).",
            "Drive it through the real boundary (browser or HTTP), locating by role, not brittle CSS paths.",
            "Wait for conditions (element visible, response received) - never sleep.",
            "Assert the outcome the user cares about, and that it is not a false positive (an error toast must not count as success).",
            "Capture a screenshot, page HTML and server log on failure.",
            "Clean up, and make the test independent of order.",
            "Run on every merge, not on every keystroke; keep the suite small enough to stay trusted.",
        ],
        "tradeoffs": [
            "Coverage vs speed: more end-to-end means slower feedback and more flakes.",
            "Real browser vs HTTP client: the browser catches JavaScript and rendering, but is slower and flakier.",
            "Full stack vs mocked externals: fake only third parties, keep your own code real.",
            "Retries reduce noise but hide real flakiness; if you retry, report the retry rate.",
            "Shared vs per-test environment: isolation costs startup time but removes order dependence.",
            "Exact text assertions are brittle but precise; role-based locators are robust but can match the wrong element.",
            "Test-data factories are fast but can drift from production shapes.",
        ],
        "architecture": [
            "test runner -> browser driver -> app (real) -> test database and fake third-party gateway",
            "fixtures: seed, start server, cleanup",
            "artifacts on failure: screenshot, page HTML, server log",
        ],
        "worked_example": (
            "A checkout journey: add an item, click pay, the payment gateway times out once, the app "
            "shows 'Payment failed, try again' and keeps the cart, the user retries, and the app "
            "charges once because the same idempotency key is reused. The test asserts the failure "
            "message first, then the confirmation, and finally that exactly one order exists. A test "
            "that only clicked until success would miss the double-charge bug."
        ),
        "skeleton": """class Gateway:
    def __init__(self, failures=0):
        self.failures = failures
        self.charges = []

    def charge(self, key, amount):
        # TODO: dedupe by key, fail while failures remain
        pass


class App:
    def __init__(self, gateway):
        self.gateway = gateway
        self.cart = []
        self.orders = []
        self.page = "home"

    def checkout(self, key):
        # TODO: idempotent order, keep the cart on failure
        pass


class Browser:
    def __init__(self, app):
        self.app = app

    def click(self, label):
        # TODO: drive the app by visible labels
        pass


def wait_until(check, tries=5):
    # TODO: poll a condition, never sleep
    pass
""",
        "implementation": """class Gateway:
    def __init__(self, failures=0):
        self.failures = failures
        self.charges = []

    def charge(self, key, amount):
        if key in self.charges:
            return "charged"
        if self.failures:
            self.failures -= 1
            raise TimeoutError("gateway timeout")
        self.charges.append(key)
        return "charged"


class App:
    def __init__(self, gateway):
        self.gateway = gateway
        self.cart = []
        self.orders = []
        self.page = "home"

    def add(self, item):
        self.cart.append(item)

    def checkout(self, key):
        for n, order in enumerate(self.orders, start=1):
            if order["key"] == key:
                return f"Order {1000 + n} confirmed"
        if not self.cart:
            raise ValueError("cart is empty")
        try:
            self.gateway.charge(key, len(self.cart))
        except TimeoutError:
            self.page = "payment_failed"
            return "Payment failed, try again"
        self.orders.append({"key": key, "items": list(self.cart)})
        self.cart.clear()
        self.page = "confirmation"
        return f"Order {1000 + len(self.orders)} confirmed"


class Browser:
    def __init__(self, app):
        self.app = app

    def click(self, label):
        if label == "add":
            self.app.add("book")
            return "book added"
        if label == "pay":
            return self.app.checkout("order-abc")
        raise AssertionError(f"no such button: {label}")


def wait_until(check, tries=5):
    for _ in range(tries):
        value = check()
        if value:
            return value
    raise AssertionError("condition not met")


class Job:
    def __init__(self):
        self.calls = 0

    def status(self):
        self.calls += 1
        return "done" if self.calls >= 3 else "running"


gw = Gateway()
app = App(gw)
browser = Browser(app)
print("add:", browser.click("add"))
print("happy:", browser.click("pay"), "orders:", len(app.orders), "charges:", len(gw.charges))
print("double click:", browser.click("pay"), "orders:", len(app.orders), "charges:", len(gw.charges))

gw2 = Gateway(failures=1)
app2 = App(gw2)
browser2 = Browser(app2)
browser2.click("add")
print("failed:", browser2.click("pay"), "page:", app2.page, "cart:", len(app2.cart), "orders:", len(app2.orders))
print("retry:", browser2.click("pay"), "orders:", len(app2.orders), "charges:", len(gw2.charges))

job = Job()
print("wait:", wait_until(lambda: job.status() == "done"), "polls:", job.calls)""",
        "line_notes": [
            "The gateway dedupes by idempotency key, so a retry after a timeout cannot charge twice.",
            "The app keeps the cart on failure; the test asserts that, not just the error message.",
            "A second click after success returns the existing confirmation instead of creating another order.",
            "wait_until() polls a condition with a bound; it never sleeps for a fixed time.",
            "The fake gateway is the only fake; the app and the order store are real, so wiring bugs still fail the test.",
        ],
        "expected_output": """add: book added
happy: Order 1001 confirmed orders: 1 charges: 1
double click: Order 1001 confirmed orders: 1 charges: 1
failed: Payment failed, try again page: payment_failed cart: 1 orders: 0
retry: Order 1001 confirmed orders: 1 charges: 1
wait: True polls: 3""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An end-to-end test passes locally and fails about 20% of the time in CI with 'element "
            "not found'. The test sleeps 500 ms after clicking and then looks for the confirmation. "
            "On a slow runner that is not enough; on a fast one it passes. Worse, retrying the whole "
            "test hides the race. Diagnose: replace the sleep with a wait for the specific element "
            "or response, log the browser console and server log on failure, and keep a screenshot. "
            "If it still flakes, check shared state (another test's data, a fixed port, the clock) "
            "and test order. Fixes: auto-waiting locators, per-test data, a random free port, no "
            "shared user. Never fix flakiness with more sleep."
        ),
        "followups": [
            {
                "q": "End-to-end or integration test - what is the difference?",
                "a": "An integration test crosses one real boundary (HTTP plus database, say) and pinpoints failures well. An end-to-end test drives the whole product from the user's entry point. Integration is cheaper and more precise; end-to-end proves the wiring. Use both, and push assertions down when you can.",
            },
            {
                "q": "How many end-to-end tests should a product have?",
                "a": "Few: one per critical journey plus a smoke set, not one per feature branch. The pyramid is about speed and diagnosis, but confidence comes from the top layer being real. The right number is the smallest set that would have caught your last production incidents.",
            },
            {
                "q": "How do you handle flaky end-to-end tests?",
                "a": "Eliminate the cause: wait for conditions, isolate data, fix the clock and random seed, disable animations, remove shared state. Quarantine a test with an owner and a deadline if you must, and measure the flake rate. Silent retries convert a real bug into intermittent noise.",
            },
            {
                "q": "How do you test payments without charging anyone?",
                "a": "Use a fake gateway that behaves like the real one - timeouts, idempotency, error codes - for the bulk of the suite, and a provider sandbox for a small smoke test. Assert side effects: exactly one charge per key, and no order on failure.",
            },
            {
                "q": "What exactly do you assert?",
                "a": "The user-visible outcome and the side effects, not the implementation: the confirmation text, the order count, the database row. Also assert the negative path - the failure message appears and no success state is set - because a green test that ignores the error path is the most expensive kind of false confidence.",
            },
        ],
        "spoken_answer": (
            "End-to-end tests are the top of the pyramid: slow, expensive, but the only layer that "
            "proves the whole product is wired. I keep them to critical journeys, drive them through "
            "the real boundary, seed their own data and assert user-visible outcomes plus side "
            "effects. I never sleep - I wait for a condition with a bound - and I fake only third "
            "parties, never my own app. When one flakes, I treat it as a bug in the test or the app, "
            "not as noise to retry: I capture the screenshot and logs and remove the race. In this "
            "repo the apply e2e test is a good model: it starts the real harness, uses a temp data "
            "directory and asserts that a CAPTCHA pauses instead of faking a submission."
        ),
        "project_drill": [
            "Read tests/test_apply_e2e.py: it starts the real harness ServerThread on a free port, syncs the profile, and asserts a submitted status only with confirmation text and a reference.",
            "Read tests/conftest.py: a temp data directory, AGENT_LIVE_SUBMIT=0, an unreachable Ollama host and a per-test schema reset - list how each choice removes nondeterminism.",
            "Explain why test_captcha_pauses_instead_of_bypassing asserts status != 'submitted' and a verification approval: an end-to-end test must prove the failure path did not fake success.",
            "Read app/apply/runner.py, then add an end-to-end case: the same application attempted twice must not submit twice. Decide what the idempotency key is and assert the row count.",
            "Open docs/TEST_RESULTS.md and classify each test module as unit, integration or end-to-end; propose which three journeys deserve to stay end-to-end and which should move down a layer.",
        ],
        "exercise": (
            "Take one critical journey in this repo (import a job URL, score it, approve, submit to "
            "the local harness) and write it as a single end-to-end test with seeded data, a fake "
            "external service and an assertion on the final database state."
        ),
        "common_errors": [
            "Using sleep instead of waiting for a condition.",
            "Depending on data or order left by another test.",
            "Asserting implementation details (a button class) instead of user-visible outcomes.",
            "Mocking so much that the test only proves the mocks.",
            "Retrying failures without measuring the flake rate.",
            "No artifact on failure, so the CI failure cannot be debugged.",
            "Testing every branch at the end-to-end layer.",
        ],
        "modifications": [
            "Add a failure screenshot and HTML dump hook to the harness.",
            "Parametrise the gateway to fail once and assert the retry path.",
            "Run the suite in random order and prove independence.",
            "Replace a brittle selector with a role-based one.",
            "Add a time budget: fail if the journey takes more than N seconds, to catch a hang.",
        ],
        "challenge": (
            "Design the test strategy for a product with a browser UI, an API, a worker queue and a "
            "payment provider: which layer tests what, how many, and how do you keep the end-to-end "
            "suite under ten minutes?"
        ),
        "interview": [
            {"q": "What is the difference between an integration and an end-to-end test?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "An end-to-end test is flaky - what do you do?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you test a payment flow?", "company": "Razorpay", "evidence": "COMMON PATTERN"},
        ],
    },
    "fe-forms": {
        "depth": "full",
        "intro": (
            "In one sentence: form quality is decided by a small state machine - value, touched, "
            "validity, submission - plus the discipline of validating on the server and reporting "
            "errors where the user is looking. This lesson goes past the definition: controlled "
            "inputs, cross-field rules, error summaries and accessibility, a runnable validator with "
            "its exact output, a silent-blocker debugging case and the follow-ups an interviewer will ask."
        ),
        "what": (
            "A form is a set of fields with values, validation rules and UI state. A well-behaved "
            "form shows errors at the right time (after blur or submit, not while the user is typing "
            "the first character), keeps the submit button honest, maps server errors back to "
            "fields, and never loses what the user typed."
        ),
        "why": (
            "Forms are where users sign in, pay and submit. Bad validation either annoys (an error "
            "before you finish) or lies (a green submit followed by a server error page). "
            "Accessibility matters: an error that is only red text excludes screen-reader users. And "
            "client validation is UX, not security - the server must validate the same rules."
        ),
        "where": [
            "Signup and login",
            "Profile editors",
            "Checkout",
            "Job application forms",
            "Settings",
            "Search filters",
        ],
        "how": [
            "Model values and per-field state: pristine or dirty, touched, errors.",
            "Validate with pure functions returning field -> message, shared with tests.",
            "Run rules on blur and on change-after-touch; show all errors on submit.",
            "Run cross-field rules (password confirmation, date ranges) after individual fields.",
            "Render an error summary with links to fields; set aria-invalid and aria-describedby.",
            "Disable or guard submit while sending; show progress; keep the data on failure.",
            "Map server field errors into the same shape as client errors.",
            "Announce success and errors to assistive technology with a live region.",
        ],
        "tradeoffs": [
            "Validate on change vs blur vs submit: immediacy vs nagging. Best is blur plus submit, then change once an error is shown.",
            "Disabled submit vs enabled with errors: disabled hides why; enabled plus a summary is often better. Guard against double submit either way.",
            "Client-only vs server-only: client for speed, server for truth. Duplicated rules drift, so share a schema where possible.",
            "Inline errors vs summary vs toast: inline is precise, summary is discoverable, toast is transient and inaccessible.",
            "Controlled vs uncontrolled inputs: controlled gives full state but re-renders; uncontrolled is faster but harder to coordinate.",
            "Native validation is free but hard to style and inconsistent; custom gives control but you own accessibility.",
        ],
        "architecture": [
            "values + touched + errors -> visible errors -> fields and summary -> submit -> merge server errors -> success or failure",
            "one validation module used by the UI and the tests",
            "server: the same rules, authoritative, returning field-keyed errors",
        ],
        "worked_example": (
            "The email field starts invalid but untouched, so nothing is shown. On blur it is marked "
            "touched and the error appears. After the user fixes it, the error disappears. The "
            "confirm field is cross-validated against the password. On submit, all errors become "
            "visible at once and the submit is blocked with a count. After the age is fixed, the "
            "submit sends and is guarded against a second click. The server returns 'email already "
            "registered', which is mapped back to the email field."
        ),
        "skeleton": """def field_errors(values):
    # TODO: pure rules -> {field: message}
    pass


class Form:
    def __init__(self):
        self.values = {}
        self.touched = set()
        self.submitted = False
        self.server_errors = {}
        self.sending = False

    def set(self, field, value, touch=True):
        # TODO: store and mark touched
        pass

    def errors(self):
        # TODO: merge client and server errors
        pass

    def visible(self):
        # TODO: hide untouched fields until submit
        pass

    def submit(self):
        # TODO: guard double submit, block on errors
        pass
""",
        "implementation": """FIELDS = ("email", "password", "confirm", "age", "terms")


def valid_email(value):
    if value.count("@") != 1:
        return False
    user, domain = value.split("@")
    return (
        bool(user) and "." in domain and not domain.startswith(".")
        and not domain.endswith(".") and " " not in value
    )


def field_errors(values):
    errors = {}
    email = values.get("email", "")
    if not email:
        errors["email"] = "Email is required."
    elif not valid_email(email):
        errors["email"] = "Enter a valid email address."
    password = values.get("password", "")
    if len(password) < 8:
        errors["password"] = "Use at least 8 characters."
    elif not any(ch.isdigit() for ch in password):
        errors["password"] = "Include at least one number."
    if values.get("confirm") != password:
        errors["confirm"] = "Passwords do not match."
    try:
        age = int(values.get("age", ""))
    except ValueError:
        errors["age"] = "Age must be a number."
    else:
        if not 18 <= age <= 120:
            errors["age"] = "Age must be between 18 and 120."
    if not values.get("terms"):
        errors["terms"] = "Accept the terms to continue."
    return errors


class Form:
    def __init__(self):
        self.values = {}
        self.touched = set()
        self.submitted = False
        self.server_errors = {}
        self.sending = False

    def set(self, field, value, touch=True):
        self.values[field] = value
        if touch:
            self.touched.add(field)

    def errors(self):
        merged = field_errors(self.values)
        merged.update(self.server_errors)
        return merged

    def visible(self):
        errors = self.errors()
        if self.submitted:
            return errors
        return {f: m for f, m in errors.items() if f in self.touched}

    def submit(self):
        if self.sending:
            return "ignored: already sending"
        self.submitted = True
        errors = self.errors()
        if errors:
            return f"blocked: {len(errors)} error(s)"
        self.sending = True
        return "sent"


form = Form()
form.set("email", "not-an-email", touch=False)
print("pristine invalid:", form.visible())
form.set("email", "a@b.co")
print("valid email:", form.visible())
form.set("password", "secret12")
form.set("confirm", "secret13")
print("confirm:", form.visible())
form.set("confirm", "secret12")
form.set("age", "17")
form.set("terms", True)
print("submit:", form.submit())
print("summary:", sorted(form.errors()))
form.set("age", "21")
print("submit fixed:", form.submit())
print("double submit:", form.submit())
form.server_errors["email"] = "This email is already registered."
form.sending = False
print("server error:", form.visible()["email"])""",
        "line_notes": [
            "field_errors() is pure: same values in, same errors out, so it is trivial to test.",
            "Errors are computed from values, not stored and mutated - one source of truth.",
            "visible() hides untouched fields until submit; after submit the user sees everything.",
            "Server errors are merged into the same dict, so the UI renders them exactly like client errors.",
            "sending guards double submit; the button state is derived from it.",
            "The summary is sorted so it is stable and testable.",
        ],
        "expected_output": """pristine invalid: {}
valid email: {}
confirm: {'confirm': 'Passwords do not match.'}
submit: blocked: 1 error(s)
summary: ['age']
submit fixed: sent
double submit: ignored: already sending
server error: This email is already registered.""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user says the form 'does nothing' on submit. The button is disabled whenever any "
            "error exists - including errors in fields the user never touched and cannot see. So the "
            "button is grey, with no message and no clue. Diagnose by logging the computed errors and "
            "which are visible: the gap between the two sets is the bug. Fix: either show the summary "
            "on an attempted submit, or stop disabling and validate on click. Also check that a "
            "server error does not permanently disable the button. The lesson: a disabled button "
            "with hidden errors is a silent blocker."
        ),
        "followups": [
            {
                "q": "Client-side validation vs server-side?",
                "a": "Client-side is UX: fast feedback and fewer round trips. Server-side is security: anything from the browser can be bypassed. Do both, and share one rule definition so they cannot drift.",
            },
            {
                "q": "When do you show an error?",
                "a": "After blur or submit for a field, and on change once an error is already visible. Never before the user has interacted: an empty required field is not a mistake at page load. After a failed submit, show the summary and focus it.",
            },
            {
                "q": "How do you make form errors accessible?",
                "a": "aria-invalid on the field, aria-describedby pointing at the error text, an error summary with links, focus moved to the first error or the summary on submit, and a live region for async errors. Color must not be the only signal.",
            },
            {
                "q": "How do you prevent double submission?",
                "a": "A client-side sending flag plus a disabled button is the UX part; the real guarantee is server-side idempotency - the same order key cannot create two orders. Disabling the button alone fails on slow networks, retries and multiple tabs.",
            },
            {
                "q": "Controlled or uncontrolled inputs?",
                "a": "Controlled when you need cross-field logic, live validation and derived UI; uncontrolled for simple forms and fewer re-renders. Libraries like React Hook Form are a hybrid: uncontrolled fields with subscriptions. The trade-off is state visibility vs performance, not correctness.",
            },
        ],
        "spoken_answer": (
            "I treat a form as a state machine: values, touched, errors, submitting. Validation is a "
            "pure function, so it is shared with tests and ideally with the server schema. Errors "
            "appear on blur or after submit, not on the first keystroke, and on submit I show a "
            "summary with links, mark fields with aria-invalid and aria-describedby, and move focus. "
            "The submit guard is both a sending flag and a server-side idempotency key. Server "
            "errors are mapped back into the same field shape so the UI renders them identically. "
            "And I never disable submit in a way that hides why - that is the silent-blocker bug."
        ),
        "project_drill": [
            "Read app/api/templates/profile.html: fields use native `required` and a single flash error at the top; there is no per-field error, no aria-invalid and no error summary.",
            "Read the profile_save handler in app/api/routes.py: it strips values, validates the full name and a simple email pattern server-side, and re-renders the template with the values. List which rules exist only on the client and which only on the server.",
            "Compare the browser's type=email and required with the server regex in profile_save: find one input the browser accepts that the server rejects, and one the server accepts that the browser rejects.",
            "Refactor the server validation into a pure function and add a test in tests/test_profile_editor.py for an invalid email and a missing name: assert a 200 with the error text, not a 500 or a redirect.",
            "Add an error summary and per-field aria-describedby to profile.html without changing the routes; prove with the existing tests that the POST contract is unchanged.",
        ],
        "exercise": (
            "Extend the Form class with asynchronous validation (email already taken): a pending "
            "state, stale-response cancellation, and a rule that a slow response for an old value "
            "never overwrites the error for the new value."
        ),
        "common_errors": [
            "Showing errors while the user is still typing the first version of a value.",
            "Disabling submit with invisible errors.",
            "Trusting client validation on the server side.",
            "Losing user input when re-rendering after a server error.",
            "Error text without a programmatic association (color only).",
            "No double-submit guard, creating duplicate orders.",
            "Mapping every server error to a toast instead of the field that caused it.",
        ],
        "modifications": [
            "Add a submitted summary with anchor links to each invalid field.",
            "Add asynchronous email-uniqueness validation with cancellation.",
            "Share one rule table between the Python validator and the tests.",
            "Add a dirty guard: confirm before leaving with unsaved changes.",
            "Persist draft values to storage and restore them.",
        ],
        "challenge": (
            "Design the form layer for a multi-step job application (10 fields per step, "
            "save-and-resume, server errors, file upload): what state lives where, what is validated "
            "when, and how do you keep it accessible?"
        ),
        "interview": [
            {"q": "How do you validate a form on both client and server?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you make form errors accessible?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How do you prevent duplicate submissions?", "company": "Razorpay", "evidence": "COMMON PATTERN"},
        ],
    },
}
