"""Smoke-check every coach page against a running server."""
import json
import sys
import time
import urllib.error
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8091"
PAGES = [
    "/coach",
    "/coach/learn",
    "/coach/revision",
    "/coach/weakness",
    "/coach/mistakes",
    "/coach/practice",
    "/coach/interview",
    "/coach/company",
    "/coach/plan",
    "/coach/progress",
    "/coach/quick",
    "/coach/mock-test",
]


def get(path: str) -> tuple[int, bytes]:
    req = urllib.request.Request(BASE + path)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def wait_ready(deadline: float = 60.0) -> None:
    start = time.time()
    while time.time() - start < deadline:
        try:
            status, _ = get("/coach/api/health")
            if status == 200:
                return
        except Exception:
            pass
        time.sleep(1)
    raise SystemExit("server did not become ready")


wait_ready()
failures = []
for page in PAGES:
    status, body = get(page)
    ok = status == 200 and b"<html" in body.lower()
    print(f"{status}  {page}  ({len(body)} bytes)")
    if not ok:
        failures.append(page)

health = json.loads(get("/coach/api/health")[1])
print("health:", json.dumps(health))
topics = json.loads(get("/coach/api/topics")[1])
print("topics:", len(topics), "first:", topics[0]["slug"] if topics else None)
if topics:
    status, body = get(f"/coach/learn/{topics[0]['slug']}")
    print(f"{status}  /coach/learn/{topics[0]['slug']}")

if failures:
    print("FAILED:", failures)
    raise SystemExit(1)
print("all pages rendered")
