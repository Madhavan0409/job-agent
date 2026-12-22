"""Deep-topic blueprints, batch P.

Testing, system-design and project entries follow the hand-written format:
mechanism, real trade-offs, a runnable standard-library example with its
exact output, a debugging case, five answered follow-ups, a spoken answer and
a project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "test-pyramid": {
        "depth": "full",
        "intro": (
            "In one sentence: the test pyramid is a portfolio rule - many fast unit tests, "
            "fewer integration tests, very few end-to-end tests - because confidence and cost "
            "grow together as you move up the stack. This lesson covers the mechanism, the "
            "numbers, working code, a slow-suite debugging case and the follow-ups."
        ),
        "what": (
            "A test portfolio organised by the boundary each test crosses. Unit tests exercise "
            "one behaviour with collaborators replaced; integration tests exercise real wiring "
            "(database, HTTP layer, serialisation); end-to-end tests drive the whole system like "
            "a user. The pyramid says: put each behaviour at the lowest layer that can catch it, "
            "and keep the expensive layers for the few journeys where only the whole system is "
            "convincing."
        ),
        "why": (
            "Cost and feedback speed differ by orders of magnitude. The code below shows two "
            "suites with seven tests each: the pyramid runs in 6.64s while the ice-cream cone "
            "takes 30.31s, 99% of it in E2E. Slow tests are run less often, fail for "
            "environmental reasons more often, and tell you less about where the bug is. A "
            "balanced suite gives quick design feedback from units, wiring confidence from "
            "integration, and a handful of end-to-end guards for revenue-critical journeys."
        ),
        "where": [
            "A payment flow: units for fee maths, integration for the gateway adapter, one E2E checkout",
            "An API: unit tests for pure helpers, TestClient integration tests for routes plus SQLite",
            "A RAG pipeline: unit tests for chunking and ranking, integration for retrieval over a fixture index, one E2E question",
            "Frontend apps, where component tests often replace more unit tests than the classic pyramid suggests",
        ],
        "how": [
            "Classify every test by the boundary it crosses: none (unit), a real collaborator (integration), the whole deployed path (E2E).",
            "Measure each layer's runtime and flake rate before arguing about shape - counts alone hide the cost.",
            "Ask what is the lowest layer that can fail for the bug you care about; put the test there.",
            "Use integration tests for wiring bugs: SQL, serialisation, dependency injection, status codes.",
            "Reserve E2E for a few critical journeys and keep them independent and observable.",
            "Replace slow layers with fakes where the boundary is not the thing under test (in-memory repository, stubbed payment client).",
            "Review the shape as the system grows: a new E2E per feature is how the pyramid inverts.",
        ],
        "tradeoffs": [
            "Speed vs realism: a unit test is milliseconds and narrow; E2E is seconds to minutes and convincing about the journey.",
            "Diagnosis vs confidence: a unit failure names the function; an E2E failure says 'checkout broke'.",
            "Duplication vs safety: the same behaviour tested at two layers costs maintenance and rarely finds a second bug.",
            "Shape is domain-dependent: microservices and frontends often favour more integration (the testing trophy) because the wiring is the risk.",
            "Flakiness compounds upward: async, network, browser and time make E2E the least trustworthy layer.",
            "More E2E tests feel like more quality but mostly buy slower feedback and more retries.",
        ],
        "architecture": [
            "unit: function under test + fakes -> one behaviour, milliseconds",
            "integration: app + real database / in-process HTTP client -> wiring and contracts, tenths of a second",
            "e2e: browser or full stack + real journey -> user-visible confidence, seconds",
            "feedback loop: edit -> fastest failing layer -> fix -> re-run the whole suite before merge",
            "gate: a runtime budget per layer, not only a coverage number",
        ],
        "worked_example": (
            "Both suites in the code have seven tests, yet the pyramid runs in 6.64s and the cone "
            "in 30.31s. In the pyramid, one E2E test is 14.3% of the tests but 90.4% of the "
            "runtime; in the cone, five E2E tests are 71.4% of the tests and 99.0% of the "
            "runtime, and the suite misses a 20-second feedback budget. The lesson: count tests "
            "at your peril - weight them by what they cost. The cone is not wrong because it has "
            "E2E tests; it is wrong because almost nothing is tested below them, so every failure "
            "is expensive and every fast edit has no fast guard."
        ),
        "skeleton": """from collections import Counter

LAYER_SECONDS = {"unit": 0.01, "integration": 0.3, "e2e": 6.0}

PYRAMID = [
    ("unit", "price rounds to 2 decimals"),
    # TODO: more unit tests
    ("integration", "order writes to the database"),
    ("e2e", "checkout journey"),
]

ICE_CREAM_CONE = [
    ("e2e", "login through the browser"),
    # TODO: keep adding e2e until the budget breaks
]


def report(name, suite, budget=20.0):
    # TODO: counts per layer, total seconds, share of tests and runtime, budget check
    ...


report("pyramid", PYRAMID)
report("ice-cream cone", ICE_CREAM_CONE)
""",
        "implementation": """from collections import Counter

LAYER_SECONDS = {"unit": 0.01, "integration": 0.3, "e2e": 6.0}

PYRAMID = [
    ("unit", "price rounds to 2 decimals"),
    ("unit", "parser rejects empty input"),
    ("unit", "email validator rejects spaces"),
    ("unit", "score weights sum to 1"),
    ("integration", "order writes to the database"),
    ("integration", "payment client timeout is handled"),
    ("e2e", "checkout journey"),
]

ICE_CREAM_CONE = [
    ("e2e", "login through the browser"),
    ("e2e", "search returns results"),
    ("e2e", "checkout journey"),
    ("e2e", "profile save"),
    ("e2e", "settings toggle"),
    ("integration", "order writes to the database"),
    ("unit", "price rounds to 2 decimals"),
]


def report(name, suite, budget=20.0):
    counts = Counter(layer for layer, _ in suite)
    total = sum(LAYER_SECONDS[layer] for layer, _ in suite)
    print(f"{name}: {len(suite)} tests, {total:.2f}s total")
    for layer in ("unit", "integration", "e2e"):
        n = counts[layer]
        layer_time = sum(LAYER_SECONDS[l] for l, _ in suite if l == layer)
        label = "test " if n == 1 else "tests"
        print(
            f"  {layer:<11} {n:2d} {label} {100 * n / len(suite):5.1f}% of tests"
            f"  {100 * layer_time / total:5.1f}% of runtime"
        )
    print(f"  fits a {budget:.0f}s feedback budget: {total <= budget}")


report("pyramid", PYRAMID)
report("ice-cream cone", ICE_CREAM_CONE)""",
        "line_notes": [
            "Layer seconds are a model of measured cost, not a law: replace them with your suite's timings.",
            "Counter makes the shape visible: how many tests sit at each layer.",
            "The same total count hides the difference; the runtime share is the number that matters.",
            "The budget check turns the argument into a pass/fail gate instead of an opinion.",
            "The two suites differ only in composition, which is exactly the variable the pyramid is about.",
        ],
        "expected_output": """pyramid: 7 tests, 6.64s total
  unit         4 tests  57.1% of tests    0.6% of runtime
  integration  2 tests  28.6% of tests    9.0% of runtime
  e2e          1 test   14.3% of tests   90.4% of runtime
  fits a 20s feedback budget: True
