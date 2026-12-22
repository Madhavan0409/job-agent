"""Deep interview blueprints, batch T.

Six hand-written topics from the AI-agents and generative-AI tracks: tool
schemas, agent observability, human-in-the-loop approval, agents as state
machines, agent failure modes and reranking. ``deep_topics`` imports this
module and merges ``DEEP_BLUEPRINTS`` into its registry, so this file imports
nothing from the app and can be verified on its own.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ag-function-schema": {
        "depth": "full",
        "intro": (
            "In one sentence: a tool schema is the contract between a model that proposes "
            "arguments and code that executes them, so every field the model can guess must be "
            "typed, constrained and validated before it reaches a function. This topic covers "
            "what a good schema contains, why overlapping tools cause wrong selection, working "
            "validation code, a real bad-argument bug and the follow-ups."
        ),
        "what": (
            "A function schema describes one callable tool: a name, a description of when to use "
            "it, and a small object of parameters. Each parameter has a type, a description and "
            "optionally required/optional, an enum, a default and bounds. The model reads the "
            "schema to decide which tool to call and how to fill the arguments; the runtime reads "
            "the same schema to validate the call before executing it. The schema is therefore a "
            "shared contract, not documentation."
        ),
        "why": (
            "Model output is untrusted input. A model can omit a required field, send an integer "
            "as a string, invent an argument name it saw in another tool, or pick a tool whose "
            "description overlaps with a better one. Without a schema and a validator those "
            "failures become TypeError or silent wrong behaviour inside the tool. A precise "
            "schema also improves selection: enums remove ambiguous prose, units remove scale "
            "mistakes, and one tool per intent keeps descriptions from competing."
        ),
        "where": [
            "Tool calling in an agent loop",
            "Structured extraction from documents",
            "Request bodies for an internal API",
            "Form answers that must be truthful and complete",
            "Configuration files parsed at startup",
        ],
        "how": [
            "Name the tool after one intent (search_jobs, not do_search).",
            "Write the description as when to use it and when not to; the model reads it for selection.",
            "Keep the parameter object small and flat: nesting multiplies the ways to be wrong.",
            "Type every field; use enums for closed sets and put units in the description (days, INR, ms).",
            "Mark as required only what the tool cannot run without; give safe defaults for the rest.",
            "Validate before dispatch: required fields, types, enums, bounds and unknown keys.",
            "Return structured errors as observations so the model can repair the call instead of crashing the loop.",
            "Truncate tool results: a huge observation spends context and hides the next instruction.",
            "Version the schema when it changes, and log the call, arguments and validation result.",
        ],
        "tradeoffs": [
            "Strict vs permissive: strict types catch mistakes early but reject values the model could have meant; coercion is convenient but hides bugs.",
            "Enum vs free string: an enum guides the model and makes branching exhaustive, but it needs a schema change for every new value.",
            "Many precise tools vs one flexible tool: precise tools select better and validate tighter; one tool with a mode argument keeps the schema small but moves branching into code.",
            "Defaults vs required: defaults reduce round trips but make a decision on the model's behalf; required fields force an explicit choice at the cost of more errors and retries.",
            "Verbose errors vs short ones: a full error list helps repair, but every token in the observation competes with the task context.",
            "Short observations vs complete ones: truncation protects the context window but can remove the fact the model needed, so truncation must be marked.",
        ],
        "architecture": [
            "model: reads tool descriptions + conversation -> proposes {name, arguments}",
            "boundary: validate arguments against the schema -> errors or a typed call",
            "dispatcher: name -> function, execute with least privilege",
            "tool: returns a result or raises a typed error",
            "formatter: structured, truncated observation -> appended to the conversation",
            "loop: model sees the observation and either answers or calls again",
        ],
        "worked_example": (
            "A call {\"query\": \"ml engineer\"} validates and becomes {\"query\": \"ml engineer\", "
            "\"location\": \"remote\", \"limit\": 5, \"mode\": \"keyword\"}: defaults fill only the "
            "fields the schema declares. The same call with limit \"5\" is rejected - the schema says "
            "integer and a string is not silently coerced. A call with mode \"fuzzy\" and top_k 3 "
            "returns both errors at once: mode must be one of ['keyword', 'semantic'] and top_k is an "
            "unknown argument. Finally, limit true is rejected even though isinstance(True, int) is "
            "True in Python; without that explicit check the tool would slice jobs[:True] and return "
            "one row while looking successful."
        ),
        "skeleton": """SCHEMA = {
    "name": "search_jobs",
    "parameters": {
        "query": {"type": "string", "required": True},
        "limit": {"type": "integer", "default": 5, "minimum": 1, "maximum": 20},
    },
}

def validate(arguments):
    # TODO: check required, types, enums, bounds, unknown keys
    # TODO: apply defaults only after validation succeeds
    ...

print(validate({"query": "ml engineer"}))
print(validate({"query": "ml engineer", "limit": "5"}))
""",
        "implementation": """SCHEMA = {
    "name": "search_jobs",
    "parameters": {
        "query": {"type": "string", "required": True},
        "location": {"type": "string", "required": False, "default": "remote"},
        "limit": {"type": "integer", "required": False, "default": 5, "minimum": 1, "maximum": 20},
        "mode": {"type": "string", "enum": ["keyword", "semantic"], "required": False, "default": "keyword"},
    },
}

TYPES = {"string": str, "integer": int, "boolean": bool}


def validate(arguments):
    errors = []
    params = SCHEMA["parameters"]
    for name in arguments:
        if name not in params:
            errors.append(f"unknown argument: {name}")
    for name, spec in params.items():
        if name not in arguments:
            if spec.get("required"):
                errors.append(f"{name} is required")
            continue
        value = arguments[name]
        expected = TYPES[spec["type"]]
        # bool is a subclass of int, so isinstance(True, int) is True.
        if not isinstance(value, expected) or (expected is int and isinstance(value, bool)):
            errors.append(f"{name} must be {spec['type']}")
            continue
        if "enum" in spec and value not in spec["enum"]:
            errors.append(f"{name} must be one of {spec['enum']}")
        if expected is int and not spec.get("minimum", value) <= value <= spec.get("maximum", value):
            errors.append(f"{name} must be between {spec['minimum']} and {spec['maximum']}")
    if errors:
        return {"ok": False, "errors": errors}
    filled = {
        name: arguments.get(name, spec.get("default"))
        for name, spec in params.items()
        if name in arguments or "default" in spec
    }
    return {"ok": True, "arguments": filled}


