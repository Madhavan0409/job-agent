"""Applied scenario questions for the Scenario Lab.

Two sources, never mixed silently:

* ``AUTHORED_ANCHORS`` - hand-written, deep, multi-constraint scenarios for
  each major track. ``source_kind = authored_scenario``.
* ``build_scenarios`` - five scenario archetypes per authored concept
  (incident, design, trade-off, stakeholder, verify) plus one capstone per
  pair of neighbouring concepts in a track. Every answer is assembled from
  that concept's own authored summary, explanation, key points,
  misconceptions and real-world notes. ``source_kind = generated_scenario``.

No company is claimed to have asked any of these. They are practice, not a
leaked question bank.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any

MAX_CAPSTONES_PER_TRACK = 10
ARCHETYPES = ("incident", "design", "tradeoff", "stakeholder", "verify")


def _sentence(value: str) -> str:
    value = (value or "").strip()
    if not value:
        return ""
    return value if value.endswith((".", "!", "?")) else value + "."


def _bullets(items: list[str]) -> str:
    return " ".join(f"- {item}" for item in items)


def _rubric(topic: dict[str, Any], related: dict[str, Any], minimum: int = 4) -> list[str]:
    """The topic's own points, topped up from the related concept."""
    items = list(dict.fromkeys([*topic["key_points"], *related["key_points"]]))
    return items[: max(minimum, min(len(items), 6))]


def _related(topic: dict[str, Any], by_slug: dict[str, dict[str, Any]], topics: list[dict[str, Any]]) -> dict[str, Any]:
    for slug in topic.get("prerequisites") or []:
        if slug in by_slug:
            return by_slug[slug]
    same_track = [t for t in topics if t["track"] == topic["track"] and t["slug"] != topic["slug"]]
    return same_track[0] if same_track else topic


def _base(slug: str, topic: dict[str, Any], kind: str, prompt: str, source_kind: str) -> dict[str, Any]:
    return {
        "slug": slug,
        "topic": topic["slug"],
        "prompt": prompt,
        "kind": "scenario_lab",
        "scenario_kind": kind,
        "difficulty": topic["level"],
        "source_kind": source_kind,
    }


def _fill(
    item: dict[str, Any],
    *,
    simple: str,
    interview: str,
    advanced: str,
    goal: str,
    must: list[str],
    wrong: list[str],
    followups: list[str],
    example: str = "",
) -> dict[str, Any]:
    item.update(
        simple_answer=simple,
        interview_answer=interview,
        advanced_answer=advanced,
        interviewer_goal=goal,
        keywords=[item["prompt"].split()[0], *must[:3]],
        must_mention=must,
        avoid=["A vague answer with no trade-off"],
        common_wrong=wrong,
        example=example,
        followups=followups,
    )
    return item


