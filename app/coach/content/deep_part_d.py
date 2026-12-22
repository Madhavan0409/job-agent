"""Deep-topic batch D: backend lifecycle, error handling and three project drills.

Written and verified independently of the other batches; ``deep_topics`` merges
this module when it is present. Every ``implementation`` is standard-library
Python whose exact stdout is stored in ``expected_output``.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "be-database-integration": {
        "depth": "full",
        "intro": (
            "In one sentence: a FastAPI dependency is a callable that runs before the endpoint, "
            "is cached for one request, and - if it yields - is cleaned up after the response. "
            "This lesson opens the request lifecycle, shows a dependency graph being solved, and "
            "proves the caching, override and cleanup rules with runnable code."
        ),
        "what": (
            "Depends() declares a provider: a database session, the current user, settings, a paginator. "
            "FastAPI inspects the endpoint signature and every dependency signature, builds a graph, "
            "solves it depth-first before the endpoint runs, injects the return values as arguments, "
            "and unwinds generator dependencies afterwards. By default one callable is solved once per "
            "request, no matter how many places ask for it."
        ),
        "why": (
            "Shared resources need exactly one owner per request: one session, one authenticated user, "
            "one settings object. Without dependency injection you construct them in every route, close "
            "them inconsistently and cannot swap them in tests. Dependencies make the wiring explicit, "
            "the cleanup central and the test boundary a one-line override."
        ),
        "where": [
            "A SQLAlchemy session per request",
            "The current user decoded from a token",
            "Application settings and feature flags",
            "Pagination and filter parameters reused across routes",
            "Rate limiting and audit logging",
        ],
        "how": [
            "uvicorn receives an ASGI scope, wraps it in a Request and hands it to the router.",
            "The router matches method and path; path parameters are converted and validated by type before anything else runs.",
            "FastAPI reads the endpoint signature. Every Depends(...) default becomes a node, and each node's own parameters become its children - the graph is built recursively.",
            "The graph is solved depth-first, left to right. A solved callable is stored in a per-request cache, so current_user and the endpoint share the same session object.",
            "Query, path and body parameters of both the endpoint and its dependencies are validated with Pydantic. A failure returns 422 and the endpoint never runs.",
            "For a generator dependency (one that yields), FastAPI takes the yielded value and registers the rest of the generator on an exit stack.",
            "The endpoint runs: async def on the event loop, plain def in a worker thread so blocking I/O cannot freeze the loop.",
            "The return value is serialised, and a response_model validates and filters it.",
            "The exit stack unwinds in reverse order after the response is sent; that is where sessions close.",
            "BackgroundTasks run last. If the endpoint raised, HTTPException becomes the error response and generator dependencies still exit.",
        ],
        "tradeoffs": [
            "Caching per request vs fresh instances: sharing one session keeps a transaction consistent, but a second consumer can see half-written state; use_cache=False trades consistency for isolation.",
            "yield dependencies centralise cleanup, but their exit code runs after the response - you cannot change the response from there.",
            "Sync dependencies run in a threadpool: safe for blocking drivers, one thread per call. Async dependencies stay on the loop and must never block.",
            "app.dependency_overrides is fast and isolated for tests, but an override that drifts from production wiring can make tests green for the wrong reason.",
            "Router-level dependencies=[Depends(guard)] protect every route but cannot inject a value, because the return is discarded.",
            "A request-scoped session holds a connection for the whole request; long streaming responses can exhaust a pool.",
        ],
        "architecture": [
            "request -> router (path, method) -> dependency graph -> validation -> endpoint",
            "endpoint result -> response_model -> response",
            "generator dependencies -> exit stack -> unwound in reverse after the response",
            "app.dependency_overrides -> consulted at every level of the graph",
            "background tasks -> after response and cleanup",
        ],
        "worked_example": (
            "In the code below current_user depends on get_db and the endpoint also asks for get_db: "
            "the trace shows one enter and one reuse, so both receive the same dict. A third parameter "
            "asks with use_cache=False: it enters again and gets a different object - same content, "
            "different identity. After the endpoint, the two generators exit in reverse order. In "
            "request 2 get_db is overridden: the override is used inside current_user too, because "
            "overrides apply to the callable, not to the place. In request 3 the endpoint raises, and "
            "the trace still shows the exit: cleanup is not conditional on success."
        ),
        "skeleton": """class Depends:
    def __init__(self, dependency, use_cache=True):
        self.dependency = dependency
        self.use_cache = use_cache


class MiniApp:
    def handle(self, endpoint):
        # TODO: solve every Depends in the endpoint signature
        # TODO: run the endpoint
        # TODO: unwind generator dependencies in reverse order
        ...


def get_db():
    yield {"id": 1}
    # TODO: prove that this line runs after the endpoint
""",
        "implementation": r"""import inspect


class Depends:
    def __init__(self, dependency, use_cache=True):
        self.dependency = dependency
        self.use_cache = use_cache


class Request:
    def __init__(self):
        self.cache = {}
        self.cleanups = []
        self.trace = []


class MiniApp:
    def __init__(self):
        self.overrides = {}

    def handle(self, endpoint):
        request = Request()
        try:
            kwargs = {}
            for name, parameter in inspect.signature(endpoint).parameters.items():
                if isinstance(parameter.default, Depends):
                    kwargs[name] = self._solve(parameter.default, request)
            result = endpoint(**kwargs)
        except RuntimeError as exc:
            result = f"error: {exc}"
        finally:
            for name, generator in reversed(request.cleanups):
                try:
                    next(generator)
                except StopIteration:
                    request.trace.append(f"exit {name}")
                else:
                    request.trace.append(f"exit {name} (still running)")
        return result, request

    def _solve(self, dep, request):
        fn = self.overrides.get(dep.dependency, dep.dependency)
        if dep.use_cache and fn in request.cache:
            request.trace.append(f"reuse {fn.__name__}")
            return request.cache[fn]
        request.trace.append(f"enter {fn.__name__}")
        kwargs = {}
        for name, parameter in inspect.signature(fn).parameters.items():
            if isinstance(parameter.default, Depends):
                kwargs[name] = self._solve(parameter.default, request)
        if inspect.isgeneratorfunction(fn):
            generator = fn(**kwargs)
            value = next(generator)
            request.cleanups.append((fn.__name__, generator))
        else:
            value = fn(**kwargs)
        if dep.use_cache:
            request.cache[fn] = value
        return value


COUNTER = iter(range(1, 100))


def get_settings():
    return {"env": "test"}


def get_db():
    conn = {"id": next(COUNTER), "open": True}
    yield conn
    conn["open"] = False


def current_user(db=Depends(get_db)):
    return {"name": "asha", "db": db["id"]}


def endpoint(
    user=Depends(current_user),
    db=Depends(get_db),
    fresh=Depends(get_db, use_cache=False),
    config=Depends(get_settings),
):
    return (
        f"user={user['name']} cached_db={db['id']} fresh_db={fresh['id']} "
        f"same_object={db is fresh} env={config['env']}"
    )


app = MiniApp()
result, request = app.handle(endpoint)
print("--- request 1 ---")
print("\n".join(request.trace))
print("result:", result)

print("--- request 2, overridden get_db ---")


def fake_db():
    yield {"id": 99, "open": True}


app.overrides[get_db] = fake_db
result, request = app.handle(endpoint)
print("\n".join(request.trace))
print("result:", result)

print("--- request 3, endpoint raises ---")
app.overrides.clear()


def failing(db=Depends(get_db)):
    raise RuntimeError("boom")


result, request = app.handle(failing)
print("\n".join(request.trace))
print("result:", result)
""",
        "line_notes": [
            "The per-request cache is keyed by the resolved callable, which is why an override is shared everywhere in that request.",
            "Cleanup is registered only after the generator yields; a dependency that fails before yield has nothing to unwind.",
            "The finally block unwinds even when the endpoint raises - the same guarantee FastAPI's exit stack gives.",
            "Reversed order matters: a session that depends on a connection must close before the connection does.",
            "use_cache=False is not 'call twice by accident': it is for genuinely independent resources such as two read replicas.",
        ],
        "expected_output": """--- request 1 ---
