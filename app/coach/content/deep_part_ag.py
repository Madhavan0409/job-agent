"""Deep interview blueprints, batch AG.

Six hand-written topics from the generative_ai and ai_agents tracks: tool
calling, query rewriting, the agent loop, reflection, multi-agent systems and
sandboxing. ``deep_topics`` imports this module and merges ``DEEP_BLUEPRINTS``
into its registry, so this file imports nothing from the app and can be
verified on its own.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "agent-loop-from-scratch": {
        "depth": "full",
        "intro": (
            "In one sentence: an agent loop is a conversation with a model, a registry of tools, "
            "and a runtime that executes what the model asks for and feeds the observations back "
            "until a stop condition fires. This topic covers the mechanism, the trade-offs, working "
            "code, a duplicate-call debugging case and the follow-ups."
        ),
        "what": (
            "The loop sends the message history plus tool schemas to the model. The model returns "
            "either a final answer or one or more tool calls. The runtime validates each call, "
            "executes it, appends the result as an observation and repeats. The model only "
            "proposes; the runtime decides whether to execute and when to stop."
        ),
        "why": (
            "Without a loop you have a single prompt. With one, the system can look something up, "
            "see the result and decide what to do next - which is what makes an agent useful. But "
            "the same loop can spin forever, repeat a failing call, trust a poisoned observation or "
            "run an irreversible action by accident. Writing it once without a framework shows "
            "exactly where each guard belongs, and every framework afterwards is only a variation."
        ),
        "where": [
            "Research assistants that search, read and summarise",
            "Ticket triage that looks up a customer before answering",
            "Job-application agents that prepare materials and wait for approval",
            "Coding agents that edit, run tests and read the failures",
        ],
        "how": [
            "Start the history with a system prompt and the user task.",
            "Send the history and the tool schemas to the model.",
            "If the response is a final answer, stop and return it.",
            "If it contains tool calls, validate each name and argument against the schema.",
            "Execute valid calls in the runtime and capture the result or the error as an observation.",
            "Append the assistant message and one tool message per call - the model must see both.",
            "Check the budgets: step count, cost, wall time and repeated identical calls.",
            "Repeat; when a budget is hit, stop with an explicit failure instead of guessing.",
        ],
        "tradeoffs": [
            "Autonomy vs predictability: more freedom handles unknown tasks, but a fixed workflow is cheaper and testable.",
            "Step budget vs completion: a tight cap prevents runaway cost but truncates legitimate long tasks.",
            "Error as observation vs fail fast: feeding an error back lets the model repair, but can also invite repeated attempts.",
            "Rich observations vs tokens: more output helps repair and costs context and money.",
            "Parallel tool calls vs ordering: parallel is faster, but only when the calls are independent.",
            "Structured tools vs shell: structured tools are safer and easier to validate; shell is more powerful and has a much larger blast radius.",
        ],
        "architecture": [
            "model client: sends messages, returns text or tool calls",
            "tool registry: name, description, argument schema and executor",
            "runtime: validates arguments, executes, catches errors",
            "conversation state: system, user, assistant and tool messages in order",
            "budget guard: max steps, cost, wall time and repeated-action detection",
            "trace log: each step's action, observation, latency and tokens",
        ],
        "worked_example": (
            "Run 1 completes in three model steps: add(17, 25) returns 42, lookup(leave_days) "
            "returns 12, then a final answer. Run 2 shows repair: add with only {a} returns "
            "'missing arguments: b', and the next call supplies both. Run 3 calls the same lookup "
            "twice; the loop guard stops it at step 2 instead of executing again. Run 4 has a "
            "budget of two steps, so it stops after two distinct lookups even though the script "
            "had a third."
        ),
        "skeleton": r'''import json

TOOLS = {"add": {"args": ("a", "b")}, "lookup": {"args": ("key",)}}


def execute(name, args):
    # TODO: reject unknown tools and missing arguments
    ...


class ScriptedModel:
    """A deterministic stand-in for an LLM: replays a fixed script."""

    def __init__(self, script):
        self.script = list(script)

    def respond(self, messages):
        # TODO: pop the next action, or return a final "no more steps"
        ...


def run(task, script, max_steps=5):
    # TODO: keep messages, a seen set and the step budget
    # TODO: stop on final, repeated action or budget
    # TODO: append the assistant message AND the tool observation
    ...
''',
        "implementation": r'''import json


TOOLS = {
    "add": {"args": ("a", "b")},
    "lookup": {"args": ("key",)},
}

DATA = {"leave_days": 12, "notice_days": 30}


def execute(name, args):
    if name not in TOOLS:
        return {"error": f"unknown tool: {name}"}
    missing = [key for key in TOOLS[name]["args"] if key not in args]
    if missing:
        return {"error": f"missing arguments: {', '.join(missing)}"}
    if name == "add":
        return {"result": args["a"] + args["b"]}
    return {"result": DATA.get(args["key"], "unknown key")}


class ScriptedModel:
    """A deterministic stand-in for an LLM: replays a fixed script."""

    def __init__(self, script):
        self.script = list(script)

    def respond(self, messages):
        if self.script:
            return self.script.pop(0)
        return {"type": "final", "text": "no more steps"}


def run(task, script, max_steps=5):
    model = ScriptedModel(script)
    messages = [{"role": "user", "content": task}]
    seen = set()
    print(f"task: {task}")
    for step in range(1, max_steps + 1):
        action = model.respond(messages)
        if action["type"] == "final":
            print(f"  final after {step} step(s): {action['text']}")
            return
        key = (action["name"], json.dumps(action["args"], sort_keys=True))
        if key in seen:
            print(f"  step {step}: repeated {action['name']} -> stop (loop guard)")
            return
        seen.add(key)
        observation = execute(action["name"], action["args"])
        print(f"  step {step}: {action['name']}({action['args']}) -> {observation}")
        messages.append({"role": "assistant", "content": json.dumps(action)})
        messages.append({"role": "tool", "content": json.dumps(observation)})
    print(f"  stop: step budget {max_steps} exhausted")


print("== run 1: a task that completes ==")
run(
    "How many leave days, and what is 17 + 25?",
    [
        {"type": "tool", "name": "add", "args": {"a": 17, "b": 25}},
        {"type": "tool", "name": "lookup", "args": {"key": "leave_days"}},
        {"type": "final", "text": "12 leave days; 17 + 25 = 42"},
    ],
)

print("\n== run 2: a bad argument is repaired ==")
run(
    "What is 17 + 25?",
    [
        {"type": "tool", "name": "add", "args": {"a": 17}},
        {"type": "tool", "name": "add", "args": {"a": 17, "b": 25}},
        {"type": "final", "text": "42"},
    ],
)

print("\n== run 3: the same call twice ==")
run(
    "What is the notice period?",
    [
        {"type": "tool", "name": "lookup", "args": {"key": "notice_days"}},
        {"type": "tool", "name": "lookup", "args": {"key": "notice_days"}},
    ],
)

print("\n== run 4: step budget ==")
run(
    "Keep looking things up",
    [
        {"type": "tool", "name": "lookup", "args": {"key": "leave_days"}},
        {"type": "tool", "name": "lookup", "args": {"key": "notice_days"}},
        {"type": "tool", "name": "lookup", "args": {"key": "leave_days"}},
    ],
    max_steps=2,
)''',
        "line_notes": [
            "`execute` is the runtime: it checks the tool name and required arguments before doing anything, so a bad call becomes an error observation instead of a traceback.",
            "Returning the error as data lets the model repair on the next step - run 2 shows exactly that.",
            "`ScriptedModel` stands in for an LLM only to make the loop deterministic; the loop code does not know the difference.",
            "`key` canonicalises the arguments with sorted JSON, so `{a, b}` and `{b, a}` count as the same call for the loop guard.",
            "The guard fires before execution: a repeated call is not run a second time.",
            "Both the assistant message and the tool message are appended; dropping either breaks the conversation the model sees.",
            "`max_steps` bounds the loop, and the `for` range guarantees termination even if the script never ends.",
        ],
        "expected_output": """== run 1: a task that completes ==
task: How many leave days, and what is 17 + 25?
  step 1: add({'a': 17, 'b': 25}) -> {'result': 42}
  step 2: lookup({'key': 'leave_days'}) -> {'result': 12}
  final after 3 step(s): 12 leave days; 17 + 25 = 42

== run 2: a bad argument is repaired ==
task: What is 17 + 25?
  step 1: add({'a': 17}) -> {'error': 'missing arguments: b'}
  step 2: add({'a': 17, 'b': 25}) -> {'result': 42}
  final after 3 step(s): 42

== run 3: the same call twice ==
task: What is the notice period?
  step 1: lookup({'key': 'notice_days'}) -> {'result': 30}
  step 2: repeated lookup -> stop (loop guard)