def _concept_scenario(
    topic: dict[str, Any], related: dict[str, Any], kind: str
) -> dict[str, Any]:
    title = topic["title"]
    summary = _sentence(topic["summary"])
    explanation = _sentence(topic["explanation"])
    points = topic["key_points"]
    mistakes = topic["misconceptions"]
    real = topic["real_world"]
    related_title = related["title"]
    related_explanation = _sentence(related["explanation"])

    item = _base(f"{topic['slug']}-sc-{kind}", topic, kind, "", "generated_scenario")

    if kind == "incident":
        item["prompt"] = (
            f"You shipped a feature that relies on {title}. Users report wrong or slow results. "
            "Walk through how you would diagnose it, what you would check first, and how you "
            "would confirm the fix."
        )
        return _fill(
            item,
            simple=f"Reproduce the report, then compare the behaviour with the expected contract: {summary}",
            interview=(
                f"Start from the contract: {explanation} Reproduce with a minimal case, then check: "
                f"{_bullets(points)} Common traps: {_sentence(' '.join(mistakes))}"
            ),
            advanced=(
                f"Start from the contract: {explanation} Reproduce minimally, add instrumentation, "
                f"and check each assumption: {_bullets(points)} The traps are "
                f"{_sentence(' '.join(mistakes))} I would confirm the fix with a regression test "
                "that failed before and passes after, plus a metric on the affected path."
            ),
            goal="Tests whether you debug from evidence instead of guessing.",
            must=_rubric(topic, related),
            wrong=mistakes,
            followups=[
                "Which measurement would tell you the fix actually worked?",
                "How would you stop the same class of bug returning?",
            ],
            example=real[0] if real else "",
        )

    if kind == "design":
        item["prompt"] = (
            f"Design a small feature that needs {title}. State the requirements you assume, the "
            "components you would build, and exactly where this concept fits."
        )
        return _fill(
            item,
            simple=summary,
            interview=(
                f"Assumptions: one user-facing endpoint, modest scale, clear failure behaviour. "
                f"{explanation} The concept sits in the part that {points[0].lower()}. "
                f"I would also plan for {_sentence(mistakes[0])}"
            ),
            advanced=(
                f"Requirements: functional behaviour, latency, and an honest failure mode. "
                f"{explanation} Components: an interface, the core using {title}, and storage or "
                f"an external boundary. Key decisions: {_bullets(points)} Trade-offs: "
                f"{_sentence(' '.join(mistakes))} I would test the boundary and the failure path "
                "before optimising."
            ),
            goal="Tests whether you can place a concept in a real design and state assumptions.",
            must=_rubric(topic, related),
            wrong=mistakes,
            followups=[
                "What would you cut if the deadline were one week?",
                "Which part would you measure first?",
            ],
            example=real[0] if real else "",
        )

    if kind == "tradeoff":
        item["prompt"] = (
            f"A teammate wants to use {title}; another prefers {related_title}. How do you decide, "
            "and what evidence would you collect?"
        )
        return _fill(
            item,
            simple=f"{summary} The alternative: {_sentence(related['summary'])}",
            interview=(
                f"{explanation} The alternative is {related_title}: {related_explanation} "
                f"I would decide on the requirements, then compare {_bullets(points)}"
            ),
            advanced=(
                f"{explanation} {related_explanation} Decide by the requirement that actually "
                f"binds: latency, correctness, cost or team familiarity. Evidence: a small benchmark, "
                f"one failure case for each option, and the maintenance cost. Watch for "
                f"{_sentence(mistakes[0])}"
            ),
            goal="Tests whether you compare options with evidence rather than preference.",
            must=_rubric(topic, related),
            wrong=mistakes,
            followups=["What result would change your mind?", "How would you document the decision?"],
        )

    if kind == "stakeholder":
        item["prompt"] = (
            f"A product manager asks why {title} matters and whether to invest in it. Explain it "
            "without jargon, then give a recommendation."
        )
        return _fill(
            item,
            simple=f"In plain terms: {summary}",
            interview=(
                f"In plain terms: {summary} Concretely it shows up in {_sentence(real[0]) if real else 'real projects'} "
                f"The risk to mention is {_sentence(mistakes[0])} My recommendation depends on "
                f"{points[0].lower()} and a small measurable pilot."
            ),
            advanced=(
                f"Plain explanation: {summary} Where it pays off: "
                f"{_sentence(' '.join(real[:2])) if real else 'production reliability'}. The cost "
                f"and risk: {_sentence(' '.join(mistakes))} Recommendation: run a bounded pilot, "
                f"measure {points[0].lower()}, and decide on evidence rather than fashion."
            ),
            goal="Tests whether you can translate technical value into a decision.",
            must=_rubric(topic, related),
            wrong=mistakes,
            followups=["What would the pilot measure?", "When would you recommend not doing it?"],
            example=real[0] if real else "",
        )

    item["prompt"] = (
        f"How would you test that {title} works and that its limits hold? List the cases, the "
        "metrics, and a failure you would deliberately inject."
    )
    return _fill(
        item,
        simple=f"Start with a happy path and a boundary case. Expected behaviour: {summary}",
        interview=(
            f"{explanation} Cases: happy path, empty or boundary input, and the traps "
            f"{_sentence(' '.join(mistakes))} Metrics: correctness on a labelled set plus latency and "
            f"cost. Inject a failure that breaks {_sentence(points[0])}"
        ),
        advanced=(
            f"{explanation} Test pyramid: unit cases for {_bullets(points[:3])}, an integration case "
            f"with the real dependency, and one adversarial input. Metrics: accuracy or invariant "
            f"violations, p95 latency, and cost per request. Deliberately inject "
            f"{_sentence(mistakes[0])} and assert the system fails safely rather than silently."
        ),
        goal="Tests whether you can define evidence for correctness and limits.",
        must=_rubric(topic, related),
        wrong=mistakes,
        followups=["Which test would you keep if you could keep only one?", "What is the blast radius of a failure?"],
    )