enter current_user
enter get_db
reuse get_db
enter get_db
enter get_settings
exit get_db
exit get_db
result: user=asha cached_db=1 fresh_db=2 same_object=False env=test
--- request 2, overridden get_db ---
enter current_user
enter fake_db
reuse fake_db
enter fake_db
enter get_settings
exit fake_db
exit fake_db
result: user=asha cached_db=99 fresh_db=99 same_object=False env=test
--- request 3, endpoint raises ---
enter get_db
exit get_db
result: error: boom""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The dashboard froze after a few hours: SQLite reported 'database is locked' and later "
            "requests timed out. app/db/base.py documents the cause - several background workers plus "
            "request handlers, a fixed pool of 15 connections, and every request holding one until the "
            "response finished. First diagnostic: count sessions opened and closed per request (print "
            "id(session) and a counter in get_session) and inspect pool status. The leaks were routes "
            "that called SessionLocal() directly in addition to the Depends(get_session) parameter, so "
            "two sessions existed and only one was closed. The fix was not a bigger pool: it was one "
            "session per request, no direct SessionLocal() calls, and NullPool for SQLite because "
            "connections are cheap and pool exhaustion is worse than reconnect cost. Never widen a pool "
            "to hide a leak."
        ),
        "followups": [
            {
                "q": "What happens if a dependency raises before its yield?",
                "a": "The endpoint never runs and no cleanup is registered for that generator, because FastAPI only enters the exit stack after the yielded value exists. The exception becomes the response (HTTPException as-is, anything else a 500 unless you add a handler). Dependencies solved earlier still exit.",
            },
            {
                "q": "If two places both declare Depends(get_db), how many sessions are created?",
                "a": "One, by default. The cache is per request and keyed by the callable, so both receive the same value. use_cache=False (or a different callable) is how you ask for another instance.",
            },
            {
                "q": "How do you replace a dependency in a test?",
                "a": "app.dependency_overrides[get_db] = fake_db, then clear the dict after the test. The override applies at every level of the graph, including nested dependencies, which is exactly what makes tests isolated from the database.",
            },
            {
                "q": "Can a yield dependency react to an exception from the endpoint?",
                "a": "Yes: the exception is thrown into the generator at the yield point, so try/except around yield can log it, roll back, or re-raise. If you catch it, decide explicitly whether to re-raise - silently swallowing it hides the failure.",
            },
            {
                "q": "Why does a sync dependency not block the event loop?",
                "a": "FastAPI runs plain def dependencies (and sync endpoints) in a worker thread from anyio's thread pool, so a blocking driver only blocks that thread. An async dependency runs on the loop itself and must use async I/O.",
            },
        ],
        "spoken_answer": (
            "Dependencies are how FastAPI builds a request: it reads the endpoint signature, recursively "
            "solves every Depends before the endpoint runs, and caches each callable per request so a "
            "session or user is created once. If a dependency yields, the rest of the generator goes on "
            "an exit stack and runs after the response - that is where a session closes or a transaction "
            "rolls back. Overrides let tests swap the database for a fake at every level. The trade-offs "
            "are request-scoped sharing versus isolation, sync dependencies in a threadpool versus async "
            "ones on the loop, and centralised cleanup versus the fact that it happens too late to change "
            "the response. I would prove all of it with a trace like the one in this lesson."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py get_session commits after yield and rolls back on exception. Why put that in the dependency instead of every route?",
                "a": "One place owns the transaction boundary: every route gets commit-on-success and rollback-on-error without repeating try/except, and the session is closed in finally. The cost is that a route cannot opt out silently - if it needs a different boundary it must say so explicitly. See get_session in app/db/base.py.",
            },
            {
                "q": "Why did app/db/base.py choose NullPool for SQLite?",
                "a": "The comment records the real failure: several background workers plus dashboard requests exhausted a fixed pool of 15 and later requests timed out. SQLite connections are cheap, so opening one per session removes the queue; the trade-off is per-request connect cost. Pooling is an optimisation only when connections are expensive and requests release them promptly.",
            },
            {
                "q": "app/api/routes.py declares session: Session = Depends(get_session) on route after route. What would break if a route created its own session?",
                "a": "It would bypass the commit/rollback/close contract and, worse, open a second connection while the dependency's session is still held - the leak described in the debugging case. The dependency makes the lifetime uniform and overridable in tests.",
            },
            {
                "q": "app/api/main.py opens session_scope() inside lifespan, not as a dependency. Why is that correct?",
                "a": "Startup work runs once per process, not once per request, so it does not belong in the request graph. session_scope gives it a commit/rollback/close boundary; a Depends would create a session per request that never needs it. See lifespan in app/api/main.py.",
            },
            {
                "q": "app/api/main.py enforces local-only access in a middleware, not in a dependency. When would a dependency be better?",
                "a": "Middleware sees every request, including static files and routes that never declare the dependency, which is what an access guard needs. A dependency is better when the check should inject a value - the authenticated user, a tenant id - or when it should apply only to a router. Here the guard only allows or refuses, so middleware fits.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then make fresh use the cache (use_cache=True) and predict the "
            "trace and the same_object result before running. Finally add a dependency that raises "
            "before its yield and explain why no exit line appears for it."
        ),
        "common_errors": [
            "Assuming a dependency runs once per application instead of once per request.",
            "Creating a second session (SessionLocal()) inside a route that already depends on get_session.",
            "Swallowing exceptions in the code after yield, so the rollback never happens.",
            "Expecting the response to change after yield cleanup - it has already been sent.",
            "Doing blocking I/O in an async dependency.",
        ],
        "modifications": [
            "Make fresh cached and compare the decision line.",
            "Add a dependency that depends on the same resource twice, once cached and once not.",
            "Override get_settings in a 'test' and assert the endpoint sees the fake.",
            "Add a dependency that raises HTTPException and observe that the endpoint is skipped.",
        ],
        "challenge": (
            "Implement a request-scoped cache keyed by (callable, security scopes) like FastAPI's, then "
            "prove with a test that two different paths share one instance while a use_cache=False path "
            "does not."
        ),
        "interview": [
            {"q": "Walk me through a FastAPI request from socket to response.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do dependencies with yield clean up, and what can go wrong?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you test an endpoint that depends on a database?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "be-error-handling": {
        "depth": "full",
        "intro": (
            "In one sentence: an API error is a contract - a status code, a stable body and a log line "
            "that lets you find the request later. This lesson separates domain errors from transport "
            "errors, maps them, and shows the two failure modes that hurt most: leaking internals and "
            "returning 200 for a failure."
        ),
        "what": (
            "Error handling is the design of what a client sees when a request cannot succeed: which "
            "status code, which machine-readable code, which human message, which field details, and "
            "what the server records privately. FastAPI gives you HTTPException, validation errors (422 "
            "by default) and exception handlers; the hard part is the taxonomy, not the syntax."
        ),
        "why": (
            "A client can only react to what you tell it: retry a 503, fix a 422, re-authenticate a 401, "
            "stop on a 403. A 200 with an error body breaks every generic client and every retry policy. "
            "Conversely, a stack trace or SQL in the response is an information leak. And without a "
            "request id, a user's screenshot cannot be traced to a log line."
        ),
        "where": [
            "Form and JSON endpoints in a web dashboard",
            "Background jobs that call third-party APIs",
            "Approval flows where a conflict is normal",
            "Webhook receivers that must distinguish retryable from permanent failures",
        ],
        "how": [
            "Something fails at a layer: Pydantic validation, a domain rule, a dependency (auth, database) or a bug.",
            "Domain code raises a domain error with meaning (NotFound, Conflict), not an HTTP concept - the domain should not import FastAPI.",
            "The API boundary maps domain errors to status codes: 404 missing, 409 conflicting state, 422 semantically invalid, 400 malformed, 429 too many.",
            "FastAPI's handlers turn HTTPException and RequestValidationError into responses; register your own for the domain base class so every route is consistent.",
            "The body is a stable envelope: code (machine), message (human), optional fields, request_id. The same shape for every error.",
            "Log server-side with the request id, the route, the exception and a traceback for 5xx only; 4xx is a client problem, logged at warning without noise.",
            "Decide retry semantics: 5xx, 429 and timeouts are transient; 4xx is not. Honour Retry-After, use backoff with jitter, and retry only idempotent operations or ones with an idempotency key.",
            "Test the error paths: each status, the envelope, and that the 500 body contains no internals.",
        ],
        "tradeoffs": [
            "Detail helps the client fix the request but leaks internals: field errors yes, SQL no.",
            "400 vs 422 is a convention - FastAPI defaults validation to 422. Consistency beats the choice.",
            "401 vs 403: unauthenticated vs authenticated-but-not-allowed. Mixing them makes clients re-login forever.",
            "Central handlers are consistent but can hide control flow; route-level HTTPException is explicit but easy to make inconsistent.",
            "Retrying improves success on transient faults but amplifies load and can double-submit without idempotency.",
            "Returning a conflict vs making the operation idempotent: the first is honest, the second is friendlier for retries.",
        ],
        "architecture": [
            "client -> route -> domain/service -> domain error -> API handler -> envelope -> client",
            "route -> HTTPException -> FastAPI default handler",
            "validation failure -> RequestValidationError -> 422",
            "unexpected exception -> 500 generic body + full traceback in the log with request_id",
            "log sink <- request_id <- every layer",
        ],
        "worked_example": (
            "In the output below r1 asks for a job that does not exist: 404 with a detail naming it. "
            "r2 and r3 send invalid payloads: 422 with the offending field. r4 succeeds and changes the "
            "state; r5 repeats it and gets 409 because the state changed - the conflict is real, not a "
            "bug. r6 asks for an unknown route: 404. r7 raises KeyError: the client sees a constant 500 "
            "while the log keeps the exception detail under the same request id. r8 is the anti-pattern: "
            "the buggy handler catches the 404 and returns 200 with ok=False, so a client that checks "
            "only the status believes the approval worked."
        ),
        "skeleton": """class ApiError(Exception):
    status = 500
    code = "internal_error"


# TODO: NotFound, Conflict, Unprocessable


def dispatch(request):
    # TODO: map ApiError to its status and envelope
    # TODO: map unexpected exceptions to a generic 500 and log them
    ...
""",
        "implementation": r"""class ApiError(Exception):
    status = 500
    code = "internal_error"
    public = "Something went wrong."

    def __init__(self, detail="", *, fields=None):
        super().__init__(detail or self.public)
        self.detail = detail
        self.fields = fields or {}


class BadRequest(ApiError):
    status = 400
    code = "bad_request"
    public = "The request is malformed."


class NotFound(ApiError):
    status = 404
    code = "not_found"
    public = "The resource does not exist."


class Conflict(ApiError):
    status = 409
    code = "conflict"
    public = "The resource is in a conflicting state."


class Unprocessable(ApiError):
    status = 422
    code = "validation_error"
    public = "Some fields are invalid."


JOBS = {1: {"id": 1, "title": "ML Engineer", "status": "prepared"}}
LOG = []


def approve(job_id, payload):
    job = JOBS.get(job_id)
    if job is None:
        raise NotFound(f"job {job_id}")
    if "approved" not in payload:
        raise Unprocessable("missing approved", fields={"approved": "required boolean"})
    if not isinstance(payload["approved"], bool):
        raise Unprocessable("approved must be boolean", fields={"approved": "expected boolean"})
    if job["status"] == "submitted":
        raise Conflict(f"job {job_id} is already submitted")
    job["status"] = "submitted" if payload["approved"] else "rejected"
    return {"id": job_id, "status": job["status"]}


def buggy_approve(job_id, payload):
    try:
        return approve(job_id, payload)
    except Exception as exc:
        return {"ok": False, "message": str(exc)}


def explode(job_id, payload):
    return JOBS[job_id]["missing_key"]


ROUTES = {"approve": approve, "buggy": buggy_approve, "explode": explode}


def dispatch(request):
    request_id = request["id"]
    try:
        handler = ROUTES.get(request["action"])
        if handler is None:
            raise NotFound(f"route {request['action']}")
        body = handler(request["job_id"], request["payload"])
        return 200, {"data": body, "request_id": request_id}
    except ApiError as exc:
        return exc.status, {
            "error": {
                "code": exc.code,
                "message": exc.public,
                "detail": exc.detail,
                "fields": exc.fields,
            },
            "request_id": request_id,
        }
    except Exception as exc:
        LOG.append(f"{request_id} {type(exc).__name__}: {exc}")
        return 500, {
            "error": {"code": "internal_error", "message": "Something went wrong."},
            "request_id": request_id,
        }


requests = [
    {"id": "r1", "action": "approve", "job_id": 7, "payload": {"approved": True}},
    {"id": "r2", "action": "approve", "job_id": 1, "payload": {}},
    {"id": "r3", "action": "approve", "job_id": 1, "payload": {"approved": "yes"}},
    {"id": "r4", "action": "approve", "job_id": 1, "payload": {"approved": True}},
    {"id": "r5", "action": "approve", "job_id": 1, "payload": {"approved": True}},
    {"id": "r6", "action": "missing", "job_id": 1, "payload": {}},
    {"id": "r7", "action": "explode", "job_id": 1, "payload": {}},
    {"id": "r8", "action": "buggy", "job_id": 7, "payload": {}},
]

for request in requests:
    status, body = dispatch(request)
    print(status, body)

print("server log:", LOG)
""",
        "line_notes": [
            "The status lives on the error class, not in the route: one mapping, everywhere.",
            "The public message is separate from the detail; only the detail is allowed to be specific.",
            "The generic handler logs the exception and returns a constant body - no traceback to the client.",
            "buggy_approve is the anti-pattern: it turns a 404 into a 200 and loses the error class.",
            "The request id appears in both the response and the log line, which is what makes support possible.",
        ],
        "expected_output": """404 {'error': {'code': 'not_found', 'message': 'The resource does not exist.', 'detail': 'job 7', 'fields': {}}, 'request_id': 'r1'}
422 {'error': {'code': 'validation_error', 'message': 'Some fields are invalid.', 'detail': 'missing approved', 'fields': {'approved': 'required boolean'}}, 'request_id': 'r2'}
422 {'error': {'code': 'validation_error', 'message': 'Some fields are invalid.', 'detail': 'approved must be boolean', 'fields': {'approved': 'expected boolean'}}, 'request_id': 'r3'}
200 {'data': {'id': 1, 'status': 'submitted'}, 'request_id': 'r4'}
409 {'error': {'code': 'conflict', 'message': 'The resource is in a conflicting state.', 'detail': 'job 1 is already submitted', 'fields': {}}, 'request_id': 'r5'}
404 {'error': {'code': 'not_found', 'message': 'The resource does not exist.', 'detail': 'route missing', 'fields': {}}, 'request_id': 'r6'}
500 {'error': {'code': 'internal_error', 'message': 'Something went wrong.'}, 'request_id': 'r7'}
200 {'data': {'ok': False, 'message': 'job 7'}, 'request_id': 'r8'}
server log: ["r7 KeyError: 'missing_key'"]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dashboard form kept saying 'saved' while nothing was saved. The route wrapped the work "
            "in try/except Exception and returned 200 with {'ok': False}; the front end only checked "
            "response.ok. Diagnose by printing the status and body for each failing action, then grep "
            "for broad excepts that return. Fix: domain errors map to 4xx, unexpected ones to 500, and "
            "the client checks the status. The same repo shows the browser-friendly alternative: "
            "app/api/routes.py returns _redirect(..., error=True) for form posts so the user lands back "
            "on the page with a message, while JSON/API callers get HTTPException(404). Choose per "
            "caller, not per programmer mood."
        ),
        "followups": [
            {
                "q": "Why not return 200 with an error object?",
                "a": "Because every generic client, proxy, retry library and metric keys off the status code. 200 means success; a body-level error hides the failure from all of them and makes retries impossible to reason about. Use the status for the class of outcome and the body for the details.",
            },
            {
                "q": "400 or 422 for a bad request body?",
                "a": "400 means malformed (not JSON, wrong content type); 422 means well-formed but semantically invalid (missing field, wrong type). FastAPI's validation handler uses 422 by default. Pick one convention for business validation and apply it everywhere - the exact number matters less than the consistency.",
            },
            {
                "q": "401 or 403?",
                "a": "401: who are you? Missing or expired credentials, so the client should authenticate. 403: I know who you are, you may not do this - re-authenticating will not help. Returning 401 for a permission failure makes clients loop on login.",
            },
            {
                "q": "What is safe to return in a 500?",
                "a": "A constant message, your machine code and the request id. Never the exception text, traceback, SQL, file paths or secrets - those are for the log, keyed by the request id. If the client needs something actionable, give it the id and a support path.",
            },
            {
                "q": "How do you make retries safe?",
                "a": "Retry only transient classes (timeouts, 429, 502/503/504), only idempotent requests or ones with an idempotency key, with exponential backoff and jitter, honouring Retry-After and with a cap. Never retry 400/401/403/404/409/422 - the same request will fail the same way.",
            },
        ],
        "spoken_answer": (
            "Error handling is a contract, not a try/except. I define a small set of domain errors, map "
            "them at the API boundary to status codes - 404 missing, 409 conflict, 422 invalid, 429 too "
            "many - and return one stable envelope with a machine code, a human message, field details "
            "and a request id. Unexpected exceptions become a generic 500 with the full traceback only "
            "in the log, never in the response. The client then knows what to do: fix, re-authenticate, "
            "stop, or retry with backoff. I test the error paths as seriously as the happy path, because "
            "the two classic bugs are a 200 hiding a failure and a stack trace reaching the user."
        ),
        "project_drill": [
            {
                "q": "app/api/routes.py sometimes raises HTTPException(404) and sometimes returns _redirect(..., error=True). Is that inconsistent?",
                "a": "No - it is per caller. A JSON/API client can act on a 404; a browser form post is better redirected back to a page with a message and a 303 so the user can fix the input. The mistake would be one convention for both. See _redirect in app/api/routes.py.",
            },
            {
                "q": "app/api/main.py returns JSONResponse({'detail': ...}, status_code=403) for remote clients. Why 403 and why JSON?",
                "a": "The request is refused, not redirected to a login, so 403 is honest, and the message deliberately does not reveal whether a token exists. JSON because the refused request may be an API call or a fetch; an HTML page would be unparseable.",
            },
            {
                "q": "app/apply/runner.py turns form outcomes into ApplyOutcome statuses and application states. Why not let Playwright exceptions bubble to the API?",
                "a": "A browser failure is expected input, not a bug: CAPTCHA, login, closed listing, unknown fields. Mapping it to a status plus a state transition (awaiting_human_verification, awaiting_approval) keeps the application row truthful and the run alive. Only truly unexpected errors become 'error' and a failed transition.",
            },
            {
                "q": "app/tracking/service.py transition() raises TransitionError, but runner._safe_transition catches it and logs a warning. Why both?",
                "a": "The state machine must refuse illegal moves loudly for every other caller - a silent history corruption is worse. The runner is a long batch: one bad application should not abort the run, so it catches, logs status.skipped and continues. Raise in the core, decide at the boundary.",
            },
            {
                "q": "app/apply/policy.py returns an AutomationDecision with a reason instead of raising when submission is not allowed.",
                "a": "Not being allowed to auto-submit is a normal outcome, not an error - it routes to a human. A decision object can be logged, shown and tested; an exception would need to be caught everywhere just to read the reason. Reserve exceptions for the unexpected.",
            },
        ],
        "exercise": (
            "Run the code. Then make buggy_approve re-raise and confirm r8 becomes a 404. Add a "
            "RateLimited error (status 429) carrying a Retry-After value, plus a request that triggers it."
        ),
        "common_errors": [
            "Returning 200 with {'error': ...}.",
            "Leaking exception text or a traceback in a 500.",
            "Using 401 for permission failures.",
            "Retrying non-retryable 4xx responses.",
            "Catching Exception in a route and returning success.",
            "No request id, so a user report cannot be traced.",
        ],
        "modifications": [
            "Map Unprocessable to 400 and compare what changes for clients.",
            "Add the request id to the server log line.",
            "Make approve idempotent: approving an already-submitted job returns 200 with the current state. Argue both sides.",
            "Add a handler for a new domain error without touching dispatch.",
        ],
        "challenge": (
            "Design the error taxonomy for the job agent - at least six domain errors across discovery, "
            "apply and tracking - with status codes, envelope fields and one test each."
        ),
        "interview": [
            {"q": "How do you design error responses for an API?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When 401 and when 403?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you decide what to retry?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-rag-doc-assistant": {
        "depth": "full",
        "intro": (
            "In one sentence: a RAG document assistant is a retrieval pipeline with a generation step "
            "bolted on, and the pipeline is where the quality lives. This drill walks the project from "
            "chunks to citations to recall@k, using this repo's RAG lab and exercises as the reference "
            "implementation."
        ),
        "what": (
            "A grounded assistant over a document set: ingest documents, split them into chunks that "
            "keep their source metadata, embed and index, retrieve the top-k for a question, optionally "
            "rerank, answer with citations, refuse when the evidence is missing, and evaluate retrieval "
            "and answers separately."
        ),
        "why": (
            "It is the most common applied-GenAI project in interviews and it exposes every real "
            "failure: bad text extraction, bad chunks, weak retrieval, confident unsupported answers. "
            "An interviewer is rarely impressed by a chat box; they are impressed by which stage you "
            "measured and what you did about it."
        ),
        "where": [
            "Study assistant over course notes",
            "Internal policy QA",
            "Support knowledge base",
            "Onboarding handbook search",
        ],
        "how": [
            "Ingest: read files and keep source, page and heading - extraction is a stage with its own failures (scanned PDFs, tables).",
            "Chunk: split on structure first (headings, sections), fixed windows with overlap as the fallback; each chunk keeps id, source and heading.",
            "Index: one vector per chunk plus the original text and metadata. A real system uses an embedding model and a vector index; this lesson uses character trigrams so the code is standard-library and deterministic.",
            "Retrieve: tokenise the query, score lexically (BM25) and semantically (cosine over trigram vectors), and keep only candidates with evidence.",
            "Fuse: reciprocal rank fusion merges the two rankings without calibrating their scores.",
            "Gate: refuse unless there is strong lexical evidence or a semantic winner that is both above a floor and clearly ahead of the runner-up.",
            "Answer: build the prompt from the kept chunks with numbered sources; the answer must cite them or refuse.",
            "Evaluate: a labelled set of question -> relevant chunk ids. recall@k for retrieval; faithfulness and answer relevance for generation.",
        ],
        "tradeoffs": [
            "Chunk size: small chunks retrieve precisely but lose context; large chunks keep context but dilute the vector and cost tokens.",
            "Lexical vs semantic: BM25 nails ids, names and error codes; embeddings handle paraphrase and morphology. Hybrid costs two indexes and a fusion step.",
            "Top-k: higher k raises recall and noise. Reranking buys precision back at latency.",
            "RRF vs weighted score: RRF needs no calibration but throws away score magnitude; a weighted blend uses magnitude but is query-dependent after normalisation.",
            "Refusal threshold: too loose and it answers without evidence; too strict and it refuses questions it could answer. Tune it on the labelled set, not by feel.",
            "Extractive vs generated answer: extraction is faithful by construction but reads badly; generation is fluent but needs citation checks.",
        ],
        "architecture": [
            "offline: documents -> loader -> chunks with metadata -> vectors -> index",
            "online: question -> tokens/vector -> lexical + semantic candidates -> RRF -> evidence gate -> prompt -> answer + citations",
            "evaluation: labelled questions -> recall@k; answers -> citation check / faithfulness",
        ],
        "worked_example": (
            "The 'meal cap' query is the whole lesson in one line. Lexically nothing matches: the "
            "document says 'Meals are capped' and the query says 'meal cap'. Character trigrams share "
            "'mea' and 'cap', so the semantic ranking puts the expenses chunk first and the hybrid "
            "retrieves it. Measured over four labelled queries, recall@3 goes from 0.75 lexical to 1.0 "
            "hybrid. The 'wifi code' query is refused because its best semantic score is small in "
            "absolute terms and barely ahead of the runner-up - the gate checks confidence, not just "
            "presence."
        ),
        "skeleton": """DOCS = {"handbook.md": "## Leave\\nCasual leave is 12 days."}


def chunks_from(name, text):
    # TODO: split on "## " headings, keep source and heading
    ...


def bm25(query):
    # TODO: term frequencies, idf, length normalisation
    ...


def trigrams(text):
    # TODO: character 3-grams, padded
    ...


def retrieve(query, mode="hybrid", k=3):
    # TODO: lexical + semantic rankings, filter evidence, fuse with RRF
    ...


def recall_at_k(mode, k=3):
    # TODO: count labelled queries whose relevant chunk is in the top k
    ...
""",
        "implementation": r"""import math
import re
from collections import Counter

DOCS = {
    "handbook.md": "\n".join([
        "## Leave",
        "Casual leave is 12 days a year. Sick leave needs a note after 3 days.",
        "## Laptops",
        "Laptops are replaced every four years. Report a lost laptop within 24 hours.",
        "## Expenses",
        "Submit expenses within 30 days. Meals are capped at 1200 INR per day.",
    ]),
    "it.md": "\n".join([
        "## VPN",
        "Use the company VPN for internal tools. Reset your password every 90 days.",
    ]),
}

STOP = {
    "a", "an", "and", "are", "at", "do", "does", "for", "how", "in", "is",
    "many", "of", "on", "the", "to", "what", "when", "with",
}


def words(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


def chunks_from(name, text):
    out, heading = [], "intro"
    for line in text.splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()
        elif line.strip():
            out.append(
                {"id": f"{name}#{heading}", "source": name, "heading": heading, "text": line.strip()}
            )
    return out


CHUNKS = [chunk for name, text in DOCS.items() for chunk in chunks_from(name, text)]
TOKENS = [words(chunk["text"]) for chunk in CHUNKS]
N = len(CHUNKS)
DF = Counter(token for tokens in TOKENS for token in set(tokens))
AVGDL = sum(len(tokens) for tokens in TOKENS) / N


def bm25(query):
    q = words(query)
    scores = []
    for tokens in TOKENS:
        tf = Counter(tokens)
        score = 0.0
        for term in q:
            if term not in tf:
                continue
            idf = math.log(1 + (N - DF[term] + 0.5) / (DF[term] + 0.5))
            score += idf * tf[term] * 2.5 / (tf[term] + 1.5 * (0.25 + 0.75 * len(tokens) / AVGDL))
        scores.append(score)
    return scores


def trigrams(text):
    padded = f"  {text.lower()}  "
    return Counter(padded[i:i + 3] for i in range(len(padded) - 2))


def cosine(a, b):
    dot = sum(value * b.get(key, 0) for key, value in a.items())
    norm_a = math.sqrt(sum(value * value for value in a.values()))
    norm_b = math.sqrt(sum(value * value for value in b.values()))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0


CHUNK_VECTORS = [trigrams(chunk["text"]) for chunk in CHUNKS]


def vector_scores(query):
    q = trigrams(query)
    return [cosine(q, vector) for vector in CHUNK_VECTORS]


def ranks(scores):
    return sorted(range(len(scores)), key=lambda i: (-scores[i], CHUNKS[i]["id"]))


def retrieve(query, mode="hybrid", k=3):
    lexical_scores = bm25(query)
    lexical = [i for i in ranks(lexical_scores) if lexical_scores[i] > 0]
    if mode == "lexical":
        return lexical[:k]
    semantic_scores = vector_scores(query)
    best = max(semantic_scores) if semantic_scores else 0.0
    semantic = [i for i in ranks(semantic_scores) if semantic_scores[i] >= 0.5 * best and best > 0]
    fused = Counter()
    for ranking in (lexical, semantic):
        for position, index in enumerate(ranking, 1):
            fused[index] += 1 / (60 + position)
    return sorted(fused, key=lambda i: (-fused[i], CHUNKS[i]["id"]))[:k]


def has_evidence(query, floor=0.1):
    scores = sorted(vector_scores(query), reverse=True)
    runner_up = scores[1] if len(scores) > 1 else 0.0
    return max(bm25(query)) >= 1.0 or (scores[0] >= floor and scores[0] >= 2 * runner_up)


def answer(query, k=3):
    if not has_evidence(query):
        return "I do not have enough evidence to answer that.", []
    best = CHUNKS[retrieve(query, k=k)[0]]
    return best["text"], [f"[1] {best['source']}#{best['heading']}"]


def check_citation(body, citations):
    cited = {citation.split("] ", 1)[1] for citation in citations}
    return any(chunk["text"] in body and chunk["id"] in cited for chunk in CHUNKS)


EVAL = [
    {"q": "how many casual leave days", "relevant": "handbook.md#Leave"},
    {"q": "when are laptops replaced", "relevant": "handbook.md#Laptops"},
    {"q": "meal cap", "relevant": "handbook.md#Expenses"},
    {"q": "vpn password reset", "relevant": "it.md#VPN"},
]


def recall_at_k(mode, k=3):
    hits = 0
    for item in EVAL:
        ids = [CHUNKS[i]["id"] for i in retrieve(item["q"], mode=mode, k=k)]
        hits += item["relevant"] in ids
    return hits / len(EVAL)


print("chunks:", len(CHUNKS))
for query in ["how many casual leave days", "meal cap", "where is the wifi code"]:
    body, citations = answer(query)
    print(f"Q: {query}")
    print(f"A: {body}")
    print(f"citations: {citations}")
print("citation check:", check_citation(*answer("how many casual leave days")))
print("recall@3 lexical:", recall_at_k("lexical"))
print("recall@3 hybrid:", recall_at_k("hybrid"))
""",
        "line_notes": [
            "Chunk ids are source#heading: they are both the citation and the debugging handle.",
            "BM25 is used only for ranking; the raw score is never shown to the user.",
            "The semantic side is character trigrams, not a neural embedding: deterministic and stdlib, it handles morphology but not synonyms. Swap it for a real model at the same seam.",
            "Candidates are filtered before fusion: an empty lexical list must not let irrelevant chunks in through RRF.",
            "The evidence gate judges the semantic winner by absolute score and margin, because cosine values are not comparable across queries.",
            "recall@k needs labels; without them you are testing vibes.",
        ],
        "expected_output": """chunks: 4
Q: how many casual leave days
A: Casual leave is 12 days a year. Sick leave needs a note after 3 days.
citations: ['[1] handbook.md#Leave']
Q: meal cap
A: Submit expenses within 30 days. Meals are capped at 1200 INR per day.
citations: ['[1] handbook.md#Expenses']
Q: where is the wifi code
A: I do not have enough evidence to answer that.
citations: []
citation check: True
recall@3 lexical: 0.75
recall@3 hybrid: 1.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user says 'meal cap' is answered with the leave policy. Do not touch k first. Print, per "
            "query, the lexical scores, semantic scores, kept candidates and fused order. Common causes "
            "in this order: (1) a stopword like 'is' wins the lexical match (the genai-rag-architecture "
            "entry in deep_topics.py shows exactly that bug); (2) ties are broken by insertion order, so "
            "results change between runs; (3) RRF is applied to the full ranking, so every chunk gets a "
            "fused score even with zero evidence - filter first; (4) the evidence gate checks one score "
            "while the answer comes from the other side. Fix the cheapest cause, then re-run both the "
            "failing query and the labelled set."
        ),
        "followups": [
            {
                "q": "Why chunk on headings instead of fixed windows?",
                "a": "The document already states its structure, so heading chunks keep one idea per chunk and give free metadata for citations and filters. Fixed windows are the fallback when there is no structure. The risk is a section that is too long - then split it further with overlap.",
            },
            {
                "q": "Why RRF instead of adding BM25 and cosine scores?",
                "a": "They live on different, query-dependent scales; adding them needs a weight you cannot justify. RRF uses only ranks, so it is robust without calibration. The cost is losing magnitude - a chunk that is barely first looks the same as one that is first by a mile.",
            },
            {
                "q": "Why keep source and heading with every chunk?",
                "a": "For citations (the user can check), for filtering (this tenant, this product), and for debugging (which document produced this bad chunk). An anonymous chunk cannot be trusted or fixed.",
            },
            {
                "q": "Why measure recall@k separately from answer quality?",
                "a": "They fail for different reasons. Low recall means no prompt can save the answer; high recall with bad answers means the prompt or the model is the problem. One metric would tell you 'bad' without telling you where.",
            },
            {
                "q": "What changes when you replace trigrams with a real embedding model?",
                "a": "The index becomes vectors from a trained model, so synonyms work - and you need normalisation, a fixed dimension, a model version and re-embedding on upgrade. The pipeline stays: chunk, score, filter, fuse, gate, cite. Trigrams handle morphology; embeddings handle meaning. The evaluation set is what tells you whether the swap helped.",
            },
        ],
        "spoken_answer": (
            "A RAG assistant is retrieval plus grounded generation. I ingest documents, chunk them along "
            "their structure, keep source and heading metadata, and index each chunk. At query time I run a "
            "lexical and a semantic ranking, filter out candidates without evidence, fuse the rankings with "
            "RRF, and only answer if the evidence is strong enough - otherwise I refuse. The answer cites "
            "the chunk ids, and a citation check verifies that the cited chunk actually contains the "
            "answer. I evaluate retrieval with recall@k on a labelled set before touching generation, "
            "because most bad answers start with a bad chunk. In this repo's RAG lab the meal-cap query "
            "goes from a lexical miss to a hybrid hit, which is exactly the failure the evaluation is for."
        ),
        "project_drill": [
            {
                "q": "mentor_code_proj_b.py's proj-rag-doc-assistant refuses when the best overlap is below 2 and keeps only chunks scoring at least half the best. Why the relative cutoff?",
                "a": "The absolute threshold decides whether to answer at all; the relative one decides what goes into the context. Half the best score is a cheap way to drop weakly matching chunks that would still be in the top-k. It is a heuristic - on a tiny corpus it can keep too much - but it is deterministic and explainable. See app/coach/content/mentor_code_proj_b.py.",
            },
            {
                "q": "The RAG lab chunks markdown by '##' headings (coding.py, rag-markdown-chunks). What do you lose when a heading section is huge?",
                "a": "Precision: one embedding must represent the whole section, so a question about one paragraph competes with everything else in it. The fix is a second split inside the section with overlap, keeping the heading in every child chunk's metadata. Structure first, size second.",
            },
            {
                "q": "Why does rag-recall-at-k exist as an exercise separately from answer quality?",
                "a": "Because retrieval is the upstream cause of most wrong answers and it is measurable without a model. Recall@k asks 'is the right chunk in the top k', which is cheap to compute and points at chunking, tokenisation or ranking. Faithfulness then asks whether the answer used it. See app/coach/content/coding.py.",
            },
            {
                "q": "rag-hybrid-fusion min-max normalises before a weighted blend. What is the catch that RRF avoids?",
                "a": "Min-max depends on the candidate set, so the same chunk gets different normalised scores for different queries and the weight stops meaning what you think. RRF only uses ranks, so it needs no calibration. The deep_topics.py RAG entry makes the same point in its project drill.",
            },
            {
                "q": "rag-faithfulness and rag-citation-check both catch unsupported answers. What does each catch that the other does not?",
                "a": "A citation check verifies that the cited chunk exists and supports the sentence (cheap, exact). Faithfulness judges whether every claim in the answer follows from the context, including claims with no citation. Citation check catches wrong pointers; faithfulness catches invented content.",
            },
            {
                "q": "extended.py's proj-rag-doc-assistant says 'Build the evaluation set before adding features.' Why?",
                "a": "Because without labels every improvement is a guess, and RAG has too many knobs - chunk size, k, fusion, prompt. A small labelled set gives you a baseline and tells you which stage is failing. Features added before it are unfalsifiable.",
            },
        ],
        "exercise": (
            "Run it. Change k to 1 for the evaluation and explain which query fails and why. Then add "
            "a synonym ('meal' -> 'meals', 'cap' -> 'capped') to the tokenizer and re-measure lexical recall."
        ),
        "common_errors": [
            "Blaming the LLM when retrieval returned the wrong chunk.",
            "Chunks without source metadata, so an answer cannot be checked.",
            "Tuning k before looking at the scores.",
            "Measuring answer quality on a system with no labelled retrieval set.",
            "Trusting a cosine threshold that was never calibrated across queries.",
        ],
        "modifications": [
            "Add a metadata filter (only it.md) and see when filtering beats ranking.",
            "Add overlapping windows inside long sections and compare recall.",
            "Add MRR next to recall@k.",
            "Replace trigrams with a hashed word vector and compare the two on the labelled set.",
        ],
        "challenge": (
            "Build a 20-query labelled set over three documents, measure recall@1/3/5 for lexical, "
            "semantic and hybrid, and decide - with numbers - whether the next improvement should be "
            "chunking, retrieval or generation."
        ),
        "interview": [
            {"q": "How do you detect a retrieval failure vs a generation failure?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why hybrid retrieval instead of embeddings alone?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you evaluate a RAG system?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-resume-parser": {
        "depth": "full",
        "intro": (
            "In one sentence: a resume parser is a set of small extractors, each with a confidence "
            "and a validator, evaluated field by field - because '95% accurate' usually means the "
            "email is fine and the skills are gone. This drill builds one from regexes and sections, "
            "then breaks it with a two-column layout."
        ),
        "what": (
            "Turn unstructured resumes (PDF, DOCX, pasted text) into validated structured fields - "
            "name, email, phone, years of experience, skills, education - each with a confidence and "
            "a source, feeding a review queue instead of silently trusting the output."
        ),
        "why": (
            "Input is noisy and heterogeneous: two columns, tables, scanned pages, different section "
            "names. Different fields have different costs: a wrong email breaks the application, a "
            "missing skill loses a candidate. A single accuracy number hides exactly that. And resumes "
            "are PII, so where the data goes matters as much as what you extract."
        ),
        "where": [
            "Recruiting and ATS intake",
            "Document intelligence in a job agent",
            "Candidate profile bootstrapping",
            "Screening systems that must explain a decision",
        ],
        "how": [
            "Ingest: PDF/DOCX to text per page; keep the page number for every field you later extract.",
            "Clean: whitespace, ligatures, hyphenation, repeated headers/footers; do not merge lines that were separate.",
            "Segment: find section headings by a dictionary (summary, experience, skills, education). Two-column PDFs often interleave lines, so segmentation must survive inline headings or use layout coordinates.",
            "Extract per field: regex for email/phone/dates, a dictionary for skills, date-range arithmetic for years, a model only for roles or free text.",
            "Validate: email shape, phone digit count, years within a plausible range, dates monotonic, skills in a canonical set.",
            "Score confidence per field: the extractor's base confidence times the validation factor; low confidence goes to review.",
            "Evaluate per field against ground truth: exact match for ids, set overlap (precision/recall) for skills, tolerance for years.",
            "Protect PII: local processing, redacted logs, retention limits, and never log raw resume text.",
        ],
        "tradeoffs": [
            "Rules vs models: rules are explainable, cheap and precise on formats; models handle variety but need data, cost and can hallucinate. Rules first, model where rules measurably fail.",
            "Per-field thresholds vs one global: per-field is correct but harder to explain; one threshold is simple and hides field differences.",
            "Recall vs precision: in recruiting, dropping a good candidate is usually worse than sending one extra to review - so lean recall and review.",
            "Store raw text vs fields: raw text allows re-parsing with a better version; it also keeps PII around. Store fields with provenance and a retention policy.",
            "Section heuristics vs layout model: heuristics are transparent; layout models handle columns but need training data and are harder to debug.",
        ],
        "architecture": [
            "upload -> text extraction (page-tagged) -> cleaning -> segmentation -> per-field extractors -> validators -> confidence -> review queue",
            "ground truth -> per-field metrics -> decide rules vs model",
            "PII: local storage, redacted logs, retention",
        ],
        "worked_example": (
            "The clean resume yields all five fields, but the name is flagged for review at 0.6 "
            "confidence even though it is correct - the flag is about confidence, not correctness. The "
            "two-column artifact is the interesting case: 'Skills: Python, SQL   Education: BCA, 2020' "
            "is one physical line, so the section splitter never sees a SKILLS heading and the skills "
            "extractor gets nothing. Skills become [] with confidence 0, field accuracy drops from 5/5 "
            "to 4/5, and the review queue grows. The email and years are still right, which is exactly "
            "why a single accuracy number would have hidden the failure."
        ),
        "skeleton": """import re

SECTIONS = {"summary", "experience", "skills", "education"}


def sections(text):
    # TODO: group lines under their heading
    ...


def parse(text):
    # TODO: regex email/phone/years, dictionary skills
    # TODO: return {field: {"value": ..., "confidence": ...}}
    ...


EXPECTED = {"email": "asha.rao@example.com"}
# TODO: compare field by field and report the misses
""",
        "implementation": r"""import re

KNOWN_SKILLS = {"python", "sql", "pandas", "power bi", "machine learning", "fastapi", "docker", "git"}
SECTIONS = {"summary", "experience", "skills", "education", "projects"}

RESUME = "\n".join([
    "Asha Rao",
    "asha.rao@example.com | +91 98765 43210 | Bengaluru",
    "",
    "Summary",
    "Data analyst with 4 years of experience turning messy data into reports.",
    "",
    "Experience",
    "Acme Corp - Data Analyst (2021 - 2025)",
    "",
    "Skills",
    "Python, SQL, Pandas, Power BI",
    "",
    "Education",
    "BCA, 2020",
])

MESSY = "\n".join([
    "Asha Rao",
    "asha.rao@example.com",
    "Skills: Python, SQL   Education: BCA, 2020",
    "4 years of experience",
])


def sections(text):
    grouped = {"header": []}
    current = "header"
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        key = line.rstrip(":").lower()
        if key in SECTIONS:
            current = key
            grouped.setdefault(current, [])
        else:
            grouped.setdefault(current, []).append(line)
    return grouped


def first_match(patterns, text):
    for pattern in patterns:
        match = re.search(pattern, text, re.I)
        if match:
            return match.group(1) if match.groups() else match.group(0)
    return None


def valid_email(value):
    return bool(value) and value.count("@") == 1 and "." in value.split("@")[1]


def valid_phone(value):
    return 10 <= len(re.sub(r"\D", "", value or "")) <= 13


def parse(text):
    parts = sections(text)
    flat = " ".join(line for lines in parts.values() for line in lines)
    skills_line = " ".join(parts.get("skills", []))
    skills = [s.strip() for s in skills_line.split(",") if s.strip()]
    known = [s for s in skills if s.lower() in KNOWN_SKILLS]

    email = first_match([r"[\w.+-]+@[\w-]+\.[\w.]+"], flat)
    phone = first_match([r"\+\d{2}[\s-]\d{5}[\s-]\d{5}", r"\+?\d{10,13}"], flat)
    years = first_match([r"(\d+)\s+years?"], flat)
    name = next((line for line in parts.get("header", []) if not re.search(r"@|\d", line)), None)
    return {
        "name": {"value": name, "confidence": 0.6 if name else 0.0},
        "email": {"value": email, "confidence": 0.95 if valid_email(email) else 0.3 if email else 0.0},
        "phone": {"value": phone, "confidence": 0.9 if valid_phone(phone) else 0.35 if phone else 0.0},
        "years": {"value": years, "confidence": 0.7 if years else 0.0},
        "skills": {"value": known, "confidence": 0.8 if known else 0.0},
    }


CASES = [
    ("clean", RESUME, {
        "name": "Asha Rao",
        "email": "asha.rao@example.com",
        "phone": "+91 98765 43210",
        "years": "4",
        "skills": ["Python", "SQL", "Pandas", "Power BI"],
    }),
    ("two-column artifact", MESSY, {
        "name": "Asha Rao",
        "email": "asha.rao@example.com",
        "phone": None,
        "years": "4",
        "skills": ["Python", "SQL"],
    }),
]

for label, text, expected in CASES:
    parsed = parse(text)
    correct = sum(parsed[field]["value"] == value for field, value in expected.items())
    print(f"== {label} ==")
    for field, result in parsed.items():
        match = "match" if result["value"] == expected[field] else "MISS"
        flag = "review" if result["confidence"] < 0.7 else "ok"
        print(f"{field:<6} {str(result['value']):<44} conf={result['confidence']:.2f} {match:<5} {flag}")
    print(f"field accuracy: {correct}/{len(expected)}")
    print("needs review:", [f for f, r in parsed.items() if r["confidence"] < 0.7] or "none")
""",
        "line_notes": [
            "Sections are detected before any field: most extraction failures are segmentation failures.",
            "Confidence combines the extractor's base trust with a validation check - a match is not automatically a fact.",
            "The name heuristic is deliberately low-confidence: it is a guess, so it goes to review even when right.",
            "Skills are compared against a canonical dictionary, so 'power bi' and 'Power BI' collapse to one value.",
            "The expected dict is the ground truth; comparing value by value is what turns 'it works' into a number.",
        ],
        "expected_output": """== clean ==
name   Asha Rao                                     conf=0.60 match review
email  asha.rao@example.com                         conf=0.95 match ok
phone  +91 98765 43210                              conf=0.90 match ok
years  4                                            conf=0.70 match ok
skills ['Python', 'SQL', 'Pandas', 'Power BI']      conf=0.80 match ok
field accuracy: 5/5
needs review: ['name']
== two-column artifact ==
name   Asha Rao                                     conf=0.60 match review
email  asha.rao@example.com                         conf=0.95 match ok
phone  None                                         conf=0.00 match review
years  4                                            conf=0.70 match ok
skills []                                           conf=0.00 MISS  review
field accuracy: 4/5
needs review: ['name', 'phone', 'skills']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A parser reports 95% accuracy but recruiters say skills are lost. The aggregate is "
            "dominated by email and phone - easy, frequent fields. Slice the metric per field: skills "
            "recall is low. Before tuning the extractor, print the section lengths: if skills is empty, "
            "the bug is segmentation, not extraction. Then handle inline headings and multi-column "
            "order. Do not add a model before you know which stage failed. app/materials/truthfulness.py "
            "is the same discipline in the other direction: it validates each claim in a generated "
            "document against the profile instead of trusting the generator."
        ),
        "followups": [
            {
                "q": "Why per-field confidence instead of one accuracy number?",
                "a": "Because fields fail differently and the consequences differ: a wrong email is fatal, a missing skill is a lost candidate, a wrong name is embarrassing. Per-field confidence routes each field to review on its own and tells you which extractor to fix.",
            },
            {
                "q": "Why rules before models?",
                "a": "Rules are deterministic, explainable, free and precise on structured fields (email, phone). A model earns its place where rules measurably fail - free-text roles, unusual layouts - and then you evaluate it against the same ground truth. Starting with a model hides which errors are layout errors.",
            },
            {
                "q": "How do you handle a two-column resume?",
                "a": "Prefer layout-aware extraction (coordinates, blocks) over raw text order; if you only have text, detect interleaved lines and split them on large gaps or repeated inline headings, then re-segment. The failure to design for is exactly the one in the lesson: an inline 'Skills: ... Education: ...' line that never becomes two sections.",
            },
            {
                "q": "How do you evaluate a parser?",
                "a": "A labelled set with per-field ground truth: exact match for email/phone/name, tolerance for years, precision/recall for skills. Report per field, not one number, and include the review-queue rate - a parser that is right but uncertain is a different product from one that is wrong.",
            },
            {
                "q": "What about PII?",
                "a": "Process locally where possible, log only field names and confidence (never raw text), store with retention and access control, and delete on request. The materials pipeline in this repo keeps documents local and validates contact details against the profile rather than inventing them.",
            },
        ],
        "spoken_answer": (
            "A resume parser is a pipeline of small extractors, not one model. I extract text per "
            "page, clean it, segment it into sections, then extract each field with the cheapest tool "
            "that works: regex for email and phone, a dictionary for skills, date arithmetic for years, "
            "a model only where rules measurably fail. Every field gets a confidence from its extractor "
            "times a validation factor, and low confidence goes to a human instead of being trusted. I "
            "evaluate per field against ground truth, because an aggregate hides the broken field - "
            "usually skills, usually because segmentation failed on a two-column layout. And since "
            "resumes are PII, processing stays local and logs stay redacted."
        ),
        "project_drill": [
            {
                "q": "mentor_code_proj_a.py's proj-resume-parser assigns a fixed confidence per regex and flags a human only when the value is None. What is wrong with that?",
                "a": "Confidence is a property of the match, not of the extractor: a phone matched as '+91 98765 43210' deserves more trust than a bare 10-digit match inside a date range. And a low-confidence value is never flagged if it exists, so review only happens on total failure. Better: base confidence x validation factor, and review when confidence is low even if a value is present. See app/coach/content/mentor_code_proj_a.py.",
            },
            {
                "q": "extended.py's proj-resume-parser says 'Store the source page for every extracted field so a human can verify.' Why page-level provenance?",
                "a": "A reviewer needs to check the claim in seconds; a field without a location forces them to re-read the whole document. It also lets you debug extraction by page. The cost is more metadata and the PII that comes with it.",
            },
            {
                "q": "app/materials/truthfulness.py fails a generated document when it claims more years than the profile or contains an unknown email. How is that the same discipline as parsing?",
                "a": "It is per-field validation against a trusted source: years against profile.years_experience, emails against profile.email, and a phone flagged when the profile has none. Parsing validates extracted values against formats and expectations; generation validates claims against the profile. The failure mode - a plausible but unsupported value - is identical.",
            },
            {
                "q": "app/db/models.py ResumeVersion keeps kind, format, content_hash, content_text, keywords and truthfulness notes. Why store versions and hashes instead of overwriting one file?",
                "a": "An application points at the exact document it submitted (resume_id, cover_letter_id). Versions preserve that evidence, the hash detects duplicates and changes, and the truthfulness notes travel with the document. Overwriting would make yesterday's submission unreproducible.",
            },
            {
                "q": "In app/api/routes.py, a missing required upload field re-renders the form with status 400 instead of raising 422. Why?",
                "a": "The caller is a browser form, not a JSON client: a re-rendered page with a message is actionable, while a 422 JSON body would be shown to a person as raw text. Same distinction as _redirect with error=True. The status is still honest - 400 - but the body is for a human.",
            },
        ],
        "exercise": (
            "Run it. Then add a 'linkedin' field with its own validator and expected value, and set "
            "the review threshold to 0.8 - list everything that now goes to review and decide whether "
            "that is better."
        ),
        "common_errors": [
            "Reporting one aggregate accuracy.",
            "Parsing sections before checking extraction quality.",
            "A fixed confidence per regex regardless of the match.",
            "Logging the raw resume text.",
            "Trusting a value just because it is non-empty.",
        ],
        "modifications": [
            "Parse date ranges in the experience section into years and compare with the 'N years' claim.",
            "Print section lengths before parsing to diagnose segmentation.",
            "Redact email and phone in any debug output.",
            "Add a second layout (two-column with coordinates) and measure the delta.",
        ],
        "challenge": (
            "Take ten resumes with ground truth, measure per-field precision/recall for rules only, "
            "then decide which single field justifies a model and prove it with the same metric."
        ),
        "interview": [
            {"q": "How do you evaluate a resume parser?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle a two-column resume?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "When would you use a model instead of regexes?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-autonomous-job-agent": {
        "depth": "full",
        "intro": (
            "In one sentence: an autonomous job agent is a pipeline with a policy gate - discover, "
            "judge, prepare, approve, submit, track - where autonomy is bounded by evidence and a "
            "human. This drill simulates the decision core of the job agent in this repo: "
            "eligibility, scoring, policy and the approval state machine."
        ),
        "what": (
            "An assistant that discovers listings, deduplicates them, extracts requirements, produces "
            "an eligibility verdict, scores the match, prepares materials, queues anything risky for "
            "approval, submits only where policy allows, and tracks every application in a state "
            "machine with an audit trail."
        ),
        "why": (
            "Job search is repetitive, but blind auto-application is harmful: it spams employers, "
            "violates platform terms and burns the candidate's reputation. The interesting engineering "
            "is not the browser automation - it is the judgement: is this role eligible, is this "
            "submission allowed, what happens when a fact is unknown, and how does a human approve "
            "without redoing the work?"
        ),
        "where": [
            "Personal job search assistant",
            "Application preparation and tracking",
            "Recruiting-side screening (the mirror problem)",
            "Any workflow with an approval gate",
        ],
        "how": [
            "Discover from feeds/ATS/search; canonicalise the URL and hash it - the unique url_hash makes deduplication a lookup, not a scan.",
            "Verify the listing (live page, official domain) before spending work on it.",
            "Extract requirements (degree, batch, experience, skills, location, deadline) deterministically, with the LLM allowed to add but never to remove a fact.",
            "Evaluate eligibility into one of four verdicts: ELIGIBLE, POTENTIALLY (a fact is unknown), NOT ELIGIBLE (a disclosed criterion fails), INSUFFICIENT (nothing to evaluate). A missing fact is never a pass.",
            "Score the match from weighted components (skills, education, experience, projects, location, opportunity) and apply gates: a hard blocker caps the total below the prepare threshold.",
            "Decide the workflow: manual, assisted or automated. Automated requires ALL of: platform policy automated, live submission enabled and domain authorised, listing verified, candidate eligible, score above threshold, answers known.",
            "Prepare materials and queue approvals for anything unknown (a form field, a CAPTCHA, a confirmation).",
            "A human decides. Approved answers are persisted back into the paused state and reused on the next attempt.",
            "Submit only if allowed; record confirmation evidence, not just a click.",
            "Track through a state machine with history; every transition is validated and logged.",
        ],
        "tradeoffs": [
            "Autonomy vs safety: more automation means more volume and more risk. The default should be manual-only and the exceptions explicit.",
            "Precision vs recall in matching: a low threshold floods the approval queue; a high one misses roles.",
            "Deterministic extraction vs LLM: deterministic is explainable and testable; the LLM handles messy descriptions but can invent. Let it add, never remove.",
            "Hard blocker cap vs subtract: a cap is simple and monotone; subtraction can be outweighed by high component scores.",
            "Auto-submit budget: bounded autonomy per run is easier to audit than per-application rules alone.",
            "Approval friction vs throughput: every approval costs a human, but an unapproved submission is worse.",
        ],
        "architecture": [
            "discovery: sources -> canonical URL -> dedupe -> verification -> requirements",
            "domain: eligibility verdict + weighted score + blockers -> band",
            "apply: policy decision -> materials -> approval queue -> form fill -> confirmation",
            "tracking: state machine, approvals, audit log",
            "api: dashboard shows verdict, reasons, score breakdown and the approval",
        ],
        "worked_example": (
            "In the simulation below j1 passes every check, scores 100.0 and is submitted "
            "automatically - the one auto-submit of the run. j2 fails the remote requirement: its "
            "component score would be 88, but the blocker caps it at 40 and it stays manual. j3 has an "
            "unknown experience fact: POTENTIALLY, so it goes to the approval queue; after approval it "
            "is submitted. j4 scores 92.5 but the auto budget is spent, so it is queued and then "
            "rejected by the human. j5 is eligible and scores 77.5, but its domain is not authorised, "
            "so it stays manual. Finally the state machine refuses submitted -> awaiting_approval."
        ),
        "skeleton": """JOBS = [{"id": "j1", "remote": True, "skills": {"python"}, "min_years": 0}]
PROFILE = {"skills": {"python"}, "remote_only": True, "years": 0.5}
AUTO_BUDGET = 1


def eligibility(job, profile):
    # TODO: fail / unknown / note per criterion, then a verdict
    ...


def score(job, profile):
    # TODO: weighted components
    ...


def decide(job, profile, verdict):
    # TODO: manual / assisted / automated, with a reason
    ...


# TODO: state machine with validated transitions and an approval queue
""",
        "implementation": r"""from dataclasses import dataclass


@dataclass
class Job:
    id: str
    title: str
    skills: set
    remote: bool
    salary: int
    min_years: int
    domain: str


@dataclass
class Profile:
    skills: set
    remote_only: bool
    min_salary: int
    years: float


JOBS = [
    Job("j1", "ML Engineer", {"python", "ml", "sql"}, True, 140, 0, "greenhouse.io"),
    Job("j2", "Data Engineer", {"python", "sql"}, False, 120, 1, "greenhouse.io"),
    Job("j3", "MLOps Engineer", {"python", "docker"}, True, 130, 1, "greenhouse.io"),
    Job("j4", "GenAI Intern", {"python", "ml"}, True, 90, 0, "greenhouse.io"),
    Job("j5", "Platform Engineer", {"python", "go"}, True, 150, 0, "workday.com"),
]
PROFILE = Profile({"python", "ml", "sql"}, remote_only=True, min_salary=100, years=0.5)
AUTHORISED = {"greenhouse.io"}
THRESHOLD = 85
AUTO_BUDGET = 1


def eligibility(job, profile):
    checks = []
    if profile.remote_only and not job.remote:
        checks.append(("location", "fail", "not remote"))
    if job.min_years > profile.years + 1:
        checks.append(("experience", "fail", f"needs {job.min_years}+ years"))
    elif job.min_years > profile.years:
        checks.append(("experience", "unknown", f"needs {job.min_years} years; profile has internships only"))
    if job.salary < profile.min_salary:
        checks.append(("salary", "note", f"{job.salary} below preferred {profile.min_salary}"))
    if any(status == "fail" for _, status, _ in checks):
        verdict = "NOT ELIGIBLE"
    elif any(status == "unknown" for _, status, _ in checks):
        verdict = "POTENTIALLY ELIGIBLE - VERIFY"
    else:
        verdict = "ELIGIBLE"
    return verdict, [reason for _, status, reason in checks if status != "pass"]


def score(job, profile):
    skills = len(job.skills & profile.skills) / len(job.skills)
    remote = 1.0 if job.remote else 0.4
    salary = 1.0 if job.salary >= profile.min_salary else 0.5
    experience = 1.0 if job.min_years <= profile.years else 0.5 if job.min_years <= profile.years + 1 else 0.2
    total = 100 * (0.45 * skills + 0.2 * remote + 0.15 * salary + 0.2 * experience)
    return round(total, 1)


def decide(job, profile, verdict):
    total = score(job, profile)
    if job.domain not in AUTHORISED:
        return total, "manual", "domain is not authorised"
    if verdict == "NOT ELIGIBLE":
        return min(total, 40.0), "manual", "hard eligibility failure"
    if verdict != "ELIGIBLE":
        return total, "assisted", "verify: " + "; ".join(reasons)
    if total < THRESHOLD:
        return total, "assisted", f"score below {THRESHOLD}"
    return total, "automated", "high confidence"


TRANSITIONS = {
    "matched": {"prepared"},
    "prepared": {"awaiting_approval", "submitted"},
    "awaiting_approval": {"submitted", "rejected"},
    "submitted": set(),
}


def transition(app, status):
    if status not in TRANSITIONS[app["status"]]:
        raise ValueError(f"cannot move {app['status']} -> {status}")
    app["status"] = status


apps = {}
approvals = []
auto_used = 0
for job in JOBS:
    verdict, reasons = eligibility(job, PROFILE)
    total, workflow, why = decide(job, PROFILE, verdict)
    apps[job.id] = {"job": job.id, "status": "matched", "score": total}
    transition(apps[job.id], "prepared")
    if workflow == "automated" and auto_used < AUTO_BUDGET:
        transition(apps[job.id], "submitted")
        auto_used += 1
        outcome = "submitted automatically"
    elif workflow == "manual":
        outcome = "skipped: " + why
    else:
        transition(apps[job.id], "awaiting_approval")
        question = why if workflow == "assisted" else "auto-submit budget spent; approve?"
        approvals.append({"job": job.id, "question": question})
        outcome = "approval queued"
    print(f"{job.id} {job.title:<15} {verdict:<32} score={total:5.1f} {workflow:<9} {outcome}")

print("approval queue:", [a["job"] for a in approvals])
for approval in approvals[:1]:
    transition(apps[approval["job"]], "submitted")
    print(f"human approved {approval['job']} -> {apps[approval['job']]['status']}")
for approval in approvals[1:]:
    transition(apps[approval["job"]], "rejected")
    print(f"human rejected {approval['job']} -> {apps[approval['job']]['status']}")

try:
    transition(apps["j1"], "awaiting_approval")
except ValueError as exc:
    print("invalid transition:", exc)

print("final:", {key: value["status"] for key, value in apps.items()})
""",
        "line_notes": [
            "A verdict is a summary of checks, not a boolean: the reasons travel with it.",
            "A missing fact produces 'unknown', never 'pass' - the conservative default.",
            "The score is capped by a blocker instead of being reduced, so no component can compensate.",
            "The policy decision needs every condition at once; one missing authorisation drops it to manual.",
            "The auto-submit budget is what keeps autonomy bounded even when every check passes.",
            "Transitions are validated: the state machine is the audit trail, not a string assignment.",
        ],
        "expected_output": """j1 ML Engineer     ELIGIBLE                         score=100.0 automated submitted automatically
j2 Data Engineer   NOT ELIGIBLE                     score= 40.0 manual    skipped: hard eligibility failure
j3 MLOps Engineer  POTENTIALLY ELIGIBLE - VERIFY    score= 67.5 assisted  approval queued
j4 GenAI Intern    ELIGIBLE                         score= 92.5 automated approval queued
j5 Platform Engineer ELIGIBLE                         score= 77.5 manual    skipped: domain is not authorised
approval queue: ['j3', 'j4']
human approved j3 -> submitted
human rejected j4 -> rejected
invalid transition: cannot move submitted -> awaiting_approval
final: {'j1': 'submitted', 'j2': 'prepared', 'j3': 'submitted', 'j4': 'rejected', 'j5': 'prepared'}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The agent 'stopped applying'. Do not change the threshold. Read the decision reason for "
            "each job: live submission disabled (dry run), domain not in the authorised list, listing "
            "unverified, verdict not ELIGIBLE, score below threshold, or pending approvals. "
            "app/apply/policy.py encodes each branch with a reason string - log it. If an application "
            "is stuck, read status_history, not just status: a transition may have been skipped "
            "(runner._safe_transition logs status.skipped) or an approval may still be pending. The "
            "wrong fix is lowering the threshold to make the queue move."
        ),
        "followups": [
            {
                "q": "Why is the default manual-only?",
                "a": "Because the agent acts in the world on the candidate's behalf and platforms have rules. A default of automation makes every missing configuration a live submission. Manual-only fails safe: the operator must opt in per domain and per run.",
            },
            {
                "q": "Why keep a human approval gate if the agent is good?",
                "a": "The agent's failure mode is confident wrong answers - an unknown form field, a stale listing, an ambiguous question. Approval is cheap relative to a wrong submission, and it creates a place to record the decision. Automate the preparation, not the judgement.",
            },
            {
                "q": "Why cap the score at 40 when there is a blocker instead of subtracting points?",
                "a": "A hard blocker is disqualifying, not a penalty: with a cap no combination of nice components can push it into the prepare band, and the ordering stays monotone. Subtraction can be outweighed by a strong skills score, which is exactly the bug the cap prevents.",
            },
            {
                "q": "Why is a missing fact 'POTENTIALLY ELIGIBLE - VERIFY' instead of eligible?",
                "a": "Because treating unknown as pass silently relaxes an employer's requirement. The verdict is about what is known: nothing disclosed rules the candidate out, but something is unverified. A human or the listing must resolve it.",
            },
            {
                "q": "How do you measure an agent like this?",
                "a": "Not by applications sent. Track eligibility precision (of the ones you applied to, how many were truly eligible), false negatives (good roles skipped), approval-queue quality, interview rate and time saved. Application count is the vanity metric the whole design is trying to avoid.",
            },
        ],
        "spoken_answer": (
            "An autonomous job agent is a pipeline with a policy gate. I discover and deduplicate "
            "listings, extract requirements, and produce an eligibility verdict where a missing fact "
            "is 'verify', never a pass. Then I score the match, but a hard blocker caps the score no "
            "matter how good the other components are. Submission is allowed only when every condition "
            "holds: the platform policy, an authorised domain, a verified listing, an eligible "
            "candidate, a high score and known answers. Otherwise it goes to a human approval queue, "
            "and the state machine records every transition. The point is not to send more "
            "applications - it is to prepare well and never act unapproved. I would measure eligibility "
            "precision and interview rate, not application count."
        ),
        "project_drill": [
            {
                "q": "app/apply/policy.py requires ALL conditions for automated submission but special-cases localhost. Why is the harness allowed?",
                "a": "The local ATS harness is the only way to verify the full submit path end-to-end without touching a third party. It is explicitly not a remote domain, and the exception is narrow (LOCAL_HOSTS) - the same code path proves the automation works while real domains still need authorisation.",
            },
            {
                "q": "AutomationDecision.requires_approval defaults to True and is set False only in the automated branch. Why that default?",
                "a": "Defaults decide what happens when a branch forgets to set it: True is the safe outcome. The automated branch must earn False explicitly. The same idea is why a new application starts in a conservative workflow in the database.",
            },
            {
                "q": "In app/domain/eligibility.py a preference mismatch (relocation, unpaid) is a NOTE with blocking=False, while a missing fact is UNKNOWN and blocking. Why the distinction?",
                "a": "A mandatory criterion and a preference have different consequences: the first can make the candidate ineligible, the second should inform but not reject. Mixing them either rejects candidates for a preference or lets a real requirement pass. The checks list records which is which.",
            },
            {
                "q": "app/domain/scoring.py multiplies the weighted total by (0.6 + 0.4 * relevance) instead of adding relevance as another weighted component. Why?",
                "a": "Relevance is a gate, not a trade-off: a perfectly matched Python role with no AI/data relevance should not outrank a genuine AI role by being strong on skills. A multiplier preserves the ordering within a relevant family and shrinks everything else. Weights would let the other components compensate.",
            },
            {
                "q": "app/apply/runner.py handles CAPTCHA or login by transitioning to awaiting_human_verification and requesting an approval. Why not retry or bypass?",
                "a": "Bypassing is both unethical and brittle, and retrying a CAPTCHA is pointless. The correct behaviour is to stop, keep the screenshot and filled values in paused_state, and ask the human to complete it. The agent resumes after the human acts.",
            },
            {
                "q": "In app/api/routes.py, approving an 'answer' approval writes into application.paused_state['approved_answers'], and runner.attempt_application reads it back. Why round-trip through the paused state?",
                "a": "The human decision has to survive until the next attempt, which may be a different request or process. The paused state is the durable handoff between the approval UI and the runner; keeping it on the application row keeps the decision with the thing it applies to.",
            },
        ],
        "exercise": (
            "Run it. Set AUTO_BUDGET to 0 and predict every line before running. Then set it to 2 "
            "and predict who gets the second automatic submission."
        ),
        "common_errors": [
            "Treating autonomy as the goal instead of the exception.",
            "Letting an unknown requirement pass as eligible.",
            "Trusting a submit click without confirmation evidence.",
            "Lowering the threshold to clear an approval queue.",
            "Skipping the state machine and writing status directly.",
        ],
        "modifications": [
            "Add a rejection reason to the approval row and print it.",
            "Make the score weights configurable and show the band changes.",
            "Add an approval for an unknown form field and wire its value into the next attempt.",
            "Add a paused state for a CAPTCHA and resume after approval.",
        ],
        "challenge": (
            "Write the policy matrix for five platforms (manual, assisted, automated) with the exact "
            "conditions and one test per branch, then justify the default in one paragraph."
        ),
        "interview": [
            {"q": "Where must a human stay in the loop?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you stop an agent from spamming employers?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you measure whether the agent is any good?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
