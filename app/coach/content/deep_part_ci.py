"""Deep-topic blueprints, batch CI: Java OOP, JS arrays, Go interfaces and defer, compilation and borrowing.

Six full-depth entries for topics that had none: one Java topic, one
JavaScript topic, two Go topics and two systems topics. Each follows the
hand-written format in ``deep_topics`` - the mechanism, real trade-offs, a
runnable standard-library example with its exact output, a debugging case,
five answered follow-ups, a spoken answer and a project drill grounded in
this repository.

Nothing here imports the application at import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "java-oop": {
        "depth": "full",
        "intro": (
            "In one sentence: inheritance reuses code by making the subclass part of the parent's "
            "implementation, while composition reuses code by holding a collaborator and delegating "
            "to it. This lesson shows the fragile base class problem, the combinatorial explosion "
            "inheritance causes, working code that builds the same matrix both ways, and the "
            "follow-ups an interviewer will ask."
        ),
        "what": (
            "Two reuse mechanisms with different coupling. Inheritance is an is-a relationship: a "
            "subclass receives the parent's contract and implementation and can override parts of "
            "it. Composition is a has-a relationship: an object stores another object and calls its "
            "methods. Java allows single class inheritance plus multiple interface implementation, "
            "so most designs mix the two."
        ),
        "why": (
            "Inheritance is the shortest path to reuse, which is exactly why it gets overused. A "
            "subclass depends on the parent's protected internals and on every method it inherits, "
            "so a parent change can break children that were never edited - the fragile base class "
            "problem. Composition keeps each piece independent and swappable, makes tests trivial "
            "(pass a fake collaborator) and avoids a subclass per combination. Reach for "
            "inheritance only for a genuine is-a relationship with a stable contract."
        ),
        "where": [
            "A service that composes a repository, a clock and an HTTP client",
            "Report formatting plus output destination (the matrix in this lesson)",
            "Payment or notification strategies selected at runtime",
            "Framework extension points such as abstract base classes",
            "Decorators that add logging, caching or retries around an existing object",
        ],
        "how": [
            "Inheritance: the JVM dispatches overridden methods on the receiver's real class; super.method() calls the parent implementation directly.",
            "The subclass inherits the parent's public and protected surface, including behaviour it never asked for.",
            "The parent's implementation details become part of the child's environment: changing them can break the child.",
            "Composition: the outer object holds a field and forwards calls; the collaborator can be replaced at construction or runtime.",
            "Program to an interface, not an implementation: the caller depends on the contract, and any implementation can be passed.",
            "Test the is-a claim with substitutability (Liskov): if code using the parent misbehaves with the child, the hierarchy is wrong.",
            "Count the axes of variation: k dimensions with n options each need the product of subclasses with inheritance, but the sum of small classes with composition.",
            "Java specifics: no multiple class inheritance; interfaces can have default methods and a class resolves conflicts with Interface.super.method().",
            "Mark classes final when extension is not designed for; prefer sealed hierarchies when the set of subtypes is fixed.",
        ],
        "tradeoffs": [
            "Inheritance: less boilerplate and real polymorphism, but tight coupling, fragile base classes and one subclass per combination.",
            "Composition: flexible and testable, but more delegation code and more objects to wire.",
            "Interfaces decouple callers from implementations, at the cost of more types and indirection.",
            "Deep hierarchies are hard to change; flat composition is easy to extend but can scatter the flow across many small classes.",
            "Mixins and default methods share behaviour without a deep tree, but they can make the effective method set hard to read.",
            "Do not choose for micro-performance: a delegating call is usually inlined by the JIT; choose for changeability.",
        ],
        "architecture": [
            "inheritance: Base -> Subclass -> SubSubclass; dispatch on the receiver type; super() walks up the chain",
            "composition: Client -> Service -> {Repository, Clock, HttpClient}; each collaborator can be swapped",
            "interface: caller depends on the method set; implementations vary independently",
            "decision rule: is-a with substitutability -> inheritance; has-a or uses-a -> composition",
            "matrix rule: inheritance multiplies the axes; composition adds them",
        ],
        "worked_example": (
            "A report has two axes: format (plain or markdown) and destination (console or prefixed "
            "console). With inheritance you need one subclass per pair - PlainConsole, MarkdownConsole, "
            "PlainPrefixed, MarkdownPrefixed - four classes, and a third format makes six. With "
            "composition you write two formatters and two writers - four small classes - and combine any "
            "pair; PrefixWriter wraps ConsoleWriter, so a new combination needs no new class at all. The "
            "same distinction appears in the notifier chain: LoudEmailNotifier depends on EmailNotifier, "
            "which depends on BaseNotifier, so one change in the base reaches all three. The composed "
            "notifier only knows that its transport has a send method."
        ),
        "skeleton": """class PlainFormatter:
    def format(self, rows):
        # TODO: join cells with commas, rows with newlines
        ...


class MarkdownFormatter:
    def format(self, rows):
        # TODO: join cells with " | "
        ...


class ConsoleWriter:
    def write(self, text):
        # TODO: return a console header plus the text
        ...


class PrefixWriter:
    def __init__(self, inner, prefix):
        self.inner = inner
        self.prefix = prefix

    def write(self, text):
        # TODO: prefix every line, then delegate to inner
        ...


class Report:
    def __init__(self, formatter, writer):
        ...

    def render(self, rows):
        # TODO: format the rows, then write the result
        ...


# TODO: build every format x destination combination WITHOUT one subclass per pair.
# TODO: show an inheritance chain and a composed notifier side by side.
""",
        "implementation": """class PlainFormatter:
    def format(self, rows):
        return "\\n".join(",".join(str(cell) for cell in row) for row in rows)


class MarkdownFormatter:
    def format(self, rows):
        return "\\n".join(" | ".join(str(cell) for cell in row) for row in rows)


class ConsoleWriter:
    def write(self, text):
        return "console:\\n" + text


class PrefixWriter:
    def __init__(self, inner, prefix):
        self.inner = inner
        self.prefix = prefix

    def write(self, text):
        prefixed = "\\n".join(self.prefix + line for line in text.splitlines())
        return self.inner.write(prefixed)


class Report:
    def __init__(self, formatter, writer):
        self.formatter = formatter
        self.writer = writer

    def render(self, rows):
        return self.writer.write(self.formatter.format(rows))


rows = [["name", "score"], ["Asha", 88], ["Bilal", 72]]
for formatter, writer in [
    (PlainFormatter(), ConsoleWriter()),
    (MarkdownFormatter(), PrefixWriter(ConsoleWriter(), ">> ")),
]:
    print(Report(formatter, writer).render(rows))
    print("-" * 20)


class BaseNotifier:
    def notify(self, message):
        return f"log({message})"


class EmailNotifier(BaseNotifier):
    def notify(self, message):
        return "email " + super().notify(message)


class LoudEmailNotifier(EmailNotifier):
    def notify(self, message):
        return super().notify(message).upper()


class Transport:
    def send(self, text):
        return f"transport({text})"


class ComposedNotifier:
    def __init__(self, transport):
        self.transport = transport

    def notify(self, message):
        return self.transport.send(message)


print(EmailNotifier().notify("hi"))
print(LoudEmailNotifier().notify("hi"))
print(ComposedNotifier(Transport()).notify("hi"))
print("EmailNotifier is BaseNotifier:", issubclass(EmailNotifier, BaseNotifier))
print("Report is PlainFormatter:", issubclass(Report, PlainFormatter))
print("Report has formatter:", hasattr(Report(PlainFormatter(), ConsoleWriter()), "formatter"))
""",
        "line_notes": [
            "PlainFormatter and MarkdownFormatter share no base class: they are interchangeable because Report only calls format.",
            "ConsoleWriter is the leaf destination; PrefixWriter wraps it instead of subclassing it.",
            "PrefixWriter delegates with self.inner.write: the inner writer can itself be any writer.",
            "Report has-a formatter and a writer; it is neither, which is why the axes multiply instead of the classes.",
            "LoudEmailNotifier extends EmailNotifier, which extends BaseNotifier: three classes coupled in one chain.",
            "super().notify follows the MRO, so a base change affects every descendant.",
            "ComposedNotifier only needs transport.send; any object with that method works.",
            "issubclass shows the is-a claims: EmailNotifier really is a BaseNotifier, Report is not a PlainFormatter.",
            "hasattr shows the has-a claim: Report owns a formatter field instead of being one.",
        ],
        "expected_output": """console:
name,score
Asha,88
Bilal,72
--------------------
console:
>> name | score
>> Asha | 88
>> Bilal | 72
--------------------
email log(hi)
EMAIL LOG(HI)
transport(hi)
EmailNotifier is BaseNotifier: True
Report is PlainFormatter: False
Report has formatter: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A notifier hierarchy breaks after a change to its base class. BaseNotifier.notify gains a "
            "required parameter, or starts returning a structured result instead of a string. Direct "
            "subclasses still compile if they only call super().notify(message), but subclasses that "
            "override without matching the new signature fail, and a grandchild like LoudEmailNotifier "
            "fails in a different way because its super() call now returns a different type. The unit "
            "tests pass because they only exercise the base class. Diagnose it by reproducing with the "
            "most-derived class, printing type(obj).__mro__ and the return type at each level, and "
            "searching for every subclass and every super() call. Fixes, in order of cost: keep the base "
            "contract stable and add a protected hook instead of changing notify; add @Override so a "
            "signature mismatch is a compile error; make the base class abstract with one final template "
            "method; or replace the chain with composition so each wrapper has its own small contract. "
            "Re-run the tests for every leaf class, not just the base."
        ),
        "followups": [
            {
                "q": "When is inheritance the right choice?",
                "a": "When the is-a relationship is genuine, the parent contract is stable, and the subclass is substitutable everywhere the parent is used. Classic cases: a framework's abstract base with a template method, a sealed hierarchy with a fixed set of variants, or an interface default method that shares a small utility. If either the contract is still moving or the subclass only wants one method of the parent, compose instead.",
            },
            {
                "q": "What is the fragile base class problem?",
                "a": "A base class is fragile when a seemingly safe change to it breaks subclasses. Because subclasses depend on protected fields, method call order and self-calls, the author of the base cannot see all the ways it is extended. The usual fixes are to document extension points, make the base final or sealed, prefer composition, or expose hooks rather than overridable concrete methods.",
            },
            {
                "q": "How does composition handle cross-cutting concerns such as logging, caching or retries?",
                "a": "Each concern becomes a wrapper that implements the same small interface and delegates to the inner object. LoggingWriter wraps any Writer, CachingRepo wraps any Repo, RetryingClient wraps any Client. You can stack them in any order and test each one with a fake inner object. Inheritance would need a subclass per combination - logged and cached and retried - which is the matrix problem again.",
            },
            {
                "q": "Can you give a Java example where inheritance was a mistake?",
                "a": "java.util.Stack extends Vector and java.util.Properties extends Hashtable. Both are is-a by accident of implementation reuse: a Stack is not a general list, yet it inherits every Vector operation, including inserting at an index. The modern advice is to use Deque for a stack and a Map plus helpers for properties. The same smell appears whenever a subclass inherits methods it cannot honour.",
            },
            {
                "q": "How do you choose between an interface and an abstract class?",
                "a": "An interface names a contract and allows multiple type inheritance; an abstract class can hold state and share a partial implementation. Use an interface for the callers' needs, especially when unrelated classes must satisfy it; use an abstract class when implementers genuinely share state or a template method. Since Java 8 you can put static and default methods on interfaces, so the gap narrowed - but interfaces still cannot hold instance fields.",
            },
        ],
        "spoken_answer": (
            "Inheritance and composition are both reuse, but they couple differently. Inheritance says "
            "the subclass is a parent: it gets the whole contract and implementation, and it depends on "
            "the parent's internals - that is the fragile base class problem. Composition says the object "
            "has a collaborator: it holds a field and delegates, so the collaborator can be swapped and "
            "tested with a fake. The practical test is substitutability: if code written against the "
            "parent misbehaves with the child, it is not a real is-a. The other test is the matrix: two "
            "independent axes of variation need the product of subclasses with inheritance, but only the "
            "sum with composition. I default to composition, use interfaces for contracts, and reserve "
            "inheritance for a stable template method or a sealed hierarchy. In Java that usually means "
            "compose services out of repositories and clients, and keep the inheritance for the framework "
            "extension point where it is actually designed."
        ),
        "project_drill": [
            {
                "q": "app/discovery/base.py defines SourceAdapter and app/discovery/feeds.py has seven adapters that inherit it. What does the base provide, and what do subclasses override?",
                "a": "SourceAdapter.__init__ stores settings, an HttpClient and a notes list; collect() owns deduplication by url_hash or dedupe_key; fetch() raises NotImplementedError. Each concrete adapter overrides fetch() - RssAdapter also extends __init__ for its feed URL - and every fetch ends with self.collect(jobs). That is the template method: the stable algorithm lives once in the base, and one step varies per subclass.",
            },
            {
                "q": "SourceAdapter.__init__ takes an HttpClient and stores it. Why is that composition rather than inheritance?",
                "a": "Because a SourceAdapter has an HttpClient; it is not one. The client is a constructor argument, so a caller can pass a different one - a fake in a test, a throttled client in production - without creating a new adapter subclass. The adapter's identity comes from fetch(), not from the client.",
            },
            {
                "q": "app/coach/judge.py defines OllamaJudge and OpenAICompatibleJudge with no shared base class, and get_judge returns either. What does that say about the contract?",
                "a": "The contract is the judge() method (plus availability and name), not a class. Callers in app/coach/evaluation.py only call judge.judge(q, answer), so the two providers can be swapped by configuration with no inheritance at all. The factory composes the choice; the call site depends on behaviour.",
            },
            {
                "q": "app/db/models.py has models inheriting (TimestampMixin, Base). Why is TimestampMixin a mixin instead of a deeper ORM base?",
                "a": "Because created_at and updated_at are orthogonal behaviour, not an is-a relationship. Every model is a SQLAlchemy Base table and has timestamps; the MRO composes the two concerns without claiming that a job is a timestamp. A deeper base hierarchy would force every model through the same chain and make it harder to opt out.",
            },
            {
                "q": "app/recruitment/service.py imports and calls the ATS, matching and report modules instead of being one large SearchService hierarchy. What does that buy?",
                "a": "Each stage keeps its own module, tests and failure modes, and the orchestration composes them: fetch_board for discovery, run_matching for scoring, build_shortlist for the report. A change to the report module does not require touching a subclass chain, and a test can call one stage directly. The cost is that the pipeline order lives in the orchestrator, so it needs its own integration test.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged, then add a JsonFormatter and a ListWriter that collects "
            "lines into a list. Produce JSON-to-list by combining the two - no new subclass per pair. Then "
            "copy BaseNotifier, add a required parameter to notify, and watch how many descendants break."
        ),
        "common_errors": [
            "Inheriting only to reuse a method, when the subclass is not substitutable for the parent.",
            "Calling super() and depending on the parent's exact implementation and return type.",
            "One subclass per combination of independent features (the matrix explosion).",
            "Confusing is-a with has-a: a Report is not a Formatter; it has one.",
            "Exposing protected mutable state so subclasses can corrupt the parent's invariants.",
        ],
        "modifications": [
            "Add a third formatter (JSON) and a third writer (collect to a list) and confirm the number of combinations grows without new subclasses.",
            "Replace LoudEmailNotifier's inheritance with a wrapper that holds a notifier, then compare what breaks when the base changes.",
            "Make the notifier transport raise an exception and add a retry wrapper by composition, without touching the transport.",
            "Change BaseNotifier.notify to return a tuple and see which descendants fail - a reproducible fragile base class.",
        ],
        "challenge": (
            "Design a notification system with channels (email, Slack, SMS), formatters and retry "
            "policies. Build every combination by composition, write one matrix test that proves each "
            "combination works, and then explain which part - if any - should still be inheritance."
        ),
        "interview": [
            {"q": "When would you choose inheritance over composition?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you refactor a deep hierarchy into composition?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is the fragile base class problem, with an example?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-arrays": {
        "depth": "full",
        "intro": (
            "In one sentence: map, filter and reduce transform an array without a manual loop, but each "
            "one has a different return contract - and sort is the odd one that mutates in place. This "
            "lesson shows what each method returns, the mutation trap, and a grouping example that "
            "replaces a loop with one reduce."
        ),
        "what": (
            "Array methods are higher-order functions on arrays. map transforms one-to-one and returns "
            "a new array of the same length; filter selects and returns a shorter new array; reduce folds "
            "the whole array into one value; forEach runs a callback for its side effects and returns "
            "undefined. find, some and every are predicate queries that stop early. sort is the outlier: "
            "it reorders the original array and returns that same array."
        ),
        "why": (
            "The methods say what you mean instead of how to index: a pipeline of map, filter and reduce "
            "is shorter and harder to get wrong than a loop with an index and an accumulator. But their "
            "return values differ in ways that cause real bugs - assigning the result of forEach, "
            "expecting map to drop items, sorting an array that another part of the code still reads. "
            "Knowing the exact contract of each method is what makes the declarative style safe."
        ),
        "where": [
            "Transforming API rows into view models",
            "Grouping records by a key for a report",
            "Computing totals, averages and counts",
            "Finding the first matching record in a list",
            "React lists and other render-time projections",
        ],
        "how": [
            "map(fn): calls fn(value, index, array) for each element and collects the return values into a new array; the length never changes.",
            "filter(fn): keeps the elements for which fn returns truthy; the result is a new array with at most the original length.",
            "reduce(fn, initial): carries an accumulator through the array; without an initial value it starts from the first element, and an empty array with no initial throws TypeError.",
            "forEach(fn): returns undefined, cannot be chained and cannot be broken; use for...of when you need break or await.",
            "find/findIndex/some/every: predicate queries that short-circuit; find returns undefined when nothing matches; some on [] is false and every on [] is true.",
            "sort(compare): mutates and returns the same array; the default comparison converts elements to strings, so [10, 9, 1].sort() is [1, 10, 9].",
            "Chaining creates one intermediate array per stage; a single reduce can fuse the passes when the intermediate arrays are large.",
            "Callbacks receive (value, index, array) - the second argument of parseInt is the index, which is why ['1','2','3'].map(parseInt) is a classic trap.",
        ],
        "tradeoffs": [
            "Readability vs passes: a chain of map/filter is clear but walks the array several times; one reduce is faster but harder to read.",
            "Immutability vs speed: map/filter/reduce return new arrays, which is safe for shared state but allocates; sort mutates, which is fast but surprising.",
            "forEach vs for...of: forEach reads better for a simple side effect, but for...of allows break and await.",
            "reduce vs a loop: reduce is concise for a fold, but a complex reducer with several accumulator fields is often clearer as an explicit loop.",
            "sort in place vs toSorted (ES2023): the copy is safer, the in-place version saves memory.",
            "find vs filter(...)[0]: find stops at the first match and returns undefined; filter builds the whole array first.",
        ],
        "architecture": [
            "source array -> map (shape) -> filter (select) -> reduce (aggregate) -> one value",
            "alternative: source array -> one reduce (fold) -> summary object",
            "query path: find / findIndex / some / every short-circuit at the first decisive element",
            "side-effect path: forEach -> callback mutations; the return value is undefined",
            "mutation path: sort / reverse / splice change the original; toSorted / toReversed / toSpliced return copies",
        ],
        "worked_example": (
            "Three records: Asha (eng, 88), Bilal (sales, 72), Chen (eng, 95). map gives all three names - "
            "it does not drop the low score. filter keeps Asha and Chen because only they are at least 80. "
            "reduce with an initial 0 sums to 255; the same reduce with an object accumulator groups the "
            "names as eng: [Asha, Chen] and sales: [Bilal] in one pass. find returns Asha, some is true "
            "because Chen is above 90, every is true because all are at least 70. forEach appends the "
            "names but returns undefined. Finally sort: sorted() leaves the original [88, 72, 95] alone, "
            "while scores.sort() returns None and mutates the list to [72, 88, 95] - assigning that "
            "result is the classic Python bug (in JavaScript sort returns the same mutated array, so "
            "the trap is the silent mutation and the unchanged reference, not None)."
        ),
        "skeleton": """from functools import reduce

records = [
    {"team": "eng", "name": "Asha", "score": 88},
    {"team": "sales", "name": "Bilal", "score": 72},
    {"team": "eng", "name": "Chen", "score": 95},
]

# TODO: map the names without filtering anything
# TODO: filter the records with score >= 80
# TODO: reduce the total score and the grouping by team
# TODO: find the first eng record and test some/every
# TODO: show that forEach returns None but still mutates
# TODO: show sorted() vs sort() and the classic assignment bug
""",
        "implementation": """from functools import reduce

records = [
    {"team": "eng", "name": "Asha", "score": 88},
    {"team": "sales", "name": "Bilal", "score": 72},
    {"team": "eng", "name": "Chen", "score": 95},
]

names = [record["name"] for record in records]
print("map:", names)

passing = [record for record in records if record["score"] >= 80]
print("filter:", [record["name"] for record in passing])
print("map did not filter:", len(names) == len(records))

total = reduce(lambda acc, record: acc + record["score"], records, 0)
print("reduce total:", total)

grouped = reduce(
    lambda acc, record: {**acc, record["team"]: acc.get(record["team"], []) + [record["name"]]},
    records,
    {},
)
print("grouped:", grouped)

first_eng = next((record["name"] for record in records if record["team"] == "eng"), None)
print("find:", first_eng)
print("some > 90:", any(record["score"] > 90 for record in records))
print("every >= 70:", all(record["score"] >= 70 for record in records))


def for_each(items, action):
    for item in items:
        action(item)


visited = []
returned = for_each(records, lambda record: visited.append(record["name"]))
print("forEach returns:", returned)
print("forEach side effects:", visited)

scores = [88, 72, 95]
copy = sorted(scores)
print("sorted copy:", copy)
print("original untouched:", scores)
result = scores.sort()
print("sort() returns:", result)
print("mutated in place:", scores)

broken = [3, 1, 2]
broken = broken.sort()
print("classic bug:", broken)""",
        "line_notes": [
            "The list comprehension is map: one output per input, same length, no filtering.",
            "The second comprehension is filter: only records whose predicate is true survive.",
            "Comparing the two lengths proves that map did not drop anything.",
            "reduce with an initial 0 is a sum fold; the accumulator is the first argument.",
            "The grouping reduce uses the team as a key and concatenates a fresh list - one pass, no mutation.",
            "next(generator, None) is find: it stops at the first match and falls back to None.",
            "any and all are some and every: they short-circuit on the first decisive element.",
            "for_each returns None because the function has no return statement; the mutation is the point.",
            "sorted() returns a new list; list.sort() returns None and changes the original in place.",
            "Assigning the result of sort() is the classic bug: the variable becomes None.",
        ],
        "expected_output": """map: ['Asha', 'Bilal', 'Chen']
filter: ['Asha', 'Chen']
map did not filter: True
reduce total: 255
grouped: {'eng': ['Asha', 'Chen'], 'sales': ['Bilal']}
find: Asha
some > 90: True
every >= 70: True
forEach returns: None
forEach side effects: ['Asha', 'Bilal', 'Chen']
sorted copy: [72, 88, 95]
original untouched: [88, 72, 95]
sort() returns: None
mutated in place: [72, 88, 95]
classic bug: None""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A list stops rendering after someone 'cleaned up' a component: `const rows = items.sort()` "
            "runs, but the UI does not update. sort returns the same array reference, so React sees the "
            "same state object and skips the re-render; worse, the state was mutated behind React's back. "
            "A second variant: `const doubled = arr.forEach(x => x * 2)` gives undefined, and `arr.map(x "
            "=> { x * 2 })` gives an array of undefined because the braces need an explicit return. "
            "Diagnose by printing the return value and the length at each stage: undefined means you "
            "used forEach or forgot return; a shorter array means a filter slipped in; an unchanged "
            "reference after sort means mutation. Fix with [...items].sort(compare) or "
            "items.toSorted(compare), use map with an implicit return, and reserve forEach for effects. "
            "Re-run the render test, not just the unit test of the helper."
        ),
        "followups": [
            {
                "q": "When would you use reduce instead of a loop?",
                "a": "When the whole array folds into one value - a sum, a grouping, a lookup table - and the reducer stays small enough to read. reduce makes the accumulator explicit and avoids a mutable variable outside the loop. For a multi-field summary or anything with break/continue, an explicit loop is usually clearer.",
            },
            {
                "q": "Why is [10, 9, 1].sort() equal to [1, 10, 9]?",
                "a": "The default comparator converts every element to a string and compares UTF-16 code units, so '10' sorts before '9'. Always pass a numeric comparator for numbers: (a, b) => a - b. The same default explains why sorting objects without a comparator does nothing useful.",
            },
            {
                "q": "What is the difference between map and forEach?",
                "a": "map collects each callback return value into a new array; forEach discards the return values and returns undefined. Use map when you want the transformed array, forEach when the callback is the whole point - a DOM write, a log, a counter. Neither one filters, and neither can be broken out of.",
            },
            {
                "q": "How do you group records by a key without reduce?",
                "a": "With an explicit loop into a Map or object, or with Object.groupBy in engines that support it (ES2024). A loop is often clearer than a reduce for grouping because it mutates a local map instead of rebuilding an object each step. The reduce version is concise but allocates a new object per element.",
            },
            {
                "q": "When does chaining hurt?",
                "a": "On large arrays, or in hot paths: each stage allocates an intermediate array and walks the input again. Fuse the stages into one reduce or loop, or use a lazy iterator so elements flow one at a time. Chaining also hides the number of passes, so a sort in the middle mutates the source and a filter before a map may be cheaper reversed.",
            },
        ],
        "spoken_answer": (
            "map, filter and reduce are the three shapes of array processing: transform, select and "
            "aggregate. map always returns the same length, filter returns a subset, reduce returns one "
            "value - and an empty array with no initial value is an error. forEach is not in that family: "
            "it returns undefined and exists for side effects. find, some and every are short-circuiting "
            "predicates, with the empty-array edge cases false for some and true for every. sort is the "
            "dangerous one because it mutates the original and compares strings by default; toSorted or "
            "a copy is the safe version. I use chaining for readability, but I watch for multiple passes "
            "and I never assign the result of forEach or sort. The grouping reduce is the example I would "
            "show in an interview: one pass, explicit accumulator, no mutation."
        ),
        "project_drill": [
            {
                "q": "app/api/static/sw.js activates with keys.filter((key) => key !== CACHE).map((key) => caches.delete(key)) inside Promise.all. Why filter then map instead of one loop?",
                "a": "filter selects the stale cache names, map turns each name into the promise returned by caches.delete, and Promise.all waits for all deletions before clients.claim(). Without Promise.all the chain would resolve to an array of still-pending promises, so waitUntil would stop waiting before the deletions finished. It is the pipeline shape: select, transform, then await together.",
            },
            {
                "q": "The install handler calls cache.addAll(ASSETS). What does that assume about ASSETS, and what happens if one entry fails?",
                "a": "ASSETS is an array of four static URLs, and addAll treats it as a batch: it fetches every request and rejects if any response is not ok. So one renamed icon fails the whole service-worker install instead of caching a partial shell. That is deliberate: a half-cached shell is worse than a failed install, which the browser retries later.",
            },
            {
                "q": "In the fetch handler, caches.match(request).then((hit) => hit || fetch(request)) uses || on a Response. Why does that work?",
                "a": "A Response object is always truthy, so if the cache has a hit, || returns the hit and the network is skipped; if there is no hit, match resolves to undefined and || evaluates fetch(request). It is a compact cache-first policy for static assets only - the handler returns early for non-GET, cross-origin and non-/static/ requests, so HTML and API payloads are never cached.",
            },
            {
                "q": "app/api/static/app.js attaches one click listener to document and uses event.target.closest('[data-copy]'). What is the array-method analogue?",
                "a": "It is delegation rather than an array method, but the shape is the same as find + guard: closest searches upward from the target for the first matching element, and the early return skips everything when it is undefined. One listener handles every copy button, present or future, instead of binding each element - the same reason a single higher-order function beats a loop of handlers.",
            },
            {
                "q": "app/api/templates/jobs.html renders rows with {% for row in rows %}, and app/demo.py loops over the JSON array from app/data/demo_jobs.json. How do those map onto forEach and map?",
                "a": "Both are forEach-style: the Jinja loop renders a block per row and discards any return value, and demo.py loops over the JSON array creating DiscoveredJob rows and counting them. Neither needs a transformed array back. When the template needs a derived list - for example scores per row - it should be computed once with map in the route, not inside the loop.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a second sales record and predict the grouped object's "
            "key order before running. Finally replace the grouping reduce with a plain loop that mutates "
            "a dict, and compare readability and pass count."
        ),
        "common_errors": [
            "Thinking forEach returns the transformed array - it returns undefined.",
            "Expecting map to remove elements; only filter does that.",
            "Treating sort as pure: it mutates and returns the same array.",
            "Calling reduce on an empty array without an initial value (TypeError).",
            "Sorting numbers without a comparator and getting string order.",
            "Chaining a mutating sort in the middle of an otherwise pure pipeline.",
        ],
        "modifications": [
            "Add a third team and check that the grouped object keeps insertion order.",
            "Replace the two-pass names/passing code with one reduce that returns both lists.",
            "Add a callback that logs its (value, index, array) arguments and observe the order of calls.",
            "Compare scores.sort() with scores.toSorted() if your runtime supports it, and with sorted(scores) here.",
        ],
        "challenge": (
            "Implement groupBy, chunk and a one-pass summary (sum, max, count) over the records. Count "
            "how many times each implementation touches an element and explain when the extra passes of "
            "the chained version are worth their readability."
        ),
        "interview": [
            {"q": "map vs forEach vs reduce - when do you use each?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is sort dangerous, and how do you sort a copy?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you group an array of records by a key?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "go-interfaces": {
        "depth": "full",
        "intro": (
            "In one sentence: a Go interface is a method set, and any type that has those methods "
            "satisfies it without declaring anything. This lesson covers implicit satisfaction, the "
            "typed-nil trap, small interfaces, and a runnable Python model that shows both the duck-typed "
            "call and the nil-vs-falsy distinction."
        ),
        "what": (
            "An interface type names a set of method signatures. A concrete type implements it by "
            "having those methods; there is no implements keyword. An interface value holds two words: "
            "the dynamic type and the dynamic value. The empty interface (any) holds no methods, so "
            "every type satisfies it. The standard library is built from tiny interfaces: error, "
            "io.Reader, io.Writer, http.Handler."
        ),
        "why": (
            "Interfaces let a caller depend on what it uses instead of on who provides it. That makes "
            "code testable without a mocking framework - a fake is just a struct with the same methods "
            "- and lets one function serve a database, an in-memory store or an HTTP client. The cost "
            "is indirection and two classic traps: a nil pointer stored in a non-nil interface, and an "
            "interface returned too early that hides the concrete type's methods. Small interfaces "
            "defined where they are consumed keep both costs low."
        ),
        "where": [
            "error - the one-method interface every failure satisfies",
            "io.Reader and io.Writer in streams, files and HTTP bodies",
            "http.Handler for servers and middleware",
            "database/sql drivers and repository interfaces",
            "Test fakes that stand in for a network or a model",
        ],
        "how": [
            "Declare an interface with the methods the caller needs: type Reader interface { Read(p []byte) (int, error) }.",
            "A type satisfies it implicitly when its method set contains those methods; no registration is needed.",
            "An interface value is a pair (dynamic type, dynamic value). A nil interface has both words nil.",
            "Assigning a nil *T to an interface stores the type *T and a nil value, so the interface is not nil.",
            "Method sets: T has value-receiver methods; *T has both value- and pointer-receiver methods.",
            "Type assertions (v, ok := i.(T)) and type switches recover the concrete type when needed.",
            "Keep interfaces small and define them in the consumer package; return concrete structs from constructors.",
            "Prefer an interface only when a second implementation exists or the boundary needs to be faked.",
        ],
        "tradeoffs": [
            "Decoupling vs indirection: an interface lets the implementation change, but the call goes through dynamic dispatch and the concrete methods are hidden.",
            "Return struct vs interface: returning a struct exposes every method and stays extensible; an interface return can box a nil and locks the API to that method set.",
            "Small vs large interface: small ones compose and are easy to fake; large ones are hard to implement and discourage tests.",
            "Implicit vs explicit satisfaction: no import edge and no ceremony, but you find out about a mismatch only at compile time from the call site.",
            "Interface vs generics: interfaces express behaviour; generics preserve a concrete type for containers and algorithms.",
            "Premature interfaces add noise; extracting one at the second implementation is the usual guideline.",
        ],
        "architecture": [
            "consumer package defines Reader -> implementations in provider packages satisfy it implicitly",
            "interface value: (type pointer, data pointer) -> method dispatch through the itab",
            "nil paths: nil interface (both words nil) vs typed nil (type set, data nil)",
            "test boundary: production type and fake both satisfy the same small interface",
        ],
        "worked_example": (
            "FileSource and ApiSource both have read(), so load() calls either with no shared base class - "
            "the same implicit satisfaction as a Go interface. EmptySource also has read(), but its "
            "__bool__ is False: `empty is None` is False while `bool(empty)` is False, and load still "
            "returns its empty string. That mirrors the Go typed-nil trap: the interface value is not nil "
            "even when the underlying value looks empty, so the check must be against nil, not against "
            "truthiness. The store example shows the second reason for interfaces: SqlStore and "
            "FakeStore share no ancestor, yet remember() works with both because it only calls save and "
            "get; the fake records the calls for the test."
        ),
        "skeleton": """class FileSource:
    def read(self):
        ...


class ApiSource:
    def read(self):
        ...


def load(source):
    # TODO: call read without isinstance or a base class
    ...


class EmptySource:
    def read(self):
        return ""

    def __bool__(self):
        # TODO: make it falsy but still not None
        ...


# TODO: show that `empty is None` and `bool(empty)` disagree
# TODO: define a store protocol by usage and pass both a real and a fake store
""",
        "implementation": """class FileSource:
    def read(self):
        return "file: handbook"


class ApiSource:
    def read(self):
        return "api: jobs"


def load(source):
    return source.read()


print("file:", load(FileSource()))
print("api:", load(ApiSource()))
print("no base class needed:", FileSource.__bases__ == (object,))


class EmptySource:
    def read(self):
        return ""

    def __bool__(self):
        return False


empty = EmptySource()
print("empty is None:", empty is None)
print("bool(empty):", bool(empty))
print("load(empty):", repr(load(empty)))


class SqlStore:
    def __init__(self):
        self.rows = {}

    def save(self, key, value):
        self.rows[key] = value

    def get(self, key):
        return self.rows.get(key)


class FakeStore:
    def __init__(self):
        self.calls = []

    def save(self, key, value):
        self.calls.append((key, value))

    def get(self, key):
        return f"fake:{key}"


def remember(store, key, value):
    store.save(key, value)
    return store.get(key)


print("sql:", remember(SqlStore(), "a", 1))
fake = FakeStore()
print("fake:", remember(fake, "a", 1))
print("fake calls:", fake.calls)


def word_count(source):
    return len(source.read().split())


print("words in file source:", word_count(FileSource()))""",
        "line_notes": [
            "FileSource and ApiSource share no base class; read() is the whole contract.",
            "load() takes anything with read - the consumer defines the interface it needs.",
            "__bases__ == (object,) proves there is no hidden parent class.",
            "EmptySource is falsy through __bool__, yet it is a real object.",
            "`empty is None` is False: identity is not truthiness - the typed-nil lesson.",
            "load(empty) still succeeds; a truthiness check in load would have wrongly rejected it.",
            "SqlStore and FakeStore have the same method set by accident, not by inheritance.",
            "remember() only needs save and get, which is the smallest useful interface.",
            "The fake records its calls, so the test can assert the interaction, not just the return value.",
            "word_count accepts FileSource because it needs only read - a second consumer with a smaller need.",
        ],
        "expected_output": """file: file: handbook
api: api: jobs
no base class needed: True
empty is None: False
bool(empty): False
load(empty): ''
sql: 1
fake: fake:a
fake calls: [('a', 1)]
words in file source: 2""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A handler reports a failure that did not happen. The lookup function declares `var err "
            "*MyError` and returns it at the end; on success err is a nil pointer, but returning it through "
            "the error interface stores the type *MyError, so `err != nil` is true. The log prints "
            "`<nil>` as the message while the branch still takes the failure path. Diagnose by printing "
            "`%T` and `%v` of the error: a non-nil type with a nil value is the signature. Fix by returning "
            "the untyped literal nil on success (`return nil`), never a typed pointer variable, and by "
            "checking `err != nil` at the source rather than reconstructing it later. The Python analogue "
            "is checking truthiness when None is the sentinel: an empty but valid object is falsy, so "
            "`if not source` rejects it. Use `is None`, and give the object a meaningful __bool__ only when "
            "emptiness really means absence."
        ),
        "followups": [
            {
                "q": "Why define interfaces in the consumer package rather than next to the implementation?",
                "a": "Because the consumer knows which methods it actually calls. Defining the interface there keeps it minimal and avoids a dependency from the consumer to a provider package; the provider satisfies it implicitly without importing anything. The Go proverb is: accept interfaces, return structs.",
            },
            {
                "q": "What is the typed-nil trap and how do you detect it?",
                "a": "An interface value is nil only when both its type and value are nil. A nil *T assigned to an interface has a non-nil type, so `i == nil` is false. Detect it by printing %T and %v (a type with `<nil>` value), or with reflection; prevent it by returning literal nil and avoiding named pointer error variables.",
            },
            {
                "q": "Interface or generic type parameter?",
                "a": "Use an interface when the behaviour differs per implementation and you call methods on it. Use a type parameter when the algorithm is the same for many types and you want to preserve the concrete type - containers, min/max, typed pipelines. Generics constraints are interfaces too, but a constraint like ~int describes a type set, not a method set.",
            },
            {
                "q": "When is returning an interface a mistake?",
                "a": "When the caller needs methods outside the interface, when the concrete type has useful fields, or when a nil pointer gets boxed into a non-nil interface. Return the concrete struct from constructors and let the caller narrow it to the interface it needs; that keeps the API open for new methods.",
            },
            {
                "q": "How do value and pointer receivers affect interface satisfaction?",
                "a": "The method set of T contains only value-receiver methods; *T contains both value- and pointer-receiver methods. So *T satisfies more interfaces than T. If a method mutates or must be shared, use a pointer receiver - but then only *T implements the interface, and storing a T value in it is a compile error.",
            },
        ],
        "spoken_answer": (
            "A Go interface is just a method set. Any type that has those methods satisfies it "
            "implicitly, which is why a fake in a test needs no base class or registration. The value is "
            "a pair: dynamic type and dynamic value. That pair explains the typed-nil trap - a nil "
            "pointer stored in an interface has a type, so the interface is not nil, and `err != nil` "
            "takes the failure path even though the message prints `<nil>`. Method sets differ between T "
            "and *T, so pointer receivers affect who satisfies what. I keep interfaces small and define "
            "them where they are consumed, return concrete structs from constructors, and only introduce "
            "an interface when there is a second implementation or a test boundary. The Python analogue "
            "shows the same idea: two classes with read() work interchangeably, and a falsy object is "
            "still not None - check identity, not truthiness."
        ),
        "project_drill": [
            {
                "q": "app/coach/judge.py has OllamaJudge and OpenAICompatibleJudge with no common base class, and get_judge returns either. How is that Go-style interface satisfaction?",
                "a": "The contract is the method set - judge(), available, name - not a declared parent. Callers such as app/coach/evaluation.py only call judge.judge(q, answer), so either provider works, and a test fake with the same method works too. get_judge composes the choice from configuration and availability, exactly like a constructor returning an interface.",
            },
            {
                "q": "app/coach/evaluation.py checks hasattr(llm, 'generate_json') before wrapping it in OllamaJudge. What does that check express?",
                "a": "It is structural satisfaction at runtime: the function does not care what llm is, only that it can generate JSON. Python has no compile-time interface check, so hasattr is the duck-typed stand-in for `llm satisfies JSONGenerator`. The Go equivalent would be a small interface with one method and a compile-time assertion `var _ JSONGenerator = (*Client)(nil)`.",
            },
            {
                "q": "tests/test_ats.py passes a FakeHttp that only provides _client.get to fetch_board, whose parameter is typed HttpClient. Why does that work, and what would break it?",
                "a": "fetch_board and _get_json only touch http._client.get, so the fake satisfies the part of HttpClient that is used. It would break the moment the code called another HttpClient method - robots_allowed, get_json, throttle - because the fake has none of them. That is the argument for defining the interface at the consumer as narrowly as the code actually uses it.",
            },
            {
                "q": "app/discovery/base.py's HttpClient.get returns None on an HTTPError, and get_text checks `response is None`. Why not `if not response`?",
                "a": "Because None is the failure sentinel, and truthiness is a different question. An empty but valid response object is not None; checking truthiness would conflate 'no response' with 'response with no content'. The same rule as the typed-nil trap: compare against the sentinel with is, not with a general falsy check.",
            },
            {
                "q": "app/coach/judge.py's get_judge returns None for provider 'none', and evaluation.py checks `judge is None` before calling judge.judge. What would a typed-nil version of that look like?",
                "a": "If get_judge returned a nil *OllamaJudge as the judge variable, `judge is None` would be false and the call would proceed into a method on a nil receiver - which panics if the method touches fields. Returning the untyped nil and checking identity is why the guard works. It is the interface-nil rule applied across a factory boundary.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a third source with read() only and pass it to load. "
            "Next, change load to `if not source: return 'missing'` and explain which valid source it "
            "wrongly rejects. Finally add a `write` method requirement and see which classes stop "
            "satisfying the contract."
        ),
        "common_errors": [
            "Believing a type must declare that it implements an interface.",
            "Comparing an interface holding a nil pointer with nil and expecting true.",
            "Returning an interface from a constructor that should return the concrete type.",
            "Making a ten-method interface when the caller uses two methods.",
            "Defining the interface next to the implementation instead of the consumer.",
            "Forgetting that pointer-receiver methods are not in the method set of T.",
        ],
        "modifications": [
            "Split the store contract into Saver and Getter and make remember take only what it needs.",
            "Add a nil-pointer fake and demonstrate the typed-nil check versus `is None`.",
            "Replace the fake with a stub that returns a fixed value and show the test still passes.",
            "Add a type check at runtime with a Protocol-like hasattr and discuss what it cannot verify.",
        ],
        "challenge": (
            "For a job store, define the smallest three interfaces a caller might need (read, write, "
            "query), implement them with SQLite and with an in-memory fake, and write a consumer that "
            "depends on only one of them. Then explain which interface you would delete first."
        ),
        "interview": [
            {"q": "What is the typed-nil trap in Go?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why are Go interfaces implicit, and what does that enable?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When should a function accept or return an interface?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "go-defer": {
        "depth": "full",
        "intro": (
            "In one sentence: defer schedules a call to run when the surrounding function returns, with "
            "its arguments frozen at the moment of the defer statement and the calls running in reverse "
            "order. This lesson covers defer, panic and recover, a runnable model of the defer stack, and "
            "the loop leak that bites real Go code."
        ),
        "what": (
            "defer registers a function call on the current goroutine's defer stack. The call's function "
            "value and arguments are evaluated immediately; the call itself runs when the function returns "
            "normally or unwinds from a panic. Calls run LIFO. panic stops normal execution and unwinds the "
            "stack running defers; recover, called directly from a deferred function, stops the unwind and "
            "returns the panic value. defer is for cleanup, not for control flow."
        ),
        "why": (
            "Cleanup that is written next to acquisition is easier to keep correct: unlock next to Lock, "
            "close next to Open, cancel next to WithCancel. It also runs on the error and panic paths, "
            "which is exactly where hand-written cleanup is forgotten. recover gives a server or a worker "
            "a panic boundary so one bad request does not kill the process. The costs are subtle: deferred "
            "arguments are captured early, loop defers pile up until the function ends, and recover can "
            "hide a bug if it is used as a general error mechanism."
        ),
        "where": [
            "mu.Lock() followed by defer mu.Unlock()",
            "defer file.Close() after a successful open",
            "defer response.Body.Close() in an HTTP client",
            "defer cancel() after context.WithCancel",
            "A recover boundary in an HTTP middleware or a worker goroutine",
        ],
        "how": [
            "The defer statement evaluates the function and its arguments now, then pushes the call.",
            "On return - normal or panic - the goroutine pops the stack LIFO and runs each call.",
            "A deferred closure can read and assign named return values, changing what the function returns.",
            "panic(value) starts unwinding; each deferred call runs during the unwind.",
            "recover() is only effective when called directly by a deferred function; it returns the panic value and stops the unwind.",
            "Outside a panic, recover returns nil - it is not a general error check.",
            "os.Exit skips defers; runtime.Goexit runs them. A deferred call that itself panics interrupts the original unwind with a new panic.",
            "defer inside a loop belongs to the function, not the iteration, so resources accumulate until the function returns.",
            "Modern Go can open-code simple defers, so the common case is cheap; do not contort code to avoid it.",
        ],
        "tradeoffs": [
            "Safety and locality vs a small amount of bookkeeping: defer keeps cleanup adjacent to acquisition and runs on every path.",
            "recover as a boundary vs as error handling: a top-level recover keeps a server alive; a recover around every function hides bugs.",
            "Named returns plus deferred mutation is powerful but surprising: the reader must know the defer runs after the return value is set.",
            "defer in a loop is convenient but leaks: extract the iteration into a function or close explicitly.",
            "Ignoring the error from a deferred Close is common; joining it into the named error is correct but more code.",
            "Order matters: defers run in reverse acquisition order, which is usually what resources want.",
        ],
        "architecture": [
            "function entry -> acquire resources -> push deferred calls",
            "return or panic -> pop LIFO -> run cleanup",
            "panic path -> deferred call -> recover -> stop unwind and return, or keep unwinding",
            "resource nesting: acquire A, defer release A, acquire B, defer release B -> LIFO releases B then A, the reverse of acquisition",
            "Python analogues: try/finally, with/__exit__, contextlib.ExitStack; Rust uses Drop; Java uses try-with-resources",
        ],
        "worked_example": (
            "The body sets x to 1, defers a print with x captured, changes x to 2, defers a second print, "
            "then panics. The event list is body sees x=2, second deferred, first deferred sees x=1: the "
            "calls run LIFO and the first one still sees 1 because its argument was evaluated at defer "
            "time. With recover enabled the panic becomes a return value; without it the panic propagates "
            "after the defers, and the cleanup still ran. The nested with blocks show the same reverse "
            "order for resources: open db, open file, work, close file, close db. The guarded function "
            "shows that a finally block runs before the return completes, which is why a deferred "
            "assignment can change a named result."
        ),
        "skeleton": """class Panic(Exception):
    pass


def run(body, use_recover):
    deferred = []

    def defer(fn, *args):
        # TODO: capture the call now, run it later
        ...

    try:
        result = body(defer)
    except Panic as exc:
        # TODO: recover only when asked
        ...
    finally:
        # TODO: run the deferred calls LIFO
        ...


# TODO: a body that defers two prints around a mutation and then panics
# TODO: show the same with recover disabled
# TODO: model nested resources with a context manager
""",
        "implementation": """class Panic(Exception):
    pass


def run(body, use_recover):
    deferred = []

    def defer(fn, *args):
        deferred.append((fn, args))

    try:
        result = body(defer)
    except Panic as exc:
        if not use_recover:
            raise
        result = f"recovered from {exc}"
    finally:
        while deferred:
            fn, args = deferred.pop()
            fn(*args)
    return result


events = []


def body(defer):
    x = 1
    defer(events.append, f"first deferred sees x={x}")
    x = 2
    events.append(f"body sees x={x}")
    defer(events.append, "second deferred")
    raise Panic("boom")


print("with recover:", run(body, use_recover=True))
print("events:", events)

events2 = []


def failing_body(defer):
    defer(events2.append, "cleanup")
    raise Panic("unhandled")


try:
    run(failing_body, use_recover=False)
except Panic as exc:
    print("unhandled:", exc)
print("cleanup still ran:", events2)


class Resource:
    def __init__(self, name, log):
        self.name = name
        self.log = log

    def __enter__(self):
        self.log.append(f"open {self.name}")
        return self

    def __exit__(self, *exc):
        self.log.append(f"close {self.name}")
        return False


log = []
with Resource("db", log):
    with Resource("file", log):
        log.append("work")
print("with order:", log)


def guarded():
    try:
        raise Panic("inner")
    except Panic as exc:
        return f"handled {exc}"
    finally:
        print("finally runs before the return completes")


print("guarded:", guarded())""",
        "line_notes": [
            "deferred stores the function and its arguments at defer time - that is the whole capture rule.",
            "The finally block runs on both the return path and the panic path.",
            "while deferred: pop() is LIFO, exactly like the Go defer stack.",
            "The first deferred call prints x=1 even though the body later set x=2.",
            "When use_recover is False the panic is re-raised, but the finally cleanup still runs.",
            "A nested with block closes in reverse order of opening: file before db.",
            "__exit__ returning False lets an exception propagate; returning True would swallow it.",
            "The finally in guarded() runs before the return value is delivered to the caller.",
        ],
        "expected_output": """with recover: recovered from boom
events: ['body sees x=2', 'second deferred', 'first deferred sees x=1']
unhandled: unhandled
cleanup still ran: ['cleanup']
with order: ['open db', 'open file', 'work', 'close file', 'close db']
finally runs before the return completes
guarded: handled inner""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A file-processing job dies with 'too many open files' on a directory of a few thousand "
            "files, even though every open has a matching defer f.Close(). The defers are registered "
            "inside a loop, so they all run when the whole function returns - thousands of descriptors "
            "stay open at once. Diagnose by counting open descriptors (lsof -p PID on Unix, or "
            "/proc/self/fd) while the loop runs, and by reading where the defer sits relative to the "
            "loop. Fixes: extract the per-file work into its own function so its defer runs each "
            "iteration, or close explicitly and handle the error. The same shape appears with defer "
            "rows.Close() in a loop and with defer tx.Rollback() after a committed transaction (it "
            "returns ErrTxDone). Also check the panic path: defer resp.Body.Close() before checking the "
            "error can dereference a nil response, and os.Exit skips defers entirely. Re-run with the "
            "descriptor count as the assertion, not just the final output."
        ),
        "followups": [
            {
                "q": "Why are defer arguments evaluated at defer time?",
                "a": "So the deferred call is predictable: it captures the values as they were when you wrote the statement. If arguments were evaluated at return time, a loop variable or a reassigned pointer would change the cleanup's behaviour. If you want late binding, defer a closure that reads the variable: the closure captures the variable, not its value.",
            },
            {
                "q": "How does recover work, and when does it return nil?",
                "a": "recover returns the value passed to panic and stops the unwinding, but only when called directly by a function that is running as a defer during a panic. Outside a panic it returns nil, and inside a nested function called by the deferred function it also returns nil. That is why the idiom is `defer func() { if r := recover(); r != nil { ... } }()`.",
            },
            {
                "q": "Can a deferred function change a named return value?",
                "a": "Yes. A deferred closure can assign to the named results after the return statement has set them, so the caller sees the final value. That is useful for joining a Close error into the result, and confusing when it is accidental. If you use it, make the named result and the defer obviously related.",
            },
            {
                "q": "Why is defer inside a loop dangerous?",
                "a": "Because defer is scoped to the function, not to the loop body. Every iteration pushes another call, so file descriptors, locks or transactions accumulate until the function returns. Extract the body into a helper function, or close explicitly. This is one of the most common production leaks.",
            },
            {
                "q": "defer versus explicit close - which do you choose?",
                "a": "defer for the common case: short functions, resources acquired and released in the same scope, and cleanup that must run on every path. Explicit close when the resource must be released before a long operation continues (a loop, a large download), or when the close error matters and you want to handle it at a specific point. Both beats forgetting cleanup on an error path.",
            },
        ],
        "spoken_answer": (
            "defer schedules a call for when the function returns. The arguments are evaluated at the "
            "defer statement, and the calls run LIFO, on the normal path, on the error path and during a "
            "panic. That makes it the right tool for unlock, close and cancel: the cleanup sits next to "
            "the acquisition and cannot be skipped. panic unwinds the stack running those defers; "
            "recover, called directly from a deferred function, stops the unwind and returns the panic "
            "value. It is a boundary mechanism, not error handling - recover outside a panic returns "
            "nil. The traps are captured arguments, defers accumulating in a loop, named-return mutation "
            "and os.Exit skipping everything. In Python I model it with try/finally and context "
            "managers: the finally always runs, and nested with blocks release in reverse order."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py session_scope is a context manager: try/yield/commit, except rollback and re-raise, finally close. Which part is the defer?",
                "a": "finally: session.close() is the defer - it runs on success, on failure and on a caller exception. commit is the success path and rollback is the failure path, mirroring a deferred cleanup plus a transaction decision. get_session in the same file repeats the shape as a FastAPI dependency, where the finally runs when the request ends.",
            },
            {
                "q": "app/api/main.py's lifespan is an asynccontextmanager with a single yield. How is the code after yield like a deferred call?",
                "a": "The context manager runs everything before yield at startup and everything after yield at shutdown, even if the app exits because of an error. It is defer at application scope: init_db and sync_sources acquire state, and the post-yield section releases it. There is no explicit stop call at each exit path.",
            },
            {
                "q": "app/server.py ServerThread defines __enter__/__exit__ (start/stop), and app/cli.py instead calls start() and stops it in a finally. What does each style guarantee?",
                "a": "The context-manager pair guarantees stop whenever the with block is left, including on an exception - exactly defer server.stop(). The cli.py try/finally achieves the same guarantee by hand and also keeps the server alive until Ctrl+C. Both are correct; the with version is shorter, the finally version can interleave the serving loop.",
            },
            {
                "q": "app/coach/coding.py _run_java creates a tmpdir and removes it in finally: shutil.rmtree(tmpdir, ignore_errors=True). Why is that a defer rather than code at the end of the happy path?",
                "a": "Because the function has many exits: compile failure, per-case timeout, an unexpected exception and success. A cleanup at the end of the happy path would leak the directory on every failure. The finally runs for all of them; ignore_errors keeps a cleanup failure from masking the real result. _run_sql's finally: conn.close() is the same pattern.",
            },
            {
                "q": "app/api/routes.py trigger_run sets _run_state['running'] = True inside a lock and resets it in finally. What bug would appear without the finally?",
                "a": "If run_daily raised and the flag were only reset on success, the dashboard would think a run is still in progress forever and refuse every later run. The finally restores the invariant on every path. Note the lock is held only for the flag update, not for the whole run - so it makes the two-field update atomic, not the long work.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a third deferred call and predict the event order "
            "before running. Next, replace defer(events.append, x) with defer(lambda: events.append(x)) "
            "and explain why the printed value changes: a closure captures the variable, while the "
            "argument list captures the value."
        ),
        "common_errors": [
            "Thinking defer runs at the end of the block or iteration rather than the function.",
            "Expecting the deferred call to see the final value of a variable instead of the captured argument.",
            "Using recover as ordinary error handling, or outside a deferred function.",
            "Registering defers in a loop and leaking descriptors, locks or transactions.",
            "Ignoring the error returned by a deferred Close.",
            "Expecting defers to run after os.Exit.",
        ],
        "modifications": [
            "Add a deferred call that itself panics and observe which panic the caller receives.",
            "Use a named result in the Python model by returning a mutable box, then mutate it in a defer, and compare with Go's named returns.",
            "Convert the loop-leak example into a helper function and show the descriptor count staying flat.",
            "Make __exit__ return True in the Resource example and explain why the exception disappears.",
        ],
        "challenge": (
            "Build a tiny defer/ExitStack utility in Python that supports LIFO cleanup, panic-like "
            "exceptions and recover at the boundary. Then reproduce the loop leak with it and fix it by "
            "scoping one stack per iteration."
        ),
        "interview": [
            {"q": "What are defer's execution order and argument-evaluation rules?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do panic and recover interact with defer?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can defer in a loop leak resources?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sys-compilation": {
        "depth": "full",
        "intro": (
            "In one sentence: a compiler turns source into a runnable artifact through separate stages - "
            "front end, middle end, back end and linker - and each stage can reject the program for a "
            "different reason. This lesson builds a tiny compiler in Python so you can see the stages, and "
            "connects each one to what C++, Rust, C# and CPython actually do."
        ),
        "what": (
            "The compilation pipeline: source text is preprocessed (C++), tokenised, parsed into an AST, "
            "checked for names and types, lowered to an intermediate representation, optimised, emitted as "
            "machine code or bytecode, assembled into object files and linked with libraries into an "
            "executable. Rust adds a borrow check on MIR before codegen; C# stops at IL and JITs at run "
            "time; CPython compiles to bytecode and interprets it."
        ),
        "why": (
            "Knowing which stage owns which error changes how you debug: a syntax error, a type error, a "
            "borrow error and an undefined reference come from four different tools with four different "
            "fixes. It also explains build times - C++ headers are re-preprocessed per translation unit, "
            "Rust borrow checking happens before codegen, JITs trade warmup for profile-guided speed - and "
            "why 'it compiles' never means 'it links' or 'it runs correctly'."
        ),
        "where": [
            "A C++ rebuild that takes minutes after one header change",
            "A Rust borrow error before any binary is produced",
            "A C# service that JITs on first request and warms up slowly",
            "A Python import that writes __pycache__ bytecode",
            "A linker error for a symbol that 'obviously exists'",
        ],
        "how": [
            "Front end: preprocessing (C++ includes and macros), lexing, parsing, AST, name resolution and type checking.",
            "Middle end: lower to IR (Rust HIR then MIR, LLVM IR, C# IL), run analyses (borrow check on MIR) and optimisations.",
            "Back end: instruction selection, register allocation, codegen to assembly, assembler to object files.",
            "Linker: resolve symbols across object files and libraries, relocate addresses, produce an executable or shared library.",
            "Loader: map the executable, resolve dynamic symbols, start the runtime.",
            "C++ translation units are independent: headers are textual inclusion, so every TU re-parses them; the ODR keeps definitions consistent.",
            "Rust compiles a crate at a time, checks borrows on MIR, monomorphises generics, then hands LLVM IR to codegen and links.",
            "C# compiles to IL in an assembly; the CLR JITs methods at runtime, with tiering and profile data; NativeAOT skips the JIT.",
            "CPython compiles source to bytecode, caches it as .pyc, and evaluates it in a VM; a JIT is an implementation choice, not a language requirement.",
        ],
        "tradeoffs": [
            "Optimisation vs compile time: every pass costs build latency for runtime speed that may not matter.",
            "Separate compilation vs whole-program optimisation: independent objects build incrementally; LTO sees everything but is slower and bigger.",
            "JIT vs AOT: a JIT sees the actual workload and can specialise, but pays warmup and memory; AOT starts fast and is predictable.",
            "Static vs dynamic linking: static is self-contained and fast to start; dynamic shares libraries and patches them independently.",
            "Headers vs modules: textual inclusion is simple and universal but re-parses everything; C++20 modules promise faster rebuilds with more tooling complexity.",
            "Incremental builds vs correctness: caches are fast but stale dependencies produce wrong results.",
            "Debug info and assertions vs binary size and speed.",
        ],
        "architecture": [
            "source -> preprocess (C++) -> tokens -> AST -> name/type check -> IR -> optimise -> codegen -> object -> linker -> executable",
            "Rust: crate -> HIR -> MIR + borrow check -> monomorphise -> LLVM IR -> object -> link",
            "C#: source -> Roslyn -> IL assembly -> CLR JIT (tiered) -> machine code",
            "CPython: source -> AST -> bytecode -> .pyc cache -> VM evaluation",
            "errors by stage: syntax (parse), type/name (check), borrow (MIR analysis), undefined reference (link), panic (runtime)",
        ],
        "worked_example": (
            "The expression (x + 2) * 3 goes through every stage. Tokenising yields the nine tokens; "
            "parsing builds mul(add(var x, num 2), num 3); the checker walks the tree with x: int and "
            "returns int; the emitter produces a stack program - LOAD x, PUSH 2, ADD, PUSH 3, MUL - and "
            "the VM executes it to 18. The second run uses y + 1 with an empty environment: the checker "
            "raises NameError before a single instruction is emitted, which is the same ordering as a "
            "Rust borrow error before codegen. The third run has an unbalanced parenthesis: the parser "
            "fails even earlier. Three stages, three different errors, three different messages."
        ),
        "skeleton": """import re

TOKEN_RE = re.compile(r"\\s*(\\d+|[a-z]+|[()+\\-*])")


def tokenize(source):
    # TODO: walk the source and return tokens; raise SyntaxError on a bad character
    ...


def parse(tokens):
    # TODO: recursive descent: expression -> term -> factor
    ...


def check(node, env):
    # TODO: return the type; raise NameError for unknown variables
    ...


def emit(node):
    # TODO: return a list of stack instructions
    ...


def execute(code, env):
    # TODO: run the stack machine
    ...


# TODO: compile (x + 2) * 3, print every stage, then show a check error and a parse error
""",
        "implementation": """import re

TOKEN_RE = re.compile(r"\\s*(\\d+|[a-z]+|[()+\\-*])")


def tokenize(source):
    source = source.strip()
    tokens = []
    pos = 0
    while pos < len(source):
        match = TOKEN_RE.match(source, pos)
        if not match:
            raise SyntaxError(f"bad token at {pos}: {source[pos]!r}")
        tokens.append(match.group(1))
        pos = match.end()
    return tokens


def parse(tokens):
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def take(expected=None):
        nonlocal pos
        token = peek()
        if token is None or (expected is not None and token != expected):
            raise SyntaxError(f"expected {expected!r}, got {token!r}")
        pos += 1
        return token

    def factor():
        token = take()
        if token == "(":
            node = expression()
            take(")")
            return node
        if token.isdigit():
            return ("num", int(token))
        if token.isalpha():
            return ("var", token)
        raise SyntaxError(f"unexpected token {token!r}")

    def term():
        node = factor()
        while peek() == "*":
            take()
            node = ("mul", node, factor())
        return node

    def expression():
        node = term()
        while peek() in {"+", "-"}:
            op = take()
            node = ("add" if op == "+" else "sub", node, term())
        return node

    tree = expression()
    if peek() is not None:
        raise SyntaxError(f"trailing token {peek()!r}")
    return tree


def check(node, env):
    kind = node[0]
    if kind == "num":
        return "int"
    if kind == "var":
        if node[1] not in env:
            raise NameError(f"unknown variable {node[1]!r}")
        return env[node[1]]
    left = check(node[1], env)
    right = check(node[2], env)
    if left != "int" or right != "int":
        raise TypeError(f"arithmetic needs int, got {left} and {right}")
    return "int"


OPS = {"add": "ADD", "sub": "SUB", "mul": "MUL"}


def emit(node):
    kind = node[0]
    if kind == "num":
        return [("PUSH", node[1])]
    if kind == "var":
        return [("LOAD", node[1])]
    return emit(node[1]) + emit(node[2]) + [(OPS[kind],)]


def execute(code, env):
    stack = []
    for op in code:
        name = op[0]
        if name == "PUSH":
            stack.append(op[1])
        elif name == "LOAD":
            stack.append(env[op[1]])
        else:
            right = stack.pop()
            left = stack.pop()
            if name == "ADD":
                stack.append(left + right)
            elif name == "SUB":
                stack.append(left - right)
            else:
                stack.append(left * right)
    return stack.pop()


source = "(x + 2) * 3"
tokens = tokenize(source)
print("tokens:", tokens)
tree = parse(tokens)
print("ast:", tree)
print("type:", check(tree, {"x": "int"}))
code = emit(tree)
print("code:", code)
print("result:", execute(code, {"x": 4}))

try:
    bad = parse(tokenize("y + 1"))
    check(bad, {})
except NameError as exc:
    print("check failed before codegen:", exc)

try:
    check(parse(tokenize("1 + (2 * 3")), {})
except SyntaxError as exc:
    print("parse failed:", exc)""",
        "line_notes": [
            "tokenize is the front end's first pass: it turns characters into a flat token stream.",
            "parse is recursive descent; each function handles one precedence level, so multiplication binds tighter than addition.",
            "factor handles the three atoms: a parenthesised expression, a number and a variable.",
            "check walks the tree with an environment and returns a type - it never emits code.",
            "A missing variable is a NameError at check time, not a runtime failure.",
            "emit is the back end: it lowers the AST to a stack instruction list.",
            "execute is the runtime: it interprets the emitted instructions.",
            "The driver prints each intermediate representation, which is how you debug a compiler stage by stage.",
            "The second try shows a check error before codegen; the third shows a parse error before the checker even runs.",
        ],
        "expected_output": """tokens: ['(', 'x', '+', '2', ')', '*', '3']
ast: ('mul', ('add', ('var', 'x'), ('num', 2)), ('num', 3))
type: int
code: [('LOAD', 'x'), ('PUSH', 2), ('ADD',), ('PUSH', 3), ('MUL',)]
result: 18
check failed before codegen: unknown variable 'y'
parse failed: expected ')', got None""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A C++ project builds every .cpp file cleanly but the link step fails with `undefined "
            "reference to void helper<int>(int)`. The template was declared in a header and defined in "
            "helper.cpp. The compiler happily compiles main.cpp - it sees the declaration - and compiles "
            "helper.cpp, but the instantiation helper<int> is never emitted because nothing in helper.cpp "
            "uses it. The linker is the first tool that sees both objects and notices the missing symbol. "
            "Diagnose it by reading the linker's symbol name, running nm on the object files to confirm "
            "the symbol is undefined in main.o and absent from helper.o, and checking where the "
            "definition lives. Fixes: move the template definition into the header, or add an explicit "
            "instantiation in helper.cpp, or use a non-template function. Then rebuild from a clean state, "
            "because an incremental build can hide the same problem. The general lesson: compile errors "
            "are per translation unit, link errors are about the whole program."
        ),
        "followups": [
            {
                "q": "Why can a C++ program compile but fail to link?",
                "a": "Compilation sees one translation unit at a time: it checks declarations, not whether a definition exists somewhere else. The linker resolves symbols across all objects and libraries. A declaration with no definition, a template defined only in a .cpp, a missing library or a mismatched signature produces a clean compile and an undefined-reference error at link time.",
            },
            {
                "q": "Why does Rust report a borrow error before producing any binary?",
                "a": "Because borrow checking is an analysis on MIR, in the middle end, before codegen. The compiler has already parsed and type-checked the crate, and it refuses to continue to LLVM IR. That is why a borrow error has no executable next to it: the pipeline stopped early by design.",
            },
            {
                "q": "What does a JIT add over an ahead-of-time compiler?",
                "a": "Runtime information: the JIT sees the actual types, call sites and hot methods, so it can specialise and inline based on the workload, and it can re-optimise (tiering). It costs warmup time, memory and a more complex runtime. AOT wins on startup, predictability and deployment simplicity; JIT often wins on peak throughput for long-running dynamic workloads.",
            },
            {
                "q": "Why are C++ rebuilds slow, and what actually helps?",
                "a": "Headers are textual inclusion: every translation unit re-preprocesses and re-parses the same declarations, and templates instantiate repeatedly. Helpers, in order: include-what-you-use and forward declarations to shrink the graph, precompiled headers, a faster build graph (Ninja), distributed or cached builds (ccache), and C++20 modules where tooling supports them. The measurement matters more than the folklore - use -ftime-trace or -H to see which header dominates.",
            },
            {
                "q": "Is Python interpreted or compiled?",
                "a": "Both. CPython compiles source to bytecode (and caches it in __pycache__), then interprets the bytecode in a virtual machine. That is why a syntax error appears at import time before any code runs, and why .pyc files exist. Other implementations may JIT or AOT-compile, and the language itself does not mandate either.",
            },
        ],
        "spoken_answer": (
            "Compilation is a pipeline, and each stage has its own job and its own errors. The front end "
            "preprocesses C++ headers or reads Rust or C# source, tokenises, parses to an AST and checks "
            "names and types. The middle end lowers to IR - Rust checks borrows on MIR - and optimises. "
            "The back end emits machine code or IL or bytecode, and the linker resolves symbols across "
            "objects and libraries. That separation explains the classic bugs: a template defined in a "
            ".cpp compiles fine and fails to link; a Rust borrow error stops before codegen; a C# service "
            "pays JIT warmup at runtime; Python reports a syntax error at import because it compiles to "
            "bytecode first. In my toy compiler the same three stages fail with three different messages: "
            "parse, check, then emit and run. When debugging, I first ask which stage produced the error, "
            "because that decides which tool and which fix are relevant."
        ),
        "project_drill": [
            {
                "q": "app/coach/coding.py _run_java writes Solution.java, runs javac, returns early on a non-zero exit, and only then runs java per test case. Why separate the stages?",
                "a": "Because you cannot execute what did not compile, and a compile error belongs to the whole submission rather than to each case. Running javac once and reporting its stderr avoids repeating the same failure for every input, and the per-case loop starts only after a valid class file exists - the same front-end-then-runtime split as the toy compiler.",
            },
            {
                "q": ".gitignore lists __pycache__/ and *.py[cod]. What does that say about bytecode?",
                "a": "That it is a derived artifact: CPython regenerates it from the source, and a stale or machine-specific .pyc should never be committed. It is the build-output rule applied to an interpreted language - the same reason object files and binaries are ignored in C++ projects.",
            },
            {
                "q": "app/coach/content/deep_topics.py imports every deep_part_*.py at import time and merges DEEP_BLUEPRINTS. How is that like linking?",
                "a": "Each batch module is a translation unit that contributes entries to one namespace. The aggregator is the linker: it combines them, and a missing module is simply absent (the docstring says a missing batch is not merged), while a broken module raises instead of being silently ignored - the import-time equivalent of an undefined or duplicate symbol. The final dictionary is the linked artifact.",
            },
            {
                "q": "app/coach/content/__init__.py builds TRACK_MODULES by merging extended track modules into authored ones with SimpleNamespace instead of replacing them. Why does order matter?",
                "a": "Because the merge is explicit: for a track that already exists, the authored TOPICS come first and the extended ones are appended; for a new track, the module is used as-is. TOPICS is then extended in TRACK_MODULES insertion order. Change the order and the generated questions and prerequisite lookups see a different sequence - the same way link order can affect which symbol wins.",
            },
            {
                "q": "app/api/main.py create_app mounts static directories, registers middleware and includes two routers at startup. Is that compilation or linking?",
                "a": "It is runtime assembly - closer to linking than to compilation. Each router is already a compiled module; create_app combines them into one application object, the way a linker combines objects. The middleware wraps the request path, like a call-through layer around the linked handlers. It also shows why startup tests matter: a missing router import fails at assembly time, not when a request arrives.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add the % operator through every stage - tokenizer, parser, "
            "checker, emitter and VM - and confirm the output. Next, add a bool type and make the checker "
            "reject true + 1; note which stage catches it and which stages never run."
        ),
        "common_errors": [
            "Assuming 'compiled' means fast: C# compiles to IL and JITs, and CPython compiles to bytecode and interprets.",
            "Blaming the compiler for a linker error - they are different tools with different inputs.",
            "Treating #include as an import with module semantics; it is textual inclusion in C++.",
            "Forgetting that templates must be visible where they are instantiated.",
            "Turning on every optimisation before measuring, then blaming the build for being slow.",
            "Confusing a borrow-check error (middle end) with a type error (front end) when debugging Rust.",
        ],
        "modifications": [
            "Add unary minus and show how the parser changes while the checker and emitter mostly do not.",
            "Add an optimisation pass that folds constant subexpressions, then compare the emitted code and the result.",
            "Make the VM print the stack after each instruction to see the postfix evaluation.",
            "Introduce a bool type and a comparison operator; find the smallest checker change that keeps codegen type-safe.",
        ],
        "challenge": (
            "Extend the toy compiler with variable assignment, a block scope and two types. Prove with a "
            "test that a type error is reported before any instruction executes, and draw the pipeline "
            "showing which stage owns each error class."
        ),
        "interview": [
            {"q": "Walk me through what happens from source to executable.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why can code compile but fail to link?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do JIT and AOT differ in trade-offs?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sys-rust-borrow": {
        "depth": "full",
        "intro": (
            "In one sentence: Rust lets you have many shared references or one mutable reference, never "
            "both, and a borrow ends at its last use rather than at the end of the block. This lesson "
            "models the borrow checker in runnable Python, then shows how the same aliasing rule appears "
            "in transactions, locks and connection pools in this repo."
        ),
        "what": (
            "Borrowing is using a value through a reference without taking ownership. A shared "
            "reference (&T) may be copied freely; a mutable reference (&mut T) is exclusive. Lifetimes "
            "track how long each borrow must stay valid, and the borrow checker rejects programs where a "
            "borrow outlives its referent or overlaps a conflicting borrow. Non-lexical lifetimes (NLL) "
            "compute liveness from actual uses, so a borrow that is never used again ends early. When "
            "the rules are too strict, interior mutability (Cell, RefCell, Mutex, atomics) moves the check "
            "to runtime or hardware."
        ),
        "why": (
            "The aliasing rule is the memory-safety and data-race rule in one sentence: if nobody can "
            "mutate while others read, there is no iterator invalidation, no use-after-free and no data "
            "race in safe code. It is enforced at compile time, so the cost is paid once rather than at "
            "every run, and there is no garbage collector needed for references. The price is that the "
            "checker sometimes rejects safe programs, and the fixes - restructuring, cloning, RefCell, "
            "locks - each have a real cost you must choose deliberately."
        ),
        "where": [
            "Updating a struct field through &mut self",
            "Iterating a collection while deciding what to change",
            "RefCell for graph or UI state with shared mutation",
            "Mutex/RwLock across threads",
            "Returning a reference to a field (lifetimes)",
        ],
        "how": [
            "Ownership: each value has one owner; assignment moves it unless the type is Copy.",
            "Borrowing: &T creates a shared reference, &mut T an exclusive one; the referent must outlive the borrow.",
            "Aliasing rule: any number of &T, or exactly one &mut T, never both at the same time.",
            "Lifetimes are regions of code where a reference may be used; the compiler infers them, and NLL ends a borrow at its last use.",
            "Method calls borrow all of self, so a method taking &mut self conflicts with an outstanding &self field borrow; direct field accesses can be disjoint.",
            "Iterators hold a borrow of the collection for as long as the iterator is used, which is why mutating during a for loop is rejected.",
            "Interior mutability: Cell<T> for Copy get/set through &self; RefCell<T> checks borrows at runtime and panics on violation; Mutex/RwLock for threads; atomics for primitives.",
            "Send and Sync decide which types may cross threads; the compiler uses them to prevent data races in safe concurrent code.",
            "Fixes: shorten the borrow, clone, restructure into disjoint fields, use indices, mem::take, or choose interior mutability deliberately.",
        ],
        "tradeoffs": [
            "Compile-time safety vs flexibility: the checker rules out whole bug classes but rejects some safe programs, forcing a redesign or a clone.",
            "RefCell vs Mutex: RefCell is single-threaded and panics on violation; Mutex blocks and works across threads; both move the check to runtime.",
            "Cell vs RefCell: Cell is cheap for Copy values but cannot hand out a reference; RefCell can borrow but counts at runtime.",
            "Clone vs restructure: cloning ends the borrow immediately but costs memory and hides shared state; restructuring keeps one owner but takes thought.",
            "Rc<RefCell<T>> vs a redesign: shared mutation is convenient and can create cycles and runtime panics; an index or message-passing design is often cleaner.",
            "Lock granularity: a short lock protects an invariant and releases; a long lock is one big exclusive borrow that blocks everyone.",
        ],
        "architecture": [
            "ownership tree: one owner per value, moves transfer it, drops run at scope end",
            "borrows: shared (&T) or exclusive (&mut T), each with a lifetime region",
            "borrow checker: records loans, computes liveness with NLL, rejects overlaps or dangling loans",
            "interior mutability: UnsafeCell is the primitive; Cell/RefCell/Mutex/atomics wrap it with different guarantees",
            "threads: Send (can move) and Sync (can share &T) gate cross-thread use",
        ],
        "worked_example": (
            "The borrow book starts with one shared borrow live. Asking for a mutable borrow is rejected "
            "because shared and mutable cannot overlap; releasing the shared borrow first makes the same "
            "request succeed - that is the NLL story in miniature, where the borrow's last use ended. Two "
            "mutable borrows conflict with each other, while many shared borrows are fine. The RefCell "
            "models interior mutability: the second borrow_mut is a runtime panic instead of a compile "
            "error, proving that RefCell keeps the same rule but checks it later. Finally the Owner move "
            "shows use-after-move: after move_to, the original may not be used again."
        ),
        "skeleton": """class BorrowError(Exception):
    pass


class BorrowBook:
    # TODO: track shared count and one mutable flag
    # TODO: reject shared while mutable, mutable while shared or mutable


def scenario(name, actions):
    # TODO: run actions and print ok or the first error
    ...


# TODO: scenarios for shared-then-mutable, release-then-mutable, two mutable, many shared
# TODO: a RefCell that panics at runtime instead of at compile time
# TODO: a move that makes the old owner unusable
""",
        "implementation": """class BorrowError(Exception):
    pass


class BorrowBook:
    def __init__(self):
        self.shared = 0
        self.mutable = False

    def borrow_shared(self):
        if self.mutable:
            raise BorrowError("shared borrow while mutable borrow is live")
        self.shared += 1

    def borrow_mutable(self):
        if self.mutable:
            raise BorrowError("second mutable borrow")
        if self.shared:
            raise BorrowError(f"mutable borrow while {self.shared} shared borrow(s) are live")
        self.mutable = True

    def release_shared(self):
        self.shared -= 1

    def release_mutable(self):
        self.mutable = False


def scenario(name, actions):
    book = BorrowBook()
    try:
        for action in actions:
            getattr(book, action)()
        print(f"{name}: ok")
    except BorrowError as exc:
        print(f"{name}: error: {exc}")


scenario("shared then mutable", ["borrow_shared", "borrow_mutable"])
scenario("shared released then mutable", ["borrow_shared", "release_shared", "borrow_mutable"])
scenario("two mutable", ["borrow_mutable", "borrow_mutable"])
scenario("many shared", ["borrow_shared", "borrow_shared"])
scenario("mutable then shared", ["borrow_mutable", "borrow_shared"])


class RefCell:
    def __init__(self, value):
        self.value = value
        self.borrowed = False

    def borrow_mut(self):
        if self.borrowed:
            raise BorrowError("already mutably borrowed at runtime")
        self.borrowed = True
        return self

    def set(self, value):
        self.value = value

    def release(self):
        self.borrowed = False


cell = RefCell(1)
first = cell.borrow_mut()
try:
    second = cell.borrow_mut()
except BorrowError as exc:
    print("refcell:", exc)
first.release()
again = cell.borrow_mut()
again.set(2)
again.release()
print("refcell value:", cell.value)


class Owner:
    def __init__(self, name):
        self.name = name
        self.moved = False

    def move_to(self, other_name):
        if self.moved:
            raise BorrowError(f"{self.name} was already moved")
        self.moved = True
        return Owner(other_name)


original = Owner("buffer")
moved = original.move_to("buffer2")
try:
    original.move_to("buffer3")
except BorrowError as exc:
    print("use after move:", exc)
print("new owner:", moved.name)""",
        "line_notes": [
            "BorrowBook keeps two pieces of state: the shared count and whether one mutable borrow exists.",
            "borrow_shared rejects when a mutable borrow is live; otherwise it increments the count.",
            "borrow_mutable rejects a second mutable borrow and any outstanding shared borrow.",
            "release_shared and release_mutable model the end of a borrow's lifetime.",
            "scenario runs the same sequence and prints ok or the first error - the checker's verdict.",
            "Releasing the shared borrow before requesting the mutable one is NLL: the last use ended.",
            "RefCell enforces the same rule at runtime; the second borrow_mut raises instead of failing to compile.",
            "Owner.move_to invalidates the source, so the second call is use-after-move.",
        ],
        "expected_output": """shared then mutable: error: mutable borrow while 1 shared borrow(s) are live
shared released then mutable: ok
two mutable: error: second mutable borrow
many shared: ok
mutable then shared: error: shared borrow while mutable borrow is live
refcell: already mutably borrowed at runtime
refcell value: 2
use after move: buffer was already moved
new owner: buffer2""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A Rust function that filters and extends a vector fails to compile: `for x in &values { if "
            "*x > 2 { values.push(*x); } }` with 'cannot borrow values as mutable because it is also "
            "borrowed as immutable'. The for loop holds a shared borrow for as long as the iterator is "
            "alive, and push needs an exclusive one. Diagnose by reading the whole error, not just the "
            "first line: it shows where the shared borrow starts, where it is used, and where the "
            "conflicting mutable borrow happens. Fixes, in order of preference: collect the additions "
            "into a separate vector and extend after the loop; iterate by index (for i in 0..values.len()) "
            "and index carefully; use retain or drain when removing, or a map/collect that builds a new vector; or "
            "split the data into disjoint fields so the borrows do not overlap. A clone would also compile "
            "but hides the design issue. Re-run the full test suite, because a borrow fix that changes "
            "iteration semantics can pass the compiler and fail the logic."
        ),
        "followups": [
            {
                "q": "Why can't you have a mutable and an immutable reference at the same time?",
                "a": "Because a reader could keep a pointer into memory that the writer reallocates or invalidates - the classic iterator-invalidation and data-race bug. The rule makes that impossible by construction. If you need shared mutation, use interior mutability, which makes the check explicit at runtime or with a lock.",
            },
            {
                "q": "What are non-lexical lifetimes, and why do they matter?",
                "a": "NLL compute a borrow's lifetime from where the reference is actually used, not from the enclosing block. So a shared borrow that is no longer used does not block a later mutable borrow, and many functions that needed restructuring in older Rust now just compile. The borrow still cannot outlive its referent; only the end point moves earlier.",
            },
            {
                "q": "RefCell, Cell or Mutex - how do you choose?",
                "a": "Cell for Copy values with get/set through &self, no references handed out. RefCell when you need to borrow the value and are single-threaded: it counts at runtime and panics on violation. Mutex or RwLock when multiple threads need access: it blocks instead of panicking and requires T: Send. Rc<RefCell<T>> is shared single-threaded mutation; Arc<Mutex<T>> is the thread-safe version.",
            },
            {
                "q": "How do you fix 'cannot borrow as mutable' inside a loop?",
                "a": "End the outstanding borrow before mutating: collect the changes and apply them after, use indices and copy the value out, use retain/drain, or split the borrow across disjoint fields. Cloning also ends the borrow but costs. The right fix depends on whether you are changing the collection's shape while reading it - usually a sign that a two-phase approach is clearer.",
            },
            {
                "q": "Does the borrow checker prevent all concurrency bugs?",
                "a": "It prevents data races in safe Rust: aliasing or mutation across threads is rejected through Send and Sync. It does not prevent deadlocks, logical race conditions, lost updates across separate lock acquisitions, or starvation. Those remain design problems, which is why lock granularity and invariants still matter.",
            },
        ],
        "spoken_answer": (
            "Rust's borrowing rule is: at any moment, either one mutable reference or any number of "
            "shared references. References are non-owning, so their lifetimes must stay inside the "
            "owner's. The borrow checker computes those lifetimes with NLL - a borrow ends at its last "
            "use - so the exact error often disappears if you simply stop using the reference earlier. "
            "Methods borrow all of self, which is why mutating a collection while iterating fails: the "
            "iterator holds a shared borrow. The fixes are to shorten the borrow, restructure into "
            "disjoint fields, collect then apply, or use interior mutability: Cell for Copy, RefCell for "
            "runtime-checked single-threaded mutation, Mutex or RwLock across threads. Those move the "
            "check to runtime or to the lock, with their own costs - a panic, a block, a deadlock. The "
            "checker prevents data races, not every concurrency bug."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py session_scope hands out a Session and closes it in finally. How is that a lifetime?",
                "a": "The Session is the owned value and the with block is its lifetime: after the block, close() has run and any use of the session is the analogue of a dangling reference. One owner, a bounded borrow, and a guaranteed release - the same shape as a Rust guard. get_session repeats it for the request lifetime.",
            },
            {
                "q": "app/db/base.py uses NullPool for SQLite with a comment about a fixed pool of 15 running out. How does that relate to aliasing?",
                "a": "A shared connection pool is shared mutable state: a connection handed to two sessions at once is the aliasing the borrow checker would reject. NullPool avoids reuse - each session opens its own cheap SQLite connection - so no connection is aliased across threads. It trades pooling efficiency for safety and concurrency, a classic interior-mutability trade-off.",
            },
            {
                "q": "app/db/base.py sets WAL mode and busy_timeout=30000. What is the borrow-checker analogy for SQLite's write lock?",
                "a": "The write transaction is an exclusive borrow of the database, and WAL lets readers keep their shared view while one writer works. busy_timeout makes a conflicting writer wait up to 30 seconds instead of failing immediately with 'database is locked'. It is a runtime lock, not a compile-time check - the failure mode is a timeout, not a type error.",
            },
            {
                "q": "app/api/routes.py holds _run_lock only while setting _run_state, then releases it and runs the job. Why is that a short mutable borrow?",
                "a": "The lock makes the two-field update of _run_state atomic with respect to other writers, not the long-running work; holding it for the whole run would serialise everything and block the dashboard. The with block is the borrow's lifetime, and the guard's release on exit is Rust's MutexGuard drop. The finally that resets running is a separate invariant - it runs on every exit path.",
            },
            {
                "q": "app/pipeline.py calls run_matching(..., commit_every=100), and matching.py commits every 100 jobs to release the SQLite write lock. How is that shortening a borrow?",
                "a": "A single write transaction is one long exclusive borrow of the database; committing releases it so the dashboard can save approvals and applications. Batching is the compromise between one huge borrow (fast but blocks everyone) and a commit per row (concurrent but slow). The comment in matching.py states exactly that reason.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a scenario with two shared borrows, release one, and "
            "confirm a mutable borrow still fails until the second is released. Add a Cell-like class "
            "for a Copy value, and make RefCell's borrower forget to release to see the next borrow fail."
        ),
        "common_errors": [
            "Thinking the borrow checker forbids mutation - it only forbids conflicting aliases.",
            "Reaching for clone() before understanding which borrow is too long.",
            "Believing RefCell is unsafe; it is safe but can panic at runtime.",
            "Assuming a borrow ends at the end of the block instead of at its last use (NLL).",
            "Holding a MutexGuard across an await or a long operation.",
            "Fighting the checker instead of changing ownership or splitting the data.",
        ],
        "modifications": [
            "Add a disjoint-field example: two &mut references to separate fields of one struct.",
            "Replace the RefCell with a Cell-like object and explain what it can no longer do (hand out references).",
            "Add a Move + Copy distinction: show a list (moves) versus an int (copies).",
            "Model a Mutex with a lock queue and show a deadlock when two locks are acquired in opposite orders.",
        ],
        "challenge": (
            "Write a toy borrow checker for a statement language with move, shared, mutable, release and "
            "use. Report the first violation with line numbers, and add a runtime RefCell mode so the "
            "same program can fail at compile time or at run time."
        ),
        "interview": [
            {"q": "Explain the aliasing rule and why it exists.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What are NLLs and how do they change error messages?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "RefCell vs Mutex - when do you use each?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