def _capstone(
    track: str, first: dict[str, Any], second: dict[str, Any], index: int
) -> dict[str, Any]:
    item = _base(f"cap-{track}-{index}", first, "capstone", "", "generated_scenario")
    item["prompt"] = (
        f"A system needs both {first['title']} and {second['title']}. Design how they interact, "
        "and say which failure mode you would test first."
    )
    must = list(dict.fromkeys([*first["key_points"][:2], *second["key_points"][:2]]))
    return _fill(
        item,
        simple=f"{_sentence(first['summary'])} {_sentence(second['summary'])}",
        interview=(
            f"{_sentence(first['explanation'])} {_sentence(second['explanation'])} They interact "
            f"where {first['key_points'][0].lower()} meets {second['key_points'][0].lower()}."
        ),
        advanced=(
            f"{_sentence(first['explanation'])} {_sentence(second['explanation'])} Design the "
            f"boundary explicitly: {_bullets(must)} I would test "
            f"{_sentence(first['misconceptions'][0])} first because it breaks the shared contract."
        ),
        goal="Tests whether you can combine two concepts in one design.",
        must=must,
        wrong=[*first["misconceptions"][:1], *second["misconceptions"][:1]],
        followups=["Which component owns the shared state?", "What happens when only one of them fails?"],
        example=(first["real_world"] or [""])[0],
    )


