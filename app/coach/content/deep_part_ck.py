"""Deep-topic blueprints, batch CK: infrastructure and delivery topics.

Six full-depth entries from the cloud/DevOps, system-design, MLOps, frontend
and mobile tracks. Each follows the hand-written format: the mechanism, real
trade-offs, a runnable pure-Python lesson with its exact output, a debugging
case, five answered follow-ups, a spoken answer and a project drill grounded
in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ops-kubernetes": {
        "depth": "full",
        "intro": (
            "In one sentence: you declare the desired state, and controllers keep reconciling "
            "the observed state toward it - which explains both why Kubernetes heals things "
            "and why a broken pod sometimes is not replaced. This lesson simulates scheduling, "
            "readiness, a bad image, an OOM kill and a Deployment that counts unhealthy pods."
        ),
        "what": (
            "Kubernetes is a container orchestrator built around declarative objects. A Pod is "
            "one or more containers scheduled together; a Deployment owns ReplicaSets which own "
            "Pods; a Service gives a stable virtual address in front of changing pod IPs; an "
            "Ingress maps HTTP hosts and paths onto Services. You submit YAML to the API server "
            "and controllers act on it."
        ),
        "why": (
            "Running containers reliably across machines needs scheduling, restart, service "
            "discovery, rolling updates and configuration injection. The reconciliation model is "
            "the mental model that predicts behaviour: a controller compares desired with "
            "observed and retries until they match. Once you see it that way, "
            "'why was my pod not replaced?' and 'why is it Pending?' become answerable from the "
            "object state instead of guesswork."
        ),
        "where": [
            "Rolling deployments and rollbacks",
            "Debugging CrashLoopBackOff and ImagePullBackOff",
            "Service discovery between an API and its workers",
            "Ingress routing for a dashboard",
            "Batch jobs and scheduled jobs",
        ],
        "how": [
            "kubectl sends the manifest to the API server, which validates it and stores it in etcd.",
            "A controller (Deployment) notices the desired replica count and creates or deletes Pod objects to match.",
            "The scheduler picks a node for each unscheduled Pod using resource requests, affinity and taints.",
            "The kubelet on that node pulls the image and starts the containers; a bad image leaves the Pod in ImagePullBackOff.",
            "Probes decide readiness (send traffic?) and liveness (restart?); only Ready pods are Service endpoints.",
            "The kubelet enforces memory limits: a container above its limit is OOM-killed and restarted.",
            "Service endpoints are updated from the ready pods, so a failing pod silently leaves the load balancer.",
            "Controllers retry forever, which is why the system converges after a fix and also why a bad state persists.",
        ],
        "tradeoffs": [
            "Requests vs limits: requests reserve scheduling capacity; limits cap and can kill. Setting neither risks noisy neighbours and eviction.",
            "More replicas improve availability and throughput but cost money and do not fix a bad image or a crashing config.",
            "RollingUpdate maxSurge vs maxUnavailable: surge is safer but needs spare capacity; unavailable rolls faster but drops capacity.",
            "ClusterIP vs NodePort vs LoadBalancer: internal-only is the safe default; each step outward needs auth and network policy.",
            "ConfigMap vs Secret: a Secret is base64-encoded by default, not encrypted - use an external secret store or encryption at rest.",
            "Readiness vs liveness: wrong probes cause traffic to a broken pod or endless restarts; startup probes protect slow boots.",
            "Managed control plane vs self-hosted: convenience and cost vs control and learning.",
        ],
        "architecture": [
            "control plane: API server -> etcd (state), scheduler (placement), controller manager (reconcile)",
            "node: kubelet (pods, probes, kills) + container runtime + kube-proxy (service rules)",
            "object chain: Deployment -> ReplicaSet -> Pod; Service selects pods by labels; Ingress -> Service",
            "client: kubectl reads and writes through the API server; nothing talks to nodes directly",
        ],
        "worked_example": (
            "Three replicas each request 400m CPU on nodes with 800m and 700m free: two pods land "
            "on node-a (0m left) and one on node-b (300m left). A fourth pod requesting 400m stays "
            "Pending because no node has 400m free - requests, not actual usage, decided that. "
            "One pod has a bad image: it is ImagePullBackOff, but the Deployment still counts it as "
            "a replica, so ready=2 and no replacement is created. A pod using 700Mi against a 512Mi "
            "limit is OOM-killed, restarts, and drops out of the Service endpoints until ready again."
        ),
        "skeleton": """from dataclasses import dataclass


@dataclass
class Pod:
    name: str
    image: str
    state: str = "Pending"
    ready: bool = False
    restarts: int = 0


class Cluster:
    def __init__(self, nodes):
        self.free = dict(nodes)
        self.scheduled = {}

    def schedule(self, pod, cpu=400):
        # TODO: first node with enough free millicores, else None
        ...


def reconcile(desired, pods, cluster):
    # TODO: create pods until the Deployment has `desired` of them
    ...


def endpoints(pods):
    # TODO: only ready pods receive Service traffic
    ...
""",
        "implementation": """from dataclasses import dataclass


@dataclass
class Pod:
    name: str
    image: str
    state: str = "Pending"
    ready: bool = False
    restarts: int = 0


class Cluster:
    def __init__(self, nodes):
        self.free = dict(nodes)
        self.scheduled = {}

    def schedule(self, pod, cpu=400):
        for node in sorted(self.free):
            if self.free[node] >= cpu:
                self.free[node] -= cpu
                self.scheduled[pod.name] = node
                return node
        return None


def reconcile(desired, pods, cluster):
    # The Deployment counts every pod it owns, Ready or not.
    while len(pods) < desired:
        pod = Pod(f"web-{len(pods)}", "shop:v1")
        node = cluster.schedule(pod)
        pod.state = "Pending" if node is None else "ContainerCreating"
        pods.append(pod)
    return pods


def start(pods, broken="web-2"):
    for pod in pods:
        if pod.name == broken:
            pod.state = "ImagePullBackOff"
            pod.ready = False
        else:
            pod.state = "Running"
            pod.ready = True


def endpoints(pods):
    return [p.name for p in pods if p.ready]


cluster = Cluster({"node-a": 800, "node-b": 700})
pods = reconcile(3, [], cluster)
start(pods)
print("phase 1: after apply")
for p in pods:
    print(f"{p.name} {p.state} ready={p.ready} node={cluster.scheduled[p.name]}")
print("endpoints:", endpoints(pods))
print("desired=3 ready=2: no replacement, the bad pod still counts as a replica")

print("phase 2: fix the image tag")
pods[2].image = "shop:v2"
pods[2].state = "Running"
pods[2].ready = True
print("endpoints:", endpoints(pods))

print("phase 3: memory limit")
limit_mi = 512
for name, used_mi in {"web-0": 700}.items():
    if used_mi > limit_mi:
        pod = next(p for p in pods if p.name == name)
        pod.restarts += 1
        pod.ready = False
        pod.state = "OOMKilled"
        print(f"{name} used {used_mi}Mi > limit {limit_mi}Mi: OOMKilled, restarts={pod.restarts}")
print("endpoints:", endpoints(pods))

print("phase 4: scheduling by requests")
batch = Pod("batch-0", "etl:v1")
node = cluster.schedule(batch)
print("batch-0 node:", node, "- 400m request does not fit the remaining capacity")
print("free millicores:", {name: cluster.free[name] for name in sorted(cluster.free)})""",
        "line_notes": [
            "The Pod's default state is Pending: an object exists before anything runs it.",
            "schedule() subtracts the request from the node's free capacity at placement time - requests are a reservation, not a measurement.",
            "reconcile() compares len(pods) with the desired count; it does not inspect readiness, which is exactly the Deployment behaviour shown later.",
            "A failed image pull sets ready=False but the pod still exists, so the replica count is satisfied while availability is not.",
            "endpoints() filters on ready: the Service never sends traffic to an unready pod.",
            "The memory limit is enforced by the kubelet; exceeding it kills the container instead of slowing it down.",
            "The fourth pod returns node None: scheduling fails on requests even though the cluster has 300m idle on node-b.",
        ],
        "expected_output": """phase 1: after apply
