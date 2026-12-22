"""Deep-topic blueprints, batch BC: Kubernetes, the OWASP Top 10, news-feed
design, integration tests, HTTP caching and text-to-speech.

Six full-depth entries, one from each of six tracks. Each follows the
hand-written format: the mechanism, real trade-offs, a runnable example with
its exact output, a debugging case, five answered follow-ups, a spoken answer
and a project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ops-k8s": {
        "depth": "full",
        "intro": (
            "In one sentence: Kubernetes is a set of control loops - you declare the state you want, "
            "controllers compare it with the state they observe, and the scheduler places each pod on a "
            "node that can satisfy its resource requests. This lesson goes past the definition: the "
            "object hierarchy, the rolling-update budget, a runnable reconciler with its exact output, "
            "a Pending-pod debugging case and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Kubernetes is a container orchestrator built around a declarative API. You submit objects - "
            "Pods, Deployments, Services, ConfigMaps - to the API server, which validates them and stores "
            "them in etcd. Controllers watch those objects and reconcile the real world towards them: the "
            "Deployment controller manages ReplicaSets, the ReplicaSet controller creates and deletes "
            "Pods, the scheduler binds Pods to nodes, and the kubelet on each node runs the containers and "
            "reports status. You normally describe a workload with a Deployment; the Pod is the unit that "
            "actually runs, and it can hold several containers sharing a network namespace and volumes."
        ),
        "why": (
            "It gives you self-healing (a failed pod is recreated), rolling updates with an explicit "
            "availability budget, bin-packing across machines, stable service discovery and one API for "
            "configuration and secrets. The price is a control plane to operate and a layer of "
            "indirection between you and the container - most incidents are about understanding that "
            "layer, not about the image itself."
        ),
        "where": [
            "Deploying a FastAPI or ML inference service with several replicas",
            "Batch and scheduled jobs that must run somewhere reliable",
            "Multi-service applications that need internal DNS and load balancing",
            "Ephemeral preview environments created per branch",
        ],
        "how": [
            "You apply a manifest; the API server validates it and stores the object in etcd.",
            "The Deployment controller creates or updates a ReplicaSet with the desired template and replica count.",
            "The ReplicaSet controller creates or deletes Pods to match that count.",
            "The scheduler filters nodes that cannot fit the pod's requests (CPU, memory, affinity, taints) and scores the rest, then binds the pod.",
            "The kubelet on the chosen node pulls the image, starts the containers and runs startup, liveness and readiness probes.",
            "Readiness decides whether the pod becomes an endpoint of a Service; liveness decides whether the container is restarted.",
            "During a rolling update the Deployment replaces pods while keeping availability between maxUnavailable and maxSurge.",
            "A container that keeps exiting is restarted with exponential backoff - the visible CrashLoopBackOff state.",
        ],
        "tradeoffs": [
            "Requests vs limits: requests reserve capacity for scheduling; limits are enforced at runtime (CPU throttling, memory OOMKill). Set requests from real usage and limits around the burst you accept.",
            "Rollout speed vs availability: a bigger maxSurge rolls faster and costs extra capacity; maxUnavailable goes faster but drops serving capacity.",
            "Node headroom vs cost: spare capacity absorbs spikes and rolling updates; tight packing is cheaper but leaves pods Pending exactly when you need them.",
            "Managed control plane vs self-hosted: managed removes etcd/upgrade work but costs money and limits how you debug the control plane.",
            "Deployment vs StatefulSet: Deployments treat pods as interchangeable; stateful workloads need stable identity and per-pod storage.",
            "Probe strictness vs availability: an aggressive liveness probe restarts a slow-starting container that was actually fine.",
            "Autoscaling speed vs stability: HPA reacts on a metrics delay, so it scales after the load, and scale-down needs a stabilisation window or it flaps.",
        ],
        "architecture": [
            "control plane: API server (the only entry point to state), etcd (the store), scheduler (placement), controller manager (reconciliation loops)",
            "worker node: kubelet (pod lifecycle and probes), container runtime (for example containerd), kube-proxy or an eBPF dataplane (Service routing)",
            "object chain: Deployment -> ReplicaSet -> Pod -> containers; a Service selects Pods by label; an Ingress routes HTTP to Services",
            "this lesson: a scheduler (requests against node capacity) and a reconciler (desired against observed), the two loops in miniature",
        ],
        "worked_example": (
            "Run the code below. Three replicas are wanted, both nodes have 4 CPU, every pod requests "
            "2 CPU, and the image rolls from app:v1 to app:v2 with maxSurge=1 and maxUnavailable=0. "
            "Step 1 creates app-4, marks app-3 and app-4 ready, and only then terminates app-1 - because "
            "four pods are available and removing one still leaves the desired three. The cycle repeats: "
            "app-5 replaces app-2, then app-6 replaces app-3. The scheduler's first-fit packing puts two "
            "pods on node-a and one on node-b, with nothing pending. Note what the example does not "
            "model: real probes take time, the scheduler also scores nodes, and terminating a pod is not "
            "instant - graceful termination overlaps the next steps."
        ),
        "skeleton": """NODES = {"node-a": 4, "node-b": 4}

desired = {"replicas": 3, "image": "app:v2"}
pods = [
    {"name": "app-1", "image": "app:v1", "cpu": 2, "ready": True},
    {"name": "app-2", "image": "app:v1", "cpu": 2, "ready": True},
    {"name": "app-3", "image": "app:v1", "cpu": 2, "ready": False},
]
next_id = 4


def schedule(pods, nodes):
    # TODO: first-fit by cpu request, return (placed, pending)


def reconcile(desired, pods, nodes):
    # TODO: create a surge pod, probe readiness, terminate one old pod,
    # then schedule and log the step, until every pod matches desired
""",
        "implementation": """NODES = {"node-a": 4, "node-b": 4}
MAX_SURGE, MAX_UNAVAILABLE = 1, 0

desired = {"replicas": 3, "image": "app:v2"}
pods = [
    {"name": "app-1", "image": "app:v1", "cpu": 2, "ready": True},
    {"name": "app-2", "image": "app:v1", "cpu": 2, "ready": True},
    {"name": "app-3", "image": "app:v1", "cpu": 2, "ready": False},
]
next_id = 4


def schedule(pods, nodes):
    used = {name: 0 for name in nodes}
    placed, pending = [], []
    for pod in pods:
        for name in nodes:
            if used[name] + pod["cpu"] <= nodes[name]:
                used[name] += pod["cpu"]
                placed.append(f"{pod['name']}@{name}")
                break
        else:
            pending.append(pod["name"])
    return placed, pending


def available(pods):
    return sum(1 for pod in pods if pod["ready"])


def reconcile(desired, pods, nodes, steps=6):
    global next_id
    log = []
    for step in range(1, steps + 1):
        actions = []
        old = [pod for pod in pods if pod["image"] != desired["image"]]
        # Surge: add one new pod while old ones still need replacing.
        if len(pods) < desired["replicas"] + MAX_SURGE and (old or len(pods) < desired["replicas"]):
            pods.append({"name": f"app-{next_id}", "image": desired["image"], "cpu": 2, "ready": False})
            actions.append(f"create app-{next_id} ({desired['image']})")
            next_id += 1
        # Probe: a new container is not ready until its readiness check passes.
        for pod in pods:
            if not pod["ready"]:
                pod["ready"] = True
                actions.append(f"{pod['name']} ready")
        # Terminate one old pod only if availability stays at desired - maxUnavailable.
        old = [pod for pod in pods if pod["image"] != desired["image"]]
        if old and available(pods) - 1 >= desired["replicas"] - MAX_UNAVAILABLE:
            doomed = old[0]
            pods.remove(doomed)
            actions.append(f"terminate {doomed['name']} ({doomed['image']})")
        placed, pending = schedule(pods, nodes)
        log.append(f"step {step}: {', '.join(actions) or 'no change'} | pods={placed} pending={pending}")
        if len(pods) == desired["replicas"] and all(p["image"] == desired["image"] for p in pods):
            break
    return log


for line in reconcile(desired, pods, NODES):
    print(line)
print("available:", available(pods), "| ready endpoints:", [p["name"] for p in pods])
""",
        "line_notes": [
            "Each pod carries a cpu request; the scheduler sums requests per node, never live usage.",
            "The reconcile loop is idempotent: run it again on converged state and it prints no change.",
            "Surge creates the replacement before the old pod is removed - that is how availability is kept.",
            "ready is a gate, not a decoration: only ready pods count as available and as Service endpoints.",
            "Terminating one old pod per step models the Deployment's rolling-update budget; a real controller also waits for readiness across steps.",
            "The scheduler is first-fit here; real Kubernetes filters, then scores, so a pod can land on a less loaded node.",
            "pending is the honest failure mode: requests that no node can satisfy leave the pod unscheduled.",
        ],
        "expected_output": """step 1: create app-4 (app:v2), app-3 ready, app-4 ready, terminate app-1 (app:v1) | pods=['app-2@node-a', 'app-3@node-a', 'app-4@node-b'] pending=[]