def build_anchors(topics: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Attach each hand-written anchor to the first concept of its track."""
    first_by_track: dict[str, dict[str, Any]] = {}
    for topic in topics:
        first_by_track.setdefault(topic["track"], topic)
    out: list[dict[str, Any]] = []
    for index, anchor in enumerate(AUTHORED_ANCHORS):
        track = anchor["track"]
        topic = first_by_track.get(track)
        if topic is None:
            continue
        item = {k: v for k, v in anchor.items() if k != "track"}
        item.update(
            slug=f"anchor-{track}-{index}",
            topic=topic["slug"],
            keywords=[track, *anchor["must_mention"][:3]],
            avoid=["A vague answer with no trade-off"],
            example=(topic["real_world"] or [""])[0],
        )
        out.append(item)
    return out


def build_scenarios(topics: list[dict[str, Any]]) -> list[dict[str, Any]]:
    from collections import Counter

    title_counts = Counter(topic["title"] for topic in topics)

    def display(topic: dict[str, Any]) -> dict[str, Any]:
        if title_counts[topic["title"]] <= 1:
            return topic
        shown = dict(topic)
        shown["title"] = f"{topic['title']} ({topic['track'].replace('_', ' ')})"
        return shown

    by_slug = {topic["slug"]: topic for topic in topics}
    out: list[dict[str, Any]] = []
    for topic in topics:
        related = display(_related(topic, by_slug, topics))
        for kind in ARCHETYPES:
            out.append(_concept_scenario(display(topic), related, kind))

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for topic in topics:
        grouped[topic["track"]].append(topic)
    for track, group in grouped.items():
        for index in range(min(len(group) - 1, MAX_CAPSTONES_PER_TRACK)):
            out.append(
                _capstone(track, display(group[index]), display(group[index + 1]), index)
            )
    return out


# ---------------------------------------------------------------------------
# Hand-written anchors: deep, multi-constraint scenarios per track.
# The topic is attached to the first concept of the track at build time.
# ---------------------------------------------------------------------------
def A(
    track: str,
    prompt: str,
    simple: str,
    interview: str,
    advanced: str,
    must: list[str],
    followups: list[str],
    wrong: list[str],
    goal: str = "",
) -> dict[str, Any]:
    return {
        "track": track,
        "prompt": prompt,
        "simple_answer": simple,
        "interview_answer": interview,
        "advanced_answer": advanced,
        "must_mention": must,
        "followups": followups,
        "common_wrong": wrong,
        "interviewer_goal": goal or "Tests applied judgement on a realistic, open-ended problem.",
        "kind": "scenario_lab",
        "scenario_kind": "anchor",
        "difficulty": "intermediate",
        "source_kind": "authored_scenario",
    }


AUTHORED_ANCHORS: list[dict[str, Any]] = [
    A(
        "ai_agents",
        "Your agent has access to a shell. What limits would you put around it, and how would "
        "you test that those limits hold?",
        "Restrict what it can touch, then try to break the restriction in tests.",
        "Limit by least privilege: a dedicated low-privilege user, a container with no host mounts, "
        "an allowlist of commands or structured tools, a working directory it cannot escape, "
        "timeouts, output and file-size caps, and no network unless the task needs it. Require "
        "human approval for destructive or irreversible commands. Test with adversarial cases: "
        "path traversal, shell metacharacters, symlinks out of the directory, fork bombs, huge "
        "output, network calls, and attempts to read credentials. Assert the command is refused "
        "and the refusal is logged.",
        "Layer the controls: OS sandbox (container, seccomp, read-only mounts), a command policy, "
        "and an approval gate for anything irreversible. Never rely on prompt instructions as the "
        "boundary. For testing, build a table of attacks and assert both the side effect did not "
        "happen and the agent received a safe error. Include a positive test so the sandbox is not "
        "so tight the task is impossible. Log every command with its exit code for audit.",
        ["least privilege", "no host mounts or credentials", "timeouts and output caps",
         "approval for irreversible actions", "adversarial tests"],
        ["How would you test a symlink escape?", "What would you log, and what would you never log?"],
        ["Relying on the system prompt to forbid rm -rf.",
         "Testing only the happy path and calling the sandbox proven."],
        "Tests sandbox design and evidence-based security testing.",
    ),
    A(
        "generative_ai",
        "Explain the difference between giving a model more context and giving it a tool it can "
        "call. When would you choose each? Give a concrete example.",
        "Context is information the model can read; a tool is an action it can request.",
        "More context puts documents, history or instructions into the prompt: the model can "
        "reason over them but cannot fetch anything new or act. A tool is an external function the "
        "runtime executes, so the model can query fresh data, compute exactly, or cause a side "
        "effect. Choose context when the information is small, static and already available. "
        "Choose a tool when data is large, fresh, private, or when you need an exact computation "
        "or an action. Example: answering from a 5-page policy PDF is context; checking today's "
        "order status is a tool, because the database is authoritative and changes.",
        "Context is bounded and paid per call; tools move work outside the model and return only "
        "the result. Use context for stable instructions and few-shot examples, retrieval for "
        "large corpora, and tools for freshness, exactness or effects. Hybrid is common: retrieve "
        "the relevant rows, then let the model call a calculator for arithmetic. Watch for tool "
        "results being injected into context as untrusted data, and for context stuffing that "
        "dilutes instructions.",
        ["context is passive information", "tools are executed by the runtime",
         "choose tools for fresh or exact data", "choose context for small static input"],
        ["When would a tool make the answer worse?", "How do you keep tool output from being trusted as instructions?"],
        ["Saying tools are just longer context.", "Choosing a tool for static reference text."],
    ),
    A(
        "deep_learning",
        "Your model has excellent training accuracy and poor validation accuracy. What do you "
        "investigate, and what would you change first?",
        "It is overfitting or leaking; check the split first, then regularise.",
        "First verify the split and preprocessing: leakage or duplicate rows between train and "
        "validation can make validation look wrong in either direction. If the split is honest, "
        "the gap says high variance: add data or augmentation, regularise (weight decay, dropout, "
        "early stopping), reduce capacity, or simplify features. Inspect per-class and per-slice "
        "errors, not just the average. Re-check with cross-validation before concluding.",
        "Diagnose with learning curves: if validation error rises while training falls, it is "
        "overfitting. Check label noise, train/serve skew and temporal leakage before tuning "
        "capacity. Then try the cheapest fix first: more data or augmentation, then "
        "regularisation, then a smaller model. Track the metric that matters in production, "
        "and hold out a final test set you never touch during iteration.",
        ["check leakage and duplicates", "learning curves", "data or augmentation first",
         "regularisation and early stopping", "per-slice errors"],
        ["How would you detect train/serve skew?", "What if both errors are high?"],
        ["Tuning hyperparameters before checking the split.",
         "Assuming the validation set is always correct."],
    ),
    A(
        "nlp",
        "You need to build search over 2 million support tickets. Sketch the pipeline and say "
        "where you would use lexical search, embeddings or both.",
        "Parse and index the tickets, retrieve a candidate set, then rank and evaluate.",
        "Ingest and clean the tickets, keep metadata (product, date, tenant), and index both BM25 "
        "and embeddings. At query time run both retrievers in parallel, fuse with reciprocal rank "
        "fusion, rerank the top 50 with a cross-encoder if latency allows, and return results with "
        "snippets and filters. Evaluate with a labelled query set using recall@k and nDCG, and "
        "monitor zero-result and click-through rates. Lexical handles ids and exact phrases; "
        "embeddings handle paraphrase; hybrid beats either alone.",
        "Add incremental indexing for new tickets, per-tenant filtering, and a feedback loop from "
        "clicks. Chunk long tickets and keep a link to the parent. Cache frequent queries. For "
        "evaluation, build a small human-labelled set from real queries and report per-query-type "
        "results (error message, product name, vague description). Watch embedding model drift and "
        "re-embed on change. Latency budget: retrieval 50 ms, rerank 100 ms, snippet 20 ms.",
        ["hybrid retrieval", "metadata filters", "rerank candidates", "recall@k and nDCG",
         "incremental indexing"],
        ["Why can embeddings miss an error code?", "How would you handle multilingual tickets?"],
        ["Using only embeddings for exact error codes.", "Reporting accuracy without a labelled query set."],
    ),
    A(
        "data_engineering",
        "A nightly pipeline is sometimes an hour late and occasionally produces duplicate rows. "
        "How do you debug and fix it?",
        "Find the late stage, then make writes idempotent.",
        "Check the run history for the slow task and the duplicate partition. Latency causes: "
        "data skew, a growing backfill, a blocking dependency, or retries after failure. "
        "Duplicates usually come from retries without idempotency or a non-unique key. Fix with "
        "MERGE/upsert on a stable key, partition overwrite, watermarks, and alerting on row-count "
        "anomalies. Re-run the same window twice to prove it is idempotent.",
        "Instrument each task with duration and row counts; identify the stage with the outlier. "
        "Check skew in the join key and the size of the largest partition. For duplicates, "
        "compare the expected grain with the actual unique key and dedupe with a deterministic "
        "ordering. Then fix the root cause: idempotent writes, a watermark, bounded concurrency, "
        "and a test that runs the job twice on a fixture and asserts one copy.",
        ["stage timing and row counts", "skew and backfill latency", "retries without idempotency",
         "stable unique key", "re-run to prove idempotency"],
        ["What alert would catch this before the user does?", "How would you backfill safely?"],
        ["Adding a DISTINCT and calling it fixed.", "Assuming a retry is always safe."],
    ),
    A(
        "system_design",
        "Design a notification service that must deliver email and push, never lose a message, "
        "and tolerate a provider outage.",
        "Accept into a durable queue, process with retries, and deduplicate by message id.",
        "API accepts a message with an idempotency key and writes it to a durable store before "
        "acknowledging. Workers consume per channel, call the provider with a timeout, and retry "
        "with exponential backoff and jitter. Permanent failures go to a dead-letter queue with "
        "context. Provider outage: circuit breaker, fallback provider, and a backlog that drains "
        "when it recovers. Deduplicate on the message id, and track delivery status per attempt.",
        "Separate the ingest API from delivery workers. Store state: pending, sent, delivered, "
        "failed. At-least-once delivery plus idempotency at the provider or a dedupe table avoids "
        "duplicates. Rate-limit per provider. Expose lag and failure-rate metrics. Test with a "
        "provider stub that fails, times out, and returns duplicates; assert one user-visible "
        "notification and a bounded backlog.",
        ["durable write before ack", "idempotency key", "retry with backoff and jitter",
         "dead-letter queue", "circuit breaker and fallback"],
        ["What is the ordering guarantee?", "How do you handle a provider that is slow but not down?"],
        ["Acknowledging before persisting.", "Retrying forever without a dead-letter queue."],
    ),
    A(
        "cloud_devops",
        "Your Kubernetes service works locally but crash-loops in the cluster. What do you check?",
        "Read the pod events and logs, then compare configuration and resources.",
        "`kubectl describe pod` first: image pull errors, failed probes, OOMKilled, missing "
        "config or secrets, permission errors. Then logs from the previous container. Compare "
        "environment variables, CPU/memory limits, and the command with the local setup. "
        "A startup probe that is too aggressive is a common false alarm. Fix, then verify with "
        "the rollout status and a real request.",
        "Work from the outer layers inward: scheduling (resources, affinity), image (tag exists, "
        "pull secret), config (ConfigMap/Secret mounted, env), process (command, working dir, "
        "dependencies), and probes (liveness too early). Use ephemeral debug containers if the "
        "image lacks a shell. Confirm with metrics and a canary, and add a readiness check that "
        "reflects real dependency health.",
        ["events before logs", "OOMKilled and limits", "probe timing", "config and secrets",
         "compare with the local environment"],
        ["How would you distinguish a liveness from a readiness problem?", "What would you change to prevent it next time?"],
        ["Blaming the cluster before reading events.", "Raising memory limits without finding the leak."],
    ),
    A(
        "security",
        "A user reports they can see another tenant's invoice by changing the id in the URL. "
        "What do you do immediately, and how do you prevent it?",
        "Treat it as a live data breach: reproduce safely, fix the authorization check, then audit.",
        "Reproduce with two test accounts and the minimum data needed. Fix the missing object-level "
        "authorization check: every read and write must scope by the authenticated tenant or owner. "
        "Audit access logs for other tenants' data, notify according to policy, and add negative tests "
        "that assert cross-tenant access is denied. Check for the same pattern in every endpoint.",
        "Immediate: confirm scope, stop the exposure, preserve logs. Root cause: an id lookup without "
        "an ownership predicate (IDOR), or a policy applied only in the UI. Fix centrally with a "
        "policy layer that denies by default, and add regression tests with two tenants for every "
        "resource. Longer term: threat modelling, code review checklist, and monitoring for unusual "
        "cross-tenant access patterns.",
        ["object-level authorization", "deny by default", "audit the logs", "two-tenant regression tests"],
        ["How do you avoid breaking legitimate admin access?", "What would you tell the affected users?"],
        ["Adding a check only to the page that was reported.",
         "Hiding the id in the UI and calling it fixed."],
    ),
    A(
        "python",
        "A service processes a 5 GB CSV and runs out of memory. How would you fix it without "
        "breaking correctness?",
        "Stream the file in chunks instead of loading it all.",
        "Iterate rows in chunks with the csv module or pandas chunksize, transform and write incrementally. Keep only aggregates, not the whole frame. Verify the total row count and a checksum against the original, and test on a small fixture with the same code path.",
        "Choose chunk size by memory and throughput, use categorical dtypes for repeated strings if pandas, and write to a temporary output then rename atomically. If a global operation is unavoidable (a sort or a join), spill to disk with a database or external sort rather than pretending it is in memory. Profile peak RSS before and after.",
        ["stream in chunks", "keep aggregates only", "verify counts and checksums",
         "atomic output", "measure peak memory"],
        ["What if the operation needs a global sort?", "How would you prove the output is identical?"],
        ["Increasing the machine's RAM.", "Dropping rows that fail parsing without reporting them."],
    ),
    A(
        "sql",
        "A dashboard query got 40x slower after the table grew. Explain how you would find and fix it.",
        "Read the plan, check indexes and predicates, then reduce the data scanned.",
        "Run EXPLAIN ANALYZE, compare estimated with actual rows, and look for full scans, bad join order or a sort spilling to disk. Check the WHERE and JOIN columns for usable indexes and whether a function or leading wildcard prevents their use. Fix with the right composite index, a rewrite (exists instead of count), or a pre-aggregated table. Verify the plan changed and the result is identical.",
        "Measure before and after with realistic parameters. Look at selectivity, not just whether an index exists. A composite index must match the leading predicate. Avoid SELECT * and late filtering. If the dashboard is the consumer, consider a materialised view refreshed on a schedule with a documented staleness bound. Keep the old query as a test oracle.",
        ["EXPLAIN ANALYZE", "estimates vs actuals", "sargable predicates",
         "composite index order", "verify identical results"],
        ["When would you denormalise deliberately?", "How would you detect a regression later?"],
        ["Adding an index on every column.", "Trusting the estimate without the actual row counts."],
    ),
]