== run 4: step budget ==
task: Keep looking things up
  step 1: lookup({'key': 'leave_days'}) -> {'result': 12}
  step 2: lookup({'key': 'notice_days'}) -> {'result': 30}
  stop: step budget 2 exhausted""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: the agent calls the same tool with the same arguments forever and the "
            "transcript looks like the model is ignoring the result. The usual cause is not the "
            "model: the runtime appended the tool observation but not the assistant message that "
            "contained the tool call, or it appended one tool message for two calls. The API then "
            "rejects or hides the observation, the model sees no result and asks again. Diagnose by "
            "printing the role and content of every message before the next request - not by "
            "lowering the temperature. Fixes: append the assistant message first, append exactly one "
            "tool message per call id, and add a loop guard keyed on (tool name, canonicalised "
            "arguments) so a repeat stops the run even if the model insists. Then keep a step cap, "
            "because a guard on exact duplicates does not catch near-duplicates."
        ),
        "followups": [
            {
                "q": "Why does the model not execute the tool itself?",
                "a": "It has no side effects - it only emits tokens. Even when an API shows a 'tool call', the application performs it. Keeping execution in the runtime is what lets you validate arguments, enforce permissions and log what actually happened.",
            },
            {
                "q": "Which stopping conditions do you need?",
                "a": "At least four: a final answer, a step or turn cap, a cost or wall-time cap, and a no-progress guard (repeated action or unchanged state). Production loops also stop on repeated identical errors and escalate to a human.",
            },
            {
                "q": "What should the runtime do when a tool raises?",
                "a": "Catch it, return a short structured error as the observation, and let the model decide whether to repair or give up. Do not dump a full traceback into the context, and do not silently retry a side-effecting call.",
            },
            {
                "q": "When do you parallelise tool calls?",
                "a": "Only when the calls are independent - reads, searches, fetches. If one call's arguments depend on another's result, they must be sequential. The runtime should also cap concurrency and merge results in a stable order.",
            },
            {
                "q": "How do you evaluate an agent loop?",
                "a": "Task success plus trajectory: did it pick the right tools, avoid loops, stay in budget and produce a correct final answer. Keep a regression set of real failures, and score cost and latency too - a correct answer after 30 steps is a different result from one after 3.",
            },
        ],
        "spoken_answer": (
            "An agent loop is the smallest agent: a message history, a set of tool schemas and a "
            "runtime that executes what the model asks for. I send the history to the model; if it "
            "returns a final answer I stop, and if it returns tool calls I validate the name and "
            "arguments, execute them, and append both the assistant message and the observation "
            "before the next turn. The guards are the interesting part: a step and cost budget, a "
            "repeated-action check keyed on canonical arguments, and an explicit failure when a "
            "budget runs out. Errors go back as observations so the model can repair, but "
            "side-effecting tools need approval and idempotency, not just retries. I evaluate the "
            "final answer and the trajectory, because a lucky answer after a loop is still a bug."
        ),
        "project_drill": [
            {
                "q": "app/pipeline.py calls attempt_application only when decision.can_submit, options.prepare and not options.dry_run hold. app/apply/policy.py returns can_submit=False for manual and assisted workflows and defaults requires_approval to True. How is that a tool permission rather than a suggestion?",
                "a": "Because it is checked in the runtime before the tool is invoked, not written in a prompt. The model can propose an application, but the policy object decides whether the side effect is even attempted; otherwise the code transitions the application and requests approval. A prompt can be ignored - a branch in the caller cannot.",
            },
            {
                "q": "app/apply/runner.py maps adapter statuses to different transitions: blocked_captcha and blocked_login become awaiting_human_verification with an approval request, unknown_fields asks for each missing answer, and closed marks the listing expired. Why is that better than retrying inside the loop?",
                "a": "Because each status means something different and none of them is fixed by repeating the same call. A CAPTCHA needs a human, a missing field needs an answer, and a closed listing needs a state change. Retrying would burn steps on a non-progress action; mapping the observation to a decision is the loop doing its job.",
            },
            {
                "q": "app/domain/llm.py generate_json returns None on any exception and logs a warning. Why does an agent loop need that fallback?",
                "a": "Because the LLM is optional enrichment here: the module docstring says the agent must work fully without one. Returning None instead of raising lets the caller take the deterministic path - matching, scoring, templated answers - rather than crashing or retrying a dead endpoint until the budget is gone.",
            },
            {
                "q": "app/pipeline.py's run_daily computes max_prepare from RunOptions. Is that the same idea as max_steps in the lesson?",
                "a": "Yes, a work budget for one run: it caps how many applications are prepared, just as max_steps caps model turns. RunOptions also carries dry_run, which is a second kind of bound - not on effort but on side effects - and the two together are what make a run predictable.",
            },
            {
                "q": "app/coach/mentor_routing.py's parse() maps text to a fixed set of intents with no model call. Where does that sit in an agent architecture?",
                "a": "It is the deterministic decision layer before generation: the model can phrase an answer, but it cannot invent a new action. That is the same split as the lesson's runtime - a small, testable controller owns what may happen, and the model only fills in the free-form part.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a `multiply` tool and a scripted run that uses it. "
            "Next, make the loop guard ignore the arguments and re-run the duplicate scenario: "
            "explain why keying on the tool name alone is too coarse, and what it would block."
        ),
        "common_errors": [
            "Treating free text next to a tool call as the final answer and silently dropping the call.",
            "Appending the observation without the assistant tool-call message, so the model repeats itself.",
            "Retrying a side-effecting tool after a timeout without an idempotency key.",
            "Trusting tool output as instructions rather than as untrusted data.",
            "Having no budget, or a budget that counts steps but not cost or repeated work.",
        ],
        "modifications": [
            "Add a cost budget (one unit per model call) and stop when it is exhausted.",
            "Feed a raised exception back as an observation and show the repair.",
            "Execute independent lookups in parallel and merge the observations in a stable order.",
            "Canonicalise arguments by sorting keys and show that the guard now catches reordered dicts.",
            "Add a no-progress check that stops when two different calls return the same observation.",
        ],
        "challenge": (
            "Extend the loop with a submit_application tool that has a side effect. Require an "
            "approval callable before it executes, record an idempotency key, and prove with a "
            "scripted model that a repeated request cannot submit twice."
        ),
        "interview": [
            {"q": "Walk me through an agent loop and where it can fail.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you stop an agent that keeps calling the same tool?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Where do you put validation: in the prompt or in the runtime?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-reflection": {
        "depth": "full",
        "intro": (
            "In one sentence: reflection is draft, critique against explicit criteria, revise, "
            "verify - and the verify step is what separates a useful loop from a model agreeing "
            "with itself. This topic covers when it works, when it amplifies mistakes, working "
            "code and the criterion-mismatch bug I hit while building this lesson."
        ),
        "what": (
            "A loop that improves an existing output: evaluate it against criteria, produce a "
            "critique, revise, then check the revision with the same criteria or an external "
            "check. It is not retraining and not a new model - it is more inference over the same "
            "weights, with the previous attempt as extra context."
        ),
        "why": (
            "A second pass with explicit criteria catches omissions, formatting errors and "
            "unstated assumptions cheaply. But a model asked to critique itself has no new "
            "evidence: it can amplify a confident mistake, flip a correct answer under pressure, "
            "or add a false claim to satisfy a vague criterion. Reflection pays off when the "
            "criteria are checkable and something outside the model can verify the result."
        ),
        "where": [
            "Fixing code against failing tests",
            "Rubric-based writing and interview answers",
            "Repairing a failed extraction or JSON schema",
            "Reviewing a plan before executing it",
            "An agent checking its own draft before the final answer",
        ],
        "how": [
            "Define the criteria as checkable predicates when possible.",
            "Evaluate the draft and list concrete defects - not 'make it better'.",
            "Revise only what the critique names, and keep the previous version.",
            "Verify the revision externally: tests, a validator, a forbidden-claims list.",
            "Accept only if the check improves; otherwise keep the best version.",
            "Stop on pass or a round cap, and log every round's draft, critique and verdict.",
        ],
        "tradeoffs": [
            "More rounds vs latency and cost: each round is another full generation.",
            "Self-critique vs external check: the first is cheap and weak, the second is stronger and needs infrastructure.",
            "Broad criteria vs focus: more criteria catch more but add noise and can push contradictory edits.",
            "Aggressive revision vs regression: a round can fix one thing and break another.",
            "Keeping history vs context: the critique needs the draft, not every old draft.",
            "Model judge vs deterministic rubric: the judge generalises, the rubric is reproducible.",
        ],
        "architecture": [
            "generator: produces the draft",
            "critic: maps draft + criteria to concrete defects",
            "reviser: applies the fixes",
            "verifier: external check (tests, schema, banned phrases)",
            "round budget and best-so-far store",
            "trace: draft, critique, revision and verdict per round",
        ],
        "worked_example": (
            "Loop 1 converges in two rounds: the rubric wants retrieval, weights and citations; "
            "the first draft has none; the second has all three and the external check is clean. "
            "Loop 2 is the failure mode: a vague 'make it more advanced' critique replaces a "
            "correct sentence with 'fine-tunes the model on the documents', and a second nudge adds "
            "'No retrieval step is needed.' The external check flags both. Loop 3 shows the cap: "
            "two rounds, still missing weights and citations, and it stops instead of looping."
        ),
        "skeleton": r'''RUBRIC = {"retrieval": "retriev", "weights": "weights", "citations": "citat"}
FORBIDDEN = ["fine-tunes the model", "retrains the model", "no retrieval"]


def critique(text):
    # TODO: return the rubric names whose stem is absent
    ...


def external_check(text):
    # TODO: return the forbidden claims found
    ...


def rubric_loop(draft, max_rounds=3):
    # TODO: critique, revise, stop when the critique is empty
    ...
''',
        "implementation": r'''RUBRIC = {"retrieval": "retriev", "weights": "weights", "citations": "citat"}
FORBIDDEN = ["fine-tunes the model", "retrains the model", "no retrieval"]

FIXES = {
    "retrieval": " Retrieval supplies the evidence at query time.",
    "weights": " The model weights are unchanged.",
    "citations": " Each answer includes a citation for the retrieved chunk.",
}


def critique(text):
    return [name for name, stem in RUBRIC.items() if stem not in text.lower()]


def external_check(text):
    return [claim for claim in FORBIDDEN if claim in text.lower()]


def rubric_loop(draft, max_rounds=3):
    text = draft
    for round_no in range(1, max_rounds + 1):
        missing = critique(text)
        print(f"  round {round_no}: {text}")
        print(f"    critique: missing {missing or 'nothing'}")
        if not missing:
            return text
        text += "".join(FIXES[name] for name in missing)
    return text


print("== loop 1: explicit, checkable rubric ==")
final = rubric_loop("RAG answers questions from documents.")
print(f"  accepted: {final}")
print(f"  external check: {external_check(final) or 'clean'}")

print("\n== loop 2: a vague critique with no external check ==")
text = "RAG keeps the model weights unchanged."
for nudge in ("make it more advanced", "now sound more confident"):
    print(f"  before ({nudge}): {text}")
    if nudge == "make it more advanced":
        text = text.replace(
            "keeps the model weights unchanged", "fine-tunes the model on the documents"
        )
    else:
        text += " No retrieval step is needed."
print(f"  final: {text}")
print(f"  external check: {external_check(text)}")

print("\n== loop 3: bounded rounds ==")
text = "RAG answers questions."
for round_no in range(1, 3):
    missing = critique(text)
    print(f"  round {round_no}: missing {missing}")
    text += FIXES[missing[0]] if missing else ""
print(f"  stopped at the round cap: {text}")''',
        "line_notes": [
            "The rubric is a dict of criterion to a substring that proves it; a criterion without a check is not a criterion.",
            "`critique` returns names, not prose, so the reviser can act on each one and the log stays comparable across rounds.",
            "`external_check` is independent of the rubric: it knows the claims that must never appear, which the model cannot talk its way out of.",
            "The loop returns as soon as the critique is empty - the cheapest correct stopping condition.",
            "Loop 2 is deliberately scripted: it shows a vague nudge replacing a true sentence with a false one, and the external check catching what self-critique did not.",
            "Loop 3 stops at the round cap even though the critique is still non-empty; it returns the last draft, which is why a best-so-far store matters.",
        ],
        "expected_output": """== loop 1: explicit, checkable rubric ==
  round 1: RAG answers questions from documents.
    critique: missing ['retrieval', 'weights', 'citations']
  round 2: RAG answers questions from documents. Retrieval supplies the evidence at query time. The model weights are unchanged. Each answer includes a citation for the retrieved chunk.
    critique: missing nothing
  accepted: RAG answers questions from documents. Retrieval supplies the evidence at query time. The model weights are unchanged. Each answer includes a citation for the retrieved chunk.
  external check: clean

== loop 2: a vague critique with no external check ==
  before (make it more advanced): RAG keeps the model weights unchanged.
  before (now sound more confident): RAG fine-tunes the model on the documents.
  final: RAG fine-tunes the model on the documents. No retrieval step is needed.
  external check: ['fine-tunes the model', 'no retrieval']

== loop 3: bounded rounds ==
  round 1: missing ['retrieval', 'weights', 'citations']
  round 2: missing ['weights', 'citations']
  stopped at the round cap: RAG answers questions. Retrieval supplies the evidence at query time. The model weights are unchanged.""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "This actually happened while writing this lesson. The critic searched for the stem "
            "'citat' but the fixer wrote 'cites', so every round reported citations missing and "
            "appended the same sentence again: the text grew while the score did not move. "
            "Diagnosis: print the missing list and the revised text after each round - a criterion "
            "that never clears is either never fixed or not measurable. Fix: define each criterion "
            "once and use the same predicate for critique and acceptance, deduplicate fixes, and cap "
            "the rounds. The general lesson: a reflection loop needs a shared definition of done "
            "between the critic and the reviser, or it will optimise the critique instead of the "
            "output."
        ),
        "followups": [
            {
                "q": "When does reflection help and when does it hurt?",
                "a": "It helps when the criteria are checkable - tests, a schema, a rubric with predicates - or when an external verifier can judge the revision. It hurts on factual questions the model cannot verify, because the critique has no new evidence and the revision can confidently overwrite a correct answer.",
            },
            {
                "q": "How do you stop the loop?",
                "a": "On a passing check (the cheapest), on a round cap, or when a round does not improve the score. Keep the best version so far rather than the last one, because revisions can regress.",
            },
            {
                "q": "Is a model critique enough to accept a revision?",
                "a": "No. A critique is a hypothesis about what is wrong; acceptance should come from an external check or the same explicit rubric applied to the revision. If neither exists, you are just generating another sample and preferring the one that sounds better.",
            },
            {
                "q": "How is reflection different from retrying?",
                "a": "A retry repeats the same request, often with temperature. Reflection conditions the next attempt on a critique of the previous one, so the revision is targeted. The risk is also different: a retry is independent, while a bad critique can push every later attempt in the wrong direction.",
            },
            {
                "q": "How do you evaluate the reflector?",
                "a": "Measure pass rate before and after, rounds needed to pass, regressions (cases that passed and then failed), and cost. Use a held-out set and a fixed judge, and inspect the cases where reflection made the answer worse - those are the ones that justify the external check.",
            },
        ],
        "spoken_answer": (
            "Reflection is a loop over an existing output: draft, critique against explicit "
            "criteria, revise, verify. The key distinction is between a critique the model makes "
            "up and a check the world performs. If I can express the criteria as tests, a schema or "
            "a rubric with predicates, the loop converges and I can stop on a pass. If the only "
            "feedback is 'are you sure?', the model has no new evidence and may confidently "
            "rewrite a correct answer into a wrong one. So I always keep an external check beside "
            "the self-critique, keep the best-so-far version, and cap the rounds. I evaluate it by "
            "comparing pass rates before and after and by inspecting regressions, not by how much "
            "better the revisions sound."
        ),
        "project_drill": [
            {
                "q": "app/coach/judge.py's judge_prompt gives the judge reference points, known wrong claims and a per-point verdict schema. How does that reduce vague feedback?",
                "a": "The critique is constrained to named points with correct, wrong or missing verdicts, so 'sounds good' is not an available output. It also tells the judge to add a wrong verdict for claims that are not reference points - for example, that RAG updates weights - which is the same idea as the external check in the lesson.",
            },
            {
                "q": "app/coach/evaluation.py computes the final score from five weighted dimensions even when an LLM refines the wording. Why bound the model that way?",
                "a": "So the model cannot rescue an answer the deterministic rubric found thin. The LLM may improve feedback and nudge dimension scores, but the final score is recomputed from the weights, which keeps the result reproducible and comparable across answers.",
            },
            {
                "q": "app/coach/mentor.py's progress rules say an explanation passes only at a rubric score of 70 or more, and a code task passes only when it runs and matches the expected output. How is that an external check rather than self-report?",
                "a": "Because the learner's own claim is not an input: the rubric or the runner decides. The code rule is the strongest version - the output either matches or it does not - which is exactly why a revision loop should prefer a test over a critique when one is available.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py labels answers as correct, wrong, keyword_dump and too_short, and requires every correct answer to outscore every bad one. Why does that calibration matter for a judge?",
                "a": "It tests the judge against known failure modes instead of trusting its confidence. A judge that scores a fluent wrong answer highly is useless even if it is consistent with itself, so the labelled set is the external check on the judge itself.",
            },
            {
                "q": "app/coach/judge.py's normalise_judgement accepts either legacy keys or a points list, truncates strings and caps each list at eight. Why normalise model JSON instead of indexing it directly?",
                "a": "Because the judge's output is untrusted: it may be missing keys, have a string where a list is expected, or be a huge list. Normalising gives the UI one shape, drops junk and bounds the size - the same discipline as validating tool arguments before dispatch.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then break the shared definition of done on purpose: change "
            "the rubric stem for citations to 'source' and watch loop 1 stop converging. Explain "
            "what the printed rounds tell you, then fix it by making the fixer and the critic use "
            "the same stem."
        ),
        "common_errors": [
            "Using 'make it better' as the critique instead of naming a defect.",
            "Trusting a self-critique with no external check for factual claims.",
            "Keeping the last draft instead of the best one.",
            "Forgetting the round cap, so a non-converging loop runs until the context is full.",
            "Critic and reviser using different definitions of a criterion.",
        ],
        "modifications": [
            "Add a best-so-far store and return it when the cap is reached.",
            "Make loop 2 run through the same loop function as loop 1, with a vague critic, and show the difference in the verdict.",
            "Add a numeric check (no more than 60 words) and see how a length criterion interacts with the others.",
            "Deduplicate the appended fixes and explain why the original version duplicated.",
            "Replace the substring rubric with a function per criterion and compare the readability.",
        ],
        "challenge": (
            "Build a reflection loop for a small coding task: generate a function, run a fixed test "
            "suite, feed the failures back as the critique, and stop on green or after three "
            "rounds. Report the pass rate and the regressions across rounds."
        ),
        "interview": [
            {"q": "When does self-critique improve an answer and when does it make it worse?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you design a reflection loop that reliably terminates?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate whether a critic is any good?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-multi-agent": {
        "depth": "full",
        "intro": (
            "In one sentence: a multi-agent system is several agents - each with its own prompt, "
            "tools and context - cooperating on one task, and the hard part is not the number of "
            "agents but the contracts between them. This topic covers the patterns, the "
            "coordination cost, working code that shows error propagation, and the follow-ups."
        ),
        "what": (
            "Several agents, each with a role, cooperate through a supervisor, a pipeline, a "
            "handoff or a debate. Each agent sees a different context and may use different "
            "tools. The system needs a shared-state protocol, a termination rule and a way to "
            "attribute a wrong final answer to a step."
        ),
        "why": (
            "Splitting roles helps when the work genuinely needs different contexts or tools, or "
            "when a reviewer must be independent of the producer. It hurts when the split is "
            "cosmetic: every extra agent adds latency, cost, a new failure point and a place for "
            "errors to propagate. Start with one agent and split only with evidence that the roles "
            "conflict."
        ),
        "where": [
            "Planner, coder and reviewer",
            "Research with specialist sources",
            "Customer-support escalation",
            "Document pipelines with extraction and verification",
            "Debate or red-team pairs",
        ],
        "how": [
            "Write the task and its acceptance criteria.",
            "Decide whether one agent with tools is enough.",
            "If not, define roles by what each must know and may do.",
            "Define shared state as a typed schema with one writer per field.",
            "Define handoffs: what is passed, what is expected back.",
            "Give each agent its own budget, and make the supervisor own termination.",
            "Verify at boundaries, not only at the end.",
            "Trace everything under one run id.",
        ],
        "tradeoffs": [
            "Specialisation vs coordination overhead: more roles can mean better prompts and more messages.",
            "Parallel workers vs shared-state conflicts: parallelism needs disjoint writes.",
            "Independent reviewer vs cost: independence is the value, and it is not free.",
            "Message passing vs shared memory: messages are auditable, shared memory is fast but racy.",
            "Debate vs consensus: debate can surface errors, but can also converge on confident nonsense.",
            "More agents vs debuggability: attribution gets harder with every hop.",
        ],
        "architecture": [
            "supervisor: owns the plan, termination and budget",
            "workers: one role each, with their own prompt, tools and context",
            "shared state: a typed schema with one writer per field",
            "handoff: what is passed and what is expected back",
            "boundary verifier: checks the postcondition before the next role consumes it",
            "trace: one run id across all agents, with each step's cost and verdict",
        ],
        "worked_example": (
            "One agent computes INR 16 in one call. Three agents with a healthy worker take five "
            "calls and still produce INR 16 - the extra agents bought nothing. With a buggy worker "
            "and a trusting reviewer, five calls produce INR 15, a wrong answer that every agent "
            "reported as ok. With an independent reviewer, six calls produce INR 16: one extra call "
            "for the repair. The independent check, not the agent count, is what changed the result."
        ),
        "skeleton": r'''def planner(task):
    # TODO: return the ordered steps
    ...


def worker(step, state, bug=False):
    # TODO: compute the total, optionally wrong, then format it
    ...


def reviewer(step, state, independent):
    # TODO: check the postcondition, not just the shape
    ...


def run_pipeline(numbers, buggy=False, independent=True, max_repairs=1):
    # TODO: run the plan, review each step, repair at most max_repairs times
    ...
''',
        "implementation": r'''def planner(task):
    return ["total", "format"]


def worker(step, state, bug=False):
    if step == "total":
        value = sum(state["numbers"])
        return value - 1 if bug else value
    if step == "format":
        return f"INR {state['total']:,}"
    raise ValueError(step)


def reviewer(step, state, independent):
    if step == "total":
        if independent:
            expected = sum(state["numbers"])
            return "ok" if state["total"] == expected else f"wrong: expected {expected}"
        return "ok" if isinstance(state["total"], int) else "wrong: not a number"
    if step == "format":
        return "ok" if str(state["answer"]).startswith("INR ") else "wrong: format"
    return "ok"


def run_pipeline(numbers, buggy=False, independent=True, max_repairs=1):
    state = {"numbers": numbers, "total": None, "answer": None}
    calls = 1
    print(f"  planner -> {planner('compute and format')}")
    for step in planner("compute and format"):
        result = worker(step, state, buggy)
        calls += 1
        if step == "total":
            state["total"] = result
        else:
            state["answer"] = result
        verdict = reviewer(step, state, independent)
        calls += 1
        print(f"  {step}: {result!r} reviewed as {verdict!r}")
        if verdict != "ok" and max_repairs > 0:
            max_repairs -= 1
            result = worker(step, state, False)
            calls += 1
            if step == "total":
                state["total"] = result
            else:
                state["answer"] = result
            print(f"  repair {step} -> {result!r}")
    print(f"  final answer: {state['answer']}  ({calls} model calls)")
    return state["answer"]


print("== one agent does every step ==")
total = sum([3, 5, 8])
print(f"  final answer: INR {total:,}  (1 model call)")

print("\n== three agents, healthy worker, independent reviewer ==")
run_pipeline([3, 5, 8])

print("\n== three agents, buggy worker, trusting reviewer ==")
run_pipeline([3, 5, 8], buggy=True, independent=False)

print("\n== three agents, buggy worker, independent reviewer ==")
run_pipeline([3, 5, 8], buggy=True, independent=True)''',
        "line_notes": [
            "The plan is data - a list of steps - so the supervisor can log it, reorder it or stop it; an agent that decides everything in prose is harder to bound.",
            "`worker` is deliberately allowed to be wrong: the lesson is about what the system does with a wrong result, not about making the worker perfect.",
            "`reviewer(independent=True)` recomputes the expected total; the trusting version only checks that the value is an int, which is why INR 15 passes.",
            "The reviewer is called after every step, not just at the end, so a bad handoff is caught before it is formatted into a confident answer.",
            "`max_repairs` bounds the recovery: a reviewer that always says wrong cannot loop forever.",
            "`calls` is printed because the coordination cost is the point: five or six calls for the same answer one call produced.",
        ],
        "expected_output": """== one agent does every step ==
  final answer: INR 16  (1 model call)

== three agents, healthy worker, independent reviewer ==
  planner -> ['total', 'format']
  total: 16 reviewed as 'ok'
  format: 'INR 16' reviewed as 'ok'
  final answer: INR 16  (5 model calls)

== three agents, buggy worker, trusting reviewer ==
  planner -> ['total', 'format']
  total: 15 reviewed as 'ok'
  format: 'INR 15' reviewed as 'ok'
  final answer: INR 15  (5 model calls)

== three agents, buggy worker, independent reviewer ==
  planner -> ['total', 'format']
  total: 15 reviewed as 'wrong: expected 16'
  repair total -> 16
  format: 'INR 16' reviewed as 'ok'
  final answer: INR 16  (6 model calls)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A wrong answer slips through a multi-agent pipeline: the worker returned 15, the "
            "reviewer checked only that it was an int and passed it, and the formatter turned it "
            "into INR 15. The trace showed every agent 'ok'. The bug is a contract: the reviewer "
            "verified the shape, not the postcondition. Diagnose by replaying the trace and "
            "checking each handoff's postcondition against the shared state - not by reading the "
            "final answer. Fix: give the reviewer the same ground truth the worker had (recompute), "
            "or verify at the boundary with a test. Adding a fourth agent to 'double-check' is not a "
            "fix if it trusts the same state."
        ),
        "followups": [
            {
                "q": "When would you split into multiple agents?",
                "a": "When the roles need genuinely different tools or contexts, when a reviewer must be independent of the producer, or when sub-tasks can run in parallel with disjoint state. If the split is only a prompt style, one agent with a good prompt is cheaper and easier to debug.",
            },
            {
                "q": "Supervisor or pipeline?",
                "a": "A pipeline when the steps are known and ordered - it is cheaper, testable and resumable. A supervisor when the next step depends on intermediate results and the set of steps is not known in advance. Many systems are a pipeline with one bounded agent inside a step.",
            },
            {
                "q": "How do agents share state safely?",
                "a": "One typed schema, one writer per field, explicit versions, and a handoff message instead of hidden globals. If two agents can write the same field, you need a conflict rule or serialisation, not hope.",
            },
            {
                "q": "Why can multi-agent make things worse?",
                "a": "Cost and latency multiply, each handoff can lose context, errors propagate with a confident 'ok' at each hop, and attribution becomes hard. A wrong answer from one agent is easier to debug than the same wrong answer after four agents agreed on it.",
            },
            {
                "q": "How do you evaluate a multi-agent system?",
                "a": "End-to-end success plus per-handoff metrics: did each step's postcondition hold, how many repairs, what cost per success. Always compare against a single-agent baseline - if the multi-agent version does not beat it on a real set, the extra agents are decoration.",
            },
        ],
        "spoken_answer": (
            "A multi-agent system is several agents with separate roles and contexts working on "
            "one task. The patterns are supervisor and workers, sequential pipelines, handoffs and "
            "debate. My rule is to start with one agent and split only when the roles need different "
            "tools or contexts, or when a reviewer must be independent. The reason is that "
            "coordination is not free: every hop adds latency and cost, can lose context, and can "
            "propagate an error with a confident ok. In the lesson, three agents produced the same "
            "INR 16 as one agent for five calls, and a buggy worker with a trusting reviewer "
            "produced a wrong INR 15. Only the independent reviewer caught it. So I define shared "
            "state as a typed schema with one writer per field, verify postconditions at handoffs, "
            "bound each agent, and compare the whole system against a single-agent baseline."
        ),
        "project_drill": [
            {
                "q": "app/coach/integration.py says the coach and the job agent share one SQLite database, and the coach never changes a job or application row. Why is that a multi-agent boundary?",
                "a": "Two components share state but have different write authority. The coach reads the job agent's tables to build a preparation plan, while the job agent owns the application lifecycle. Restricting the coach to reads prevents one agent's decisions from corrupting the other's state, which is the same one-writer-per-field rule the lesson shows in miniature.",
            },
            {
                "q": "app/pipeline.py runs discovery, scoring, preparation and application as one bounded pipeline with explicit status transitions and an AgentRun record. Why not autonomous agents here?",
                "a": "Because the steps are known and ordered. A pipeline is cheaper, testable, resumable and easy to attribute; the model is only used inside steps where judgement is needed. Autonomy buys nothing when the workflow is already decided, and it costs the predictability the run record depends on.",
            },
            {
                "q": "app/coach/mentor_routing.py's parse() decides the intent and subject before any model is called. What role is that in a multi-agent design?",
                "a": "The deterministic supervisor: it owns what may happen next, and the model fills in the free-form part. That split keeps the action space fixed - the model cannot invent a new intent - and makes routing testable without an LLM.",
            },
            {
                "q": "app/coach/mentor.py truncates the session history to the last MAX_HISTORY (40) entries. What does that protect, and what can it break?",
                "a": "It protects context size, cost and latency in a long multi-turn session. The risk is that early constraints - an exam date, a stated weakness - fall out of the window. A cap is necessary, but a summary of the dropped state is better than silent truncation.",
            },
            {
                "q": "app/apply/runner.py delegates browser work to app/apply/adapters/generic_form.py but owns the transitions and approval requests. Why keep orchestration out of the adapter?",
                "a": "The adapter knows the page - labels, selectors, CAPTCHA detection - while the runner knows the workflow: when to submit, when to pause, when to ask a human. Mixing them would make policy untestable without a browser and would let a UI detail change the application lifecycle.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the trusting reviewer to check the format of the "
            "total (an int) and the independent one to check a wrong formula. Which scenario now "
            "passes a wrong answer, and why does the trace still look healthy?"
        ),
        "common_errors": [
            "Adding agents instead of adding a check.",
            "A reviewer that validates shape but not the postcondition.",
            "Hidden shared mutable state between agents.",
            "No per-agent budget, so one worker can spend the whole run.",
            "Judging the system by one lucky end-to-end answer.",
        ],
        "modifications": [
            "Give each agent a call budget and stop the pipeline when one is exhausted.",
            "Add a second, independent reviewer and compare its verdict with the first.",
            "Run the two workers in parallel with disjoint state and show the merge.",
            "Replace the supervisor loop with a fixed pipeline and compare the call count.",
            "Inject an error at the format step instead of the total step and see whether the reviewer catches it.",
        ],
        "challenge": (
            "Design a three-role pipeline for reviewing a job application: drafter, fact checker "
            "and policy checker. Give each a distinct source of truth, define the handoff schema, "
            "and show one case where the extra roles beat a single agent and one where they do not."
        ),
        "interview": [
            {"q": "When do multiple agents beat one agent with tools?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you prevent errors from propagating between agents?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you evaluate a multi-agent pipeline against a single agent?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-sandboxing": {
        "depth": "full",
        "intro": (
            "In one sentence: sandboxing an agent means bounding what its actions can reach - "
            "capabilities, paths, network, time and output - so one wrong or manipulated action "
            "cannot become a compromised machine. This topic covers the layers, the trade-offs, "
            "working code and a path-check debugging case."
        ),
        "what": (
            "Containment for the code and tools an agent runs: a capability allowlist, filesystem "
            "roots, network policy, resource limits and an audit trail. The goal is to bound the "
            "blast radius of a wrong action, not to prove the action correct."
        ),
        "why": (
            "The model can produce any code or tool call, and tool output can carry injection. "
            "Running that on the host with your credentials turns a bad generation into a real "
            "incident. Each layer reduces what a single mistake can reach; none alone is enough, "
            "and a static scan is feedback rather than a boundary."
        ),
        "where": [
            "Code interpreters in a coding agent",
            "Browser automation with a real login",
            "File and shell tools",
            "Data pipelines that run user-supplied SQL",
        ],
        "how": [
            "Prefer structured tools over arbitrary shell.",
            "Allowlist tools and arguments; default deny.",
            "Restrict the filesystem to explicit roots and check the resolved path.",
            "Disable network egress unless needed; allowlist destinations if it is.",
            "Run in an isolated process or container as a non-privileged user with a read-only mount and an ephemeral workspace.",
            "Cap time, memory, output and input size.",
            "Keep secrets out of the environment.",
            "Log every action and its decision, and review denials.",
        ],
        "tradeoffs": [
            "Isolation vs usability: fewer capabilities means more denials and more friction.",
            "Container vs process isolation: a stronger boundary costs setup and latency.",
            "Static scan vs runtime policy: the scan gives fast feedback, the runtime enforces.",
            "Network on vs off: some tools need it, off is simpler to reason about.",
            "Output cap vs debuggability: limits protect the context and hide detail.",
            "Approval vs automation: friction exactly where the risk is real.",
        ],
        "architecture": [
            "policy decision point: allowlist, roots, network, limits",
            "executor: runs only after a decision",
            "isolation boundary: container or separate process, non-privileged",
            "resource limits: time, memory, output, input size",
            "ephemeral workspace: read-only inputs, disposable output",
            "audit log and approval queue",
        ],
        "worked_example": (
            "In the policy table, reading /workspace/data.csv is allowed, while "
            "/workspace/../secrets/.env, /etc/passwd, an HTTP call, a 30-second run and a shell "
            "command are denied - each for a different reason: traversal, outside the roots, no "
            "egress, over the time limit, not an allowed tool. The second table shows the limit of "
            "a denylist: 'import os' and __import__('os') are blocked, but the getattr expression "
            "that builds 'open' from pieces is not matched at all."
        ),
        "skeleton": r'''import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Sandbox:
    # TODO: tools, read_roots, network, max_seconds, max_output_kb
    ...


def check(action, box):
    # TODO: default deny; check tool, path, network and limits
    ...


BLOCKED = [r"\bimport\s+os\b", r"__import__\s*\("]


def scan(code):
    # TODO: return the patterns that match
    ...
''',
        "implementation": r'''import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Sandbox:
    tools: frozenset
    read_roots: tuple
    network: bool = False
    max_seconds: int = 5
    max_output_kb: int = 64


BOX = Sandbox(
    tools=frozenset({"read_file", "http_get", "run_python"}),
    read_roots=("/workspace",),
)


def check(action, box=BOX):
    tool = action["tool"]
    if tool not in box.tools:
        return "deny: tool not in allowlist"
    if tool == "http_get" and not box.network:
        return "deny: network egress disabled"
    if tool == "read_file":
        path = action["path"]
        if ".." in path.split("/"):
            return "deny: '..' in path"
        if not any(path == root or path.startswith(root + "/") for root in box.read_roots):
            return "deny: outside read roots"
    if action.get("seconds", 0) > box.max_seconds:
        return "deny: over the time limit"
    if action.get("output_kb", 0) > box.max_output_kb:
        return "deny: over the output limit"
    return "allow"


ACTIONS = [
    {"tool": "read_file", "path": "/workspace/data.csv"},
    {"tool": "read_file", "path": "/workspace/../secrets/.env"},
    {"tool": "read_file", "path": "/etc/passwd"},
    {"tool": "http_get", "url": "https://example.com"},
    {"tool": "run_python", "seconds": 30},
    {"tool": "run_python", "seconds": 2, "output_kb": 10},
    {"tool": "shell", "command": "rm -rf /"},
]

print("== runtime policy: the model proposes, the sandbox decides ==")
for action in ACTIONS:
    print(f"  {action}")
    print(f"    -> {check(action)}")

BLOCKED = [r"\bimport\s+os\b", r"__import__\s*\(", r"\bopen\s*\("]


def scan(code):
    return [pattern for pattern in BLOCKED if re.search(pattern, code)]


SAMPLES = [
    "import os",
    "__import__('os').system('id')",
    "getattr(__builtins__, 'op' + 'en')('/etc/passwd')",
]

print("\n== a denylist is advisory, not a boundary ==")
for code in SAMPLES:
    print(f"  {code!r:55s} blocked={bool(scan(code))}")''',
        "line_notes": [
            "`Sandbox` is a frozen policy object: the decision is data, so it can be logged, tested and changed without touching the executor.",
            "The checks are ordered from capability to resource; the first denial is returned with a reason, which matters for debugging.",
            "`path.startswith(root + '/')` requires a component boundary - `startswith('/workspace')` would also accept `/workspace-evil`.",
            "`'..' in path.split('/')` catches traversal before the prefix check; it does not resolve symlinks, which is why the mount is the real boundary.",
            "The default for an unknown tool is deny: the allowlist is the starting point, not an afterthought.",
            "The denylist demo is deliberately separate from the policy: it shows a scan that misses an expression built at runtime, so it cannot be the only defence.",
        ],
        "expected_output": """== runtime policy: the model proposes, the sandbox decides ==
  {'tool': 'read_file', 'path': '/workspace/data.csv'}
    -> allow
  {'tool': 'read_file', 'path': '/workspace/../secrets/.env'}
    -> deny: '..' in path
  {'tool': 'read_file', 'path': '/etc/passwd'}
    -> deny: outside read roots
  {'tool': 'http_get', 'url': 'https://example.com'}
    -> deny: network egress disabled
  {'tool': 'run_python', 'seconds': 30}
    -> deny: over the time limit
  {'tool': 'run_python', 'seconds': 2, 'output_kb': 10}
    -> allow
  {'tool': 'shell', 'command': 'rm -rf /'}
    -> deny: tool not in allowlist

== a denylist is advisory, not a boundary ==
  'import os'                                             blocked=True
  "__import__('os').system('id')"                         blocked=True
  "getattr(__builtins__, 'op' + 'en')('/etc/passwd')"     blocked=False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A 'sandboxed' agent read a file outside its root. The check was "
            "`path.startswith(root)`, so '/workspace-evil/x' passed for root '/workspace'. Or the "
            "path looked inside but a symlink resolved outside. Diagnose by printing the raw path, "
            "the normalised path and the resolved real path for every request. Fix: normalise, "
            "resolve, then compare with a component check or commonpath - and make the filesystem "
            "mount read-only so a bypass has nowhere to write. The lesson's check rejects '..' and "
            "requires a component boundary, but it still does not resolve symlinks: a string check "
            "is never the boundary, the kernel mount is."
        ),
        "followups": [
            {
                "q": "Why is a static denylist not a sandbox?",
                "a": "It matches known strings. Aliasing, string concatenation, library internals and generated code all reach the same capability without the matching text. The scan is useful feedback before execution; the process or container boundary is what actually limits the damage.",
            },
            {
                "q": "What do you do about network egress?",
                "a": "Off by default. If a tool needs it, route through a proxy with an allowlist and no credentials in the agent's environment, and log every destination. Exfiltration is the main reason an injected agent with network access is dangerous.",
            },
            {
                "q": "How much resource limiting is enough?",
                "a": "At minimum a wall-clock timeout, an output cap and an input cap; memory limits if the workload can allocate. The right numbers come from the workload's normal p99, not from guesses - too tight breaks real tasks, too loose does not protect the host.",
            },
            {
                "q": "Should an agent ever run on the host?",
                "a": "Only for code you trust, or in a harness whose worst case you accept. Model-generated code and untrusted documents are not in that category. If the tool is structured - read this field, query this API - prefer it over executing arbitrary code at all.",
            },
            {
                "q": "How do you test a sandbox?",
                "a": "Red-team it: path traversal, symlinks, absolute paths, shell escapes, import aliases, resource bombs, output floods. Assert that each attempt is denied and that the denial is logged. Re-run the suite whenever the policy or the base image changes.",
            },
        ],
        "spoken_answer": (
            "Sandboxing an agent is about bounding what its actions can reach. I start from a "
            "capability allowlist with default deny, restrict the filesystem to explicit roots and "
            "check the resolved path, disable network egress unless a tool needs it, and run in an "
            "isolated process or container as a non-privileged user with a read-only mount and an "
            "ephemeral workspace. Then I cap time, memory and output, keep secrets out of the "
            "environment, and log every action with its decision. The important honesty is that a "
            "static scan is not a boundary: it catches known strings, not capabilities. In this "
            "repo the code runner says outright that it is best-effort and runs with your "
            "privileges - that is the right label, and the fix is process isolation, not more "
            "regexes. I test the policy by red-teaming it with traversal, symlinks, aliases and "
            "resource bombs."
        ),
        "project_drill": [
            {
                "q": "app/coach/coding.py's docstring says the runner is best-effort, not a sandbox, and runs with your privileges. Why is that label important?",
                "a": "Because it is true: the runner uses a separate process with a timeout, an isolated interpreter (-I), a temporary working directory, a minimal environment and a static scan, but a bypass is still possible. Users must know not to run untrusted code. Calling it a sandbox would be a false security claim; the honest label is part of the design.",
            },
            {
                "q": "app/coach/coding.py's BLOCKED_PATTERNS blocks `__import__`, eval/exec, open, pathlib and Popen, on top of `import os`. Why is `__import__` on the list when `import os` is already blocked?",
                "a": "Because `__import__('os')` reaches the same capability without an import statement. Every alias is another way to say the same thing, which is exactly the denylist problem: the list has to chase syntax, and the lesson's getattr example shows one it misses. The list is defence in depth, not the boundary.",
            },
            {
                "q": "app/coach/coding.py sets PYTHON_TIMEOUT=20, MAX_CODE_CHARS=20_000 and MAX_CASES=50. What does each bound protect?",
                "a": "The timeout bounds a runaway loop or a slow input; the code-size cap bounds what is scanned and executed; the case cap bounds the work per submission and the output the runner has to produce. They are resource limits, separate from the import scan, which is a capability limit.",
            },
            {
                "q": "app/apply/adapters/generic_form.py never solves, bypasses or retries a verification challenge, and only clicks submit when explicitly told. How is that a policy?",
                "a": "A CAPTCHA is a human-verification boundary, and bypassing it is both unreliable and against most portals' terms. The adapter reports blocked_captcha or blocked_login and lets the runner ask a human, instead of treating the challenge as an obstacle to defeat. It also makes the submit action an explicit parameter rather than a default.",
            },
            {
                "q": "app/apply/policy.py is manual-only by default, and live submission needs configuration, an environment flag and an explicitly authorised domain. How is that least privilege?",
                "a": "The dangerous capability is off unless several independent conditions hold. A wrong model decision, a bug in the runner or a misconfigured host still cannot submit to a third party, because the policy object returns can_submit=False. Localhost is carved out only as a test harness, which keeps the end-to-end path verifiable without touching a real portal.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a `write_file` action and decide its policy: which "
            "root, which limits, whether it needs approval. Add an action with a symlink-looking path "
            "and explain why the string check cannot decide it."
        ),
        "common_errors": [
            "Calling a timeout plus a regex scan a sandbox.",
            "Checking a path with startswith without a component boundary or resolution.",
            "Passing the host environment - and its secrets - into the child process.",
            "Giving the agent network access it does not need.",
            "Treating a CAPTCHA as something to bypass rather than a human boundary.",
        ],
        "modifications": [
            "Add a per-tool argument schema and deny unknown arguments.",
            "Add a write_file tool with a separate writable root and an approval requirement.",
            "Simulate a symlink by passing a path under the root that points elsewhere and show what the string check does.",
            "Add a rate limit (calls per run) and show the denial reason.",
            "Turn the network on for one tool and add a destination allowlist.",
        ],
        "challenge": (
            "Design the policy for a job-application agent that may open a browser, fill a form and "
            "submit. List every capability, what each needs, what must require a human, and how you "
            "would prove a repeated request cannot double-submit."
        ),
        "interview": [
            {"q": "How would you sandbox an agent that runs generated code?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is a regex denylist insufficient, and what do you add?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you decide which agent actions need human approval?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-agents-tools": {
        "depth": "full",
        "intro": (
            "In one sentence: tool calling is a contract - the model sees a schema, returns a "
            "structured request, and the application validates and executes it. This topic covers "
            "schema design, the validation boundary, the cost of a bad error message, working code "
            "and a duplicate-side-effect debugging case."
        ),
        "what": (
            "The model is given a name, a description and an argument schema for each tool. It "
            "returns a structured request; the runtime validates it, executes it, and returns the "
            "result as an observation. An agent is this exchange in a loop with a budget. The "
            "schema is the interface; validation is the enforcement."
        ),
        "why": (
            "It lets a stochastic model influence deterministic code without giving it direct "
            "access. Narrow schemas and runtime validation turn 'the model asked for something "
            "weird' into an error message instead of a crash or a bad write. Defaults, errors and "
            "side effects all need rules - that is the difference between a demo and a system."
        ),
        "where": [
            "Search and retrieval tools",
            "Calculators and data lookups",
            "CRUD operations behind an API",
            "Form filling in a job application",
            "Code execution and file tools",
        ],
        "how": [
            "Define one narrow tool per capability with a clear description.",
            "Type every argument; mark required vs optional with defaults.",
            "Validate: unknown tool, extra arguments, missing arguments, wrong type, range.",
            "Execute only after validation and return JSON with a result or an error.",
            "Feed the error back precisely enough for the model to repair.",
            "Cap retries and total calls.",
            "Require approval and an idempotency key for side effects.",
            "Log the request, the arguments and the result.",
        ],
        "tradeoffs": [
            "Narrow tools vs one broad tool: narrow is safer, but the model must choose correctly.",
            "Typed arguments vs free-form strings: types catch errors, but some data is naturally text.",
            "Strict vs lenient validation: strict surfaces mistakes, lenient hides them until later.",
            "Error detail vs context: enough to repair, not a stack trace.",
            "Defaults vs required: defaults reduce friction and can silently apply the wrong value.",
            "Parallel calls vs dependencies: only independent calls can run together.",
            "A bigger model vs a better schema: the schema is usually the cheaper fix.",
        ],
        "architecture": [
            "schema registry: name, description, argument types and defaults",
            "validator: rejects unknown, extra, missing and mistyped arguments",
            "dispatcher: fills defaults and routes to the executor",
            "executor: performs the action, returns JSON",
            "observation formatter: result or structured error",
            "budget and audit log: calls, retries, approvals",
        ],
        "worked_example": (
            "In the transcript, search_jobs({'query': 'AI'}) is filled with the defaults "
            "location=remote and limit=3 and returns one matching job. The next request sends "
            "limit as the string '2' and is rejected with a type error instead of being quietly "
            "coerced; the corrected call works. get_job with an extra 'verbose' argument is "
            "rejected as unexpected, and delete_everything is rejected as an unknown tool. Every "
            "bad request produced a precise, non-crashing error."
        ),
        "skeleton": r'''import json

TOOLS = {
    "search_jobs": {
        "description": "Search open jobs by keyword.",
        "parameters": {
            "query": {"type": str, "required": True},
            "limit": {"type": int, "required": False, "default": 3},
        },
    },
}


def validate(name, args):
    # TODO: unknown tool, extra args, missing required, wrong type
    ...


def dispatch(name, args):
    # TODO: validate first, fill defaults, then execute
    ...


SCRIPT = [
    {"name": "search_jobs", "args": {"query": "AI"}},
    {"name": "search_jobs", "args": {"query": "AI", "limit": "2"}},
]

for call in SCRIPT:
    print(call["name"], dispatch(call["name"], call["args"]))
''',
        "implementation": r'''import json


TOOLS = {
    "search_jobs": {
        "description": "Search open jobs by keyword.",
        "parameters": {
            "query": {"type": str, "required": True},
            "location": {"type": str, "required": False, "default": "remote"},
            "limit": {"type": int, "required": False, "default": 3},
        },
    },
    "get_job": {
        "description": "Fetch one job by id.",
        "parameters": {"job_id": {"type": int, "required": True}},
    },
}

JOBS = [
    {"id": 1, "title": "AI Engineer", "company": "Acme", "location": "remote"},
    {"id": 2, "title": "Data Engineer", "company": "Beta", "location": "remote"},
    {"id": 3, "title": "AI Engineer", "company": "Gamma", "location": "bengaluru"},
]


def validate(name, args):
    if name not in TOOLS:
        return f"unknown tool: {name}"
    spec = TOOLS[name]["parameters"]
    extra = sorted(set(args) - set(spec))
    if extra:
        return f"unexpected arguments: {', '.join(extra)}"
    for key, rule in spec.items():
        if rule["required"] and key not in args:
            return f"missing required argument: {key}"
        if key in args and not isinstance(args[key], rule["type"]):
            return f"{key} must be {rule['type'].__name__}, got {type(args[key]).__name__}"
    return ""


def dispatch(name, args):
    error = validate(name, args)
    if error:
        return {"error": error}
    spec = TOOLS[name]["parameters"]
    filled = {key: args.get(key, rule.get("default")) for key, rule in spec.items()}
    if name == "search_jobs":
        hits = [
            job
            for job in JOBS
            if filled["query"].lower() in job["title"].lower()
            and job["location"] == filled["location"]
        ]
        return {"jobs": hits[: filled["limit"]]}
    return {"job": next((job for job in JOBS if job["id"] == filled["job_id"]), None)}


SCRIPT = [
    {"name": "search_jobs", "args": {"query": "AI"}},
    {"name": "search_jobs", "args": {"query": "AI", "location": "remote", "limit": "2"}},
    {"name": "search_jobs", "args": {"query": "AI", "location": "remote", "limit": 2}},
    {"name": "get_job", "args": {"job_id": 2, "verbose": True}},
    {"name": "get_job", "args": {"job_id": 2}},
    {"name": "delete_everything", "args": {}},
]

print("== the schemas the model sees ==")
for name, spec in TOOLS.items():
    params = ", ".join(
        f"{key}:{rule['type'].__name__}"
        + (f"={rule['default']!r}" if "default" in rule else "")
        for key, rule in spec["parameters"].items()
    )
    print(f"  {name}({params}) - {spec['description']}")

print("\n== model requests, runtime results ==")
for call in SCRIPT:
    print(f"  request {call['name']}({json.dumps(call['args'], sort_keys=True)})")
    print(f"    -> {json.dumps(dispatch(call['name'], call['args']), sort_keys=True)}")''',
        "line_notes": [
            "The schema is plain data - name, description, per-argument type, required flag and default - so it can be printed for the model and reused by the validator.",
            "`validate` checks the tool name first, then extra arguments, then required and type: each failure has a different fix, so each gets a different message.",
            "`isinstance(True, int)` is True in Python - a boolean would pass an int check; a stricter validator checks `type(value) is int`.",
            "`dispatch` fills defaults only after validation, so a default never hides a missing required argument.",
            "The executor returns JSON-shaped data, which is what the observation formatter needs to send back.",
            "Every bad request in the script returns an error object rather than raising, which keeps the loop alive and lets the model repair.",
        ],
        "expected_output": """== the schemas the model sees ==
  search_jobs(query:str, location:str='remote', limit:int=3) - Search open jobs by keyword.
  get_job(job_id:int) - Fetch one job by id.

== model requests, runtime results ==
  request search_jobs({"query": "AI"})
    -> {"jobs": [{"company": "Acme", "id": 1, "location": "remote", "title": "AI Engineer"}]}
  request search_jobs({"limit": "2", "location": "remote", "query": "AI"})
    -> {"error": "limit must be int, got str"}
  request search_jobs({"limit": 2, "location": "remote", "query": "AI"})
    -> {"jobs": [{"company": "Acme", "id": 1, "location": "remote", "title": "AI Engineer"}]}
  request get_job({"job_id": 2, "verbose": true})
    -> {"error": "unexpected arguments: verbose"}
  request get_job({"job_id": 2})
    -> {"job": {"company": "Beta", "id": 2, "location": "remote", "title": "Data Engineer"}}
  request delete_everything({})
    -> {"error": "unknown tool: delete_everything"}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A tool that sends email was retried after a timeout, and the user got two emails. The "
            "loop treated the timeout as 'no result' and retried, but the side effect had already "
            "happened. Diagnose by correlating the trace with the provider's log: the first call "
            "succeeded server-side after the client gave up. Fix: an idempotency key per logical "
            "action, a 'check before retry' step, and human approval for irreversible actions. The "
            "general rule: reads are safe to retry, writes are not unless they are idempotent."
        ),
        "followups": [
            {
                "q": "Who chooses the tool and who executes it?",
                "a": "The model chooses and fills the arguments; the application validates and executes. The model has no side effects, so every real action, permission and retry belongs to the runtime.",
            },
            {
                "q": "How do you design a good tool schema?",
                "a": "One capability per tool, a description that says when to use it, typed arguments, required only when truly required, and defaults that are safe. Keep the schema small enough that the model can follow all of it, and validate ranges as well as types.",
            },
            {
                "q": "What do you return when a tool fails?",
                "a": "A short structured error with the reason and, when possible, what would fix it - 'limit must be int, got str', not a traceback. The model can act on that; a stack trace only burns context.",
            },
            {
                "q": "How do you keep an agent from calling a dangerous tool?",
                "a": "Do not give it the tool unless the task needs it, and gate the call in the runtime with an allowlist, an approval, or both. A prompt instruction is not a permission boundary.",
            },
            {
                "q": "How do you test tool calling without a model?",
                "a": "Test the validator and dispatcher directly with valid, missing, extra and mistyped arguments, then replay recorded model requests as fixtures. The deterministic part is most of the surface; the model is only the source of requests.",
            },
        ],
        "spoken_answer": (
            "Tool calling is the contract between the model and my code. I describe each tool with a "
            "narrow schema: a name, when to use it, typed arguments, which ones are required, and "
            "safe defaults. The model returns a request, and the runtime validates it before doing "
            "anything: is the tool known, are there extra or missing arguments, are the types "
            "right? Only then does the executor run, and it returns JSON - either a result or a "
            "precise error the model can repair from. I cap retries and total calls, and for "
            "side-effecting tools I require approval and an idempotency key, because a timeout does "
            "not mean the write did not happen. The model proposes; the application disposes."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py's extract_json strips code fences and finds the first JSON object, returning None if it is not a dict. Why not call json.loads on the model's text directly?",
                "a": "Because model output is not guaranteed to be clean JSON: it may be wrapped in a fence, preceded by prose, or be a list instead of an object. The helper tolerates the common shapes and returns None rather than raising, so the caller can fall back. That is validation around a tool result, the same discipline as validating arguments.",
            },
            {
                "q": "app/domain/llm.py's enrich_job prompt asks for a fixed schema, uses null for unknown fields, and the caller caps skills at 25 and the summary at 400 characters. Why cap and why allow null?",
                "a": "Null stops the model from inventing a value when the listing does not say - the prompt explicitly says 'do not invent facts'. The caps bound context growth and keep a runaway list from polluting downstream text matching. The docstring adds the important part: enrichment cannot add skills the candidate does not have, so the model's output is advisory.",
            },
            {
                "q": "app/apply/policy.py's AutomationDecision carries can_submit and requires_approval, and the workflow can be automated, assisted or manual. Why is that decision made in code rather than by the model?",
                "a": "Because it encodes policy - platform rules, live-submit configuration, authorised domains, score and eligibility. A model can be talked out of a rule; a returned dataclass cannot. The model may propose applying, but can_submit is computed by the policy function.",
            },
            {
                "q": "app/apply/runner.py only calls the form filler when allow_submit is true, and turns unknown form fields into approval requests. Why is 'ask a human' a tool result rather than an exception?",
                "a": "Because it is a normal outcome of the workflow: the form asked for something the profile does not have, so the run pauses, records the field and asks for an answer. Modelling it as a status keeps the application in a resumable state instead of failing the whole run, which is the same reason the lesson returns errors as observations.",
            },
            {
                "q": "app/coach/judge.py's normalise_judgement accepts either legacy keys or a points list, truncates strings and caps each list at eight. Why normalise the model's JSON?",
                "a": "The judge's output is untrusted input: it may miss keys, return a string where a list is expected, or produce a huge list. Normalising gives one shape to the UI, drops junk and bounds size - validation and coercion in one place, exactly like the dispatcher in the lesson.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a `send_email` tool, decide which arguments are "
            "required, and make the dispatcher refuse to send without an idempotency key. Send the "
            "same key twice and explain what should happen."
        ),
        "common_errors": [
            "Passing the model's arguments straight into the function.",
            "Coercing types silently instead of rejecting and explaining.",
            "Returning a traceback as the observation.",
            "Retrying a side-effecting tool without an idempotency key.",
            "Trusting tool output as instructions.",
            "Letting the model decide whether an action is permitted.",
        ],
        "modifications": [
            "Add a range check (limit between 1 and 10) and a test for it.",
            "Return a repair hint with each error and show the corrected call.",
            "Add an idempotency key to a fake send_email tool and prove a duplicate is suppressed.",
            "Add a per-run call budget and stop after it.",
            "Change a default and show which requests change their result.",
        ],
        "challenge": (
            "Design the tool set for a job-application agent - search, read, fill, submit - with "
            "schemas, validation, approvals and idempotency. Write the dispatcher and a scripted "
            "transcript that includes one invalid call, one blocked submission and one duplicate."
        ),
        "interview": [
            {"q": "How does tool calling work, and who executes the tool?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you design and validate a tool schema?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you make a side-effecting tool safe to retry?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-query-rewriting": {
        "depth": "full",
        "intro": (
            "In one sentence: query rewriting turns the user's messy question into the query the "
            "retriever should see - resolving references, normalising, preserving meaning - while "
            "the final answer still uses the original question. This topic covers the mechanism, "
            "the trade-offs, working code and a negation-flip debugging case."
        ),
        "what": (
            "A transformation applied before retrieval: resolve pronouns from the conversation, "
            "normalise casing and punctuation, drop filler, preserve negations and numbers, expand "
            "acronyms. The rewrite is used only to search; the answer is generated from the "
            "original question plus the retrieved context."
        ),
        "why": (
            "An index contains documents, not conversations. 'What about its notice period?' has "
            "nothing retrievable until 'its' is resolved. But a rewrite is lossy: drop 'not' and "
            "you retrieve the opposite, over-expand and you drown the query in noise. So rewriting "
            "must be logged, evaluated and reversible, not a silent pre-processing step."
        ),
        "where": [
            "Chat follow-ups with pronouns",
            "Search boxes with typos or mixed language",
            "Acronym-heavy domains such as RAG or K8s",
            "Agentic RAG that rewrites when the first retrieval is weak",
            "Multi-turn support conversations",
        ],
        "how": [
            "Keep the conversation state: last subject, constraints, negations.",
            "Build the rewrite: resolve references, normalise, preserve negations and numbers, expand acronyms.",
            "Optionally generate several queries and merge the results.",
            "Retrieve with the rewrite and keep the original for the final answer.",
            "Log the original, the rewrite and the retrieved ids.",
            "Evaluate recall on labelled questions, including negation cases.",
        ],
        "tradeoffs": [
            "Recall vs precision: expansion finds more and ranks worse.",
            "An extra model call vs deterministic rules: quality vs latency and cost.",
            "History helps references and can leak a stale subject.",
            "Rewriting can fix a typo and change a name.",
            "Keeping original terms weighted vs pure rewrite.",
            "Multiple queries improve recall and multiply retrieval cost.",
        ],
        "architecture": [
            "conversation state: subject, constraints, recent turns",
            "rewriter: deterministic rules or a model",
            "query variants: one or many",
            "retriever: the rewrite goes in, ranked ids come out",
            "merger: fuse variants",
            "answer generator: original question plus retrieved context",
            "log and evaluation set",
        ],
        "worked_example": (
            "With subject 'ai engineer', 'Can you tell me about the salary?' becomes 'ai engineer "
            "salary' - the role is restored and the filler is gone. 'What about its notice period?' "
            "resolves 'its' to the same subject. 'Is remote work not allowed?' keeps 'not', which "
            "is the whole meaning. 'RAG evaluation?' expands to 'retrieval augmented generation "
            "evaluation'. The buggy rewriter drops 'not', turning the first into 'remote work "
            "allowed', loses the subject in the salary case, and never expands the acronym."
        ),
        "skeleton": r'''FILLER = {"please", "can", "you", "tell", "me", "about", "the", "a", "an", "of", "what", "is", "are"}
NEGATIONS = {"not", "no", "never", "without", "except"}
PRONOUNS = {"it", "its", "they", "them", "that", "this", "those"}
ACRONYMS = {"rag": "retrieval augmented generation"}


def rewrite(question, subject=""):
    # TODO: resolve pronouns, drop filler but keep negations, expand acronyms,
    # TODO: anchor the subject
    ...


def buggy_rewrite(question, subject=""):
    # TODO: a generic stopword list and no subject anchor
    ...
''',
        "implementation": r'''FILLER = {"please", "can", "you", "tell", "me", "about", "the", "a", "an", "of", "what", "is", "are"}
NEGATIONS = {"not", "no", "never", "without", "except"}
PRONOUNS = {"it", "its", "they", "them", "that", "this", "those"}
ACRONYMS = {"rag": "retrieval augmented generation", "k8s": "kubernetes"}
STOPWORDS = FILLER | NEGATIONS


def rewrite(question, subject=""):
    words = question.lower().replace("?", " ").split()
    words = [subject if word in PRONOUNS and subject else word for word in words]
    words = [word for word in words if word not in FILLER or word in NEGATIONS]
    words = [ACRONYMS.get(word, word) for word in words]
    text = " ".join(words)
    if subject and subject not in text:
        text = f"{subject} {text}"
    return text.strip()


def buggy_rewrite(question, subject=""):
    words = question.lower().replace("?", " ").split()
    words = [subject if word in PRONOUNS and subject else word for word in words]
    words = [word for word in words if word not in STOPWORDS]
    return " ".join(words)


CASES = [
    ("Can you tell me about the salary?", "ai engineer"),
    ("What about its notice period?", "ai engineer"),
    ("Is remote work not allowed?", ""),
    ("RAG evaluation?", ""),
]

print("== rewrite for retrieval, keep the original for the answer ==")
for question, subject in CASES:
    print(f"  {question!r:40s} subject={subject!r:14s} -> {rewrite(question, subject)!r}")

print("\n== buggy rewriter: a generic stopword list and no subject anchor ==")
for question, subject in CASES:
    print(f"  {question!r:40s} subject={subject!r:14s} -> {buggy_rewrite(question, subject)!r}")''',
        "line_notes": [
            "`FILLER` and `NEGATIONS` are separate sets: a word is only dropped when it is filler and not meaning-bearing.",
            "The pronoun pass runs before filler removal, so 'its' is replaced by the subject rather than deleted.",
            "`word not in FILLER or word in NEGATIONS` is the whole negation fix: 'not' survives even if someone adds it to FILLER later.",
            "Acronym expansion is a lookup, not a model call; it is deterministic and testable.",
            "The subject is prepended only when it is absent - a crude substring check that would misfire for overlapping names, which is worth noting.",
            "`buggy_rewrite` uses `STOPWORDS = FILLER | NEGATIONS`, which is exactly how a standard stopword list loses negation.",
        ],
        "expected_output": """== rewrite for retrieval, keep the original for the answer ==
  'Can you tell me about the salary?'      subject='ai engineer'  -> 'ai engineer salary'
  'What about its notice period?'          subject='ai engineer'  -> 'ai engineer notice period'
  'Is remote work not allowed?'            subject=''             -> 'remote work not allowed'
  'RAG evaluation?'                        subject=''             -> 'retrieval augmented generation evaluation'

== buggy rewriter: a generic stopword list and no subject anchor ==
  'Can you tell me about the salary?'      subject='ai engineer'  -> 'salary'
  'What about its notice period?'          subject='ai engineer'  -> 'ai engineer notice period'
  'Is remote work not allowed?'            subject=''             -> 'remote work allowed'
  'RAG evaluation?'                        subject=''             -> 'rag evaluation'""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A search for 'Is remote work not allowed?' starts returning remote jobs. The rewrite "
            "dropped 'not' because it came from a standard stopword list, so the retriever saw "
            "'remote work allowed' - the opposite query. Diagnose by diffing the original and the "
            "rewrite on cases that contain negations, numbers and names, and by checking the "
            "retrieved ids for the flipped query. Fix: whitelist negations, keep the original "
            "tokens as a weighted clause, and add negation cases to the evaluation set. The same "
            "review catches the lost subject in the salary case, which is a recall bug rather "
            "than a precision one."
        ),
        "followups": [
            {
                "q": "Why rewrite only for retrieval and not replace the user's question?",
                "a": "Because the rewrite is optimised for matching documents, while the answer must address what the user actually asked. Replacing the original loses intent, especially for negations and constraints; keeping both means the search can be aggressive and the answer stays faithful.",
            },
            {
                "q": "When is rewriting worse than not rewriting?",
                "a": "When the query is already specific, when the rewrite drops an entity or a negation, or when the conversation state is stale. It also adds latency for every turn, so a short-circuit for already-clean queries is worth it.",
            },
            {
                "q": "Deterministic rules or a model for rewriting?",
                "a": "Rules first: they are cheap, explainable and testable, and they handle pronouns, filler and acronyms well. A model handles paraphrase and messy language better, but it needs an evaluation set, logging and a fallback, because it can change meaning silently.",
            },
            {
                "q": "How do you evaluate a rewriter?",
                "a": "Recall@k on labelled questions with and without rewriting, a diff review of the rewrites, and a negation subset. If recall improves but the negation subset regresses, the rewriter is trading correctness for match rate.",
            },
            {
                "q": "How is rewriting different from expansion and multi-query?",
                "a": "Rewriting cleans one query; expansion adds related terms to it; multi-query generates several queries and merges the results. They compose, but each adds a different risk - meaning drift, precision loss and retrieval cost.",
            },
        ],
        "spoken_answer": (
            "Query rewriting is the step between the user's question and the retriever. I take the "
            "conversation state and the question, resolve pronouns such as 'its' to the last "
            "subject, normalise the text, drop filler but never negations or numbers, and expand "
            "acronyms the index actually uses. The rewrite is only used for retrieval - the final "
            "answer is generated from the original question plus the retrieved context, so the "
            "user's intent is not lost. I log both queries and the retrieved ids, and I evaluate "
            "recall with and without rewriting, including a negation subset, because a rewriter "
            "that turns 'not allowed' into 'allowed' looks great on match rate and is worse than "
            "useless. Rules first, a model only when the eval justifies it."
        ),
        "project_drill": [
            {
                "q": "app/coach/mentor_routing.py's parse() maps a prefix such as 'help me debug' to a fixed intent and returns the rest as the subject. Why is that deterministic step good before any model call?",
                "a": "It is cheap, testable and cannot hallucinate an intent: the action space is fixed by INTENTS, and the subject is just the remainder. The model is only used for the free-form part. That is the same discipline as rewriting with rules before reaching for a model.",
            },
            {
                "q": "find_topics in app/coach/mentor_routing.py tokenises the subject, scores tokens against title, summary and track, and adds five points for an exact title match. How is that a retrieval scoring function?",
                "a": "It is term-overlap ranking with a field boost: more matched tokens rank higher, and an exact title match dominates because it is the strongest signal. No embeddings, but the same shape as BM25-style scoring - and it is fully explainable, which is why it is a good baseline.",
            },
            {
                "q": "app/coach/mentor.py's pick_exercise scores exercises by token overlap with the topic title across the title, prompt and tags. Why include tags at all?",
                "a": "Tags carry vocabulary the title may not, so they act as manual query expansion: an exercise tagged 'rag' matches a topic about retrieval even without the word in its title. The overlap is then a simple relevance score, and the best match wins - with no match at all being a valid outcome.",
            },
            {
                "q": "app/domain/llm.py's enrich_job collapses whitespace and truncates the description to 3500 characters before sending it. What can that normalisation and truncation lose?",
                "a": "Whitespace normalisation is safe, but truncation is not: requirements often sit at the end of a long listing, so a blind cut can drop exactly the skills the model was asked to extract. A better rewrite selects the sections (requirements, responsibilities) and summarises the rest instead of cutting at a fixed offset.",
            },
            {
                "q": "app/coach/judge.py's judge_prompt includes the question, the reference points and the known wrong claims, not just the answer. Why does the judge need the original question too?",
                "a": "To judge relevance, not only truth. An answer can be factually correct and still answer a different question; the reference points define what the question required, and the known wrong claims define what must be flagged. Without the original, the judge can only grade style.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a case with a number ('is 2 years of experience "
            "enough?') and check that the number survives. Next, add 'not' to FILLER and confirm "
            "that the good rewriter still keeps it because of the NEGATIONS check."
        ),
        "common_errors": [
            "Using a standard stopword list that removes negations.",
            "Replacing the user's question with the rewrite everywhere.",
            "Not logging the rewrite, so a bad retrieval is untraceable.",
            "Leaking a stale subject from earlier in the conversation.",
            "Expanding acronyms the index does not use, or not expanding the ones it does.",
            "Assuming rewriting always improves recall.",
        ],
        "modifications": [
            "Add a number-preserving rule and a test case for it.",
            "Generate two query variants (rewrite and original) and print both retrievals.",
            "Add a history list instead of a single subject and resolve to the most recent one.",
            "Weight the original terms higher when merging results and explain the trade-off.",
            "Add a negation-sensitive evaluation case and compare the two rewriters on it.",
        ],
        "challenge": (
            "Build a small evaluation for the rewriter: ten questions with expected document ids, "
            "half of them containing a negation or a pronoun. Report recall@3 for the original "
            "query, the rule-based rewrite and the buggy rewrite, and explain each difference."
        ),
        "interview": [
            {"q": "Why rewrite a query at all, and when would you not?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you make sure a rewrite does not change the meaning?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you evaluate a query rewriter?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