step 2: create app-5 (app:v2), app-5 ready, terminate app-2 (app:v1) | pods=['app-3@node-a', 'app-4@node-a', 'app-5@node-b'] pending=[]
step 3: create app-6 (app:v2), app-6 ready, terminate app-3 (app:v1) | pods=['app-4@node-a', 'app-5@node-a', 'app-6@node-b'] pending=[]
available: 3 | ready endpoints: ['app-4', 'app-5', 'app-6']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A pod stays Pending after a deploy. kubectl get pods shows Pending; kubectl describe pod "
            "events say '0/3 nodes are available: 3 Insufficient cpu'; kubectl top nodes shows the nodes "
            "mostly idle. There is no contradiction: the scheduler admits a pod only if the sum of "
            "existing requests plus the new pod's request fits the node's allocatable CPU - live usage "
            "is irrelevant to placement. Diagnose in order: describe the pod for the event message, "
            "inspect requests per node (kubectl describe node shows allocated resources), then compare "
            "the pod's request with what is left. Fixes, cheapest first: lower an inflated request, "
            "delete a stale workload still holding requests, add a node or enable cluster autoscaling. "
            "Only then look at other constraints (taints, affinity, a PVC in another zone). The same "
            "discipline separates the lookalikes: CrashLoopBackOff is a container problem - kubectl logs "
            "--previous and the exit code explain it - while a failing readiness probe leaves the pod "
            "Running but removes it from Service endpoints."
        ),
        "followups": [
            {
                "q": "Why does the scheduler use requests instead of actual CPU usage?",
                "a": "Because placement must be decided before the pod runs, from a number that is stable and known in advance. Requests are that reservation; usage is noisy, changes by the second and would make placement oscillate. Limits are enforced later by cgroups - CPU is throttled, memory is OOMKilled.",
            },
            {
                "q": "What is the difference between readiness, liveness and startup probes?",
                "a": "Readiness gates traffic: a failing pod stays Running but leaves the Service endpoints. Liveness restarts the container when it is unhealthy. Startup tolerates a slow boot and, until it passes, the other two probes are not run. Mixing them up is a classic outage: a liveness probe on a slow-starting app causes restart loops.",
            },
            {
                "q": "Why is `kubectl edit pod` usually the wrong fix?",
                "a": "Pods are largely immutable and owned by a ReplicaSet, which will replace or revert them. Edit the Deployment template so the change is declarative and survives reconciliation. Direct pod edits are for debugging, not for the desired state.",
            },
            {
                "q": "How would you debug a Service that returns 503?",
                "a": "Check endpoints first (kubectl get endpointslices): no endpoints means the selector does not match labels, pods are not ready, or the port name is wrong. If endpoints exist, check targetPort against the container port and test from inside the cluster with curl against the Service DNS name. The 503 is usually the proxy reporting 'no healthy backend', not the application.",
            },
            {
                "q": "Why does a rolling update with maxUnavailable=0 and maxSurge=0 never progress?",
                "a": "It has no room to move: no extra pod may be created, and no old pod may be removed while all replicas are required. One of the two budgets must allow a change. This is a good test of whether you understand the algorithm rather than memorising defaults.",
            },
        ],
        "spoken_answer": (
            "Kubernetes is a declarative control loop. I describe desired state in a Deployment; a "
            "ReplicaSet makes Pods, the scheduler places them on nodes that can satisfy their requests, "
            "and the kubelet runs and probes them. Services expose only ready pods. The two resource "
            "numbers matter differently: requests drive scheduling, limits drive runtime enforcement - "
            "CPU throttling or an OOMKill. Rolling updates trade speed against availability through "
            "maxSurge and maxUnavailable. When something breaks I separate the layers: Pending is "
            "scheduling, CrashLoopBackOff is the container, a 503 with no endpoints is readiness or "
            "selector. In my own reconciler I kept the two loops explicit: desired against observed, and "
            "requests against node capacity."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_apps.py ships an ops-k8s snippet whose reconcile() returns a list of actions instead of mutating anything. Why is that the right shape for a reconciler?",
                "a": "A reconciler's job is to compare desired with observed and produce the minimal actions; applying them is a separate step, and after applying it observes again. Returning actions makes the decision pure and testable - you can assert on the plan (rollout image, scale up 2, no change) without a cluster - and it makes idempotence visible: the same state always yields the same plan.",
            },
            {
                "q": "That snippet prints 'no change' when current already equals desired. Why is that a feature rather than a wasted line?",
                "a": "Reconciliation runs continuously, so most iterations must be no-ops. Printing it proves the loop is convergent: it does not endlessly re-apply work. In a real controller the same property prevents hot loops and needless API writes, which is why level-triggered reconciliation beats edge-triggered event handling.",
            },
            {
                "q": "The extended.py entry for ops-k8s says 'The reconciler retries, so declarative correctness matters.' What does that mean for how you write a manifest?",
                "a": "Because the controller retries until the world matches, your manifest must describe the complete desired state, not a sequence of steps. Imperative side effects (a script that patches something once) are invisible to the loop and get reverted or never retried. Declarative means the final state is unambiguous and can be reached from any starting point.",
            },
            {
                "q": "The same topic separates requests from limits in its key points. Which one would you look at for a pod that is Pending, and which for a pod that keeps restarting with exit code 137?",
                "a": "Pending: requests (the scheduler could not fit the reservation). Exit 137 is usually SIGKILL after the memory limit was exceeded - the OOMKill path - so limits and real usage are the suspects, though it can also be a plain kill -9. They are different layers, which is why the diagnostic commands differ: describe pod for scheduling, logs and last state for the kill.",
            },
            {
                "q": "If this lesson's schedule() ran five 2-CPU pods against the two 4-CPU nodes, what would change and why?",
                "a": "Eight CPU of capacity exists, so four pods fit (two per node) and the fifth stays in pending. That is exactly the Pending-pod case in miniature: the scheduler respects requests even when the machine is idle in terms of real usage.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then set MAX_SURGE=0 and predict the log before running "
            "it: with maxUnavailable=0 the rollout cannot start, because no pod may be added and none "
            "may be removed without dropping below three available. Then set NODES to "
            "{'node-a': 2, 'node-b': 2} and explain the pending pod."
        ),
        "common_errors": [
            "Saying a Pod is a container - it can hold several containers plus volumes and networking.",
            "Assuming the scheduler looks at live CPU usage instead of requests.",
            "Using a liveness probe where readiness is meant, so a slow start becomes a restart loop.",
            "Editing Pods instead of the Deployment template and expecting the change to persist.",
            "Setting memory requests far below real usage and blaming the scheduler for an OOMKill.",
            "Treating CrashLoopBackOff as a scheduling failure instead of reading the logs and exit code.",
        ],
        "modifications": [
            "Set MAX_SURGE=0 and MAX_UNAVAILABLE=1, then re-run and explain the new order of actions.",
            "Add a fifth pod with cpu 3 and watch it stay pending - then add a node and watch it schedule.",
            "Make one pod's readiness never pass (ready stays False) and see the rollout stall.",
            "Replace first-fit in schedule() with least-allocated and compare the placements on the same workload.",
        ],
        "challenge": (
            "Implement a scheduler that spreads pods by remaining capacity instead of first-fit, compare "
            "both on a skewed workload, then add a taint so one node accepts only pods carrying a "
            "matching toleration. Report which placement is better and for what objective."
        ),
        "interview": [
            {"q": "Explain what happens from kubectl apply to a running pod.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "A pod is Pending. Walk me through your debugging.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Requests vs limits - what breaks if you confuse them?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sec-owasp": {
        "depth": "full",
        "intro": (
            "In one sentence: the OWASP Top 10 is a map of the classes of web-application risk that keep "
            "recurring - access control, injection, misconfiguration, vulnerable components, "
            "authentication failures, SSRF - and each class is only useful once you attach a concrete "
            "control and a test to it. This lesson does that with two of the most common classes, shows "
            "real exploit code, and follows the debugging trail from a pen-test finding to a regression "
            "test."
        ),
        "what": (
            "A periodically revised awareness document from OWASP listing ten broad categories of web "
            "application security risk, with guidance for each. A category is not a single bug: broken "
            "access control covers IDOR and missing function-level checks; injection covers SQL, "
            "command, template and NoSQL; cryptographic failures cover weak hashing, plaintext "
            "transport and bad key handling. The list names what to look for - it does not certify "
            "anything and it changes over time."
        ),
        "why": (
            "Because attackers reuse the same handful of patterns, and most of the expensive ones are "
            "design and authorisation mistakes rather than exotic cryptography. Mapping your application "
            "to the categories gives you a list of controls and, more importantly, a list of tests: a "
            "two-user access-control test catches more real bugs than any scanner."
        ),
        "where": [
            "Every HTTP endpoint that takes an id, a filter or a file from the client",
            "Login, session and password-reset flows",
            "Server-side fetchers that accept a URL (SSRF)",
            "CI and the dependency supply chain",
            "File uploads and parsers",
        ],
        "how": [
            "Draw the trust boundary: everything from the client - body, headers, path, filename, query - is attacker-controlled.",
            "For every object read or written, check the owner or tenant server-side, deny by default, and apply the same policy on every route.",
            "Never build a query by concatenation: use parameterised queries or a safe ORM API for SQL, and the equivalent for shell and templates.",
            "Encode output for its context (HTML body, attribute, JavaScript, URL) and add a Content-Security-Policy as defence in depth.",
            "Hash passwords with a slow, salted KDF; rotate sessions on login; keep tokens short-lived and out of logs.",
            "Harden configuration: no debug mode in production, least-privilege credentials, pinned and patched dependencies.",
            "Log security-relevant events (logins, authorisation denials) with identifiers but never with secrets or tokens.",
            "Test each control with an attack payload and a two-user scenario, not just the happy path.",
            "Treat the list as a map that gets revised - a passing report is a snapshot, not a property.",
        ],
        "tradeoffs": [
            "Defense in depth vs complexity: keep the primary control correct, then add cheap layers - CSP, rate limits, audit logs - that do not need their own maintenance budget.",
            "Strict allow-listing vs compatibility: allow-list where you control the format, normalise where you do not, and never rely on a blocklist.",
            "Patching dependencies vs stability: pin versions for reproducibility but patch on a schedule, because pinned and unpatched is how vulnerable components happen.",
            "Detailed logs vs privacy: log the event, the user and the resource id; the payload often contains the password or token you must not store.",
            "Framework defaults vs explicit configuration: defaults are usually safer; explicit config documents intent but drifts and gets copied without review.",
            "Usable security vs friction: MFA, rate limits and lockouts that annoy users get disabled - design them so the safe path is the easy one.",
        ],
        "architecture": [
            "request path: TLS -> reverse proxy/WAF (not a fix) -> authentication -> authorisation policy -> input validation -> parameterised data access -> context-aware output encoding",
            "identity: session or token -> principal -> policy check on every resource access, in one place",
            "supply chain: lockfile -> vulnerability scan -> signed artifact -> deploy",
            "monitoring: security events -> alerts; audit log answers who did what to which resource",
        ],
        "worked_example": (
            "Run the code below. The login form concatenates the username into SQL. The payload "
            "ada' -- closes the string and comments out the rest of the query, so the password predicate "
            "disappears and the query returns the admin row; the parameterised version sends the same "
            "payload as data and returns nothing. The second half is a different category: the invoice "
            "endpoint looks up id 7 and returns it regardless of who asks, so bob reads ada's invoice; "
            "the owner check turns that into a 404. Notice that fixing the SQL did nothing for the "
            "invoice bug - the categories are independent, which is exactly why the list has ten."
        ),
        "skeleton": """import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE users (name TEXT, password TEXT, role TEXT)")
db.execute("INSERT INTO users VALUES ('ada', 's3cret', 'admin')")


def login_vulnerable(name, password):
    # TODO: build the query by concatenation (the bug)
    ...


def login_fixed(name, password):
    # TODO: pass values separately from the query text
    ...


def invoice_vulnerable(user, invoice_id):
    # TODO: look the invoice up and return it (the bug)
    ...


def invoice_fixed(user, invoice_id):
    # TODO: return the invoice only when the owner matches
    ...
""",
        "implementation": """import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE users (name TEXT, password TEXT, role TEXT)")
db.execute("INSERT INTO users VALUES ('ada', 's3cret', 'admin')")


def login_vulnerable(name, password):
    query = f"SELECT name, role FROM users WHERE name = '{name}' AND password = '{password}'"
    print("query:", query)
    return db.execute(query).fetchall()


def login_fixed(name, password):
    query = "SELECT name, role FROM users WHERE name = ? AND password = ?"
    return db.execute(query, (name, password)).fetchall()


attack = "ada' --"
print("vulnerable:", login_vulnerable(attack, "wrong"))
print("fixed:", login_fixed(attack, "wrong"))

INVOICES = {7: {"owner": "ada", "total": 100}}


def invoice_vulnerable(user, invoice_id):
    return INVOICES[invoice_id]  # trusts the id from the URL


def invoice_fixed(user, invoice_id):
    invoice = INVOICES.get(invoice_id)
    if invoice is None or invoice["owner"] != user:
        return "404 Forbidden"
    return invoice


print("idor:", invoice_vulnerable("bob", 7))
print("owner check:", invoice_fixed("bob", 7))
print("owner ok:", invoice_fixed("ada", 7))
""",
        "line_notes": [
            "The vulnerable query is one string, so the payload becomes SQL syntax instead of data: the comment removes the password predicate.",
            "The fixed query passes values separately; the driver sends them as data and the payload is just a username that matches nothing.",
            "Printing the query makes the injection visible - in production you would never log the password.",
            "invoice_vulnerable checks only that the id exists; the id is a number anyone can change.",
            "invoice_fixed checks ownership server-side and returns 404 rather than confirming that someone else's invoice exists.",
            "Parameterisation fixes SQL injection, not authorisation: the two bugs are independent and need separate fixes.",
        ],
        "expected_output": """query: SELECT name, role FROM users WHERE name = 'ada' --' AND password = 'wrong'
vulnerable: [('ada', 'admin')]
fixed: []
idor: {'owner': 'ada', 'total': 100}
owner check: 404 Forbidden
owner ok: {'owner': 'ada', 'total': 100}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A pen test reports two findings on the same endpoint: /invoices/{id} returns another "
            "user's invoice, and the login form accepts admin' --. Reproduce them like a developer: log "
            "in as two users, request each other's ids and assert on the response; then feed the login "
            "payload and print the final SQL in a test. For access control, ask 'where is the owner "
            "check?' - usually the lookup is session.get(Invoice, id) with no comparison afterwards. Fix "
            "it by centralising the policy in one function and applying it to every read; making ids "
            "unguessable (UUIDs) is not authorisation. For injection, do not escape quotes by hand - "
            "replace the concatenation with a parameterised call. Add regression tests with two users "
            "and the payload, re-run the suite, then grep for the same pattern elsewhere: f-string SQL, "
            "shell=True, and get(...) without an owner predicate."
        ),
        "followups": [
            {
                "q": "Is the OWASP Top 10 a standard or a certification?",
                "a": "Neither. It is an awareness document, periodically revised, built from community data about observed risk. It is not a formal standard, not a compliance certificate, and passing it proves nothing. Use it to structure your own controls and tests, and check the current edition because the categories change.",
            },
            {
                "q": "Why does broken access control sit at the top?",
                "a": "Because it is common, high impact and hard for scanners to detect: the request is well-formed and the endpoint exists - only the ownership check is missing. It is also a design problem spread across many routes, so it rewards a single centralised policy rather than per-route patches.",
            },
            {
                "q": "How does parameterisation actually stop injection?",
                "a": "The query text and the values travel separately to the database: the text is parsed once as SQL, and the values are bound as data afterwards. No value is ever re-parsed as syntax, so quotes and comments inside it cannot change the statement. It is not about escaping characters - that is why hand-rolled escaping keeps failing in new contexts.",
            },
            {
                "q": "Does output escaping prevent XSS everywhere?",
                "a": "No - encoding is context-specific. HTML body, attribute, JavaScript string, CSS and URL contexts need different encoders. The robust approach is to use a templating engine with autoescaping, avoid raw HTML sinks, and add a CSP that blocks inline script as a second layer. Escaping the wrong context is still a bug.",
            },
            {
                "q": "Why return 404 instead of 403 for another user's object?",
                "a": "To avoid disclosing that the object exists. 403 tells an attacker the id is real; 404 says nothing. 403 is acceptable when existence is already public (for example, a shared document id from a public link), but the default for private resources is 404 after the policy check.",
            },
        ],
        "spoken_answer": (
            "The OWASP Top 10 is a map of recurring web risk classes - access control, injection, "
            "misconfiguration, vulnerable components, authentication, SSRF - not a certificate. I use "
            "it to drive controls and tests: every object access gets a server-side ownership check, "
            "every query is parameterised, output is encoded for its context, dependencies are pinned "
            "and patched, and security events are logged without secrets. The two bugs I showed are "
            "independent: an f-string query lets a payload comment out the password check, and a missing "
            "owner check lets one user read another's invoice. Both are fixed by changing where the "
            "trust boundary is enforced - data stays data, policy stays server-side - and both get a "
            "two-user regression test so the fix is provable."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_apps.py ships a sec-owasp snippet where vulnerable() returns the invoice trusting the id from the URL. Why is that still a server-side bug even if the UI hides the link?",
                "a": "Because the attacker controls the request, not the UI - they can call the endpoint directly with any id. UI hiding is not a security boundary; only a server-side check is. The snippet makes it concrete by calling the function with a user who does not own the invoice.",
            },
            {
                "q": "In the same snippet, safe() returns '403 Forbidden' for the wrong owner. What does that response reveal, and why does this lesson's fix return 404 instead?",
                "a": "403 reveals that the object exists and the caller just lacks permission, which helps enumeration. 404 refuses to confirm existence. The repo snippet is fine for teaching the check itself; the extra refinement is choosing the response that leaks less.",
            },
            {
                "q": "app/coach/content/backend.py shows cursor.execute('SELECT * FROM jobs WHERE company = ?', (company,)). What changed compared with an f-string, and what did not?",
                "a": "The query text is fixed and the value is bound separately, so company cannot change the SQL - that is the injection fix. What did not change is authorisation: if a user may only see their own jobs, the WHERE clause must also constrain the owner. Parameterisation is necessary, not sufficient.",
            },
            {
                "q": "The extended.py entry says the Top 10 'is awareness, not a checklist that proves security'. What would you build instead of a checklist to show progress?",
                "a": "A control-to-test matrix: each risk category mapped to the concrete control and an automated test that fails when the control regresses - two-user authorisation tests, injection payload tests, dependency scans, header checks. That measures the property rather than the document.",
            },
            {
                "q": "The topic lists SSRF. How would you test for it in an endpoint that fetches a user-supplied URL server-side?",
                "a": "Send URLs that resolve to loopback, link-local and cloud metadata addresses (127.0.0.1, 169.254.169.254), and internal hostnames, and assert that they are rejected before the request is made. The control is an allow-list of scheme and hosts, a DNS resolution check against private ranges, and no redirect following - blocking only the literal string 'localhost' is not enough.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the attack to ' OR 1=1 -- and explain why "
            "the result differs from ada' --. Then make invoice_fixed return 403 instead of 404 and "
            "argue with yourself about which leaks less. Finally write a two-user test that fails on the "
            "vulnerable function and passes on the fixed one."
        ),
        "common_errors": [
            "Escaping quotes by hand and calling injection fixed.",
            "Hiding the UI button as the only authorisation check.",
            "Trusting a role claim sent by the client (header, body or JWT without verification).",
            "Treating a clean Top 10 report as proof that the app is secure.",
            "Logging the full payload or password along with the error.",
            "Blocking only the exact payload from the pen-test report instead of the class of bug.",
        ],
        "modifications": [
            "Replace the owner string with a tenant id and add a second invoice owned by another tenant.",
            "Rewrite login_vulnerable with an allow-list of characters and show why it is still weaker than parameterisation.",
            "Add a role check so only an admin can read any invoice, and test both paths.",
            "Add output encoding for a name rendered into HTML and show the payload before and after.",
        ],
        "challenge": (
            "Write a two-user test suite for the invoice endpoint that fails on the vulnerable version "
            "and passes on the fixed one, then extend it to a role-based admin path. Report which test "
            "would have caught the regression first."
        ),
        "interview": [
            {"q": "What is the OWASP Top 10 and how do you use it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Explain IDOR and how you prevent it.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How does parameterised SQL stop injection?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-news-feed": {
        "depth": "full",
        "intro": (
            "In one sentence: a news feed is a read-heavy merge problem - decide where the work happens "
            "(fan-out on write, on read, or both), rank the candidates, and page them with a cursor that "
            "survives new posts. This lesson builds both fan-out strategies on a tiny graph, shows the "
            "write and read amplification in numbers, and walks through the duplicate-and-gap bug that "
            "appears when fan-out retries."
        ),
        "what": (
            "A home timeline: given follow edges and posts, produce a ranked, paginated list of posts "
            "per user under a latency budget. The pieces are the write path (store the post, deliver it "
            "to inboxes), candidate generation (read precomputed inboxes, merge outboxes, dedupe), "
            "ranking (recency plus relevance), pagination (a stable cursor), caching (first page per "
            "active user) and fan-out workers (a queue consumer that must be idempotent)."
        ),
        "why": (
            "Reads vastly outnumber writes, so the naive pull is cheap to write but expensive to read "
            "for a user who follows many accounts; push makes reads cheap but multiplies writes for a "
            "celebrity. The interesting answer is not one strategy - it is choosing per actor and being "
            "able to state the numbers. The same reasoning powers notification feeds, activity feeds "
            "and recommendation candidate sets."
        ),
        "where": [
            "A social home timeline",
            "An activity feed on a dashboard",
            "A notification inbox",
            "Candidate generation for a 'for you' ranking system",
        ],
        "how": [
            "Model the data: users, follow edges, posts keyed by (author, timestamp, id).",
            "Write path: store the post in the author's outbox; a fan-out worker appends its id to each follower's inbox - that is push.",
            "Skip the fan-out for celebrities and merge their outbox at read time - that is the hybrid.",
            "Read path: merge the inbox with pulled outboxes, dedupe by post id, then rank.",
            "Rank by recency and engagement; precompute features at write time if ranking at read is too expensive.",
            "Paginate with a keyset cursor over (score, id), never an offset.",
            "Cache the first page for active users and invalidate on a new post or a follow change.",
            "Bound everything: cap the inbox length, merge only the top N from each source, and set a latency budget for the whole read.",
        ],
        "tradeoffs": [
            "Push vs pull vs hybrid: push gives fast reads and expensive writes; pull is the reverse; hybrid moves only the hot actors to the read path.",
            "Rank at write vs rank at read: write-time ranking is cheap per read but frozen and hard to change; read-time ranking is fresh and flexible but costs per request.",
            "Inbox of ids vs copies of posts: ids are small and always fresh; copies are faster to render but duplicate data and need repair.",
            "Freshness vs cache hit rate: a short TTL keeps the feed current; a long one saves the merge but shows stale posts.",
            "Cursor vs offset: offset is trivial but shifts when items are inserted; keyset is stable if the sort key is unique and immutable.",
            "Exact counts vs approximate: exact likes/views are expensive hot counters; approximate or periodically refreshed numbers are usually enough.",
            "Consistency vs latency in fan-out: at-least-once delivery is fast but produces duplicates, so consumers must be idempotent.",
        ],
        "architecture": [
            "write: post service -> post store (outbox) -> fan-out queue -> workers -> per-user inbox (a sorted structure per user)",
            "read: timeline service -> inbox + pulled celebrity outboxes -> merge/dedupe -> rank -> cursor page -> cache",
            "hot path: celebrity outbox is cached and merged at read; normal users are precomputed",
            "repair: a rebuild job reconstructs an inbox from the outbox when a message was lost",
        ],
        "worked_example": (
            "Run the code below. Six posts and five users produce 14 inbox writes under pure push; "
            "moving the celebrity to pull drops it to 8, because the celebrity's two posts account for "
            "six deliveries. Bob follows two accounts, so his pull reads two outboxes while his hybrid "
            "read touches only the celebrity outbox - the push part is already in his inbox. All three "
            "strategies return the same top three because the ranking here is plain recency; with a "
            "real relevance score they could differ, which is itself the point: the fan-out strategy "
            "decides where work happens, the ranker decides what is shown."
        ),
        "skeleton": """FOLLOWS = {"bob": {"ada", "celebrity"}, "cy": {"ada", "bob", "celebrity"},
           "dee": {"celebrity"}, "ada": {"cy"}, "celebrity": {"ada"}}
POSTS = [("ada", 1, "ada: hello"), ("celebrity", 2, "celebrity: new single"),
         ("bob", 3, "bob: debugging"), ("ada", 4, "ada: lunch"),
         ("cy", 5, "cy: shipped"), ("celebrity", 6, "celebrity: tour")]
K = 3

# TODO: invert FOLLOWS into followers
# TODO: push() writes each post into every follower inbox
# TODO: pull(user) merges the followees' outboxes
# TODO: hybrid() pushes everyone except celebrities, pulls those at read time
""",
        "implementation": """FOLLOWS = {
    "bob": {"ada", "celebrity"},
    "cy": {"ada", "bob", "celebrity"},
    "dee": {"celebrity"},
    "ada": {"cy"},
    "celebrity": {"ada"},
}

POSTS = [
    ("ada", 1, "ada: hello"),
    ("celebrity", 2, "celebrity: new single"),
    ("bob", 3, "bob: debugging"),
    ("ada", 4, "ada: lunch"),
    ("cy", 5, "cy: shipped"),
    ("celebrity", 6, "celebrity: tour"),
]
CELEBRITIES = {"celebrity"}
K = 3

followers = {}
for user, follows in FOLLOWS.items():
    for author in follows:
        followers.setdefault(author, set()).add(user)


def push(celebrity_pull=False):
    inboxes = {user: [] for user in FOLLOWS}
    writes = 0
    for author, ts, text in POSTS:
        if celebrity_pull and author in CELEBRITIES:
            continue
        for reader in sorted(followers.get(author, ())):
            inboxes[reader].append((ts, text))
            writes += 1
    for inbox in inboxes.values():
        inbox.sort(reverse=True)
    return inboxes, writes


def read_pull(user):
    reads, candidates = 0, []
    for author in sorted(FOLLOWS[user]):
        reads += 1
        candidates.extend((ts, text) for a, ts, text in POSTS if a == author)
    candidates.sort(reverse=True)
    return candidates[:K], reads


def read_hybrid(user, inboxes):
    reads, candidates = 0, list(inboxes[user])
    for author in sorted(FOLLOWS[user]):
        if author in CELEBRITIES:
            reads += 1
            candidates.extend((ts, text) for a, ts, text in POSTS if a == author)
    candidates.sort(reverse=True)
    return candidates[:K], reads


push_inboxes, push_writes = push()
hybrid_inboxes, hybrid_writes = push(celebrity_pull=True)
print("inbox writes  push:", push_writes, "| hybrid:", hybrid_writes)
feed, reads = read_pull("bob")
print("read work     pull:", reads, "| hybrid:", read_hybrid("bob", hybrid_inboxes)[1])
print("bob feed  push  :", [text for _, text in push_inboxes["bob"][:K]])
print("bob feed  pull  :", [text for _, text in feed])
print("bob feed  hybrid:", [text for _, text in read_hybrid("bob", hybrid_inboxes)[0]])
print("celebrity post: push", len(followers["celebrity"]), "writes | hybrid 0 writes + 1 pull per reader")
""",
        "line_notes": [
            "followers is the inverted graph: fan-out needs 'who follows this author', not 'who does this user follow'.",
            "push() counts every inbox append - that count is the write amplification the design has to pay for.",
            "Sorting each inbox once models the precomputed timeline; real systems keep it ordered on write (a sorted set).",
            "read_pull() touches one outbox per followee - that is the read amplification for a user who follows many accounts.",
            "read_hybrid() starts from the pushed inbox and pulls only the celebrities, which is exactly the hybrid split.",
            "Sorting by (timestamp, text) makes the merge deterministic; in production the key would be (score, post id).",
            "The same top three from all three strategies shows that fan-out changes cost, not necessarily the ranking.",
        ],
        "expected_output": """inbox writes  push: 14 | hybrid: 8
read work     pull: 2 | hybrid: 1
bob feed  push  : ['celebrity: tour', 'ada: lunch', 'celebrity: new single']
bob feed  pull  : ['celebrity: tour', 'ada: lunch', 'celebrity: new single']
bob feed  hybrid: ['celebrity: tour', 'ada: lunch', 'celebrity: new single']
celebrity post: push 3 writes | hybrid 0 writes + 1 pull per reader""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user sees the same post twice and misses a newer one after a fan-out retry. Fan-out is a "
            "queue consumer: at-least-once delivery means duplicates, and two workers can append out of "
            "order. Diagnose by comparing the inbox ids with the source of truth (the author outbox): "
            "duplicates mean missing idempotency, gaps mean a lost message or a consumer that acked "
            "before writing. Fix it by making the inbox write idempotent (a set or a sorted set keyed by "
            "post id), keeping a monotonic cursor per user, and paging by (score, id) rather than "
            "offset. Add a repair job that rebuilds an inbox from the outbox. Offset pagination has a "
            "second, subtler failure: when a new post arrives, every page shifts by one, so page 2 "
            "repeats an item from page 1 - a cursor over a stable key does not."
        ),
        "followups": [
            {
                "q": "How do you handle a celebrity with fifty million followers?",
                "a": "Do not fan out their posts. Merge their outbox at read time, cache that outbox aggressively, and precompute as much ranking as possible. The hybrid is not a compromise - it is the correct split: expensive-to-write actors go to the read path, cheap ones stay pushed.",
            },
            {
                "q": "Why cursor pagination instead of limit/offset?",
                "a": "Offset counts rows from the start, so an insert or delete shifts every later page: items repeat or disappear. A keyset cursor ('everything after this (score, id)') is stable under inserts and gets cheaper as you go deeper, because the database can seek instead of counting.",
            },
            {
                "q": "Rank at write time or at read time?",
                "a": "Write-time ranking gives cheap reads but freezes the model and cannot react to fresh signals; read-time ranking is flexible but costs per request. The usual compromise is to precompute cheap features at write and run the ranking model at read over a bounded candidate set.",
            },
            {
                "q": "How would you backfill the feed of a newly followed account?",
                "a": "Do not fan out the whole history. Either read the new followee's outbox for the last N posts lazily at read time, or enqueue a bounded backfill job. Then let normal fan-out take over. The bound is what keeps a follow from becoming a write storm.",
            },
            {
                "q": "What consistency does a feed actually need?",
                "a": "Eventual consistency is fine for the timeline - a few seconds of delay is invisible - but read-your-writes for your own post is expected, so merge the user's own outbox at read. Counters can be approximate; the ordering must be stable. State the guarantee per feature instead of saying 'eventually consistent' for everything.",
            },
        ],
        "spoken_answer": (
            "A news feed is a merge problem. On write I store the post and fan it out to follower "
            "inboxes; on read I merge those inboxes with anything pulled, dedupe, rank and page. Pure "
            "push makes reads cheap and writes expensive for celebrities; pure pull is the reverse; the "
            "hybrid pushes normal users and pulls celebrities, which is what my little simulation shows "
            "in numbers - fourteen inbox writes becomes eight, and bob's read touches one outbox "
            "instead of two. Pagination is a keyset cursor over a stable sort key, not an offset. The "
            "fan-out consumer must be idempotent because delivery is at-least-once, and a repair job "
            "rebuilds an inbox when a message is lost. I would state the latency budget and the "
            "consistency guarantee per feature before choosing any of this."
        ),
        "project_drill": [
            {
                "q": "The extended.py entry for sd-news-feed says 'Push writes feeds into follower inboxes ... pull merges on read ... hybrid handles celebrities with pull.' Does this lesson's code agree, and what does it add?",
                "a": "Yes: push() precomputes inboxes, read_pull() merges outboxes, and read_hybrid() pulls only celebrities. It adds the amplification numbers - 14 vs 8 writes, 2 vs 1 reads for bob - so the trade-off is measurable instead of asserted.",
            },
            {
                "q": "app/recruitment/ats.py pages SmartRecruiters with {'limit': PAGE_LIMIT, 'offset': page * PAGE_LIMIT}. When is that safe, and when would you demand a cursor?",
                "a": "It is safe enough for a short-lived crawl of a board where the goal is completeness and duplicates can be deduped by url hash. It is unsafe for a user-visible feed consumed over minutes: insertions shift pages and cause repeats or gaps. If the API offers a stable sort key, a keyset cursor is strictly better; if not, dedupe by id and accept the skew.",
            },
            {
                "q": "app/recruitment/service.py trims candidates with jobs[: max(request.limit, 1) * 2] before building the shortlist. How is that the same idea as a feed's candidate generation?",
                "a": "Both over-fetch cheap candidates, then spend the expensive ranking on a bounded set. The feed merges inbox and pulled outboxes then ranks; the service sorts and trims before the shortlist. The multiplier is a latency budget decision, not a correctness one - as long as the final trim is applied after ranking.",
            },
            {
                "q": "The topic's key points include 'cursor pagination'. What goes wrong if the cursor is only a timestamp?",
                "a": "Ties: many posts can share a millisecond, and a cursor of 'ts < X' either drops all of them or repeats them. The cursor must be the full sort key - (score, id) or (timestamp, id) - so the boundary is unique. This is the same reason database keyset pagination needs a unique tiebreaker column.",
            },
            {
                "q": "The topic lists 'cache timelines' as a design element. What is the cache key and the invalidation strategy in your design?",
                "a": "Key: user id plus cursor/page (first page only is usually worth caching). Invalidate on a new post for the user's inbox, on follow changes, or simply with a short TTL and serve-stale while rebuilding. The mistake is caching the whole timeline indefinitely: it is per-user data with a hot first page and a cold tail, so cache the head, not everything.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add a second celebrity and show how the hybrid "
            "write saving grows while the read cost per follower grows with it. Then add a post from a "
            "normal user at timestamp 7 and confirm all three strategies still agree on bob's top three. "
            "Finally write page(user, cursor, size) so that a new post arriving between two pages does "
            "not duplicate an item."
        ),
        "common_errors": [
            "Choosing pure push or pure pull for every user instead of splitting by actor.",
            "Using offset pagination for a feed that changes between pages.",
            "Forgetting to dedupe when inbox and pulled outboxes overlap.",
            "Making the fan-out consumer non-idempotent under at-least-once delivery.",
            "Caching a whole per-user timeline indefinitely instead of the first page.",
            "Ignoring write amplification until a celebrity post melts the queue.",
        ],
        "modifications": [
            "Add a second celebrity and recompute both write and read costs.",
            "Change the ranker to prefer posts from users the reader follows back and observe the feeds diverge.",
            "Cap each inbox at K entries and explain what is lost when the cap evicts an old unread post.",
            "Make push() enqueue to a fake queue consumed twice and show the duplicate without idempotency.",
        ],
        "challenge": (
            "Add cursor pagination to the code: page(user, cursor, size) returning items and the next "
            "cursor, and prove with a test that inserting a new post between page 1 and page 2 neither "
            "repeats nor skips an item. Then add an idempotent inbox so replaying the fan-out queue "
            "twice produces the same feed."
        ),
        "interview": [
            {"q": "Design a news feed for 100M users. Where does the work happen?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle a celebrity post?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why cursor pagination and how do you implement it?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "test-integration": {
        "depth": "full",
        "intro": (
            "In one sentence: an integration test exercises several real components together across a "
            "boundary - service plus repository plus database, or HTTP client plus app plus auth - and "
            "fakes only what is genuinely external. This lesson shows why a mocked unit test can pass "
            "while the wiring is broken, walks through a transaction-boundary bug with exact output, and "
            "covers the isolation that keeps these tests deterministic."
        ),
        "what": (
            "A test that verifies the contract between components rather than the logic of one: the "
            "service calls the repository, the repository speaks real SQL, the transaction commits or "
            "rolls back, the response is serialised. It is not 'a slow unit test' - its subject is the "
            "wiring, which is exactly what mocks tend to replace."
        ),
        "why": (
            "Unit tests with mocks prove that each piece behaves when its neighbours behave. They cannot "
            "catch a missing commit, a duplicate-key violation, a wrong column type, an unclosed "
            "session or a JSON field renamed between layers. Integration tests do - at the cost of "
            "speed and setup, which is why the pyramid puts fewer of them at the top."
        ),
        "where": [
            "API endpoints against a real (test) database",
            "Repository and ORM code with actual SQL",
            "Queue consumers with redelivery",
            "Auth middleware and permission wiring",
            "Migrations and seed data",
        ],
        "how": [
            "Choose the boundary under test and the one dependency to keep real.",
            "Isolate the environment: a temp data directory, a test database, no network, no live side effects.",
            "Create the schema once, then reset data per test (drop/create or a rolled-back transaction).",
            "Seed the minimum data, preferably through the same factory or API a user would use.",
            "Exercise through the public interface - an HTTP client for an API - rather than private methods.",
            "Assert observable outcomes: status, body, rows in the database, messages sent.",
            "Test the failure paths too: duplicate key, constraint violation, rollback, timeout.",
            "Keep them fast enough to run on every commit: in-process app, no sleeps, parallel-safe data.",
        ],
        "tradeoffs": [
            "Realism vs speed: a real Postgres catches dialect bugs a SQLite stand-in hides, but costs container startup and slower runs.",
            "Broad vs focused: one end-to-end test through everything gives confidence but poor diagnosis; a few boundary tests localise failures better.",
            "Fakes vs mocks: a fake implements behaviour and catches wiring errors; a mock asserts calls and can pass while the real object would fail.",
            "Shared fixtures vs isolation: a session-scoped schema is fast, but per-test cleanup must be airtight or order dependence creeps in.",
            "Exhaustive data vs minimal data: minimal seeds are readable; realistic data finds more bugs but makes failures harder to read.",
            "External services: hitting a real sandbox is realistic but flaky and slow; faking them is deterministic but can drift from reality.",
        ],
        "architecture": [
            "test -> in-process app (TestClient) -> service -> repository -> real database",
            "external systems: fake notifier, fake payment, no network - the boundary kept real is the one under test",
            "fixtures: schema once per session, clean data per test, rollback on failure",
            "assertions: response plus database state plus side effects, so an orphaned side effect is visible",
        ],
        "worked_example": (
            "Run the code below. Registering user 1 succeeds. Registering user 2 with the same email "
            "commits into a unique-email violation; the broken version has already sent the welcome "
            "email by then, so after the rollback the store has one user but the notifier has two "
            "welcomes - an orphan side effect. The fixed version commits first and notifies after, so "
            "the failed attempt leaves neither a row nor an email. A unit test with a mock notifier "
            "would assert 'welcome was called' and pass for both versions, which is precisely why the "
            "integration test asserts the relationship between the rows and the side effects."
        ),
        "skeleton": """class Store:
    # TODO: rows + pending writes, commit validates unique email,
    # rollback discards pending


class Notifier:
    # TODO: record sent welcomes


def register_broken(store, notifier, user_id, email):
    # TODO: write, then notify, then commit (the bug)


def register_fixed(store, notifier, user_id, email):
    # TODO: write, commit, then notify


def scenario(register):
    # TODO: one success, one duplicate, then report
    # stored ids, welcomes and orphaned welcomes
""",
        "implementation": """class Store:
    def __init__(self):
        self.rows = {}
        self.pending = []

    def add(self, user):
        self.pending.append(user)

    def commit(self):
        emails = {row["email"] for row in self.rows.values()}
        for row in self.pending:
            if row["email"] in emails:
                raise ValueError("duplicate email")
        for row in self.pending:
            self.rows[row["id"]] = row
            emails.add(row["email"])
        self.pending = []

    def rollback(self):
        self.pending = []


class Notifier:
    def __init__(self):
        self.sent = []

    def welcome(self, user_id, email):
        self.sent.append((user_id, email))


def register_broken(store, notifier, user_id, email):
    store.add({"id": user_id, "email": email})
    notifier.welcome(user_id, email)  # side effect before the commit can fail
    store.commit()


def register_fixed(store, notifier, user_id, email):
    store.add({"id": user_id, "email": email})
    store.commit()  # durable first
    notifier.welcome(user_id, email)  # side effect only after success


def scenario(register):
    store, notifier = Store(), Notifier()
    register(store, notifier, 1, "ada@example.com")
    try:
        register(store, notifier, 2, "ada@example.com")
    except ValueError as exc:
        store.rollback()
        print("  duplicate ->", exc)
    stored_ids = sorted(store.rows)
    orphan = [pair for pair in notifier.sent if pair[0] not in stored_ids]
    print(f"  stored ids={stored_ids}")
    print(f"  welcomes={notifier.sent} orphan={orphan}")


print("broken:")
scenario(register_broken)
print("fixed:")
scenario(register_fixed)
""",
        "line_notes": [
            "Store keeps pending writes separate from committed rows, so rollback is modelled honestly.",
            "commit() enforces the unique-email invariant at the boundary - the same place a database would.",
            "register_broken sends the welcome before commit; the failure then leaves the side effect behind.",
            "register_fixed commits first: if the commit raises, nothing has been sent yet.",
            "The scenario asserts the relationship - every welcome belongs to a stored id - not just that a welcome happened.",
            "orphan is the assertion that would fail in CI while a mock-based unit test stays green.",
        ],
        "expected_output": """broken:
  duplicate -> duplicate email
  stored ids=[1]
  welcomes=[(1, 'ada@example.com'), (2, 'ada@example.com')] orphan=[(2, 'ada@example.com')]
fixed:
  duplicate -> duplicate email
  stored ids=[1]
  welcomes=[(1, 'ada@example.com')] orphan=[]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An integration test passes alone and fails in the full suite. The usual causes are shared "
            "state (rows left by another test), order dependence, time or randomness, unclosed "
            "sessions or files, and a fake external service that is not reset. Diagnose by running the "
            "single test, then the suite with -x and the failing test last, and print the database "
            "state at the start of the test - if it is not empty, isolation is the bug. Fix it with an "
            "autouse fixture that resets data per test (drop/create or a transaction rolled back), "
            "unique ids per test, frozen time where it matters, and factories that never reuse an email "
            "across tests. The other trap is the green lie: a unit test with a mock notifier asserts "
            "that welcome was called and passes for both the broken and fixed versions. If the test "
            "cannot tell the two apart, it is testing the mock, not the integration."
        ),
        "followups": [
            {
                "q": "Why not run integration tests against the production database?",
                "a": "Because they write, delete and lock - the one database you must never damage, with data you cannot reset. Use an isolated instance with the same engine and migrations. The point is the same schema and dialect, not the same data.",
            },
            {
                "q": "What is the difference between a mock and a fake?",
                "a": "A mock records and asserts interactions - 'welcome was called once' - and is easy to make pass while the real object would fail. A fake is a small working implementation with the same contract, so the service actually exercises behaviour. Use fakes at boundaries you cannot run (email, payment) and mocks only for the interaction you genuinely need to assert.",
            },
            {
                "q": "How do you test a queue consumer?",
                "a": "Publish a real message to an in-memory or local broker, run the consumer, then assert both the database effects and that the message was acknowledged. Add a redelivery test: the same message twice must not double-apply, which is exactly the idempotency requirement fan-out has.",
            },
            {
                "q": "When is a unit test the better choice?",
                "a": "For pure logic, branching rules, parsing and edge cases - anywhere the failure is local and fast feedback matters. Integration tests are for the seams. If a bug can be reproduced with one function and no infrastructure, a unit test is cheaper and pinpoints it better.",
            },
            {
                "q": "How do you keep the integration suite fast?",
                "a": "Create the schema once per session, clean data per test instead of recreating everything, use an in-process app, fake the network, avoid sleeps (poll or inject a clock), and give each worker its own database when running in parallel. Measure the suite; slow integration tests get skipped, and skipped tests catch nothing.",
            },
        ],
        "spoken_answer": (
            "An integration test exercises real components across a boundary - service, repository and "
            "database - and fakes only what is external. I use it because a mocked unit test can pass "
            "while the wiring is broken: in my example the welcome email is sent before the commit, the "
            "commit fails on a duplicate email, and the rollback leaves an orphaned email. The "
            "integration test asserts that every sent welcome belongs to a stored row, so it fails on "
            "the broken version and passes after the fix - a mock that only asserts 'welcome was "
            "called' passes both. The practical rules are isolation per test, a real schema, minimal "
            "seed data, assertions on outcomes plus side effects, and covering the failure path, not "
            "just the happy one."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_cs.py ships a test-integration snippet with a FakeRepo and a UserService. What does that test prove, and what can it not prove?",
                "a": "It proves the wiring inside the process: the service normalises the email, calls save and returns the same object the repo stores. It cannot prove real SQL, constraints, transaction behaviour or serialisation, because the repo is an in-memory fake. That is fine for its purpose - showing a boundary exercised end to end without infrastructure - as long as you do not call it a database integration test.",
            },
            {
                "q": "tests/conftest.py sets JOB_AGENT_DATA_DIR and DATABASE_URL before importing the app. Why does the order matter?",
                "a": "Settings and the SQLAlchemy engine are created at import time from the environment. If the app were imported first, the engine would point at the developer's real data directory and the tests would touch real state. Setting the environment at the top of conftest is a deliberate bootstrap ordering, not incidental style.",
            },
            {
                "q": "The same conftest has an autouse fixture that drops and recreates every table before each test. What is the trade-off, and what would you do for a slower database?",
                "a": "It guarantees isolation at the cost of schema-creation time per test. On SQLite that is cheap; on Postgres you would create the schema once and wrap each test in a transaction that is rolled back, or truncate the tables. The property to preserve is the same: every test starts from known, empty state.",
            },
            {
                "q": "conftest points OLLAMA_HOST at an unreachable address instead of deleting it. Why is failing fast better here?",
                "a": "If the variable were absent, code might fall back to localhost and accidentally reach a real local model, making the test slow and non-deterministic. An unreachable explicit address turns any accidental call into an immediate, visible error - the test suite stays hermetic and offline by construction.",
            },
            {
                "q": "The extended.py entry says integration tests should 'test transactions and rollbacks'. What test would you add to this lesson's example?",
                "a": "A test that forces commit to fail (duplicate email) and asserts both that no row was stored and that no welcome was sent - the orphan assertion already does the second half. Then a test for the outbox fix: the welcome is written as a row in the same transaction, and only a post-commit relay sends it, so a failed commit can never send.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then delete the rollback() call and explain why the "
            "output barely changes but the pending row would leak in a longer scenario. Then make the "
            "notifier raise after a successful commit and decide what the correct behaviour is. "
            "Finally write the failing assertion first: 'every welcome has a stored id' - and watch "
            "the broken version fail it."
        ),
        "common_errors": [
            "Calling a slow unit test with mocks an integration test.",
            "Asserting that a mock was called instead of that the outcome is correct.",
            "Sharing database rows between tests and hoping order hides it.",
            "Only testing the happy path, so rollback and constraint failures go unseen.",
            "Sleeping instead of injecting a clock or polling with a timeout.",
            "Leaving the real network reachable from the test suite.",
        ],
        "modifications": [
            "Add an outbox table: the welcome row is written in the same commit and a relay sends it afterwards. Test that a failed commit sends nothing.",
            "Make the notifier fail once and show that the fixed version's user is stored but the email is lost - then argue why the outbox is better than 'commit then notify'.",
            "Run the same scenario against SQLite with a real table and unique index instead of the dict-based Store.",
            "Add a test fixture that resets the Store and Notifier per scenario and show the suite stays green in any order.",
        ],
        "challenge": (
            "Replace the fake Store with a real SQLite database and a unique index on email. Keep the "
            "orphan assertion, add an outbox-based notifier, and write a test proving that a failed "
            "commit produces no email even when the relay runs. Report which layer each test exercises."
        ),
        "interview": [
            {"q": "Unit vs integration vs end-to-end: where does this bug belong?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you isolate integration tests and keep them fast?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Mock or fake? Give an example where a mock hides a bug.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "fe-http-cache": {
        "depth": "full",
        "intro": (
            "In one sentence: HTTP caching is a contract - the origin's headers say whether a response "
            "may be stored, by whom and for how long, and validators let a stored copy be checked "
            "without sending the body again. This lesson implements the contract in miniature: "
            "freshness, revalidation with a 304, no-store, and the case where a cache serves a stale "
            "body simply because its max-age has not expired."
        ),
        "what": (
            "The rules that let browsers, proxies and CDNs reuse responses: Cache-Control directives "
            "(max-age, no-cache, no-store, private, immutable, s-maxage), validators (ETag, "
            "Last-Modified), conditional requests (If-None-Match, If-Modified-Since) and the 304 "
            "response. Freshness avoids the request entirely; validation saves the body but still pays "
            "a round trip."
        ),
        "why": (
            "It is the cheapest performance win available - a hit costs no server work - and also a "
            "correctness hazard: cache a private response in a shared cache and one user sees "
            "another's data. Understanding the directives is the difference between 'faster' and "
            "'faster and wrong'."
        ),
        "where": [
            "Hashed static assets served for a year",
            "The HTML entry point that must stay fresh",
            "GET API responses with ETags",
            "CDN edges in front of an origin",
            "Service-worker caches in a PWA",
        ],
        "how": [
            "The origin sends Cache-Control (freshness, storability, audience) and an ETag.",
            "The client computes a key: method, URL and the request headers named by Vary.",
            "If a stored response is fresh (age < max-age), reuse it with no request at all.",
            "If it is stale, send a conditional request with If-None-Match.",
            "A 304 means the copy is still valid: reuse the body and refresh its stored time.",
            "A 200 replaces the entry with the new body and headers.",
            "no-store forbids storing; no-cache allows storing but requires revalidation every time; private excludes shared caches.",
            "Hash the filename when the content changes, so a new URL - not a purge - is the invalidation.",
        ],
        "tradeoffs": [
            "Long max-age vs instant updates: hashed assets can be immutable for a year; HTML must be short-lived or everything else is stale.",
            "304 vs 200: revalidation saves bandwidth and rendering but not the round trip - it is not as good as a hit.",
            "private vs public: private protects user data but gives up shared caching; getting it wrong is a data leak, not a slowdown.",
            "stale-while-revalidate: serving stale hides latency but shows old data - only for content that tolerates it.",
            "Vary: correct keys avoid wrong-body bugs at the cost of hit rate, especially with Accept-Encoding or Authorization.",
            "Cache-busting vs purge: new hashed URLs are reliable and boring; purges are fast but distributed and easy to get wrong.",
        ],
        "architecture": [
            "browser cache -> service worker -> CDN/shared cache -> origin; each layer applies the same rules with its own storage",
            "origin: sets Cache-Control and ETag per resource; HTML short-lived, assets immutable",
            "shared cache: adds Age, honours private/no-store, keys on Vary",
            "conditional request: If-None-Match -> 304 (no body) or 200 (new body)",
        ],
        "worked_example": (
            "Run the code below. app.js is stored at t=0 with max-age=60, hit at t=20, and at t=80 it is "
            "revalidated: the server answers 304 and the body is reused with a refreshed age. "
            "index.html is stored despite no-cache - that directive means 'revalidate', not 'do not "
            "store' - and revalidates at t=95. api/me with no-store is never stored, so it misses twice. "
            "At t=110 the origin has changed app.js to v2, yet the cache still serves a hit because "
            "max-age has not expired: freshness is a promise the client trusts, not a check against the "
            "server. Only at t=145 does it revalidate, get 200 v2, replace the entry, and serve a fresh "
            "hit at t=150."
        ),
        "skeleton": """def parse_cache_control(header):
    # TODO: split on commas into {name: value or True}


class Server:
    # TODO: versioned bodies and an ETag per path, 304 on match


class Cache:
    def get(self, path, cache_control, server, now):
        # TODO: hit if fresh, revalidate if stale, store unless no-store
        ...


cache, server = Cache(), Server()
# TODO: app.js max-age=60 at t=0/20/80, index.html no-cache,
# api/me no-store, then a version bump and a late revalidation
""",
        "implementation": """def parse_cache_control(header):
    directives = {}
    for part in header.split(","):
        name, _, value = part.strip().partition("=")
        directives[name.lower()] = value or True
    return directives


class Server:
    def __init__(self):
        self.version = {"app.js": 1, "index.html": 1, "api/me": 1}

    def get(self, path, if_none_match=None):
        etag = f'"{path}-v{self.version[path]}"'
        if if_none_match == etag:
            return 304, "", etag
        return 200, f"{path} body v{self.version[path]}", etag


class Cache:
    def __init__(self):
        self.entries = {}

    def get(self, path, cache_control, server, now):
        directives = parse_cache_control(cache_control)
        entry = self.entries.get(path)
        if entry is not None:
            age = now - entry["stored_at"]
            fresh = age < entry["max_age"] and not directives.get("no-cache")
            if fresh:
                return f"t={now:<3} {path:<10} HIT         age={age}"
            status, body, etag = server.get(path, entry["etag"])
            if status == 304:
                entry["stored_at"] = now
                return f"t={now:<3} {path:<10} REVALIDATED 304 (body reused)"
            self.entries[path] = {"body": body, "etag": etag, "stored_at": now,
                                  "max_age": int(directives.get("max-age", 0))}
            return f"t={now:<3} {path:<10} MISS 200    (stale, replaced)"
        status, body, etag = server.get(path)
        if directives.get("no-store"):
            return f"t={now:<3} {path:<10} MISS 200    (not stored)"
        self.entries[path] = {"body": body, "etag": etag, "stored_at": now,
                              "max_age": int(directives.get("max-age", 0))}
        return f"t={now:<3} {path:<10} MISS 200    (stored)"


cache, server = Cache(), Server()
print(cache.get("app.js", "public, max-age=60", server, 0))
print(cache.get("app.js", "public, max-age=60", server, 20))
print(cache.get("app.js", "public, max-age=60", server, 80))
print(cache.get("index.html", "no-cache", server, 90))
print(cache.get("index.html", "no-cache", server, 95))
print(cache.get("api/me", "private, no-store", server, 100))
print(cache.get("api/me", "private, no-store", server, 105))
server.version["app.js"] = 2
print(cache.get("app.js", "public, max-age=60", server, 110))
print(cache.get("app.js", "public, max-age=60", server, 145))
print(cache.get("app.js", "public, max-age=60", server, 150))
""",
        "line_notes": [
            "parse_cache_control keeps bare directives (no-store, no-cache) as True, so membership tests work for both forms.",
            "The cache key here is only the path - a simplification that the debugging case turns into a real bug.",
            "Freshness is age < max-age and not no-cache: no-cache forces the revalidation branch even when fresh.",
            "A 304 reuses the stored body and only refreshes stored_at; there is no body to replace.",
            "no-store is checked before storing, which is the whole difference from no-cache.",
            "At t=110 the origin changed but the cache still hits: the client cannot know until it revalidates.",
            "At t=145 the entry is stale, the ETag no longer matches, and the 200 v2 replaces it.",
        ],
        "expected_output": """t=0   app.js     MISS 200    (stored)
t=20  app.js     HIT         age=20
t=80  app.js     REVALIDATED 304 (body reused)
t=90  index.html MISS 200    (stored)
t=95  index.html REVALIDATED 304 (body reused)
t=100 api/me     MISS 200    (not stored)
t=105 api/me     MISS 200    (not stored)
t=110 app.js     HIT         age=30
t=145 app.js     MISS 200    (stale, replaced)
t=150 app.js     HIT         age=5""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A CDN serves one user's profile JSON to another. The usual cause is a shared cache storing "
            "an authenticated response: the origin sent no Cache-Control (or a public max-age) and the "
            "cache key is the URL, while the cookie or Authorization header is not part of it. Diagnose "
            "with curl -I against the edge: look for Cache-Control, Age greater than zero, X-Cache: HIT "
            "and a missing Vary. Reproduce with two sessions and compare the bodies. Fix it by sending "
            "private, no-store on authenticated responses (or a per-user cache key), adding Vary: "
            "Authorization if caching is genuinely wanted, and purging the poisoned entries. Two related "
            "cases: stale HTML pointing at a deleted hashed bundle - keep HTML short-lived and assets "
            "immutable; and 'no-cache' assumed to mean 'do not store' - it stores and revalidates, which "
            "is correct but not the same as no-store."
        ),
        "followups": [
            {
                "q": "What is the difference between no-cache and no-store?",
                "a": "no-cache: the response may be stored but must be revalidated before every reuse. no-store: it must not be stored at all - not by the browser, not by a CDN. Confusing them either leaks private data (no-cache used where no-store was needed) or throws away useful revalidation (no-store where no-cache would do).",
            },
            {
                "q": "Does a 304 save latency?",
                "a": "It saves bandwidth and server rendering, not the round trip - you still waited for the origin. On a fast network that is often the dominant cost. A hit within max-age avoids the request entirely, which is why freshness beats validation when you can afford it.",
            },
            {
                "q": "Why hash asset filenames?",
                "a": "Because a changed URL is the only invalidation that works everywhere immediately. app.9f2c.js can be cached for a year with immutable, and a deploy simply references a new name - no purge, no stale copy, no coordination between CDN and browser. It converts cache correctness into a build-step problem.",
            },
            {
                "q": "What does Vary do?",
                "a": "It names request headers that are part of the cache key. Vary: Accept-Encoding keeps gzip and plain responses apart; without it a client can receive a body it cannot decode. Vary: Authorization protects user-specific responses. The cost is hit rate: more varied headers mean fewer shared hits, so vary only on what actually changes the response.",
            },
            {
                "q": "How do you safely cache an authenticated API response?",
                "a": "Prefer private, no-store for sensitive data. If you must cache, use private (browser only) or a per-user key, include Authorization in Vary, and keep the TTL short. Never put user-specific responses in a shared cache keyed only by URL - that is the classic cross-user leak.",
            },
        ],
        "spoken_answer": (
            "HTTP caching is a contract in headers. max-age says how long a stored response is fresh, "
            "so a hit needs no request at all; ETag and If-None-Match let a stale copy be revalidated "
            "with a 304, which saves the body but not the round trip. no-store forbids storing, "
            "no-cache stores but always revalidates, and private keeps a response out of shared caches. "
            "Vary adds request headers to the key. My little cache shows the sequence - store, hit, "
            "revalidate, no-store miss - and the punchline that a cache will keep serving an old body "
            "after the origin changes until max-age expires, because freshness is trusted, not checked. "
            "So I hash assets and cache them forever, keep HTML short-lived, and never let an "
            "authenticated response into a shared cache."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ui.py ships an fe-http-cache snippet whose is_fresh() only reads directives that contain '=' and defaults max-age to 0. What does it do with no-store and no-cache?",
                "a": "It ignores both, because they have no '='. With no max-age it treats the response as immediately stale, so it revalidates - which happens to be right for no-cache but is right by accident, and it would still store a no-store response. The snippet is a freshness helper, not a cache policy: real storage decisions need the bare directives too.",
            },
            {
                "q": "In the same snippet, why does max-age=0 mean 'revalidate' rather than 'do not store'?",
                "a": "Because max-age controls freshness, not storability. A response with max-age=0 is stored and then immediately stale, so every reuse revalidates - which is exactly what no-cache formalises. Confusing that with no-store is the topic's listed misconception.",
            },
            {
                "q": "The extended.py entry says immutable hashed assets can be cached for a year while HTML stays short-lived. Why the asymmetry?",
                "a": "The asset's URL changes with its content, so a long cache can never be wrong - the HTML is what points at the new name. The HTML keeps the same URL while its references change, so it must revalidate often. One policy per role, not one policy for the whole site.",
            },
            {
                "q": "The snippet ignores Vary. What bug could that cause for a compressed response?",
                "a": "A client that does not accept gzip could receive the gzipped body stored for another client, because the cache key is only the URL. Vary: Accept-Encoding puts the encoding into the key. The same reasoning applies to Authorization and to language negotiation.",
            },
            {
                "q": "How would you add ETag revalidation to the snippet's is_fresh-based flow?",
                "a": "Store the ETag with the entry; when is_fresh returns False, send If-None-Match with it; on 304 refresh the stored timestamp and reuse the body; on 200 replace both. That is exactly the branch this lesson's Cache implements, and it is the difference between 'revalidate' as a word and as code.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then set app.js's max-age to 30 and explain every line "
            "that changes. Then add a second entry for app.js with a different Accept-Encoding and show "
            "that the cache key collision returns the wrong body - then fix the key. Finally add "
            "stale-while-revalidate as a comment: which line would you serve stale from?"
        ),
        "common_errors": [
            "Thinking no-cache means 'do not store' - that is no-store.",
            "Caching authenticated responses in a shared cache without private or a per-user key.",
            "Relying on purges instead of content-hashed URLs.",
            "Expecting a 304 to be faster than a hit - it still costs a round trip.",
            "Forgetting Vary when the response depends on a request header.",
            "Using a long max-age for HTML, so users keep an old app shell."
        ],
        "modifications": [
            "Add s-maxage and show a CDN honouring it while the browser uses max-age.",
            "Add Last-Modified/If-Modified-Since next to the ETag and decide which wins.",
            "Key the cache by (path, accept_encoding) and measure the hit-rate change.",
            "Add stale-while-revalidate: serve the stale body once and refresh in the background."
        ],
        "challenge": (
            "Extend the cache to key entries by (path, accept_encoding), add stale-while-revalidate, and "
            "write a scenario that proves a stale body is served exactly once while a refresh happens. "
            "Then write the test for the cross-user leak: two users, one URL, and an assertion that the "
            "second never sees the first user's body."
        ),
        "interview": [
            {"q": "Walk me through what happens when a browser requests a cached asset.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "no-cache vs no-store - and where do they bite in production?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you cache authenticated API responses without leaking them?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "speech-tts": {
        "depth": "full",
        "intro": (
            "In one sentence: text-to-speech is a pipeline - normalise the text, turn it into linguistic "
            "units, predict prosody and acoustic features or audio tokens, then vocode them into a "
            "waveform - and the text front-end decides what can even be said. This lesson implements the "
            "front-end for a real sentence, estimates streaming latency, and follows the 'Dr.' bug from "
            "symptom to regression test."
        ),
        "what": (
            "Synthesising speech from text. Modern neural TTS predicts acoustic features (mel "
            "spectrograms) or discrete audio tokens, conditioned on speaker and style, and a vocoder "
            "turns those into samples. Around the model sit the unglamorous parts: text normalisation "
            "(numbers, currency, dates, abbreviations), sentence and phoneme segmentation, duration and "
            "prosody prediction, streaming chunking and caching."
        ),
        "why": (
            "Because the front-end decides what is even possible to say: '12/3' is ambiguous, 'Rs' is "
            "not a word, 'Dr.' breaks naive sentence splitting, and garbage text produces garbage "
            "speech no model can fix. And because latency decides whether the result feels like an "
            "assistant or a phone menu - first-audio latency, not total duration, is what users feel."
        ),
        "where": [
            "Voice assistants and navigation prompts",
            "Screen readers and accessibility tools",
            "IVR and phone menus",
            "Notification and podcast previews",
            "Audiobook and long-form narration",
        ],
        "how": [
            "Normalise the text: abbreviations, currency, dates, numbers - in an order that does not undo itself.",
            "Split into sentences and tokens; phonemise or tokenise for the model.",
            "Predict prosody: pauses, stress and durations.",
            "Predict acoustic features or audio tokens with the acoustic model, conditioned on speaker and style.",
            "Vocode the features into a waveform.",
            "Stream: synthesise the first chunk early and play while the rest renders.",
            "Cache fixed phrases - but key by voice, style and speed, and never cache user text in a shared cache.",
            "Measure first-audio latency, total duration and intelligibility separately.",
        ],
        "tradeoffs": [
            "Quality vs latency: bigger models and larger context sound better but delay the first chunk.",
            "Streaming vs prosody: short chunks cut latency but can flatten sentence intonation at boundaries.",
            "Local vs cloud: local keeps text private and avoids network latency; cloud may sound better and offers voices.",
            "Rule-based normalisation vs learned: rules are debuggable and deterministic, learned handles more cases but errs silently.",
            "Caching vs freshness: cached prompts are instant but stale if the voice or content changes; the key must include every condition.",
            "Sample rate and format vs bandwidth: high-fidelity audio costs bytes and time to transmit.",
        ],
        "architecture": [
            "text -> normaliser -> tokens/phonemes -> prosody/duration model -> acoustic model -> vocoder -> audio chunks -> player",
            "control: locale and voice/style are parameters threaded through every stage, not global state",
            "streaming: chunker decides boundaries; the player starts on the first chunk while later ones render",
            "evaluation: normaliser unit tests, intelligibility via ASR, naturalness via blind human ratings, latency via timestamps",
        ],
        "worked_example": (
            "Run the code below. The input 'Dr. Rao paid Rs 1,200 on 12/3 for 2 scans.' becomes 'Doctor "
            "Rao paid twelve hundred rupees on March twelfth for two scans.' - abbreviation, currency, "
            "thousands, a day-first date and a plain number, each rule ordered so it does not undo the "
            "previous one. The 12-word result is split into three chunks of five words; a syllable-count "
            "heuristic estimates 1260 ms for the first chunk and 2700 ms in total. The estimate is a "
            "planning heuristic, not a duration model - but it shows the point: with streaming, first "
            "audio is roughly one chunk, not the whole sentence."
        ),
        "skeleton": """import re

ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
        "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
        "seventeen", "eighteen", "nineteen"]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def number_words(n):
    # TODO: 0-19, tens, hundreds, thousands
    ...


def normalise(text):
    # TODO: abbreviations, dates, currency, then plain numbers
    ...


def estimate_ms(text):
    # TODO: a syllable heuristic x ms per syllable
    ...
""",
        "implementation": r'''import re

ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
        "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
        "seventeen", "eighteen", "nineteen"]
TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
ABBREV = {"Dr.": "Doctor", "Mr.": "Mister", "vs.": "versus"}


def below_hundred(n):
    if n < 20:
        return ONES[n]
    tens, ones = divmod(n, 10)
    return TENS[tens] + (f"-{ONES[ones]}" if ones else "")


def number_words(n):
    if n < 100:
        return below_hundred(n)
    if n < 1000:
        hundreds, rest = divmod(n, 100)
        return f"{ONES[hundreds]} hundred" + (f" {below_hundred(rest)}" if rest else "")
    if 1100 <= n < 2000 and n % 100 == 0:
        return f"{below_hundred(n // 100)} hundred"
    thousands, rest = divmod(n, 1000)
    return f"{ONES[thousands]} thousand" + (f" {number_words(rest)}" if rest else "")


def ordinal(n):
    irregular = {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth",
                 6: "sixth", 7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth",
                 11: "eleventh", 12: "twelfth", 13: "thirteenth", 14: "fourteenth",
                 15: "fifteenth", 16: "sixteenth", 17: "seventeenth", 18: "eighteenth",
                 19: "nineteenth", 20: "twentieth", 30: "thirtieth"}
    if n in irregular:
        return irregular[n]
    tens, ones = divmod(n, 10)
    return f"{TENS[tens]}-{irregular[ones]}"


def normalise(text):
    for short, long in ABBREV.items():
        text = text.replace(short, long)
    text = re.sub(
        r"\b(\d{1,2})/(\d{1,2})\b",
        lambda match: f"{MONTHS[int(match.group(2)) - 1]} {ordinal(int(match.group(1)))}",
        text,
    )
    text = re.sub(
        r"\bRs\s+(\d[\d,]*)",
        lambda match: f"{number_words(int(match.group(1).replace(',', '')))} rupees",
        text,
    )
    return re.sub(
        r"\b\d{1,3}(?:,\d{3})+\b|\b\d+\b",
        lambda match: number_words(int(match.group(0).replace(",", ""))),
        text,
    )


VOWELS = set("aeiouy")


def syllables(word):
    letters = [ch for ch in word.lower() if ch.isalpha()]
    count, previous = 0, False
    for ch in letters:
        vowel = ch in VOWELS
        if vowel and not previous:
            count += 1
        previous = vowel
    if letters and letters[-1] == "e" and count > 1:
        count -= 1
    return max(1, count)


def estimate_ms(text, ms_per_syllable=180):
    return sum(syllables(word) for word in text.split()) * ms_per_syllable


TEXT = "Dr. Rao paid Rs 1,200 on 12/3 for 2 scans."
spoken = normalise(TEXT)
pieces = [" ".join(spoken.split()[i:i + 5]) for i in range(0, len(spoken.split()), 5)]
print("input:     ", TEXT)
print("normalised:", spoken)
print("chunks:    ", len(pieces), "->", pieces[0])
print("first audio:", estimate_ms(pieces[0]), "ms (estimate)")
print("total:     ", estimate_ms(spoken), "ms (estimate)")''',
        "line_notes": [
            "Order matters: the date rule runs before the generic number rule, or 12/3 becomes 'twelve slash three'.",
            "Currency runs before plain numbers so 'Rs 1,200' keeps its unit; afterwards it is just words.",
            "number_words special-cases 1100-1999 round hundreds so 1200 reads as 'twelve hundred', a common spoken form.",
            "The date assumes DD/MM - a locale decision, stated in the code rather than silently guessed.",
            "syllables counts vowel groups and drops a silent final e: a heuristic that fails on names and words like 'queue'.",
            "estimate_ms multiplies syllables by a constant; a real TTS has a duration model trained for this.",
            "Chunking by five words stands in for streaming synthesis; the first chunk's estimate is the first-audio budget.",
        ],
        "expected_output": """input:      Dr. Rao paid Rs 1,200 on 12/3 for 2 scans.
normalised: Doctor Rao paid twelve hundred rupees on March twelfth for two scans.
chunks:     3 -> Doctor Rao paid twelve hundred
first audio: 1260 ms (estimate)
total:      2700 ms (estimate)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports that the assistant says 'doctor' twice with a long pause after it: the "
            "sentence splitter treated 'Dr.' as a sentence end. Diagnose by logging the text after "
            "normalisation and after splitting, before synthesis - if the log shows a split after "
            "'Doctor', the model is innocent - then listen to the chunk boundaries. Fix by protecting "
            "known abbreviations before splitting (or using a splitter that knows them) and add "
            "regression cases: 'Dr. Rao', 'e.g. this', 'No. 5'. A second classic: '12/3' is December "
            "third in a US locale and March twelfth in India - the normaliser needs a locale parameter "
            "and a test per locale, not a global guess. A third: first audio is slow even though total "
            "duration is fine, because the first chunk is huge - cap chunks by phonemes, not words."
        ),
        "followups": [
            {
                "q": "How do you reduce first-audio latency?",
                "a": "Stream in small chunks and synthesise the first one early; cache fixed phrases; choose a fast vocoder or a smaller model for the first chunk; preload the models; run close to the user. Measure time-to-first-audio separately from total, because that is what the ear notices.",
            },
            {
                "q": "Why is text normalisation locale-dependent?",
                "a": "Dates (DD/MM vs MM/DD), decimals (1,5 vs 1.5), currency, units and abbreviations all differ by locale, and the same string is genuinely ambiguous without one. A normaliser therefore takes a locale and has tests per locale; guessing from the text is a source of confident, wrong speech.",
            },
            {
                "q": "What is the difference between phonemes and audio tokens?",
                "a": "Phonemes are symbolic linguistic units from a fixed inventory; audio tokens are discrete codes learned by a neural codec from audio itself. A TTS model can predict either - phonemes need a lexicon or grapheme-to-phoneme step, tokens capture more of the voice but are less interpretable. Both eventually go through a vocoder or decode step to a waveform.",
            },
            {
                "q": "How do you evaluate TTS?",
                "a": "On separate axes: intelligibility (run an ASR over the output and measure word error rate), naturalness (blind human MOS or CMOS), prosody and expressiveness, latency (first audio plus real-time factor), and task success in the product. One metric is never enough, and automatic metrics correlate imperfectly with listeners.",
            },
            {
                "q": "Why cache TTS prompts, and what must the cache key include?",
                "a": "Fixed phrases ('Sorry, I did not understand') are synthesised thousands of times; caching makes them instant and cheap. The key must include the text, voice, style, speed and locale - anything that changes the audio. And user-supplied text must not go into a shared cache, because it is private data and unbounded.",
            },
        ],
        "spoken_answer": (
            "TTS is a pipeline, not a single model: normalise the text, turn it into phonemes or tokens, "
            "predict prosody and acoustic features or audio tokens, then vocode to a waveform. The front "
            "end matters most for correctness - my example expands 'Dr.', rupees, a day-first date and "
            "numbers, in an order where each rule cannot undo the previous one - and the same sentence "
            "is then chunked for streaming. First-audio latency is about one chunk, so streaming and "
            "small first chunks matter more than total duration; caching fixed phrases is the other big "
            "win. The failure modes are text bugs: an abbreviation that splits a sentence, or an "
            "ambiguous date read in the wrong locale - which is why the normaliser is unit-tested "
            "before anyone blames the voice."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ui.py ships a speech-tts snippet whose DIGITS maps only 0, 2 and 5, so '250' becomes 'two five zero' but other digits fall back to themselves. What does that teach about fallback rules?",
                "a": "Digit-by-digit reading is deliberate for phone numbers, but wrong for quantities - '250' as a count should be 'two hundred fifty'. The snippet's partial map makes the inconsistency visible: a fallback that silently returns the raw character is a latent bug, so either map every digit or route by context (identifier vs number) with a test per case.",
            },
            {
                "q": "The same snippet estimates duration as len(text without spaces) * 70 ms. Why is that a poor proxy for speech duration?",
                "a": "It counts letters, not sounds: 'queue' is five letters and one syllable; 'strength' is eight letters and one syllable. Letter count correlates weakly with time, and it ignores pauses and digits read as long number phrases. My syllable heuristic is also only a heuristic - the honest statement is that real systems use a trained duration model.",
            },
            {
                "q": "The extended.py entry says 'Normalise numbers, abbreviations and units before synthesis; garbage text produces garbage speech.' Which line of this lesson demonstrates the ordering hazard?",
                "a": "The date rule running before the number rule, and currency before plain numbers. Reverse them and '12/3' becomes 'twelve slash three' and 'Rs 1,200' loses its unit - the model would then faithfully pronounce garbage. It is the cheapest possible bug to prevent and the most embarrassing to demo.",
            },
            {
                "q": "The topic says first-audio latency matters for assistants. How would you measure it in a test?",
                "a": "Timestamp the request and the first emitted audio chunk, assert a budget (for example 300 ms), and keep total duration as a separate assertion. Feed a long sentence and a short one: if first audio is proportional to the whole text, you are not streaming. The normaliser and chunker can be unit-tested for the chunk sizes that make the budget achievable.",
            },
            {
                "q": "Which parts of a TTS pipeline would you unit-test, and which would you evaluate by listening?",
                "a": "Unit-test the deterministic front end: normalisation tables per locale, abbreviation protection, chunk boundaries, duration estimates, cache keys. Listening (blind MOS/CMOS) is for voice quality, prosody and naturalness, which no assertion captures. Intelligibility sits between them - an ASR round-trip is an automated proxy. My example only has the first kind, which is the honest scope of a text front-end.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then add 'e.g.' -> 'for example' and confirm the period "
            "does not break anything. Change the date to '3/12' and decide, with a comment, which locale "
            "you are assuming. Add 1999 and 2000 to see the 'nineteen hundred ninety-nine' vs "
            "'two thousand' split, then fix the special case if you disagree with it."
        ),
        "common_errors": [
            "Reading every number digit by digit when a quantity is meant.",
            "Expanding dates without a locale, then blaming the voice for the wrong month.",
            "Treating normalisation as an afterthought bolted onto the model.",
            "Optimising total latency while first audio is still slow.",
            "Caching user text in a shared cache.",
            "Judging quality from one sentence, or from one automatic metric."
        ],
        "modifications": [
            "Add a locale parameter and support MM/DD as well as DD/MM with tests for both.",
            "Add decimals ('3.5' -> 'three point five') and negative numbers.",
            "Replace the syllable heuristic with a small pronunciation dictionary and compare estimates.",
            "Add a regression table of input -> spoken form and run it as a test."
        ],
        "challenge": (
            "Build a normalisation test table covering abbreviations, currency, decimals, negative "
            "numbers and both date orders, make it pass, then add streaming chunking by phonemes "
            "instead of words and report how first-audio latency changes for a long sentence."
        ),
        "interview": [
            {"q": "Walk me through a TTS pipeline and where it fails.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you reduce time-to-first-audio in a voice assistant?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why normalise text before synthesis, and what is locale-dependent?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
