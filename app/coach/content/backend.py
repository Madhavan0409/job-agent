"""Python backend curriculum and interview questions."""

from __future__ import annotations

from typing import Any

from app.coach.content.python import Q, T


def topic(**kw: Any) -> dict[str, Any]:
    return T(**kw) | {"track": "backend"}


TOPICS: list[dict[str, Any]] = [
    topic(
        slug="be-fastapi-basics",
        title="FastAPI fundamentals",
        level="beginner",
        summary="FastAPI builds typed HTTP APIs from Python functions using ASGI and Pydantic.",
        explanation="A FastAPI app registers routes with decorators. Path and query parameters are "
        "declared in the function signature and validated automatically. Request bodies are Pydantic "
        "models. FastAPI generates OpenAPI docs and runs on an ASGI server such as uvicorn. Dependency "
        "injection supplies shared resources like a database session. Because it is async-first, blocking "
        "calls must be avoided or offloaded.",
        key_points=[
            "Type hints drive validation and documentation.",
            "Pydantic models define request and response schemas.",
            "Dependencies are reusable, testable providers.",
            "ASGI + uvicorn handles concurrent requests.",
        ],
        misconceptions=[
            "Thinking FastAPI validates response data unless a response_model is declared.",
            "Using blocking libraries inside async endpoints.",
            "Putting business logic directly in route functions.",
        ],
        expectations=[
            "Write a small typed endpoint.",
            "Explain the request lifecycle and dependency injection.",
        ],
        real_world=[
            "A /predict endpoint with a Pydantic request model.",
            "A /health endpoint used by a scheduler or load balancer.",
        ],
    ),
    topic(
        slug="be-http-rest",
        title="HTTP methods and REST design",
        level="beginner",
        summary="REST models resources with HTTP methods and meaningful status codes.",
        explanation="GET reads, POST creates, PUT replaces, PATCH partially updates, DELETE removes. "
        "Resources are nouns in the path; verbs belong in the method. Status codes: 200 OK, 201 Created, "
        "204 No Content, 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 409 Conflict, "
        "422 Unprocessable Entity, 429 Too Many Requests, 500 Internal Server Error. Idempotency matters "
        "for retries.",
        key_points=[
            "GET and PUT/DELETE should be idempotent; POST usually is not.",
            "Use status codes that describe the outcome.",
            "Version APIs when breaking changes are unavoidable.",
            "Return consistent error shapes.",
        ],
        misconceptions=[
            "Using GET for operations that change state.",
            "Returning 200 with an error message in the body.",
            "Treating 401 and 403 as interchangeable.",
        ],
        expectations=[
            "Design resource routes and choose status codes.",
            "Explain idempotency and why it matters for retries.",
        ],
        real_world=[
            "POST /applications creates; GET /applications/{id} reads.",
            "A retried payment POST needs an idempotency key.",
        ],
    ),
    topic(
        slug="be-json-serialization",
        title="JSON and serialization",
        level="beginner",
        summary="JSON is a text format for structured data; serialization converts objects to and from it.",
        explanation="JSON supports objects, arrays, strings, numbers, booleans and null. Python dicts map "
        "to objects, lists to arrays. Datetimes, decimals and sets are not native, so they need explicit "
        "encoding. Pydantic handles validation and serialization with type conversion. Never trust "
        "incoming JSON shapes; validate before use.",
        key_points=[
            "JSON has no datetime, set or tuple type.",
            "Use ISO 8601 for timestamps.",
            "Validate and coerce with Pydantic.",
            "Return a stable schema, not internal ORM objects.",
        ],
        misconceptions=[
            "Assuming JSON numbers are precise decimals.",
            "Returning database objects directly and leaking fields.",
            "Parsing untrusted JSON without size or schema limits.",
        ],
        expectations=[
            "Explain serialization and validation boundaries.",
            "Design a stable response shape.",
        ],
        real_world=[
            "An API contract used by a frontend and an agent.",
            "Storing structured metadata as JSON in SQLite.",
        ],
    ),
    topic(
        slug="be-pydantic",
        title="Pydantic and validation",
        level="intermediate",
        summary="Pydantic validates and coerces data into typed models at the application boundary.",
        explanation="Pydantic v2 models declare fields with types and constraints. Validation happens on "
        "construction; invalid data raises ValidationError with field-level detail. Validators add custom "
        "rules. `model_config` controls extra fields, aliases and serialization. Use separate models for "
        "input and output so internal fields are never exposed. Validation is not authorization.",
        key_points=[
            "Validate at the boundary, then trust the typed object internally.",
            "Separate create, update and read schemas.",
            "Use Field constraints for ranges and lengths.",
            "Forbid unknown fields when the contract is strict.",
        ],
        misconceptions=[
            "Using one model for every operation.",
            "Believing validation replaces authorization.",
            "Mutating a validated model in place and assuming revalidation occurs.",
        ],
        expectations=[
            "Design request and response models.",
            "Explain where validation belongs.",
        ],
        real_world=[
            "A job import request model with URL validation.",
            "An answer submission model with a minimum length.",
        ],
    ),
    topic(
        slug="be-auth-jwt",
        title="Authentication, JWT and sessions",
        level="intermediate",
        summary="Authentication proves identity; authorization decides access. JWT is a signed token, not encryption.",
        explanation="A JWT has header, payload and signature. The server signs it with a secret or "
        "private key; anyone can read the payload, so never put secrets in it. Verification checks the "
        "signature and claims such as expiry and issuer. Access tokens should be short-lived; refresh "
        "tokens handle renewal. Cookies with HttpOnly and SameSite are safer for browsers than storing "
        "tokens in localStorage. Sessions store state server-side and are easy to revoke.",
        key_points=[
            "JWT payload is readable; signing is not encryption.",
            "Always verify signature, expiry and audience.",
            "Short-lived access tokens plus refresh.",
            "Authorization must be checked per resource, not just per route.",
        ],
        misconceptions=[
            "Thinking a JWT is encrypted.",
            "Trusting the payload without verifying the signature.",
            "Confusing authentication with authorization.",
        ],
        expectations=[
            "Explain the token flow and its risks.",
            "Know when a server-side session is better.",
        ],
        real_world=[
            "An API gateway issuing short-lived tokens.",
            "A local dashboard that is intentionally loopback-only instead of authenticated.",
        ],
    ),
    topic(
        slug="be-oauth-basics",
        title="OAuth fundamentals",
        level="intermediate",
        summary="OAuth delegates access without sharing passwords; OIDC adds identity.",
        explanation="OAuth 2.0 defines authorization flows: authorization code (with PKCE for public "
        "clients), client credentials for machine-to-machine, and device code. The client obtains an "
        "access token scoped to specific permissions. OIDC adds an ID token and user identity. Never "
        "build your own authorization server for a small app; use a trusted provider.",
        key_points=[
            "OAuth is for delegated authorization; OIDC is for identity.",
            "Authorization code + PKCE is the default for user-facing apps.",
            "Scopes limit what a token can do.",
            "Client secrets must never ship in a frontend.",
        ],
        misconceptions=[
            "Calling OAuth an authentication protocol by itself.",
            "Using the implicit flow for new applications.",
            "Storing client secrets in browser code.",
        ],
        expectations=[
            "Choose a flow for a given client type.",
            "Explain scopes and token lifetime.",
        ],
        real_world=[
            "Sign in with Google using OIDC.",
            "A backend service calling another API with client credentials.",
        ],
    ),
    topic(
        slug="be-async-endpoints",
        title="Async endpoints and blocking work",
        level="advanced",
        summary="Async endpoints free the event loop while waiting, but one blocking call stalls everything.",
        explanation="An `async def` endpoint runs on the event loop. Awaiting an async database or HTTP "
        "client yields control so other requests proceed. A blocking call such as `requests.get`, "
        "`time.sleep` or a heavy pandas computation blocks the loop. Use async libraries, or run blocking "
        "work in a thread pool via `run_in_executor` or a sync endpoint (FastAPI runs sync endpoints in a "
        "thread pool). Protect against unbounded concurrency with semaphores and timeouts.",
        key_points=[
            "Async is concurrency, not parallelism.",
            "Blocking calls must be offloaded.",
            "Set timeouts on every network call.",
            "Limit concurrent fan-out.",
        ],
        misconceptions=[
            "Making every function async without async libraries.",
            "Assuming async makes CPU work faster.",
            "Forgetting that a sync endpoint already runs in a thread pool.",
        ],
        expectations=[
            "Identify blocking code in an async path.",
            "Choose between async, threads and processes.",
        ],
        real_world=[
            "Awaiting several LLM calls with asyncio.gather and a semaphore.",
            "Offloading PDF parsing to a worker thread.",
        ],
    ),
    topic(
        slug="be-database-integration",
        title="Database integration",
        level="intermediate",
        summary="Use a session per request, parameterised queries and explicit transactions.",
        explanation="The API layer obtains a session from a dependency, performs work, and commits or "
        "rolls back. ORMs such as SQLAlchemy map tables to objects, but raw SQL is fine for analytics. "
        "Always parameterise queries; never concatenate user input. Use connection pooling, set query "
        "timeouts and close sessions reliably. Migrations should be versioned and reversible where "
        "possible.",
        key_points=[
            "One session per request, closed reliably.",
            "Parameterised queries prevent SQL injection.",
            "Explicit transaction boundaries.",
            "Index for real query patterns.",
        ],
        misconceptions=[
            "Sharing one session across threads.",
            "Building SQL strings with f-strings.",
            "Assuming the ORM removes the need to understand SQL.",
        ],
        expectations=[
            "Describe the request-to-database lifecycle.",
            "Explain injection and transaction handling.",
        ],
        real_world=[
            "A request-scoped SQLAlchemy session with commit/rollback.",
            "A read-only analytics query on a replica.",
        ],
    ),
    topic(
        slug="be-error-handling",
        title="API error handling",
        level="intermediate",
        summary="Return consistent, safe error responses and log the details server-side.",
        explanation="Define a stable error shape such as `{detail, code, request_id}`. Map domain "
        "exceptions to HTTP status codes with exception handlers. Never leak stack traces, SQL or secrets "
        "to clients. Log with context and a correlation ID. Distinguish client errors (4xx) from server "
        "errors (5xx). Retries belong on transient failures only.",
        key_points=[
            "Consistent error schema across endpoints.",
            "Domain exception → HTTP status mapping.",
            "No internal details in responses.",
            "Correlation IDs make logs traceable.",
        ],
        misconceptions=[
            "Returning 200 with `{error: ...}`.",
            "Exposing stack traces in production.",
            "Retrying 400 responses.",
        ],
        expectations=[
            "Design error handling for a service.",
            "Explain what is safe to return.",
        ],
        real_world=[
            "A 422 for validation, 503 for a provider outage, 500 for a bug.",
            "A request ID shown to the user for support.",
        ],
    ),
    topic(
        slug="be-testing",
        title="Testing APIs",
        level="intermediate",
        summary="Test behaviour at the API boundary, isolate dependencies, and cover failure paths.",
        explanation="FastAPI's TestClient exercises routes without a real server. Use a temporary "
        "database and override dependencies so tests are isolated. Test happy paths, validation errors, "
        "authorization and external failures. Unit-test domain logic separately. Keep tests deterministic: "
        "no real network, no live LLM. Assert status codes and response shapes, not implementation "
        "details.",
        key_points=[
            "Temporary database per test session.",
            "Dependency overrides for external services.",
            "Test 4xx and 5xx paths, not just success.",
            "No live network or model calls in unit tests.",
        ],
        misconceptions=[
            "Testing only the happy path.",
            "Using the production database in tests.",
            "Asserting on log strings instead of behaviour.",
        ],
        expectations=[
            "Describe a test strategy for an endpoint.",
            "Explain isolation and determinism.",
        ],
        real_world=[
            "A test that posts an invalid answer and expects 422.",
            "A fake LLM client that returns a fixed response.",
        ],
    ),
    topic(
        slug="be-deployment",
        title="Deployment and operations",
        level="advanced",
        summary="Deploy behind a process manager, configure with environment variables, and monitor health.",
        explanation="Run uvicorn workers behind a reverse proxy or a platform process manager. "
        "Configuration comes from environment variables, never hard-coded secrets. Provide `/health` and "
        "readiness checks. Log in a structured format, collect metrics, and set alerts. Use migrations "
        "before code that depends on them. Bound resources and set timeouts. For a local-first agent, a "
        "simple scheduled task plus a local server is a legitimate deployment.",
        key_points=[
            "Environment-based configuration.",
            "Health and readiness endpoints.",
            "Structured logs and metrics.",
            "Migrations and rollback plan.",
        ],
        misconceptions=[
            "Committing secrets to the repository.",
            "Running the development server in production.",
            "Deploying without a health check.",
        ],
        expectations=[
            "Describe a minimal production deployment.",
            "Name the operational risks.",
        ],
        real_world=[
            "A local uvicorn service started by a Windows scheduled task.",
            "A container with a health check and read-only filesystem.",
        ],
    ),
    topic(
        slug="be-security",
        title="API security basics",
        level="advanced",
        summary="Validate input, parameterise queries, enforce authorization and limit exposure.",
        explanation="The OWASP API risks include broken object-level authorization, excessive data "
        "exposure, unrestricted resource consumption and injection. Validate and bound input. Check that "
        "the authenticated user may access the specific object, not just the route. Rate-limit expensive "
        "endpoints. Keep dependencies patched. For a local-only dashboard, bind to loopback and refuse "
        "remote clients explicitly rather than relying on obscurity.",
        key_points=[
            "Authorize each object, not just the route.",
            "Bound request size, pagination and timeouts.",
            "Never expose internal fields or stack traces.",
            "Local-only means checking the client address.",
        ],
        misconceptions=[
            "Thinking authentication implies authorization.",
            "Relying on a hidden URL for security.",
            "Trusting client-side validation.",
        ],
        expectations=[
            "Name the top risks for a small API.",
            "Explain object-level authorization.",
        ],
        real_world=[
            "A loopback-only middleware refusing non-local clients.",
            "A read-only SQL tool with a row limit.",
        ],
    ),
]


