"""Deep-topic blueprints, batch CR: templates, C# types, LINQ, async, MongoDB and DI.

Six full-depth entries from the systems track (C++ templates, C# value and
reference types, LINQ, async/await), cloud/DevOps (MongoDB) and aptitude
(data interpretation). Each follows the hand-written format: the mechanism,
real trade-offs, a runnable pure-Python lesson with its exact output, a
debugging case, five answered follow-ups, a spoken answer and a project drill
grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    # ------------------------------------------------------------------
    "sys-templates": {
        "depth": "full",
        "intro": (
            "In one sentence: a template is source code that the compiler stamps out once per "
            "type argument, so you write one algorithm and get zero runtime dispatch - and error "
            "messages that only make sense at instantiation. This lesson builds the C++ idea in "
            "Python: a generic function, a concept-like constraint with a readable error, and a "
            "per-type container factory."
        ),
        "what": (
            "A template is a compile-time recipe: the compiler generates a concrete function or "
            "class for each set of type arguments. std::vector<int> and std::vector<std::string> "
            "are two distinct types produced from one vector definition. The template itself is "
            "not code you call - the instantiations are."
        ),
        "why": (
            "You write the algorithm once and it works for every type that satisfies its "
            "requirements, with no virtual call and no boxing - zero overhead. The cost is paid "
            "in compile time and diagnostics: a wrong type is only discovered when the template "
            "is instantiated, and the error points inside library code, not at your call site. "
            "Concepts move that failure to the boundary."
        ),
        "where": [
            "A generic vector-like container",
            "Constraining a sort to comparable types",
            "Generic algorithms over any sequence",
            "Policy-based classes where a type parameter selects behaviour",
        ],
        "how": [
            "The template is parsed once, but instantiated per type argument.",
            "Each instantiation produces its own concrete code - int and string versions do not share machine code.",
            "Dependent names are resolved at instantiation, which is why errors surface there.",
            "C++20 concepts constrain the parameter: the compiler rejects a type before instantiating the body.",
            "Because instantiation needs the definition, template code usually lives in headers.",
            "Without a concept the error comes from deep inside the body; with one it names the failed requirement.",
        ],
        "tradeoffs": [
            "Compile-time polymorphism vs virtual functions: templates avoid runtime dispatch but duplicate code per type and lengthen compiles.",
            "Concepts vs unconstrained templates: better diagnostics and overload control, at the cost of writing and maintaining the constraints.",
            "Header-only vs separating definitions: headers let every translation unit instantiate, but increase compile times and coupling.",
            "Generic code vs concrete code: genericity is reused, but each instantiation must still be correct for that type.",
            "Code bloat: one instantiation per type combination can grow binaries; virtual dispatch keeps one copy.",
            "Duck typing vs explicit requirements: unconstrained templates accept anything until the body fails; concepts fail early.",
        ],
        "architecture": [
            "template definition: parameterised source",
            "instantiation: compiler substitutes a concrete type and checks the body",
            "concept: a named set of requirements checked at the boundary",
            "header: where the definition must be visible",
            "generated code: one concrete function or class per instantiation",
        ],
        "worked_example": (
            "max_by is one algorithm; called with a list of strings and len it instantiates a "
            "string version, and with a list of ints and an identity key it instantiates an int "
            "version. Calling it with a mixed list compiles in Python but fails inside the loop "
            "with \"'>' not supported between instances of 'str' and 'int'\" - the analogue of a "
            "template error inside the body. max_checked adds a concept-like guard that rejects "
            "the same call up front with a message naming the violated requirement. Finally, "
            "make_stack(int) and make_stack(str) produce two distinct classes from one "
            "definition - exactly what per-type instantiation means."
        ),
        "skeleton": """from typing import Callable, Iterable, TypeVar

T = TypeVar("T")


def max_by(items: Iterable[T], key: Callable[[T], int]) -> T:
    # TODO: generic maximum over any comparable key
    ...


def max_checked(items, key):
    # TODO: check the "concept" before running
    ...


def make_stack(kind):
    # TODO: return a Stack class specialised for kind
    ...


print(max_by(["go", "python", "c"], len))
IntStack = make_stack(int)
stack = IntStack()
stack.push(1)
print(stack)
""",
        "implementation": """from typing import Callable, Iterable, TypeVar

T = TypeVar("T")


def max_by(items: Iterable[T], key: Callable[[T], int]) -> T:
    best = None
    for item in items:
        if best is None or key(item) > key(best):
            best = item
    return best


print("longest:", max_by(["go", "python", "c"], len))
print("largest:", max_by([3, 41, 15], lambda n: n))

try:
    max_by([3, "python", 15], lambda n: n)
except TypeError as exc:
    print("unconstrained error:", exc)


def max_checked(items, key):
    items = list(items)
    kinds = sorted({type(item).__name__ for item in items})
    if len(kinds) > 1:
        raise TypeError(f"Comparable violated: mixed {kinds}")
    return max_by(items, key)


try:
    max_checked([3, "python", 15], lambda n: n)
except TypeError as exc:
    print("concept error:", exc)


def make_stack(kind):
    class Stack:
        def __init__(self):
            self.items = []

        def push(self, value):
            if not isinstance(value, kind):
                raise TypeError(f"Stack[{kind.__name__}] rejects {type(value).__name__}")
            self.items.append(value)

        def pop(self):
            return self.items.pop()

        def __repr__(self):
            return f"Stack[{kind.__name__}]({self.items!r})"

    return Stack


IntStack = make_stack(int)
StrStack = make_stack(str)
numbers = IntStack()
numbers.push(1)
numbers.push(2)
print("stack:", numbers)
print("popped:", numbers.pop(), "| left:", numbers)
text = StrStack()
text.push("a")
print(text)
try:
    text.push(1)
except TypeError as exc:
    print("instantiation error:", exc)
print("distinct classes:", IntStack is not StrStack)""",
        "line_notes": [
            "max_by is the template: it never mentions a concrete type.",
            "The mixed list fails inside the loop, not at the call: an instantiation-time error.",
            "max_checked checks the requirement first: that is a concept, and the message names the rule, not a line in the body.",
            "make_stack returns a new class per kind: one definition, two instantiations.",
            "The specialised class rejects the wrong type at push: the contract is enforced at instantiation.",
        ],
        "expected_output": """longest: python
