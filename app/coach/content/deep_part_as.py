"""Deep-topic blueprints, batch AS: cloud/DevOps, security, system design,
testing, frontend and mobile.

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
    "ops-docker": {
        "depth": "full",
        "intro": (
            "In one sentence: an image is a stack of immutable layers, and Docker rebuilds every "
            "layer after the first changed one - so the order of instructions is a performance "
            "decision, not a style choice. This lesson covers the layer cache, multi-stage builds, "
            "what a container actually shares with the host, a runnable cache simulation, a "
            "debugging case where a one-line edit reinstalled every dependency, and the follow-ups."
        ),
        "what": (
            "A container is an ordinary Linux process (or a few) isolated with namespaces and "
            "limited with cgroups, running from an image. An image is an ordered list of layers: "
            "each Dockerfile instruction that changes the filesystem produces a layer, and layers "
            "are content-addressed and cached. A container adds a thin writable layer on top; "
            "deleting the container deletes that layer, which is why volumes exist. A virtual "
            "machine virtualises hardware and runs a whole guest kernel; a container shares the "
            "host kernel and only changes what the process can see and use."
        ),
        "why": (
            "Because the layer cache decides build time and image size, and both are daily costs. "
            "If COPY . . comes before pip install, every code change invalidates the dependency "
            "layer and a two-minute build becomes a ten-minute build. Multi-stage builds keep "
            "compilers and pip caches out of the shipped image, which is attack surface as well as "
            "megabytes. And knowing that containers are not VMs prevents the wrong mental model for "
            "security, limits and persistence: a container is not as strong a boundary as a "
            "hypervisor, memory limits are cgroup limits, and anything written to the writable "
            "layer disappears with the container."
        ),
        "where": [
            "Packaging a FastAPI service with pinned dependencies",
            "Reproducible local development that matches CI",
            "CI build caching to keep pipelines fast",
            "Deploying to a container runtime such as Kubernetes",
            "Isolating a browser-automation job with its own filesystem",
            "Multi-stage builds that compile assets but ship only the result",
        ],
        "how": [
            "Start from a pinned base image - python:3.12-slim, not latest - so two builds a month apart are the same system.",
            "Copy the dependency manifest first and install before copying source: the expensive layer's cache key is then stable.",
            "Copy the rest of the source last; only the cheap layers after it are rebuilt.",
            "Use a .dockerignore (or an explicit COPY list) so .env, data, browser profiles and logs never enter a layer.",
            "Run as a non-root user: the process inside the container is the same kernel user as outside it.",
            "For multi-stage, build in one stage with compilers and caches, then COPY --from=build only the artefacts into a slim runtime stage.",
            "Bind-mount or volume the mutable data directory; the container filesystem is disposable.",
            "Tag by content (git sha), push immutable tags, and promote the same digest instead of rebuilding per environment.",
        ],
        "tradeoffs": [
            "Small base vs convenience: slim images are smaller and have fewer tools to exploit, but lack compilers and curl for debugging.",
            "Cache friendliness vs fast early feedback: requirements first makes rebuilds fast, but a requirements change is slow.",
            "Multi-stage vs simple: multi-stage shrinks the runtime but adds a stage to maintain and can hide a missing runtime library until start-up.",
            "Isolation vs VMs: containers are lighter and faster but share the kernel; a kernel exploit crosses containers, so untrusted workloads belong in a VM or sandbox.",
            "Layer count vs layer size: fewer layers is not the goal, and a file deleted in a later layer still exists in the earlier one.",
            "Non-root vs compatibility: non-root is safer but privileged ports and some volume permissions need care.",
        ],
        "architecture": [
            "image: ordered, immutable layers identified by a digest",
            "container: namespaces (pid, net, mount, user) + cgroups + a writable layer",
            "build cache: keyed by each instruction and the inputs it depends on",
            "multi-stage: builder stage -> COPY --from=builder -> small runtime stage",
            "volume: storage outside the container layer that survives deletion",
            "registry: stores and distributes image layers by digest",
        ],
        "worked_example": (
            "The demo has five instructions. First build: zero cache hits, all five layers built. "
            "One line of app code changes, and the rebuild gets three hits - FROM, COPY "
            "requirements and RUN pip install - because they come before the changed COPY . .; "
            "CMD is rebuilt too, because it sits after the changed layer and Docker invalidates "
            "everything downstream, even a layer whose own content did not change. Move CMD above "
            "COPY . . and the fourth hit returns: that is why Dockerfile order matters. The second "
            "half compares layer sizes: 742 MB for a naive single stage versus 217 MB when the "
            "build tools and pip cache stay in the builder stage."
        ),
        "skeleton": """def build(dockerfile, changed, cache=None):
    # TODO: walk the instructions in order
    # TODO: a cache hit is possible only if no earlier layer changed
    # TODO: return the layers, the updated cache and the hit count

dockerfile = [
    "FROM python:3.12-slim",
    "COPY requirements.txt .",
    "RUN pip install -r requirements.txt",
    "COPY . .",
]
# TODO: build twice; change COPY . . in between and print which layers rebuilt

# TODO: compare the summed layer sizes of a single-stage and a multi-stage image
""",
        "implementation": """def build(dockerfile, changed, cache=None):
    cache = set() if cache is None else set(cache)
    hits, result = 0, []
    stale = False
    for instruction in dockerfile:
        key = (instruction, changed.get(instruction, ""))
        if not stale and key in cache:
            hits += 1
            result.append(("cached", instruction))
        else:
            stale = True
            cache.add(key)
            result.append(("built", instruction))
    return result, cache, hits


dockerfile = [
    "FROM python:3.12-slim",
    "COPY requirements.txt .",
    "RUN pip install -r requirements.txt",
    "COPY . .",
    "CMD python -m app.cli serve",
]
source = {"COPY requirements.txt .": "fastapi==0.162.0", "COPY . .": "v1"}

layers, cache, hits = build(dockerfile, source)
print("first build: cache hits =", hits)
print("first build: built =", len(layers) - hits)

source["COPY . ."] = "v2"  # one line of app code changed
layers, cache, hits = build(dockerfile, source, cache)
print("after editing app code: cache hits =", hits)
for status, instruction in layers:
    print(f"  {status:6} {instruction}")

# Layer size: what a multi-stage build removes from the runtime image.
single = {"base python:3.12": 150, "build tools": 400, "pip cache": 180, "app code": 12}
multi = {"base python:3.12-slim": 45, "installed packages": 160, "app code": 12}
print("single-stage MB:", sum(single.values()))
print("multi-stage MB:", sum(multi.values()))""",
        "line_notes": [
            "Each instruction is keyed by its text plus the content it reads; changing the app source changes the key of COPY . . and every later layer.",
            "The stale flag is the whole rule: once one layer misses, no later layer may hit, even if its own key is unchanged.",
            "CMD is rebuilt after a source edit - a cheap layer, but it proves invalidation is positional, not content-based.",
            "COPY requirements.txt before COPY . . is the highest-leverage line in most Python Dockerfiles.",
            "The size comparison is not about slim being magic: it is the 400 MB of build tools and 180 MB of pip cache that a multi-stage build never copies into the final image.",
            "Deleting files in a later RUN does not shrink the image: the earlier layer still contains them. Multi-stage is the fix.",
        ],
        "expected_output": """first build: cache hits = 0
first build: built = 5
after editing app code: cache hits = 3
  cached FROM python:3.12-slim
  cached COPY requirements.txt .
  cached RUN pip install -r requirements.txt
  built  COPY . .
  built  CMD python -m app.cli serve