ice-cream cone: 7 tests, 30.31s total
  unit         1 test   14.3% of tests    0.0% of runtime
  integration  1 test   14.3% of tests    1.0% of runtime
  e2e          5 tests  71.4% of tests   99.0% of runtime
  fits a 20s feedback budget: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A suite that used to take 40 seconds now takes 6 minutes and fails one in five "
            "runs. Do not start by adding retries. First build a per-file table of runtime and "
            "failure rate (pytest --durations=20 -q), then classify the slowest tests by layer. "
            "Typical findings: an E2E test per form field; a unit test that starts a browser "
            "because a fixture is session-scoped; tests sharing a database that run in file "
            "order; a sleep instead of waiting for a condition. Fix the cheapest cause first: "
            "move a case down a layer (assert the routing logic in a unit test, keep one E2E for "
            "the journey), scope the expensive fixture to the tests that need it, replace sleeps "
            "with condition waits, and isolate state. Re-measure the same command before and "
            "after; retries only hide the flake."
        ),
        "followups": [
            {
                "q": "Why not just write end-to-end tests, since they test what users do?",
                "a": "Because each one is slow, flaky and vague when it fails. With only E2E you get a 30-second feedback loop and no idea whether the bug is in pricing, the repository or the template. The pyramid is not anti-E2E; it says put a behaviour at the lowest layer that can catch it and keep E2E for the journeys only the whole system can prove.",
            },
            {
                "q": "Where does the testing trophy fit?",
                "a": "Frontend-heavy and microservice systems often get more value from integration tests than from isolated units, because the wiring - components together, service plus database - is where the bugs are. The trophy is the same cost/feedback argument with a different measured shape; what stays constant is 'test at the boundary where the risk lives', not a fixed ratio.",
            },
            {
                "q": "How do you decide whether a failing checkout test is a unit or an integration problem?",
                "a": "Read the failure: if a pure function's assertion fails it is a unit problem; if the route returns 500 because SQL or serialisation broke it is integration; if only the browser journey fails it is E2E or environment. A quick bisection - call the service directly, then the route with TestClient, then the browser - locates the layer faster than re-running the E2E.",
            },
            {
                "q": "What is the ice-cream cone and why is it the dangerous anti-pattern?",
                "a": "Mostly manual and E2E tests with few below: the suite is slow, flaky and every failure is expensive to diagnose. It grows naturally because adding an E2E per feature is easy and feels thorough. The code shows the consequence: seven tests, 30 seconds, 99% of the time in the top layer.",
            },
            {
                "q": "How do contract tests fit into the shape?",
                "a": "They sit between integration and E2E: each consumer-provider pair is checked against the same contract without deploying the whole system. They catch the wiring that unit tests mock away at a fraction of E2E cost, so they belong in the middle layer, not as more browser tests.",
            },
        ],
        "spoken_answer": (
            "The test pyramid is a cost/feedback heuristic: many fast unit tests, fewer "
            "integration tests and a few end-to-end tests. Each layer answers a different "
            "question - does this function behave, do the pieces wire together, does the user "
            "journey work - and the cost of a test grows as you go up. I classify tests by the "
            "boundary they cross, measure runtime and flake rate per layer, and put each "
            "behaviour at the lowest layer that can catch it. Integration tests are where SQL, "
            "serialisation and dependency wiring get caught; E2E is reserved for a handful of "
            "critical journeys. In the repo's own suite the E2E layer is four Playwright tests "
            "while hundreds of cheaper tests cover the rest, which is the shape I would defend. "
            "The anti-pattern is the ice-cream cone: mostly slow E2E, so feedback is slow and "
            "every failure is vague."
        ),
        "project_drill": [
            {
                "q": "tests/conftest.py sets JOB_AGENT_DATA_DIR, DATABASE_URL, AGENT_LIVE_SUBMIT=0, an unreachable OLLAMA_HOST and SMTP_ENABLED=0 before importing app. Why before the imports?",
                "a": "Because settings, the SQLAlchemy engine and the app are built at import time; get_settings is lru-cached and the engine is created from DATABASE_URL. Setting the environment after import would leave tests pointed at the real data directory or a live service. It also makes the suite hermetic: no network, no mail, no live submissions.",
            },
            {
                "q": "The same file has a session-scoped _schema fixture but an autouse function-scoped clean_db. Why both?",
                "a": "init_db runs once per session because creating tables is expensive and the schema does not change between tests. clean_db drops and recreates all tables before every test so no test can see another's rows - isolation at the cheapest scope that preserves it. A shared mutable database is exactly the cross-test coupling that produces order-dependent flakes.",
            },
            {
                "q": "docs/TEST_RESULTS.md records 344 passed in 3440.61s (57 minutes). What does that argue about the suite's shape?",
                "a": "That the expensive layers dominate: 344 tests taking almost an hour is not a fast-feedback suite even if most tests are unit. The document lists only 4 Playwright E2E tests, but I should not guess their share without per-test timings - the honest move is to measure with --durations rather than attribute the hour to a layer.",
            },
            {
                "q": "tests/test_coach_coding.py parametrizes PYTHON_EXERCISES, SQL_EXERCISES, STATIC_EXERCISES and JAVA_EXERCISES with ids by slug. Why is that the pyramid's middle in disguise?",
                "a": "Each parametrized case is a cheap, isolated check of one exercise against its harness - many fast cases from one test function. Parametrization gives each case its own id and failure, so a broken exercise is named by slug instead of hiding in one aggregate failure. It is a unit-level portfolio generated from data, which is how you get breadth without writing dozens of near-identical functions.",
            },
            {
                "q": "tests/test_apply_e2e.py has only 4 Playwright tests, covering a full submission to the local harness, a CAPTCHA pause, a missing resume refusal and a dry run that fills but never submits. Why are these the right things to spend E2E on?",
                "a": "Each asserts a safety-critical, cross-component behaviour no unit test can prove: the real browser path, the pause instead of a bypass, the refusal, and the no-submit guarantee. They are few, they protect the risky journeys, and each has a clear failure meaning. That is the criterion for the top layer - not 'one per feature'.",
            },
        ],
        "exercise": (
            "Run the script. Then add two more unit tests to the cone and one more E2E test to "
            "the pyramid, and explain which suite changes shape and which only changes size."
        ),
        "common_errors": [
            "Counting tests instead of weighting by runtime and flake rate",
            "One E2E test per feature or form field",
            "Unit tests that mock every collaborator, so they verify the mocks",
            "Shared mutable fixtures that make tests order-dependent",
            "Treating a flaky E2E failure as a product bug",
        ],
        "modifications": [
            "Replace the modelled seconds with your suite's real --durations numbers.",
            "Add a per-layer flake rate and a gate that fails above 2%.",
            "Move one E2E assertion into an integration test and note what confidence changed.",
            "Model the testing trophy (more integration) and compare the feedback budget.",
        ],
        "challenge": (
            "Classify this repository's tests into unit, integration and E2E with evidence from "
            "their imports and fixtures, measure the runtime share of each layer, and propose "
            "one test to move down a layer with the confidence you would lose."
        ),
        "interview": [
            {"q": "How would you decide the right balance of unit, integration and E2E tests?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Your CI suite takes an hour - how do you speed it up without losing confidence?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why do E2E tests flake, and what do you do about it?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "test-property": {
        "depth": "full",
        "intro": (
            "In one sentence: a property test asserts an invariant over many generated inputs "
            "instead of checking a hand-written example, and shrinks a failing input to the "
            "smallest counterexample. This lesson covers the mechanism, the trade-offs, working "
            "code with a hand-rolled runner and shrinker, a real debugging case and the "
            "follow-ups."
        ),
        "what": (
            "Property-based testing: you describe what must always hold (round-trip, "
            "idempotence, length preservation, ordering invariants, never raising), a generator "
            "produces inputs, and the runner searches for a violation. When one fails, the "
            "shrinker simplifies it - remove characters, lower numbers - while the property "
            "still fails, so the report is a minimal, readable counterexample rather than a "
            "random 17-character blob."
        ),
        "why": (
            "Example tests check the cases you thought of; properties check the space you "
            "described. For parsers, codecs, serialisers and maths, the interesting bugs live "
            "at boundaries you did not enumerate - a two-digit run count, an empty list, a "
            "unicode space. Shrinking is what makes the failure actionable. It complements "
            "examples: examples document intent and pin regressions; properties explore and "
            "find the unknown."
        ),
        "where": [
            "encode/decode and parse/format round-trips",
            "Normalisation functions: idempotence and output invariants",
            "Sorting, deduplication and aggregation: length and ordering properties",
            "State machines: after any sequence of operations, an invariant still holds",
            "Query builders: a generated query never produces invalid syntax",
        ],
        "how": [
            "State the property as a predicate over one input; make it total (return True/False, do not raise for expected edge cases).",
            "Write a generator with a fixed seed and a distribution that reaches interesting values - runs, empty input, boundaries.",
            "Run N samples; log the seed so any failure is reproducible.",
            "On failure, shrink: try deletions, then simplifications, accepting a candidate only if it still fails.",
            "Report the minimal case, the original and the seed; add the minimal case as an example test forever.",
            "Keep properties independent and small: one invariant per property.",
        ],
        "tradeoffs": [
            "Generator quality vs time: a weak generator passes and proves little; a strong one fails fast but needs tuning.",
            "Randomness vs reproducibility: a fixed seed is repeatable but explores one path; CI can vary the seed and log it.",
            "Shrinking is greedy: it finds a local minimum, not necessarily the global smallest - the code shows exactly that.",
            "Runtime grows with samples and input size; properties are slower than one example.",
            "Vacuous properties pass on empty input and prove nothing; assert preconditions or generate non-empty inputs.",
            "It complements, not replaces, example tests and coverage.",
        ],
        "architecture": [
            "generator(seed) -> samples -> property oracle -> pass/fail",
            "failure -> shrink candidates (delete, simplify) -> still fails? keep -> repeat",
            "report: minimal input + seed + failure count",
            "regression: the minimal input becomes a permanent example test",
        ],
        "worked_example": (
            "The run-length codec is correct for single-digit runs but decode reads only one "
            "digit of the count. After two generated samples a 17-character string fails. The "
            "shrinker deletes characters while the round-trip still fails, reaching ten "
            "identical characters, then tries to simplify each character: replacing one 'b' "
            "with 'a' splits the run into two shorter runs and passes, so it stops. The result "
            "'bbbbbbbbbb' is length-minimal - one character shorter passes - but not canonical: "
            "'aaaaaaaaaa' fails just as well. That is shrinking in one line: greedy, effective, "
            "not exhaustive."
        ),
        "skeleton": """import random

ALPHABET = "ab"


def encode(text):
    # TODO: run-length encode
    ...


def decode(code):
    # TODO: run-length decode
    ...


def gen_text(rng):
    # TODO: random runs of 1-12 characters
    ...


def round_trip(text):
    # TODO: the property
    ...


def shrink(text):
    # TODO: delete and simplify while the property fails
    ...

# TODO: search for a failure with a fixed seed, shrink it, print the result
""",
        "implementation": """import random

ALPHABET = "ab"


def encode(text):
    out, i = [], 0
    while i < len(text):
        j = i
        while j < len(text) and text[j] == text[i]:
            j += 1
        out.append(f"{text[i]}{j - i}")
        i = j
    return "".join(out)


def decode(code):
    out, i = [], 0
    while i < len(code):
        ch = code[i]
        has_count = i + 1 < len(code) and code[i + 1].isdigit()
        count = int(code[i + 1]) if has_count else 1
        out.append(ch * count)
        i += 2 if has_count else 1
    return "".join(out)


def gen_text(rng):
    return "".join(
        rng.choice(ALPHABET) * rng.randint(1, 12) for _ in range(rng.randint(1, 3))
    )


def round_trip(text):
    return decode(encode(text)) == text


def shrink(text):
    steps = 0
    changed = True
    while changed:
        changed = False
        for i in range(len(text)):
            candidate = text[:i] + text[i + 1:]
            if candidate and not round_trip(candidate):
                text, steps, changed = candidate, steps + 1, True
                break
        if changed:
            continue
        for i, ch in enumerate(text):
            if ch != ALPHABET[0]:
                candidate = text[:i] + ALPHABET[0] + text[i + 1:]
                if not round_trip(candidate):
                    text, steps, changed = candidate, steps + 1, True
                    break
    return text, steps


rng = random.Random(11)
for samples in range(1, 101):
    text = gen_text(rng)
    if not round_trip(text):
        break

small, steps = shrink(text)
print("example tests pass:", [round_trip(t) for t in ("a", "ab", "bb")])
print("samples before failure:", samples)
print("first failure:", repr(text))
print("shrunk failure:", repr(small), "in", steps, "steps")
print("still fails:", not round_trip(small))
print("one char shorter passes:", all(round_trip(small[:i] + small[i + 1:]) for i in range(len(small))))
print("sorted is idempotent:", all(sorted(sorted(xs)) == sorted(xs) for xs in ([3, 1, 2], [], [5, 5], [0, -1])))""",
        "line_notes": [
            "encode always writes the count, so a run of ten becomes 'a10'.",
            "decode reads a single digit - the bug is a boundary, not a typo.",
            "The generator biases towards long runs so the failure is found in two samples.",
            "shrink accepts a candidate only while the property still fails; that is the definition.",
            "The final report checks minimality by testing every one-character deletion.",
        ],
        "expected_output": """example tests pass: [True, True, True]
samples before failure: 2
first failure: 'bbbbbbbbbbbaabbbbb'
shrunk failure: 'bbbbbbbbbb' in 8 steps
still fails: True
one char shorter passes: True
sorted is idempotent: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A property fails in CI but passes locally. First check reproducibility: is the "
            "seed logged? Do not re-run until it passes. Common causes in order: (1) the "
            "generator uses the global random module or wall-clock state, so the sample "
            "sequence differs per machine; (2) the property depends on dict ordering or a "
            "timezone; (3) floating-point sums differ by platform; (4) the shrinker is not "
            "deterministic. Fix by passing an explicit random.Random(seed) through the "
            "generator, logging the seed in the failure message, making the property "
            "deterministic, and only then investigating the actual counterexample. A property "
            "you cannot reproduce is worse than an example test: it gives you a random input "
            "and no story."
        ),
        "followups": [
            {
                "q": "When is property-based testing a bad fit?",
                "a": "UI journeys, side-effecting workflows, anything with an expensive oracle or a property you cannot state. Examples and E2E are better there. Properties shine for pure functions with clear invariants.",
            },
            {
                "q": "What makes a good property?",
                "a": "One that is true by the domain's definition, not by implementation detail: round-trip, idempotence, equivalence to a slow reference implementation, structural invariants (length, sortedness), and metamorphic relations (adding an element to a set does not change membership).",
            },
            {
                "q": "How do you keep a property test reproducible?",
                "a": "Explicit seed, logged on failure, no global state, deterministic generator and shrinker, fixed environment. The seed plus the generator code is the whole reproduction recipe.",
            },
            {
                "q": "Why does shrinking stop at a local minimum?",
                "a": "It only accepts single-step simplifications. The ten b's cannot become a's one character at a time because each replacement splits the run and passes. A structural shrinker that replaced the whole input with a canonical run would find the better case. It is the trade-off between a simple shrinker and a high-quality one.",
            },
            {
                "q": "Does it replace unit tests?",
                "a": "No. Examples document the contract and pin regressions; properties explore. The normal workflow is: a property finds a failure, you shrink it, and you keep the minimal case as an example test. Coverage still matters too - a property over the wrong function proves nothing.",
            },
        ],
        "spoken_answer": (
            "Property-based testing states invariants instead of examples: for all inputs, "
            "decode(encode(x)) equals x, sorting twice equals sorting once, normalising twice "
            "equals normalising once. A generator produces inputs from a seeded RNG, the runner "
            "checks the property on each, and when one fails a shrinker simplifies the input "
            "while the failure persists. That last step is the point - instead of a random "
            "17-character blob you get a minimal counterexample you can read and keep as a "
            "regression test. I use it for parsers, codecs and pure domain functions, and I keep "
            "example tests alongside because properties don't document intent. The pitfall is a "
            "weak generator that passes and proves nothing, and a property that is only "
            "accidentally true."
        ),
        "project_drill": [
            {
                "q": "tests/test_scoring_regressions.py parametrizes four 'B.Tech only' wordings and asserts each is rejected. Is that a property test?",
                "a": "No - it is a table of examples. The property hiding in it would be 'for any wording that states an engineering-only requirement, a BCA/MCA profile is never eligible'. The table checks four phrasings; a generator over phrasings, or a metamorphic check that adding an engineering-only sentence never turns rejection into acceptance, would explore more. The table is still valuable as the regression pin.",
            },
            {
                "q": "tests/test_coach_coding.py parametrizes over every exercise. What invariant does that approximate, and what does it miss?",
                "a": "It approximates 'every exercise's reference solution passes its own harness and every wrong solution fails' across the catalogue - a data-driven property over exercises. It misses adversarial inputs the harness did not generate, and it cannot show the case set is complete; a property over randomly generated inputs for one exercise would complement it.",
            },
            {
                "q": "requirements.txt lists pytest but not hypothesis. What does that mean for adding property tests here?",
                "a": "It means property testing is not currently part of the stack; adding Hypothesis would be a new dependency and a new style. The hand-rolled runner in this lesson works for pure functions with a few invariants, and staying stdlib keeps the lesson runnable. For production, a framework with built-in strategies and shrinking is worth the dependency.",
            },
            {
                "q": "app/domain/text.py has normalize, clean_text and parse_experience_years. Which properties would you state for each?",
                "a": "normalize: idempotent (normalize(normalize(x)) == normalize(x)), with no leading/trailing spaces and no double spaces in the output. clean_text: the output contains no HTML tags and no double spaces, and it never raises for any string. parse_experience_years: always None or a non-negative float, and never a value from a sentence about the company's own years - the bug class its docstring warns about.",
            },
            {
                "q": "tests/conftest.py recreates the database for every test. How does that help a property test that runs many cases?",
                "a": "A property runs dozens of generated cases inside one test; state left by one case would leak into the next and make the failing sample depend on order. The autouse clean_db gives each test a fresh schema, so the only state is what the case itself creates. For pure functions the fixture is irrelevant; for properties over the API or a repository it is what makes the seed reproducible.",
            },
        ],
        "exercise": (
            "Run it. Then add a shrink step that replaces the whole input with a run of 'a' of "
            "the same length and explain why the reported result changes."
        ),
        "common_errors": [
            "Using the global random module so failures cannot be reproduced",
            "A property that passes only because the generator never produces interesting inputs",
            "Asserting an implementation detail instead of a domain invariant",
            "Forgetting to add the shrunk case as a regression example",
            "Treating one green property run as proof of correctness",
        ],
        "modifications": [
            "Log the seed and run 200 samples with a random seed in CI.",
            "Add a second property: encode never raises, and decode(encode(x)) has the same length as x for runs under 10.",
            "Improve the shrinker with a structural candidate and compare the minimal cases.",
            "Replace the RLE codec with a date-parser round-trip.",
        ],
        "challenge": (
            "Pick a pure function in app/domain/text.py, state three properties (at least one "
            "metamorphic), implement a tiny generator and run it - then decide honestly whether "
            "the property found more than the existing example tests."
        ),
        "interview": [
            {"q": "What is property-based testing and when would you use it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How does shrinking work?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you make a failing randomized test reproducible?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-caching": {
        "depth": "full",
        "intro": (
            "In one sentence: a cache is a copy of data kept closer to the reader, and every "
            "cache is a bet that stale data is acceptable or that you can invalidate it "
            "correctly. This lesson covers where caches live, cache-aside vs write-through, TTL "
            "vs versioned keys, working code, a stale-price debugging case and the follow-ups."
        ),
        "what": (
            "A cache stores a value so a later read avoids the slower source. The design "
            "questions are what to cache, where (client, CDN, application memory, database), "
            "how long (TTL), and how a write makes the copy wrong - invalidation. Eviction "
            "decides what leaves when capacity is full."
        ),
        "why": (
            "Latency and load: a hit is microseconds where a database or API call is "
            "milliseconds to seconds, and a hot key can be served thousands of times. Cost: "
            "fewer model or API calls. But the copy can be stale, leak between users if the key "
            "is wrong, or stampede when it expires. Stale data is a correctness bug, not a "
            "performance bug - which is why 'just add a cache' is not a free win."
        ),
        "where": [
            "Per-process settings and config (lru_cache)",
            "Recruitment or search API responses with a short TTL",
            "LLM status and health checks reused across requests",
            "CDN for static assets",
            "Database buffer pool and ORM identity map (caches you already use without naming)",
            "Per-user dashboards where the tenant id must be part of the key",
        ],
        "how": [
            "Name the source of truth and the key: it must include every dimension that changes the answer (entity, tenant, filters, version).",
            "Read path (cache-aside): look up the key -> hit? return -> miss? read source, store with TTL, return.",
            "Write path: write through (source and cache together), write behind (queue, risk of loss), or write around plus invalidate.",
            "Invalidate by TTL (simple, bounded staleness), explicit purge (precise but easy to miss), or versioned keys (old entries become unreachable).",
            "Bound memory with eviction (LRU) and a maximum size.",
            "Protect the miss path: single-flight or a lock so N concurrent misses do not all hit the source.",
            "Measure hit rate, age and source load; a cache without metrics is a guess.",
        ],
        "tradeoffs": [
            "Freshness vs latency vs load: pick two for a given key.",
            "TTL vs invalidation: TTL is simple and self-healing but serves stale data for the whole window; purge is immediate but every writer must do it.",
            "Cache-aside vs write-through: aside is simple and caches only what is read; write-through keeps the cache fresh but slows writes and caches unused keys.",
            "Write-behind is the fastest write path, but data can be lost on crash and the cache is now a queue.",
            "Per-process vs shared: local is fast and isolated; shared (Redis) is consistent across workers but adds a network hop and a failure mode.",
            "Stale-if-error keeps a site up but serves old data exactly when correctness is doubtful.",
        ],
        "architecture": [
            "read: client -> CDN -> app cache -> database",
            "write: app -> database -> (purge | version bump | write-through)",
            "keys: entity:tenant:version -> value + expiry",
            "metrics: hits, misses, age, evictions, source calls",
        ],
        "worked_example": (
            "The code starts cold: get 1 misses (one database read), get 2 hits. The database "
            "is then set to 120, but the next cached get still returns 100 - a TTL cannot know "
            "about a write. After 31 seconds the entry expires and the read returns 120. An "
            "explicit purge after the next write returns 150 immediately. Then a version bump "
            "leaves the old key holding 150 while the new key reads 200: the stale copy exists "
            "but is unreachable. A write-through put keeps the cache fresh without a read. "
            "Final counters: 3 hits and 5 misses - the cache did its job, but only the "
            "invalidation strategy decided whether it told the truth."
        ),
        "skeleton": """class Clock:
    # TODO: fake time so the demo is deterministic
    ...


class Database:
    # TODO: rows and a read counter
    ...


class CacheAside:
    def get(self, key):
        # TODO: hit -> return; miss -> read db, store with ttl
        ...

    def purge(self, key):
        ...

# TODO: show stale read, ttl expiry, purge, versioned key, write-through
""",
        "implementation": """class Clock:
    def __init__(self):
        self.now = 0.0

    def advance(self, seconds):
        self.now += seconds


class Database:
    def __init__(self):
        self.rows = {"price": 100}
        self.reads = 0

    def read(self, key):
        self.reads += 1
        return self.rows[key.split(":")[0]]

    def write(self, key, value):
        self.rows[key] = value


class CacheAside:
    def __init__(self, db, clock, ttl=30.0):
        self.db, self.clock, self.ttl = db, clock, ttl
        self.entries = {}
        self.hits = self.misses = 0

    def get(self, key):
        entry = self.entries.get(key)
        if entry and self.clock.now < entry[0]:
            self.hits += 1
            return entry[1]
        self.misses += 1
        value = self.db.read(key)
        self.entries[key] = (self.clock.now + self.ttl, value)
        return value

    def purge(self, key):
        self.entries.pop(key, None)


class WriteThrough(CacheAside):
    def put(self, key, value):
        self.db.write(key, value)
        self.entries[key] = (self.clock.now + self.ttl, value)


clock = Clock()
db = Database()
cache = CacheAside(db, clock)

print("get 1:", cache.get("price"), "| db reads:", db.reads)
print("get 2:", cache.get("price"), "| db reads:", db.reads)

db.write("price", 120)
print("db now 120, cached get:", cache.get("price"))
clock.advance(31)
print("31s later, get:", cache.get("price"), "| db reads:", db.reads)

db.write("price", 150)
cache.purge("price")
print("purged, get:", cache.get("price"))

versions = {"price": 1}


def key(name):
    return f"{name}:v{versions[name]}"


print("versioned get:", cache.get(key("price")))
db.write("price", 200)
versions["price"] += 1
print("old key still cached:", cache.get("price:v1"))
print("new key get:", cache.get(key("price")))

through = WriteThrough(db, clock)
through.put("price", 250)
print("write-through get:", through.get("price"), "| db reads:", db.reads)
print("cache hits:", cache.hits, "misses:", cache.misses)""",
        "line_notes": [
            "The clock is injected so TTL behaviour is deterministic and testable - the same trick as a clock in a production cache test.",
            "db.reads counts source traffic: the number the cache exists to reduce.",
            "get stores (expiry, value), so a hit is one comparison against the clock.",
            "A purge is the only thing here that reacts to a write; TTL cannot.",
            "The versioned key makes stale entries unreachable without deleting them - they expire on their own.",
            "WriteThrough.put writes both, so the next read is a hit with the new value.",
        ],
        "expected_output": """get 1: 100 | db reads: 1
get 2: 100 | db reads: 1
db now 120, cached get: 100
31s later, get: 120 | db reads: 2
purged, get: 150
versioned get: 150
old key still cached: 150
new key get: 200
write-through get: 250 | db reads: 5
cache hits: 3 misses: 5""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An admin edits a price and users still see the old one. Work from the outside in: "
            "is the response cached by the browser or CDN (check headers), by the app process "
            "(log the key and hit/miss), by the ORM identity map (same session?), or by a "
            "materialised view? Then check the key: does it include the entity and tenant? Is "
            "the invalidation on the write path actually called (grep the writer, not the "
            "cache)? Is the TTL longer than someone assumed? Is the clock monotonic? Do not "
            "start by lowering the TTL - that hides the bug and raises load. Fix with purge on "
            "write or a version bump, add a hit/miss metric with the key, and a test that "
            "writes then reads through the cache."
        ),
        "followups": [
            {
                "q": "Cache-aside, write-through or write-behind?",
                "a": "Cache-aside for read-mostly data where a miss is acceptable: simple, only caches what is used, and the source stays authoritative. Write-through when reads must see the write immediately and the write rate is modest. Write-behind for high write throughput, accepting that a crash can lose queued writes - only for data you can reconstruct or tolerate losing.",
            },
            {
                "q": "Why versioned keys instead of deleting the old entry?",
                "a": "Deleting works if every writer knows every key. Versions make the old value unreachable even when a purge is missed, and they close a race: a slow reader can repopulate an old key after a purge, but it cannot make a reader look at a retired version. The cost is garbage until TTL.",
            },
            {
                "q": "What is a cache stampede and how do you prevent it?",
                "a": "Many concurrent misses for the same hot key all hit the source at once when the entry expires. Prevent it with a per-key lock or single-flight, early refresh before expiry, jittered TTLs so keys do not expire together, or stale-while-revalidate so one request refreshes while others read the old value.",
            },
            {
                "q": "When is stale data acceptable?",
                "a": "Product pages, feeds, counts, search results, LLM status - anywhere a few seconds of age changes nothing. It is not acceptable for balances, permissions, the price at checkout, or anything that must not cross a tenant. Decide per key with the business, not globally.",
            },
            {
                "q": "Why is a per-process cache dangerous with multiple workers?",
                "a": "Each worker has its own copy, so a purge or write in one does not reach the others and the user sees different values depending on which worker served the request. Use a shared cache for shared truth, or keep local caches for immutable data only.",
            },
        ],
        "spoken_answer": (
            "A cache is a copy of data kept closer to the reader. The read path is usually "
            "cache-aside: look up the key, return on a hit, otherwise read the source, store "
            "with a TTL and return. The write path is the hard part: you can write through, "
            "write behind, or write around and invalidate. TTL bounds staleness but cannot react "
            "to a write; an explicit purge is precise but every writer must do it; a versioned "
            "key makes old entries unreachable even if a purge is missed. Keys must include "
            "every dimension that changes the answer - tenant, filters, version - or the cache "
            "leaks the wrong user's data. You also need eviction, stampede protection and "
            "hit/miss metrics. I treat a cache as a correctness decision first: if I cannot say "
            "how it becomes fresh again, I do not add it."
        ),
        "project_drill": [
            {
                "q": "app/recruitment/service.py keeps _CACHE with CACHE_TTL_SECONDS = 600 and _cached_fetch returns list(cached[1]). Why copy the list?",
                "a": "The caller gets a new list, so appending to or clearing it cannot mutate the cached list itself. It is a shallow copy: the RawJob objects are shared, so mutating a job's fields would still corrupt the cache. Copy at the depth you mutate - a deep copy would be safe but expensive.",
            },
            {
                "q": "The same code stores time.monotonic() and compares against it. Why not time.time()?",
                "a": "monotonic never jumps backwards when the system clock is adjusted (NTP, manual change, daylight saving), so a TTL cannot become negative or huge. Wall-clock time is for displaying dates; elapsed-time measurement is for monotonic.",
            },
            {
                "q": "app/config.py marks get_settings with @lru_cache(maxsize=1). Why is that safe, and what must a test do?",
                "a": "Settings are read once per process and treated as immutable, so one instance avoids re-reading YAML and environment variables on every request. A test that changes environment variables must call get_settings.cache_clear() or it observes the old configuration - the cache outlives the test's expectations.",
            },
            {
                "q": "app/api/routes.py caches the LLM status for 120 seconds while app/coach/routes.py uses 300. What should decide a TTL?",
                "a": "How stale the value may be for its consumers and how expensive the source is. A status badge tolerates minutes; a price or permission does not. The two numbers differ because the pages have different freshness needs - the right TTL is a product decision, not a constant to copy.",
            },
            {
                "q": "The cache is a module-level dict and the app may run multiple workers. What breaks?",
                "a": "Each worker has its own cache, so clear_cache() or a write in one worker does not invalidate the others; the same request can see different values depending on routing. For shared truth use a shared store with explicit invalidation, or restrict local caches to immutable data. The single-process dev server hides this.",
            },
        ],
        "exercise": (
            "Run it. Then change the TTL to 5 seconds and re-run: which printed lines change? "
            "Then remove the purge and explain which user-visible bug returns."
        ),
        "common_errors": [
            "Caching without a TTL or invalidation on the write path",
            "A key that omits tenant, user or filter dimensions",
            "Returning the cached mutable object instead of a copy",
            "Using time.time() for TTLs",
            "Adding a cache to fix a slow query before measuring the query",
        ],
        "modifications": [
            "Add an LRU eviction bound and show what leaves.",
            "Add single-flight to get and a test with concurrent misses.",
            "Add stale-if-error and discuss when it is dangerous.",
            "Version the key by a hash of the query filters.",
        ],
        "challenge": (
            "Take one real read path in this repo, list every cache layer it crosses, and for "
            "each state the key, TTL, invalidation trigger and what stale data would mean. Then "
            "fix the weakest one with a test."
        ),
        "interview": [
            {"q": "How would you design the caching layer for a read-heavy product page?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you invalidate a cache correctly?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is a cache stampede and how do you prevent it?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-rate-limit": {
        "depth": "full",
        "intro": (
            "In one sentence: a rate limiter decides, per identity and per time window, whether "
            "a request may proceed, and the algorithm you choose decides whether bursts are "
            "allowed, smoothed or double-counted at the boundary. This lesson covers the "
            "mechanism, the algorithm trade-offs, working code, a 429 debugging case and the "
            "follow-ups."
        ),
        "what": (
            "A rate limiter is an admission-control gate: it keeps a counter (or tokens) per "
            "identity - user, IP, API key, tenant - and answers allow/deny with a retry hint. It "
            "protects availability and fairness and bounds cost; it is not authentication and "
            "not a queue."
        ),
        "why": (
            "One noisy client can exhaust a shared service; retries amplify overload; LLM and "
            "third-party calls cost money per request. Without a limiter a bad client is "
            "indistinguishable from a traffic spike. With one you get fairness, predictable "
            "cost, and a signal (429) instead of a timeout or an outage."
        ),
        "where": [
            "API gateways and per-tenant quotas",
            "Login and password-reset endpoints (abuse and credential stuffing)",
            "LLM calls and paid third-party APIs",
            "Outbound scrapers, for politeness per host",
            "Job-application submissions to the same employer",
        ],
        "how": [
            "Choose the identity and the limit: per user, per IP, per endpoint, per tenant; document it.",
            "Pick an algorithm by burst behaviour: fixed window (simple, boundary bursts), sliding window log/counter (smoother, more memory), token bucket (burst up to capacity, then steady refill), leaky bucket (smooths output).",
            "Store the counter where all instances see it if the limit must be global; increment atomically (Redis INCR/Lua) and set an expiry.",
            "Return 429 with Retry-After and useful headers; do not silently drop.",
            "Differentiate by endpoint cost: a login attempt and a cheap read are not one budget.",
            "Decide the failure mode: if the limiter store is down, fail open (availability) or closed (protection).",
            "Watch the limiter itself: allow/deny counts, retry storms, hot keys.",
        ],
        "tradeoffs": [
            "Fixed window is one counter and cheap, but allows up to twice the limit around the boundary.",
            "Sliding window is smoother but needs a log or two counters and more memory.",
            "Token bucket allows bursts (good for humans, bad for a shared database); leaky bucket smooths output (good for a fragile downstream).",
            "Per-IP is easy but unfair behind NAT; per-user needs identity and is bypassable with many accounts.",
            "A local limiter is fast but per-process; a shared limiter is globally correct but adds a network dependency and a hot key.",
            "Strict limits protect the service but reject legitimate bursts; generous limits do little.",
            "Retries without jitter turn a limit into a self-inflicted denial of service.",
        ],
        "architecture": [
            "client -> gateway -> limiter(key, cost) -> shared counter store -> allow/deny -> service",
            "deny: 429 + Retry-After; allow: proceed and consume",
            "observability: allowed/denied per key, store latency, hot keys",
        ],
        "worked_example": (
            "With 3 requests per 10 seconds, the fixed window allows three at t=1, 2, 3 and then "
            "denies; at t=10.1 the window resets and it allows again - five requests admitted "
            "across a short span, the boundary burst. The sliding window still sees the earlier "
            "hits at 10.1, denies with retry 0.9s, and only admits again at 11.1. The token "
            "bucket (capacity 3, refill 0.25/s) admits the post-idle requests at 9.9 and 10.1 "
            "because idle time refilled tokens, then denies at 11.1 with retry 1.9s: its burst "
            "is paid for, the fixed window's is not."
        ),
        "skeleton": """class FixedWindow:
    # TODO: bucket = int(t // window), counter, reset on a new bucket
    ...


class SlidingWindow:
    # TODO: keep timestamps, prune older than t - window
    ...


class TokenBucket:
    # TODO: refill by elapsed * rate, cap at capacity, consume one
    ...

# TODO: feed the same timeline to all three and print allow/deny with retry
""",
        "implementation": """class FixedWindow:
    def __init__(self, limit, window):
        self.limit, self.window = limit, window
        self.bucket, self.count = None, 0

    def allow(self, t):
        bucket = int(t // self.window)
        if bucket != self.bucket:
            self.bucket, self.count = bucket, 0
        if self.count < self.limit:
            self.count += 1
            return True, 0.0
        return False, (bucket + 1) * self.window - t


class SlidingWindow:
    def __init__(self, limit, window):
        self.limit, self.window, self.hits = limit, window, []

    def allow(self, t):
        self.hits = [hit for hit in self.hits if hit > t - self.window]
        if len(self.hits) < self.limit:
            self.hits.append(t)
            return True, 0.0
        return False, self.hits[0] + self.window - t


class TokenBucket:
    def __init__(self, capacity, rate):
        self.capacity, self.rate = capacity, rate
        self.tokens, self.last = capacity, 0.0

    def allow(self, t):
        self.tokens = min(self.capacity, self.tokens + (t - self.last) * self.rate)
        self.last = t
        if self.tokens >= 1:
            self.tokens -= 1
            return True, 0.0
        return False, (1 - self.tokens) / self.rate


fixed = FixedWindow(3, 10)
sliding = SlidingWindow(3, 10)
bucket = TokenBucket(3, 0.25)

print("limit: 3 per 10s; bucket: capacity 3, refill 0.25/s")
print(f"{'t':>5}  {'fixed':<17}{'sliding':<17}{'bucket'}")
for t in (1.0, 2.0, 3.0, 3.5, 9.9, 10.1, 11.1):
    cells = []
    for limiter in (fixed, sliding, bucket):
        ok, retry = limiter.allow(t)
        cells.append("ok" if ok else f"429 retry={retry:.1f}s")
    print(f"{t:5.1f}  {cells[0]:<17}{cells[1]:<17}{cells[2]}")""",
        "line_notes": [
            "The fixed window's state is one counter and one bucket id - that is why it is everywhere.",
            "The sliding window keeps the timestamps it needs to answer 'how many in the last 10s'.",
            "The token bucket separates capacity (burst) from rate (sustained), which is why it is the default for APIs.",
            "Retry is computed from the same state, so the client is told when a slot is plausible.",
            "Feeding the same timeline to all three is what makes the comparison honest.",
        ],
        "expected_output": """limit: 3 per 10s; bucket: capacity 3, refill 0.25/s
    t  fixed            sliding          bucket
  1.0  ok               ok               ok
  2.0  ok               ok               ok
  3.0  ok               ok               ok
  3.5  429 retry=6.5s   429 retry=7.5s   429 retry=1.5s
  9.9  429 retry=0.1s   429 retry=1.1s   ok
 10.1  ok               429 retry=0.9s   ok
 11.1  ok               ok               429 retry=1.9s""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Users report random 429s, or a client gets through more than the limit. Log for "
            "one identity: timestamp, algorithm state, allow/deny, Retry-After. Common causes in "
            "order: (1) the key is wrong - behind a proxy every request has the same IP, or a "
            "per-process limiter sees only a fraction of traffic; (2) read-modify-write is not "
            "atomic, so two workers both read '2' and both allow; (3) the window boundary gives "
            "the double burst (switch to sliding or token bucket); (4) retries ignore "
            "Retry-After and hammer; (5) the store expires keys early or never, so limits reset "
            "or leak. Fix atomicity first, then the algorithm, then the client backoff. Test "
            "with concurrent requests, not one at a time."
        ),
        "followups": [
            {
                "q": "Why does a fixed window allow twice the limit at the boundary?",
                "a": "Two windows each allow N around the edge, so N requests can pass at 9.9s and N more at 10.1s. Sliding windows or token buckets smooth that; the fixed window is still fine when the limit is advisory rather than protective.",
            },
            {
                "q": "Token bucket or leaky bucket?",
                "a": "Token bucket admits bursts up to capacity and then refills - good for interactive traffic. Leaky bucket queues and emits at a constant rate - good when the downstream is fragile and prefers smooth load. Choose by what the thing behind the limiter can tolerate.",
            },
            {
                "q": "Why 429 with Retry-After instead of just dropping?",
                "a": "The client can back off correctly; without it clients retry immediately and amplify the overload. Include remaining quota and reset time when you can - a 429 without a hint becomes a retry storm.",
            },
            {
                "q": "How do you build a distributed limiter?",
                "a": "A shared store with an atomic operation (INCR plus EXPIRE in a transaction or a Lua script), a key per identity and window, and a local fast path or shard to avoid one hot key. Decide explicitly what happens when the store is unavailable.",
            },
            {
                "q": "Per-IP or per-user?",
                "a": "Both, for different attacks: IP catches anonymous abuse but punishes NAT; user catches account abuse but is bypassed by many accounts. Use a cheap IP limit at the edge and a user/tenant limit closer to the resource.",
            },
        ],
        "spoken_answer": (
            "A rate limiter is admission control per identity: a counter or token state in a "
            "shared place, an allow/deny decision, and a 429 with Retry-After when denied. The "
            "algorithm matters: a fixed window is one counter but lets twice the limit through "
            "at the boundary, a sliding window fixes that with more state, and a token bucket "
            "separates burst capacity from sustained rate, which is why APIs favour it. In a "
            "distributed system the counter must be shared and updated atomically, and you must "
            "decide whether the limiter fails open or closed. I also watch the retry behaviour: "
            "a limiter plus synchronized retries is worse than the limiter alone. The point is "
            "to protect the service and be fair, not to reject as many requests as possible."
        ),
        "project_drill": [
            {
                "q": "app/discovery/base.py HttpClient._throttle sleeps to keep min_interval between requests. Why is that politeness, not a rate limiter?",
                "a": "It is client-side and per process: no counter, no 429, no shared state, and it cannot stop other clients. It protects the target from this crawler, which is good manners and part of robots.txt respect. A real limiter is enforced by the service or a shared store so every caller is bounded, and it answers 429 with Retry-After instead of silently sleeping.",
            },
            {
                "q": "app/recruitment/ats.py _get_json retries network errors, 429 and other statuses, but returns immediately on 401/403/404/410. Why?",
                "a": "Those are permanent for this request: retrying cannot fix a missing board or bad credentials, and it wastes time and load. 429 and 5xx are transient, so a bounded retry with backoff is reasonable. The code sleeps 1.5*(attempt+1) and ignores the Retry-After header - honouring it would be more correct than a guessed delay.",
            },
            {
                "q": "app/discovery/verification.py maps 401/403/429 to 'unverified - human check required' instead of retrying. How is that a different decision from the ATS client?",
                "a": "Verification decides whether a listing is real, so a blocked site is evidence you cannot verify, not something a retry fixes within the run. It records the status and asks for a human. The ATS client is fetching data and may retry a transient limit. Same 429, different purpose, different policy.",
            },
            {
                "q": "requests_per_second defaults to 1.0 in the fetch config. Two worker processes crawl in parallel - what is the effective rate?",
                "a": "About 2/s, because the throttle lives on each HttpClient instance in each process. The config is a per-worker courtesy, not a global quota. If the target needs a global rate, the limiter must live in a shared store keyed by host.",
            },
            {
                "q": "The agent retries failed fetches with a fixed linear sleep. Why add jitter?",
                "a": "Many clients that hit the same 429 retry in lockstep and re-create the spike. Jitter spreads retries over the window; exponential backoff with full jitter is the standard. A rate limit plus synchronized retries is worse than the limit alone.",
            },
        ],
        "exercise": (
            "Run it. Then set the token bucket rate to 1.0/s and explain why the 11.1 row "
            "changes. Then count how many requests each algorithm admits over the timeline."
        ),
        "common_errors": [
            "Enforcing the limit only on the client",
            "Non-atomic counter updates under concurrency",
            "Retrying without honouring Retry-After",
            "One global limit for cheap reads and expensive writes",
            "No expiry on the counter key, so the limit leaks or resets forever",
        ],
        "modifications": [
            "Add per-endpoint cost (a search costs 5, a read 1).",
            "Add a shared-store version with a lock or an atomic increment.",
            "Add jittered exponential backoff to the denied client.",
            "Compare a sliding window counter (two fixed windows weighted) with the log.",
        ],
        "challenge": (
            "Design the limiter for this job agent's outbound fetching: per-host politeness, a "
            "global budget, 429 handling with Retry-After, and a dashboard of allowed/denied. "
            "Implement the smallest version and prove it with a concurrent test."
        ),
        "interview": [
            {"q": "Design a rate limiter for an API.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Compare fixed window, sliding window and token bucket.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you rate limit in a distributed system?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-pdf-qa": {
        "depth": "full",
        "intro": (
            "In one sentence: a PDF question-answering project is an extraction pipeline feeding "
            "a retrieval pipeline feeding a citation-checked answer, and the valuable part is "
            "measuring which stage failed. This drill walks from page text to chunks to recall@k "
            "to a faithfulness check, using this repo's PDF rendering, document libraries and RAG "
            "content as the reference."
        ),
        "what": (
            "A grounded QA system over PDFs: extract text per page, clean it, chunk it with page "
            "metadata, retrieve the top-k chunks for a question, answer only from them with "
            "citations, refuse when evidence is missing, and evaluate retrieval (recall@k) "
            "separately from answer faithfulness."
        ),
        "why": (
            "PDFs store layout, not semantic text - columns, tables, headers and scanned pages "
            "all break naive extraction. A fluent answer is not evidence of grounding. "
            "Interviewers use this project to see whether you can find the failing stage "
            "(extraction, chunking, retrieval, prompt) instead of adding features. The repo's own "
            "PDF code shows the same theme from the rendering side: PDF output is a best-effort "
            "artifact with an HTML fallback."
        ),
        "where": [
            "Study assistant over lecture PDFs",
            "Internal policy or contract search",
            "Onboarding handbook QA",
            "Resume parsing (the sibling project, already deep-covered as proj-resume-parser)",
        ],
        "how": [
            "Extract per page and keep the page number; log pages with zero text (scanned images).",
            "Clean headers, footers and hyphenation without destroying structure you can keep.",
            "Chunk on sentences or headings; every chunk carries id, page and source.",
            "Index chunks with a lexical and/or vector retriever; start lexical for a tiny corpus.",
            "Retrieve top-k, optionally rerank, and keep only evidence above a threshold.",
            "Build a prompt with numbered chunks and an explicit refusal rule; require citations.",
            "Answer extractively or with a model; check that the cited chunk supports the answer.",
            "Evaluate: labelled question -> expected chunk id for recall@k; answers -> faithfulness.",
            "Show retrieved chunks and scores in the UI so a wrong answer is debuggable.",
        ],
        "tradeoffs": [
            "Small chunks retrieve precisely but lose context; large chunks keep context but dilute matching and cost tokens.",
            "Extractive answers are faithful by construction but read poorly; generated answers are fluent but need citation checks.",
            "More top-k raises recall and noise; a reranker buys precision at latency.",
            "OCR for scanned PDFs adds cost and errors; skipping them hides half the corpus.",
            "Lexical retrieval is exact and cheap but misses morphology; embeddings handle paraphrase but need a model and re-indexing.",
            "Page-level citations are checkable but coarse; sentence-level needs better chunk metadata.",
        ],
        "architecture": [
            "offline: PDF -> per-page text -> clean -> chunks + metadata -> index",
            "online: question -> retrieve -> gate -> prompt -> answer + citation -> faithfulness check",
            "evaluation: labelled questions -> recall@k; answers -> citation support",
        ],
        "worked_example": (
            "The stipend question exposes a tie: 'stipend' appears in three chunks and the id "
            "order puts the vague p1#1 first, so recall@1 is 0.75 while recall@2 is 1.00. The "
            "answer is fluent and wrong - exactly why you print retrieved chunks before blaming "
            "the LLM. The faithfulness check then rejects 'first working day' because 'first' is "
            "not in the cited chunk, while the correct sentence passes. This is the whole project "
            "in miniature: retrieval failure is measurable, and answer failure is checkable."
        ),
        "skeleton": """import re

PAGES = {1: "The internship runs for 12 weeks. Interns receive a monthly stipend."}

def terms(text):
    # TODO: lowercase words minus stopwords
    ...

def sentence_chunks(pages):
    # TODO: keep id and page per sentence
    ...

def retrieve(question, k=2):
    # TODO: overlap score, rank, drop zero-score
    ...

def answer(question, k=2):
    # TODO: refuse with no evidence, else text + citation
    ...

# TODO: labelled set, recall@k, faithfulness check
""",
        "implementation": r"""import re

PAGES = {
    1: "The internship runs for 12 weeks. Interns receive a monthly stipend.",
    2: "Stipend payments are made on the last working day of the month. Travel is reimbursed separately.",
    3: "Applications close on 30 June. Scanned certificates are accepted as PDF.",
    4: "Stipend questions go to payroll.",
}
STOP = {"a", "an", "as", "at", "for", "in", "is", "of", "on", "the", "to", "what", "when", "how"}


def terms(text):
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOP


def sentence_chunks(pages):
    chunks = []
    for page, text in pages.items():
        for n, sentence in enumerate(re.split(r"(?<=\.)\s+", text)):
            if sentence.strip():
                chunks.append({"id": f"p{page}#{n}", "page": page, "text": sentence.strip()})
    return chunks


CHUNKS = sentence_chunks(PAGES)


def retrieve(question, k=2):
    query = terms(question)
    scored = [(len(query & terms(chunk["text"])), chunk) for chunk in CHUNKS]
    ranked = sorted(scored, key=lambda pair: (-pair[0], pair[1]["id"]))
    return [(score, chunk) for score, chunk in ranked[:k] if score]


def answer(question, k=2):
    hits = retrieve(question, k)
    if not hits:
        return "No evidence in the document.", None
    chunk = hits[0][1]
    return f"{chunk['text']} [{chunk['id']}]", chunk["id"]


LABELLED = [
    ("When is the stipend paid?", "p2#0"),
    ("How long is the internship?", "p1#0"),
    ("What certificates are accepted?", "p3#1"),
    ("Is there a gym?", None),
]


def recall_at(k):
    hits = 0
    for question, expected in LABELLED:
        got = [chunk["id"] for _, chunk in retrieve(question, k)]
        hits += expected in got if expected else not got
    return hits / len(LABELLED)


for question, expected in LABELLED:
    text, chunk_id = answer(question)
    print(f"Q: {question}")
    print(f"A: {text}")
    print(f"   expected {expected!r}, top chunk {chunk_id!r}")

print(f"recall@1: {recall_at(1):.2f}")
print(f"recall@2: {recall_at(2):.2f}")


def faithful(answer_text, chunk_id):
    chunk = next(c for c in CHUNKS if c["id"] == chunk_id)
    return terms(answer_text) <= terms(chunk["text"])


good = "Stipend payments are made on the last working day of the month."
bad = "Stipend payments are made on the first working day of the month."
print("faithful(good):", faithful(good, "p2#0"))
print("faithful(invented 'first'):", faithful(bad, "p2#0"))""",
        "line_notes": [
            "PAGES is a stand-in for extracted text: one string per page, which is what a PDF loader should give you.",
            "Chunk ids encode page and sentence number, so a citation is checkable without a second lookup.",
            "Stopword removal stops 'is' from winning a match - the classic retrieval bug.",
            "Ties are broken by id: deterministic, and the cause of the p1#1 miss.",
            "The refusal branch is a feature: no evidence returns a sentence, not a guess.",
            "faithful compares content words, so an invented number or adjective is caught.",
        ],
        "expected_output": """Q: When is the stipend paid?
A: Interns receive a monthly stipend. [p1#1]
   expected 'p2#0', top chunk 'p1#1'
Q: How long is the internship?
A: The internship runs for 12 weeks. [p1#0]
   expected 'p1#0', top chunk 'p1#0'
Q: What certificates are accepted?
A: Scanned certificates are accepted as PDF. [p3#1]
   expected 'p3#1', top chunk 'p3#1'
Q: Is there a gym?
A: No evidence in the document.
   expected None, top chunk None
recall@1: 0.75
recall@2: 1.00
faithful(good): True
faithful(invented 'first'): False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user says the stipend-date answer is wrong. Diagnose in order, printing at each "
            "step: (1) extraction - does the page text contain the sentence? If not, the PDF "
            "loader (columns, tables, scanned page) is the bug. (2) chunking - is the sentence "
            "split across chunks or merged with a heading? (3) matching - print query terms and "
            "per-chunk overlap; 'paid' vs 'payments' and stopwords explain many misses. (4) "
            "tie-break - equal scores sorted by id can favour a vague chunk. (5) k and threshold "
            "- is the right chunk second? (6) prompt - does the answer ignore the context? Fix "
            "in that order; changing the prompt first hides a retrieval bug. Re-run the labelled "
            "set after each fix."
        ),
        "followups": [
            {
                "q": "How do you know whether retrieval or generation failed?",
                "a": "Print the retrieved chunks next to the labels. If the expected chunk is absent, it is retrieval; if it is present but the answer is wrong or unsupported, it is generation or the prompt. Two metrics, two different fixes.",
            },
            {
                "q": "How do you handle scanned PDFs?",
                "a": "Detect zero-text pages, OCR them with a real dependency, keep a per-page confidence, and mark them in the UI. Never silently return an empty page as 'no evidence'.",
            },
            {
                "q": "Why page metadata on every chunk?",
                "a": "For citations, filters and debugging. A chunk without a page cannot be checked by a human, and a wrong answer becomes unfixable because you cannot find its source.",
            },
            {
                "q": "Chunk size - how do you choose it?",
                "a": "Measure on the labelled set: small chunks retrieve precisely, overlap or parent retrieval restores context. Do not choose by feel, and re-measure when the document mix changes.",
            },
            {
                "q": "How do you evaluate faithfulness cheaply?",
                "a": "For extractive answers, containment. For generated ones, check that every content word and number is supported by the cited chunk (as the code does), or use an LLM judge with a rubric. Cheap checks catch invented numbers; judges catch paraphrase.",
            },
        ],
        "spoken_answer": (
            "A PDF QA project is a pipeline, so I present it as one: extract text per page and "
            "keep the page number, clean it, chunk it with page metadata, index, retrieve top-k, "
            "and answer only from the retrieved chunks with citations, refusing when there is no "
            "evidence. The part I care about is evaluation: a labelled set of question to "
            "expected chunk id gives recall@k for retrieval, and a faithfulness check verifies "
            "the answer is supported by the cited chunk. In my demo, the stipend question ties "
            "across three chunks and the id tie-break puts a vague one first, so recall@1 is 0.75 "
            "but recall@2 is 1.00 - the retrieval stage is the failure, not the model. The "
            "faithfulness check catches an invented 'first'. That is the interview story: not "
            "that I built a chat box, but that I can tell which stage is broken and prove it."
        ),
        "project_drill": [
            {
                "q": "app/materials/generator.py html_to_pdf renders with Playwright and returns False on any exception, keeping the HTML. What does that tell you about trusting a PDF artifact?",
                "a": "That PDF output is best-effort: the caller gets a boolean and falls back. Any pipeline that treats a generated PDF as guaranteed is wrong. In a PDF QA project the same realism applies to extraction: some pages will fail, so you must detect and report them instead of answering from an empty page.",
            },
            {
                "q": "requirements.txt pins pypdf and PyMuPDF. Why would a PDF QA project keep two extractors?",
                "a": "They fail differently: one may handle a document the other mangles, and layout-heavy pages need different treatment. Keeping two lets you compare extracted text per page and pick per document, at the cost of a second dependency. The evaluation is simple: page text length and a labelled question answered correctly.",
            },
            {
                "q": "app/api/routes.py maps '.pdf' to 'application/pdf' when serving files. Why does that matter for a QA upload flow?",
                "a": "The browser and any client rely on the content type to render or download the file; a wrong type turns a PDF into a download or garbage. For ingestion it also matters that you read bytes as a PDF, not as text - the loader must own that decision.",
            },
            {
                "q": "app/coach/coverage.py lists 'PDF processing' among the RAG concepts the coach covers, but the app renders PDFs rather than ingesting them. What is missing if you built PDF QA here?",
                "a": "An ingestion path: a loader that extracts text per page from uploaded PDFs, a chunker with page metadata, a retrieval index and an evaluation set. The rendering path proves the PDF tooling exists; it does not prove any of the ingestion pieces. Naming that gap honestly is better than claiming the feature.",
            },
            {
                "q": "app/coach/content/generative_ai.py's chunking topic and coding.py's rag-markdown-chunks both argue structure first. How would that inform chunking a PDF?",
                "a": "Use what structure survives extraction - page breaks, headings, numbered sections - and fall back to sentence windows with overlap. A PDF has pages even when headings are lost, so page boundaries are the minimum metadata. Structure-first keeps one idea per chunk, which is what retrieval needs.",
            },
        ],
        "exercise": (
            "Run it. Change k to 1 and explain which labelled question fails and whether the fix "
            "is chunking, tokenisation or k. Then add a fifth labelled question whose expected "
            "chunk is not retrieved at k=2."
        ),
        "common_errors": [
            "Blaming the LLM before printing the retrieved chunks",
            "Chunks without page metadata",
            "Treating an empty extracted page as 'no evidence'",
            "Evaluating only answer fluency",
            "Using one giant chunk per PDF page and calling it RAG",
        ],
        "modifications": [
            "Add sentence overlap between chunks and compare recall.",
            "Add a minimum-overlap gate and watch refusal versus wrong answers.",
            "Add a second retriever and fuse with RRF.",
            "Add an OCR stub for zero-text pages.",
        ],
        "challenge": (
            "Build a 20-question labelled set over the handbook content in app/coach/content, "
            "measure recall@1/3 and faithfulness, and decide - with numbers - whether the next "
            "fix is extraction, chunking or the prompt."
        ),
        "interview": [
            {"q": "How do you know whether retrieval or generation failed in your PDF QA project?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle scanned or two-column PDFs?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How would you evaluate a document QA system?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-semantic-search": {
        "depth": "full",
        "intro": (
            "In one sentence: a semantic search engine is an index, two retrievers, a filter, a "
            "ranker and - above all - an evaluation set; the embedding is only one component. "
            "This drill builds the whole loop in standard-library code and grounds it in this "
            "repo's search, filtering and dedupe paths."
        ),
        "what": (
            "A search system over a document corpus: tokenise and index text (inverted "
            "index/BM25), embed documents for semantic matching, retrieve from both, apply "
            "metadata filters, fuse and rerank, return a ranked page with empty-result "
            "handling, and measure recall@k and nDCG against labelled queries."
        ),
        "why": (
            "Every RAG system, support bot and discovery page is built on this core. The "
            "interview question is never 'what is an embedding' - it is 'why does your search "
            "return that, how do you know it got better, and what happens with a filter or a "
            "typo'. A demo without evaluation cannot answer any of them."
        ),
        "where": [
            "Documentation and code search",
            "Support ticket deflection",
            "Product catalogue search with facets",
            "Job search: the same service in this repo filters roles, locations and paid-only before persisting listings",
        ],
        "how": [
            "Define the corpus and fields: text, title, tenant/team, date - these become filter metadata.",
            "Tokenise consistently (lowercase, stopwords) and build BM25 statistics: term frequency, document frequency, average length.",
            "Build vector representations; in this lesson character trigrams stand in for an embedding model, as they do in the repo's RAG lab.",
            "At query time get two ranked lists and keep candidates with positive evidence.",
            "Fuse with reciprocal rank fusion, then optionally rerank the top few with a more expensive signal.",
            "Apply metadata filters - before ranking when they define the candidate set (permissions), after when they are a preference.",
            "Handle empty results and typos explicitly; do not return the whole corpus as 'best effort'.",
            "Evaluate with labelled queries: recall@k and nDCG@k per method, before adding features.",
        ],
        "tradeoffs": [
            "BM25 nails ids, names and error codes; vectors handle morphology and paraphrase; hybrid needs two indexes and a fusion step.",
            "RRF needs no score calibration but discards magnitude; a weighted blend keeps magnitude but is query-dependent after normalisation.",
            "Filter before ranking is correct for permissions and cheaper, but can starve results; after ranking is flexible but can shrink the page.",
            "Reranking improves precision at latency and complexity; larger top-k improves recall at noise.",
            "Trigram vectors are deterministic and stdlib but are not semantics; real embeddings need a model, normalisation and re-indexing on upgrade.",
            "Index freshness versus cost: re-index on every change is current but expensive.",
        ],
        "architecture": [
            "offline: docs -> tokenise -> inverted index + vectors + metadata",
            "online: query -> tokens + vector -> bm25 list + vector list -> fuse -> rerank -> filter -> page",
            "evaluation: labelled queries (relevant ids) -> recall@k, nDCG@k per method",
        ],
        "worked_example": (
            "For 'invoice export' BM25 ranks d4, d2, d1, d3 while the trigram vector ranks d4, "
            "d1, d2, d3. RRF keeps d4 first and puts d1 ahead of d2 because the vector's opinion "
            "breaks the tie, so mean nDCG@3 rises from 0.98 to 1.00 with recall unchanged at "
            "1.00. The typo query 'inovice export' still finds the invoice docs - trigram overlap "
            "is incidental typo tolerance, not a designed feature. The billing filter cuts the "
            "fused list to d1 and d2, which is what a permission filter must do before anyone "
            "sees a ranking."
        ),
        "skeleton": """import math
from collections import Counter

DOCS = [
    {"id": "d1", "team": "billing", "text": "export invoices as csv from the billing dashboard"},
    {"id": "d2", "team": "billing", "text": "refund policy for duplicate invoice charges"},
]

def tokens(text):
    # TODO: lowercase, drop stopwords
    ...

def bm25(query):
    # TODO: tf, idf, length normalisation
    ...

def trigrams(text):
    # TODO: padded character 3-grams
    ...

def cosine(a, b):
    # TODO
    ...

def rrf(rankings, k=60):
    # TODO: sum 1/(k + rank)
    ...

# TODO: labelled queries, recall@k, ndcg@k, filter
""",
        "implementation": """import math
from collections import Counter

DOCS = [
    {"id": "d1", "team": "billing", "text": "export invoices as csv from the billing dashboard"},
    {"id": "d2", "team": "billing", "text": "refund policy for duplicate invoice charges"},
    {"id": "d3", "team": "eng", "text": "csv export api returns a signed download url"},
    {"id": "d4", "team": "eng", "text": "invoice export job retries on rate limit"},
]
STOP = {"a", "an", "as", "for", "from", "of", "on", "the", "to"}


def tokens(text):
    return [word for word in text.lower().split() if word not in STOP]


DOC_TOKENS = {doc["id"]: tokens(doc["text"]) for doc in DOCS}
N = len(DOCS)
DF = Counter(term for toks in DOC_TOKENS.values() for term in set(toks))
AVGDL = sum(len(toks) for toks in DOC_TOKENS.values()) / N


def bm25(query):
    q = tokens(query)
    scores = {}
    for doc in DOCS:
        toks = DOC_TOKENS[doc["id"]]
        tf = Counter(toks)
        score = 0.0
        for term in q:
            if term not in tf:
                continue
            idf = math.log(1 + (N - DF[term] + 0.5) / (DF[term] + 0.5))
            score += idf * tf[term] * 2.5 / (tf[term] + 1.5 * (0.25 + 0.75 * len(toks) / AVGDL))
        scores[doc["id"]] = score
    return scores


def trigrams(text):
    padded = f"  {text.lower()}  "
    return Counter(padded[i:i + 3] for i in range(len(padded) - 2))


def cosine(a, b):
    dot = sum(value * b.get(key, 0) for key, value in a.items())
    norm_a = math.sqrt(sum(value * value for value in a.values()))
    norm_b = math.sqrt(sum(value * value for value in b.values()))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0


DOC_VECTORS = {doc["id"]: trigrams(doc["text"]) for doc in DOCS}


def vector(query):
    q = trigrams(query)
    return {doc["id"]: cosine(q, DOC_VECTORS[doc["id"]]) for doc in DOCS}


def ranked(scores):
    return [
        doc_id
        for doc_id, score in sorted(scores.items(), key=lambda pair: (-pair[1], pair[0]))
        if score > 0
    ]


def rrf(rankings, k=60):
    fused = Counter()
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            fused[doc_id] += 1 / (k + rank)
    return fused


LABELLED = [
    {"query": "invoice export", "relevant": {"d1", "d4"}},
    {"query": "refund for duplicate invoice charges", "relevant": {"d2"}},
    {"query": "signed csv download", "relevant": {"d3"}},
    {"query": "inovice export", "relevant": {"d1", "d4"}},
]


def recall(rankings, k=3):
    hits = 0
    for item in LABELLED:
        hits += bool(set(rankings[item["query"]][:k]) & item["relevant"])
    return hits / len(LABELLED)


def ndcg(rankings, k=3):
    total = 0.0
    for item in LABELLED:
        ids = rankings[item["query"]][:k]
        dcg = sum(1 / math.log2(i + 2) for i, doc_id in enumerate(ids) if doc_id in item["relevant"])
        ideal = sum(1 / math.log2(i + 2) for i in range(min(len(item["relevant"]), k)))
        total += dcg / ideal if ideal else 1.0
    return total / len(LABELLED)


methods = {
    "bm25": {item["query"]: ranked(bm25(item["query"])) for item in LABELLED},
    "vector": {item["query"]: ranked(vector(item["query"])) for item in LABELLED},
}
methods["hybrid"] = {}
for item in LABELLED:
    query = item["query"]
    fused = rrf([methods["bm25"][query], methods["vector"][query]])
    methods["hybrid"][query] = [
        doc_id for doc_id, _ in sorted(fused.items(), key=lambda pair: (-pair[1], pair[0]))
    ]

query = "invoice export"
print(f"query: {query!r}")
for name in ("bm25", "vector", "hybrid"):
    print(f"  {name:<6}: {methods[name][query]}")

allowed = {doc["id"] for doc in DOCS if doc["team"] == "billing"}
print("billing filter:", [doc_id for doc_id in methods["hybrid"][query] if doc_id in allowed])

print(f"{'method':<7} recall@3  ndcg@3")
for name, rankings in methods.items():
    print(f"{name:<7} {recall(rankings):>5.2f}    {ndcg(rankings):>5.2f}")""",
        "line_notes": [
            "Two indexes over the same DOCS: a lexical statistic and a vector - the whole hybrid idea in one file.",
            "BM25's length normalisation is why the short d3 competes with longer documents.",
            "Trigrams give morphology: 'invoice' overlaps 'invoices' without a stemmer.",
            "ranked drops zero scores so a missing term cannot ride into RRF.",
            "RRF scores by rank, so BM25 and cosine never need a common scale.",
            "nDCG weights the top of the list more than recall does, which is why it exposed the BM25 ordering difference.",
        ],
        "expected_output": """query: 'invoice export'
  bm25  : ['d4', 'd2', 'd1', 'd3']
  vector: ['d4', 'd1', 'd2', 'd3']
  hybrid: ['d4', 'd1', 'd2', 'd3']
billing filter: ['d1', 'd2']
method  recall@3  ndcg@3
bm25     1.00     0.98
vector   1.00     1.00
hybrid   1.00     1.00""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user searches a typo or a filter combination and gets nothing. Do not add "
            "synonyms first. Print the query tokens, the per-method ranked lists, the fused "
            "list before and after filtering, and the labelled result. Common causes: the "
            "filter runs after top-k so the page is empty (fetch a larger candidate set or "
            "filter first for permissions); tokenisation strips the term ('c++' -> 'c'); "
            "stopwords removed the only matching word; the vector has no overlap for an unseen "
            "typo; the index is stale; the query is empty. Fix the cheapest cause, then re-run "
            "the labelled set to see whether recall or only noise changed."
        ),
        "followups": [
            {
                "q": "Why hybrid instead of embeddings alone?",
                "a": "Exact ids, names and error codes are lexical; paraphrase and morphology are semantic. Two lists fused with RRF cover both without calibrating their scores. The repo's RAG content and the measured nDCG here make the same point.",
            },
            {
                "q": "Why RRF rather than adding scores?",
                "a": "Scales differ per query; RRF uses only ranks and needs no calibration. The cost is magnitude - a barely-first document counts the same as a first-by-a-mile one.",
            },
            {
                "q": "When should a filter run before ranking?",
                "a": "When it defines the allowed set - tenant, permissions, date range - because ranking disallowed documents wastes work and may leak them in logs. User-facing preferences can run after. Always test the empty page.",
            },
            {
                "q": "How do you evaluate search?",
                "a": "Labelled queries with relevant ids: recall@k for coverage, nDCG for ordering, plus empty-result and latency metrics. Build the set before adding features, and keep it versioned with the corpus.",
            },
            {
                "q": "What changes with a real embedding model?",
                "a": "Vectors become dense, need normalisation and a version, and must be re-embedded on upgrade; the pipeline (chunk, index, retrieve, fuse, rerank, filter, evaluate) stays the same. The evaluation set is what tells you whether the swap helped.",
            },
        ],
        "spoken_answer": (
            "A semantic search engine is more than an embedding: it is an index, a lexical "
            "retriever, a vector retriever, a fusion step, metadata filters and an evaluation "
            "set. I tokenise and build BM25, build vectors - trigrams in this stdlib lesson, a "
            "real model in production - and at query time retrieve both lists, drop zero "
            "evidence, fuse with RRF and optionally rerank. Filters that enforce permissions "
            "run before ranking; preferences after. The part I would defend in an interview is "
            "the measurement: labelled queries, recall@k and nDCG@k per method. In the demo, "
            "hybrid lifts mean nDCG from 0.98 to 1.00 over BM25 without hurting recall, and a "
            "typo query still finds the docs only because trigrams overlap - which is luck, not "
            "a feature. Without the labelled set I could not tell those two stories apart."
        ),
        "project_drill": [
            {
                "q": "app/recruitment/websearch.py discovery_queries dedupes variants case-insensitively and caps at max_queries=6. Why?",
                "a": "The variants are generated from role, location and title patterns, so they overlap heavily; sending duplicates wastes queries and rate limit. The seen set on the lowercased query is a cheap canonical key, and the cap keeps one request from fanning out unbounded. It is query generation, not ranking - but the same discipline: a bounded candidate set with a reason.",
            },
            {
                "q": "search_searxng keeps only results whose URL starts with http. Why validate there?",
                "a": "Everything downstream treats a hit as a real, fetchable page: it gets persisted, deduped by URL hash and verified. A relative or javascript: URL would poison that pipeline. Filtering at the boundary - before indexing - is cheaper and safer than defending in every consumer.",
            },
            {
                "q": "app/recruitment/service.py _job_matches_request applies title relevance, location, employment and paid-only checks before a listing is persisted or shown. How is that like metadata filtering?",
                "a": "It narrows the candidate set by structured attributes before ranking matters. For permissions or eligibility, filtering first is correct - a disallowed job must not appear in any ranking, even briefly. The cost is that a too-strict filter yields an empty page; the code reports what was filtered rather than pretending the corpus was empty.",
            },
            {
                "q": "app/db/models.py gives discovered_jobs.url_hash a unique index. Why does a search engine need a dedupe key at all?",
                "a": "The same job appears on several boards and feeds; without a canonical URL hash the index fills with near-duplicates and every result list is redundant. The unique index makes dedupe fast and enforced at write time. Ranking quality depends on it: one good document, not five copies.",
            },
            {
                "q": "docs/TEST_RESULTS.md lists 13 tests for test_search_service.py and 6 for test_search_api.py. What do those layers each prove?",
                "a": "The service tests prove matching, location/remote rules, seniority and off-role rejection, unpaid filtering, dedupe, expiry and end-to-end service behaviour; the API tests prove the page, JSON API, filters, prepare/approve/save/reject/mark-applied actions and no-submit guarantees. That is a small, honest evaluation set: ranking logic at the service layer, contracts at the API layer - the same split I would want for a search engine.",
            },
        ],
        "exercise": (
            "Run it. Then add a fifth labelled query 'csv url' with relevant {d3} and see "
            "whether recall@3 changes. Then remove the stopword list and explain which ranking "
            "gets noisier."
        ),
        "common_errors": [
            "Treating a demo as an evaluation",
            "Embeddings only, so exact ids and names are missed",
            "Applying a permission filter after the page is cut",
            "Fusing scores by adding raw BM25 and cosine",
            "No empty-result handling, so a typo returns random docs",
        ],
        "modifications": [
            "Add a reranker over the top 3 and report nDCG before/after.",
            "Add a title field and weight it in BM25.",
            "Add a second filter (team) and compare filter-before vs filter-after.",
            "Replace trigrams with a hashed word vector and compare on the same labels.",
        ],
        "challenge": (
            "Build 15 labelled queries over this repo's documentation or content files, "
            "measure recall@3 and nDCG@3 for BM25, trigram vectors and RRF, and decide with "
            "numbers what to improve next: tokenisation, fusion or reranking."
        ),
        "interview": [
            {"q": "Design a semantic search engine for internal documents.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why hybrid retrieval and how do you fuse the results?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate search quality?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