largest: 41
unconstrained error: '>' not supported between instances of 'str' and 'int'
concept error: Comparable violated: mixed ['int', 'str']
stack: Stack[int]([1, 2])
popped: 2 | left: Stack[int]([1])
Stack[str](['a'])
instantiation error: Stack[str] rejects int
distinct classes: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A teammate's generic function compiles for ints but produces pages of errors for a "
            "custom type. Read the first error, not the last: it names the operation the body "
            "needs (often operator< or a missing method). Reproduce with the smallest "
            "instantiation, swap in int to confirm the body is fine, then either make the type "
            "satisfy the requirement or add a concept so the compiler rejects it at the boundary "
            "with one clear message. Do not 'fix' it by casting inside the template: that hides "
            "the requirement. Finally add a test that instantiates the template with every type "
            "you actually use."
        ),
        "followups": [
            {
                "q": "Are templates runtime polymorphism?",
                "a": "No. The type is fixed at compile time and the compiler generates concrete code per instantiation; virtual functions are the runtime mechanism (a vtable lookup). Templates are compile-time polymorphism, which is why they have zero dispatch overhead but cannot choose a type at run time.",
            },
            {
                "q": "Why does template code usually live in headers?",
                "a": "Because the compiler needs the full definition to instantiate it in every translation unit that uses it. A declaration alone lets the call compile and fails at link time with an undefined symbol, which is a famously confusing error. Header-only code (or explicit instantiation) keeps the definition visible.",
            },
            {
                "q": "What do concepts add over SFINAE?",
                "a": "Concepts state requirements declaratively and produce a short, ordered diagnostic naming the failed constraint; SFINAE removes overloads silently and leaves you with 'no matching function' plus pages of candidates. Concepts also participate in overload resolution and support abbreviated syntax. They do not change what the code does - they change how failure is reported and selected.",
            },
            {
                "q": "What is the cost of template instantiation?",
                "a": "Compile time and code size: each combination of type arguments generates its own code, and heavily included headers are re-instantiated in every translation unit. Runtime cost is usually zero because everything is resolved statically - that is the trade.",
            },
            {
                "q": "How would you limit a sort template to comparable types?",
                "a": "In C++20, constrain it: `template <std::totally_ordered T>` or a requires clause. Before concepts, use a trait with enable_if, or document the requirement. In the lesson, max_checked does the runtime analogue: check the requirement once and raise a message that names it.",
            },
        ],
        "spoken_answer": (
            "Templates are compile-time polymorphism: I write one algorithm and the compiler "
            "instantiates it for each type, so there is no virtual dispatch and no boxing. The "
            "cost is that errors appear at instantiation, often inside library code, and that "
            "every translation unit needs the definition - hence headers. C++20 concepts put the "
            "requirements at the boundary, so a wrong type is rejected with a message naming the "
            "constraint instead of a wall of template noise. In the lesson I show the same arc in "
            "Python: one generic max, a mixed-type call that fails inside the body, a guarded "
            "version that fails up front, and a factory that produces a distinct class per type."
        ),
        "project_drill": [
            {
                "q": "app/discovery/base.py defines SourceAdapter with an abstract fetch() and a concrete collect(). Why is that a template method rather than a plain interface?",
                "a": "Because the base fixes the algorithm - dedupe by URL hash, drop rows without a URL or title, keep order - and leaves only the policy (fetch) to subclasses. A plain interface would force every adapter to reimplement dedupe. See app/discovery/base.py and the eight subclasses in app/discovery/feeds.py (RemotiveAdapter, RssAdapter, ...).",
            },
            {
                "q": "app/discovery/feeds.py has many adapters subclassing SourceAdapter. What is the per-type instantiation analogue?",
                "a": "Each subclass is one instantiation of the same recipe with a different source type: collect() is reused while fetch() is specialised. The difference from C++ templates: dispatch here is runtime virtual lookup and there is one copy of collect(), not one per subclass.",
            },
            {
                "q": "app/config.py Settings is a dataclass with defaults and per-instance fields. How is that like a class template?",
                "a": "One definition generates behaviour for every field type; the annotations are parameters. But Python resolves them at runtime and generates no per-type code, so it is closer to duck typing than to instantiation - the type hints are not enforced.",
            },
            {
                "q": "app/domain/requirements.py defines Field with value: Any. What would a C++ version gain from a template parameter?",
                "a": "Static type checking per field (Field[int], Field[datetime]) and no Any at all: the compiler would reject assigning a string to a Field[int]. The price is that heterogeneous collections of fields then need a common base or a variant. See app/domain/requirements.py.",
            },
            {
                "q": "app/coach/content/deep_topics.py imports every deep_part_*.py and merges DEEP_BLUEPRINTS. How is that like header inclusion?",
                "a": "Both make definitions visible to the unit that needs them, and both grow import/compile time with each included file. Python imports are runtime and idempotent; C++ includes are textual and repeated. See app/coach/content/deep_topics.py.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then delete the concept guard and re-run: the "
            "error moves from the boundary into the loop. Explain in one sentence why concepts "
            "improve diagnostics."
        ),
        "common_errors": [
            "Believing templates are runtime polymorphism.",
            "Reading the last error instead of the first when instantiation fails.",
            "Putting a template definition in a .cpp file and getting a link error.",
            "Casting inside the template instead of expressing the requirement.",
        ],
        "modifications": [
            "Add a min_by using the same pattern and run it with strings and ints.",
            "Make make_stack accept a converter and show what changes for float.",
            "Turn the concept check into a Protocol-based check and compare the error message.",
        ],
        "challenge": (
            "Write a generic group_by(items, key) that works for any hashable key, then add a "
            "constraint that rejects unhashable keys with one clear message before any work happens."
        ),
        "interview": [
            {"q": "What is the difference between compile-time and runtime polymorphism?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why do template errors look so bad, and how do concepts help?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why must template definitions be visible at instantiation?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    "sys-csharp-types": {
        "depth": "full",
        "intro": (
            "In one sentence: a C# struct is a value type - assignment copies the whole value - "
            "while a class is a reference type - assignment copies the reference, so two "
            "variables share one object. This lesson reproduces both semantics in Python, shows "
            "the shallow-copy trap inside a struct, and models ref/out explicitly."
        ),
        "what": (
            "C# has two families of types. Value types (structs, int, DateTime) carry their data "
            "directly; assignment and argument passing copy the value. Reference types (classes, "
            "arrays) carry a reference to a heap object; assignment copies the reference, so "
            "aliases observe the same mutation. ref and out pass a location rather than a value, "
            "letting a method write back to the caller's variable."
        ),
        "why": (
            "The distinction decides whether a method can change the caller's data, whether two "
            "variables are aliases, and how much copying costs. Choosing wrong produces two "
            "classic bugs: a struct that silently shares a list field, or a class assumed to be a "
            "snapshot when it is a live alias. Interviewers ask it because it separates people who "
            "memorised 'struct = stack' from people who understand copy semantics."
        ),
        "where": [
            "A Point struct used in geometry and graphics",
            "A shared service class injected into many components",
            "Equality and hashing of keys (value equality vs identity)",
            "ref/out parameters for parse methods like int.TryParse",
        ],
        "how": [
            "A struct variable holds its fields inline; assigning it copies every field.",
            "A class variable holds a reference; assigning it copies the reference only.",
            "Copying a struct is shallow: a reference field inside is copied as a reference.",
            "`ref` passes the variable's location, so writes inside the method are visible outside.",
            "`out` is like ref but must be assigned before the method returns - the TryParse pattern.",
            "Equality follows the same split: structs get field equality by default, classes get reference equality unless Equals is overridden.",
        ],
        "tradeoffs": [
            "Structs: no heap allocation and value semantics, but copying large structs is expensive and mutable structs are error-prone.",
            "Classes: cheap to pass (one reference) and support polymorphism, but aliasing makes changes visible everywhere.",
            "Mutable structs: convenient fields, but changes to a copy are silently lost - the compiler now warns in many cases.",
            "ref/out: explicit write-back, but they make data flow harder to follow and cannot be used with async methods.",
            "Equality: value equality makes structs good dictionary keys; reference equality makes classes good identity tokens.",
            "Readonly structs: safe value semantics, but every 'modification' allocates a new copy.",
        ],
        "architecture": [
            "value type: variable -> inline fields -> assignment copies fields",
            "reference type: variable -> reference -> heap object -> assignment copies reference",
            "struct with a reference field: inline field is a reference -> shallow copy shares the target",
            "ref/out: caller variable location -> callee writes through it",
            "equality: value equality (fields) vs reference equality (identity)",
        ],
        "worked_example": (
            "Service a = new Service(\"auth\"); Service b = a; b.Name = \"billing\" changes a too, "
            "because a and b point at one object. Point p = new(1, 2); Point q = p; q.X = 99 leaves "
            "p at 1, because q is a copy. Now put a List inside the struct: q.Items.Add(2) is "
            "visible through p.Items, because the copy was shallow and both structs hold the same "
            "list reference. Finally, a method taking int without ref cannot change the caller's "
            "variable - it only rebinds its local copy - while a method taking ref int can."
        ),
        "skeleton": """class Service:
    # TODO: reference type - assignment copies the reference
    ...


class Point:
    # TODO: value type - copy() returns an independent Point
    ...


class Bag:
    # TODO: a struct-like copy that is shallow
    ...


def increment(value):
    # TODO: no ref - the caller does not see the change
    ...


def increment_ref(box):
    # TODO: write through a location
    ...


def try_parse(text, out):
    # TODO: the out parameter pattern
    ...
""",
        "implementation": """class Service:                     # class -> reference type
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"Service({self.name!r})"


class Point:                       # struct -> value type
    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x, self.y = x, y

    def copy(self):                # what struct assignment does
        return Point(self.x, self.y)

    def __repr__(self):
        return f"Point({self.x}, {self.y})"


a = Service("auth")
b = a                              # copies the reference
b.name = "billing"
print("class alias:", a.name, "| same object:", a is b)

p = Point(1, 2)
q = p.copy()                       # copies the value
q.x = 99
print("struct copy:", p, q, "| same object:", p is q)


class Bag:                         # a struct holding a reference field
    def __init__(self, items):
        self.items = items

    def copy(self):
        return Bag(self.items)     # shallow, like a struct copy


x = Bag([1])
y = x.copy()
y.items.append(2)
print("shallow copy:", x.items, y.items, "| shared list:", x.items is y.items)


def increment(value):              # int without ref
    value = value + 1
    return value


def increment_ref(box):            # ref int: write through the location
    box[0] += 1


n = 1
increment(n)
print("without ref:", n)
counter = [1]
increment_ref(counter)
print("with ref:", counter[0])


def try_parse(text, out):           # out parameter
    try:
        out["value"] = int(text)
        return True
    except ValueError:
        return False


slot = {}
print("out parse:", try_parse("42", slot), slot)
empty = {}
print("out parse bad:", try_parse("x", empty), empty)""",
        "line_notes": [
            "b = a copies the reference: one object, two names.",
            "q = p.copy() copies the value: two independent Points.",
            "Bag.copy() is shallow, so the list inside is still shared - exactly a struct copy.",
            "increment rebinds a local; the caller's int is unchanged.",
            "increment_ref writes through a mutable location, the ref analogue.",
            "try_parse assigns out only on success - the out contract is 'assigned or unchanged'.",
        ],
        "expected_output": """class alias: billing | same object: True
struct copy: Point(1, 2) Point(99, 2) | same object: False
shallow copy: [1, 2] [1, 2] | shared list: True
without ref: 1
with ref: 2
out parse: True {'value': 42}
out parse bad: False {}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A settings struct is passed into a method that sets config.Timeout = 30. The caller "
            "still sees the old timeout. Why? The struct was passed by value: the method mutated "
            "a copy. Diagnose by printing id() inside and outside (or in C#, checking whether the "
            "parameter is ref), then choose: make it a class if identity and sharing are intended, "
            "return the modified struct, or pass ref. The opposite bug is a class assumed to be a "
            "snapshot: a 'copy' variable still aliases the original, so a later change leaks. "
            "Rule: decide per type whether you want value or reference semantics, and test the "
            "decision - a test that mutates the copy and asserts the original is unchanged "
            "catches it."
        ),
        "followups": [
            {
                "q": "Is a string a value type or reference type in C#?",
                "a": "A reference type with value-like behaviour: string is immutable and overrides equality to compare contents, so assignment and == feel like values. The reference is copied, but no operation can mutate the shared instance - a useful reminder that immutability is what makes sharing safe.",
            },
            {
                "q": "What is boxing?",
                "a": "Wrapping a value type in an object so it can be used as a reference type (storing an int in an ArrayList, casting to object). It allocates and copies, and unboxing copies back. Generics avoid it - one reason List<int> beats ArrayList.",
            },
            {
                "q": "Why are mutable structs discouraged?",
                "a": "Because every assignment, argument pass and collection access copies them, so mutations often hit a copy and vanish silently. Make structs small, immutable and readonly, and use classes when identity or mutation matters.",
            },
            {
                "q": "What is the difference between ref and out?",
                "a": "Both pass a location so the callee can write the caller's variable. ref requires the variable to be initialised before the call and can be read and written; out must be assigned by the callee before it returns and is used for methods like TryParse that produce a value.",
            },
            {
                "q": "How does equality differ between structs and classes?",
                "a": "Structs inherit field-by-field value equality (and a matching hash code) from ValueType, so two Points with the same coordinates are equal. Classes use reference equality unless they override Equals/GetHashCode, so two Services with the same name are different objects.",
            },
        ],
        "spoken_answer": (
            "C# splits types into value types and reference types. A struct variable holds its "
            "fields inline, so assignment copies them; a class variable holds a reference, so "
            "assignment copies the reference and both names see one object. That single rule "
            "explains aliasing, why mutating a struct argument does not affect the caller, and why "
            "a struct containing a list still shares that list - the copy is shallow. ref and out "
            "pass a location when write-back is intended. I would choose a struct for small "
            "immutable values like Point and a class for shared identity like a service, and I "
            "would test the choice by mutating a copy and asserting the original."
        ),
        "project_drill": [
            {
                "q": "app/integrations/portals.py marks PortalCapability as @dataclass(frozen=True). Why is that the struct-like choice?",
                "a": "It is a small immutable value: frozen prevents accidental mutation of the capability table and makes it hashable, so entries can live in sets or as dict keys. Mutating one would silently change global policy for every caller. See app/integrations/portals.py.",
            },
            {
                "q": "app/discovery/base.py's RawJob is a mutable @dataclass with list and dict fields. Why reference semantics there?",
                "a": "An adapter constructs one RawJob and passes it by reference into collect(); copying it at every step would be wasteful and would lose the shared list fields. It is also read once and discarded, so aliasing is not a hazard. See app/discovery/base.py.",
            },
            {
                "q": "app/config.py caches get_settings() with lru_cache, while load_settings() builds a fresh Settings each call. What does that mean in value/reference terms?",
                "a": "get_settings() hands every caller the same mutable instance - class-like reference semantics, so a mutation would be visible everywhere - while load_settings() gives an independent value. The code treats the cached instance as read-only by convention; making Settings frozen would enforce it. See app/config.py.",
            },
            {
                "q": "app/coach/evaluation.py's Evaluation dataclass uses field(default_factory=list). How is that the value-vs-reference lesson again?",
                "a": "Each instance gets its own list; a shared default would be the struct-with-a-shared-reference bug at class scale. default_factory is the explicit 'new value per instance' rule. See app/coach/evaluation.py.",
            },
            {
                "q": "SQLAlchemy sessions return the same object for the same row. Which C# notion is that?",
                "a": "Reference semantics plus an identity map: two lookups in one session hand back the same instance, so mutating one is visible through the other, like two variables pointing at one class instance. Across sessions you get different instances, which is why you compare primary keys, not `is`. See app/db/base.py.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change Bag.copy to deep-copy the list "
            "(Bag(list(self.items))) and explain which line's output changed and why."
        ),
        "common_errors": [
            "Assuming everything in C# is a reference type.",
            "Expecting a struct passed to a method to be mutated in place.",
            "Forgetting that a struct copy is shallow.",
            "Using == on classes and expecting value equality.",
        ],
        "modifications": [
            "Add a readonly-style Point with a with_x method that returns a new Point.",
            "Replace the list-based ref with a small Box class and compare readability.",
            "Give Service an Equals-like __eq__ and show how identity checks differ.",
        ],
        "challenge": (
            "Model a C# array of structs: a list of Points where points[0].x = 5 modifies the "
            "element in place. Then explain why `for p in points: p.x = 5` behaves differently for "
            "a list of structs in C# (foreach gives a copy) than for this Python list of objects."
        ),
        "interview": [
            {"q": "Explain value types versus reference types in C#.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you choose a struct over a class?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What do ref and out do, and when would you avoid them?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    "sys-linq": {
        "depth": "full",
        "intro": (
            "In one sentence: a LINQ query describes work, it does not do it - Where, Select and "
            "OrderBy build a deferred pipeline that runs only when enumerated, and runs again "
            "every time you enumerate it. This lesson builds that pipeline in Python, shows the "
            "double-enumeration trap, and contrasts LINQ's re-enumerable query with a one-shot "
            "Python generator."
        ),
        "what": (
            "LINQ (Language-Integrated Query) is a set of extension methods over IEnumerable<T> - "
            "Where, Select, OrderBy, GroupBy, Join and friends - that compose into a query. The "
            "operators are lazy: each returns a new sequence that pulls items from the source on "
            "demand. ToList/ToArray/Count/First materialise or force it."
        ),
        "why": (
            "Deferred execution lets you build and refine a query cheaply, stream results without "
            "holding everything in memory, and translate the same expression to SQL in EF Core. "
            "It is also the source of subtle bugs: a query over a mutable list sees later changes, "
            "a query over a database runs on every enumeration, and side effects inside a query "
            "run once per item per pass."
        ),
        "where": [
            "Filtering a database query in EF Core",
            "Reusing an IEnumerable over a changing list",
            "Transforming API payloads in memory",
            "Composing paging and sorting over large sequences",
        ],
        "how": [
            "Where(predicate) wraps the source: each MoveNext pulls from the source and tests the predicate.",
            "Select(selector) projects each surviving item when it is pulled.",
            "OrderBy must consume the entire source before yielding the first item - it buffers.",
            "Nothing runs when the query is built; foreach/ToList starts a fresh enumeration.",
            "Enumerating the same query again starts from the beginning: for a database that is a second query.",
            "Materialise with ToList when you need the result twice or the source will change.",
        ],
        "tradeoffs": [
            "Laziness vs predictability: deferred queries stream and compose, but when and how often they run is implicit.",
            "ToList vs re-enumeration: materialising costs memory but guarantees one execution; re-enumerating saves memory but repeats I/O.",
            "Query syntax vs method syntax: `from ... where ... select` reads better for joins and multiple froms; methods compose better elsewhere.",
            "Expression trees vs delegates: IQueryable translates to SQL (server-side), IEnumerable runs in memory (client-side) - same syntax, very different cost.",
            "Side effects in queries: convenient logging, but they run once per enumeration and break idempotence.",
            "Streaming vs buffering: most operators stream; OrderBy/GroupBy/Reverse buffer.",
        ],
        "architecture": [
            "source: IEnumerable<T> (in memory) or IQueryable<T> (expression tree -> SQL)",
            "operators: each returns a new sequence wrapping the previous",
            "iterator: MoveNext pulls one item at a time through the chain",
            "materialisation: ToList/ToArray/Count forces the pipeline",
            "re-enumeration: GetEnumerator() again -> the whole chain runs again",
        ],
        "worked_example": (
            "numbers.Where(n => n % 2 == 0).Select(n => n * 10) prints nothing when built. "
            "ToList() runs it once: 20 and 40, seven trace steps. Running ToList() again runs the "
            "filters again - fourteen steps. With a database source that is two round trips, and "
            "if the list changed in between, the second result can differ from the first. "
            "OrderBy(...) adds a buffer: it must read every item before it can yield the smallest. "
            "And a plain Python generator, unlike a LINQ query object, is exhausted after one pass."
        ),
        "skeleton": """class Query:
    # TODO: a re-enumerable deferred query (__iter__ builds a fresh iterator)
    ...


def where(predicate, source):
    # TODO: return a Query that filters lazily
    ...


def select(selector, source):
    # TODO: return a Query that projects lazily
    ...


def order_by(key, source):
    # TODO: buffer and sort only when enumerated
    ...


numbers = [1, 2, 3, 4, 5]
query = select(lambda n: n * 10, where(lambda n: n % 2 == 0, numbers))
print(list(query))
print(list(query))
""",
        "implementation": """trace = []


class Query:
    # A re-enumerable deferred query, like IEnumerable<T>.

    def __init__(self, factory):
        self._factory = factory

    def __iter__(self):
        return self._factory()


def where(predicate, source):
    def run():
        for item in source:
            trace.append(f"where {item}")
            if predicate(item):
                yield item

    return Query(run)


def select(selector, source):
    def run():
        for item in source:
            trace.append(f"select {item}")
            yield selector(item)

    return Query(run)


def order_by(key, source):
    def run():
        yield from sorted(source, key=key)

    return Query(run)


numbers = [1, 2, 3, 4, 5]
query = select(lambda n: n * 10, where(lambda n: n % 2 == 0, numbers))
print("built:", trace)

print("first pass:", list(query))
print("steps:", len(trace))

print("second pass:", list(query))
print("steps after re-enumeration:", len(trace))

print("ordered:", list(order_by(lambda n: -n, query)))

data = [1, 2, 3]
changing = where(lambda n: n > 1, data)
data.append(4)
print("deferred over a mutable source:", list(changing))

one_shot = (n for n in numbers)
print("generator first:", list(one_shot))
print("generator second:", list(one_shot))""",
        "line_notes": [
            "Building the query appends nothing to trace: operators only wrap.",
            "list(query) calls __iter__, which creates a fresh generator: one full pass.",
            "The second pass repeats the whole pipeline - the double-enumeration trap.",
            "order_by buffers: sorted() consumes everything before yielding one item.",
            "A generator is its own iterator, so the second list() is empty - LINQ's query object is not.",
        ],
        "expected_output": """built: []
first pass: [20, 40]
steps: 7
second pass: [20, 40]
steps after re-enumeration: 14
ordered: [40, 20]
deferred over a mutable source: [2, 3, 4]
generator first: [1, 2, 3, 4, 5]
generator second: []""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A page shows stale numbers while a test shows fresh ones. The view holds an "
            "IEnumerable from _context.Jobs.Where(j => j.Active) and enumerates it twice: once to "
            "render rows, once to count. Between the two enumerations an approval changed the "
            "data, so the count and the rows disagree - and the query hit the database twice. "
            "Diagnose by logging when the query executes (EF Core logs commands) and by checking "
            "whether the variable is IQueryable/IEnumerable (deferred) or a List (materialised). "
            "Fix: materialise once with ToList() and use that list for both render and count, or "
            "keep the query but accept two executions inside one transaction. Never 'fix' it with "
            "a side effect inside Select: that runs once per enumeration."
        ),
        "followups": [
            {
                "q": "Why does OrderBy behave differently from Where?",
                "a": "Where streams: it pulls one item, tests it, yields it. OrderBy cannot know the smallest item until it has seen them all, so the first MoveNext consumes the whole source and sorts. That is why ordering a large or infinite sequence is dangerous, and why filtering before ordering matters.",
            },
            {
                "q": "What is the difference between IEnumerable and IQueryable?",
                "a": "IEnumerable<T> takes a delegate and runs in memory. IQueryable<T> takes an expression tree that a provider (EF Core) translates to SQL, so the work happens in the database. The same query syntax means very different things - and mixing them (calling a C# method EF cannot translate) silently pulls everything into memory.",
            },
            {
                "q": "When is double enumeration a real bug?",
                "a": "When the source is expensive (a database), non-deterministic (changes between passes), or has side effects (logging, network). For a plain list it is only wasted CPU. The rule: know whether your variable is a query or a materialised result.",
            },
            {
                "q": "Why avoid side effects inside Where/Select?",
                "a": "They run once per item per enumeration, so a second enumeration doubles the effect, and short-circuiting operators (First, Any) may run them fewer times than expected. Do the effect after materialisation, or outside the query.",
            },
            {
                "q": "How do you keep a query cheap over a large source?",
                "a": "Filter as early as possible, project to only the needed columns (Select), avoid buffering operators until necessary, and let the database do the work via IQueryable. Materialise only the page you display.",
            },
        ],
        "spoken_answer": (
            "LINQ is deferred: Where, Select and OrderBy build a query object that pulls from the "
            "source only when enumerated, so you can compose filters cheaply and stream results. "
            "The catch is that each enumeration re-runs the whole pipeline - over a database that "
            "means a second query, and over a changing list it can give a different answer. "
            "OrderBy is the common exception that buffers everything before yielding. "
            "IEnumerable runs in memory; IQueryable sends an expression tree to the provider, so "
            "the same syntax can run in SQL or in the client. My rule is to materialise once with "
            "ToList when I need the result twice, and never put side effects inside a query. "
            "Python generators are one-shot, unlike a LINQ query object, which is exactly the "
            "distinction the lesson demonstrates."
        ),
        "project_drill": [
            {
                "q": "app/discovery/jsonld.py's _iter_nodes is a generator using yield from. Why is it lazy, and where could that bite?",
                "a": "It walks an arbitrarily nested JSON-LD structure, yielding nodes as it finds them, so callers can stop early and memory stays flat. The catch: a generator is one-shot, so a caller that iterates it twice gets nothing the second time; materialise if reuse is needed. See app/discovery/jsonld.py.",
            },
            {
                "q": "app/db/base.py's get_session is a generator dependency. How does FastAPI's handling compare with deferred execution?",
                "a": "FastAPI calls the dependency per request, runs to the yield for setup, injects the session, and resumes after the yield for teardown - one enumeration per request, with work deferred until the request needs it. It is deliberately not re-enumerable. See app/db/base.py.",
            },
            {
                "q": "app/coach/gaps.py builds a select(...) statement and only executes it with session.execute(...).all(). Which LINQ idea is that?",
                "a": "Deferred execution: the statement is a query object; building it runs nothing, and executing it sends one SQL query. Adding .where(...) refines the description. See app/coach/gaps.py.",
            },
            {
                "q": "app/api/routes.py's api_jobs composes select(...).where(...).order_by(...).limit(...) and then calls .all(). Why does the order of composition matter?",
                "a": "Each call returns a new statement, so filtering and ordering are pushed into SQL instead of being applied to already-fetched rows. .all() is the materialisation - calling it earlier would force client-side filtering. See app/api/routes.py.",
            },
            {
                "q": "app/coach/content/deep_topics.py iterates a sorted glob and imports each module. What is eager there and what is lazy?",
                "a": "The import is eager - modules execute at import time, like ToList over a query. The glob is a generator of paths consumed once. Deferred vs eager is a per-step decision, not a property of the whole pipeline. See app/coach/content/deep_topics.py.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then wrap query in list(...) right after building it and "
            "re-run: the trace changes and the 'deferred over a mutable source' line no longer "
            "sees the appended 4. Explain both."
        ),
        "common_errors": [
            "Assuming LINQ executes when the query is built.",
            "Enumerating a deferred query twice by accident (rows + count).",
            "Returning IEnumerable backed by a disposed DbContext.",
            "Putting side effects inside Where/Select.",
        ],
        "modifications": [
            "Add a take(n) operator and check that it stops pulling from the source early.",
            "Add a group_by operator and observe that it buffers like OrderBy.",
            "Replace the numbers list with a generator and predict which lines change.",
        ],
        "challenge": (
            "Implement page(query, size, number) and show why it must not re-enumerate the source "
            "for the page and the total unless consistency is guaranteed."
        ),
        "interview": [
            {"q": "What does deferred execution mean in LINQ?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would double enumeration be a bug?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do IEnumerable and IQueryable differ?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    "sys-async": {
        "depth": "full",
        "intro": (
            "In one sentence: await does not start a thread - it suspends the method and returns "
            "the thread to the caller until the operation completes, which is why async scales "
            "I/O but does not make CPU work faster. This lesson builds a tiny cooperative "
            "scheduler in Python to show the suspension, then reproduces the .Result mistake and "
            "a cancellation token."
        ),
        "what": (
            "An async method in C# is compiled into a state machine that returns Task (or "
            "Task<T>). At an await on an incomplete operation, it registers a continuation and "
            "returns control to its caller. When the operation completes, the continuation "
            "resumes the method - often on a thread-pool thread, or on the captured "
            "SynchronizationContext. The thread is freed while waiting; it is not blocked."
        ),
        "why": (
            "A blocked thread costs memory and limits throughput: a server with 200 threads can "
            "serve at most 200 blocked requests. Async frees the thread during I/O, so one thread "
            "makes progress on many requests. The trade-off is complexity: every caller must be "
            "async, exceptions hide in unawaited tasks, and blocking on a task reintroduces the "
            "deadlock."
        ),
        "where": [
            "An HTTP client call in a web request",
            "A UI event handler that must not freeze the window",
            "Database I/O in a service",
            "Fan-out of many independent calls with Task.WhenAll",
        ],
        "how": [
            "`async Task<T>` compiles to a state machine with a Task<T> result.",
            "At `await`, if the operation is done, the method continues synchronously.",
            "If not, the state machine schedules a continuation and returns to the caller.",
            "The thread is released to do other work - that is the concurrency.",
            "`.Result`/`.Wait()` block the thread until the task completes.",
            "On a captured context (UI, older ASP.NET), the continuation is posted back to that context - which is blocked: deadlock.",
            "A CancellationToken is passed down and checked cooperatively at await points.",
        ],
        "tradeoffs": [
            "async overhead: state machines and allocations cost a little; for always-complete work, sync APIs are faster.",
            "async vs threads: async scales I/O with few threads; CPU-bound work needs real threads or processes.",
            "async void: fire and forget, exceptions crash the process - only for event handlers.",
            "ConfigureAwait(false): avoids context capture in libraries, but the continuation may run on any thread, so do not touch UI or HttpContext after it.",
            "Cancellation: cooperative, so every layer must accept and check the token, or it does nothing.",
            "Concurrency vs parallelism: Task.WhenAll overlaps I/O; it does not by itself run CPU work in parallel.",
        ],
        "architecture": [
            "caller -> async method -> state machine -> returns Task",
            "await -> incomplete operation -> continuation registered -> thread returns",
            "completion -> continuation scheduled (context or thread pool) -> method resumes",
            "Task.WhenAll: wait on many tasks, one continuation when all complete",
            "CancellationToken: caller -> propagated through calls -> checked at await points",
        ],
        "worked_example": (
            "Two workers A and B, each with two steps, run on one thread. A1 prints before its "
            "await and yields; B1 prints before its await and yields; A1 resumes after its await; "
            "and so on. The interleaving is the point: no second thread exists. Then .Result on an "
            "incomplete task raises the deadlock warning, because the loop that would complete "
            "the task is blocked by the very call waiting for it. Finally, a cancellation token "
            "stops the loop before job-3."
        ),
        "skeleton": """from collections import deque

ready = deque()


def worker(name, steps):
    for step in range(1, steps + 1):
        print(f"{name}{step}: before await")
        # TODO: the await point
        print(f"{name}{step}: after await")


def run_loop():
    # TODO: round-robin the ready queue until it is empty
    ...


def result(task):
    # TODO: .Result - succeed only if the task is already complete
    ...


class Cancelled(Exception):
    pass


def cancellable(token, jobs):
    # TODO: check the token between jobs
    ...
""",
        "implementation": """from collections import deque

ready = deque()


def run_loop(limit=20):
    for _ in range(limit):
        if not ready:
            return
        name, task = ready.popleft()
        try:
            next(task)
            ready.append((name, task))
        except StopIteration:
            print(f"{name}: completed")


def worker(name, steps):
    for step in range(1, steps + 1):
        print(f"{name}{step}: before await")
        yield
        print(f"{name}{step}: after await")


for name in ("A", "B"):
    ready.append((name, worker(name, 2)))
run_loop()

print("--- blocking ---")

task = {"done": False, "value": None}


def result(task):
    # Task.Result: block until done - on this thread.
    if not task["done"]:
        raise RuntimeError("deadlock: .Result waits while blocking the only thread")
    return task["value"]


def fetch():
    yield
    task["done"], task["value"] = True, 42
    print("fetch: completed")


fetcher = fetch()
next(fetcher)
try:
    print("Result:", result(task))
except RuntimeError as exc:
    print("Result error:", exc)
try:
    next(fetcher)
except StopIteration:
    pass
print("After await:", result(task))

print("--- cancellation ---")


class Cancelled(Exception):
    pass


def cancellable(token, jobs):
    for job in jobs:
        if token["cancelled"]:
            raise Cancelled(f"stopped before {job}")
        print("processed", job)
        yield


token = {"cancelled": False}
work = cancellable(token, ["job-1", "job-2", "job-3"])
next(work)
next(work)
token["cancelled"] = True
try:
    next(work)
except Cancelled as exc:
    print("cancelled:", exc)""",
        "line_notes": [
            "`yield` is the await point: the worker suspends and the loop picks the next task.",
            "The interleaving proves there is one thread - concurrency without parallelism.",
            "A task that never yields would starve the queue: async does not preempt.",
            "result raises instead of blocking forever: that is the .Result deadlock in miniature.",
            "After the second next, fetch has completed, so the same result call succeeds.",
            "The token is checked between jobs: cancellation is cooperative, not an abort.",
        ],
        "expected_output": """A1: before await
B1: before await
A1: after await
A2: before await
B1: after await
B2: before await
A2: after await
A: completed
B2: after await
B: completed
--- blocking ---
Result error: deadlock: .Result waits while blocking the only thread
fetch: completed
After await: 42
--- cancellation ---
processed job-1
processed job-2
cancelled: stopped before job-3""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A web endpoint hangs under load but is fine in tests. The handler calls "
            "client.GetAsync(...).Result. On a context that marshals continuations back to a "
            "limited thread pool, the thread is blocked waiting for a continuation that needs a "
            "thread - a deadlock that appears only when all threads are blocked. Diagnose by "
            "searching for .Result, .Wait() and GetAwaiter().GetResult() in an async call path, "
            "and read the thread dump: many threads parked in a wait. Fix by making the whole "
            "chain async (await all the way), never mixing. For CPU-bound work, use Task.Run "
            "deliberately. Also check async void: an exception there cannot be caught by the "
            "caller and crashes the process."
        ),
        "followups": [
            {
                "q": "Does async make code faster?",
                "a": "No, it makes it scale better. For I/O it frees the thread while waiting, so more work fits on fewer threads. For CPU-bound work it adds state-machine overhead and no parallelism - use Task.Run, parallel loops or processes when you actually need more cores.",
            },
            {
                "q": "Why is async void dangerous?",
                "a": "The caller cannot await it, so it cannot observe completion or exceptions; an exception in async void is raised on the SynchronizationContext and usually crashes the process. Return Task and await it. The one exception is event handlers, whose signature demands void - catch everything inside.",
            },
            {
                "q": "What does ConfigureAwait(false) do?",
                "a": "It tells the await not to capture and post back to the current SynchronizationContext. In library code it avoids deadlocks and overhead; in UI code where you need the context after the await, keep the default. It does not change which thread the I/O runs on.",
            },
            {
                "q": "How do you run several async calls concurrently?",
                "a": "Start the tasks first (call the async methods without awaiting), then await Task.WhenAll(tasks). Awaiting each in turn serialises them. Use a semaphore if you must limit concurrency, and handle partial failure - WhenAll throws the first exception but all tasks ran.",
            },
            {
                "q": "What is a CancellationToken for and where does it fail?",
                "a": "It lets a caller cancel cooperatively: the token is passed down and checked at await points, so the operation stops early instead of completing useless work. It fails when a layer ignores the token or an operation is not cancellable - the token is a request, not an abort.",
            },
        ],
        "spoken_answer": (
            "async/await is about not blocking a thread while an I/O operation is pending. An "
            "async method returns a Task backed by a state machine; at an await on incomplete "
            "work it registers a continuation and returns the thread to the caller, and when the "
            "operation completes the method resumes. That is why async improves throughput and "
            "scale but not the speed of CPU work - there is still one thread doing the computing. "
            "The classic mistakes are .Result, which blocks the thread and can deadlock against a "
            "captured context, async void outside event handlers, and dropping the cancellation "
            "token. In library code ConfigureAwait(false) avoids context capture. In the lesson a "
            "tiny scheduler shows the interleaving, the .Result failure and cooperative "
            "cancellation."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py's lifespan is an async generator wrapped by @asynccontextmanager. What runs before and after the yield?",
                "a": "Before: settings.ensure_dirs(), init_db() and sync_sources(...) - startup work. After: shutdown code (nothing here, but that is where cleanup would go). @asynccontextmanager adapts the async generator to the lifespan protocol. The startup work is synchronous, which is acceptable because no requests are being served yet. See app/api/main.py.",
            },
            {
                "q": "app/api/main.py's access_guard middleware is `async def` and calls `await call_next(request)`. Why must it await?",
                "a": "call_next returns the downstream response as an awaitable; awaiting it lets the event loop work on other requests while the route runs. A blocking call here would stall every request on the loop. See app/api/main.py.",
            },
            {
                "q": "app/db/base.py's get_session is a sync generator dependency, not async. How does FastAPI run it?",
                "a": "FastAPI runs sync dependencies in a thread pool, so the SQLite session does not block the event loop; an async dependency would run on the loop itself. The yield splits setup from teardown. See app/db/base.py.",
            },
            {
                "q": "app/discovery/base.py's HttpClient wraps the synchronous httpx.Client. What is the consequence if it is called from an async endpoint?",
                "a": "It blocks the event loop for the whole network call - the async equivalent of .Result. It is fine in background workers or sync routes, but an async route should use httpx.AsyncClient and await it. See app/discovery/base.py.",
            },
            {
                "q": "app/api/routes.py's harness_submit is declared `async def` but performs synchronous SQLAlchemy work. What does that mean?",
                "a": "Async endpoints run on the event loop, so the sync session.get and rendering occupy it for the duration - unlike sync endpoints, which FastAPI offloads to a thread pool. It is fast enough here, but a slow query would block every request. The honest fixes: make the endpoint sync, or use async database access. See app/api/routes.py.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a third worker C and predict the interleaving "
            "before running. Finally, remove the yield from worker and explain why B never runs "
            "until A finishes."
        ),
        "common_errors": [
            "Believing async makes CPU work faster.",
            "Blocking on a Task with .Result in an async path.",
            "Using async void outside event handlers.",
            "Forgetting to pass the CancellationToken down.",
        ],
        "modifications": [
            "Add a task that awaits another task's completion before continuing (a continuation).",
            "Give the scheduler two queues with priorities and compare with TaskScheduler.",
            "Make cancellation raise at the await point instead of between jobs and compare with ThrowIfCancellationRequested.",
        ],
        "challenge": (
            "Implement Task.WhenAll in the mini scheduler - start all tasks, resume when each "
            "completes, and fail only after every task has finished - then explain how it differs "
            "from awaiting them one by one."
        ),
        "interview": [
            {"q": "Does async make your code faster? Explain.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can .Result deadlock, and how do you fix it?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you propagate cancellation in an async pipeline?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    "ops-mongodb": {
        "depth": "full",
        "intro": (
            "In one sentence: MongoDB stores one aggregate per document, and you design that "
            "document around how you read it - embed what is read together, reference what is "
            "shared, and index the filter plus the sort. This lesson builds a small document "
            "store in Python to show dotted filters, an aggregation pipeline, a compound index "
            "and the update cost of embedding."
        ),
        "what": (
            "MongoDB is a document database: collections hold BSON documents - JSON-like nested "
            "maps, arrays and scalars - instead of rows. It has no required schema; queries match "
            "fields by dotted path, aggregation pipelines transform documents in stages, and "
            "indexes (including compound and multikey) decide performance."
        ),
        "why": (
            "When one aggregate (an order with its line items, a user profile with its "
            "preferences) is read and written together, one document is one read and one atomic "
            "write - no joins. Flexible fields let heterogeneous records coexist. The cost moves "
            "to the application: the schema is enforced in code, duplicated data must be kept "
            "consistent, and a document that grows unbounded eventually hits the 16 MB limit and "
            "bad update patterns."
        ),
        "where": [
            "Event stores and logs",
            "Flexible product catalogues",
            "Content and user profiles read as one aggregate",
            "Telemetry with per-source heterogeneous fields",
        ],
        "how": [
            "Model around access patterns: list the queries first, then shape the document.",
            "Embed when the child is owned by the parent and read together; reference when it is shared, large or updated independently.",
            "Query with dotted paths: { 'customer.name': 'Ada' } matches nested fields.",
            "Aggregate with stages: $match, $group, $sort, $project, $lookup.",
            "Index the fields you filter on, in the order you filter and sort - a compound index serves a prefix.",
            "Check with explain(): COLLSCAN means no usable index; IXSCAN means the index was used.",
            "Transactions exist for multi-document work, but the document model is designed so most writes are single-document and atomic.",
        ],
        "tradeoffs": [
            "Embedding: one read, atomic update, locality - but duplication and a growing document.",
            "Referencing: no duplication and independent updates - but a join ($lookup) or a second read.",
            "Flexible schema: fast to evolve - but every consumer must validate; the schema moved into the app.",
            "Indexes: fast reads - but each one costs writes and memory and must match the query shape.",
            "Denormalised copies: fast reads - but you must update every copy when the truth changes.",
            "Aggregation: expressive server-side transforms - but pipelines are harder to debug and slow without $match early.",
        ],
        "architecture": [
            "collection: documents, no fixed columns",
            "document: nested objects and arrays, one aggregate",
            "query: dotted-path filters, comparison and array operators",
            "aggregation pipeline: array of stages, each stage feeds the next",
            "index: B-tree over field paths; compound indexes are ordered left to right",
            "explain(): plan with COLLSCAN/IXSCAN, docs examined and keys examined",
        ],
        "worked_example": (
            "Four orders embed a customer snapshot {id, name} and an items array. Filtering "
            "{'customer.name': 'Ada'} returns two documents from one dotted predicate. Renaming "
            "Ada updates one customer document if orders reference her, but two embedded copies "
            "if they snapshot her - the duplication is real and measurable. The pipeline $match "
            "status=paid, $group by customer.name, $sort by revenue turns four documents into two "
            "groups, Ada first with 800. The compound index (status, -total) serves 'paid orders, "
            "highest total first' by reading a prefix in sorted order, with no in-memory sort."
        ),
        "skeleton": """orders = [
    {"_id": 1, "status": "paid", "total": 300, "customer": {"id": 10, "name": "Ada"}},
    # TODO: more documents, some with different fields
]

def dig(doc, path):
    # TODO: resolve "customer.name"
    ...

def find(docs, criteria):
    # TODO: equality on dotted paths
    ...

def aggregate(docs, pipeline):
    # TODO: $match, $group, $sort
    ...

print([doc["_id"] for doc in find(orders, {"customer.name": "Ada"})])
""",
        "implementation": """orders = [
    {"_id": 1, "status": "paid", "total": 300, "customer": {"id": 10, "name": "Ada"},
     "items": [{"sku": "a", "qty": 2}, {"sku": "b", "qty": 1}]},
    {"_id": 2, "status": "open", "total": 100, "customer": {"id": 11, "name": "Bob"},
     "items": [{"sku": "a", "qty": 1}]},
    {"_id": 3, "status": "paid", "total": 500, "customer": {"id": 10, "name": "Ada"},
     "items": [{"sku": "c", "qty": 5}]},
    {"_id": 4, "status": "paid", "total": 200, "customer": {"id": 11, "name": "Bob"},
     "items": [{"sku": "a", "qty": 3}]},
]

customers = {10: {"id": 10, "name": "Ada"}, 11: {"id": 11, "name": "Bob"}}


def dig(doc, path):
    for part in path.split("."):
        doc = doc[part]
    return doc


def find(docs, criteria, examined=None):
    hits = []
    for doc in docs:
        if examined is not None:
            examined[0] += 1
        try:
            if all(dig(doc, key) == value for key, value in criteria.items()):
                hits.append(doc)
        except (KeyError, TypeError):
            continue
    return hits


def aggregate(docs, pipeline):
    rows = docs
    for stage in pipeline:
        (op, arg), = stage.items()
        if op == "$match":
            rows = find(rows, arg)
        elif op == "$group":
            groups = {}
            for doc in rows:
                key = dig(doc, arg["_id"])
                bucket = groups.setdefault(key, {"_id": key, "orders": 0, "revenue": 0})
                bucket["orders"] += 1
                bucket["revenue"] += doc[arg["sum"]]
            rows = list(groups.values())
        elif op == "$sort":
            (field, direction), = arg.items()
            rows = sorted(rows, key=lambda doc: doc[field], reverse=direction < 0)
    return rows


print("dotted filter:", [doc["_id"] for doc in find(orders, {"customer.name": "Ada"})])
print("items array:", [item["sku"] for doc in orders for item in doc["items"]])

pipeline = [
    {"$match": {"status": "paid"}},
    {"$group": {"_id": "customer.name", "sum": "total"}},
    {"$sort": {"revenue": -1}},
]
print("pipeline:", aggregate(orders, pipeline))


def rename_embedded(docs, cid, name):
    changed = 0
    for doc in docs:
        if doc["customer"]["id"] == cid:
            doc["customer"]["name"] = name
            changed += 1
    return changed


def rename_referenced(table, cid, name):
    table[cid]["name"] = name
    return 1


print("embedded updates:", rename_embedded(orders, 10, "Ada L."))
print("referenced updates:", rename_referenced(customers, 10, "Ada L."))

compound = sorted(orders, key=lambda doc: (doc["status"], -doc["total"]))


def find_sorted(status):
    # index prefix: only matching documents, already in total-desc order
    return [(doc["_id"], doc["total"]) for doc in compound if doc["status"] == status]


print("index prefix + order:", find_sorted("paid"))


def validate(doc):
    required = {"_id": int, "status": str, "total": int}
    missing = sorted(key for key in required if key not in doc)
    wrong = sorted(key for key, kind in required.items() if key in doc and not isinstance(doc[key], kind))
    return {"missing": missing, "wrong": wrong}


print("schema check:", validate({"_id": 4, "status": "paid"}))
print("schema check bad:", validate({"_id": "four", "status": 1, "total": 10}))""",
        "line_notes": [
            "dig resolves a dotted path: the filter language is the document shape.",
            "find scans every document and counts them: that is a COLLSCAN.",
            "The pipeline is a list of stages; each stage maps documents to documents.",
            "$match first keeps $group cheap - stage order matters.",
            "Renaming embedded data touches every copy; referenced data touches one.",
            "The compound 'index' keeps status then total order, so a prefix query needs no sort.",
            "validate is the schema the database does not enforce - it lives in the application.",
        ],
        "expected_output": """dotted filter: [1, 3]
items array: ['a', 'b', 'a', 'c', 'a']
pipeline: [{'_id': 'Ada', 'orders': 2, 'revenue': 800}, {'_id': 'Bob', 'orders': 1, 'revenue': 200}]
embedded updates: 2
referenced updates: 1
index prefix + order: [(3, 500), (1, 300), (4, 200)]
schema check: {'missing': ['total'], 'wrong': []}
schema check bad: {'missing': [], 'wrong': ['_id', 'status']}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A product page got slower as the catalogue grew. explain() shows COLLSCAN and "
            "thousands of docsExamined for one result. First check the query shape: is there an "
            "index whose prefix matches the filter fields in the same order? A single-field index "
            "cannot serve {category: 'x'} sorted by price - add {category: 1, price: -1}. Then "
            "check whether the predicate is index-friendly: a regex without an anchored prefix, "
            "or $where, cannot seek. Also look for an $or that could become $in, and for $lookup "
            "stages that run before $match. Fix the cheapest cause, re-run explain(), and compare "
            "keysExamined and docsExamined - the target is docsExamined close to the number of "
            "results. Never add an index 'to see' without the explain output before and after."
        ),
        "followups": [
            {
                "q": "When do you embed and when do you reference?",
                "a": "Embed when the child belongs to exactly one parent, is read with it, and is bounded in size - one read and one atomic write. Reference when the data is shared between parents, updated independently, large or unbounded, or needs its own transactional consistency. The decision follows the access pattern, not a rule of thumb.",
            },
            {
                "q": "Is MongoDB schemaless?",
                "a": "No - it is schema-flexible. The database does not enforce a shape (though $jsonSchema validation can), so the schema lives in the application code: every reader must handle missing and extra fields. That is why teams adopt an explicit schema and validators anyway.",
            },
            {
                "q": "How do you choose a compound index?",
                "a": "Equality fields first, then the sort field, matching the query's filter and order. One index {a: 1, b: -1} serves {a: x} sorted by b, and {a: x, b: y}, but not {b: y} alone - leftmost prefix. Measure with explain(): keysExamined close to nReturned means the index is selective.",
            },
            {
                "q": "Are MongoDB transactions the same as SQL transactions?",
                "a": "They exist for multi-document work since 4.0 (replica sets) and 4.2 (sharded), with snapshot isolation and session-scoped retries. But they cost more and are not the design centre: a well-modelled document makes most writes single-document and atomic without one. Use them for cross-document invariants, not as a substitute for modelling.",
            },
            {
                "q": "Why is MongoDB not always faster than SQL?",
                "a": "Speed depends on the query and the indexes, not the database label. A document read by _id is fast; a full collection scan or an unindexed $lookup is not. SQL engines have decades of optimizer work and joins where MongoDB needs $lookup or denormalisation. Measure the actual query in both.",
            },
        ],
        "spoken_answer": (
            "MongoDB is a document database: one aggregate is one document, and I design that "
            "document from the queries. If a child is owned and always read with its parent I "
            "embed it - one read, one atomic write - and if it is shared or updated independently "
            "I reference it. The schema is flexible but not absent: validation moves into the "
            "application, and I still define the shape. Performance comes from indexes that match "
            "the filter and the sort order, checked with explain(); aggregation pipelines are "
            "stages that transform documents. Transactions exist for multi-document work but a "
            "good model makes most writes single-document. The trade-off is always duplication "
            "versus joins, and I would measure rather than assume MongoDB is faster than SQL."
        ),
        "project_drill": [
            {
                "q": "app/coach/models.py stores lists and dicts (meta, key_points, followups) in JSON columns. What is document-like about that?",
                "a": "Each row embeds a whole nested document in one column instead of normalising every list into child tables - the same embed-for-locality choice as MongoDB. The difference: SQLite does not index inside the JSON, so you query the surrounding columns and read the document whole. See app/coach/models.py.",
            },
            {
                "q": "app/db/models.py has requirements: JSON on discovered_jobs. Why embed requirements instead of a requirements table?",
                "a": "Requirements are owned by the job, read together with it and never queried independently across jobs - the classic embed case. A separate table would add joins and rows for data always fetched as one aggregate. See app/db/models.py and app/domain/requirements.py.",
            },
            {
                "q": "app/domain/requirements.py defines Requirements as many fields each holding a Field(value, status, evidence). How is that a document shape?",
                "a": "It is one nested object per job: each field carries a value plus provenance metadata. That maps directly onto a BSON subdocument; the as_dict() methods are the serialisation boundary. See app/domain/requirements.py.",
            },
            {
                "q": "app/discovery/base.py's RawJob keeps a raw: dict field of the original payload. Why keep it?",
                "a": "It is the source document as received, before normalisation - useful for debugging and for re-deriving fields without re-fetching. Documents are self-describing, so the raw payload can stay nested while typed fields are extracted from it. See app/discovery/base.py.",
            },
            {
                "q": "app/coach/gaps.py reads only three columns from discovered_jobs. How does that relate to Mongo's covered queries?",
                "a": "It touches only the fields it needs, so it reads far less than whole rows - the same principle as a covered query, where everything the query needs is available without fetching the rest. Loading whole documents wastes I/O. See app/coach/gaps.py.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a fourth order with a missing customer field and "
            "see how find handles it: the dotted lookup raises KeyError inside the predicate, "
            "which the code skips. Decide whether skipping or failing is the right behaviour for "
            "a query."
        ),
        "common_errors": [
            "Treating 'schemaless' as 'no schema needed'.",
            "Embedding an unbounded array into one document.",
            "Forgetting that a compound index is prefix-only.",
            "Assuming MongoDB is always faster than SQL.",
        ],
        "modifications": [
            "Add a $project stage and see how it slims the pipeline output.",
            "Add a $lookup-style join to customers and compare with embedding.",
            "Add a status+total compound index and count examined documents with and without it.",
        ],
        "challenge": (
            "Model a blog with posts, comments and authors: decide what to embed and what to "
            "reference for three stated queries, then justify each choice with read/write counts "
            "and a size estimate."
        ),
        "interview": [
            {"q": "Embedding vs referencing in MongoDB?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How would you design a schema around access patterns?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When is MongoDB the wrong choice?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    "apt-data-interpretation": {
        "depth": "full",
        "intro": (
            "In one sentence: a data-interpretation question is a small computation over a table "
            "- and most marks are lost by reading the wrong column, unit or base, not by "
            "arithmetic. This lesson turns a three-year sales table into a routine: read the "
            "labels, compute shares and changes with the right base, and approximate to "
            "eliminate options."
        ),
        "what": (
            "Data interpretation (DI) gives a table, chart or caselet and asks for percentages, "
            "ratios, differences, averages or a percent change. The arithmetic is simple; the "
            "skill is locating the right numbers, checking units (lakh/crore, thousands), and "
            "choosing the base the question names."
        ),
        "why": (
            "DI sets appear in almost every placement test and in real dashboards. They test "
            "whether you can extract the right number under time pressure and whether you "
            "sanity-check a result. Approximation is often enough because the options are far "
            "apart - exact computation wastes minutes."
        ),
        "where": [
            "Business dashboards",
            "Placement test DI sets",
            "News tables and survey reports",
            "Comparing quarters, branches or years",
        ],
        "how": [
            "Read the title, units, column headers and year labels before any number.",
            "Identify what the question asks: share (part/total), change ((new-old)/old), ratio, difference or average.",
            "Write the formula with the base explicit - the same numbers give different answers against last year or the first year.",
            "Substitute only the needed cells, keeping units consistent.",
            "Approximate to 2 significant digits and eliminate options; compute exactly only if two options are close.",
            "Sanity-check: a share of a true whole cannot exceed 100%, and a percent change's direction must match the numbers.",
        ],
        "tradeoffs": [
            "Exact vs approximate: exact is safe but slow; approximation is fast but needs the options to be far apart.",
            "Reading everything vs only the needed row/column: selective reading is faster but risks missing a unit note.",
            "Percent of total vs percent change: share normalises across categories; change measures growth over time.",
            "Ratio vs percentage: a ratio compares two parts; a percentage needs the right whole.",
            "Mental arithmetic vs writing one line: writing the formula prevents base errors; mental math is faster for clean numbers.",
        ],
        "architecture": [
            "stimulus: table/chart with titles, units, years",
            "question: what is asked (share, change, ratio, average)",
            "base: the denominator the question implies",
            "extraction: the exact cells",
            "computation: approximate, then refine",
            "answer selection: eliminate by magnitude, check units",
        ],
        "worked_example": (
            "Sales are 200, 250 and 300 across three years. The change from 2025 to 2026 is "
            "(300-250)/250 = 20%; from 2024 to 2026 it is (300-200)/200 = 50%. Same end numbers, "
            "different base, different answer - so read the base from the question. The 2026 "
            "profit share of revenue is (300-210)/300 = 30%, but the same profit over cost is "
            "90/210 = 42.9%: a share is meaningless without its whole. The average sales is "
            "(200+250+300)/3 = 250. The ratio 2024:2026 simplifies from 200:300 to 2:3."
        ),
        "skeleton": """from math import gcd

years = ["2024", "2025", "2026"]
sales = [200, 250, 300]
cost = [150, 190, 210]


def share(part, whole):
    # TODO: part as a percentage of whole
    ...


def pct_change(old, new):
    # TODO: percent change from old to new
    ...


def average(values):
    # TODO: mean
    ...


print(f"change 2025 -> 2026: {pct_change(sales[1], sales[2]):.1f}%")
print(f"profit share of revenue: {share(sales[2] - cost[2], sales[2]):.1f}%")
""",
        "implementation": """from math import gcd

years = ["2024", "2025", "2026"]
sales = [200, 250, 300]
cost = [150, 190, 210]


def share(part, whole):
    return part / whole * 100


def pct_change(old, new):
    return (new - old) / old * 100


def average(values):
    return sum(values) / len(values)


def closest(options, estimate):
    return min(options, key=lambda name: abs(options[name] - estimate))


print("sales:", dict(zip(years, sales)))
print(f"average sales: {average(sales):.1f}")
print(f"2026 share of total sales: {share(sales[2], sum(sales)):.1f}%")
print(f"2026 profit share of revenue: {share(sales[2] - cost[2], sales[2]):.1f}%")
print(f"2026 profit share of cost: {share(sales[2] - cost[2], cost[2]):.1f}%")
print(f"change 2025 -> 2026: {pct_change(sales[1], sales[2]):.1f}%")
print(f"change 2024 -> 2026: {pct_change(sales[0], sales[2]):.1f}%")
g = gcd(sales[0], sales[2])
print(f"ratio 2024:2026 = {sales[0] // g}:{sales[2] // g}")

options = {"A": 18.0, "B": 20.0, "C": 22.0, "D": 25.0}
estimate = pct_change(sales[1], sales[2])
print(f"estimate {estimate:.1f}% -> option {closest(options, estimate)}")

tricky = 47 / 312 * 100
print(f"47/312 = {tricky:.1f}% -> option {closest({'A': 12, 'B': 15, 'C': 18, 'D': 21}, tricky)}")""",
        "line_notes": [
            "share() takes the whole explicitly - the base is an argument, not a guess.",
            "The same profit gives 30% of revenue and 42.9% of cost: the base changes the answer.",
            "pct_change() always takes old first; swapping arguments gives a different percentage.",
            "gcd() reduces the ratio instead of leaving 200:300.",
            "closest() models option elimination: approximation is enough when options are far apart.",
        ],
        "expected_output": """sales: {'2024': 200, '2025': 250, '2026': 300}
average sales: 250.0
2026 share of total sales: 40.0%
2026 profit share of revenue: 30.0%
2026 profit share of cost: 42.9%
change 2025 -> 2026: 20.0%
change 2024 -> 2026: 50.0%
ratio 2024:2026 = 2:3
estimate 20.0% -> option B
47/312 = 15.1% -> option B""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate answers a DI question with 50% where the key says 20%. The numbers are "
            "right but the base is wrong: the question asked for the change from 2025, and they "
            "divided by 2024. Diagnose by writing the formula with the base named before "
            "substituting: (new - old) / old, and pointing at which year is 'old'. The second "
            "common failure is units - a table in lakhs read as units is off by 10^5 - and the "
            "third is reading a column header one to the left. The routine that prevents all "
            "three: underline the base and the unit in the question, extract only the two cells, "
            "estimate the answer's magnitude first, then compute."
        ),
        "followups": [
            {
                "q": "A share is 120% - is that possible?",
                "a": "Yes, if the 'part' is not a subset of the total: profit as a percentage of cost can exceed 100%, or a category can grow beyond last year's total. It is impossible only when the part is genuinely contained in the whole. The question's wording tells you which base is intended.",
            },
            {
                "q": "Why approximate instead of computing exactly?",
                "a": "Options in DI are usually far apart and the test is timed. Rounding to two significant digits keeps you within a few percent, which is enough to pick the only plausible option, and it is much faster. Compute exactly only when two options are within your error, or when the question asks for an exact value.",
            },
            {
                "q": "How do you handle a chart with no numbers?",
                "a": "Read the axis labels, the scale and the legend first, then estimate values from the gridlines. If a question needs precision the values are usually printed or the options are far apart. Never assume the visual area is exact - that is the misconception the topic warns about.",
            },
            {
                "q": "What is the most common DI mistake?",
                "a": "Using the wrong base: dividing by the earlier year when the question says 'from 2025', or computing a profit share against cost instead of revenue. The second most common is a unit mismatch (lakh vs crore, thousands). Both are prevented by writing the formula with named cells before substituting.",
            },
            {
                "q": "A value goes up then down by the same percent - what happens?",
                "a": "You do not return to the original: (1+p)(1-p) = 1 - p², a net loss of p² percent. 20% up then 20% down is 4% below the start, because the second percentage is taken from the larger base. It is the classic DI trap and a good check on your formula.",
            },
        ],
        "spoken_answer": (
            "My DI routine is: read the title, units and headers first; state what the question "
            "wants and, above all, its base; then extract only the cells I need and compute with "
            "the formula written out. Most questions are shares, percent changes, ratios or "
            "averages, and the same two numbers can give 20% or 50% depending on the base, or 30% "
            "or 42.9% depending on whether the whole is revenue or cost. I approximate to two "
            "significant digits to pick an option, and I sanity-check the magnitude and the "
            "direction. The common failures - wrong base, wrong unit, wrong column - are all "
            "prevented by that routine, which is why I practise it rather than arithmetic speed."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/aptitude.py stores DI questions as Q(id, topic, prompt, options, correct_index, explanation). Why store the option index rather than the answer text?",
                "a": "The index is stable and compact, and the options list is the single source of truth - the explanation can quote the value without duplicating it in a second field that could drift. The renderer maps index to text. See app/coach/content/aptitude.py.",
            },
            {
                "q": "apt-di-3 asks for the smallest branch given shares 20/30/25/25 of ₹4 lakh. What is the fast route?",
                "a": "Find the smallest share (20%) first, then compute 20% of 4 lakh = 80,000. You compute one branch, not four - reading the structure before doing arithmetic. The distractors are the other branches' values. See app/coach/content/aptitude.py.",
            },
            {
                "q": "apt-di-5 asks for the trade deficit as a percentage of exports (300/500). Why is 160% a distractor?",
                "a": "160% is imports as a percentage of exports (800/500) - the wrong numerator. The question names the deficit as the part and exports as the base. Extracting the exact part/base pair is the whole skill. See app/coach/content/aptitude.py.",
            },
            {
                "q": "apt-pct-2 asks about 20% up then 20% down. Why does the shortcut 4% lower work?",
                "a": "1.20 × 0.80 = 0.96, so the net is -4%, and generally a% up then a% down is a net loss of a²/100%. The second change applies to a larger base. It is the same base lesson as the DI table. See app/coach/content/aptitude.py.",
            },
            {
                "q": "app/coach/routes.py serves the aptitude lab from QuestionBankItem rows. Why keep questions as data instead of code that computes the answer?",
                "a": "The correct index and explanation are authored per question and checked by tests; code that computes them would hide the answer from the reviewer and make a wrong formula look self-consistent. Data keeps prompt, options and explanation auditable together. See app/coach/routes.py.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the 2026 cost to 240 and predict the two "
            "profit-share lines before running: 60/300 = 20% and 60/240 = 25%. Which question's "
            "wording would distinguish them?"
        ),
        "common_errors": [
            "Using the wrong base for a percent change.",
            "Mixing units (lakh vs crore, thousands vs units).",
            "Reading a column header one to the left of the intended one.",
            "Computing exactly when options are far apart (wasting time).",
        ],
        "modifications": [
            "Add a 2027 row with sales 360 and see how the shares and changes shift.",
            "Write a function that takes (kind, base, value) and refuses an impossible share.",
            "Approximate all values to two significant digits and compare the chosen options.",
        ],
        "challenge": (
            "Build a tiny DI set generator: given a table, produce four questions (share, change, "
            "ratio, average), each with four options where three are built from common mistakes "
            "(wrong base, wrong unit, swapped numerator). Then check that only the correct option "
            "is closest to the exact answer."
        ),
        "interview": [
            {"q": "Walk me through how you solve a DI set under time pressure.", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "A profit is 30% of revenue - how can it be 42.9% of cost?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you sanity-check a percentage answer?", "company": "Amazon", "evidence": "COMMON PATTERN"},
        ],
    },
}