print(validate({"query": "ml engineer"}))
print(validate({"query": "ml engineer", "limit": "5"}))
print(validate({"query": "ml engineer", "mode": "fuzzy", "top_k": 3}))
print(validate({"limit": 2}))
print(validate({"query": "ml engineer", "limit": True}))""",
        "line_notes": [
            "The schema is data, not prose: the same object can drive the model prompt and the runtime check.",
            "Unknown keys are rejected first, because they usually mean the model confused two tools.",
            "Required is checked before types: 'missing' and 'wrong type' are different repairs.",
            "The bool exclusion exists because bool subclasses int in Python; without it True passes as 1.",
            "Every error is collected instead of raising on the first one, so the model can fix several fields at once.",
            "Defaults are applied only after validation succeeds: a default must never mask an invalid argument.",
            "The result keeps schema order, so logs and tests are stable.",
        ],
        "expected_output": """{'ok': True, 'arguments': {'query': 'ml engineer', 'location': 'remote', 'limit': 5, 'mode': 'keyword'}}
{'ok': False, 'errors': ['limit must be integer']}
{'ok': False, 'errors': ['unknown argument: top_k', "mode must be one of ['keyword', 'semantic']"]}
{'ok': False, 'errors': ['query is required']}
{'ok': False, 'errors': ['limit must be integer']}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A call to search_jobs arrives as {'query': 'python', 'limit': '5'} and the tool does "
            "jobs[:limit], which raises TypeError: slice indices must be integers. The tempting fix is "
            "to cast limit inside the tool, but that hides the real bug: arguments from the model were "
            "trusted because they looked plausible. Diagnose by logging the raw arguments and the "
            "validation result at the boundary, then reproduce with the same call. Fix it at the "
            "boundary: validate and return {'ok': False, 'errors': ['limit must be integer']} as an "
            "observation, so the model can retry with 5. A second version of the same bug is limit=true: "
            "it passes a naive isinstance check and silently becomes 1. Add the bool exclusion and a "
            "regression test for both calls. Coerce only if the schema explicitly allows coercion, and "
            "then do it in one place and log it."
        ),
        "followups": [
            {
                "q": "Why an enum instead of a free string for mode?",
                "a": "A free string invites 'fuzzy', 'semantic-search' or 'Semantic'. An enum makes the contract explicit, lets the validator reject early and makes the tool's branching exhaustive. Use a free string only when the value is genuinely open-ended, such as a query or a path.",
            },
            {
                "q": "Why reject unknown arguments instead of ignoring them?",
                "a": "Ignoring hides a model misunderstanding: it may have meant another tool or a renamed field. Returning 'unknown argument: top_k' as an observation lets the model correct itself; silently dropping it produces a wrong result that looks successful. Rejection is also a safety boundary - an argument like force=True must not slip through.",
            },
            {
                "q": "Why does isinstance(True, int) matter for validation?",
                "a": "In Python bool subclasses int, so a model sending true for limit passes a naive integer check and later produces jobs[:True]. Explicitly excluding bool keeps the schema honest. Numeric strings deserve the same care: reject them by default, or coerce deliberately and record it.",
            },
            {
                "q": "Required or default: how do you decide?",
                "a": "Required only when no safe value exists. A default is a decision the schema makes on the model's behalf, so it must be the safe one: limit=5 and mode='keyword' are fine; a default location could silently search the wrong place. If the model must think about it, make it required.",
            },
            {
                "q": "How do overlapping tools actually cause wrong selection?",
                "a": "The model chooses by matching the request against names and descriptions. If search_jobs and find_jobs both say 'find jobs', the choice is arbitrary. Fix the descriptions to say when each is used, merge them, or split by intent - one tool per clear intent. Adding more vague tools makes selection worse, not better.",
            },
        ],
        "spoken_answer": (
            "A tool schema is the contract between the model and my code. I give each tool one clear "
            "intent, a description that says when to use it and when not to, and a small flat object of "
            "typed parameters with enums, units and safe defaults. The model proposes a call, but I never "
            "execute it directly: a validator checks required fields, types, enums, bounds and unknown "
            "keys first. Two details matter in Python - bool passes as int, so I exclude it explicitly, "
            "and I never coerce silently. A failed validation becomes a structured observation, so the "
            "model can repair the call instead of crashing the loop. Tool output is truncated and marked. "
            "The common real bug is trusting the model's arguments and getting a TypeError deep inside "
            "the tool; the fix belongs at the boundary, with a regression test for the exact call."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_apps.py has an ag-function-schema lab with TYPES = {'string': str, 'integer': int}. Why is that mapping already incomplete?",
                "a": "Because JSON also has booleans and nulls, and bool is a subclass of int in Python. The lab checks required fields and types but not enums, bounds or unknown keys, so it is a teaching sketch, not a safe boundary. The deep version in this topic adds those checks.",
            },
            {
                "q": "app/domain/llm.py's enrich_job prompt spells out a JSON schema, but extract_json only checks that the response is a dict. What validation is missing, and what does the code do instead?",
                "a": "There is no per-field check: required_skills could be a string and min_years could be 'three'. The code compensates afterwards - it coerces skills to a list of strings, caps it at 25, converts min_years with a try/except and truncates role_family and summary. That is defensive normalisation, not validation: errors are silently reshaped rather than reported.",
            },
            {
                "q": "app/domain/requirements.py gives Field a status of disclosed, not_disclosed or ambiguous plus evidence. How is that a schema-design lesson?",
                "a": "It distinguishes absence from uncertainty instead of collapsing both into None: 'not disclosed' is not the same as 'ambiguous', and evidence records where a value came from. A tool schema that uses null for both missing and unknown loses exactly that distinction, and the caller cannot tell whether to ask or to guess.",
            },
            {
                "q": "app/materials/answers.py gives each Answer a status of ready, unknown or needs_approval and keeps ALWAYS_ASK separate. Why is that stronger than one optional string field?",
                "a": "The status is the contract: ready may be submitted, unknown must be asked, needs_approval must be decided by a human. A single optional string would let empty or guessed values flow into a form. ALWAYS_ASK names the fields the agent must never fill alone, such as salary expectation or a criminal-record declaration.",
            },
            {
                "q": "app/db/models.py stores JobMatchScore.requirements and ApplicationLog.meta as JSON columns with default dict. What does that choice move to the application layer?",
                "a": "The database no longer enforces shape; the writer must. JSON columns are convenient for evolving payloads, but they are unvalidated at the boundary - exactly where a schema plus validator belongs. Without one, a typo in a key is discovered much later by a reader, not at write time.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a 'posted_within_days' integer parameter with minimum 1 "
            "and maximum 30, and predict which of the five calls change before running. Finally change "
            "the mode enum to include 'hybrid' and explain why the error message for the fuzzy call "
            "changes while the unknown top_k error does not."
        ),
        "common_errors": [
            "Trusting model arguments and letting the tool raise TypeError.",
            "Using one vague tool for several intents, then blaming the model for choosing wrong.",
            "Forgetting that bool is an int in Python.",
            "Silently coercing strings to numbers instead of returning a repair message.",
            "Applying defaults before validating, so an invalid call looks valid.",
            "Returning an unbounded tool result that floods the context.",
        ],
        "modifications": [
            "Add a nested 'filters' object and a validator for it; compare how much harder the schema becomes.",
            "Return errors as one string instead of a list and see what the model loses.",
            "Add an enum to location and re-run the default call.",
            "Add a max_length to query and test a 200-character value.",
        ],
        "challenge": (
            "Write a validator that reports every error at once for two schemas that share a field "
            "name, then split one vague tool into two precise ones and explain how the selection "
            "problem changes."
        ),
        "interview": [
            {"q": "How do you design a tool schema for an LLM agent?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What do you validate before executing a model-proposed call?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is bool a problem when validating an integer argument?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do overlapping tools hurt agent accuracy?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How do you version and evolve a tool schema in production?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-observability": {
        "depth": "full",
        "intro": (
            "In one sentence: a trace is the tree of everything an agent did for one request - "
            "model calls, tool calls, retrievals - with inputs, outputs, latency, tokens, cost and "
            "errors attached to each step, so a wrong answer or a runaway loop can be explained "
            "instead of guessed at. This topic covers the trace model, what to record, redaction, "
            "working code, a real debugging case and the follow-ups."
        ),
        "what": (
            "Observability for agents is structured telemetry, not print statements. A trace "
            "groups spans by request; a span is one unit of work (a model call, a tool call, a "
            "retrieval, a prompt build) with a parent, a start and duration, and attributes such as "
            "model, prompt version, input and output tokens, cost, status and error. Logs are "
            "flat lines; a trace keeps the causal shape, which is what lets you ask 'which step "
            "made the answer wrong' rather than 'what was printed'."
        ),
        "why": (
            "An agent is a loop of non-deterministic steps, so reproduction is expensive and "
            "guessing is unreliable. Without a trace you cannot tell whether a bad answer came "
            "from retrieval returning the wrong chunk, a prompt that dropped the evidence, a tool "
            "that returned an error the model ignored, or the model itself. Token counts and cost "
            "per span expose runaway loops and context growth before the bill does. Redaction and "
            "retention are part of the design because traces contain prompts, user text and tool "
            "output - the most sensitive data the system handles."
        ),
        "where": [
            "Debugging one wrong answer end to end",
            "Finding which step a latency regression came from",
            "Comparing prompt versions on the same request set",
            "Detecting loops and repeated tool calls",
            "Attributing cost per feature or per user",
            "Collecting feedback that links a thumbs-down to a trace",
        ],
        "how": [
            "Create one root span per request with a request id and the user or session id (redacted).",
            "Wrap every model call, tool call and retrieval in a child span; never log only the final answer.",
            "Record inputs and outputs in structured form, plus model, prompt version and tool name.",
            "Record input and output tokens, compute cost from a price table, and sum them up the tree.",
            "Record status and error message on failure spans; do not swallow the exception into a string.",
            "Redact secrets, emails, phone numbers and keys before the span is written, not when it is read.",
            "Keep timings as measured values; make tests inject them so the demo is deterministic.",
            "Persist traces somewhere queryable, with retention and access control.",
            "Link user feedback to the trace id; a thumbs-down without the trace is not actionable.",
            "Sample high-volume successful runs, but keep every error and every expensive run.",
        ],
        "tradeoffs": [
            "Full prompts vs hashes: full prompts debug well but are costly and sensitive; hashes plus a pointer to encrypted storage protect privacy at the cost of a second lookup.",
            "Always-on vs sampling: always-on catches everything but costs storage and can slow the request; sampling is cheap but can miss the rare failure - so keep all errors.",
            "Sync vs async export: synchronous is simple and complete but adds latency; a background queue is fast but can drop spans on crash.",
            "One span per step vs one log line: spans give structure and aggregation but need a schema; lines are trivial but unqueryable at scale.",
            "Detailed attributes vs schema discipline: more fields help one investigation and rot into inconsistent keys; a small agreed schema stays usable.",
            "Long retention vs privacy: keeping traces for months helps regressions but keeps personal data around; short retention plus aggregates is safer.",
        ],
        "architecture": [
            "agent loop -> span context (trace id, parent id)",
            "model call -> span(kind=model, model, prompt_version, tokens, ms, status)",
            "tool call -> span(kind=tool, name, arguments, result, ms, status)",
            "retrieval -> span(kind=retrieval, query, chunk ids, scores, ms)",
            "redaction + pricing -> span attributes",
            "exporter -> trace store (queryable, retained, access-controlled)",
            "analysis -> latency percentiles, cost by kind, error rate, prompt-version comparison",
            "feedback -> trace id -> labelled failure set",
        ],
        "worked_example": (
            "The demo trace has a root answer span of 420 ms with four children: retrieve 15 ms, "
            "generate 360 ms, lookup_leave 20 ms and a failed second attempt 25 ms - the children "
            "sum exactly to the root, and the model spans are 385 ms, over 90% of the request. The "
            "generate span reports 900 input and 120 output tokens, so at $0.15 and $0.60 per "
            "million the request costs $0.000207. The error list contains second_attempt, so a "
            "retry happened even though the final answer looked fine. If the answer were wrong, "
            "the trace order of investigation is: what did retrieval return, what did the tool "
            "return, which prompt version and model saw it, and did any span error."
        ),
        "skeleton": """class Tracer:
    def __init__(self):
        self.spans = []

    def span(self, name, kind="step", parent=None, ms=0, input_tokens=0, output_tokens=0):
        # TODO: append a span with id, parent, attributes and return its id
        ...

    def total_ms(self):
        # TODO: sum root spans only
        ...

    def cost(self):
        # TODO: tokens x price per million
        ...


trace = Tracer()
run = trace.span("answer", kind="run", ms=420)
trace.span("retrieve", kind="retrieval", parent=run, ms=15)
trace.span("generate", kind="model", parent=run, ms=360, input_tokens=900, output_tokens=120)
print(trace.total_ms(), trace.cost())
""",
        "implementation": """import re

PRICES = {"input": 0.15, "output": 0.60}  # dollars per million tokens
SECRET = re.compile(r"(sk-[A-Za-z0-9]{3})[A-Za-z0-9]+")
EMAIL = re.compile(r"[\\w.+-]+@[\\w-]+\\.[\\w.]+")


def redact(text):
    text = SECRET.sub(r"\\1***", text)
    return EMAIL.sub("[email]", text)


class Tracer:
    def __init__(self):
        self.spans = []

    def span(self, name, kind="step", parent=None, ms=0, input_tokens=0, output_tokens=0, **attrs):
        span = {
            "id": len(self.spans) + 1,
            "parent": parent,
            "name": name,
            "kind": kind,
            "ms": ms,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            **attrs,
        }
        self.spans.append(span)
        return span["id"]

    def total_ms(self):
        return sum(s["ms"] for s in self.spans if s["parent"] is None)

    def by_kind(self):
        totals = {}
        for span in self.spans:
            totals[span["kind"]] = totals.get(span["kind"], 0) + span["ms"]
        return totals

    def tokens(self):
        return sum(s["input_tokens"] + s["output_tokens"] for s in self.spans)

    def cost(self):
        spent = sum(
            s["input_tokens"] * PRICES["input"] + s["output_tokens"] * PRICES["output"]
            for s in self.spans
        )
        return spent / 1_000_000

    def errors(self):
        return [s["name"] for s in self.spans if s.get("error")]

    def render(self):
        lines = []
        for span in self.spans:
            depth, parent = 0, span["parent"]
            while parent is not None:
                depth += 1
                parent = next(s["parent"] for s in self.spans if s["id"] == parent)
            suffix = f" error={span['error']}" if span.get("error") else ""
            lines.append(f"{'  ' * depth}{span['id']} {span['kind']}:{span['name']} ({span['ms']} ms){suffix}")
        return "\\n".join(lines)


trace = Tracer()
run = trace.span("answer", kind="run", ms=420)
trace.span("retrieve", kind="retrieval", parent=run, ms=15)
trace.span("generate", kind="model", parent=run, ms=360, input_tokens=900, output_tokens=120, model="llama3")
trace.span("lookup_leave", kind="tool", parent=run, ms=20)
trace.span("second_attempt", kind="model", parent=run, ms=25, error="timeout")

print(redact("contact ada@example.com with sk-abc123456"))
print(trace.render())
print(f"total: {trace.total_ms()} ms")
print("by kind:", trace.by_kind())
print(f"tokens: {trace.tokens()} | cost: ${trace.cost():.6f}")
print("errors:", trace.errors())""",
        "line_notes": [
            "The parent id is what makes this a trace: each span knows where it belongs, so the tree can be rebuilt and rolled up.",
            "The root span is the request; total_ms sums roots only, so children are never double-counted.",
            "Token counts live on the span that spent them; cost is derived, so a price change does not need a schema change.",
            "Errors are recorded as attributes instead of being printed and lost, which is why errors() can list them later.",
            "redact runs before the value would be written: a secret that reaches storage is already leaked.",
            "The render walk climbs parents to compute indentation; a stored depth or an explicit tree would avoid that repeated lookup.",
            "Millisecond values are injected in the demo because real clocks would make the expected output flaky - in production they are measured.",
        ],
        "expected_output": """contact [email] with sk-abc***
1 run:answer (420 ms)
  2 retrieval:retrieve (15 ms)
  3 model:generate (360 ms)
  4 tool:lookup_leave (20 ms)
  5 model:second_attempt (25 ms) error=timeout
total: 420 ms
by kind: {'run': 420, 'retrieval': 15, 'model': 385, 'tool': 20}
tokens: 1020 | cost: $0.000207
errors: ['second_attempt']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports that the assistant answered a leave question with the laptop policy. The "
            "only evidence is print('answer', answer), so there is nothing to inspect. Reproduce the "
            "same question with spans around retrieval, prompt build, model call and tool call, and "
            "record chunk ids, prompt version, model, tokens and errors. The trace shows retrieval "
            "returned leave.md#1 with a high score, but the prompt span reports top_k=1 and contains "
            "laptop.md#0 - the ranking, not the model, supplied the wrong chunk. Fix the retrieval "
            "selection, then re-run the same question and compare the two traces side by side. Never "
            "start by rewriting the prompt: the trace is the evidence that tells you which layer to "
            "change. A second pass adds an assertion that the cited chunk id is in the prompt."
        ),
        "followups": [
            {
                "q": "What is the difference between logging and tracing?",
                "a": "A log is a flat line with a timestamp; a trace is a tree of spans with parent links, durations and attributes. The tree lets you aggregate per step and follow causality - which retrieval fed which model call - while flat lines must be reconstructed by hand. Both are useful: traces for structure, logs for cheap events.",
            },
            {
                "q": "Why record the prompt version and model name on every model span?",
                "a": "Because an answer is a function of prompt, model and context. Without those attributes a regression cannot be attributed: you cannot tell whether the new prompt, a model upgrade or a different retrieved chunk changed the output. They also let you compare two versions over the same request set.",
            },
            {
                "q": "How do you redact sensitive data without making traces useless?",
                "a": "Redact at write time with pattern rules plus an allow-list of fields, keep structure (span ids, lengths, hashes) so the flow is still readable, and store raw prompts only in a short-retention encrypted store if needed. Never rely on a regex alone for names or addresses - prefer not collecting them, and restrict trace access.",
            },
            {
                "q": "What do token counts tell you that latency does not?",
                "a": "Cost and context pressure. A fast span with 50k input tokens is cheap in time but expensive and close to the context limit; a slow span with 200 tokens is a model or network problem. Growing input tokens across loop iterations also reveal history that is never summarised.",
            },
            {
                "q": "What should never be sampled away?",
                "a": "Errors, runs that hit the step or cost budget, and requests with negative feedback. Sampling is for high-volume successes; the rare failures are exactly the traces you need. Keep aggregate metrics for everything else so the sampled view can be checked against the whole population.",
            },
        ],
        "spoken_answer": (
            "Agent observability is structured tracing: one root span per request and a child span for "
            "every model call, tool call and retrieval, each with inputs, outputs, latency, tokens, cost, "
            "model, prompt version and error status. The parent links matter because they tell you which "
            "step caused the next one; flat print statements cannot. I redact secrets and PII before "
            "anything is written, keep errors and expensive runs even when I sample successes, and link "
            "user feedback to the trace id. In the demo, four child spans add up to the 420 ms root and the "
            "model spans are over 90% of the time, with 1020 tokens costing $0.000207. The real lesson is "
            "the debugging order: retrieval, tool results, prompt version and model, errors - evidence "
            "first, prompt edits last."
        ),
        "project_drill": [
            {
                "q": "app/tracking/service.py log_event writes an ApplicationLog with level, event, message and a meta dict. Why is that closer to a log than a trace?",
                "a": "Because rows are flat events with a timestamp and an optional application_id; there is no parent/child relation, duration or span attributes. It is excellent audit history - status.matched, approval.decided, apply.error - but it cannot tell you which retrieval fed which model call. A trace needs span ids and parents, which this table does not have.",
            },
            {
                "q": "app/apply/runner.py logs apply.dry_run with meta={'filled': ...} and apply.error at error level. What would you add to make those rows traceable end to end?",
                "a": "A trace or run id shared by every row of one application attempt, plus duration and token counts for the model calls that produced the answers. The current rows are useful locally - dry_run records what would be filled, error keeps the message - but without a shared id you cannot join them to the model and retrieval steps that led to them.",
            },
            {
                "q": "app/domain/llm.py OllamaClient increments calls and failures and logs a warning with the exception type, then returns None. Why is returning None instead of raising an observability decision?",
                "a": "It keeps the pipeline alive and forces callers onto the deterministic fallback, and the counters make the failure visible in run stats. The trade-off is that a silent None can hide a broken model for a long time; the warning plus failures count is the minimum evidence, and a span with status=error would make it visible per request instead of per process.",
            },
            {
                "q": "app/pipeline.py keeps a stats dict, stores it on AgentRun.stats, and writes an error log with a traceback tail in meta. Which parts are metrics and which are traces?",
                "a": "The stats dict is a run-level metric summary: counts of prepared, submitted, awaiting approval, manual and failed. The per-job error log with traceback is an event with detail. Neither is a step trace: you can see that a job failed and why, but not the sequence of model and tool calls inside it. Adding spans per prepared job would close that gap.",
            },
            {
                "q": "app/db/models.py indexes ApplicationLog.created_at and application_id. Why does that index choice fit the queries in app/tracking/service.py?",
                "a": "recent_activity orders by created_at desc with a limit, and per-application history filters by application_id - the two indexes match exactly those access patterns. A trace store needs the same reasoning: index by trace id, by time and by status, because the common queries are 'show one request', 'recent errors' and 'slow spans in this window'.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a prompt_build span parented to run with ms=5 and rerun: "
            "total stays 420 because the root is authoritative, while by kind gains a step and the "
            "children no longer sum to the root. Explain which number you would trust for a latency "
            "budget and why. Finally redact at render time instead of write time and describe the "
            "moment the secret still leaks."
        ),
        "common_errors": [
            "Printing the final answer and calling that observability.",
            "Logging full prompts with secrets or personal data and no retention policy.",
            "Recording only the root span, so no step can be attributed.",
            "Swallowing exceptions into a generic 'error' string with no type or span.",
            "Summing all spans and double-counting parent and child durations.",
            "Sampling away the rare failures.",
            "Measuring latency with wall-clock values in tests and getting flaky expected output.",
        ],
        "modifications": [
            "Add a prompt_version attribute to the model span and print it in render.",
            "Record three traces and compute the p50 and p95 of total latency by hand.",
            "Redact at render time instead of write time and explain the leak window.",
            "Mark the second_attempt span as a retry of generate and show the retry count.",
        ],
        "challenge": (
            "Given three traces before and after a prompt change, attribute the latency and cost "
            "regression to one span kind, then decide whether the change should be reverted using "
            "evidence from the traces rather than the average answer quality alone."
        ),
        "interview": [
            {"q": "How do you debug a wrong answer from an agent in production?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What do you put on a span for an LLM call?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle PII in traces?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How do you find a latency regression in a multi-step pipeline?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
            {"q": "What would you never sample away?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-human-in-loop": {
        "depth": "full",
        "intro": (
            "In one sentence: a human-in-the-loop gate is a deliberate pause before an action "
            "whose cost cannot be undone or whose inputs are not trustworthy enough to guess, and "
            "its quality is measured by whether the human can decide correctly from what is shown, "
            "not by how often it asks. This topic covers risk-based gating, evidence for the "
            "reviewer, deduplication, the audit trail, working code, a real approval-fatigue bug "
            "and the follow-ups."
        ),
        "what": (
            "Human-in-the-loop (HITL) means the agent stops at a defined boundary, presents the "
            "proposed action and the evidence behind it, and waits for an explicit decision before "
            "continuing. The decision is recorded with who made it, when, and why. It is different "
            "from a guardrail that silently blocks: HITL is a queue with a reviewer, a proposal, "
            "a decision and a resumable state. It is also different from a chat message asking "
            "'is this okay?' with no context - that is a prompt, not a gate."
        ),
        "why": (
            "Agents act in the real world: they submit applications, send email, spend money and "
            "write to databases. Some of those actions are irreversible or legally significant, and "
            "some facts - a salary expectation, a criminal-record declaration, a relocation "
            "commitment - must come from the person, not from a model. A gate also creates "
            "accountability: the audit shows that a human approved this exact action with this "
            "evidence. The failure mode is the opposite extreme: asking about everything trains the "
            "reviewer to click approve, which is worse than not asking because it looks safe."
        ),
        "where": [
            "Submitting a job application on someone's behalf",
            "Sending an email or a message to a recruiter",
            "Payments, refunds and any spend above a limit",
            "Deleting or overwriting records",
            "Answering demographic, salary or legal-declaration questions",
            "Resuming after a CAPTCHA or a login the agent cannot pass",
            "Low-confidence extraction where a wrong value is costly",
        ],
        "how": [
            "Classify the action: irreversible, above a value limit, low confidence, missing facts, or sensitive field.",
            "Route by risk: auto when none apply, ask when some apply, block when policy forbids the action entirely.",
            "Deduplicate: one pending approval per (action, field), or the queue fills with the same question.",
            "Show the proposal and the evidence: the exact value, where it came from, and what will happen if approved.",
            "Make the decision explicit: approve, reject, or edit the value - never infer approval from a timeout.",
            "Persist the paused state (application, payload, approvals) so a crash does not lose the review.",
            "Apply the decision and append it to an append-only audit log with actor, time and note.",
            "Resume only when every pending approval is resolved, then re-check the policy before acting.",
            "Expire stale approvals and re-validate the action, because the world may have changed while it waited.",
            "Measure prompt volume, decision time and reversal rate; reduce questions that do not change outcomes.",
        ],
        "tradeoffs": [
            "Safety vs fatigue: more prompts catch more mistakes but train rubber-stamping; fewer prompts risk an irreversible error.",
            "Blocking vs asynchronous: blocking is safe for one action but stalls the pipeline; async review batches work but needs resumable state and races.",
            "Per-field vs grouped: per-field approvals are precise but numerous; grouped review is faster but makes one decision cover several facts.",
            "Approve/reject vs edit: allowing edits resolves unknowns in one pass but must re-validate the edited value against the schema.",
            "Bulk approve vs one-by-one: bulk is fast but dangerous exactly where risk is highest; restrict it to low-risk kinds.",
            "Detailed evidence vs a short question: details make decisions better but slower; the evidence should be scannable, not a dump.",
        ],
        "architecture": [
            "agent -> proposed action + risk reasons",
            "gate -> auto | ask | block",
            "approval queue -> pending rows, deduplicated, ordered by risk",
            "reviewer UI -> proposal, evidence, value editor, approve/reject",
            "decision -> status, actor, note, timestamp",
            "audit log -> append-only record",
            "paused state -> resume the agent with the approved values",
            "policy -> re-check before the irreversible step",
        ],
        "worked_example": (
            "Five proposed actions go through the same gate. search_jobs has no risk flags and runs "
            "automatically. submit_application is irreversible, so it becomes pending approval 1. A "
            "second submit_application with the same action and field is a duplicate of 1, not a new "
            "question. answer_question for expected_ctc is marked sensitive, so it becomes approval 2 "
            "even at high confidence - a salary expectation must come from the person. make_payment "
            "for 250 is both irreversible and above the 100 limit, so it becomes approval 3 with two "
            "reasons. Rejecting approval 1 with the note 'wrong platform' records the decision, and "
            "two approvals remain pending."
        ),
        "skeleton": """IRREVERSIBLE = {"submit_application", "send_email", "delete_records", "make_payment"}

def gate(action):
    # TODO: collect risk reasons and return auto or ask
    ...

class ApprovalQueue:
    # TODO: pending keyed by (action, field), decide() moves to an audit list
    ...

queue = ApprovalQueue()
print(queue.request({"type": "submit_application", "confidence": 0.9}))
print(queue.request({"type": "submit_application", "confidence": 0.9}))
""",
        "implementation": """IRREVERSIBLE = {"submit_application", "send_email", "delete_records", "make_payment"}


def gate(action):
    reasons = []
    if action["type"] in IRREVERSIBLE:
        reasons.append("irreversible")
    if action.get("amount", 0) > 100:
        reasons.append("amount over 100")
    if action.get("confidence", 1.0) < 0.6:
        reasons.append("low confidence")
    if action.get("missing"):
        reasons.append("missing: " + ", ".join(action["missing"]))
    if action.get("sensitive"):
        reasons.append("needs a human answer")
    return {"decision": "ask" if reasons else "auto", "reasons": reasons}


class ApprovalQueue:
    def __init__(self):
        self.pending = {}
        self.decided = []

    def request(self, action):
        verdict = gate(action)
        if verdict["decision"] == "auto":
            return {"action": action["type"], "status": "auto"}
        key = (action["type"], action.get("field", ""))
        if key in self.pending:
            return {"action": action["type"], "status": "duplicate", "approval_id": self.pending[key]}
        approval_id = len(self.pending) + len(self.decided) + 1
        self.pending[key] = approval_id
        return {
            "action": action["type"],
            "status": "pending",
            "approval_id": approval_id,
            "reasons": verdict["reasons"],
        }

    def decide(self, key, approved, note=""):
        approval_id = self.pending.pop(key)
        self.decided.append({"id": approval_id, "approved": approved, "note": note})
        return self.decided[-1]


queue = ApprovalQueue()
actions = [
    {"type": "search_jobs", "confidence": 0.9},
    {"type": "submit_application", "confidence": 0.9},
    {"type": "submit_application", "confidence": 0.9},
    {"type": "answer_question", "field": "expected_ctc", "sensitive": True, "confidence": 0.95},
    {"type": "make_payment", "amount": 250, "confidence": 0.99},
]
for action in actions:
    print(queue.request(action))
print(queue.decide(("submit_application", ""), False, "wrong platform"))
print("pending:", len(queue.pending), "| decided:", queue.decided)""",
        "line_notes": [
            "The gate returns reasons, not just a boolean: the reviewer needs to know why a question appeared.",
            "Risk rules are additive: a payment can be irreversible and over the limit, and both are shown.",
            "Confidence is checked separately from reversibility: a reversible action can still be too uncertain to run.",
            "Sensitivity overrides confidence: a high-confidence salary guess is still not allowed.",
            "The queue key is (action, field), so the same question is asked once; without it the reviewer sees duplicates.",
            "decide() removes from pending and appends to decided - the audit trail is the record, not a log line that can be lost.",
            "The note is stored with the decision: 'wrong platform' explains a rejection months later.",
        ],
        "expected_output": """{'action': 'search_jobs', 'status': 'auto'}
{'action': 'submit_application', 'status': 'pending', 'approval_id': 1, 'reasons': ['irreversible']}
{'action': 'submit_application', 'status': 'duplicate', 'approval_id': 1}
{'action': 'answer_question', 'status': 'pending', 'approval_id': 2, 'reasons': ['needs a human answer']}
{'action': 'make_payment', 'status': 'pending', 'approval_id': 3, 'reasons': ['irreversible', 'amount over 100']}
{'id': 1, 'approved': False, 'note': 'wrong platform'}
pending: 2 | decided: [{'id': 1, 'approved': False, 'note': 'wrong platform'}]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A reviewer approves 14 prompts for one application in under a minute, and a wrong "
            "expected-CTC value is submitted. The queue had one approval per unknown field, most of "
            "them harmless, plus a bulk-approve button that covered the salary field. Diagnose by "
            "counting pending approvals per application, their kinds, and the time between request "
            "and decision; a very high approve rate with a very short decision time is the signature "
            "of fatigue, not diligence. Fix the design, not the reviewer: group related fields into "
            "one review with the proposed values, rank by risk, require an explicit value for "
            "money/legal fields, remove bulk approve for irreversible kinds, deduplicate repeated "
            "questions, and record every decision with its evidence. Re-measure the approve rate and "
            "the reversal rate afterwards."
        ),
        "followups": [
            {
                "q": "When should the agent ask instead of act?",
                "a": "When the action is irreversible, when it spends money or sends something external, when a fact is missing or sensitive, when confidence is low, or when policy requires a named human. Everything else should run: asking about reversible, well-understood steps is how you train a reviewer to ignore prompts.",
            },
            {
                "q": "Why show the proposed action and evidence rather than a vague question?",
                "a": "A vague 'should I continue?' can only be answered with a guess, so the reviewer rubber-stamps. Showing the exact value, its source, the URL or record it affects and what happens on approval makes the decision checkable in seconds. The question is part of the interface: bad questions produce bad decisions.",
            },
            {
                "q": "What is approval fatigue and how do you measure it?",
                "a": "The degradation of review quality when too many prompts appear: decisions get faster and more uniform, and mistakes are approved. Measure prompts per task, median time to decide, approve rate, edit rate and the reversal rate after the fact. If almost everything is approved in seconds, the gate is ceremony; reduce and rank the prompts.",
            },
            {
                "q": "Should approval block the agent or be asynchronous?",
                "a": "Irreversible single actions should block and persist their state. Batch review can be asynchronous when the work can wait, but then the action must be re-validated on resume because the listing, price or user intent may have changed. Either way the paused state must survive a restart, and a timeout must never mean approval.",
            },
            {
                "q": "What does an auditable approval record contain?",
                "a": "The proposed action and payload, the evidence shown, the decision, the actor, the timestamp, the note or edited value, and a link to the trace of what ran afterwards. Append-only storage and no silent edits. That record is what answers 'who approved this?' and what feeds the evaluation set of bad approvals.",
            },
        ],
        "spoken_answer": (
            "Human-in-the-loop is a gate, not a chat question. I classify each proposed action - "
            "irreversible, over a value limit, low confidence, missing a fact, or sensitive - and route "
            "it to auto, ask or block. If it asks, I deduplicate it, show the proposal with its evidence, "
            "and persist the paused state so a restart does not lose the review. The decision is applied "
            "and written to an append-only audit record with actor, time and note, and I re-check policy "
            "before the irreversible step. The hard part is not adding prompts, it is avoiding approval "
            "fatigue: too many vague questions train people to approve everything. I measure prompt "
            "volume, decision time and reversal rate, and I restrict bulk approval to low-risk kinds. "
            "Salary, legal declarations and demographic answers always go to a human, whatever the "
            "model's confidence."
        ),
        "project_drill": [
            {
                "q": "app/apply/policy.py AutomationDecision.requires_approval defaults to True and is set to False only on the high-confidence automated return. Why is the default the safe direction?",
                "a": "Because a caller that forgets to think about approval should get the conservative behaviour. The automated branch can explicitly say requires_approval=False only after the policy, live-submit, domain-authorisation, eligibility, verification and score checks all pass. A default of False would make every new caller a potential auto-submitter.",
            },
            {
                "q": "app/tracking/service.py request_approval looks up an existing pending row with the same application, kind and field_name before creating one. What bug does that prevent?",
                "a": "Duplicate prompts: a retry or a second prepare pass would otherwise create another identical question, and the reviewer would see the same field twice and approve both. Deduplication by (kind, field_name) keeps one open question per decision; the trade-off is that two genuinely different questions of the same kind and field would collapse, so the question text must match the key's intent.",
            },
            {
                "q": "app/api/routes.py /approvals/{approval_id}/decide writes an approved value into paused_state['approved_answers'] and only transitions the application when no pending approvals remain. Why both?",
                "a": "The value must survive until the runner reads it, and the state must not move forward with questions still open. paused_state is the durable resume payload; the remaining-count check is the barrier. Without the first, the approved answer is lost; without the second, the application proceeds half-answered.",
            },
            {
                "q": "app/apply/runner.py merges paused_state approved answers over the generated values before filling the form. What does that ordering guarantee?",
                "a": "That a human decision wins over the model's proposal. The generated values are the agent's best guess; the approved answers are the reviewed correction. Merging in the other order would silently discard the human's edit, which is the worst possible failure for an approval system.",
            },
            {
                "q": "app/materials/answers.py keeps ALWAYS_ASK and marks answers needs_approval or unknown. How does that shape the approval queue before any model runs?",
                "a": "It defines the questions that must exist: salary expectation, relocation commitment, criminal-record declaration, consent, and demographic fields that are never inferred. The queue is not an accident of what the model happened to be unsure about - the policy decides the mandatory human decisions, and confidence cannot override them.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a send_email action with confidence 0.99 and a "
            "search_jobs action with confidence 0.3; predict both outputs first. Finally change the "
            "amount limit to 1000 and explain why make_payment still asks, while a hypothetical "
            "reversible refund of 900 would not."
        ),
        "common_errors": [
            "Asking for approval on every step until the reviewer stops reading.",
            "A vague question with no proposed value, source or consequence.",
            "Treating a timeout or a closed tab as approval.",
            "Creating duplicate pending approvals on retry.",
            "Letting a bulk-approve button cover irreversible or legal decisions.",
            "Not persisting the paused state, so a restart loses the review.",
            "Resuming without re-checking the policy or the listing.",
            "Recording only that something was approved, not who, when and on what evidence.",
        ],
        "modifications": [
            "Group all unknown form fields into one approval with a list of proposed values.",
            "Add an expiry that marks stale approvals as rejected, never approved.",
            "Add an edit path: the reviewer supplies a value and the gate re-validates it.",
            "Rank the pending queue by risk and print the order; compare with insertion order.",
        ],
        "challenge": (
            "Design the approval policy for a job-application agent: form filling is reversible, "
            "submission is not, salary and legal declarations always need a person, and CAPTCHA "
            "resume needs a human action but no decision. Produce a table of action -> route, then "
            "argue which rows you would remove to cut fatigue without increasing irreversible risk."
        ),
        "interview": [
            {"q": "When should an agent stop and ask a human?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you design an approval UI that prevents rubber-stamping?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you audit a human decision months later?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you keep an approval workflow resumable?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How do you measure whether human review is working?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-state-machine": {
        "depth": "full",
        "intro": (
            "In one sentence: modelling an agent as a state machine means the control flow is an "
            "explicit table of states and allowed events, while the model only fills the free-form "
            "content inside a step - which makes behaviour testable, resumable and bounded. This "
            "topic covers the model, why it beats implicit agent flow, working code with guards and "
            "snapshots, a real stuck-application bug and the follow-ups."
        ),
        "what": (
            "A state machine is a set of states, a set of events, and a transition function from "
            "(state, event) to a next state, optionally guarded and with side effects. The "
            "application pipeline is an example: matched -> prepared -> awaiting_approval -> "
            "prepared -> submitted -> submission_confirmed -> interview_scheduled, with rejected "
            "and failed as other branches. The agent loop is the same idea at a smaller scale: "
            "plan -> act -> observe -> plan, until a final answer or a budget stop. An LLM can "
            "propose content or even an event, but code decides whether the transition is legal."
        ),
        "why": (
            "Free-form agent loops are hard to test, hard to resume and easy to leave in an "
            "impossible state. An explicit table gives you: illegal transitions that raise instead "
            "of silently corrupting state; deterministic tests over the table without calling a "
            "model; a persisted snapshot to resume after a crash; and a history that explains how "
            "the system got here. It also bounds autonomy - the model cannot invent a new stage or "
            "skip a human approval because the edge does not exist."
        ),
        "where": [
            "Job-application pipelines and approval flows",
            "Agent loops with plan/act/observe steps",
            "Multi-step document review and drafting",
            "Order, refund and payment workflows",
            "Onboarding or verification flows with human steps",
            "Any retry logic that must not repeat a side effect",
        ],
        "how": [
            "List the states as nouns: discovered, matched, prepared, awaiting_approval, submitted, confirmed, failed.",
            "List the events as verbs: prepare, request_approval, approve, submit, confirm, fail, retry.",
            "Write the transition table explicitly; an absent key means the event is not allowed.",
            "Add guards for conditions the table cannot express (attempts left, evidence present, approval count zero).",
            "Persist the current state plus the history and the payload needed to resume.",
            "Apply side effects after the transition decision, ideally in one transaction with the state write.",
            "Make events idempotent: replaying an event must not duplicate a submission or an email.",
            "Define terminal states and assert that nothing leaves them.",
            "Log every transition with from, event, to, source and timestamp.",
            "Test the table - every state/event pair, plus a property test that no path reaches an illegal state.",
        ],
        "tradeoffs": [
            "Coarse vs fine states: few states are easy to reason about but hide progress; many states are precise but explode the table and the tests.",
            "Strict rejection vs lenient no-op: raising on an illegal event catches bugs; ignoring it keeps the agent running but hides the bug.",
            "Snapshot vs event sourcing: a snapshot is simple to resume; an event log can rebuild any point and is auditable but needs replay logic.",
            "Guards in the table vs in the caller: central guards are consistent; caller checks are local but duplicated.",
            "Synchronous side effects vs queued: synchronous is simpler and atomic; queued survives long actions but introduces a second state ('submitting').",
            "LLM chooses event vs code chooses event: model-chosen events are flexible but unpredictable; code-chosen events are testable but rigid.",
        ],
        "architecture": [
            "caller -> event (prepare, approve, submit, confirm)",
            "table -> (state, event) -> next state or TransitionError",
            "guard -> payload checks (attempts, evidence, pending approvals)",
            "transaction -> update state + append history + write audit log",
            "snapshot -> state, history, payload -> persisted store",
            "resume -> load snapshot -> replay or continue from the same state",
            "tests -> table-driven cases + invariants (terminal states, reachability)",
        ],
        "worked_example": (
            "An application starts at matched. prepare moves it to prepared; request_approval to "
            "awaiting_approval; approve back to prepared; submit to submitted; confirm to "
            "submission_confirmed; schedule to interview_scheduled. The history records every hop, "
            "including the return trip through prepared. Calling submit from interview_scheduled "
            "raises 'submit not allowed in interview_scheduled' instead of creating an impossible "
            "state. Saving the snapshot and resuming reconstructs the same state and history, which "
            "is exactly what a restart needs; and because interview_scheduled is terminal, the list "
            "of allowed events from there is empty."
        ),
        "skeleton": """TRANSITIONS = {
    "matched": {"prepare": "prepared", "reject": "rejected"},
    "prepared": {"request_approval": "awaiting_approval", "submit": "submitted"},
    "awaiting_approval": {"approve": "prepared", "reject": "rejected"},
    "submitted": {"confirm": "submission_confirmed"},
    "submission_confirmed": {"schedule": "interview_scheduled"},
    "interview_scheduled": {},
}

class TransitionError(ValueError):
    pass

class Application:
    def __init__(self, state="matched"):
        # TODO: state and history
        ...

    def apply(self, event):
        # TODO: raise TransitionError when the event is not allowed
        ...

# TODO: walk the happy path, try an illegal event, snapshot and resume
""",
        "implementation": """TRANSITIONS = {
    "matched": {"prepare": "prepared", "reject": "rejected", "fail": "failed"},
    "prepared": {"request_approval": "awaiting_approval", "submit": "submitted", "fail": "failed"},
    "awaiting_approval": {"approve": "prepared", "reject": "rejected"},
    "submitted": {"confirm": "submission_confirmed", "fail": "failed"},
    "submission_confirmed": {"schedule": "interview_scheduled"},
    "interview_scheduled": {},
    "rejected": {"reopen": "prepared"},
    "failed": {"retry": "prepared"},
}


class TransitionError(ValueError):
    pass


class Application:
    def __init__(self, state="matched"):
        self.state = state
        self.history = [state]

    def can(self, event):
        return event in TRANSITIONS.get(self.state, {})

    def apply(self, event):
        if not self.can(event):
            raise TransitionError(f"{event} not allowed in {self.state}")
        self.state = TRANSITIONS[self.state][event]
        self.history.append(self.state)
        return self.state

    def snapshot(self):
        return {"state": self.state, "history": list(self.history)}

    @classmethod
    def resume(cls, snapshot):
        application = cls(snapshot["state"])
        application.history = list(snapshot["history"])
        return application


application = Application()
for event in ["prepare", "request_approval", "approve", "submit", "confirm", "schedule"]:
    application.apply(event)
print("final:", application.state)
print("history:", application.history)

try:
    application.apply("submit")
except TransitionError as exc:
    print("blocked:", exc)

saved = application.snapshot()
resumed = Application.resume(saved)
print("resumed:", resumed.state, "| same history:", resumed.history == application.history)
print("allowed from here:", sorted(TRANSITIONS[resumed.state]))""",
        "line_notes": [
            "The table is the specification: reading it tells you every legal move without running anything.",
            "An absent state or event is a rejection, not a no-op - silence is what hides bugs.",
            "TransitionError is a ValueError, so generic validation code can catch it without importing a custom base.",
            "The history is appended on success only; a rejected event leaves no fake record.",
            "snapshot() copies the history so later transitions cannot mutate the saved version.",
            "resume() rebuilds the same object from data, which is the property that makes a restart safe.",
            "The terminal state has an empty mapping, so the 'allowed from here' list is empty by construction.",
        ],
        "expected_output": """final: interview_scheduled
history: ['matched', 'prepared', 'awaiting_approval', 'prepared', 'submitted', 'submission_confirmed', 'interview_scheduled']
blocked: submit not allowed in interview_scheduled
resumed: interview_scheduled | same history: True
allowed from here: []""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An application is submitted, then the listing closes. app/apply/runner.py calls "
            "_safe_transition(..., 'rejected', 'Listing closed before submission'); "
            "TRANSITIONS['submitted'] has no edge to rejected, so tracking.transition raises, "
            "_safe_transition logs status.skipped at warning level, and the application stays "
            "submitted forever while the dashboard counts it as active. Diagnose from the data: read "
            "status_history and the ApplicationLog rows in order, print "
            "TRANSITIONS[application.status], and confirm the skipped event's message. Then decide "
            "whether the table is missing a legitimate edge (submitted -> rejected, with a test) or "
            "the caller is using the wrong event - a listing closed after submission is not a "
            "rejection, and may deserve its own state or no transition until the employer responds. "
            "Fix the model or the caller, add a test for that exact pair, and never force the status "
            "in the database."
        ),
        "followups": [
            {
                "q": "Why not let the LLM choose the next state?",
                "a": "Because control flow is exactly where you need determinism. Let the model produce content, classify, or propose an event inside a state; let code validate the event against the table. If the model can invent states, you lose tests, resume and safety - and an injected instruction can skip approval.",
            },
            {
                "q": "Why persist history and not just the current state?",
                "a": "History answers how you got here, which is what debugging and audit need, and it supports event-sourced rebuilds. Current state alone cannot distinguish a legitimate prepared from one that skipped approval. Keep the history bounded or archived, but do not throw it away.",
            },
            {
                "q": "How do you test a state machine?",
                "a": "Table-driven tests: for every state and every event, assert the next state or the error; assert terminal states never leave; assert every non-terminal state has at least one legal exit if the flow should complete. Then a few end-to-end paths, plus a property test over random event sequences that checks no illegal state is ever reached.",
            },
            {
                "q": "What is the difference between a state and an event?",
                "a": "A state is a condition the system is in; an event is a thing that happened and may trigger a change. The transition is (state, event) -> state. Mixing them - naming a state 'submit' or an event 'submitted' - makes the table ambiguous and the history unreadable.",
            },
            {
                "q": "How do retries and idempotency fit a state machine?",
                "a": "A retry is an event from a failed state, not a re-execution of the original event. Side effects must be idempotent or keyed, so replaying submit after a timeout does not submit twice; an attempts counter or an external confirmation id is the guard. The safest pattern is a 'submitting' state with a reconciliation step, rather than a blind retry.",
            },
        ],
        "spoken_answer": (
            "I model agent workflows as state machines: states as nouns, events as verbs, and an "
            "explicit table of allowed transitions. The LLM fills content inside a state or proposes "
            "an event, but code decides whether the transition is legal, so autonomy is bounded and "
            "the flow is testable without a model. I persist the state plus history and the payload "
            "needed to resume, apply side effects in the same transaction as the state change, make "
            "events idempotent, and treat terminal states as truly terminal. The common production bug "
            "is a swallowed TransitionError: the UI says approved but the row never moved. I diagnose "
            "it from status_history and the audit log, fix the table or the caller, add a test for that "
            "exact pair, and never force the status directly. The trade-off is rigidity: new branches "
            "need table changes, which is the price of predictability."
        ),
        "project_drill": [
            {
                "q": "app/db/models.py defines TRANSITIONS next to ACTIVE_STATUSES and TERMINAL_STATUSES. Why keep the table in the data model rather than in the service?",
                "a": "It is the shared definition of what an application status means, used by tracking, routes and reports; keeping it beside the status columns makes it the single source of truth. ACTIVE and TERMINAL lists classify states for queries (what needs attention, what is finished) from the same vocabulary. A service-local table would drift from the columns it governs.",
            },
            {
                "q": "app/tracking/service.py transition() raises TransitionError, appends a status_history entry with from, at, note and source, and logs status.<status>. Why all three?",
                "a": "The raise prevents illegal states; the history is the durable per-application explanation for resume and audit; the log is the cross-application event stream for dashboards and recent activity. They serve different readers - the next request, the reviewer of one application, and the operator watching all of them - and dropping any one loses a layer.",
            },
            {
                "q": "app/apply/runner.py _safe_transition catches TransitionError and logs status.skipped at warning level instead of failing the apply. What is the trade-off?",
                "a": "The run survives and the error is visible, which is right when a cosmetic transition should not abort a submission. The risk is a real stuck state hidden as a warning: the application appears approved but never moves. That is why the skipped event is logged with its message and why a monitoring query should count status.skipped rows, not just error rows.",
            },
            {
                "q": "app/tracking/service.py confirm_submission only moves submitted -> submission_confirmed, and record_submission marks submitted only with confirmation evidence. How is that a state-machine guard?",
                "a": "The guard encodes a fact the table alone cannot: you may only confirm what was submitted, and you may only call it submitted when there is evidence. record_submission logs submission.unconfirmed and keeps the state when evidence is missing, rather than advancing optimistically. That is exactly a guard plus a side-effect decision inside a transition.",
            },
            {
                "q": "app/api/routes.py /applications/{id}/resume rebuilds the decision and calls attempt_application again. What must the state machine guarantee for that endpoint to be safe?",
                "a": "That resume is a legal event from the persisted state and that the side effects are idempotent or reconciled: the application must not be submitted twice because a previous attempt timed out. The endpoint re-checks the score and the policy before acting, which covers the world-changed case; the attempts counter and confirmation evidence cover the duplicate case.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a withdraw event that is legal from every non-terminal "
            "state and leads to a new withdrawn state; print the table size before and after and "
            "explain why a terminal state still needs an entry. Finally resume the snapshot at "
            "prepared instead of interview_scheduled and replay the rest of the path."
        ),
        "common_errors": [
            "Setting status directly in the database instead of applying an event.",
            "Swallowing TransitionError so the UI and the state disagree.",
            "Modelling events as states ('submitted' as an event).",
            "No terminal states, so the flow can always move again.",
            "Side effects committed before the state transition.",
            "A retry that repeats a non-idempotent submission.",
            "No guards, so the table allows submit before approval.",
            "Testing only the happy path and not the table.",
        ],
        "modifications": [
            "Add an attempts guard: submit is allowed only while attempts < 3.",
            "Store history entries as dicts with from, event, to, source and compare the output.",
            "Add an invariant checker that every state is reachable from matched.",
            "Remove the awaiting_approval -> prepared edge and find which path breaks first.",
        ],
        "challenge": (
            "Design the full application state machine including human verification, submission "
            "confirmation and interview scheduling. Prove every terminal state is reachable, every "
            "non-terminal state has an exit, no path reaches submitted without an approval, and "
            "write the table-driven test list."
        ),
        "interview": [
            {"q": "How would you make an agent workflow testable?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why put the LLM inside bounded steps instead of letting it drive the flow?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you resume a multi-step process after a crash?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "What are the trade-offs of event sourcing versus a status column?", "company": "Zoho", "evidence": "COMMON PATTERN"},
            {"q": "How do you make retries safe in a stateful pipeline?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-failure-modes": {
        "depth": "full",
        "intro": (
            "In one sentence: agent failures are mostly not exceptions - they are loops, wrong "
            "tool choices, fabricated observations, silent truncation and context overflow that "
            "end in a fluent, confident wrong answer - so the loop must detect them and stop with "
            "an explicit reason. This topic covers the taxonomy, the detectors, working code, a "
            "real retry loop and the follow-ups."
        ),
        "what": (
            "A failure mode is a repeatable way an agent run can go wrong that is not a single "
            "raised exception. The common ones: the same tool call repeated without progress; the "
            "wrong tool selected for the intent; an observation that was never returned by a tool "
            "(hallucinated) or was truncated without a marker; a schema violation in a tool "
            "argument; the context overflowing and dropping the instructions; a retry on a "
            "permanent error; and a stop that is mistaken for success. A robust loop classifies "
            "these and ends with a stop reason."
        ),
        "why": (
            "An agent that crashes is easy to debug; an agent that confidently answers from a "
            "half-read document looks successful. Repetition burns tokens and time, truncation "
            "removes exactly the fact that mattered, and a wrong tool can produce a plausible but "
            "irrelevant observation that the model rationalises. Explicit detection converts a "
            "silent wrong answer into a visible failure with a trace, which is strictly better for "
            "the user and for the evaluation set."
        ),
        "where": [
            "Tool loops that retry an identical failing call",
            "Long tool outputs pasted into the context",
            "Agents that pick a tool by name similarity",
            "Multi-step pipelines where one job fails and the rest must continue",
            "Retries against an API that returns 500 or 429",
            "Any run with a step, time or cost budget",
        ],
        "how": [
            "Give the loop a step budget, a time budget and a cost budget; stop at the first one hit.",
            "Hash each (tool, arguments) call and count repetitions; stop after a threshold instead of retrying forever.",
            "Detect no progress: the same observation, the same plan step, or no state change across iterations.",
            "Validate every observation: schema, non-empty, error status, and that it came from a tool call you actually made.",
            "Mark truncation explicitly and offer pagination or a narrower query; never let a cut-off result look complete.",
            "Track context size per step and drop or summarise old tool output before it overflows.",
            "Classify errors as retryable (429, timeout) or permanent (400, schema, not found) and act accordingly.",
            "On failure, stop with a reason and hand the partial result plus the trace to a human - do not invent an answer.",
            "Assert the stop reason in tests: final_answer, step_budget, repeated_call, tool_error, schema_error.",
        ],
        "tradeoffs": [
            "Sensitive loop detection vs legitimate repetition: a polling tool may be called twice on purpose; the threshold and the progress check decide.",
            "Aggressive truncation vs context overflow: cut too much and the model misses the fact; cut too little and the prompt overflows.",
            "Fail fast vs retry: retrying a transient 500 is right, retrying a 400 is waste; a wrong classification doubles the cost either way.",
            "Rich error observations vs short ones: details help the model repair, but an error dump can dominate the context.",
            "Fallback to human vs best-effort answer: human handoff is honest but slow; a best-effort answer may be wrong and look right.",
            "Strict schema vs tolerant parsing: strict stops bad calls early; tolerance keeps the loop alive but lets malformed data through.",
        ],
        "architecture": [
            "model -> proposed call",
            "validator -> schema errors as observations",
            "call key -> repetition and no-progress detector",
            "executor -> result | retryable error | permanent error",
            "observation formatter -> truncation marker, structured error, token count",
            "budget -> steps, time, cost -> stop",
            "stop reason -> final_answer | step_budget | repeated_call | tool_error | schema_error",
            "fallback -> human queue with trace and partial result",
        ],
        "worked_example": (
            "The demo runs six scenarios. A good two-step run returns ok. Three identical "
            "search_jobs calls stop on the third with 'repeated search_jobs with the same "
            "arguments' - note that it stops before executing the third one, after two observations. "
            "A string query of 5 stops at the schema boundary with 'query must be str'. An unknown "
            "tool stops with 'unknown tool send_email' rather than a KeyError. A tool that raises "
            "file not found stops with a tool error, and the observations collected so far are "
            "kept. A 60-character handbook result is cut to 30 characters plus a marker and reports "
            "'ok (1 truncated)': the run succeeded, but the truncation is visible instead of silent."
        ),
        "skeleton": """def run(calls, max_steps=5, max_repeat=2):
    seen = {}
    observations = []
    for call in calls:
        # TODO: validate the call
        # TODO: count (tool, args) and stop on repeats
        # TODO: execute, mark truncation, keep observations
        ...
    return "ok", observations

print(run([{"tool": "search_jobs", "args": {"query": "ml"}}] * 3))
""",
        "implementation": """class ToolError(Exception):
    pass


def search_jobs(query):
    return f"{query}-1, {query}-2"


def read_file(path):
    if path == "missing.md":
        raise ToolError("file not found")
    if path == "handbook.md":
        return "y" * 60
    return "Leave policy: 12 casual days."


TOOLS = {"search_jobs": search_jobs, "read_file": read_file}
SCHEMAS = {
    "search_jobs": {"query": str},
    "read_file": {"path": str},
}


def validate(call):
    schema = SCHEMAS.get(call["tool"])
    if schema is None:
        return f"unknown tool {call['tool']}"
    for name, kind in schema.items():
        if name not in call["args"]:
            return f"missing {name}"
        if not isinstance(call["args"][name], kind):
            return f"{name} must be {kind.__name__}"
    extra = set(call["args"]) - set(schema)
    if extra:
        return f"unknown argument {sorted(extra)[0]}"
    return ""


def run(calls, max_steps=5, max_repeat=2, max_chars=30):
    seen, observations, truncated = {}, [], 0
    for step, call in enumerate(calls, 1):
        if step > max_steps:
            return "stopped: step budget", observations
        problem = validate(call)
        if problem:
            return f"stopped: schema error ({problem})", observations
        key = (call["tool"], tuple(sorted(call["args"].items())))
        seen[key] = seen.get(key, 0) + 1
        if seen[key] > max_repeat:
            return f"stopped: repeated {call['tool']} with the same arguments", observations
        try:
            result = str(TOOLS[call["tool"]](**call["args"]))
        except ToolError as exc:
            return f"stopped: tool error ({exc})", observations
        if len(result) > max_chars:
            result = result[:max_chars] + "...[truncated]"
            truncated += 1
        observations.append(result)
    return (f"ok ({truncated} truncated)" if truncated else "ok"), observations


good = [{"tool": "search_jobs", "args": {"query": "ml"}}, {"tool": "read_file", "args": {"path": "leave.md"}}]
loop = [{"tool": "search_jobs", "args": {"query": "ml"}}] * 3
bad_schema = [{"tool": "search_jobs", "args": {"query": 5}}]
unknown_tool = [{"tool": "send_email", "args": {}}]
tool_error = [{"tool": "read_file", "args": {"path": "missing.md"}}]
long_result = [{"tool": "read_file", "args": {"path": "handbook.md"}}]

for name, calls in [
    ("good", good),
    ("loop", loop),
    ("schema", bad_schema),
    ("unknown tool", unknown_tool),
    ("tool error", tool_error),
    ("truncated", long_result),
]:
    status, observations = run(calls)
    print(f"{name}: {status}")
    if observations:
        print("  observations:", observations)""",
        "line_notes": [
            "The step budget is checked before the call, so the loop can never execute step max_steps + 1.",
            "Schema validation runs before the tool: a bad call becomes a repair message, not a TypeError.",
            "The repetition key is the full (tool, sorted arguments) pair; the same tool with different arguments is legitimate.",
            "The repeat check happens before execution, so the third identical call is not run again.",
            "ToolError is caught and reported with the observations collected so far - the partial work is not thrown away.",
            "Truncation is counted and appended to the status: a cut-off result must never look complete.",
            "Each scenario returns a stop reason a caller can branch on instead of parsing prose.",
        ],
        "expected_output": """good: ok
  observations: ['ml-1, ml-2', 'Leave policy: 12 casual days.']
loop: stopped: repeated search_jobs with the same arguments
  observations: ['ml-1, ml-2', 'ml-1, ml-2']
schema: stopped: schema error (query must be str)
unknown tool: stopped: schema error (unknown tool send_email)
tool error: stopped: tool error (file not found)
truncated: ok (1 truncated)
  observations: ['yyyyyyyyyyyyyyyyyyyyyyyyyyyyyy...[truncated]']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An agent keeps retrying a tool that returns HTTP 500. Each attempt produces the same "
            "error observation, the model rephrases it and calls again with the same arguments, and "
            "the run ends only when the budget is exhausted - having spent the whole budget on one "
            "broken call. Diagnose by grouping the trace by (tool, arguments): identical keys with "
            "identical error observations are the signature. Fix in order: return the real error "
            "text as the observation so the model can see it is not transient; classify retryable vs "
            "permanent; add exponential backoff and a retry cap; and stop the loop on repeated "
            "identical calls, handing the partial result to a human. Never fix it by raising the "
            "budget. The sibling bug is silent truncation: a tool returns 40 KB, the formatter cuts "
            "it to 2 KB without a marker, and the model concludes that a job requirement was absent "
            "when it was merely past the cut. Always append a truncation marker and a way to ask for "
            "the next page."
        ),
        "followups": [
            {
                "q": "Why is 'the agent stopped' not the same as success?",
                "a": "A loop can stop for a final answer, a step or cost budget, a repeated call, a tool error or a schema error - only the first is success. The stop reason must be explicit and asserted in tests; otherwise a budget stop is displayed as a completed task. The same applies to an empty answer: it is a failure with a reason, not a result.",
            },
            {
                "q": "How do you detect no progress?",
                "a": "Compare successive iterations: the same (tool, arguments), the same observation, the same plan step, or no change in the working state. Repetition is the cheap signal; a state hash catches agents that rephrase the call but never advance. Stop and escalate when the signal persists beyond a small threshold.",
            },
            {
                "q": "Why validate tool observations, not just tool arguments?",
                "a": "A tool can return an HTML error page with status 200, an empty list, a dict with missing keys, or a value in the wrong unit. The model will happily reason over any of it. Validating the observation - schema, non-empty, error flag - catches a broken tool before it poisons the next step, and marks it as an error observation instead of evidence.",
            },
            {
                "q": "What should happen when the agent fails?",
                "a": "Stop with a reason, keep the partial result and the trace, and hand the work to a human or a fallback workflow with a clear summary of what was tried. Do not ask the same model to 'try harder' in the same context - that usually repeats the same failure. The fallback is a product decision, but silently returning a confident guess is not one of the options.",
            },
            {
                "q": "How do you prevent context overflow?",
                "a": "Count tokens per step, cap the total, truncate tool output with a marker, summarise old turns, and drop observations that are no longer referenced. Keep the system instructions pinned and re-check that they survive compaction. Overflow is a failure mode because the model loses instructions silently - it does not raise an error when it forgets.",
            },
        ],
        "spoken_answer": (
            "Agent failures are mostly silent: a loop repeating the same call, a wrong tool, a "
            "hallucinated or truncated observation, a schema violation, or a context that overflowed "
            "and dropped the instructions - ending in a fluent wrong answer. I treat the loop as "
            "untrusted: budgets for steps, time and cost; a repetition key over tool plus arguments; "
            "a no-progress check; validation of every observation; truncation that is always marked; "
            "and retryable versus permanent error classification. Every run ends with an explicit stop "
            "reason, and only final_answer counts as success. On failure I keep the partial result and "
            "the trace and escalate to a human. The real bug I have seen is a retry loop against a "
            "500 that burned the entire budget; the fix was the error observation, the retry cap and "
            "the repeat detector - never a bigger budget."
        ),
        "project_drill": [
            {
                "q": "app/apply/runner.py keeps application.last_error[:2000] and logs apply.error before transitioning to failed. Why truncate to 2000 at all?",
                "a": "Because the error is stored per application and can be a multi-KB HTML dump or traceback; keeping all of it bloats the row and the dashboard, while 2000 characters keep the useful head. The same reasoning as truncating a tool observation: mark what you keep and do not let an error payload crowd out the state. A traceback tail in the log meta holds the rest.",
            },
            {
                "q": "app/pipeline.py wraps each job in try/except inside a nested transaction so one failure does not kill the run. What stop semantics does that implement?",
                "a": "Per-item isolation: a failed job increments stats['failed'], is logged with its traceback and the run continues. That is the right semantics for a batch - one bad listing should not block the other twenty - but it means the run can 'complete' with failures. The report must show the failed count, and the caller must not equate run.status completed with every job succeeding.",
            },
            {
                "q": "app/discovery/service.py catches exceptions per source, logs them and appends {'source': ..., 'error': ...} to stats['errors']. Why is per-source isolation different from per-job isolation?",
                "a": "A source adapter is an external system: one feed being down or malformed should not stop the others, and the error record names the source so it can be retried or disabled. Per-job isolation protects the batch from one bad row; per-source isolation protects it from one bad integration. Both keep the partial work and report what failed.",
            },
            {
                "q": "app/domain/llm.py marks Ollama unavailable for any exception and returns None from generate_json, with failures incremented. What failure-mode signal is missing if nobody reads the counters?",
                "a": "The fallback is silent: the pipeline produces a valid deterministic result, so nothing looks broken, but the LLM enrichment never happened. Without surfacing calls and failures - or a span per attempt - you cannot tell 'the model was not needed' from 'the model was down all week'. Availability should be visible in run stats, not only in a local counter.",
            },
            {
                "q": "app/pipeline.py stats has a failed count and AgentRun.stats is persisted. How would you use that to detect a regression early?",
                "a": "Track failed/total across runs and alert when it moves, rather than waiting for a user report. Group the error log events by exception type and job source to see whether one integration degraded. The same stats feed the daily report, so a persistent failure should be visible on the dashboard and not only in the log file.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then remove the repetition check and watch the loop scenario run "
            "all three calls; restore it with max_repeat=1 and explain the difference between 'stop "
            "after the second identical call' and 'stop before the third'. Finally set max_chars=200 "
            "and describe what the truncated scenario proves about silent data loss."
        ),
        "common_errors": [
            "Retrying an identical call against a permanent error.",
            "Treating a budget stop as a successful answer.",
            "Cutting a tool result without a marker.",
            "Catching every exception and returning a plausible string.",
            "No step, time or cost budget.",
            "Letting one failed job abort a whole batch.",
            "Trusting an observation that no tool returned.",
            "Summarising history and losing the system instructions.",
        ],
        "modifications": [
            "Add a no-progress detector that stops when two successive observations are equal.",
            "Add a retryable flag and simulate a 500 that succeeds on the second attempt.",
            "Return a dict with stop reason, observations and steps instead of a string.",
            "Add a context-token counter that drops the oldest observation when the total passes a limit.",
        ],
        "challenge": (
            "Build a classifier that takes a run trace and labels it with one of the failure modes "
            "within three steps, then routes it to a human with a one-line reason. Write one test "
            "per mode and check that a successful run is never mislabelled."
        ),
        "interview": [
            {"q": "What are the common failure modes of an LLM agent?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you detect and stop a loop?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle a tool that returns a truncated result?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "When do you retry and when do you escalate to a human?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How do you keep one failed step from killing a batch?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-reranking": {
        "depth": "full",
        "intro": (
            "In one sentence: reranking is a second retrieval stage that spends more compute per "
            "candidate on a short list, trading latency for precision after the cheap first stage "
            "has maximised recall. This topic covers bi-encoders versus cross-encoders, choosing "
            "the shortlist and final k, measuring the gain, working code, a real "
            "reranker-made-it-worse bug and the follow-ups."
        ),
        "what": (
            "First-stage retrieval embeds the query and every document independently and returns "
            "the top N by approximate similarity. A reranker takes the query and each candidate "
            "together - a cross-encoder reads the pair jointly - and produces a relevance score "
            "that can use term interaction, proximity and exact phrases that independent "
            "embeddings cannot see. You rerank a shortlist (commonly 20-50) and keep the top few "
            "(3-8) for the prompt. The division of labour is recall from the first stage, "
            "precision from the second."
        ),
        "why": (
            "Embedding similarity is a coarse proxy: a document can be near the query vector for "
            "topic reasons while not containing the answer, and a keyword-stuffed chunk can rank "
            "high without being useful. The cross-encoder is far more accurate per pair but too "
            "expensive to run over a corpus, so the pipeline uses it only where the list is short "
            "and the decision matters. Reranking also improves the order inside the prompt, which "
            "matters because models use the beginning and end of a long context better than the "
            "middle."
        ),
        "where": [
            "RAG over a document index",
            "Enterprise search with mixed keyword and semantic queries",
            "Job matching where the top of the list drives action",
            "Code search where exact identifiers matter",
            "Support article suggestion",
            "Any prompt where only a few chunks fit",
        ],
        "how": [
            "Retrieve a generous shortlist from the first stage: dense, BM25 or their fusion.",
            "Deduplicate near-identical chunks before spending rerank budget on them.",
            "Rerank every candidate against the query with the cross-encoder, in one batch if possible.",
            "Sort by the rerank score and cut to the final k that fits the prompt budget.",
            "Measure the first stage with recall@N on labelled queries: if the gold chunk is not in N, the reranker cannot help.",
            "Measure the reranker with nDCG@k or MRR before and after, on the same queries.",
            "Measure latency at p50 and p95 for the shortlist size you chose, and the cost per query.",
            "Cache rerank scores for repeated query/chunk pairs and fall back to first-stage order if the reranker fails.",
            "Tune N by plotting quality against latency; stop when the curve flattens.",
            "Re-evaluate after changing chunking or the embedding model - a reranker tuned to bad chunks is wasted.",
        ],
        "tradeoffs": [
            "Larger N vs latency: more candidates raise recall and cost roughly linearly; the gain flattens before the cost does.",
            "Final k vs context: more chunks give the model more evidence but dilute it and push the best chunk toward the middle.",
            "Cross-encoder quality vs cost: a bigger reranker is more accurate and slower per pair; batching helps throughput, not latency.",
            "Rerank vs better chunking: a reranker cannot recover a fact that chunking split away; fix the chunks first.",
            "Domain-specific vs general reranker: a domain model wins on jargon and loses on general queries; evaluate both on your own set.",
            "Caching vs freshness: cached scores are cheap but stale when documents change; key the cache by content hash.",
        ],
        "architecture": [
            "query -> first stage: BM25 list + dense list -> fusion (RRF) -> shortlist N",
            "shortlist -> dedupe -> reranker (query, chunk) pairs -> scores",
            "scores -> sort -> final k -> prompt with citations",
            "evaluation: labelled queries -> recall@N (first stage) -> nDCG@k / MRR (after rerank)",
            "operations: latency and cost per stage, cache hit rate, fallback order",
        ],
        "worked_example": (
            "Five short job documents and the query 'python llm agent engineer'. The bi-encoder "
            "counts term occurrences, so d1 ('python python python llm agent agent') wins with 6, "
            "d2 scores 4 and d5 scores 1; the shortlist is d1, d2, d5 and d3 - a semantically "
            "relevant document - is never retrieved. The cross-encoder stand-in rewards coverage "
            "and adjacent query bigrams: d1 0.65 despite its stuffing, d2 0.8 because it contains "
            "'llm agent' and 'agent engineer', d5 0.15. Reranked order: d2, d1, d5. Graded nDCG@3 "
            "improves from 0.712 to 0.868 but cannot reach 1.0 because d3 is missing from the "
            "shortlist - the reranker cannot fix recall. Reranking three candidates costs 9 ms of "
            "simulated rerank time versus 15 ms for all five."
        ),
        "skeleton": """DOCS = {
    "d1": "python python python llm agent agent",
    "d2": "LLM agent engineer building Python services",
    "d3": "Retrieval augmented generation specialist",
}

def bi_encoder(query, text):
    # TODO: cheap independent score
    ...

def cross_encoder(query, text):
    # TODO: joint score: coverage + adjacent bigrams
    ...

shortlist = sorted(DOCS, key=lambda doc: -bi_encoder(QUERY, DOCS[doc]))[:2]
print(shortlist, sorted(shortlist, key=lambda doc: -cross_encoder(QUERY, DOCS[doc])))
""",
        "implementation": """import math

DOCS = {
    "d1": "python python python llm agent agent",
    "d2": "LLM agent engineer building Python services",
    "d3": "Retrieval augmented generation specialist",
    "d4": "Excel reporting and data entry",
    "d5": "Python developer with data pipelines",
}
QUERY = "python llm agent engineer"
GRADES = {"d2": 3, "d3": 2, "d1": 1, "d5": 1}
LATENCY_MS = {"bi_encoder": 0.4, "cross_encoder": 3.0}


def bi_encoder(query, text):
    terms = text.lower().split()
    return sum(terms.count(word) for word in query.lower().split())


def cross_encoder(query, text):
    # A real cross-encoder reads query and document together; this stand-in
    # rewards term coverage and adjacent query bigrams.
    wanted = query.lower().split()
    words = text.lower().split()
    joined = " ".join(words)
    coverage = sum(word in words for word in wanted) / len(wanted)
    bigrams = [f"{a} {b}" for a, b in zip(wanted, wanted[1:])]
    adjacency = sum(bigram in joined for bigram in bigrams) / len(bigrams)
    phrase = 1.0 if " ".join(wanted) in joined else 0.0
    return round(0.6 * coverage + 0.3 * adjacency + 0.1 * phrase, 3)


def ndcg(ranking, grades, k=3):
    dcg = sum(grades.get(doc, 0) / math.log2(i + 1) for i, doc in enumerate(ranking[:k], 1))
    ideal = sum(grade / math.log2(i + 1) for i, grade in enumerate(sorted(grades.values(), reverse=True)[:k], 1))
    return round(dcg / ideal, 3)


shortlist = sorted(DOCS, key=lambda doc: -bi_encoder(QUERY, DOCS[doc]))[:3]
reranked = sorted(shortlist, key=lambda doc: -cross_encoder(QUERY, DOCS[doc]))
missed = [doc for doc in DOCS if doc in GRADES and doc not in shortlist]

print("shortlist:", shortlist)
print("reranked:", reranked)
for doc in shortlist:
    print(f"  {doc}: bi={bi_encoder(QUERY, DOCS[doc])} cross={cross_encoder(QUERY, DOCS[doc])}")
print("missed by first stage:", missed)
print("nDCG@3 before:", ndcg(shortlist, GRADES), "| after:", ndcg(reranked, GRADES))
first_stage = len(DOCS) * LATENCY_MS["bi_encoder"]
rerank_short = len(shortlist) * LATENCY_MS["cross_encoder"]
rerank_all = len(DOCS) * LATENCY_MS["cross_encoder"]
print(f"latency (simulated): {first_stage + rerank_short:.1f} ms vs {first_stage + rerank_all:.1f} ms for reranking all")""",
        "line_notes": [
            "The bi-encoder is intentionally crude - term counts - to show that stuffing beats a coherent document at this stage.",
            "The shortlist is cut before the cross-encoder runs: that cut is the recall ceiling of the whole pipeline.",
            "The cross-encoder sees query and document together, so it can reward adjacency ('llm agent') that the bag-of-words stage cannot.",
            "Graded nDCG uses the ideal ranking of the same grades, so it measures order, not just presence.",
            "The missed list is the honest part: d3 is relevant but was never retrieved, so no reranker can recover it.",
            "Latency is simulated with a per-call constant; real numbers must be measured per model and batch size.",
        ],
        "expected_output": """shortlist: ['d1', 'd2', 'd5']
reranked: ['d2', 'd1', 'd5']
  d1: bi=6 cross=0.65
  d2: bi=4 cross=0.8
  d5: bi=1 cross=0.15
missed by first stage: ['d3']
nDCG@3 before: 0.712 | after: 0.868
latency (simulated): 11.0 ms vs 17.0 ms for reranking all""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A team adds a reranker and the answer quality drops. The before/after nDCG looks "
            "better on average, but the top-1 is worse for the queries that matter. Diagnose in "
            "this order: first compute recall@N of the first stage - if the correct chunk is often "
            "missing, the reranker is rearranging noise and the fix is retrieval or chunking, not "
            "the reranker. Second, inspect the top-1 flips: boilerplate headers and long "
            "navigation chunks often score high with cross-encoders because they contain every "
            "query term; deduplicate and strip boilerplate, or cap chunk length. Third, check that "
            "the final k and the prompt order use the new ranking, and that the evaluation labels "
            "were not tuned to the old order. Measure latency at p95 before celebrating a quality "
            "change. The rule: never evaluate a reranker before the first stage's recall."
        ),
        "followups": [
            {
                "q": "What is the difference between a bi-encoder and a cross-encoder?",
                "a": "A bi-encoder embeds query and document independently, so document vectors can be precomputed and searched over millions; interaction is limited to the final similarity. A cross-encoder reads the pair together, so every query token can attend to every document token, which is much more accurate and impossible to precompute per document. That is exactly why it is a second stage over a shortlist.",
            },
            {
                "q": "How do you choose the shortlist size and the final k?",
                "a": "Measure the first stage's recall@N: increase N until recall stops improving. Then measure nDCG@k after reranking and latency: increase final k while the answer quality improves and the prompt still fits. Typical starting points are N of 20-50 and k of 3-8, but the curve on your data decides, not the typical value.",
            },
            {
                "q": "How do you evaluate a reranker honestly?",
                "a": "Hold out labelled queries with graded relevance, report recall@N for the first stage, then nDCG@k or MRR before and after reranking on the same shortlist. Report latency and cost alongside. Separate the stages so a gain cannot be attributed to the wrong one, and re-run after any chunking or embedding change.",
            },
            {
                "q": "When should you not rerank?",
                "a": "When the shortlist is already small and well ordered, when latency dominates the product, when the first stage's recall is poor (fix retrieval first), or when chunks are so bad that a reranker can only choose among broken fragments. Reranking is a precision tool, not a replacement for chunking, recall or a corpus that contains the answer.",
            },
            {
                "q": "How do you control reranking latency?",
                "a": "Batch the pairs, cap N, use a smaller distillation of the cross-encoder, cache by (query, content hash), run it only for queries where the first stage is uncertain, and set a timeout that falls back to first-stage order. Measure p95, not the mean, and remember that a reranker in the request path adds its latency to every query.",
            },
        ],
        "spoken_answer": (
            "Reranking is the precision stage of retrieval. The first stage - dense, BM25 or a "
            "fusion - is cheap and optimised for recall over a large corpus, so I take a generous "
            "shortlist of 20 to 50 and deduplicate it. The reranker is a cross-encoder that reads the "
            "query and each candidate together, which captures term interaction and proximity that "
            "independent embeddings miss, and I keep the top 3 to 8 for the prompt. The discipline is "
            "measurement: recall@N of the first stage first, because a reranker cannot recover a "
            "document that was never retrieved; then nDCG@k or MRR before and after; then latency at "
            "p95 and cost. In the demo, nDCG improves from 0.712 to 0.868 but not to 1.0 because one "
            "relevant document never made the shortlist - that is the honest result. I would not "
            "rerank everything, and I would fix chunking before swapping rerankers."
        ),
        "project_drill": [
            {
                "q": "app/pipeline.py _candidates orders by JobMatchScore.total_score desc with a limit, and verify_top only deep-verifies the top few. Why is that a two-stage retrieval design?",
                "a": "The cheap stage scores every active job and orders them; the expensive stage - fetching the real listing and verifying it - runs only on the top N. That is exactly recall first, precision later, and it exists for the same reason as a reranker: deep verification is too costly per document to run over the whole corpus. The shortlist size is the trade-off knob.",
            },
            {
                "q": "app/domain/scoring.py weights skills 30%, education 15%, experience 15%, projects 20%, location 10% and opportunity 10%, then eligibility can veto the result. How is that different from a reranker score?",
                "a": "It is an interpretable, deterministic blend with a hard gate, not a learned pairwise relevance score. The weights encode product policy, the eligibility gate encodes must-haves that a high total can never outrank, and every component is inspectable. A cross-encoder is more accurate on relevance but opaque and cannot express 'NOT ELIGIBLE regardless of score' - which is why the final decision mixes both kinds of signal.",
            },
            {
                "q": "app/domain/matching.py only asks the LLM to enrich a job when the description is longer than 200 characters and the daily budget is not exhausted. What is the reranking analogy?",
                "a": "The expensive per-item step is limited to cases where it can pay off, and a budget caps the total spend. It is the same reasoning as 'rerank the shortlist, not the corpus': run the costly model where the cheap signal says it matters, and keep a deterministic fallback for everything else. The difference is that this stage enriches features rather than ordering candidates.",
            },
            {
                "q": "app/coach/content/generative_ai.py's genai-reranking topic says 'retrieve 30 by embedding, rerank to 5'. What do the two numbers represent, and what would you measure before changing either?",
                "a": "30 is the shortlist N, the recall ceiling; 5 is the final k, the context budget. Before raising N, measure recall@30 - if it is already high, more candidates only add rerank cost. Before raising k, measure nDCG@k and answer quality: if the gain flattens, the extra chunks dilute the prompt. The topic's numbers are a starting point, not a law.",
            },
            {
                "q": "app/coach/content/mentor_code_apps.py's genai-reranking lab approximates a cross-encoder with term hits and adjacency. What does the approximation capture, and what does it deliberately miss?",
                "a": "It captures the joint reading idea - coverage of query terms plus adjacency - and shows why a shortlist can be reordered. It misses what a trained cross-encoder learns: synonymy, negation, phrase importance and domain relevance. That is fine for a lesson: the point is the pipeline shape and the measurement, not the stand-in's accuracy.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change QUERY to include 'retrieval generation' so d3 enters "
            "the shortlist, and predict nDCG before running. Finally set the shortlist to 2 and explain "
            "which document drops out and why the after-nDCG can rise even though a relevant document "
            "was lost."
        ),
        "common_errors": [
            "Reranking the whole corpus instead of a shortlist.",
            "Swapping rerankers when the first stage's recall is the actual problem.",
            "Evaluating only the final answer's fluency.",
            "Ignoring latency and cost added to every query.",
            "Letting boilerplate chunks win the cross-encoder score.",
            "Not deduplicating near-identical chunks before paying to rerank them.",
            "Assuming a better reranker compensates for bad chunking.",
            "Tuning N on the same queries used to report the gain.",
        ],
        "modifications": [
            "Report MRR in addition to nDCG and compare which is more sensitive to the top-1 flip.",
            "Add a cache keyed by (query, doc) and print the hit rate over repeated queries.",
            "Add a boilerplate chunk that contains every query term and watch it win - then dedupe or penalise length.",
            "Plot nDCG and simulated latency for N in 1..5 and choose N with a reason.",
        ],
        "challenge": (
            "Implement graded nDCG and a small labelled query set, then choose the shortlist size by "
            "plotting quality against simulated latency. Finally break the first stage on purpose "
            "(drop a relevant document) and show that no reranker setting can recover it."
        ),
        "interview": [
            {"q": "Explain two-stage retrieval and why reranking is not first-stage search.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you evaluate a reranker?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you choose the number of candidates to rerank?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "What does a cross-encoder capture that embeddings miss?", "company": "Zoho", "evidence": "COMMON PATTERN"},
            {"q": "How do you keep reranking within a latency budget?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
        ],
    },
}