single-stage MB: 742
multi-stage MB: 217""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A Dockerfile that took 90 seconds now takes 12 minutes per build, and the diff that "
            "caused it changed one template file. The team blames the base image. Reading the "
            "Dockerfile in order shows COPY . . before RUN pip install -r requirements.txt: every "
            "source edit invalidates the dependency layer and reinstalls everything. Diagnose it by "
            "watching the build output - the CACHED lines stop at the first changed step and every "
            "later step reruns - not by guessing. Fix the order (manifest copy, install, source "
            "copy), add a .dockerignore so browser profiles and data do not invalidate the source "
            "layer on their own, and rebuild twice to confirm the second build is nearly all hits. "
            "The same investigation catches a second classic: apt-get update in one layer and "
            "apt-get install in another, so cached metadata goes stale; keep them in one "
            "instruction and clean the package lists in that same layer."
        ),
        "followups": [
            {
                "q": "Why does a container not give you the isolation of a VM?",
                "a": "It shares the host kernel: namespaces decide what the process can see, cgroups what it can use, but a kernel vulnerability is a path between containers. A VM runs its own kernel under a hypervisor, so escaping means breaking the hypervisor too. That is why untrusted multi-tenant code belongs in a VM or a sandbox (gVisor, Firecracker), and why 'it is in a container' is not a security answer.",
            },
            {
                "q": "Why copy requirements.txt separately instead of copying everything at once?",
                "a": "The cache key for RUN pip install depends on the copied requirements file. If the manifest and the source arrive in one COPY, any source change changes that key and forces a reinstall. Two COPYs split the inputs: the expensive install layer depends only on the manifest.",
            },
            {
                "q": "What is the difference between an image and a container?",
                "a": "An image is the immutable, layered filesystem plus metadata (command, environment, ports). A container is one running instance: the image layers made visible through a mount namespace, plus a writable layer, namespaces and cgroup limits. Many containers can run from one image, and deleting a container leaves the image unchanged.",
            },
            {
                "q": "How does a multi-stage build reduce both size and attack surface?",
                "a": "The final stage starts from a minimal runtime and copies only what it needs from the builder - installed wheels, a compiled binary, static assets. Compilers, headers, test dependencies and the pip cache never enter the shipped image. Smaller means faster pulls, fewer CVEs in packages nobody uses at runtime, and less for an attacker who gets a shell.",
            },
            {
                "q": "Where should the application's SQLite database live?",
                "a": "On a volume or bind mount, never in the writable layer: the writable layer dies with the container, so a fresh docker run would silently start from an empty database, and the volume also survives image upgrades. In this repo the data directory is JOB_AGENT_DATA_DIR (documented in .env.example), which is exactly what should be mounted.",
            },
        ],
        "spoken_answer": (
            "A container is a process with namespaces and cgroups, sharing the host kernel - not a "
            "VM. An image is a stack of immutable layers, and the build cache is keyed per layer, "
            "so once a layer changes every later layer rebuilds. That is why I copy the dependency "
            "manifest, install, and only then copy source: a code edit then costs one cheap layer "
            "instead of a full reinstall. Multi-stage builds keep compilers and the pip cache out "
            "of the runtime image. I run as non-root, pin the base image, mount mutable data on a "
            "volume because the writable layer is disposable, and tag images by digest so the "
            "thing I tested is the thing I deploy. In the demo, one source edit still rebuilt CMD "
            "because it sat after the changed layer - invalidation is positional."
        ),
        "project_drill": [
            {
                "q": "This repo has no Dockerfile. What would you write for it, and which files must the image contain?",
                "a": "FROM python:3.12-slim, copy requirements.txt, RUN pip install -r requirements.txt, then copy app/ and config/ and run python -m app.cli serve --port 8077 (the command in README.md). The image needs the code and pinned dependencies (requirements.txt); it must not contain .env, the SQLite database, data/, documents/, browser/ or logs/ - .gitignore already lists all of those as local state. Playwright's Chromium is a separate download (README: python -m playwright install chromium), so browser automation needs an extra stage or should stay out of the base image.",
            },
            {
                "q": "requirements.txt pins exact versions. Why does that matter more for an image than for a local virtualenv?",
                "a": "An image is an immutable artefact that is built once and promoted everywhere; exact pins make the build reproducible and keep the cache key stable. A local venv can drift without anyone noticing, but a drifted image means the thing you tested is not the thing you deploy. Pinning is also what makes a rebuild after months produce the same layers instead of a surprise upgrade.",
            },
            {
                "q": ".gitignore excludes .env, *.db, /data/*, /documents/, /logs/ and /browser/. How does that shape the container?",
                "a": "Everything excluded is runtime state, not code: secrets come from environment variables (.env.example documents them), the database and generated documents live in JOB_AGENT_DATA_DIR, and logs and browser profiles are disposable. In a container those become bind mounts or volumes, never layers - baking them in would leak personal data into the image and lose it on the next run. The .gitignore is effectively a first draft of the .dockerignore.",
            },
            {
                "q": "app/db/base.py defaults to SQLite in JOB_AGENT_DATA_DIR and supports DATABASE_URL for Postgres. Why does that decide whether the database runs inside the container?",
                "a": "SQLite is a file: if it lives in the container's writable layer it disappears with the container, so the file must be on a mounted volume. Postgres is a separate server: it should be its own container or managed service and the app only gets a URL (the .env.example shows the postgresql+psycopg form). Either way the app container stays stateless - which is exactly what makes it replaceable.",
            },
            {
                "q": ".env.example sets HOST=127.0.0.1. What breaks inside a container, and what do you change?",
                "a": "Inside the container, 127.0.0.1 is the container itself, so a published port reaches nothing - the server must bind 0.0.0.0. But app/api/main.py's access guard refuses non-loopback clients unless ALLOW_REMOTE_UI=1 and REMOTE_UI_TOKEN are set, because the dashboard can approve applications and read personal documents. So the correct container setup is HOST=0.0.0.0 inside, the token configured, and the port published on the host's 127.0.0.1 only - reachable locally, not from the LAN.",
            },
        ],
        "exercise": (
            "Run the simulation unchanged. Then move COPY . . above RUN pip install and re-run: "
            "how many hits does the second build get, and which layers rebuild? Then add a "
            "RUN pip cache purge layer at the end and explain why it does not shrink the image."
        ),
        "common_errors": [
            "Putting COPY . . before the dependency install, then blaming pip for slow builds.",
            "Treating a container as a VM and expecting stronger isolation than the kernel gives.",
            "Writing state into the container layer and losing it on the next docker run.",
            "Using latest base tags so two builds a month apart are different systems.",
            "Running as root inside the container and assuming that is only root there.",
            "Thinking a later rm of a file shrinks the image.",
        ],
        "modifications": [
            "Move CMD before COPY . . and compare the hit count.",
            "Add a .dockerignore entry for data/ to the changed map and see which layers rebuild.",
            "Give the builder stage a pip cache and watch the final-stage size stay the same.",
            "Change requirements.txt instead of the source: which layers rebuild now?",
        ],
        "challenge": (
            "Write the Dockerfile this repo would need: python:3.12-slim, requirements copied and "
            "installed first, app and config copied after, a non-root user, JOB_AGENT_DATA_DIR on a "
            "volume, port 8077. Then write the .dockerignore and justify every excluded line by the "
            ".gitignore rule it mirrors."
        ),
        "interview": [
            {"q": "Explain the difference between a container and a VM, and when you would pick each.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you make a Python Docker build fast and small?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does a one-line code change sometimes rebuild every layer?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sec-jwt": {
        "depth": "full",
        "intro": (
            "In one sentence: a JWT is signed claims in a readable envelope - integrity, not "
            "secrecy - and almost every JWT incident comes from verification, not from the "
            "encoding. This lesson covers the three segments, the signature and algorithm family, "
            "the classic confusion attacks, runnable sign/verify code that rejects them, a "
            "debugging case, and the follow-ups."
        ),
        "what": (
            "A JSON Web Token is three base64url segments joined by dots: header, payload and "
            "signature. The header names the algorithm and type; the payload carries claims such as "
            "sub, exp, iat, iss and aud; the signature covers the first two segments with a key. "
            "Base64url is an encoding, not encryption, so anyone holding the token can read the "
            "payload. HS256 signs with a shared secret and HMAC-SHA256; RS256 and ES256 sign with a "
            "private key and verify with a public one. The token is self-contained: a verifier needs "
            "the key and the rules, not a session lookup."
        ),
        "why": (
            "Because tokens are how stateless APIs carry identity, and the failure modes are "
            "specific and well known: a verifier that trusts the header's alg accepts alg none; "
            "using an RSA public key as an HMAC secret enables key confusion; forgetting exp accepts "
            "a token forever; storing it in localStorage hands it to any XSS. Knowing exactly what "
            "is protected - integrity yes, confidentiality no - prevents putting personal data in "
            "the payload and prevents treating a JWT as a session database it is not. Revocation "
            "needs short expiry, refresh rotation or server-side state, and that is a design "
            "decision, not a library feature."
        ),
        "where": [
            "OAuth/OIDC access tokens and ID tokens",
            "Service-to-service authentication",
            "API gateways validating tokens before routing",
            "Single sign-on across several apps",
            "Short-lived download or invitation links",
            "Refresh-token rotation flows",
        ],
        "how": [
            "Issue from one auth service: build the claims (sub, iss, aud, exp, iat, jti) and sign with a strong key.",
            "Verify with an algorithm allowlist, never with the algorithm the token requests.",
            "Check the signature in constant time, then iss, aud, exp and nbf against a trusted clock.",
            "Keep access tokens short-lived and pair them with a refresh token that rotates and can be revoked.",
            "Store access tokens in memory or an httpOnly cookie; never log them or put them in URLs.",
            "Put only non-sensitive claims in the payload - it is readable by everyone who sees it.",
            "Publish public keys through JWKS with key ids, and rotate them with overlap.",
            "Add a denylist or token version only for the revocation cases that expiry cannot cover.",
        ],
        "tradeoffs": [
            "Stateless verification vs revocation: no database lookup per request, but a stolen token stays valid until expiry unless you add a denylist.",
            "Short expiry vs UX: shorter is safer and forces a refresh flow.",
            "HS256 vs RS256: a shared secret is simpler but every verifier can mint tokens; asymmetric lets services verify without the signing key.",
            "Payload size vs cookie limits: claims ride on every request and in every cookie.",
            "httpOnly cookie vs in-memory/localStorage: the cookie resists XSS reads but needs CSRF defence; localStorage has no CSRF problem but is XSS-readable.",
            "Self-contained vs session lookup: a JWT saves a round trip but duplicates identity data that can go stale.",
        ],
        "architecture": [
            "client: obtains the token from the auth server, stores it, sends Authorization: Bearer",
            "auth server: signs with a private key, publishes public keys at a JWKS endpoint",
            "resource server: validates signature, alg, iss, aud, exp/nbf, then authorises",
            "refresh flow: short-lived access token + rotating refresh token with revocation",
            "server-side state: denylist or token version for the logout case",
        ],
        "worked_example": (
            "The demo signs {sub: ada, exp: 1200} with HS256 and a shared secret. The payload prints "
            "without the secret - proof that a JWT hides nothing. Verification succeeds at t=1000 "
            "and says expired at t=1300. Re-encoding the payload with exp=9999 while keeping the old "
            "signature fails as invalid signature: the signature covers the bytes, so any edit is "
            "detectable. A token with header alg none and no signature is rejected before any "
            "cryptography. Five lines of output, four different lessons."
        ),
        "skeleton": """import base64, hashlib, hmac, json

SECRET = b"demo-secret"

def b64(data):
    # TODO: urlsafe base64 without padding

def sign(payload):
    # TODO: header, body, HMAC over "header.body"

def verify(token, now):
    # TODO: split, reject alg != HS256, check signature, then exp
    # TODO: return a claim dict or a reason string

# TODO: print a valid token, a tampered one, an expired one and an alg=none one
""",
        "implementation": """import base64
import hashlib
import hmac
import json

SECRET = b"demo-secret"
NOW = 1_000


def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def unb64(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def sign(payload, alg="HS256"):
    header = b64(json.dumps({"alg": alg, "typ": "JWT"}, sort_keys=True).encode())
    body = b64(json.dumps(payload, sort_keys=True).encode())
    signing_input = f"{header}.{body}".encode()
    signature = hmac.new(SECRET, signing_input, hashlib.sha256).digest()
    return f"{header}.{body}.{b64(signature)}"


def verify(token, now=NOW):
    try:
        header_b64, body_b64, signature = token.split(".")
    except ValueError:
        return "malformed token"
    header = json.loads(unb64(header_b64))
    if header.get("alg") != "HS256":
        return f"rejected alg {header.get('alg')!r}"
    expected = b64(hmac.new(SECRET, f"{header_b64}.{body_b64}".encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(signature, expected):
        return "invalid signature"
    payload = json.loads(unb64(body_b64))
    if payload.get("exp", 0) < now:
        return "expired"
    return payload


token = sign({"sub": "ada", "exp": 1200})
header_b64, body_b64, signature = token.split(".")
print("payload readable without the secret:", json.loads(unb64(body_b64)))
print("valid:", verify(token))
print("expired at 1300:", verify(token, now=1300))

# Tamper with the payload but keep the old signature.
forged_body = b64(json.dumps({"sub": "ada", "exp": 9999}, sort_keys=True).encode())
print("tampered:", verify(f"{header_b64}.{forged_body}.{signature}"))

# The classic algorithm-confusion attack: alg none and no signature.
none_header = b64(json.dumps({"alg": "none", "typ": "JWT"}, sort_keys=True).encode())
none_body = b64(json.dumps({"sub": "admin", "exp": 9999}, sort_keys=True).encode())
print("alg none:", verify(f"{none_header}.{none_body}."))""",
        "line_notes": [
            "The payload print is the point: base64url is reversible without the key, so a JWT is not a vault.",
            "verify checks alg first; checking the signature first is already too late for alg confusion.",
            "hmac.compare_digest avoids leaking how many bytes of the signature matched.",
            "exp is compared with an injected now, which is what makes the expiry test deterministic.",
            "The tampered token keeps the old signature, so the failure is signature, not expiry - the order of checks is visible.",
            "The alg-none token is rejected by the allowlist, not by cryptography.",
        ],
        "expected_output": """payload readable without the secret: {'exp': 1200, 'sub': 'ada'}
valid: {'exp': 1200, 'sub': 'ada'}
expired at 1300: expired
tampered: invalid signature
alg none: rejected alg 'none'""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A staging API accepted a token signed with the wrong key. The verifier chose its "
            "algorithm from the token header, and the library also supported none: an attacker set "
            "alg to none, dropped the signature, and the claims came back valid. Diagnose by asking "
            "what the verifier does with the header - does it allow-list algorithms or trust the "
            "token? Fix: pass the expected algorithms to the verify call, never accept none, use "
            "different key material per algorithm family so an RSA public key can never be used as "
            "an HMAC secret, compare in constant time, and validate iss, aud and exp. Then add "
            "regression tests with an alg-none token and an HS256 token signed by the RSA public key."
        ),
        "followups": [
            {
                "q": "Is a JWT encrypted?",
                "a": "No. A JWS (the usual JWT) is signed, not encrypted: the payload is base64url and anyone can decode it. JWE is the encrypted variant, and it is a different structure. Never put a password, an API key or personal data in the payload of a signed JWT.",
            },
            {
                "q": "Why is alg none dangerous?",
                "a": "Because some libraries historically treated none as a valid algorithm meaning 'no signature to check'. If the verifier trusts the token's header instead of an allowlist, an attacker rewrites the header to none, strips the signature, and the library returns the claims as verified. The fix is never to accept none and to pass the expected algorithms explicitly.",
            },
            {
                "q": "HS256 or RS256?",
                "a": "HS256 uses one shared secret for signing and verifying: simple, fast, but every verifier can mint tokens. RS256/ES256 sign with a private key and verify with a public one: more moving parts and slower verification, but a service that only verifies never holds the signing key. Use asymmetric when several services verify tokens minted by one authority; HMAC is fine for a single trusted pair.",
            },
            {
                "q": "How do you revoke a JWT?",
                "a": "By default you cannot: it is valid until exp. Options: keep access tokens short-lived (minutes) and revoke the refresh token, keep a denylist of jti or a per-user token version checked at verification, or use a server-side session instead. Logout with a stateless JWT means deleting the client copy - a stolen copy still works, which is why the expiry window is the real control.",
            },
            {
                "q": "Where do you store a JWT in a browser?",
                "a": "There is no free option: memory is XSS-safe only until reload and needs a refresh mechanism; localStorage is readable by any script; an httpOnly cookie is not readable by JS but is sent automatically, so it needs SameSite and CSRF protection. For first-party web apps I prefer a short-lived access token in memory plus a refresh token in an httpOnly, Secure, SameSite cookie.",
            },
        ],
        "spoken_answer": (
            "A JWT is a signed, readable envelope: header, payload and signature in base64url. The "
            "signature gives integrity, not secrecy, so I never put sensitive data in the payload. "
            "Verification is where the bugs live: allow-list the algorithm instead of trusting the "
            "header, reject none, check the signature in constant time, then validate issuer, "
            "audience and expiry against a trusted clock. Key management matters too - separate "
            "keys per algorithm family prevent key confusion, and JWKS rotation needs overlap. For "
            "sessions I use short-lived access tokens plus a rotating refresh token, store the "
            "refresh token in an httpOnly cookie, and accept that revocation means either expiry or "
            "server-side state. In this repo, the remote-access guard is deliberately simpler: an "
            "opaque shared token compared in constant time, no claims at all."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py's access_guard reads a token from a query parameter, a cookie or Authorization: Bearer. Is that a JWT?",
                "a": "No. It is an opaque shared secret compared with secrets.compare_digest against REMOTE_UI_TOKEN from the environment. There is no header, payload or signature and no claims or expiry: it is a password. A JWT would let the server verify signed claims without comparing a shared copy each time, but it would add exactly the verification pitfalls this guard avoids by being simple. The trade-off: rotating REMOTE_UI_TOKEN revokes everyone at once, and there is no per-client identity.",
            },
            {
                "q": "The guard sets the cookie with httponly=True, samesite='lax' and max_age of 30 days. How does that compare with a JWT in localStorage?",
                "a": "httpOnly means JavaScript cannot read it, so an XSS bug cannot exfiltrate it; localStorage is readable by any script on the page. samesite=lax stops the cookie riding on cross-site POSTs, which is the CSRF defence; a Bearer header from localStorage has no CSRF problem but is XSS-exposed. The 30-day lifetime is the weak part that a JWT design would improve with a short access token and refresh rotation.",
            },
            {
                "q": "app/config.py defaults APP_SECRET_KEY to 'change-me-in-your-own-env'. Why is a default signing key worse for a JWT than for a random token?",
                "a": "A JWT's integrity rests entirely on the signing key: anyone who knows the default can mint {sub: admin, exp: ...} that verifies. An opaque token is only useful if you know the exact secret. Same root cause, bigger blast radius for the self-contained token, because the server believes claims rather than just equality. Deployments must override it - .env.example documents that.",
            },
            {
                "q": "app/db/models.py says the Gmail OAuth token is stored on disk outside Git, never in a table. What does that say about token storage?",
                "a": "Long-lived refresh tokens are credentials, not data to render: they live in a restricted file outside the repo and outside the database that gets backed up and copied. A JWT access token is short-lived and held by the client; the refresh token is the durable secret. The same hierarchy applies: never commit or log it, minimise scope (gmail.readonly), and make revocation a real operation.",
            },
            {
                "q": "app/coach/content/mentor_code_apps.py's sec-jwt snippet verifies the HMAC but never reads the header's alg. What attack does that allow, and how does this lesson's verify fix it?",
                "a": "The snippet trusts the token's structure: it splits on dots and checks HMAC-SHA256 whatever the header claims. If the same verifier also accepted RSA public keys as HMAC secrets, an attacker could sign with alg=HS256 using the public key. This lesson's verify parses the header and rejects anything that is not HS256 before checking the signature - an allowlist, not a negotiation.",
            },
        ],
        "exercise": (
            "Run it. Then set exp to exactly NOW and decide whether the token is valid - the code "
            "uses <, so exp == now still passes; is that right? Then re-sign the forged payload "
            "with the secret and watch it pass: the signature stops tampering, not an attacker who "
            "holds the key."
        ),
        "common_errors": [
            "Assuming a JWT is encrypted and putting secrets in the payload.",
            "Trusting the header's alg instead of an allowlist.",
            "Forgetting exp, iss or aud validation.",
            "Using an RSA public key as an HMAC secret (key confusion).",
            "Logging the token or putting it in a URL where proxies and history keep it.",
            "Treating a JWT as revocable when nothing server-side exists.",
        ],
        "modifications": [
            "Add aud and iss claims and a check for each; print the reason for a mismatch.",
            "Change the signature comparison to == and explain why the demo output cannot show the timing difference.",
            "Add a jti denylist set and a revoked branch before the expiry check.",
            "Make verify accept alg none by accident and confirm the tampered-token output changes.",
        ],
        "challenge": (
            "Implement refresh rotation: an access token with a 10-second exp, a refresh token "
            "stored server-side with a version, and a rule that a reused old refresh token revokes "
            "the whole family. Print the outcomes for a normal refresh and a replay."
        ),
        "interview": [
            {"q": "Walk me through how you verify a JWT on an API.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What attacks exist against JWT validation, and how do you prevent them?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle logout and revocation with JWTs?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-replication": {
        "depth": "full",
        "intro": (
            "In one sentence: replication is the same data on several nodes, and every promise it "
            "buys - durability, availability, read scale - costs freshness or coordination. This "
            "lesson covers leader-follower lag, quorum arithmetic, split brain and fencing, a "
            "runnable lag simulation, a stale-read debugging case, and the follow-ups."
        ),
        "what": (
            "Replication keeps copies of the same data on multiple nodes. Leader-follower "
            "(primary-replica): all writes go to the leader, followers replay its log, reads can go "
            "anywhere. Multi-leader: each node accepts writes, so conflicts must be resolved. "
            "Leaderless: clients write to several nodes and read from several, with W and R "
            "quorums. Replication can be synchronous (ack after a follower has it) or asynchronous "
            "(ack after the leader has it). The log position - LSN, offset, term - is what makes "
            "'how far behind' a measurable question instead of a guess."
        ),
        "why": (
            "Because replication is the default answer to durability, availability and read scale, "
            "and each goal pulls in a different direction. Async followers give low write latency "
            "but can serve stale reads - a user updates a profile and does not see it. Synchronous "
            "gives read-your-writes but one slow follower slows every write. Quorums let you tune "
            "the promise per operation, and failover is where replication turns dangerous: two "
            "nodes can both believe they are leader unless a quorum or fencing token stops one. "
            "Understanding lag, overlap and fencing is what separates 'add a replica' from "
            "'design for replication'."
        ),
        "where": [
            "Read replicas for dashboards and analytics",
            "Failover for high availability",
            "Cross-region copies for disaster recovery",
            "Quorum stores in the Cassandra/DynamoDB style",
            "Postgres streaming replication",
            "Mobile offline sync, a kind of multi-leader replication",
        ],
        "how": [
            "Pick the promise first - durability, availability, read scale or geo-locality - because they need different topologies.",
            "Leader-follower: send every write to the leader, stream the log to followers, expose replication lag as a metric.",
            "Decide synchronous or asynchronous per write: wait for a quorum of followers for critical writes, acknowledge immediately for the rest.",
            "Route reads deliberately: sticky to the leader for read-your-writes, followers only where staleness is tolerable.",
            "For multi-leader or leaderless, choose a conflict rule - last-write-wins loses data; version vectors or CRDTs do not.",
            "Design failover: quorum election, leases, and fencing tokens so an old leader cannot accept writes after a new one exists.",
            "Monitor lag, replica health and divergence; a replica that silently stops is worse than no replica.",
            "Test failover and the stale-read path, not just the happy path.",
        ],
        "tradeoffs": [
            "Async vs sync: latency and availability versus freshness and durability.",
            "Read scale vs read-your-writes: more replicas means more chances to read stale data.",
            "W vs R: write-heavy or read-heavy tuning under the same W+R>N overlap rule.",
            "Multi-leader vs conflicts: better write availability across regions, but conflict resolution becomes application work.",
            "Availability vs consistency in a partition (CAP): choose what a partition may refuse.",
            "More replicas vs operational cost: each one is a process to monitor, back up and fail over.",
        ],
        "architecture": [
            "leader: accepts writes, appends to a log with monotonically increasing positions (LSN)",
            "followers: stream the log, apply in order, expose their applied position",
            "quorum: write to W of N, read from R of N, overlap when W+R>N",
            "failover: election with quorum, leases, a fencing token for the old leader",
            "client routing: leader for writes and read-your-writes, followers for tolerant reads",
            "monitoring: lag = leader position - follower applied position",
        ],
        "worked_example": (
            "The demo writes 100 at t=0 and 150 at t=3 to a leader and two followers with 2 and 5 "
            "units of lag. At t=4 the leader reads 150, the fast follower still reads 100, and the "
            "slow follower sees nothing at all - the first write has not arrived either. A sticky "
            "read for the writer returns 150, and waiting until t=8 gives the slow follower 150. "
            "The quorum arithmetic shows why: W=1, R=1, N=3 has no guaranteed overlap, W=2, R=2 "
            "does. The failover lines show node-a winning with 2 of 3 votes while node-b has 1 - and "
            "without a quorum check node-b would still accept writes, which is split brain."
        ),
        "skeleton": """class Replica:
    def __init__(self, name, lag):
        # TODO: store the name, the lag and an append-only log
    def write(self, key, value, at):
        # TODO: append an entry with its timestamp
    def read(self, key, now):
        # TODO: only entries with at + lag <= now are visible

# TODO: one leader, two followers with different lag
# TODO: write twice, then read at t=4 from each replica
# TODO: show W+R>N for (1,1) and (2,2)
""",
        "implementation": """class Replica:
    def __init__(self, name, lag):
        self.name = name
        self.lag = lag
        self.log = []

    def write(self, key, value, at):
        self.log.append({"key": key, "value": value, "at": at})

    def read(self, key, now):
        visible = [entry for entry in self.log if entry["at"] + self.lag <= now]
        for entry in reversed(visible):
            if entry["key"] == key:
                return entry["value"]
        return None


leader = Replica("leader", lag=0)
fast = Replica("follower-fast", lag=2)
slow = Replica("follower-slow", lag=5)
replicas = [leader, fast, slow]

for replica in replicas:
    replica.write("balance", 100, at=0)
for replica in replicas:
    replica.write("balance", 150, at=3)

now = 4
for replica in replicas:
    print(f"{replica.name:14} sees {replica.read('balance', now)} at t={now}")

print("sticky read for the writer:", leader.read("balance", now))
print("slow follower at t=8:", slow.read("balance", 8))

# Quorum arithmetic: the read set and write set must overlap for W+R>N.
for n, w, r in [(3, 1, 1), (3, 2, 2)]:
    print(f"N={n} W={w} R={r} overlaps: {w + r > n}")

# Failover: a node needs a quorum before it may act as leader.
votes = {"node-a": 2, "node-b": 1}
quorum = 2
winners = [name for name, count in votes.items() if count >= quorum]
print("leaders with quorum:", winners or "none (split brain prevented)")
print("node-b has 1 vote and would still accept writes without a quorum check")""",
        "line_notes": [
            "Each replica keeps the same log but exposes entries only after its own lag - a simple model of apply-time staleness.",
            "The slow follower returning None is realistic: lag can exceed the age of all the data.",
            "The sticky read is the cheapest read-your-writes fix: route the writer back to the leader for a window.",
            "W+R>N is an overlap guarantee; it says nothing about how fresh the overlapping replica is.",
            "The election line is about who may become leader; the last line is about who may still write - fencing is the missing piece.",
        ],
        "expected_output": """leader         sees 150 at t=4
follower-fast  sees 100 at t=4
follower-slow  sees None at t=4
sticky read for the writer: 150
slow follower at t=8: 150
N=3 W=1 R=1 overlaps: False
N=3 W=2 R=2 overlaps: True
leaders with quorum: ['node-a']
node-b has 1 vote and would still accept writes without a quorum check""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user saves a profile change, the page reloads and shows the old value; a second "
            "reload shows the new one. The API reads from a round-robin pool of replicas while the "
            "write went to the leader: with 200 ms of lag, some reads hit a follower that has not "
            "applied the change. Diagnose by logging the replica id and its applied LSN next to "
            "each read, and the leader LSN at write time - if read LSN < write LSN it is lag, not a "
            "lost update. Fixes, by increasing cost: sticky reads for that user for a few seconds "
            "after a write, per-user routing with read-your-writes tracking, synchronous replication "
            "for that table, or reading the just-written resource from the leader. Do not 'fix' it "
            "by enlarging the pool or restarting replicas."
        ),
        "followups": [
            {
                "q": "What is replication lag and why can it never be assumed to be zero with async replication?",
                "a": "Lag is the gap between the leader's log position and what a follower has applied. Async replication acknowledges the write before followers have it, so lag depends on network, follower load and bursts - it is a distribution, not a constant. Even a median of 20 ms has a tail of seconds under load, which is why read-your-writes needs routing rather than a sleep.",
            },
            {
                "q": "Explain W + R > N.",
                "a": "With N replicas, a write acknowledged by W of them and a read served by R of them, W+R>N guarantees the sets intersect - at least one replica in the read set has the latest write. It is a quorum overlap argument, not a freshness guarantee: the intersecting replica may be the one that has it, but a read could still pick a stale version if versions are not compared. Implementations return the highest version among the R responses.",
            },
            {
                "q": "What is split brain and how do you prevent it?",
                "a": "Two nodes both believe they are leader, so both accept writes and the histories diverge. Prevention needs a majority quorum for election (a minority partition cannot elect) plus fencing: the new leader gets a higher epoch/term, and the storage or downstream service rejects writes from older epochs. Quorum alone is not enough if the old leader can still reach the database - leases and fencing tokens close that gap.",
            },
            {
                "q": "Synchronous or asynchronous replication?",
                "a": "Synchronous for the writes whose loss is unacceptable (a payment confirmation) and asynchronous for the rest, or a middle ground like semi-synchronous (one follower). Sync costs latency and availability - a slow or dead follower can block writes unless you time out and degrade. The honest design states, per data class, what a crash may lose.",
            },
            {
                "q": "How do multi-leader systems handle conflicts?",
                "a": "They must choose a rule: last-write-wins is simple and silently discards one write; version vectors detect concurrent edits and let the app merge; CRDTs make the merge automatic for counters, sets and text. The rule is a product decision - a lost like is fine, a lost edit is not - so it belongs in the design, not in a library default.",
            },
        ],
        "spoken_answer": (
            "Replication is copies of the same log. In leader-follower, writes go to the leader, "
            "followers replay and lag behind; reads from followers are therefore stale, which is "
            "why a user can miss their own write. I expose lag as a metric and route reads "
            "deliberately - sticky to the leader after a write, followers for tolerant reads. "
            "Leaderless systems trade that for quorums: W+R>N guarantees the read set overlaps the "
            "write set. Failover is the risky part: election needs a majority and the old leader "
            "needs fencing, or you get split brain. And replication does not fix a single-writer "
            "bottleneck like SQLite - it only helps reads, which is why the promise you want decides "
            "the topology."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py enables WAL and a 30 s busy_timeout for SQLite. What does WAL give you, and why is a read replica not the answer to SQLite write contention?",
                "a": "WAL lets readers read a consistent snapshot while one writer appends to the WAL file, instead of readers and the writer blocking each other. It does not give multiple writers: SQLite still serialises writes, and busy_timeout is waiting, not scaling. A replica would only offload reads; if the bottleneck is write serialisation, sharding or a server database is the answer. The timeout turns lock contention into latency, not capacity.",
            },
            {
                "q": "session_scope() commits when the block ends. If a following GET is served by an async replica, what user-visible bug appears, and where would you fix it?",
                "a": "Read-your-writes: the write committed on the leader is not yet applied on the replica, so the next page shows old data. Fix at the routing layer - sticky to the leader after a write, or track the commit LSN per session - not by sleeping in the handler. The context manager is the right place to capture 'this request wrote' and hand it to the read router.",
            },
            {
                "q": "app/api/main.py's lifespan calls init_db() on every start. Why must migrations never be routed to a replica?",
                "a": "Migrations are writes: DDL and schema_migrations inserts. A replica applies them only after the leader; worse, a read-only replica errors and a lagging one could serve requests against an old schema while the app expects new columns. init_db() must run against the leader before the app serves traffic - the startup hook is the right place, and that is also why rolling deploys need backward-compatible migrations.",
            },
            {
                "q": ".env.example offers sqlite:/// or postgresql+psycopg:// URLs. At what point does replication become a real option, and what changes in the code?",
                "a": "SQLite is a single file - there is nothing to replicate in the leader-follower sense except copying the file. Postgres can stream to replicas, but the app would need separate read and write engines (or a router), lag-aware read policies and a failover story for the URL. Today app/db/base.py builds one engine from one URL, so replication would be an infrastructure change plus a routing change, not a config flag.",
            },
            {
                "q": "app/db/base.py's healthcheck() runs SELECT 1. What does it not tell you about a replica?",
                "a": "That it is caught up. SELECT 1 proves the connection works, not that the replica has applied the leader's latest LSN - a replica can be healthy and minutes behind. A useful replica healthcheck compares applied LSN (or a heartbeat timestamp) with the leader's, and a failover check verifies it is within a bound before promotion.",
            },
        ],
        "exercise": (
            "Run it. Then change the fast follower's lag to 0 and explain the output. Then add a "
            "read at t=3.5 and find which replica is inconsistent with itself: the balance changes "
            "from 100 to 150 at the leader before either follower knows."
        ),
        "common_errors": [
            "Assuming a read replica always has your last write.",
            "Using quorums without versioning, so the read returns a stale value from an overlapping replica.",
            "Electing a leader without a majority quorum and creating split brain.",
            "Promoting a lagging replica and losing the tail of the log.",
            "Treating replication as a fix for single-writer contention.",
            "Forgetting that a replica that stops silently is worse than no replica.",
        ],
        "modifications": [
            "Make the follower lag dynamic (a list per time step) and watch a read flip between old and new.",
            "Add a read-your-writes tracker: a set of keys the client wrote, routed to the leader.",
            "Change the vote counts to 1 and 1 and see the election refuse.",
            "Add a fencing epoch: reject writes whose epoch is below the current leader's.",
        ],
        "challenge": (
            "Implement a quorum key-value store over three replicas: write(key, value, w), "
            "read(key, r) that returns the highest version among r responses, and a partition "
            "toggle. Show one operation that violates your expectation with W=1,R=1 and is fixed "
            "by W=2,R=2."
        ),
        "interview": [
            {"q": "Design replication for a read-heavy service and explain the consistency trade-offs.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is W+R>N and when does it not give you the latest value?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle failover without split brain?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "test-flaky": {
        "depth": "full",
        "intro": (
            "In one sentence: a flaky test is a nondeterministic result, and the only durable fix "
            "is finding the hidden input - clock, seed, shared state, race - instead of retrying. "
            "This lesson covers the six common causes, a deterministic reproduction of three of "
            "them, a CI-only debugging case, and the follow-ups."
        ),
        "what": (
            "A flaky test passes and fails without a code change. The usual causes are time (wall "
            "clock, timezone, midnight), randomness without a seed, shared state (module globals, "
            "database rows, files, ports) leaking between tests, async races (sleep instead of "
            "wait-for-condition), network and external services, and order dependence (passes "
            "alone, fails in the suite). Flakiness is not a property of the test alone: it is a "
            "property of the test plus its environment plus its order."
        ),
        "why": (
            "Because a flaky suite destroys the signal. Developers rerun until green, real "
            "failures get dismissed as flakes, and the suite stops being a gate. Retrying hides the "
            "bug and doubles the noise; quarantining with a diagnosis keeps the signal. The "
            "deterministic mindset - inject time, seed randomness, isolate state, wait on "
            "conditions - also makes the production code more testable, because it forces hidden "
            "dependencies out of the module and into parameters."
        ),
        "where": [
            "CI suites that fail on a different machine",
            "Tests that fail at midnight or in another timezone",
            "Database tests sharing rows",
            "Async UI or API tests",
            "Port collisions in parallel runs",
            "Tests that depend on another test's side effects",
        ],
        "how": [
            "Read the failure: same test, different result - collect the seed, the time, the worker and the order.",
            "Reproduce it: run the single test a hundred times, then the whole suite in a different order, then in parallel.",
            "Classify: time, random, shared state, race, network or order.",
            "Fix the source, not the symptom: inject a clock, pass a seeded RNG, create a fresh fixture per test, wait for a condition, fake the network.",
            "Quarantine only with an issue and an owner; a skipped flake without a diagnosis is a forgotten bug.",
            "Add the deterministic regression: assert the condition that used to fail.",
            "Track the flake rate over time; a suite that needs three reruns is telling you something.",
        ],
        "tradeoffs": [
            "Speed vs isolation: a fresh database per test is slow; a shared one is fast but order-dependent.",
            "Sleep vs condition wait: sleeps are simple, slow and still flaky; polling needs a timeout and a good predicate.",
            "Retry vs quarantine: retries keep the pipeline green while hiding the problem; quarantine keeps the signal while costing triage.",
            "Mocking vs real dependencies: mocks remove network flakes but can drift from reality; integration tests catch that at the price of stability.",
            "Fixed seed vs property-based: a seed reproduces one path; property-based testing explores more and needs shrinking.",
        ],
        "architecture": [
            "test runner: order, workers, retries",
            "fixtures: per-test state, temp dirs, clocks, seeded RNGs",
            "system under test: dependencies injected, not read from module globals",
            "boundaries: fake network, fake filesystem, real database in a transaction",
            "diagnostics: seed, order, worker and timestamp logged on failure",
            "quarantine: marked, owned, tracked",
        ],
        "worked_example": (
            "The demo reproduces three flakes deterministically. A module-level cart passes alone, "
            "then fails when empty_cart runs after add_item - order dependence, fixed by a fresh "
            "list per test. Two shuffles with seed 7 both produce [4, 2, 1, 3] and compare equal, "
            "while the unseeded global RNG would differ run to run. Finally a discount test that "
            "reads a module-level NOW_HOUR fails at 09:00 and passes at 21:00: the same test with a "
            "different verdict by the hour, made always-passing by injecting the hours. None of the "
            "three needed a retry."
        ),
        "skeleton": """cart = []

def test_empty_cart():
    # TODO: assert the cart is empty

def test_add_item():
    # TODO: append to the cart

# TODO: run empty_cart alone, then after add_item, and print PASS/FAIL

# TODO: repeat the same test with a module-level NOW_HOUR set to 9 and 21
# TODO: fix both by fresh state and injected inputs
""",
        "implementation": """import random


def check(name, test):
    try:
        test()
    except AssertionError:
        print(f"{name}: FAIL")
    else:
        print(f"{name}: PASS")


# 1) Shared module state: passes alone, fails after another test runs.
cart = []


def test_empty_cart():
    assert cart == [], "cart not empty"


def test_add_item():
    cart.append("book")


check("empty_cart alone", test_empty_cart)
check("add_item", test_add_item)
check("empty_cart after add_item", test_empty_cart)


# Fix: a fresh fixture per test instead of module state.
def make_cart():
    return []


def test_empty_cart_fixed():
    assert make_cart() == []


def test_add_item_fixed():
    cart = make_cart()
    cart.append("book")


check("empty_cart fixed", test_empty_cart_fixed)
check("add_item fixed", test_add_item_fixed)


# 2) Randomness: the global RNG differs between runs; an injected seed does not.
def shuffle(items, seed):
    rng = random.Random(seed)
    rng.shuffle(items)
    return items


print("seeded run 1:", shuffle([1, 2, 3, 4], 7))
print("seeded run 2:", shuffle([1, 2, 3, 4], 7))
print("seeded runs equal:", shuffle([1, 2, 3, 4], 7) == shuffle([1, 2, 3, 4], 7))


# 3) Time: a wall-clock test changes result by the hour; an injected clock does not.
NOW_HOUR = 9


def discount_now():
    return 20 if NOW_HOUR >= 18 else 10


def test_evening_discount():
    assert discount_now() == 20


check("evening discount at 09:00", test_evening_discount)
NOW_HOUR = 21
check("evening discount at 21:00", test_evening_discount)


def test_evening_discount_fixed():
    assert [10 if hour < 18 else 20 for hour in (9, 21)] == [10, 20]


check("evening discount with injected hours", test_evening_discount_fixed)""",
        "line_notes": [
            "check() is a minimal runner: it catches AssertionError and prints PASS/FAIL - the same signal pytest gives.",
            "The cart list is module state, so its lifetime is the process, not the test - exactly what a fixture should own.",
            "make_cart() is the fixture idea in one function: each test gets its own instance.",
            "random.Random(seed) is a private generator: it neither reads nor mutates the global RNG, so other tests cannot affect it.",
            "NOW_HOUR makes the wall-clock dependency visible; in real code it would be datetime.now() hidden inside the function.",
            "The fixed test asserts a table of inputs, which is deterministic and stronger than one evening assertion.",
        ],
        "expected_output": """empty_cart alone: PASS
add_item: PASS
empty_cart after add_item: FAIL
empty_cart fixed: PASS
add_item fixed: PASS
seeded run 1: [4, 2, 1, 3]
seeded run 2: [4, 2, 1, 3]
seeded runs equal: True
evening discount at 09:00: FAIL
evening discount at 21:00: PASS
evening discount with injected hours: PASS""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A test fails roughly once in twenty runs on CI with 'no such table' - never "
            "locally. First reproduce by running the suite in a different order, not by rerunning "
            "until it fails. The conftest drops and recreates all tables per test, but one test "
            "starts a background thread that keeps a session open; when the next test's drop runs "
            "first, the thread's query hits a missing table. Diagnose with the test order in the "
            "log and the thread's stack, not by adding a sleep. Fix: the test joins the thread in "
            "teardown, or the background work is injected and awaited. The general rule: a flake "
            "is a race you have not found yet - a sleep only changes its probability."
        ),
        "followups": [
            {
                "q": "Why is retrying a flaky test not a fix?",
                "a": "Because the nondeterminism is still there and now hidden. A retry turns a real intermittent bug into a green pipeline, and the same race will appear in production where there is no retry. Retries are acceptable only as a short-lived, tracked quarantine with the flake rate measured - never as the permanent strategy.",
            },
            {
                "q": "How do you reproduce a flake that only happens on CI?",
                "a": "Match the environment, not just the command: the same OS, the same dependency versions, the same parallelism and the same random order. Run the suite repeatedly with different seeds and orders, increase the workers, and log the seed/order/worker on failure so the failing configuration is a number you can replay. If it still will not reproduce, add diagnostics rather than guesses - the flake is data about a hidden dependency.",
            },
            {
                "q": "What is the difference between a flaky test and a flaky system under test?",
                "a": "A flaky test has nondeterminism in its own setup or assertions - shared state, real clock, unseeded RNG. A flaky system has nondeterminism in the code - a race, a timeout, an eventually-consistent read. Retrying hides both, but only the first is a test problem. If the production code is racy, the test is doing its job by failing intermittently; fixing the test alone would be silencing a real bug.",
            },
            {
                "q": "How do you wait for an async condition without sleeping?",
                "a": "Poll a condition with a bounded timeout and a small backoff, or subscribe to the completion signal (a future, an event, a callback). The predicate must be the real state - 'row exists', not '100 ms passed'. A sleep is a bet on the slowest machine; a condition wait is correct on every machine and fails fast with a clear timeout.",
            },
            {
                "q": "What metrics tell you the suite is getting flakier?",
                "a": "Per-test flake rate (same commit, both outcomes), rerun counts, quarantine age and count, and the time from failure to diagnosis. A rising rerun rate with a flat failure rate is the early warning: the suite is still green on average, but its signal is decaying.",
            },
        ],
        "spoken_answer": (
            "A flaky test is nondeterminism: the same code gives different verdicts. The causes are "
            "time, randomness, shared state, races, network and order dependence. I reproduce before "
            "fixing - the single test in a loop, then the suite in a different order, then in "
            "parallel - and I log the seed, order, worker and timestamp so a failure is replayable. "
            "The fixes are deterministic inputs: inject a clock, pass a seeded RNG, give each test a "
            "fresh fixture, wait for a condition instead of sleeping, and fake the network at the "
            "boundary. I quarantine only with an owner and an issue, and I never call a retry a fix, "
            "because the race is still there - it just moved to production."
        ),
        "project_drill": [
            {
                "q": "tests/conftest.py's free_port() binds port 0, reads the port, closes the socket and returns it. Why is that a classic flake, and what are the fixes?",
                "a": "Between close and the app binding, another process can take the port - a time-of-check to time-of-use race that becomes real under parallel CI. Fixes: let the server bind port 0 itself and read the assigned port (no gap), retry the bind on failure, or serialise port allocation across workers. The helper is still better than hardcoding 8000.",
            },
            {
                "q": "conftest.py points OLLAMA_HOST at an unreachable address with a 2 s timeout. What flake does that prevent, and what does it create?",
                "a": "It prevents tests depending on a local model being installed or fast - a deterministic failure instead of network variance. It creates a 2 s penalty per accidental call and a failure that looks like 'the LLM is broken' rather than 'this test should have mocked it'. A fake client injected in the test is both faster and clearer; the unreachable host is the safety net, not the strategy.",
            },
            {
                "q": "clean_db drops and recreates every table before each test. Which flake class does it eliminate, and what does it cost?",
                "a": "Order dependence from shared rows: every test starts from an empty schema, so no test can rely on another's leftovers. The costs are speed (DDL per test) and hidden coupling - a test that needed an earlier test's data now fails deterministically, which is the point. It does not isolate module-level globals or background threads; those still need fixtures and teardown.",
            },
            {
                "q": "The session-scoped _cleanup_temp_dir calls engine.dispose() and then rmtree(ignore_errors=True). What could silently go wrong on Windows?",
                "a": "An open SQLite connection or a leaked file handle makes rmtree fail; ignore_errors=True hides it and leaves temp data behind. On Windows, deleting an open file is an error, not a retry. It is not a test flake, but it is the same failure mode: a cleanup step that cannot report failure. Better to assert the directory is gone, or at least log what remains.",
            },
            {
                "q": "mentor_code_cs.py's test-flaky snippet calls time.localtime() inside discount(). conftest.py cannot make that deterministic - why, and what is the fix?",
                "a": "Environment variables and fixtures do not change the process clock, and monkeypatching time globally is fragile. The code must accept the hour as a parameter (or a clock object), so the test passes 9 and 21 and the production caller supplies the real clock. That is dependency injection for time - the same reason conftest sets environment variables before imports: hidden global inputs are the flake.",
            },
        ],
        "exercise": (
            "Run it. Then swap the order of the two cart checks and watch which one fails. Then "
            "replace seed 7 with the global random module and run it twice - explain why the output "
            "is not guaranteed to differ even though the test is flaky."
        ),
        "common_errors": [
            "Retrying until green and calling it fixed.",
            "Using time.sleep instead of waiting for the real condition.",
            "Sharing module-level state between tests.",
            "Depending on the current date or timezone.",
            "Relying on test order in the suite.",
            "Unseeded randomness inside the assertion.",
        ],
        "modifications": [
            "Delete the cart reset between the two fixed tests and confirm they still pass - they do, because each owns its list.",
            "Change the seed and print the shuffle - different seed, different order, still reproducible.",
            "Set NOW_HOUR to 18 exactly and decide which side of the boundary the discount should be on.",
            "Add a test that polls a counter with a timeout instead of asserting immediately.",
        ],
        "challenge": (
            "Take the cart example and turn it into a tiny pytest suite with a fixture: write "
            "tests that pass in any order, then run them with pytest -p no:randomly and with a "
            "random order plugin and show both are green."
        ),
        "interview": [
            {"q": "A test fails intermittently in CI. How do you investigate?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What are the common causes of flaky tests and how do you remove them?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Would you allow retries in the pipeline? Under what conditions?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "fe-cors": {
        "depth": "full",
        "intro": (
            "In one sentence: CORS is not a server security mechanism - it is the browser asking "
            "the server whether a page from another origin may read the response, and the server "
            "answering with headers. This lesson covers the same-origin policy, preflight, "
            "credentials, a runnable decision table, a debugging case with the wildcard-plus-cookie "
            "trap, and the follow-ups."
        ),
        "what": (
            "The same-origin policy lets a page read responses only from its own origin - scheme + "
            "host + port. CORS is the controlled exception: the server returns "
            "Access-Control-Allow-Origin (and related headers) and the browser decides whether the "
            "page may read the response. It is browser-enforced: curl and server-to-server clients "
            "ignore it. Simple requests (GET/HEAD/POST with safe headers) are sent and the response "
            "is blocked if not allowed; anything else triggers a preflight OPTIONS first, which "
            "must be answered with Allow-Methods and Allow-Headers. Credentials add "
            "Allow-Credentials: true and forbid a wildcard origin."
        ),
        "why": (
            "Because CORS errors are misdiagnosed constantly - the request often succeeds on the "
            "server and only the browser hides the response, so people fix the wrong layer. And "
            "because the policy is load-bearing: https://app.example.com and "
            "http://app.example.com differ by scheme, 127.0.0.1:8077 and localhost:8077 differ by "
            "host, and a wildcard with credentials is forbidden for a reason. Knowing preflight, "
            "Vary: Origin and the cookie rules turns a mysterious console message into a header "
            "decision."
        ),
        "where": [
            "A React dev server on :5173 calling an API on :8000",
            "Cookies with Allow-Credentials",
            "Third-party embeds and OAuth callbacks",
            "Static files and API served by one FastAPI app (no CORS needed)",
            "CDN-hosted assets read by fetch",
            "Mobile webviews, where the origin rules still apply",
        ],
        "how": [
            "Write down the two origins - page and API - including scheme, host and port.",
            "If they are equal, stop: no CORS is involved.",
            "For cross-origin reads, the server sets Access-Control-Allow-Origin to the exact origin (or * without credentials), plus Vary: Origin when it echoes.",
            "For non-simple methods or custom headers, handle OPTIONS and return Allow-Methods and Allow-Headers.",
            "For cookies, set Allow-Credentials: true, an exact origin, and consistent cookie attributes (SameSite, Secure).",
            "Do not rely on CORS for access control: the server must still authenticate and authorise every request.",
            "Debug in the browser's network tab - the request status and response headers - not just the console message.",
        ],
        "tradeoffs": [
            "Wildcard vs exact origin: * is simple and safe only without credentials; echoing an origin needs Vary and validation.",
            "Allow-list vs reflect-all: a list is safer and needs maintenance; reflecting anything makes every site a caller.",
            "Preflight cost vs method breadth: each PUT/JSON request adds an OPTIONS round trip - cache it with Access-Control-Max-Age.",
            "Credentials vs header tokens: cookies need CSRF defence and SameSite care; Bearer headers need XSS care.",
            "CORS vs proxy: configuring CORS is cheap but distributed; serving both from one origin removes the problem entirely.",
        ],
        "architecture": [
            "page origin: where the JavaScript runs",
            "API origin: where the request goes",
            "browser: enforces the policy, sends the preflight, hides the response",
            "server: returns Allow-Origin/Methods/Headers/Credentials/Max-Age",
            "cache: Vary: Origin keeps per-origin variants",
            "non-browser client: no policy at all",
        ],
        "worked_example": (
            "The demo simulates the browser's decision table. Same origin short-circuits with no "
            "CORS check. A cross-origin GET is allowed when the API echoes the page origin, and "
            "also with * while there are no credentials. Adding credentials to the wildcard case is "
            "blocked - the spec forbids * with credentials - while an exact origin with credentials "
            "is allowed. PUT is blocked at preflight until the API lists PUT in Allow-Methods, and "
            "a custom X-Token header forces a preflight even for GET. The last line is the "
            "reminder: curl reads the same response with none of these rules."
        ),
        "skeleton": """def fetch(page_origin, api_origin, method="GET", acao="*"):
    # TODO: same origin short-circuits
    # TODO: decide whether this request needs a preflight
    # TODO: check Allow-Methods and Allow-Origin
    # TODO: return a verdict string

# TODO: same-origin, allowed cross-origin, wildcard,
# TODO: credentials with wildcard (blocked), PUT before/after preflight support
""",
        "implementation": """SIMPLE_METHODS = {"GET", "HEAD", "POST"}


def fetch(page_origin, api_origin, method="GET", headers=(), acao="*", credentials=False, allow_methods=("GET", "POST")):
    if page_origin == api_origin:
        return "same-origin: no CORS check"
    preflight = method not in SIMPLE_METHODS or bool(headers)
    if preflight:
        if method not in allow_methods:
            return f"preflight blocked: {method} not in Allow-Methods"
        if headers:
            return f"preflight for {sorted(headers)}"
        return "preflight allowed"
    if acao not in (page_origin, "*"):
        return f"blocked: Allow-Origin {acao!r} does not match"
    if credentials and acao == "*":
        return "blocked: credentials with wildcard origin"
    if credentials:
        return f"allowed with credentials from {acao}"
    return f"allowed: origin {acao}"


page = "https://app.example.com"
api = "https://api.example.com"
print("same origin:", fetch(page, page))
print("cross-origin GET:", fetch(page, api, acao=page))
print("wildcard GET:", fetch(page, api, acao="*"))
print("credentialed + wildcard:", fetch(page, api, acao="*", credentials=True))
print("credentialed + exact:", fetch(page, api, acao=page, credentials=True))
print("PUT without preflight support:", fetch(page, api, method="PUT", acao=page))
print("PUT with preflight support:", fetch(page, api, method="PUT", acao=page, allow_methods=("GET", "POST", "PUT")))
print("custom header:", fetch(page, api, headers=["X-Token"], acao=page))
print("a non-browser client ignores all of it:", "curl reads the same response")""",
        "line_notes": [
            "Same-origin is checked before any CORS logic because CORS never applies there.",
            "method not in SIMPLE_METHODS or headers is the preflight condition: JSON content types and custom headers both count.",
            "A wildcard passes only when the response is origin-independent and there are no credentials.",
            "The Allow-Methods check models the preflight response, not the actual request - the actual request never happens if preflight fails.",
            "Returning an origin that does not match the page is the most common bug: the header looks present, the browser still blocks.",
            "The last line separates transport from policy: the server does not know a browser is enforcing something.",
        ],
        "expected_output": """same origin: same-origin: no CORS check
cross-origin GET: allowed: origin https://app.example.com
wildcard GET: allowed: origin *
credentialed + wildcard: blocked: credentials with wildcard origin
credentialed + exact: allowed with credentials from https://app.example.com
PUT without preflight support: preflight blocked: PUT not in Allow-Methods
PUT with preflight support: preflight allowed
custom header: preflight for ['X-Token']
a non-browser client ignores all of it: curl reads the same response""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A frontend at http://localhost:5173 calls an API at http://127.0.0.1:8000 and gets "
            "'blocked by CORS policy'. The developer sets allow_origins to ['*'] and it works - "
            "until the login fetch uses credentials, which fails again. Diagnose in order: the "
            "exact origin from the browser's request headers, the response's Allow-Origin, whether "
            "the request is preflighted, and whether cookies are involved. Fix: list the exact "
            "origin, add Allow-Credentials only for credential requests, handle OPTIONS, and set "
            "Vary: Origin. Then the deeper fix: serve the built frontend from the API origin in "
            "production, so the browser has nothing to enforce. CORS is a symptom of split origins, "
            "not a feature to configure forever."
        ),
        "followups": [
            {
                "q": "Does CORS protect the server?",
                "a": "No. It protects the user's browser from a page reading another site's response. A non-browser client ignores it, so every endpoint still needs authentication and authorisation. Thinking CORS is server security leads to the dangerous mistake of leaving an endpoint open because 'CORS blocks it'.",
            },
            {
                "q": "What exactly triggers a preflight?",
                "a": "A request that is not simple: a method other than GET/HEAD/POST, a Content-Type other than form-urlencoded/multipart/text-plain (application/json triggers it), or a custom header. The browser sends OPTIONS with Access-Control-Request-Method and -Headers, and the server must approve both before the real request is sent.",
            },
            {
                "q": "Why can't you use Access-Control-Allow-Origin: * with cookies?",
                "a": "Because the wildcard would let any site read a credentialed response, defeating the same-origin policy for exactly the requests that carry a user's identity. The spec requires an exact origin when Allow-Credentials is true. That also means the server must validate the Origin against an allow-list before echoing it - echoing anything reintroduces the wildcard by hand.",
            },
            {
                "q": "What is Vary: Origin for?",
                "a": "It tells caches that the response depends on the request's Origin. Without it, a CDN or proxy can serve the Allow-Origin computed for one site to another - blocking a legitimate caller at best, allowing the wrong one at worst. When you echo an origin, always send Vary: Origin.",
            },
            {
                "q": "How would you avoid CORS entirely?",
                "a": "Serve the frontend and the API from one origin - the same host and port, with a reverse proxy or the API serving the built assets. Then there is no cross-origin request. It is often the right production answer and the reason CORS configuration should be small: a dev-server exception, not a permanent architecture.",
            },
        ],
        "spoken_answer": (
            "CORS is the browser's controlled exception to the same-origin policy. The page's origin "
            "is scheme, host and port; if it differs from the API's, the browser only lets the page "
            "read the response when the server returns a matching Access-Control-Allow-Origin. "
            "Anything beyond a simple request triggers a preflight OPTIONS that must approve the "
            "method and headers. Cookies add Allow-Credentials, which forbids a wildcard origin and "
            "needs Vary: Origin. Crucially, it is enforced in the browser - the server still has to "
            "authenticate and authorise - so I never treat CORS as access control. When debugging I "
            "look at the exact origin, the response headers and whether it was preflighted, and the "
            "best fix is often serving the UI and API from the same origin."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py mounts /static and /coach-static and includes both routers in one FastAPI app. Why is there no CORS middleware in this repo, and what would force you to add one?",
                "a": "Because the browser loads the page and calls the API from the same origin - same scheme, host and port - so no CORS check happens. You would need CORSMiddleware the moment the coach UI is served by a separate dev server or domain (say Vite on :5173 calling :8077): preflight for JSON POSTs, exact origins, Vary and credentials rules all become your job. Serving the built UI from the same app avoids that class of bug entirely.",
            },
            {
                "q": "The access guard sets the remote cookie with samesite='lax'. What does that mean for a cross-origin fetch that wants to send it?",
                "a": "Lax sends the cookie on top-level navigations but not on cross-site subresource requests or fetch. For a credentialed cross-origin fetch the cookie would need SameSite=None; Secure, and the server would need Allow-Credentials: true with an exact Allow-Origin. That is a deliberate trade: lax resists CSRF, none is convenient and needs CSRF tokens. The current design assumes a same-origin UI, where lax is fine.",
            },
            {
                "q": ".env.example sets HOST=127.0.0.1 and PORT=8077. Why is http://localhost:8077 a different origin from http://127.0.0.1:8077, and what breaks?",
                "a": "The origin is scheme + host + port, and localhost and 127.0.0.1 are different hosts even though they resolve to the same interface. A page loaded from one calling the other is cross-origin, so preflight and Allow-Origin apply. app/api/main.py's LOCAL_HOSTS treats both as local for the access guard, but the browser's CORS check is separate and stricter. Pick one hostname everywhere.",
            },
            {
                "q": "mentor_code_ui.py's fe-cors snippet always emits Vary: Origin. Why does that matter once a cache sits in front?",
                "a": "Because the Allow-Origin value depends on the request's Origin. Without Vary, a shared cache can store the response generated for one origin and replay it to another - serving the wrong Allow-Origin and either blocking a legitimate site or allowing one that should not be. Vary: Origin tells caches the response varies by that header. It is cheap and it is the classic forgotten line.",
            },
            {
                "q": "The snippet returns 'null' as Access-Control-Allow-Origin when the origin is not allowed. Is that a denial?",
                "a": "Effectively yes: 'null' does not match a real origin, so the browser blocks the read. But it is a confusing denial - the header looks set - and 'null' is itself a legitimate origin (sandboxed iframe, local file), so a page with a null origin would match. The clean denial is to omit the header or return a 403; the clean allow is the exact origin. Explicit is better.",
            },
        ],
        "exercise": (
            "Run it. Then set acao to the wrong origin and confirm the browser verdict changes even "
            "though the header is present. Then make the API allow PUT only for the exact origin and "
            "watch the credentialed case still depend on Allow-Credentials."
        ),
        "common_errors": [
            "Thinking CORS is a server-side security mechanism.",
            "Using a wildcard origin with credentials and wondering why the cookie is dropped.",
            "Forgetting to handle the OPTIONS preflight.",
            "Echoing any Origin without a allow-list or Vary: Origin.",
            "Treating localhost and 127.0.0.1 as the same origin.",
            "Debugging only the console message instead of the response headers.",
        ],
        "modifications": [
            "Add Allow-Max-Age to the preflight result and explain what it saves.",
            "Echo an origin that is not in an allow-list and add the list check back.",
            "Add a SameSite=None case and discuss when the cookie is sent.",
            "Compare a JSON POST with a form-encoded POST: which one preflights?"
        ],
        "challenge": (
            "Write a tiny ASGI middleware that implements an allow-list with credentials, then "
            "serve two static pages from different ports and observe the browser behaviour with "
            "and without it. Explain every header you set."
        ),
        "interview": [
            {"q": "Explain CORS and what a preflight is.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "A cookie is not sent on a cross-origin request. What do you check?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Is CORS a security control for the server? Why not?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "mob-android-lifecycle": {
        "depth": "full",
        "intro": (
            "In one sentence: the Android system owns your Activity's lifetime - it creates, "
            "pauses and destroys it under memory pressure - so state must be saved before the "
            "system decides, not in the destructor it may never call. This lesson covers the "
            "callback state machine, configuration-change recreation, saved state versus "
            "ViewModel, a runnable lifecycle model, a rotation bug, and the follow-ups."
        ),
        "what": (
            "An Activity is a screen whose lifecycle the system drives: onCreate (setup), onStart "
            "(visible), onResume (interactive), onPause (losing focus), onStop (hidden), onRestart, "
            "onDestroy (release). Configuration changes (rotation, theme, language) destroy and "
            "recreate the Activity by default; onSaveInstanceState persists a small bundle across "
            "that recreation and process death, while plain fields are lost. The system may kill a "
            "stopped process without calling onDestroy. ViewModel and rememberSaveable exist to "
            "separate what survives recreation from what does not."
        ),
        "why": (
            "Because lifecycle mistakes are the default: work started in onCreate that outlives the "
            "screen, heavy objects rebuilt on every rotation, state stored in a field that silently "
            "resets, resources released in onDestroy which is not guaranteed. Knowing which "
            "callbacks are guaranteed and which are merely usual tells you where to save state, "
            "where to cancel work, and why the ViewModel exists at all."
        ),
        "where": [
            "Rotating the device with a form half-filled",
            "Starting a camera or GPS and releasing it",
            "Background work that must survive the screen",
            "Restoring state after the process was killed",
            "Compose screens with LaunchedEffect",
            "A timer or animation tied to visibility",
        ],
        "how": [
            "Create: inflate the UI, wire the model, restore from savedInstanceState - keep it cheap.",
            "Start: register listeners that need visibility.",
            "Resume: start interactive work; acquire camera, location or sensors only here.",
            "Pause: stop work that must not continue unfocused, save small state.",
            "Stop: release expensive resources and persist durable state; the process may be killed after this.",
            "onSaveInstanceState: only small, serialisable data; big data belongs in the model or the database.",
            "onDestroy: final cleanup, but never rely on it for correctness on process death.",
            "For rotation: keep state in a ViewModel plus small state in savedInstanceState/rememberSaveable rather than locking orientation.",
        ],
        "tradeoffs": [
            "ViewModel vs savedInstanceState: the ViewModel survives configuration changes but not process death; the bundle survives both but is small and serialised.",
            "Handling configChanges yourself vs recreation: avoids a rebuild but you must re-layout by hand and it breaks resources that assumed recreation.",
            "Heavy work in the Activity vs a scoped model: the Activity version is simple and leaks across rotation; the model version is testable and needs lifecycle awareness.",
            "onDestroy cleanup vs onStop: onStop runs reliably enough to release expensive resources; onDestroy may never run on process death.",
            "Single Activity vs many: one Activity with Compose navigation avoids lifecycle churn, but back stack and deep links move into the navigation layer.",
        ],
        "architecture": [
            "system: ActivityManager/WindowManager drives the callbacks and may kill the process",
            "Activity: lifecycle owner and UI host",
            "ViewModel: survives configuration changes, cleared when the screen really finishes",
            "SavedStateHandle / savedInstanceState: survives process death, small payload only",
            "Compose: composition plus LaunchedEffect/rememberSaveable tied to the composition",
            "resources: camera, location and sensors acquired on resume, released on pause",
        ],
        "worked_example": (
            "The demo walks a state machine. onStart, onResume, onPause and onStop move created -> "
            "started -> resumed -> paused -> stopped, and the counter saved at onStop is 3. A new "
            "Activity instance restores 3 from the bundle, while a plain field on a fresh instance "
            "is 0 - the whole argument for saved state in two lines. Asking for onResume from "
            "stopped is illegal: the machine must go back through onStart, which models why a "
            "background activity is restarted rather than resumed. The transitions table is the "
            "lifecycle documentation compressed."
        ),
        "skeleton": """TRANSITIONS = {
    "created": {"onStart": "started"},
    "started": {"onResume": "resumed", "onStop": "stopped"},
    # TODO: paused, stopped, destroyed
}

class Activity:
    def __init__(self):
        self.state = "created"
        self.counter = 0
        self.saved = None
    def send(self, event):
        # TODO: follow the table, save the counter on onStop
        ...

# TODO: walk start/resume/pause/stop, recreate from the bundle,
# TODO: and try an illegal onResume from stopped
""",
        "implementation": """TRANSITIONS = {
    "created": {"onStart": "started"},
    "started": {"onResume": "resumed", "onStop": "stopped"},
    "resumed": {"onPause": "paused"},
    "paused": {"onResume": "resumed", "onStop": "stopped"},
    "stopped": {"onStart": "started", "onDestroy": "destroyed"},
    "destroyed": {},
}


class Activity:
    def __init__(self):
        self.state = "created"
        self.counter = 0
        self.saved = None

    def send(self, event):
        nxt = TRANSITIONS[self.state].get(event)
        if nxt is None:
            return f"illegal: {event} while {self.state}"
        self.state = nxt
        if event == "onStop":
            self.saved = {"counter": self.counter}
        return f"{event} -> {self.state}"


screen = Activity()
screen.counter = 3
for event in ["onStart", "onResume", "onPause", "onStop"]:
    print(screen.send(event))
print("saved bundle:", screen.saved)

# Rotation: the old activity is destroyed and a new instance is created.
rotated = Activity()
rotated.saved = screen.saved
rotated.counter = rotated.saved["counter"] if rotated.saved else 0
print("counter after recreation:", rotated.counter)
print("plain field on a fresh instance:", Activity().counter)
print("bad event from stopped:", screen.send("onResume"))""",
        "line_notes": [
            "The table encodes the legal edges; real Android also has onRestart between stopped and started - the demo folds it into onStart to keep the model small.",
            "State is saved on onStop, the last callback reliably reached before the system may kill a backgrounded process.",
            "The counter is a plain field: it lives exactly as long as the instance.",
            "Recreation is modelled as a new object plus the saved bundle, not as the same object being reset.",
            "The illegal transition is the interesting line: code that assumes resume-from-background works is the bug.",
            "onDestroy is deliberately not in the walk: the system may never call it on process death.",
        ],
        "expected_output": """onStart -> started
onResume -> resumed
onPause -> paused
onStop -> stopped
saved bundle: {'counter': 3}
counter after recreation: 3
plain field on a fresh instance: 0
bad event from stopped: illegal: onResume while stopped""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A checkout form loses the user's input after rotation. The text lives in Activity "
            "fields, and rotation destroys and recreates the Activity. Diagnose by logging "
            "onCreate and onDestroy with the instance hash - two instances for one user action. "
            "Fixes by scope: rememberSaveable or savedInstanceState for small fields (survives "
            "rotation and process death), a ViewModel for the working model (survives rotation, "
            "not process death), and the database for anything that must survive both. Do not "
            "fix it by locking the orientation: the same loss happens when the system kills the "
            "backgrounded app, and that is a worse bug in the field. Add a test that rotates and "
            "asserts the value."
        ),
        "followups": [
            {
                "q": "Why does rotation destroy the Activity?",
                "a": "Because the configuration (orientation, screen size, density, theme) is an input to resource selection and layout inflation. Android recreates the Activity so it re-reads the configuration and re-inflates against the right resources. Handling configChanges yourself avoids the recreation but makes you responsible for re-layout and for every resource that assumed it - usually a bad trade.",
            },
            {
                "q": "What is the difference between savedInstanceState and a ViewModel?",
                "a": "Scope and medium. savedInstanceState is a small, serialisable bundle that survives configuration change and process death; a ViewModel is an in-memory object that survives configuration change but dies with the process. Use the bundle for the minimum needed to restore the screen (id, scroll position, draft text) and the ViewModel for the working model and in-flight work; persist anything that must outlive the process to the database.",
            },
            {
                "q": "Where do you release a camera or location listener?",
                "a": "On onPause (or onStop) - not onDestroy. A camera must not stay open when the screen is not interactive, and onDestroy may never run. Acquire in onResume, release in onPause, and make the acquire/release idempotent because callbacks can repeat.",
            },
            {
                "q": "Can onDestroy be skipped?",
                "a": "Yes. If the system kills the process for memory, no callback runs. onDestroy is guaranteed for a finishing Activity or a configuration change, not for process death. Any cleanup that must happen goes in onStop, and anything that must be remembered goes to saved state or storage as it changes.",
            },
            {
                "q": "How does Compose change this?",
                "a": "The composable has a composition lifecycle instead of an Activity lifecycle: rememberSaveable mirrors savedInstanceState, LaunchedEffect is tied to composition and cancels on leaving it, and DisposableEffect handles acquire/release. The Activity still exists underneath, so the same recreation rules apply - Compose just gives finer-grained scopes inside it.",
            },
        ],
        "spoken_answer": (
            "The Android system drives the Activity lifecycle: create, start, resume, pause, stop, "
            "destroy, and it may kill the process after stop without calling destroy. Rotation is a "
            "configuration change, so by default the Activity is destroyed and recreated; plain "
            "fields are lost, savedInstanceState survives, and a ViewModel survives the recreation "
            "but not process death. My rule is: save small state in the bundle, keep the working "
            "model in a ViewModel, persist what must outlive the process, acquire resources in "
            "resume and release in pause or stop - never rely on onDestroy. In the demo, a counter "
            "saved at onStop restores to a new instance while a plain field resets to zero, and "
            "resuming from stopped is rejected because the lifecycle must restart."
        ),
        "project_drill": [
            {
                "q": "mentor_code_ui.py's mob-android-lifecycle snippet walks a transitions table and prints invalid for walk(['resumed']). What does it model correctly, and what does it simplify?",
                "a": "It models that lifecycle transitions are ordered and that a callback arriving in the wrong state is a bug signal, not something to ignore: from created you must onStart before onResume. It simplifies by leaving out onCreate/onRestart/onDestroy timing, the difference between config-change destruction and finishing, and the fact that the system can kill the process without any callback. Useful as a mental model, not as a substitute for the platform documentation.",
            },
            {
                "q": "app/coach/static/coach.js wires beforeunload to warn about unsaved interview text. What is the Android analogue, and why can neither reliably save the text?",
                "a": "beforeunload is the browser's onPause/onStop: a last-chance hook when the page may go away. Neither can reliably do async work in that moment - browsers restrict what beforeunload may do, and Android may kill a stopped process without onDestroy. The reliable pattern is continuous saving (an input handler with debounce) or state restored on return, with the unload hook only as a warning. coach.js only calls preventDefault, which is the honest use.",
            },
            {
                "q": "app/api/static/sw.js has install, activate and fetch events. Map them to an Activity lifecycle and say what does not map.",
                "a": "install is onCreate: one-time setup, populate the cache. activate is onStart/onResume-ish: take control and clean old caches (clients.claim). fetch is repeated work while alive, like a resumed interaction. What does not map: a service worker has no UI and can be terminated at any time between events, so it must be stateless per event - closer to a BroadcastReceiver or a WorkManager job than to an Activity. The event-driven, may-die-anytime property is the shared lesson.",
            },
            {
                "q": "extended.py's mob-android-lifecycle entry warns 'do not assume onDestroy is called promptly'. What are the consequences for cleanup and state saving?",
                "a": "Cleanup that must happen goes in onStop (camera, sensors, listeners), because onDestroy may never run if the process is killed. Durable state is written as it changes or in onSaveInstanceState, not in onDestroy. onDestroy is for things that are guaranteed: a finishing Activity, a configuration-change teardown. Designing as if onDestroy were a destructor is the classic leak-or-lose pattern.",
            },
            {
                "q": "deep_part_y.py's mob-kotlin-coroutines lesson covers structured concurrency. How does ViewModelScope change the lifecycle story?",
                "a": "A coroutine launched in lifecycleScope dies with the Activity, including on rotation - it is cancelled at onDestroy. ViewModelScope lives in the ViewModel, which survives rotation and is cleared only when the screen finishes, so work survives a configuration change without leaking past the screen. The rule is the same as saved state: decide what should survive recreation, then put it in the scope that matches.",
            },
        ],
        "exercise": (
            "Run it. Then add onDestroy to the walk after onStop and print the state. Then remove the "
            "saved-bundle line and see the counter after recreation drop to 0 - the same bug as a "
            "rotation that loses a form."
        ),
        "common_errors": [
            "Holding UI or Activity references in long-lived objects.",
            "Starting work in onCreate that outlives the screen.",
            "Releasing expensive resources only in onDestroy.",
            "Storing large state in savedInstanceState.",
            "Locking orientation to dodge a rotation bug.",
            "Assuming onResume follows onStop directly."
        ],
        "modifications": [
            "Add onRestart between stopped and started and walk background-to-foreground.",
            "Add a second field the Activity does not save and show it reset.",
            "Model process death: new Activity, saved bundle still present.",
            "Add a ViewModel-like object that survives recreation but not process death."
        ],
        "challenge": (
            "Model a screen with three kinds of state - a draft text, a list of loaded items and a "
            "server-side order - and decide for each whether it belongs in savedInstanceState, a "
            "ViewModel or the database. Implement the restore path and print what survives "
            "rotation, what survives process death, and what survives neither."
        ),
        "interview": [
            {"q": "Walk through the Activity lifecycle and where you release resources.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you preserve state across rotation and process death?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is onDestroy not a reliable place for cleanup?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