QUESTIONS: list[dict[str, Any]] = [
    Q(
        "be-fastapi-dependency",
        "be-fastapi-basics",
        "How does dependency injection work in FastAPI, and why is it useful?",
        "intermediate",
        "Dependencies are functions declared as parameters. FastAPI calls them, caches the results within "
        "a request, and injects them. They centralise shared resources and make testing easier.",
        "A dependency is a callable declared with `Depends`. FastAPI inspects the signature, resolves "
        "nested dependencies, and passes the result into the endpoint. For example, `get_session` yields "
        "a database session and closes it after the request. Dependencies can also read headers, verify "
        "auth, or parse shared query parameters. Results are cached per request by default, so the same "
        "dependency is not executed twice. The main benefit is testability: I can override a dependency "
        "in tests with a fake database or a fake LLM client, without touching the endpoint code. It also "
        "keeps routes thin.",
        "The mechanism is essentially a small DI container built from type hints. `yield` dependencies "
        "support setup and teardown around the request, which is how sessions and clients are cleaned "
        "up. Overrides are keyed by the dependency callable, so the override must point at the same "
        "object. Scoping matters: request-scoped dependencies are safe, but module-level mutable state "
        "is not. For auth, a dependency can decode and verify a token and return the current user, and a "
        "second dependency can enforce a role. That composes cleanly and keeps authorization close to "
        "the route.",
        "Whether you use DI for structure and testability rather than as syntax.",
        ["Depends", "yield", "override", "caching", "session", "testing"],
        ["Depends", "override", "session"],
        ["it is just magic", "dependencies run globally"],
        [
            "Saying dependencies are executed once for the whole application.",
            "Not mentioning cleanup for yield dependencies.",
        ],
        "@router.get('/jobs')\ndef jobs(session: Session = Depends(get_session)): ...",
        ["How would you fake a database in a test?", "What happens with nested dependencies?"],
    ),
    Q(
        "be-rest-status-codes",
        "be-http-rest",
        "Which HTTP status codes would you use for creating a resource, invalid input, missing auth and a server bug?",
        "beginner",
        "201 for creation, 400 or 422 for invalid input, 401 for missing or invalid authentication, and "
        "500 for an unexpected server error.",
        "For a successful create I return 201 with a Location header or the created object. Invalid "
        "input is 422 when it fails schema validation and 400 when the request is malformed or "
        "semantically invalid. Missing or invalid credentials are 401; authenticated but not allowed is "
        "403. A missing resource is 404. An unexpected exception is 500, and I would not expose the "
        "trace. For rate limits, 429 with a Retry-After header. Consistent codes let clients handle "
        "failures programmatically instead of parsing messages.",
        "The distinction between 400 and 422 is a common interview follow-up: 400 means the server cannot "
        "process the request as sent, while 422 means the syntax is valid but the content fails semantic "
        "validation. FastAPI returns 422 for Pydantic errors by default. 401 should include a "
        "WWW-Authenticate header per the spec. 409 is useful for conflicts such as a duplicate "
        "application. 204 is appropriate when there is no response body. The error body should be stable "
        "and include a code and request ID so support can correlate it with logs.",
        "Whether you design a predictable API contract rather than only the happy path.",
        ["201", "400", "422", "401", "403", "404", "500"],
        ["201", "422", "401", "500"],
        ["200 for everything", "401 and 403 are the same"],
        [
            "Returning 200 with an error message in the body.",
            "Using 500 for validation failures.",
        ],
        "POST /answers with a 3-character answer → 422; GET /answers/999 → 404; bad token → 401.",
        ["When would you use 409?", "What should an error body contain?"],
    ),
    Q(
        "be-jwt-vs-session",
        "be-auth-jwt",
        "Compare JWT authentication with server-side sessions.",
        "intermediate",
        "JWTs are self-contained signed tokens, so the server can verify them without stored session "
        "state. Sessions store state server-side and are easier to revoke.",
        "A JWT contains claims and a signature. The server verifies the signature and expiry, so it does "
        "not need a session lookup. That scales well across services, but revocation is hard: a stolen "
        "token remains valid until it expires. A server-side session stores a session ID in a cookie and "
        "the data on the server, so logout and revocation are immediate, at the cost of shared storage "
        "and a lookup per request. For a browser app I would prefer HttpOnly, Secure, SameSite cookies "
        "in both cases. I would use short-lived access tokens with refresh tokens, and never put secrets "
        "in the JWT payload because it is only signed, not encrypted.",
        "The trade-off is statelessness versus control. JWT verification is cheap and decentralised, "
        "which suits microservices and third-party APIs. Sessions are simpler to revoke and can hold "
        "arbitrary server-side state. Hybrid designs use a short-lived JWT plus a server-side refresh "
        "token or a revocation list, which reintroduces some state. Token storage matters: localStorage "
        "is readable by JavaScript, so XSS becomes token theft; HttpOnly cookies are safer but need CSRF "
        "protection. Algorithm confusion attacks (accepting `none` or the wrong algorithm) are prevented "
        "by pinning the expected algorithm and validating issuer and audience.",
        "Whether you can discuss revocation and storage risks, not just the token format.",
        ["stateless", "signature", "revocation", "expiry", "refresh", "httponly", "csrf"],
        ["stateless", "revocation", "expiry"],
        ["JWT is encrypted", "JWT is always more secure"],
        [
            "Saying a JWT payload is secret.",
            "Ignoring revocation and token storage.",
        ],
        "Access token 15 min in an HttpOnly cookie; refresh token 7 days stored server-side and rotated.",
        ["How do you revoke a JWT?", "Where should a browser store a token?"],
    ),
    Q(
        "be-blocking-async",
        "be-async-endpoints",
        "You put a `requests.get` call inside an async FastAPI endpoint. Why is that a problem?",
        "advanced",
        "requests.get blocks the event loop, so no other request can progress while it waits. Use an "
        "async HTTP client or offload the call to a thread pool.",
        "An async endpoint runs on the event loop. `requests.get` performs blocking socket I/O, so the "
        "coroutine never yields and the loop cannot schedule other tasks. Under load, all requests queue "
        "behind that one call, and latency collapses even though the server is idle. The fix is to use "
        "an async client such as httpx.AsyncClient and await it, or to run the blocking call with "
        "`await asyncio.to_thread(...)` / `run_in_executor`. Alternatively, declare the endpoint as a "
        "normal `def`; FastAPI then runs it in a thread pool, which is safe for blocking libraries. I "
        "would also add a timeout and a concurrency limit so one slow dependency cannot exhaust the "
        "worker pool.",
        "The event loop is single-threaded and cooperative. Blocking calls are invisible to it, so there "
        "is no timeout or cancellation from the loop's perspective. Thread offloading helps for moderate "
        "blocking workloads, but each thread consumes memory and the default pool is bounded. For heavy "
        "CPU work, a process pool or a separate worker is better because of the GIL. For high-concurrency "
        "I/O, native async clients with connection pooling and a semaphore are the right tool. Monitoring "
        "event-loop lag is a good early warning that something is blocking.",
        "Whether you can reason about the event loop under load.",
        ["event loop", "blocking", "yield", "thread pool", "httpx", "timeout"],
        ["event loop", "blocking", "thread"],
        ["async makes it faster automatically", "use more workers to hide it"],
        [
            "Saying async endpoints run in parallel threads.",
            "Suggesting more uvicorn workers as the only fix.",
        ],
        "await httpx.AsyncClient().get(url, timeout=10) instead of requests.get(url).",
        ["When is a sync endpoint acceptable?", "How would you detect event-loop blocking?"],
    ),
    Q(
        "be-sql-injection",
        "be-database-integration",
        "How do you prevent SQL injection in a Python API?",
        "beginner",
        "Never build SQL with string concatenation or f-strings. Use parameterised queries or the ORM's "
        "bound parameters, and validate input types.",
        "SQL injection happens when user input is interpreted as SQL. The fix is to keep SQL and data "
        "separate: use placeholders such as `?` in SQLite or `%s`/`:name` in PostgreSQL, and pass values "
        "as parameters. The driver sends the query and the values separately, so input cannot change the "
        "statement structure. With SQLAlchemy, use bound parameters or ORM expressions rather than "
        "`text()` with interpolation. Validate and constrain input as defence in depth, and grant the "
        "application only the database permissions it needs. For dynamic identifiers such as column "
        "names, use an allowlist, because placeholders cannot parameterise identifiers.",
        "Parameterisation handles values, not structure. ORDER BY direction, table names and column names "
        "must be mapped through an explicit allowlist. Stored procedures can help but are not a "
        "guarantee if they build dynamic SQL internally. Least privilege limits the blast radius: a "
        "read-only account cannot drop tables. Error messages should not reveal schema details. For a "
        "local agent that executes generated SQL, the strongest control is a read-only connection with a "
        "statement timeout and a row limit, plus a parser that rejects multiple statements.",
        "Whether you know the boundary between values and identifiers.",
        ["parameterised", "placeholders", "no concatenation", "allowlist", "least privilege"],
        ["parameter", "no concatenation"],
        ["escaping quotes is enough", "ORMs are immune"],
        [
            "Saying you can sanitise by removing quotes.",
            "Forgetting that column names cannot be parameterised.",
        ],
        "cursor.execute('SELECT * FROM jobs WHERE company = ?', (company,))",
        ["How would you safely sort by a user-chosen column?", "Why is least privilege relevant?"],
    ),
]