web-0 Running ready=True node=node-a
web-1 Running ready=True node=node-a
web-2 ImagePullBackOff ready=False node=node-b
endpoints: ['web-0', 'web-1']
desired=3 ready=2: no replacement, the bad pod still counts as a replica
phase 2: fix the image tag
endpoints: ['web-0', 'web-1', 'web-2']
phase 3: memory limit
web-0 used 700Mi > limit 512Mi: OOMKilled, restarts=1
endpoints: ['web-1', 'web-2']
phase 4: scheduling by requests
batch-0 node: None - 400m request does not fit the remaining capacity
free millicores: {'node-a': 0, 'node-b': 300}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A pod is in CrashLoopBackOff. Triage in this order and stop as soon as the cause is "
            "visible: `kubectl get pods` (status and restart count), `kubectl describe pod` "
            "(Events at the bottom: ImagePullBackOff names the image, 'Insufficient cpu' explains "
            "Pending, 'Liveness probe failed' names the probe), then `kubectl logs` and "
            "`kubectl logs --previous` for the crashed instance. A container killed for memory "
            "shows exit code 137 and Last State OOMKilled in describe, not an application "
            "traceback. Resist deleting the pod first: a new pod may hide the evidence and the "
            "controller will recreate the same broken state. Fix the manifest or config, apply, "
            "and watch `kubectl rollout status` plus the events."
        ),
        "followups": [
            {
                "q": "Liveness vs readiness vs startup probes?",
                "a": "Readiness decides whether the pod receives Service traffic; failing it removes the endpoint without restarting. Liveness decides whether the container is restarted; failing it kills and recreates. Startup tells the other two to wait while a slow app boots - without it, a short liveness probe can kill an app before it is up. Set them from measured behaviour, not from hope.",
            },
            {
                "q": "Why was my bad-image pod not replaced even though it was never Ready?",
                "a": "The Deployment reconciles the number of existing Pods, not the number of Ready ones. An ImagePullBackOff pod still exists and counts toward replicas. You see desired=3 but available=2. Replacement only happens when the pod is deleted or the Deployment changes; that is also why 'more replicas' does not fix a bad image.",
            },
            {
                "q": "How does a Service route traffic to pods?",
                "a": "A Service selects pods by label, and its EndpointSlices are updated from the pods that are Ready. kube-proxy programs forwarding rules on each node for the virtual IP. That is why a pod that fails readiness disappears from traffic without changing the Service, and why a Service with no endpoints returns connection errors.",
            },
            {
                "q": "What is the difference between requests and limits?",
                "a": "Requests are used by the scheduler to reserve capacity and by eviction to rank pods; limits are enforced by the runtime. CPU above its limit is throttled; memory above its limit is OOM-killed. A pod whose request is far below its real usage can be scheduled onto a node that then cannot hold it - which is why requests should reflect real usage.",
            },
            {
                "q": "Why does a Secret need extra care?",
                "a": "Kubernetes Secrets are base64-encoded, not encrypted, by default. Anyone with read access to the namespace or etcd can decode them. Use encryption at rest, tight RBAC, an external secret manager, and never log the mounted files. ConfigMaps are even more open and should never hold credentials.",
            },
        ],
        "spoken_answer": (
            "Kubernetes is a reconciler around declared state. I apply a Deployment; the Deployment "
            "controller creates a ReplicaSet and pods to match the replica count, the scheduler "
            "places them using resource requests, and the kubelet runs them on each node. Readiness "
            "probes decide which pods are Service endpoints, and limits decide which containers get "
            "OOM-killed. This explains the two classic surprises: a pod with a bad image still "
            "counts as a replica, so it is not replaced and availability drops; and a pod can be "
            "Pending even though some node looks idle, because no node has enough unreserved "
            "capacity. I debug with get, describe, logs and events in that order, not by deleting "
            "pods first."
        ),
        "project_drill": [
            {
                "q": "This repository runs as a single local Python process (docs/ARCHITECTURE.md). What would you package as a Pod, and what would you deliberately keep outside it?",
                "a": "The FastAPI dashboard and the Playwright worker are one process today; a Pod could run the web surface, with a separate job for the daily pipeline. Runtime data lives in %LOCALAPPDATA%\\job-agent (app/config.py), so the database and documents need a PersistentVolume or an external database - a pod filesystem is ephemeral. The Ollama model server would stay outside the pod as its own service because it is a large, RAM-hungry dependency.",
            },
            {
                "q": "The dashboard binds 127.0.0.1 by default (app/config.py) and scripts/start.ps1 warns not to expose it. How would that translate to Kubernetes networking?",
                "a": "Use a ClusterIP Service, not NodePort or LoadBalancer, and put auth at the Ingress or an identity-aware proxy. The access_guard middleware in app/api/main.py already fails closed for non-loopback clients unless ALLOW_REMOTE_UI=1 and REMOTE_UI_TOKEN are set - behind a proxy every request appears to come from the proxy, so the guard must be configured deliberately rather than assumed to work. NetworkPolicy should restrict who can reach the pod.",
            },
            {
                "q": "Why is a readiness probe a better fit than a liveness probe for the /health endpoint in app/api/routes.py?",
                "a": "The health route answers whether the app can serve. Failing readiness removes the pod from the Service while the process stays alive for diagnosis; failing liveness restarts it. A liveness probe that fails during a slow database startup creates a restart loop. Use readiness for traffic and keep liveness loose.",
            },
            {
                "q": "app/pipeline.py writes an AgentRun row before doing the work. How is that useful when the process itself is killed?",
                "a": "The row is the durable record of the attempt: status running, started_at, stats and later the error. If the pod dies mid-run, the row stays running with no finished_at, which is exactly the signal an operator or a sweeper needs. In Kubernetes that is the difference between a silent restart and an auditable failed run.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the memory limit to 800Mi and predict "
            "the endpoints before re-running. Finally give node-b 1100m and explain which print "
            "lines change and why."
        ),
        "common_errors": [
            "Treating a pod as a container instead of a group of one or more containers.",
            "Expecting more replicas to fix a bad image or a crashing config.",
            "Setting no requests, then wondering why the node is overcommitted.",
            "Using a liveness probe as a readiness probe and restarting healthy-but-busy pods.",
            "Reading logs before Events when the container never started.",
        ],
        "modifications": [
            "Add a fourth replica and watch the Pending pod appear when no node has 400m free.",
            "Make the OOM limit 800Mi and see web-0 stay Ready.",
            "Model a rolling update with maxSurge=1 and maxUnavailable=0 and count the temporarily extra pod.",
            "Delete web-2 from the list and observe reconcile re-create it.",
        ],
        "challenge": (
            "Extend the simulation with a ReplicaSet history: apply image v2, roll out with "
            "maxSurge=1 and maxUnavailable=0, and prove that a broken v2 stops the rollout instead "
            "of taking down every v1 pod."
        ),
        "interview": [
            {"q": "Liveness vs readiness vs startup probes?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How does a Service route traffic to pods?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is my pod Pending even though a node looks idle?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ops-reverse-proxy": {
        "depth": "full",
        "intro": (
            "In one sentence: a reverse proxy is the single front door - it terminates TLS, routes "
            "by host and path, caches static files, limits abusive clients and forwards the real "
            "client identity in headers that the app may trust only from the proxy. This lesson "
            "simulates those decisions, including the spoofable X-Forwarded-For case."
        ),
        "what": (
            "A reverse proxy is a server that accepts client connections on behalf of upstream "
            "services. nginx, Caddy, Envoy and Traefik are the common ones. It differs from a "
            "forward proxy, which represents clients to the internet: here the clients do not know "
            "which backend serves them."
        ),
        "why": (
            "One entry point can do TLS, compression, static files, routing, caching and abuse "
            "limits better and more consistently than every app. It also decouples the public "
            "surface from the app: you can redeploy or scale the app without changing the address "
            "clients use. The cost is that the app now sees the proxy as its peer, so identity and "
            "trust must be handled explicitly."
        ),
        "where": [
            "Deploying a web app behind nginx or Caddy",
            "Local HTTPS for development with a self-signed or local CA",
            "Routing several services under one domain by path",
            "Caching static assets and compressing responses",
            "Rate limiting and blocking abusive clients before they reach Python",
        ],
        "how": [
            "The client connects to the proxy on 443; the proxy completes the TLS handshake.",
            "The proxy parses the request and picks an upstream from host, path or headers.",
            "It forwards the request over the private network or loopback, adding Host and X-Forwarded-For/Proto.",
            "The upstream responds; the proxy may compress, cache static responses or add security headers.",
            "Per-IP limits and timeouts are applied at the edge, where the connection cost is cheapest.",
            "The app must trust forwarded headers only when the immediate peer is the proxy.",
            "For WebSockets the proxy must upgrade the connection and keep it open.",
        ],
        "tradeoffs": [
            "TLS termination is simpler and centralises certificates, but the proxy-to-app hop is plaintext unless you re-encrypt.",
            "Trusting X-Forwarded-For is necessary behind a proxy and dangerous in front of one; trust by peer address, never by header presence.",
            "Caching static assets saves upstream work; caching anything personal leaks data across users - the default should be no-store for APIs.",
            "Central rate limits protect everything, but a per-proxy limit can punish many users behind one NAT.",
            "Proxy timeouts shorter than the app's surface a 504 with context; longer ones hide a hung upstream.",
            "One proxy is a single point of failure; production needs redundancy and health checks.",
        ],
        "architecture": [
            "client -> DNS -> proxy:443 (TLS) -> route (host/path) -> upstream pool -> app",
            "proxy responsibilities: TLS, HTTP parsing, routing, caching, compression, limits, timeouts, access logs",
            "app responsibilities: business logic, auth decisions, data; binds loopback or a private interface",
            "headers: Host, X-Forwarded-For (client chain), X-Forwarded-Proto, X-Real-IP",
        ],
        "worked_example": (
            "A request arrives at the proxy from 203.0.113.50 with the header "
            "'X-Forwarded-For: 1.2.3.4'. The proxy appends the address it actually saw, producing "
            "'1.2.3.4, 203.0.113.50'. The app must take the rightmost hop (203.0.113.50) when the "
            "peer is the trusted proxy; taking the leftmost hands the attacker control of the "
            "logged and rate-limited identity. If a client connects to the app directly, the "
            "header is ignored entirely."
        ),
        "skeleton": """TRUSTED_PROXY = "10.0.0.5"


def client_ip(peer, xff):
    # TODO: trust the header only when peer is the proxy
    ...


ROUTES = [
    ("api.example.com", "/", "app:8000"),
    ("www.example.com", "/assets/", "static:80"),
]


def route(host, path):
    # TODO: longest/ordered prefix match
    ...


def rate_limit(events, capacity=3, window=10):
    # TODO: fixed window; return allow/block per event
    ...
""",
        "implementation": """TRUSTED_PROXY = "10.0.0.5"


def client_ip(peer, xff):
    if peer != TRUSTED_PROXY:
        return peer  # header ignored: anyone could have written it
    hops = [h.strip() for h in xff.split(",") if h.strip()]
    return hops[-1] if hops else peer


ROUTES = [
    ("api.example.com", "/", "app:8000"),
    ("www.example.com", "/assets/", "static:80"),
    ("www.example.com", "/", "app:8000"),
]


def route(host, path):
    for h, prefix, upstream in ROUTES:
        if host == h and path.startswith(prefix):
            return upstream
    return "404"


print("--- routing ---")
for host, path in [
    ("api.example.com", "/jobs"),
    ("www.example.com", "/assets/app.css"),
    ("www.example.com", "/"),
    ("unknown.example.com", "/"),
]:
    print(f"{host} {path} -> {route(host, path)}")

print("--- client ip ---")
for peer, xff in [
    ("10.0.0.5", "198.51.100.9"),
    ("10.0.0.5", "1.2.3.4, 198.51.100.9"),
    ("203.0.113.50", "1.2.3.4"),
]:
    print(f"peer {peer} xff '{xff}' -> {client_ip(peer, xff)}")

print("--- rate limit: 3 per 10s window ---")
hits = {}
for t in (0, 1, 2, 3, 9, 10):
    window = t // 10
    key = (window,)
    hits[key] = hits.get(key, 0) + 1
    print(f"t={t} {'allow' if hits[key] <= 3 else 'block (429)'}")

print("--- cache ---")
cache = {}


def fetch(path, method="GET"):
    if method != "GET" or not path.startswith("/assets/"):
        return "bypass -> upstream"
    if path in cache:
        return "HIT -> cache"
    cache[path] = "<css>"
    return "MISS -> upstream"


for method, path in [("GET", "/assets/app.css"), ("GET", "/assets/app.css"), ("GET", "/api/jobs")]:
    print(f"{method} {path} {fetch(path, method)}")

print("--- timeout ---")
proxy_timeout_ms, upstream_ms = 2000, 5000
status = 504 if upstream_ms > proxy_timeout_ms else 200
print(f"proxy timeout {proxy_timeout_ms}ms, upstream took {upstream_ms}ms -> {status} Gateway Timeout")""",
        "line_notes": [
            "client_ip ignores the header entirely unless the immediate peer is the trusted proxy - that one check is the whole spoofing defence.",
            "hops[-1] is the address the trusted proxy saw; the leftmost entries came from the client and can be invented.",
            "Routing is ordered: the /assets/ prefix on www must be checked before the catch-all / on the same host.",
            "The fixed-window counter resets at t=10, which is why the same client is allowed again - and why a fixed window can allow a burst at a boundary.",
            "Only GET /assets/ is cached; an API response with personal data must never enter a shared cache.",
            "The proxy timeout is shorter than the upstream time, so the client gets a clear 504 instead of waiting forever.",
        ],
        "expected_output": """--- routing ---
api.example.com /jobs -> app:8000
www.example.com /assets/app.css -> static:80
www.example.com / -> app:8000
unknown.example.com / -> 404
--- client ip ---
peer 10.0.0.5 xff '198.51.100.9' -> 198.51.100.9
peer 10.0.0.5 xff '1.2.3.4, 198.51.100.9' -> 198.51.100.9
peer 203.0.113.50 xff '1.2.3.4' -> 203.0.113.50
--- rate limit: 3 per 10s window ---
t=0 allow
t=1 allow
t=2 allow
t=3 block (429)
t=9 block (429)
t=10 allow
--- cache ---
GET /assets/app.css MISS -> upstream
GET /assets/app.css HIT -> cache
GET /api/jobs bypass -> upstream
--- timeout ---
proxy timeout 2000ms, upstream took 5000ms -> 504 Gateway Timeout""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Every user shows up as 127.0.0.1 in the app's logs and rate limiter. Cause: the app "
            "reads request.client.host, which is the proxy's address, and never looks at "
            "X-Forwarded-For - or it reads the leftmost hop and lets clients spoof it. Diagnose by "
            "logging both the peer address and the raw header at the app, then sending a request "
            "with a hand-written 'X-Forwarded-For: 1.2.3.4' directly to the app: if the logged IP "
            "changes, the app trusts a header from an untrusted peer. Fix: trust forwarded headers "
            "only when the peer is the proxy's address or CIDR, use the rightmost hop, and make "
            "sure the proxy appends rather than replaces. Then verify with a direct request "
            "(ignored) and a proxied one (real IP)."
        ),
        "followups": [
            {
                "q": "Why not expose uvicorn directly?",
                "a": "uvicorn is an application server, not an edge. It does not terminate TLS, serve static files efficiently, route several services, apply central rate limits or handle slow clients as well as a dedicated proxy. Exposing it also puts the Python process on the public interface, where a proxy plus a loopback bind is a much smaller attack surface.",
            },
            {
                "q": "Which X-Forwarded-For entry is the real client?",
                "a": "The rightmost entry added by your trusted proxy, not the leftmost. Each hop appends the address it received from, so anything left of your proxy's entry was supplied by the client or an earlier untrusted hop. If there are several trusted proxies, walk from the right past the ones you trust.",
            },
            {
                "q": "Where should TLS terminate?",
                "a": "At the proxy for most deployments: one place for certificates, HTTP/2 and security headers, and the app stays on loopback. Terminating at the app is reasonable for end-to-end encryption or mTLS to the backend, at the cost of managing certificates and TLS in every service. The wrong answer is terminating in some places and not knowing where.",
            },
            {
                "q": "Why is a 502 different from a 504?",
                "a": "502 Bad Gateway means the proxy got an invalid or failed response from the upstream - the app crashed, the port is wrong, or the connection was refused. 504 Gateway Timeout means the upstream accepted the request but did not answer in time. The first is usually a deployment/config problem; the second is usually slowness or a hung dependency.",
            },
            {
                "q": "Can I cache API responses at the proxy?",
                "a": "Only deliberately, with correct Cache-Control and Vary, and never for authenticated or personal data. A shared cache that stores one user's response and serves it to another is a data leak. Static assets with content hashes are the safe default; everything else should be no-store until you have a reason and a keying strategy.",
            },
        ],
        "spoken_answer": (
            "A reverse proxy is the single front door to upstream services. It terminates TLS, "
            "routes by host and path, serves or caches static files, applies rate limits and "
            "timeouts, and forwards the request with Host and X-Forwarded headers. The critical "
            "detail is trust: the app sees the proxy as its peer, so it should honour forwarded "
            "headers only from the proxy's address, and it should use the rightmost hop, because "
            "anything to the left can be written by the client. I would bind the app to loopback, "
            "set proxy timeouts shorter than the app's so failures surface as a clear 504, and "
            "keep API responses out of the shared cache. The debugging story is almost always a "
            "trusted-header or timeout mistake, not the routing."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py has an access_guard that checks request.client.host against LOCAL_HOSTS. What breaks behind a reverse proxy?",
                "a": "Every proxied request arrives from the proxy's address, so a proxy on another machine looks like a remote client and hits the 403 unless ALLOW_REMOTE_UI=1 and REMOTE_UI_TOKEN are configured. The guard is deliberately fail-closed; running the proxy on the same host (or configuring the token) is the correct fix, not trusting X-Forwarded-For blindly inside the app.",
            },
            {
                "q": "Why does app/config.py default host to 127.0.0.1 and scripts/start.ps1 warn against exposing the dashboard?",
                "a": "The dashboard can approve applications and read personal documents (docs/SECURITY.md). Loopback plus a proxy is the safe topology: the proxy is the only listener on the network, and the app is not reachable directly. Changing the bind address to 0.0.0.0 without adding authentication would be exactly the mistake the warning is about.",
            },
            {
                "q": "app/api/static/sw.js caches only /static/ assets and never HTML or API responses. Why does that match proxy caching policy?",
                "a": "Both layers follow the same rule: immutable static assets are cacheable, personal or decision-bearing responses are not. A service worker or proxy cache that stores an applications page could serve one user's data to another and outlive the session. The sw.js comment states the privacy reason explicitly.",
            },
            {
                "q": "The app sets a remote-access cookie with httponly and samesite=lax (app/api/main.py). Why does that matter at the proxy layer?",
                "a": "TLS termination and header forwarding are exactly where cookie flags can be lost or weakened. The cookie is set by the app, but the proxy decides whether the client sees https and whether Set-Cookie passes through untouched. A proxy that rewrites headers or serves plaintext undermines the httponly/samesite protections the app relies on.",
            },
            {
                "q": "What timeout would you configure for the dashboard's long-running /run/daily request in app/api/routes.py?",
                "a": "It triggers a background task, so the HTTP response should be quick even though the work is long - a moderate proxy timeout is fine. For genuinely long synchronous endpoints you need a timeout longer than the worst acceptable response, or a job pattern with polling. Setting the proxy shorter than the app guarantees premature 504s; setting it much longer hides hangs.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the second client-IP case to peer 10.0.0.6 "
            "(not the trusted proxy) and explain the output. Finally make the rate limiter a "
            "sliding window and show a case where the fixed window allowed a double burst."
        ),
        "common_errors": [
            "Trusting X-Forwarded-For from any peer.",
            "Taking the leftmost forwarded hop as the client.",
            "Binding the app to 0.0.0.0 and assuming the proxy makes it safe.",
            "Caching authenticated API responses in a shared cache.",
            "Configuring proxy timeouts longer than the app's, hiding hangs.",
        ],
        "modifications": [
            "Add a /api/ route that must never be cached and verify the cache bypass.",
            "Add a second trusted proxy and walk the chain from the right.",
            "Implement a token bucket instead of a fixed window and compare burst behaviour.",
            "Add a WebSocket upgrade path and decide what timeout applies.",
        ],
        "challenge": (
            "Write the deployment snippet for a proxy in front of this dashboard: TLS at the "
            "proxy, app on loopback, forwarded headers trusted only from the proxy, a rate limit "
            "on login-ish routes, and a timeout policy. Justify each line with a failure it prevents."
        ),
        "interview": [
            {"q": "Why not expose uvicorn directly?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you safely get the client IP behind a proxy?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you cache at the proxy?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-observability": {
        "depth": "full",
        "intro": (
            "In one sentence: observability is part of the design, not a dashboard added at the end - "
            "you choose the user-facing SLIs, the SLO and error budget, and the signals (metrics, logs, "
            "traces) that let an on-call engineer decide whether to act. This lesson computes the SLI, "
            "the burn rate, a trace critical path and a cardinality bill from one fixed request sample."
        ),
        "what": (
            "Observability is the property that you can answer new questions about a running system "
            "from its outputs without shipping new code. In a system design it means: which signals "
            "you emit (metrics, structured logs, traces), how you correlate them (request ids, trace "
            "context), what you promise (SLIs and SLOs), when you page, and what the responder does "
            "when paged (dashboards, runbooks, rollback)."
        ),
        "why": (
            "An architecture without an observability plan is unfinished: you cannot tell whether it "
            "works, you cannot find the slow dependency, and you cannot decide whether an incident "
            "is worse than the error budget allows. Designing it up front also controls cost - "
            "metrics with unbounded labels, verbose logs and 100% trace retention get expensive fast."
        ),
        "where": [
            "A checkout flow with an availability and latency SLO",
            "Debugging a slow request via a trace and request id",
            "On-call alerting that pages on symptoms, not CPU",
            "Capacity planning from saturation metrics",
            "Postmortems that compare an incident with the error budget",
        ],
        "how": [
            "Name the user journeys and pick SLIs: availability (good responses / valid requests), latency (fast enough), quality, freshness.",
            "Set an SLO per SLI (for example 99% availability over 30 days) and derive the error budget (1%).",
            "Instrument: RED for request-driven services (rate, errors, duration as a histogram), USE for resources (utilisation, saturation, errors).",
            "Propagate a request id and trace context through every hop, and log structured events with those ids.",
            "Expose dependency metrics (DB time, queue depth, cache hit ratio) and per-route breakdowns.",
            "Build dashboards that show the golden signals and the error budget, not every metric you own.",
            "Alert on symptoms with multi-window burn rates: a fast window catches the spike, a long window proves it is real.",
            "Attach a runbook to every alert; review incidents and adjust thresholds and instrumentation.",
        ],
        "tradeoffs": [
            "Metric cardinality vs detail: user_id as a label multiplies series and cost; keep it in traces and logs instead.",
            "Trace sampling vs completeness: head sampling is cheap but can miss the rare errors; tail sampling keeps them at higher cost.",
            "Log verbosity vs cost and privacy: logs are the easiest place to leak a token or personal data.",
            "Alert sensitivity vs fatigue: more alerts catch more but train people to ignore pages.",
            "Server-side vs client-side SLIs: server metrics are easy but miss proxy, network and browser failures.",
            "Retention vs cost: keep high-resolution metrics briefly, aggregates longer, and traces per policy.",
            "Dashboards vs runbooks: a dashboard shows state; an alert without a runbook still forces improvisation.",
        ],
        "architecture": [
            "instrumentation: app + proxy + DB + runtime expose metrics, structured logs and spans",
            "collection: OpenTelemetry SDK/collector or agents ship the three signals",
            "storage: metrics TSDB (Prometheus), log store (Loki/Elasticsearch), trace store (Tempo/Jaeger)",
            "query and views: dashboards over the same labels; exemplars link a metric spike to a trace",
            "alerting: rules -> Alertmanager -> on-call; every alert has a runbook link",
            "feedback: incident review -> threshold/instrumentation changes",
        ],
        "worked_example": (
            "100 requests with 4 server errors: the availability SLI is 96%, and against a 99% SLO the "
            "error budget is 1%, so the burn rate is 4x. A short 5-minute window shows 1 error in 10 - "
            "10x - but the long window is still 4x, so a policy requiring both above 6x does not page "
            "yet. During an incident both windows read 20x and 40x, so it pages. The trace of one slow "
            "request totals 380ms with 340ms in the database: the dashboard says 'slow', the trace says "
            "which dependency to fix."
        ),
        "skeleton": """COUNT = 100
latencies = [120 + (i * 17) % 380 for i in range(COUNT)]
errors = {7, 42, 77, 91}


def percentile(values, p):
    # TODO: rank = round(p/100 * n), return the ordered value
    ...


# TODO: availability SLI, burn rate against a 99% SLO
# TODO: multi-window policy: page only when both windows are hot
# TODO: a trace with span timings and its critical path
# TODO: cardinality estimate for a user_id metric label
""",
        "implementation": """COUNT = 100
latencies = [120 + (i * 17) % 380 for i in range(COUNT)]
errors = {7, 42, 77, 91}


def percentile(values, p):
    ordered = sorted(values)
    rank = max(1, round(p / 100 * len(ordered)))
    return ordered[rank - 1]


slo = 0.99
error_rate = len(errors) / COUNT
budget = 1 - slo
burn = error_rate / budget
print(f"requests: {COUNT}")
print(f"availability SLI: {(1 - error_rate):.2%}")
print(f"p50/p95/p99: {percentile(latencies, 50)}/{percentile(latencies, 95)}/{percentile(latencies, 99)} ms")
print(f"error budget at {slo:.0%} SLO: {budget:.1%} of requests")
print(f"error rate: {error_rate:.1%} -> burn rate {burn:.1f}x")

for name, (total, bad) in {"1h": (100, 4), "5m": (10, 1)}.items():
    rate = bad / total
    print(f"{name} window: {bad}/{total} errors -> burn {rate / budget:.1f}x")
print("policy: page when the 1h and 5m burn both exceed 6x")
incident = {"1h": (100, 20), "5m": (10, 4)}
burns = {name: bad / total / budget for name, (total, bad) in incident.items()}
print(f"incident: 1h burn {burns['1h']:.1f}x, 5m burn {burns['5m']:.1f}x -> page")

spans = [("gateway", 12), ("auth", 8), ("db", 340), ("render", 20)]
total_ms = sum(ms for _, ms in spans)
print(f"trace req-42 total {total_ms}ms")
for name, ms in sorted(spans, key=lambda s: -s[1]):
    print(f"  {name} {ms}ms")
slowest = max(spans, key=lambda span: span[1])
print(f"critical path: {slowest[0]} {slowest[1] / total_ms:.0%} of the request")

users, routes, statuses = 500, 12, 5
print(f"metric with user_id label: {users * routes * statuses} series; at 10k users: {10000 * routes * statuses}")
print("keep user_id in traces and logs, not in metric labels")""",
        "line_notes": [
            "The SLI is computed from good and valid requests, not from uptime: a process that is up but returning 500s is not available.",
            "The error budget (1 - SLO) converts an abstract target into an allowance: at 99% you may fail 1 in 100.",
            "Burn rate divides the observed error rate by the budget rate, so 4x means you are spending the 30-day budget four times too fast.",
            "Two windows: the 5-minute one is fast but noisy, the 1-hour one is slower but harder to fool; requiring both reduces flapping.",
            "The trace sorting shows why you look at spans before guessing: the database owns 89% of the latency.",
            "The cardinality line is the cost model: labels multiply, so one high-cardinality label can create hundreds of thousands of series.",
        ],
        "expected_output": """requests: 100
availability SLI: 96.00%
p50/p95/p99: 289/477/494 ms
error budget at 99% SLO: 1.0% of requests
error rate: 4.0% -> burn rate 4.0x
1h window: 4/100 errors -> burn 4.0x
5m window: 1/10 errors -> burn 10.0x
policy: page when the 1h and 5m burn both exceed 6x
incident: 1h burn 20.0x, 5m burn 40.0x -> page
trace req-42 total 380ms
  db 340ms
  render 20ms
  gateway 12ms
  auth 8ms
critical path: db 89% of the request
metric with user_id label: 30000 series; at 10k users: 600000
keep user_id in traces and logs, not in metric labels""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The dashboard reports 99.9% availability while users report failures. Do not tune the "
            "alert first; audit the SLI. Check where it is measured (server-side metrics miss proxy, "
            "network and browser failures), what counts as a valid request (do 4xx count? do retries "
            "inflate the denominator?), which routes are included (a healthy homepage can hide a "
            "broken checkout), and how the query aggregates (averaging per-instance percentiles is "
            "not the same as a global percentile from a histogram). Compare a client-side sample and "
            "a trace of a failing request with the metric query. The usual outcome is a definition "
            "bug, not a lying dashboard. Fix the SLI, state it in the SLO document, and only then "
            "trust the burn-rate alert."
        ),
        "followups": [
            {
                "q": "Metrics, logs or traces - which do you use?",
                "a": "All three, for different questions. Metrics are cheap aggregates for trends, SLOs and alerting; logs are detailed events for 'what exactly happened'; traces are the per-request causal path for 'where did the time go'. Correlate them with a request id and trace id, and keep high-cardinality identity out of metric labels.",
            },
            {
                "q": "What is the difference between an SLI, an SLO and an SLA?",
                "a": "An SLI is the measured indicator (successful requests / valid requests). An SLO is the internal target for it (99% over 30 days). An SLA is an external contract, often with penalties, and should be looser than the SLO so the internal target leaves margin. The error budget comes from the SLO.",
            },
            {
                "q": "Why alert on burn rate instead of error rate?",
                "a": "A raw error rate has no sense of how much budget it consumes or over what window. Burn rate normalises by the SLO and lets you use multiple windows: a fast one for the spike, a slow one to avoid paging on noise. It also connects the alert to a policy - if you are not burning the budget, waking someone is a choice, not an emergency.",
            },
            {
                "q": "What do you put on a dashboard?",
                "a": "The golden signals per service - traffic, errors, latency (p50/p95/p99 from a histogram), saturation - plus the error budget and the key dependencies (database, queue, cache). Not every metric you emit. A dashboard that no one can read during an incident is decoration.",
            },
            {
                "q": "Why sample traces, and what does sampling break?",
                "a": "Full trace retention is expensive at volume. Head sampling decides at the start and is cheap but may discard rare failures; tail sampling decides after seeing the whole trace and can keep errors and slow requests. Sampling breaks exact counts, so use it for diagnosis, not for the SLI - the metric pipeline stays complete.",
            },
        ],
        "spoken_answer": (
            "I design observability with the system, not after it. First the user journeys and SLIs - "
            "availability and latency measured where users experience them - then an SLO and the error "
            "budget. I instrument the golden signals as histograms, propagate a request id and trace "
            "context, and keep high-cardinality identity in traces and logs rather than metric labels. "
            "Alerts are on symptoms using multi-window burn rate, each with a runbook. When an incident "
            "happens I use the trace to find the critical path and the logs to see the event, and the "
            "postmortem feeds back into thresholds and instrumentation. The failure mode I design "
            "against is a dashboard that looks healthy while users fail."
        ),
        "project_drill": [
            {
                "q": "app/db/models.py gives AgentRun run_type, status, stats JSON and error. Why is that a better operational record than a log line?",
                "a": "It is queryable and durable: you can list failed runs, compare durations and see the stats after the process exits. Logs are for the narrative; the run row is the state. app/pipeline.py writes it before doing any work, so a crash leaves a running row with no finished_at - the signal that something died mid-run.",
            },
            {
                "q": "app/pipeline.py logs 'Step N/6' and wraps each job in session.begin_nested(). What observability does that give you?",
                "a": "The step logs localise a slow or failing phase, and the savepoint means one failed job rolls back alone while the run continues. The exception is logged with log.exception, so the traceback is attached to the job id. That is symptom plus context, the two things an on-call engineer needs.",
            },
            {
                "q": "app/cli.py configures a stdout and a file handler for agent.log and runs uvicorn with access_log=False. What does that imply about where request visibility comes from?",
                "a": "The application log is the main narrative, and HTTP access logging is deliberately off at uvicorn. If you need per-request visibility you must add it deliberately (middleware metrics, proxy access logs) rather than expecting it from the server. Otherwise a slow endpoint leaves only application-level traces.",
            },
            {
                "q": "The /health route in app/api/routes.py is what app/server.py polls at startup. What should and should not go in it?",
                "a": "It should answer cheaply whether the app can serve - and be honest if a critical dependency is down. It should not run an expensive LLM call or a full pipeline; a health check that is slow or flaky becomes a restart loop under a liveness probe. Keep it cheap, and put dependency detail on a separate diagnostics endpoint.",
            },
            {
                "q": "Why is a SQLite-backed local tool different from a multi-service production system for observability?",
                "a": "There is one process and one file database, so logs and the runs table cover most of it. A distributed system adds network hops, partial failures and per-service clocks, which is why you need trace context, per-dependency metrics and client-side SLIs. The same principles (SLI, budget, cardinality, correlation) apply at both scales, just with different cost.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the SLO to 99.9% and recompute - the same 4 errors "
            "now burn 40x. Finally remove the database span and explain what the 'critical path' line "
            "reports and why that would be misleading in a real trace."
        ),
        "common_errors": [
            "Treating observability as something to add after launch.",
            "Averaging per-instance percentiles instead of aggregating a histogram.",
            "Putting user ids or URLs in metric labels.",
            "Alerting on CPU rather than on a user-visible symptom.",
            "Logging tokens, headers or full page bodies.",
            "A dashboard with every metric and no golden signals.",
        ],
        "modifications": [
            "Recompute the SLI excluding 4xx (client errors) and decide whether that is correct for your SLO.",
            "Add a queue-depth gauge and make the saturation story visible.",
            "Sample traces at 10% and show how a rare error disappears from the sample.",
            "Add a second route with a worse error rate and compare the global and per-route SLI.",
        ],
        "challenge": (
            "Write the observability section of a design document for a payments flow: SLIs, SLOs, "
            "the three signals, cardinality limits, alert policy with two windows, and the runbook "
            "steps for the top two failure modes - then justify each alert against a false-positive "
            "and a false-negative scenario."
        ),
        "interview": [
            {"q": "How would you design observability for a new service?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Metrics vs logs vs traces - when do you use each?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is p95 misleading and what would you add?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "mlops-distributed-inference": {
        "depth": "full",
        "intro": (
            "In one sentence: distributed inference splits either the requests (data parallelism), "
            "the tensors inside a layer (tensor parallelism) or the layers into stages (pipeline "
            "parallelism), and the right choice follows from whether you are out of memory, out of "
            "latency or out of throughput. This lesson sizes a model's weights and KV cache, compares "
            "the strategies and separates queue time from compute time."
        ),
        "what": (
            "Serving one model across multiple devices or many requests across replicas. Data "
            "parallelism replicates the whole model and puts a different request on each replica; "
            "tensor parallelism shards one layer's matrices across devices that cooperate on the same "
            "request; pipeline parallelism puts groups of layers on different stages and streams "
            "microbatches through them."
        ),
        "why": (
            "A model may simply not fit on one device, or one device may not meet the latency target "
            "for a request, or the service may need more aggregate throughput than one replica can "
            "give. Each goal points at a different parallelism, and choosing the wrong one adds "
            "communication cost without fixing the actual bottleneck."
        ),
        "where": [
            "Serving a large model that does not fit on one GPU",
            "Long-context inference where the KV cache dominates memory",
            "Many concurrent users needing aggregate throughput",
            "Autoscaling replicas behind a request queue",
        ],
        "how": [
            "Estimate weights: parameters x bytes per parameter (fp16 is 2 bytes, int8 1, int4 about 0.5).",
            "Estimate the KV cache: 2 (keys and values) x layers x heads x head_dim x sequence length x batch x bytes.",
            "Check what fits: weights plus KV cache plus activations must fit in device memory with headroom.",
            "If it does not fit: tensor parallelism for a single request's layer, pipeline parallelism across stages.",
            "If it fits but throughput is low: data parallelism (more replicas) or larger batches, bounded by KV memory.",
            "Measure prefill and decode separately: time to first token, inter-token latency, tokens per second, p95, queue time.",
            "Route requests by queue depth, not round-robin, and cap the batch by the KV budget.",
        ],
        "tradeoffs": [
            "Data parallelism: near-linear throughput, no single-request speedup, simple and robust.",
            "Tensor parallelism: cuts per-device compute and memory, but every layer needs an all-reduce - fast interconnect decides the win.",
            "Pipeline parallelism: fits layer groups on separate devices, but has bubbles; more microbatches shrink the bubble and increase latency.",
            "Bigger batch: more throughput per device, but the KV cache grows and each request waits longer - p95 suffers first.",
            "Longer context: KV memory grows linearly per sequence, so the batch must shrink or the model must evict/recompute.",
            "More replicas: more cost and more scheduling, but better isolation and tail latency than one giant deployment.",
        ],
        "architecture": [
            "client -> API -> request queue/router -> model replicas (each with its own parallel layout)",
            "replica internals: prefill (prompt, compute-bound) then decode loop (memory-bandwidth-bound, one token at a time)",
            "KV cache: per-layer keys and values per sequence, the dominant memory at long context",
            "parallel layout: tp inside a replica, pp across stages of a replica, dp across replicas",
            "telemetry: queue depth/time, TTFT, inter-token latency, tokens/s, GPU memory, KV utilisation",
        ],
        "worked_example": (
            "An 8B-parameter model in fp16 weighs 14.9 GiB. Its KV cache is 512 KiB per token, so a "
            "4096-token sequence needs 2 GiB. On a 24 GiB device with 10% headroom that allows a batch "
            "of 3 with tensor parallelism 1, 14 with TP=2 and 35 with TP=4 - the weights are sharded and "
            "so is the KV cache. TP=4 cuts a decode step from 320ms to 128ms, only 2.5x on 4 GPUs, "
            "because every layer pays an all-reduce. A 4-stage pipeline with 4 microbatches wastes "
            "42.9% of its time in the bubble; 16 microbatches reduce that to 15.8%."
        ),
        "skeleton": """GIB = 1024 ** 3
GPU_GIB, USABLE = 24, 0.9
PARAMS, FP16 = 8_000_000_000, 2
LAYERS, HEADS, HEAD_DIM, CTX = 32, 32, 128, 4096

weights = PARAMS * FP16
kv_per_token = 2 * LAYERS * HEADS * HEAD_DIM * FP16
kv_per_seq = kv_per_token * CTX


def max_batch(tp):
    # TODO: weights/tp + batch * kv_per_seq/tp <= USABLE * GPU
    ...


def step_ms(tp, layer_ms=10.0, allreduce_ms=1.5):
    # TODO: per-layer compute/tp + communication, times layers
    ...

# TODO: pipeline bubble (stages - 1) / (microbatches + stages - 1)
# TODO: data-parallel aggregate throughput vs per-request latency
# TODO: queue simulation: p95 wait, not just average
""",
        "implementation": """import heapq

GIB = 1024 ** 3
GPU_GIB, USABLE = 24, 0.9
PARAMS, FP16 = 8_000_000_000, 2
LAYERS, HEADS, HEAD_DIM, CTX = 32, 32, 128, 4096

weights = PARAMS * FP16
kv_per_token = 2 * LAYERS * HEADS * HEAD_DIM * FP16
kv_per_seq = kv_per_token * CTX


def max_batch(tp):
    weights_per_gpu = weights / tp
    kv_per_seq_per_gpu = kv_per_seq / tp
    batch = 0
    while weights_per_gpu + kv_per_seq_per_gpu * (batch + 1) <= USABLE * GPU_GIB * GIB:
        batch += 1
    return batch


print(f"weights: {weights / GIB:.1f} GiB (fp16)")
print(f"kv per token: {kv_per_token / 1024:.0f} KiB, per 4096-token sequence: {kv_per_seq / GIB:.1f} GiB")
for tp in (1, 2, 4):
    print(f"tp={tp}: weights/GPU {weights / tp / GIB:.1f} GiB, max batch {max_batch(tp)}")

LAYER_MS, ALLREDUCE_MS = 10.0, 1.5


def step_ms(tp):
    per_layer = LAYER_MS / tp + (ALLREDUCE_MS if tp > 1 else 0)
    return per_layer * LAYERS


for tp in (1, 4):
    print(f"tp={tp}: decode step {step_ms(tp):.0f} ms -> {1000 / step_ms(tp):.1f} tok/s per sequence")
print(f"tp=4 speedup: {step_ms(1) / step_ms(4):.1f}x on 4 GPUs, not 4x")

for stages, micro in ((4, 4), (4, 16)):
    bubble = (stages - 1) / (micro + stages - 1)
    print(f"pipeline stages={stages} microbatches={micro}: bubble {bubble:.1%}")

PER_REPLICA = 40
for replicas in (1, 4):
    print(f"data parallel x{replicas}: {replicas * PER_REPLICA} tok/s aggregate, per-request latency unchanged")


def percentile(values, p):
    ordered = sorted(values)
    rank = max(1, round(p / 100 * len(ordered)))
    return ordered[rank - 1]


def queue_waits(service=20, workers=2):
    # Bursts of three requests every 30ms: the average load equals capacity.
    arrivals = [group * 30 + offset for group in range(10) for offset in range(3)]
    free = [0] * workers
    heapq.heapify(free)
    waits = []
    for arrived in arrivals:
        ready = heapq.heappop(free)
        start = max(arrived, ready)
        waits.append(start - arrived)
        heapq.heappush(free, start + service)
    return waits


waits = queue_waits()
print(f"queue p50 wait {percentile(waits, 50)} ms, p95 wait {percentile(waits, 95)} ms (2 workers, 20ms service, bursts of 3 every 30ms)")""",
        "line_notes": [
            "Weights are parameters times bytes per parameter; changing fp16 to int8 halves this line and changes every fit calculation.",
            "The KV cache has a factor 2 for keys and values, and grows with layers, heads, head_dim, sequence length and batch - it is why long context is a memory problem.",
            "max_batch() searches for the largest batch that still fits with 10% headroom; a real server must also leave room for activations and fragmentation.",
            "Tensor parallelism divides both the weights and the KV cache, which is why the batch limit grows faster than the weight saving alone suggests.",
            "The decode-step model charges compute divided by tp plus one all-reduce per layer: that additive communication is the reason the speedup is not linear.",
            "The pipeline bubble formula is (stages - 1) / (microbatches + stages - 1); more microbatches shrink the fraction but add per-request latency.",
            "Data parallel replicas multiply aggregate throughput while each request still sees one replica's latency.",
            "The queue simulation shows why p95 must be measured: the average wait is hidden by bursts even when average load equals capacity.",
        ],
        "expected_output": """weights: 14.9 GiB (fp16)
kv per token: 512 KiB, per 4096-token sequence: 2.0 GiB
tp=1: weights/GPU 14.9 GiB, max batch 3
tp=2: weights/GPU 7.5 GiB, max batch 14
tp=4: weights/GPU 3.7 GiB, max batch 35
tp=1: decode step 320 ms -> 3.1 tok/s per sequence
tp=4: decode step 128 ms -> 7.8 tok/s per sequence
tp=4 speedup: 2.5x on 4 GPUs, not 4x
pipeline stages=4 microbatches=4: bubble 42.9%
pipeline stages=4 microbatches=16: bubble 15.8%
data parallel x1: 40 tok/s aggregate, per-request latency unchanged
data parallel x4: 160 tok/s aggregate, per-request latency unchanged
queue p50 wait 9 ms, p95 wait 18 ms (2 workers, 20ms service, bursts of 3 every 30ms)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "We added GPUs and p95 latency got worse. First separate the time: log queue time, "
            "prefill time and decode time per request. If queue time dominates, the problem is "
            "routing or batch policy, not compute. If decode time dominates on TP=4, the all-reduce "
            "is expensive - check the interconnect and the number of TP ranks before blaming the "
            "model. If throughput rose while p95 fell apart, the batch is too large for the KV "
            "budget or too many long-context requests share a replica. Check GPU memory and KV "
            "utilisation at the same timestamps as the latency spike. Change one variable - TP "
            "degree, batch cap or replica count - and re-run the same prompt set, comparing TTFT "
            "and inter-token latency separately."
        ),
        "followups": [
            {
                "q": "Tensor vs pipeline parallelism?",
                "a": "Tensor parallelism splits the work inside each layer: every device computes part of every layer, so it needs an all-reduce per layer and a fast interconnect, but it reduces per-request latency. Pipeline parallelism assigns whole layer groups to stages: communication is only at stage boundaries, but the pipeline has bubbles and a request traverses all stages. Use TP when latency and a fast link matter; PP when you need to span slow links or fit many layers.",
            },
            {
                "q": "Why does the KV cache dominate memory at long context?",
                "a": "It grows linearly with sequence length and batch and is stored per layer for both keys and values. Weights are fixed; the KV cache is not. At 4096 tokens one sequence already matches a large slice of the weights in this example, so the batch must shrink as context grows, which is why context length and concurrency trade off directly.",
            },
            {
                "q": "When is data parallelism the right choice?",
                "a": "When the model fits on one device and you need aggregate throughput or isolation. Each replica is independent, so it scales nearly linearly with no communication in the request path, and a failure is contained. It does not make one request faster - if latency is the goal, look at TP or a smaller model first.",
            },
            {
                "q": "Does a bigger batch always improve throughput?",
                "a": "No. It improves throughput until the device is saturated, then it only increases latency and memory pressure. With a KV cache, a larger batch can force eviction or OOM at long context. The right batch is the largest one that fits the KV budget while keeping p95 within target - and it often varies with prompt length, which is why continuous batching exists.",
            },
            {
                "q": "How do you tell whether the bottleneck is queueing or compute?",
                "a": "Timestamp the request at arrival, at start of prefill and at each decode step. Queue time is start minus arrival; compute is the rest. If queue time is the p95 driver, add replicas or route better; if decode time is, optimise the model, batch or TP. Without that split, 'add a GPU' is a guess.",
            },
        ],
        "spoken_answer": (
            "Distributed inference is three different tools for three different problems. If the model "
            "does not fit, I shard it: tensor parallelism inside a layer, pipeline parallelism across "
            "layer groups. If I need throughput, I replicate it: data parallelism, each replica serving "
            "different requests. The sizing starts from weights plus KV cache - the KV cache is per "
            "sequence and grows with context and batch, so long context directly reduces concurrency. "
            "Tensor parallelism helps latency but pays an all-reduce every layer, so the speedup is "
            "sublinear; pipeline parallelism has bubbles that more microbatches shrink. Finally I "
            "measure TTFT, inter-token latency and p95 queue time separately, because adding GPUs "
            "without that split is how you make p95 worse."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py guards every call with free RAM and a timeout before using a local model. Why does that matter more in distributed inference?",
                "a": "In a distributed deployment the model may be on another host with its own memory pressure; a call that assumes the model is resident can OOM a shared server or hang. The guard turns an unavailable model into a fast, explicit fallback instead of a timeout storm. In this repo the fallback is the deterministic path, which is the same principle as a degraded response in a serving cluster.",
            },
            {
                "q": "OllamaClient.generate_json sets num_ctx=4096 and num_predict=num_predict. How do those two settings relate to the KV cache calculation?",
                "a": "num_ctx caps the sequence length the model must hold, which bounds the KV cache per request; num_predict caps the generated tokens, which bounds the decode time. Together they are the local analogue of a batch and context budget: without them one long request can consume the memory or time that other requests need.",
            },
            {
                "q": "app/domain/llm.py caches the status check until refresh=True. What is the serving analogy, and what is the risk?",
                "a": "It is a health check with a cached result - cheap, but stale. In a serving cluster the same pattern appears in readiness caches and endpoint lists: fast until the state changes and requests keep going to a dead replica. The refresh path and the TTL are the design decision, exactly as they are here.",
            },
            {
                "q": "Why does app/config.py keep ollama_host, model and timeout configurable instead of hard-coded?",
                "a": "The model server is an external dependency with its own capacity; host, model name and timeout change per machine and per deployment. Making them settings is what allows the same code to run against a tiny local model or a larger remote one - the same reason a serving system separates the model config from the request path.",
            },
            {
                "q": "docs/ARCHITECTURE.md calls the LLM optional enrichment. How would you label the metrics for that path in a serving dashboard?",
                "a": "As a dependency with its own SLI: call rate, failure rate, latency and fallback rate, separate from the deterministic path's success. If the LLM is optional, its failures should not page as an outage, but a rising fallback rate is a signal worth a ticket. That separation of critical and optional dependencies is the core observability decision for inference.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change FP16 to 1 (int8) and predict every memory line "
            "before running. Finally set the all-reduce cost to 0.5ms and explain why tp=4 gets "
            "closer to 4x without any hardware change."
        ),
        "common_errors": [
            "Assuming more GPUs always means lower latency.",
            "Forgetting the KV cache when computing whether a batch fits.",
            "Comparing parallelism strategies without separating prefill, decode and queue time.",
            "Ignoring the pipeline bubble when choosing the microbatch count.",
            "Measuring average latency when the SLO is on p95.",
            "Scaling replicas to fix a single-request latency problem.",
        ],
        "modifications": [
            "Double the context length and recompute the max batch for each TP degree.",
            "Change the all-reduce cost and find the TP degree where it stops paying off.",
            "Add a third pipeline configuration with 8 stages and compare bubbles.",
            "Make the queue arrival rate exceed capacity and show the wait growing without bound.",
        ],
        "challenge": (
            "Given a model that fits on one device but misses the p95 latency target at 20 concurrent "
            "requests, choose between TP, more replicas and smaller batches. State the measurement that "
            "would decide it, and predict what each choice does to throughput, p95 and cost."
        ),
        "interview": [
            {"q": "Tensor vs pipeline parallelism?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does the KV cache dominate memory at long context?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you choose a batch size for an inference service?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "fe-api-integration": {
        "depth": "full",
        "intro": (
            "In one sentence: calling an API from the browser is a state machine with four outcomes - "
            "loading, success, empty and error - plus a cancellation rule so a slow old response cannot "
            "overwrite a fast new one. This lesson simulates the race, the token guard, and the mapping "
            "from status codes and payload shapes to what the user sees."
        ),
        "what": (
            "API integration is the frontend layer that turns HTTP responses into UI states: building "
            "the request (base URL, auth, query), handling the lifecycle (loading, abort), validating "
            "the payload, mapping failures to messages, and rendering data, emptiness or an error with "
            "a retry path."
        ),
        "why": (
            "Half of the bugs in a UI are unhandled states: the spinner that never stops because an "
            "error was swallowed, the empty list rendered as a crash, the expired session shown as a "
            "generic failure, or the search results flickering back to an older query. Treating the "
            "response as an untrusted, asynchronous event instead of a guaranteed value removes that "
            "whole class of bugs."
        ),
        "where": [
            "Search pages with fast typing",
            "Chat clients streaming responses",
            "Dashboards loading several endpoints",
            "Forms that submit and need to show field-level errors",
            "File uploads with progress and retry",
        ],
        "how": [
            "Centralise one client: base URL from config, auth header or cookie, timeout, error mapping.",
            "Model the request as a state machine: idle -> loading -> success | empty | error.",
            "Attach a request id or AbortController and drop or abort any response that is no longer the latest.",
            "Check the HTTP status first, then validate the payload shape before reading fields.",
            "Map 401 to re-auth, 403 to forbidden, 404 to not found, 429 to back off, 5xx to retryable.",
            "Render each state explicitly: skeleton, rows, empty message, error with retry.",
            "Retry only idempotent requests, with backoff and a cap; never retry a POST blindly.",
            "Keep auth tokens in httpOnly cookies or memory; avoid localStorage for sensitive tokens.",
        ],
        "tradeoffs": [
            "Abort vs ignore: aborting frees the connection and server work; ignoring is simpler but wastes both.",
            "Retry vs duplicate writes: only safe for idempotent requests unless the server supports an idempotency key.",
            "Optimistic UI vs truth: instant feedback, but you must reconcile or roll back on failure.",
            "Polling vs SSE/WebSocket: polling is simple and stateless; streaming is efficient but needs reconnection logic.",
            "Client-side vs server-side validation: the client is for feedback, the server is for correctness - never trust the client.",
            "Cache vs freshness: a cached list is fast but can show stale approvals; key by user and invalidate after writes.",
            "In-memory token vs httpOnly cookie: memory is safer from XSS persistence but lost on reload; a cookie is durable but needs CSRF care.",
        ],
        "architecture": [
            "component -> state machine (loading/data/error) -> API client -> fetch -> response mapper",
            "API client owns: base URL, auth, timeout, abort signal, error normalisation",
            "response mapper: status -> error kind; payload -> validated domain object",
            "render layer: one branch per state, never 'data or nothing'",
            "cross-cutting: request id in logs, retry policy, cache invalidation, error boundary",
        ],
        "worked_example": (
            "The user types 'ab' at t=0, then 'abc' at t=5. The 'ab' response is slow (60ms) and the "
            "'abc' response is fast (10ms). Without a guard, 'abc' renders at t=15 and 'ab' overwrites "
            "it at t=60: the UI shows the results for a query that is no longer in the box. With a "
            "request token, the late 'ab' response is recognised as stale and dropped, so the final "
            "UI matches the latest input."
        ),
        "skeleton": """class RequestToken:
    def __init__(self):
        self.latest = 0

    def begin(self):
        # TODO: increment and return a ticket
        ...

    def current(self, ticket):
        # TODO: is this still the latest request?
        ...


def run(cancel_stale):
    # TODO: start requests, then process responses in completion order
    ...


def from_response(status, payload):
    # TODO: map 401, 5xx, other statuses, wrong shape, empty, success
    ...
""",
        "implementation": """class RequestToken:
    def __init__(self):
        self.latest = 0

    def begin(self):
        self.latest += 1
        return self.latest

    def current(self, ticket):
        return ticket == self.latest


REQUESTS = [("ab", 0, 60), ("abc", 5, 10)]  # query, start, latency


def n_rows(n):
    return f"{n} row" if n == 1 else f"{n} rows"


def run(cancel_stale):
    token = RequestToken()
    tickets = {query: token.begin() for query, _, _ in REQUESTS}
    final = None
    for done_at, query in sorted((start + latency, query) for query, start, latency in REQUESTS):
        rows = {"ab": 1, "abc": 2}[query]
        if cancel_stale and not token.current(tickets[query]):
            print(f"t={done_at} drop stale '{query}'")
            continue
        print(f"t={done_at} render '{query}': {n_rows(rows)}")
        final = (query, rows)
    return final


print("--- without cancellation ---")
query, rows = run(False)
print(f"final UI: {n_rows(rows)} from '{query}'")
print("--- with a request token ---")
query, rows = run(True)
print(f"final UI: {n_rows(rows)} from '{query}'")


def view(state):
    if state["kind"] == "loading":
        return "loading: skeleton rows"
    if state["kind"] == "success":
        return f"success: {n_rows(len(state['items']))}"
    if state["kind"] == "empty":
        return "empty: no jobs match"
    return f"error: {state['message']} (retry)"


def from_response(status, payload):
    if status == 401:
        return {"kind": "error", "message": "session expired; re-auth"}
    if status >= 500:
        return {"kind": "error", "message": "server error; retry"}
    if status != 200:
        return {"kind": "error", "message": f"unexpected status {status}"}
    if not isinstance(payload, dict) or not isinstance(payload.get("items"), list):
        return {"kind": "error", "message": "invalid payload"}
    if not payload["items"]:
        return {"kind": "empty"}
    return {"kind": "success", "items": payload["items"]}


print("--- four states ---")
print("first paint:", view({"kind": "loading"}))
for label, status, payload in [
    ("200 data", 200, {"items": ["a", "b"]}),
    ("200 empty", 200, {"items": []}),
    ("401", 401, {"detail": "token"}),
    ("500", 500, None),
    ("200 wrong shape", 200, {"rows": []}),
]:
    print(f"{label}: {view(from_response(status, payload))}")""",
        "line_notes": [
            "The token is incremented when a request starts, so the newest request always owns the highest ticket.",
            "A response is rendered only if its ticket is still the latest - this is the whole stale-response fix.",
            "Requests complete in latency order, not start order; the sorted list makes that explicit.",
            "Without the guard the late response wins simply because it arrives last, which is the bug users see as flicker.",
            "Status is checked before the payload: a 500 body is not the success shape.",
            "Shape validation (dict with a list) turns a backend change into a clear error instead of a TypeError deep in render.",
            "Empty is a success branch, not an error: 200 with no items means 'nothing matches', not 'the server failed'.",
        ],
        "expected_output": """--- without cancellation ---
t=15 render 'abc': 2 rows
t=60 render 'ab': 1 row
final UI: 1 row from 'ab'
--- with a request token ---
t=15 render 'abc': 2 rows
t=60 drop stale 'ab'
final UI: 2 rows from 'abc'
--- four states ---
first paint: loading: skeleton rows
200 data: success: 2 rows
200 empty: empty: no jobs match
401: error: session expired; re-auth (retry)
500: error: server error; retry (retry)
200 wrong shape: error: invalid payload (retry)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user types quickly in a search box and the list flickers back to older results. This is "
            "the stale-response race, not a rendering bug. Diagnose by logging each request's query, "
            "start time and completion time, plus the query that was rendered: you will see a response "
            "for an old query arriving after a newer one. Do not 'fix' it by disabling the input or by "
            "adding a fixed delay. Abort the previous request (AbortController) or keep a request token "
            "and drop non-current responses, then verify with a throttled network profile and the same "
            "fast typing. The same class of bug appears on tab switches and route changes, where the "
            "component unmounts while a request is in flight - abort on cleanup, and never call "
            "setState on an unmounted component."
        ),
        "followups": [
            {
                "q": "How do you prevent a stale response from overwriting a newer one?",
                "a": "Associate each request with a token or AbortController and treat only the latest as current. On response, compare the token before rendering; on cleanup, abort the in-flight request. The token approach also covers environments where abort is unsupported, and it works for any async source, not just fetch.",
            },
            {
                "q": "Why validate the response shape if the backend is yours?",
                "a": "Because the contract changes over time, errors return HTML or a different JSON shape, proxies inject pages, and deployments are not atomic. A light validation at the boundary turns a confusing crash deep in the render into a clear 'invalid response' state. Typed clients or schema validation make this cheap.",
            },
            {
                "q": "Where do you store an auth token?",
                "a": "Prefer an httpOnly, Secure, SameSite cookie for session tokens - JavaScript cannot read it, so XSS cannot exfiltrate it - with CSRF protection where needed. If you must use a bearer token in the SPA, keep it in memory rather than localStorage so it does not persist across XSS or reloads. There is no storage that makes XSS harmless; escaping remains the primary defence.",
            },
            {
                "q": "When do you retry a failed request?",
                "a": "Only when it is safe - GET and other idempotent calls - with exponential backoff, jitter and a cap. A POST needs an idempotency key on the server before the client may retry it, otherwise a network timeout can create a duplicate. Show the retry affordance for 5xx and network errors; do not auto-retry 4xx.",
            },
            {
                "q": "Why is empty different from error?",
                "a": "They need different UI and different user action. Empty means the request succeeded and there is nothing to show: suggest changing filters or creating something. Error means the outcome is unknown and retry is appropriate. Collapsing them into 'no data' hides outages as emptiness and makes users think the product has no content.",
            },
        ],
        "spoken_answer": (
            "I treat an API call as a state machine, not a value: loading, success, empty and error, with "
            "a cancellation rule. One client owns the base URL, auth, timeout and error mapping. Every "
            "request gets a token or an abort controller; when a response arrives I check it is still the "
            "latest before rendering, because responses complete out of order. I check the status, then "
            "validate the payload shape, then map to a domain object. 401 means re-auth, 5xx means retry "
            "with backoff, empty is a success branch with its own message. Tokens live in httpOnly cookies "
            "or memory. The bug I have seen most is the stale response overwriting newer results, and the "
            "fix is the token, not a delay."
        ),
        "project_drill": [
            {
                "q": "app/coach/static/coach.js is written as progressive enhancement. Why does that matter for API integration?",
                "a": "The page must work as server-rendered HTML first, with the JavaScript improving it (countdown, Tab handling, unsaved-changes warning) rather than owning all state. That means a failed script or a slow API never leaves a blank page - the same principle as rendering an explicit error state instead of assuming the request succeeds.",
            },
            {
                "q": "app/api/static/sw.js caches only /static/ assets and never HTML or API responses. What does that say about the four-state model?",
                "a": "Cached API responses would make 'loading' lie and could show another session's personal data. By caching only immutable assets, the service worker keeps the shell fast while every API call stays live and must handle its own states. It is the frontend version of 'cache static, never personal responses'.",
            },
            {
                "q": "app/api/routes.py mixes server-rendered HTML routes with JSON endpoints like /api/jobs and /api/stats. How would a client integrate differently with each?",
                "a": "The HTML routes return a page - the client navigates or swaps a fragment and does not parse data out of it. The JSON endpoints return data, so the client must validate the shape, handle status codes and render the states itself. Mixing the two is fine, but the error handling belongs to whichever layer owns the response.",
            },
            {
                "q": "The access guard in app/api/main.py can return 403 with a JSON detail. How should the frontend surface that?",
                "a": "As a distinct forbidden state, not a generic error and not a retry loop: the request will not succeed until the user changes something (uses the token, enables remote access). Read the detail when present, offer the action, and never retry a 403 automatically.",
            },
            {
                "q": "app/api/static/app.js uses navigator.clipboard with a window.prompt fallback inside try/catch. What is the general lesson?",
                "a": "Browser APIs fail for reasons outside your control (permissions, insecure context), so every call needs a fallback path and an error branch. The same discipline applies to fetch: a rejected promise is a normal outcome, not an exception to ignore.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then swap the latencies so 'ab' finishes first and explain why "
            "the token version changes nothing in that case. Finally add a 429 response and decide "
            "whether it should retry automatically."
        ),
        "common_errors": [
            "Assuming every response has the shape you expect.",
            "Showing a spinner forever because the error path never resets state.",
            "Rendering empty data as an error, or an error as empty data.",
            "Letting a slow old response overwrite a newer one.",
            "Retrying a POST and creating a duplicate.",
            "Storing a sensitive token in localStorage.",
        ],
        "modifications": [
            "Add a timeout branch that aborts after 30 seconds and renders a retry.",
            "Add a 429 with Retry-After and implement the backoff.",
            "Make the search input debounce requests and show why debounce alone does not fix the race.",
            "Add optimistic update for a like button and roll it back on 500.",
        ],
        "challenge": (
            "Design the client for a paginated, filterable list with a slow backend: state shape, "
            "cancellation, caching between filter changes, error and empty states, and how you would "
            "test the race deterministically."
        ),
        "interview": [
            {"q": "How do you prevent a stale response from overwriting a newer one?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle auth expiry in a SPA?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When is it safe to retry a request?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "mob-flutter": {
        "depth": "full",
        "intro": (
            "In one sentence: in Flutter everything is an immutable widget configuration, mutable State "
            "lives beside it in the element tree, and layout flows constraints down the tree while sizes "
            "flow back up. This lesson builds a tiny widget/element/state/layout model to show rebuilds, "
            "const reuse and Expanded sizing without a device."
        ),
        "what": (
            "Flutter builds a UI from widgets. A StatelessWidget is pure configuration; a StatefulWidget "
            "is configuration plus a separate State object that survives rebuilds. The framework "
            "inflates widgets into Elements (identity and lifecycle) and RenderObjects (layout and "
            "paint). Hot reload, keys and const constructors all make sense in terms of that tree."
        ),
        "why": (
            "The rebuild model explains performance and lifecycle: setState marks one element dirty and "
            "rebuilds its subtree, not the whole app; a widget with the same type and key updates its "
            "element, otherwise the element and its state are replaced. Without this model people "
            "fight lost state, unnecessary rebuilds and layout overflow by trial and error."
        ),
        "where": [
            "Forms with local field state",
            "Lists where item state must follow an item after reordering",
            "Animations driven by a State",
            "Navigation where a page keeps or discards state",
            "Layouts that overflow on small screens",
        ],
        "how": [
            "build() returns a widget tree; it may be called many times and must stay pure.",
            "The framework reconciles the new widget with the existing element: same runtimeType and key -> update, else replace.",
            "StatefulElement keeps the State object across widget updates; dispose() is called when the element is removed.",
            "setState marks the element dirty; the next frame rebuilds that subtree and diffs children.",
            "const widgets are canonicalised, so an identical instance lets reconciliation short-circuit.",
            "Layout: parent passes Constraints down; children return sizes up; the parent positions them (Row/Column, Expanded, Flexible).",
            "Paint happens after layout; overflow is a layout-time complaint, not a paint error.",
        ],
        "tradeoffs": [
            "Stateless vs Stateful: prefer stateless until mutable lifecycle state is actually needed.",
            "Local state vs lifted state: local is simpler; shared state across routes needs a store (Provider, Riverpod, Bloc).",
            "const constructors: less rebuild work, but they require compile-time constants and can make dynamic values awkward.",
            "Keys: preserve state across reorder, but GlobalKey is expensive and breaks tree encapsulation.",
            "Rebuild scope: splitting widgets narrows rebuilds at the cost of more classes.",
            "Framework-managed vs manual controllers: TextEditingController needs disposal; letting the widget own it is easier but less flexible.",
            "ListView vs Column: lazy building is essential for long lists; a Column builds everything.",
        ],
        "architecture": [
            "Widget: immutable configuration (StatelessWidget, StatefulWidget, Text, Row, Expanded)",
            "Element: the instance in the tree; holds State for StatefulElement and decides update vs replace",
            "RenderObject: performs layout (constraints down, sizes up) and paint",
            "BuildContext is the Element - that is why context depends on position in the tree",
            "InheritedWidget/Provider: data flows down, callbacks flow up",
        ],
        "worked_example": (
            "A parent rebuilds: a new Header() is a different object at the same position, so the "
            "element rebuilds; a module-level const Header is the same object, so reconciliation can "
            "skip it. The CounterText widget is replaced but the State object behind it survives, "
            "which is why the counter does not reset. In layout, a Row with 300px of width gives 24px "
            "to a fixed Text('Job') and the remaining 276px to an Expanded child - the child cannot "
            "exceed the constraint it was handed."
        ),
        "skeleton": """class Widget:
    pass


class Element:
    def update(self, new):
        # TODO: identical widget -> skip; otherwise rebuild
        ...


# TODO: show State surviving a widget replacement
# TODO: layout: Row gives Expanded a tight width from the leftover space
""",
        "implementation": """class Widget:
    pass


class Header(Widget):
    pass


class CounterText(Widget):
    def __init__(self, count):
        self.count = count


CONST_HEADER = Header()


class Element:
    def __init__(self, widget):
        self.widget = widget

    def update(self, new):
        if self.widget is new:  # const widgets are canonicalised
            print(f"skip rebuild: {type(new).__name__}")
            return
        print(f"rebuild: {type(new).__name__}")
        self.widget = new


header_el = Element(Header())
counter_el = Element(CounterText(0))
print("--- setState: parent builds new widget objects ---")
header_el.update(Header())
counter_el.update(CounterText(1))
print("--- const header: identical object on the next build ---")
header_el.update(CONST_HEADER)
header_el.update(CONST_HEADER)


class CounterState:
    def __init__(self):
        self.count = 0

    def set_state(self):
        self.count += 1


state = CounterState()
first = CounterText(state.count)
state.set_state()
second = CounterText(state.count)
print("--- state survives the widget ---")
print("widget replaced:", first is not second)
print("state kept:", state.count)


class Constraints:
    def __init__(self, max_width, max_height):
        self.max_width = max_width
        self.max_height = max_height


class RenderText:
    def __init__(self, text):
        self.text = text

    def layout(self, c):
        return (min(len(self.text) * 8, c.max_width), 16)


class Expanded:
    def __init__(self, child):
        self.child = child


class Row:
    def __init__(self, children):
        self.children = children

    def layout(self, c):
        fixed = sum(child.layout(c)[0] for child in self.children if not isinstance(child, Expanded))
        flexible = sum(1 for child in self.children if isinstance(child, Expanded))
        slot = max(0, c.max_width - fixed) // flexible
        width = height = 0
        for child in self.children:
            if isinstance(child, Expanded):
                _, h = child.child.layout(Constraints(slot, c.max_height))
                w = slot  # Expanded gives a tight width
            else:
                w, h = child.layout(c)
            width += w
            height = max(height, h)
        return (width, height)


constraints = Constraints(300, 100)
row = Row([RenderText("Job"), Expanded(RenderText("Agent dashboard"))])
print("--- layout: constraints down, sizes up ---")
print("Row max width:", constraints.max_width)
print("fixed child 'Job':", RenderText("Job").layout(constraints)[0])
print("Expanded slot:", constraints.max_width - RenderText("Job").layout(constraints)[0])
print("Row size:", row.layout(constraints))
print("long text clipped to max width:", RenderText("A very long label").layout(Constraints(80, 20)))""",
        "line_notes": [
            "Widgets are plain configuration objects: comparing them by identity is enough because the framework replaces rather than mutates them.",
            "A new Header() on every build is a different object, so the element rebuilds; the same const instance lets it skip.",
            "The first const swap still rebuilds - the element had a non-const widget - but every subsequent identical build skips.",
            "State lives outside the widget: replacing CounterText does not reset CounterState, which is the point of StatefulWidget.",
            "Constraints flow down, sizes flow up: RenderText never returns a width above max_width.",
            "Expanded receives the leftover space and gives its child a tight width, which is why the Row fills 300 even though the text is shorter.",
        ],
        "expected_output": """--- setState: parent builds new widget objects ---
rebuild: Header
rebuild: CounterText
--- const header: identical object on the next build ---
rebuild: Header
skip rebuild: Header
--- state survives the widget ---
widget replaced: True
state kept: 1
--- layout: constraints down, sizes up ---
Row max width: 300
fixed child 'Job': 24
Expanded slot: 276
Row size: (300, 16)
long text clipped to max width: (80, 16)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A list of editable rows loses its text when the user reorders or deletes an item. The "
            "widgets look right, so the bug is identity: the element tree matches children by index and "
            "type, so after a reorder the state from row 2 is attached to the widget now at position 2. "
            "Diagnose by logging the State object id and the item id in initState and build while "
            "reordering: the ids diverge. Fix with a ValueKey(item.id) on each row so reconciliation "
            "moves the element with its item instead of reusing the position. Do not use a GlobalKey to "
            "paper over it, and do not move the text into a global store unless it is genuinely shared. "
            "The same reasoning explains a page resetting when its widget type changes in a conditional."
        ),
        "followups": [
            {
                "q": "StatelessWidget vs StatefulWidget?",
                "a": "A StatelessWidget is configuration only: build() depends on its fields and the context. A StatefulWidget is configuration plus a State object that persists across widget updates and has a lifecycle (initState, didUpdateWidget, dispose). Use stateful only when you need mutable state that outlives a build, like a controller or an animation.",
            },
            {
                "q": "Why does const help performance?",
                "a": "A const widget is canonicalised at compile time, so identical const expressions are the same instance. During reconciliation, an identical widget lets Flutter skip rebuilding that subtree. It is not magic - it only helps where the widget is actually constant - but it is free and makes rebuild boundaries explicit.",
            },
            {
                "q": "What is a Key for?",
                "a": "A Key preserves element identity when the position in a list changes. Without it, children are matched by index and state follows the position, not the item. ValueKey(item.id) is the usual fix for reorder/delete bugs; GlobalKey gives access across the tree but is costly and should be rare.",
            },
            {
                "q": "What is BuildContext, really?",
                "a": "It is the Element: a handle to the widget's location in the tree. That is why context can find InheritedWidgets above it, why it is only valid while mounted, and why using it after an await without a mounted check is a bug.",
            },
            {
                "q": "Why does my Column overflow but a ListView does not?",
                "a": "A Column lays out all children with unbounded height and then complains if the total exceeds its constraint. A ListView is scrollable and builds lazily, so it accepts unbounded content. The fix for a Column is Expanded/Flexible, SingleChildScrollView, or replacing it with a lazy list - not reducing font sizes until it fits one device.",
            },
        ],
        "spoken_answer": (
            "Flutter is three trees: widgets are immutable configuration, elements hold identity and "
            "state, render objects do layout and paint. A rebuild creates new widgets; reconciliation "
            "compares type and key, so the same const widget can be skipped while a changed widget "
            "updates its element - and the State object survives that update. setState marks an element "
            "dirty, not the app. Layout is constraints down, sizes up: a parent hands a max width, a "
            "child returns a size within it, and Expanded divides the leftover with a tight width. Most "
            "'weird' Flutter bugs are identity bugs - missing keys, a changed widget type, or a "
            "stateful value stored in the widget instead of the State."
        ),
        "project_drill": [
            {
                "q": "This repository has no Flutter client; the coach UI is server-rendered Jinja plus vanilla JS (app/coach/templates, app/coach/static/coach.js). What would carry over if you ported it to Flutter?",
                "a": "The state ownership: today the server owns the session and the page, and coach.js only enhances it (countdown, tab handling, unsaved-changes warning). In Flutter the equivalent is a StatefulWidget per screen owning ephemeral UI state, with the server data fetched into a model - the same split, just moved into the client. The progressive-enhancement principle becomes explicit loading/error/empty branches.",
            },
            {
                "q": "app/api/templates/base.html is a shared shell with a nav and a content block. What is the Flutter analogue?",
                "a": "A scaffold widget: a common shell (navigation, app bar, footer) with a slot for the page content, composed rather than inherited by template inheritance. In Flutter you compose widgets - a Scaffold with a body - while Jinja uses template inheritance; the design goal, one shell and many pages, is identical.",
            },
            {
                "q": "app/coach/static/coach.js keeps a countdown in a closure and updates the DOM with setTimeout. How would you model that in Flutter, and what could go wrong?",
                "a": "A StatefulWidget with a Timer in initState, cancelled in dispose, and setState on each tick. The Flutter-specific bug is calling setState after dispose - the closure analogue is a timer that keeps running after the page is gone. Cancelling in dispose is the direct equivalent of clearing the interval.",
            },
            {
                "q": "app/api/static/sw.js caches only static assets. How does a Flutter mobile app differ from that web caching model?",
                "a": "A Flutter app ships its assets in the bundle, so 'static' is already local and versioned with the binary; the network cache is for API data, which the sw.js rule says never to cache blindly. On mobile you would cache personal API responses only in a scoped store with expiry and logout clearing - the same privacy rule, different mechanism.",
            },
            {
                "q": "The coach routes in app/coach/routes.py return full HTML pages for most actions. Why is that a different integration style from a JSON API, and what would a Flutter client need instead?",
                "a": "A full HTML response is consumed by a browser, not by a widget tree. A Flutter client needs JSON endpoints (some already exist, like the coach API stats route) or a thin adapter layer, plus explicit error statuses. Porting means moving rendering from Jinja into widgets and keeping the server as a data API - which is exactly where the four-state discipline from the frontend topic applies.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then give the Row a max width of 20 and explain the output - the "
            "fixed child is clipped first, and Expanded gets zero. Finally add a second Expanded child "
            "and verify the slot is split evenly."
        ),
        "common_errors": [
            "Treating a StatefulWidget like an Android Activity with a lifecycle you own.",
            "Putting mutable fields on the widget instead of in the State.",
            "Calling setState after dispose (an uncancelled timer or async callback).",
            "Missing keys in a reorderable or deletable list.",
            "Assuming a Column scrolls, then hitting a bottom overflow.",
            "Rebuilding a huge subtree because setState lives at the root.",
        ],
        "modifications": [
            "Add a second Expanded child and check the slot arithmetic.",
            "Add keys to two counter widgets and swap their order, showing state follows the key.",
            "Give the Row a max width smaller than the fixed child and explain the clipping.",
            "Move the counter into a StatelessWidget and show why it can no longer keep state.",
        ],
        "challenge": (
            "Model a two-screen flow - a list with editable rows and a detail page - showing where the "
            "State lives, which keys are needed, what is disposed on navigation, and which rebuilds "
            "each setState triggers."
        ),
        "interview": [
            {"q": "Stateless vs Stateful, and what is State really?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does const matter, and what does the framework do with it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Explain constraints down, sizes up with an example.", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
