"""Deep-topic batch BU: java, javascript, go and systems blueprints.

Hand-written lessons for six topics in the java, javascript, go and systems
tracks that had no deep blueprint yet. Each entry follows the schema in
``deep_topics``: prose, runnable code and the exact output that code produces.
The code is standard library only and models the original-language mechanism
in Python; nothing here touches the network, the filesystem or subprocesses.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "java-strings": {
        "depth": "full",
        "intro": (
            "In one sentence: a Java String is immutable - every 'change' returns a new object - so "
            "concatenating in a loop copies the growing text again and again, and StringBuilder is the "
            "mutable buffer for that case. This topic covers the mechanism, the string pool, the cost "
            "curve, working code, a real memory bug and the follow-ups an interviewer will ask."
        ),
        "what": (
            "String is a final class wrapping a sequence of characters (bytes plus a coder since Java 9). "
            "It has no mutators: concat, substring, replace and toUpperCase all return new String objects. "
            "StringBuilder wraps a growable buffer with append/insert/delete and returns itself from "
            "append, so a loop mutates one buffer instead of allocating one object per step. StringBuffer "
            "is the same API with synchronized methods."
        ),
        "why": (
            "Immutability buys sharing: a String can be a HashMap key, passed to another thread or used as "
            "a constant without defensive copying, because nobody can change it behind your back. The price "
            "is that `s += part` is really `s = new String(s + part)`: it allocates and copies the whole "
            "prefix each iteration, which is quadratic in the total length. StringBuilder keeps one "
            "amortized-growing buffer, so the same loop is linear. Knowing which one you are paying for is "
            "the difference between a fast report generator and an OutOfMemoryError."
        ),
        "where": [
            "Building CSV, SQL or Markdown rows in a loop",
            "Using String as a HashMap key or a cache key",
            "Normalising and slicing user input",
            "Assembling log messages",
            "Any code that appends inside a loop",
        ],
        "how": [
            "`s += part` compiles to a new String: allocate len(s) + len(part), copy both, rebind s.",
            "In a loop of n appends the copied characters sum to roughly n^2/2 - quadratic, not linear.",
            "StringBuilder.append writes into a growable buffer and returns the same builder.",
            "toString() (or `\"\".join(parts)` in the Python model) copies the buffer once at the end.",
            "String literals are interned in the pool: equal literals are the same object; `new String(...)` is not.",
            "`==` compares references, `.equals()` compares contents - the classic String bug.",
            "Immutability makes String safe to share across threads; StringBuilder is not thread-safe, StringBuffer is (synchronized).",
            "javac may rewrite a single `+` expression with invokedynamic/StringConcatFactory - but not an unbounded loop accumulation.",
        ],
        "tradeoffs": [
            "String: immutable, shareable, hashable, thread-safe - but every operation allocates.",
            "StringBuilder: fast in loops but mutable and not thread-safe; sharing one across threads is a race.",
            "StringBuffer: thread-safe appends, slower because every call locks.",
            "Pre-sized StringBuilder (new StringBuilder(capacity)) avoids regrowth copies when the size is known.",
            "Small fixed concatenation is often fine as `+`; the JIT can optimise it, and the builder adds ceremony.",
            "Immutability costs copying on change but removes defensive copies and locking at boundaries.",
        ],
        "architecture": [
            "String object: value bytes (or char array) + coder + cached hash",
            "string pool: interned literals shared by the class loader",
            "StringBuilder: buffer, count, capacity; append -> ensure capacity -> copy -> count grows",
            "+ in source: javac emits invokedynamic makeConcatWithConstants (or StringBuilder on older targets)",
            "thread boundary: immutable String can be shared; StringBuilder must be confined or locked",
        ],
        "worked_example": (
            "Appending five short parts: with String, the prefixes are 0, 5, 7, 9 and 14 characters, so the "
            "loop copies 5+7+9+14+16 = 51 characters to produce a 16-character result. With StringBuilder the "
            "buffer grows geometrically and each character is copied a constant number of times: 5 characters "
            "appended, 5 copied once at the end. Double the parts and String's work roughly quadruples while "
            "the builder's doubles. The pool is a separate idea: two identical literals are one object, but "
            "`new String(\"java\")` is a second object with the same content - hence equals, not ==."
        ),
        "skeleton": """class String:
    # TODO: immutable text; every operation returns a new String
    # TODO: a pool so equal literals share one object
    # TODO: count copied characters in concat
    ...

class StringBuilder:
    # TODO: a list buffer; append mutates and returns self
    # TODO: build() joins once
    ...

# TODO: show the loop cost of + vs the builder
""",
        "implementation": """class String:
    pool = {}
    copied_chars = 0

    def __init__(self, text):
        self.text = text

    @classmethod
    def literal(cls, text):
        # the string pool interns literals: equal literals share one object
        if text not in cls.pool:
            cls.pool[text] = cls(text)
        return cls.pool[text]

    def concat(self, other):
        String.copied_chars += len(self.text) + len(other.text)
        return String(self.text + other.text)

    def upper(self):
        return String(self.text.upper())

    def __str__(self):
        return self.text


a = String.literal("java")
b = String.literal("java")
c = String("java")
print("pool shares literals:", a is b)
print("a new String is a different object:", a is not c)
print("equals compares values:", a.text == c.text)

original = String.literal("Hello")
changed = original.upper()
print("immutable:", original, "->", changed)

parts = ["item-", "42", ", ", "item-", "43"]
joined = String.literal("")
for part in parts:
    joined = joined.concat(String(part))
print("concatenated:", joined)
print("chars copied by +:", String.copied_chars)


class StringBuilder:
    def __init__(self):
        self.parts = []

    def append(self, text):
        self.parts.append(text)
        return self

    def build(self):
        return "".join(self.parts)


builder = StringBuilder()
for part in parts:
    builder.append(part)
print("builder:", builder.build())

String.copied_chars = 0
text = String.literal("")
for i in range(5):
    text = text.concat(String(str(i)))
with_plus = String.copied_chars

builder = StringBuilder()
for i in range(5):
    builder.append(str(i))
with_builder = len(builder.build())

print("5 appends with +:", with_plus, "chars copied")
print("5 appends with builder:", with_builder, "chars copied")
print("builder wins in a loop:", with_builder < with_plus)""",
        "line_notes": [
            "`pool` interns literals: the second `String.literal('java')` returns the first object, so `is` is True.",
            "`c = String('java')` bypasses the pool - same content, different identity: the `==` vs equals bug in one line.",
            "`upper` returns a new String; the original is untouched, which is why strings are safe to share.",
            "`concat` counts every character copied - the cost model that makes the loop quadratic.",
            "`append` mutates the builder and returns self, so calls can chain; `build` copies once.",
            "The same 16-character result costs 51 copied characters with `+` and 5 with the builder.",
        ],
        "expected_output": """pool shares literals: True
a new String is a different object: True
equals compares values: True
immutable: Hello -> HELLO
concatenated: item-42, item-43
chars copied by +: 51
builder: item-42, item-43
5 appends with +: 15 chars copied
5 appends with builder: 5 chars copied
builder wins in a loop: True
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A report job gets slower as the month grows and eventually throws OutOfMemoryError. First "
            "reproduce with a loop that doubles the number of rows: if the time roughly quadruples per "
            "doubling, the string concatenation is quadratic - profile allocations (JFR, async-profiler, or "
            "tracemalloc in the Python analogue) before changing anything. Search the loop for `text += row`, "
            "especially across a log line or a CSV row. Replace it with one StringBuilder (pre-sized when the "
            "final length is estimable) and a single toString; verify identical output and the new scaling. "
            "Do not 'fix' it by raising the heap: the bug is the copy rate, not the peak. If the strings are "
            "kept in a list instead, the retention is the bug - bound the list."
        ),
        "followups": [
            {
                "q": "Why is String immutable, and what does the JVM gain from it?",
                "a": "Shared literals in the pool, a cached hashCode (safe as a HashMap key), thread safety without locks, and security - a class name or SQL fragment cannot be changed after a check. The cost is allocation on every change, which is why the mutable builder exists for hot loops.",
            },
            {
                "q": "String, StringBuilder or StringBuffer - how do you choose?",
                "a": "String for constants, keys and small fixed concatenation. StringBuilder for repeated appends on one thread - the normal loop case. StringBuffer only when genuinely shared across threads without an external lock; otherwise prefer confining a StringBuilder to one thread. In modern Java, also consider String.join or a Collector for list-to-text.",
            },
            {
                "q": "What does the string pool actually intern?",
                "a": "String literals and compile-time constant expressions automatically; runtime results only when you call intern(). So `\"a\" + \"b\"` is pooled at compile time, `new String(\"ab\")` is a fresh object, and `(\"a\" + x).intern()` can share a runtime-built value. `==` is true between pooled references, `equals` is always about content.",
            },
            {
                "q": "How would you prove that concatenation in a loop is the bottleneck?",
                "a": "Measure scaling: run with n and 2n rows. Quadratic behaviour shows ~4x time for 2x input, linear shows ~2x. Then look at allocation and GC metrics (JFR, async-profiler, or tracemalloc), and compare with a pre-sized builder. Never conclude from reading the code alone - the JIT may have optimised a fixed expression, and the bottleneck may be I/O.",
            },
            {
                "q": "Is StringBuilder always faster than +?",
                "a": "No. For one small concatenation javac may use invokedynamic and the JIT can optimise it, while the builder adds an allocation and method calls. The builder wins asymptotically for repeated appends and when you can pre-size the buffer. The correct habit is to reason about the loop shape and measure, not to replace every plus mechanically.",
            },
        ],
        "spoken_answer": (
            "String in Java is immutable: every operation returns a new object, which makes it safe to share, "
            "hash and use as a map key, and the pool can intern literals. The cost is that `s += part` in a loop "
            "copies the whole prefix each time - quadratic work and heavy garbage. StringBuilder is the mutable "
            "buffer for that case: append in place, then toString once. StringBuilder is not thread-safe; "
            "StringBuffer is the synchronized variant. I compare strings with equals, never ==, and I profile "
            "the scaling before optimising. In this repo the report builders already use the pattern - "
            "append lines to a list, join once - which is the same idea as a builder."
        ),
        "project_drill": [
            {
                "q": "app/recruitment/report.py builds the whole report as a list of lines and returns `\"\\n\".join(lines)` at line 367. Why is that the StringBuilder pattern?",
                "a": "Each `lines.append(...)` is an append to a mutable buffer, and the single join at the end is toString(). The alternative, `report += line` inside the loop, would allocate and copy the growing report on every line - quadratic in the number of lines. `str.join` computes the total size once, allocates one result and copies each piece once, exactly what StringBuilder.toString() does in Java.",
            },
            {
                "q": "app/tracking/reports.py writes the daily report with `path.write_text(\"\\n\".join(lines))` at line 130. What would change if it wrote the file inside the loop?",
                "a": "It would do one open/write/close per line instead of one write, and if it accumulated with `text += line` it would also copy the prefix each time. Joining once keeps the string work linear and the I/O a single call - the same reason a Java writer wraps a BufferedWriter around a StringBuilder result instead of writing on every append.",
            },
            {
                "q": "app/discovery/jsonld.py:57 does `\", \".join(dict.fromkeys(parts))`. What are the two string decisions there?",
                "a": "`dict.fromkeys` deduplicates while preserving first-seen order - a hash set keyed by strings - and join does one allocation. Deduplicating a list of strings is safe precisely because strings are immutable and hashable; with mutable keys the set would misbehave after mutation.",
            },
            {
                "q": "app/coach/mentor.py:301 looks up `DEEP_BLUEPRINTS.get(topic.slug)`. Why is String a safe HashMap key here, and what would break with a mutable key?",
                "a": "String's hashCode is stable and cached because its content cannot change; a mutable key (a StringBuilder, or a list in Python) can hash differently after insertion, so the entry becomes unreachable - it is still in the bucket it was inserted into, but lookups go elsewhere. Java's HashMap contract requires keys whose equals/hashCode do not change while in the map.",
            },
            {
                "q": "app/coach/content/mentor_code_langs.py:64 has the java-strings snippet: a StringBuilder class with a list of parts and `\"\".join(self.parts)`. What does it model, and what does it simplify away?",
                "a": "It models append as amortized mutation and build as one join. It simplifies away the char buffer, capacity growth and thread safety: the real StringBuilder is not synchronized, StringBuffer is. In Python the loop-concat trap still exists - `joined += part` rebinds - while CPython sometimes optimises the in-place case, which is exactly the implementation detail you should not rely on.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the loop from 5 to 10 appends and predict both copy counts "
            "before running: the plus count should roughly quadruple, the builder count should double. Then "
            "replace the builder with a list and a final join and explain why that is the same idea."
        ),
        "common_errors": [
            "Comparing strings with `==` instead of `.equals()`.",
            "Concatenating in a loop and blaming the JVM for the GC pressure.",
            "Sharing one StringBuilder across threads - it is not synchronized.",
            "Assuming StringBuilder is always faster than `+`, even for one small concat.",
            "Mutating the underlying buffer of a String key after inserting it in a map.",
            "Calling toString() inside the loop, which defeats the buffer.",
        ],
        "modifications": [
            "Pre-size the builder's buffer and explain which copies disappear.",
            "Add a `replace` method that returns a new String and prove the original is unchanged.",
            "Run the same workload with a shared builder across two threads and describe the race (do not rely on timing to show it).",
        ],
        "challenge": (
            "Implement word wrap with a StringBuilder: given text and width, insert newlines at word "
            "boundaries in one pass. Prove it is linear in the number of characters and compare it with a "
            "`+` version on 10x input."
        ),
        "interview": [
            {"q": "What is the difference between String, StringBuilder and StringBuffer?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why is String immutable, and how does that relate to HashMap keys?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What does the string pool do, and what is the difference between == and equals?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "java-generics": {
        "depth": "full",
        "intro": (
            "In one sentence: Java generics are a compile-time check plus inserted casts - the type "
            "argument is erased before the JVM ever sees it. This topic shows the check, the erasure, heap "
            "pollution through raw types, wildcard variance, bridge methods and why arrays behave differently."
        ),
        "what": (
            "A generic type or method takes type parameters: `Box<T>`, `List<E>`, `T max(List<T>)`. The "
            "compiler checks that elements match the declared type and inserts casts where values are read. "
            "The JVM sees the erased form: `Box` with methods returning Object, `List` with `add(Object)`. "
            "Bounds (`T extends Number`) determine what the erased type is and what operations are legal. "
            "Wildcards (`? extends T`, `? super T`) express variance at the use site."
        ),
        "why": (
            "Generics give type safety without duplicating a container or algorithm per element type: the "
            "compiler checks every call against the declared type and inserts casts at reads, so a mistake is "
            "caught at compile time unless a raw type or unchecked cast reopens the hole. Erasure was a "
            "deliberate compatibility choice: old raw code still links against new generic code. But erasure "
            "also removes what the runtime cannot see: you cannot check `instanceof List<String>`, create a "
            "generic array, use primitives as type arguments, or overload on type parameters. Heap pollution "
            "is the failure mode - a wrong element slips in through a raw or unchecked path and explodes "
            "somewhere else."
        ),
        "where": [
            "The collections framework (List, Map, Set)",
            "Repository and DAO interfaces",
            "Optional and Result-style return types",
            "Generic algorithms: sort, max, map",
            "API boundaries that deserialize JSON or SQL rows",
        ],
        "how": [
            "The compiler checks `List<String>.add(...)` and inserts a cast on `get`.",
            "Type parameters are erased to their bound: Object when unbounded, Number for `T extends Number`.",
            "`List<String>` and `List<Integer>` are the same runtime class - there is no element type at runtime.",
            "A raw type (`List`) bypasses the check; an unchecked cast also does - that is how heap pollution starts.",
            "Wildcards: `? extends T` is read-only (covariant), `? super T` is write-only (contravariant) - PECS.",
            "A subclass that fixes T gets a synthetic bridge method with the erased signature that casts.",
            "Arrays are reified and covariant, so `String[]` is an `Object[]` and a bad store throws ArrayStoreException; generics are erased and invariant.",
        ],
        "tradeoffs": [
            "Compile-time safety vs no runtime type information - you cannot reflect your way to List<String> reliably.",
            "Wildcard flexibility vs readability; `List<? extends Number>` accepts more callers but limits what you can do inside.",
            "Generic APIs vs boxing: `List<Integer>` boxes every int; primitives cannot be type arguments.",
            "Raw types for legacy interop vs unchecked warnings that hide real bugs.",
            "Bounded generics constrain callers but enable operations inside (compareTo with Comparable).",
            "Checked wrappers give runtime safety at the cost of a check per element.",
        ],
        "architecture": [
            "source: Box<String> -> javac checks -> call sites get `(String) box.get()`",
            "class file: erased descriptors `Object get()`, plus a Signature attribute for tools and reflection",
            "subclass fixing T: bridge method `Object get()` that casts and calls `String get()`",
            "runtime heap: every Box instance is the same class regardless of type argument",
            "arrays: runtime component type stored in the header, checked on every store",
        ],
        "worked_example": (
            "`Box<Integer>` and `Box<String>` print the same runtime class, so a method that only accepts "
            "`Box<Object>` rejects both (invariance). Insert a String through a raw reference - legal, because "
            "the raw type has no check - and a loop that sums the box casts each element: the TypeError names "
            "the sum line, not the insert. `List<String>[]` is illegal because an array needs a runtime "
            "component type and `List<String>` has none; `new List[10]` compiles with a warning and can throw "
            "ArrayStoreException-style surprises. Wildcards let you read anything from `Box<? extends Object>` "
            "but you cannot add to it."
        ),
        "skeleton": """class Box:
    # TODO: the runtime class must be the same for every type argument
    # TODO: a separate "compiler" that checks elements against T
    ...

class Compiler:
    # TODO: reject the wrong element at compile time
    ...

# TODO: show raw-type heap pollution and the cast at the use site
# TODO: show a bridge method and a reified array
""",
        "implementation": """class CompileError(Exception):
    pass


class Box:
    \"\"\"A generic type: the type argument exists for the compiler only.\"\"\"

    def __init__(self, *items):
        self.items = list(items)

    def add(self, item):
        self.items.append(item)

    def get(self, index):
        return self.items[index]

    def __class_getitem__(cls, parameter):
        # List<String> and List<Integer> are the same runtime class
        return cls


class Compiler:
    def __init__(self):
        self.checks = 0

    def add(self, box, declared, value):
        self.checks += 1
        if not isinstance(value, declared):
            raise CompileError(f"{type(box).__name__}<{declared.__name__}> cannot hold {type(value).__name__}")
        box.add(value)


javac = Compiler()
numbers = Box[int]
strings = Box[str]
print("Box[int] and Box[str] at runtime:", numbers is strings, numbers.__name__)

ints = numbers(1, 2, 3)
javac.add(ints, int, 4)
print("checked add:", ints.items, "| checks:", javac.checks)
try:
    javac.add(ints, int, "five")
except CompileError as exc:
    print("compile error:", exc)

raw = ints  # raw type: the compiler stops checking
raw.add("not an int")
print("raw type polluted the list:", raw.items)


def sum_ints(box):
    total = 0
    for value in box.items:
        total += value  # the cast to int is inserted here
    return total


try:
    sum_ints(raw)
except TypeError as exc:
    print("cast fails at the use site:", exc)


def print_all(box):
    print("wildcard read:", list(box.items))


print_all(strings("a", "b"))


class StringBox(Box):
    def get(self, index):
        value = super().get(index)
        if not isinstance(value, str):
            raise TypeError(f"bridge cast: {value!r} is not a String")
        return value


box = StringBox("first")
print("bridge ok:", box.get(0))
box.add(99)
try:
    box.get(1)
except TypeError as exc:
    print("bridge failed:", exc)


class CovariantArray:
    \"\"\"Arrays are reified: the runtime remembers the component type.\"\"\"

    def __init__(self, element_type, size):
        self.element_type = element_type
        self.items = [None] * size

    def __setitem__(self, index, value):
        if not isinstance(value, self.element_type):
            raise TypeError(
                f"ArrayStoreException: {type(value).__name__} is not a {self.element_type.__name__}"
            )
        self.items[index] = value


string_array = CovariantArray(str, 1)
object_view = string_array  # String[] is an Object[] - covariant
object_view[0] = "ok"
try:
    object_view[0] = 42  # legal at compile time, checked at runtime
except TypeError as exc:
    print("array is reified:", exc)""",
        "line_notes": [
            "`__class_getitem__` returns the class itself: `Box[int]` leaves no type argument at runtime - that is erasure.",
            "`Compiler.add` is the only place `declared` is used; the Box never knows its element type.",
            "`raw = ints` drops the compiler check while keeping the same object - heap pollution starts here.",
            "`total += value` is where the compiler inserted the cast to int; the TypeError names that line, not the bad insert.",
            "`StringBox.get` models a bridge method: the override narrows the return type and casts.",
            "`CovariantArray` checks on store because arrays are reified; the generic Box cannot, because it forgot its type.",
        ],
        "expected_output": """Box[int] and Box[str] at runtime: True Box
checked add: [1, 2, 3, 4] | checks: 1
compile error: Box<int> cannot hold str
raw type polluted the list: [1, 2, 3, 4, 'not an int']
cast fails at the use site: unsupported operand type(s) for +=: 'int' and 'str'
wildcard read: ['a', 'b']
bridge ok: first
bridge failed: bridge cast: 99 is not a String
array is reified: ArrayStoreException: int is not a str
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A `List<Order>` throws ClassCastException on `Order order = orders.get(i)` even though the "
            "service only adds Order values. Look for a raw `List` or an unchecked cast shared with that "
            "list - a JSON deserializer, a legacy DAO returning raw List, or a wildcard view written through "
            "another raw reference. Diagnose by enabling `-Xlint:unchecked`, printing `element.getClass()` "
            "for every element, and bisecting the producers. Fix the boundary - validate and copy into a "
            "checked list (`Collections.checkedList`) or deserialize with the right type token - instead of "
            "catching the exception at the getter, which only hides where the wrong element entered."
        ),
        "followups": [
            {
                "q": "Why can't you create `new List<String>[10]`?",
                "a": "Arrays are reified: the JVM stores the component type and checks every store. Generics are erased: at runtime a `List<String>` is just a List, so the array could not know what to reject. Allowing it would break the array-store guarantee. Workarounds are `List<List<String>>`, or `(List<String>[]) new List[10]` with an unchecked warning when you can prove the discipline.",
            },
            {
                "q": "What is the difference between List<Object>, List<?> and List<? extends Object>?",
                "a": "`List<Object>` is invariant: only exactly a List<Object> is accepted, and you can add any Object. `List<?>` is a read-only view of any List: reading gives Object, adding is rejected except null. `List<? extends Object>` is effectively the same as `List<?>`. Assigning `List<String>` works for the wildcard versions but not for `List<Object>`.",
            },
            {
                "q": "What does `T extends Comparable<T>` buy you?",
                "a": "Inside the generic code the compiler knows T has compareTo(T), so `a.compareTo(b)` compiles; without the bound T is Object and has no such method. The bound expresses a capability, not just a type. It also documents the contract to callers, and the erased signature becomes Comparable, which is what the JVM sees.",
            },
            {
                "q": "Where does a bridge method come from?",
                "a": "When a subclass fixes a type parameter - `StringBox extends Box<String>` - the inherited erased method is `Object get()`, but the override is `String get()`. javac generates a synthetic bridge `Object get()` that casts to String and calls the real override. It preserves polymorphism for callers compiled against the parent, and it is exactly where a ClassCastException can surface.",
            },
            {
                "q": "How do you get runtime type safety for a generic container?",
                "a": "Reify the type explicitly: pass a `Class<T>` token and check on add, or wrap with `Collections.checkedList(list, String.class)`. The token replaces what erasure removed. The cost is a check per element; the benefit is that a bad insert fails at the insert, not in an unrelated consumer.",
            },
        ],
        "spoken_answer": (
            "Java generics are compile-time only: the compiler checks the type arguments and inserts casts, then "
            "erases them, so List<String> and List<Integer> are the same runtime class. That gives type-safe "
            "containers without duplicating code, but it removes runtime information: no generic arrays, no "
            "instanceof List<String>, no primitives, no overloading on type parameters. Raw types and unchecked "
            "casts reintroduce heap pollution, where a wrong element enters and the cast fails later at the use "
            "site. Arrays are different - reified and covariant - which is why they throw ArrayStoreException "
            "instead. Wildcards handle variance: extends for reading, super for writing. I validate at generic "
            "boundaries because erasure means the runtime will not."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_langs.py:112-133 defines `Box(Generic[T])` and then assigns `box.item = \"a String in a Box[int]\"`. What does the snippet prove, and why is it legal?",
                "a": "It proves erasure: the annotation `Box[int]` is checked by the type checker and then discarded, so the attribute accepts a str at runtime. Python's typing is erased the same way Java's is; the snippet's own comment says 'Erasure: nothing stops a String at runtime inside a Box[int]'. The lesson here models the same fact without typing.",
            },
            {
                "q": "app/coach/content/deep_topics.py declares `DEEP_BLUEPRINTS: dict[str, dict[str, Any]]` and later calls `DEEP_BLUEPRINTS.update(_module.DEEP_BLUEPRINTS)`. What is the annotation worth at runtime?",
                "a": "Nothing - it documents intent for a type checker and for readers. `update` accepts any mapping with any values; a module returning a list or an int for a key would be merged without complaint. The annotation cannot check the shape of another module's data, which is exactly the erasure limit.",
            },
            {
                "q": "app/coach/content/__init__.py's validate() checks duplicate slugs, unknown topics and missing fields, and app/coach/seed.py:162 raises ValueError when problems exist. Why is that runtime check necessary if the content is annotated?",
                "a": "Because annotations are erased: nothing verifies that a topic dict actually has summary, explanation or a valid level. validate() is the runtime type-and-invariant check that replaces what the compiler cannot see, and seed refuses to write bad content instead of failing later in a request. This is the same reason a generic container needs a Class<T> token.",
            },
            {
                "q": "app/coach/mentor.py:301 does `deep = DEEP_BLUEPRINTS.get(topic.slug)` and then `if deep:`. How is that an Optional pattern?",
                "a": "`dict.get` returns `dict | None`, the same shape as `Optional<Map<...>>`. The `if deep:` is the null check that narrows the value before use - without it, the next line would fail on None. The compiler cannot prove the key exists, so the code checks at runtime.",
            },
            {
                "q": "app/coach/content/extended.py:105-112 says you cannot create a generic array, overload on type parameters, or use instanceof with a type argument. Which of those is a consequence of erasure, and which is different?",
                "a": "Generic arrays and instanceof are erasure consequences: the runtime has no type argument to check or test. Overloading on type parameters also fails because the erased signatures collide - `add(List<String>)` and `add(List<Integer>)` both become `add(List)`. Arrays, by contrast, are reified, which is why they are covariant and can throw at runtime while generics are invariant.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the raw insert from a string to a float and observe that "
            "the sum fails differently (or not at all), and explain why the failure depends on the consumer, "
            "not on the insert. Finally remove `__class_getitem__` and see what `Box[int]` does."
        ),
        "common_errors": [
            "Assuming generics are reified and available at runtime.",
            "Trying to overload a method on two type parameters.",
            "Catching ClassCastException instead of fixing the raw boundary.",
            "Using raw types with varargs - the source of unchecked generic-array warnings.",
            "Assuming `List<String>` is assignable to `List<Object>`.",
            "Ignoring an unchecked warning because the test passed.",
        ],
        "modifications": [
            "Add a bounded Box: `T extends Number` and a sum method.",
            "Change print_all to accept `Box<? extends Object>` and try to add inside it - explain the rejection.",
            "Wrap the list in a checked container and show the bad insert failing at the insert.",
        ],
        "challenge": (
            "Implement a type-safe heterogeneous container: a map keyed by `Class<T>` whose `put` and "
            "`get` only accept a value matching its key, so a wrong retrieval is impossible without a cast "
            "at the call site. Explain which part of the type safety is compile-time and which is checked "
            "at runtime."
        ),
        "interview": [
            {"q": "Why is `List<String>` not a `List<Object>`?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is type erasure and what problems does it cause?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When do you use `extends` vs `super` in wildcards?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-promises": {
        "depth": "full",
        "intro": (
            "In one sentence: a promise is a state machine for a future value - pending, fulfilled or "
            "rejected - and `then` chains it by returning a new promise whose outcome is decided by the "
            "callback. This topic builds that machine, shows flattening, error propagation, microtask "
            "ordering, a real service-worker bug and the follow-ups."
        ),
        "what": (
            "A Promise wraps an operation that will finish later. The executor runs immediately with "
            "resolve and reject; the first call wins and the state is frozen. `then(onFulfilled, onRejected)` "
            "registers reactions and returns a new promise: the callback's return value settles it, a "
            "returned promise is adopted (flattening), and a thrown error rejects it. `catch` is "
            "`then(undefined, onRejected)`, `finally` runs for both outcomes without changing the value. "
            "Reactions run as microtasks, never in the middle of the current synchronous stack."
        ),
        "why": (
            "Promises turn callback nesting into a value you can pass, chain and compose, and they unify "
            "error handling: one rejection path instead of an error argument in every callback. They also "
            "impose ordering - synchronous code finishes first, then microtasks drain - which explains most "
            "surprising logs. Used carelessly they cause the classic bugs: forgetting to return inside "
            "`then` (the chain proceeds with undefined), fire-and-forget promises with no catch, and "
            "sequential awaits that serialise independent I/O."
        ),
        "where": [
            "fetch and any HTTP client",
            "Service workers and caching",
            "Event handlers and UI actions",
            "Node's fs/promises and database drivers",
            "Wrapping a callback API (setTimeout, event emitters)",
            "Promise.all over independent requests",
        ],
        "how": [
            "`new Promise(executor)`: the executor is called synchronously with resolve and reject.",
            "First settle wins; later resolve/reject calls are ignored - a settled promise is immutable.",
            "`then` returns a new promise; its outcome is decided by the handler's return value or throw.",
            "Returning a promise from a handler adopts it: the chain waits instead of nesting.",
            "A throw inside a handler rejects the child - that is how errors propagate down a chain.",
            "Handlers run as microtasks after the current stack; `setTimeout` callbacks are macrotasks after that.",
            "`Promise.all` resolves all or rejects on the first rejection; `allSettled` never rejects; `race` settles first.",
            "An unhandled rejection is a rejected promise with no handler at the end of the microtask drain.",
        ],
        "tradeoffs": [
            "Promise chains compose without extra syntax; async/await reads better but hides the promise.",
            "`Promise.all` is fast but fail-fast - the other operations keep running after the rejection.",
            "`allSettled` reports every outcome but you wait for the slowest.",
            "Promises are eager: the work starts at creation and cannot be cancelled - only the underlying operation via AbortController.",
            "One catch at the end is concise but loses which step failed unless you rethrow with context.",
            "Microtask ordering is precise but subtle - debugging needs explicit logs, not delays.",
        ],
        "architecture": [
            "promise object: state, value, reaction list",
            "resolve/reject -> settle once -> enqueue reactions",
            "reaction job: call handler -> resolve or reject the child",
            "adoption: resolve with a thenable -> subscribe to it",
            "microtask queue drained after the current macrotask",
            "aggregators: all / allSettled / race / any build on then",
        ],
        "worked_example": (
            "An executor resolves 2; a `then` returns a promise that resolves 20; the next `then` receives "
            "20 because the chain flattened instead of handing over a promise object. Ordering: a `then` "
            "registered on an already-resolved promise logs after synchronous code, because its reaction is "
            "queued as a microtask. A thrown error becomes a rejection and skips the fulfilment handlers until "
            "a `catch` receives it. A rejected promise with no handler at the end of the drain is reported as "
            "an unhandled rejection."
        ),
        "skeleton": """class Promise:
    # TODO: state, value and a list of handlers
    # TODO: resolve/reject settle once; resolving with a Promise adopts it
    # TODO: then returns a NEW promise; a throw rejects it
    # TODO: a microtask queue drained at the end of the stack
    ...

# TODO: show ordering, flattening, error propagation and an unhandled rejection
""",
        "implementation": """from collections import deque


class Promise:
    PENDING, FULFILLED, REJECTED = "pending", "fulfilled", "rejected"
    _queue = deque()
    _all = []

    def __init__(self, executor):
        self.state = Promise.PENDING
        self.value = None
        self._handlers = []
        self._handled = False
        Promise._all.append(self)
        try:
            executor(self._resolve, self._reject)
        except Exception as exc:  # a throw in the executor rejects the promise
            self._reject(exc)

    def _resolve(self, value):
        if self.state != Promise.PENDING:
            return  # settled promises are immutable
        if isinstance(value, Promise):
            value.then(self._resolve, self._reject)  # adopt: chains flatten
            return
        self.state, self.value = Promise.FULFILLED, value
        self._flush()

    def _reject(self, reason):
        if self.state != Promise.PENDING:
            return
        self.state, self.value = Promise.REJECTED, reason
        self._flush()

    def _flush(self):
        handlers, self._handlers = self._handlers, []
        for handler in handlers:
            Promise._queue.append(lambda h=handler: self._run(h))

    def _run(self, handler):
        on_ok, on_fail, child = handler
        callback = on_ok if self.state == Promise.FULFILLED else on_fail
        if callback is None:
            settle = child._resolve if self.state == Promise.FULFILLED else child._reject
            settle(self.value)  # pass the state down the chain
            return
        try:
            result = callback(self.value)
        except Exception as exc:
            child._reject(exc)  # a throw becomes a rejection
            return
        child._resolve(result)

    def then(self, on_ok=None, on_fail=None):
        child = Promise(lambda resolve, reject: None)
        self._handled = True
        handler = (on_ok, on_fail, child)
        if self.state == Promise.PENDING:
            self._handlers.append(handler)
        else:
            Promise._queue.append(lambda: self._run(handler))
        return child

    def catch(self, on_fail):
        return self.then(None, on_fail)

    @classmethod
    def drain(cls):
        while cls._queue:
            cls._queue.popleft()()

    @classmethod
    def report_unhandled(cls):
        for promise in cls._all:
            if promise.state == cls.REJECTED and not promise._handled and not promise._handlers:
                print("unhandled rejection:", promise.value)


log = []
first = Promise(lambda resolve, reject: resolve("data"))
first.then(lambda value: log.append(("then", value)))
log.append(("sync", "still running"))
Promise.drain()
print("order:", log)

Promise(lambda resolve, reject: resolve(2)).then(
    lambda value: Promise(lambda resolve, reject: resolve(value * 10))
).then(lambda value: print("flattened:", value))
Promise.drain()

Promise(lambda resolve, reject: reject("boom")).then(
    lambda value: value
).catch(lambda reason: print("caught:", reason))
Promise.drain()

Promise(lambda resolve, reject: resolve(1)).then(
    lambda value: value / 0
).catch(lambda exc: print("caught error:", type(exc).__name__, exc))
Promise.drain()

calls = []
p = Promise(lambda resolve, reject: (calls.append("exec"), resolve(1), resolve(2), reject("late")))
p.then(lambda value: print("first handler:", value))
p.then(lambda value: print("second handler:", value))
print("executor calls:", len(calls))
Promise.drain()

Promise(lambda resolve, reject: reject("nobody caught me"))
Promise.drain()
Promise.report_unhandled()""",
        "line_notes": [
            "The executor runs synchronously in the constructor - before `then` is even called.",
            "`_resolve` returns early when settled: the state and value never change again.",
            "Resolving with another Promise subscribes to it - that is why chains flatten instead of nesting.",
            "`then` always creates a child; the handler's return value settles it.",
            "A throw inside a handler is turned into a rejection of the child, which is why one `catch` can cover a chain.",
            "`_flush` only queues work: callbacks run when the microtask queue is drained, never in the middle of the current stack.",
            "`catch` is literally `then(None, on_fail)`.",
        ],
        "expected_output": """order: [('sync', 'still running'), ('then', 'data')]
flattened: 20
caught: boom
caught error: ZeroDivisionError division by zero
executor calls: 1
first handler: 1
second handler: 1
unhandled rejection: nobody caught me
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A chain sometimes logs undefined and sometimes skips the next step entirely. First reproduce "
            "with a log of each handler's input and return value. Common causes: a `then` callback without "
            "`return` (the child resolves to undefined), a missing `catch` (one rejection swallows the rest "
            "of the chain), a `forEach` that starts promises without collecting them (the code after it runs "
            "before they settle), or an `await` inside a loop that should be `Promise.all`. Fix by returning "
            "every value you depend on, attaching one catch with context, and collecting promises in an "
            "array before awaiting them. Do not 'fix' it by adding arbitrary delays - the ordering is a "
            "microtask rule, not a timing accident."
        ),
        "followups": [
            {
                "q": "What is the difference between a promise and a callback?",
                "a": "A promise is a value representing a future result: it can be stored, passed, chained and combined, and errors travel as rejections automatically. A callback is control flow handed to another function - it cannot be composed without nesting, and error handling is whatever convention the API uses. Promises also standardise ordering through the microtask queue.",
            },
            {
                "q": "What happens when a then callback returns a promise?",
                "a": "The child promise adopts it: it stays pending until the returned promise settles, then takes its state and value. That is flattening - the chain waits instead of resolving to a promise object. Returning a non-promise simply fulfils the child with that value.",
            },
            {
                "q": "Promise.all vs allSettled vs race?",
                "a": "`all` resolves with every result or rejects on the first rejection - and the other promises keep running, which is why you still need to handle them. `allSettled` waits for all and reports status plus value or reason, never rejecting. `race` settles with whichever settles first, useful for timeouts. `any` resolves on the first success.",
            },
            {
                "q": "Can you cancel a promise?",
                "a": "No - a promise is a notification, not the operation. Cancellation is cooperative in the underlying work: pass an AbortSignal to fetch, check a flag in your own loop, or race against a timeout promise and ignore the late result. The promise still settles; you choose not to act on it.",
            },
            {
                "q": "Why does a resolved promise's then run before setTimeout(0)?",
                "a": "`then` reactions are microtasks, queued on the promise queue; timers are macrotasks. After the current stack the engine drains the whole microtask queue, and only then takes the next macrotask. `await` continuations are microtasks for the same reason.",
            },
        ],
        "spoken_answer": (
            "A promise represents a future value with three states: pending, fulfilled or rejected. The "
            "executor runs synchronously once, the first resolve or reject settles it, and the state never "
            "changes after that. `then` returns a new promise and the handler's return value - or a thrown "
            "error - decides its outcome; returning a promise adopts it, so chains flatten. Rejections "
            "propagate until a catch handles them, and every reaction is a microtask, which is why promise "
            "callbacks run before timers. The practical bugs are forgetting to return, not catching, and "
            "serialising independent awaits. In this repo the service worker chains cache operations this "
            "way, and one fetch handler returns `hit || fetch(request)` - a promise either way."
        ),
        "project_drill": [
            {
                "q": "app/api/static/sw.js:14-21 installs the service worker with `caches.open(CACHE).then(cache => cache.addAll(ASSETS)).then(() => self.skipWaiting())` inside `event.waitUntil`. What does each piece do?",
                "a": "Each `then` returns a new promise, so the chain waits for the cache to open, then for all assets to be cached, then activates the new worker. If `addAll` rejects (any asset 404s), skipWaiting never runs and install fails - the chain's rejection path does that automatically. `waitUntil` keeps the worker alive until the promise settles; returning it from the handler is not enough by itself.",
            },
            {
                "q": "app/api/static/sw.js:23-30 activates with `caches.keys().then(keys => Promise.all(...deletes...)).then(() => self.clients.claim())`. What is the failure mode of Promise.all there?",
                "a": "`Promise.all` rejects as soon as one delete rejects, so `clients.claim()` is skipped even if the other deletions succeed - the cleanup is partially done and the worker is not claimed. The deletes that were already started keep running. If partial cleanup is acceptable, `allSettled` plus a claim would be more robust; if it is not, the rejection should be surfaced and retried.",
            },
            {
                "q": "app/api/static/sw.js:38-40 responds with `caches.match(request).then(hit => hit || fetch(request))`. What are the two promise outcomes?",
                "a": "On a cache hit the callback returns a Response, so the child fulfils with it and no network request happens. On a miss it returns `fetch(request)`, which is adopted: the response resolves the chain or the network failure rejects it. There is no catch, so an offline miss becomes a failed `respondWith` - the browser shows a network error. A fallback like `.catch(() => caches.match('/static/offline.html'))` is the fix if that matters.",
            },
            {
                "q": "app/api/static/app.js:29 registers the worker with `navigator.serviceWorker.register('/sw.js').catch(() => {})`. What does that catch hide?",
                "a": "Every registration failure: unsupported context, a 404 on the script, a syntax error, a scope problem. The app silently runs without the offline shell, and nobody can tell. A better handler logs the reason, or shows a one-time notice. Swallowing a rejection is the promise equivalent of an empty catch block.",
            },
            {
                "q": "app/coach/content/mentor_code_langs.py:669's js-promises snippet implements `then` to return `self` and stores only `on_ok` while pending. How does that differ from real promise semantics?",
                "a": "Real `then` returns a new promise, so handlers can be chained with different states and errors; returning self means every `then` shares one state and a rejection cannot flow to a later catch. The snippet also drops `on_fail` for pending promises and calls callbacks synchronously. It is a teaching sketch of states and callbacks, not a full implementation - this lesson's version adds the child promise, adoption and a microtask queue.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then make the executor reject instead of resolve in the first demo and "
            "observe the chain. Then remove the `return` of the inner Promise in the flattening demo and see "
            "what the next handler receives. Finally attach a `catch` to the unhandled rejection and watch it "
            "disappear from the report."
        ),
        "common_errors": [
            "Forgetting to return from a then callback, so the chain continues with undefined.",
            "No catch at the end of a chain - the rejection becomes unhandled.",
            "Starting promises inside forEach and not awaiting them.",
            "Sequential awaits for independent work instead of Promise.all.",
            "Assuming the executor runs lazily, when it runs at construction.",
            "Treating a 404 as a rejection - fetch only rejects on network errors.",
        ],
        "modifications": [
            "Add a Promise.all classmethod and use it for three independent values.",
            "Add finally and show it runs for both fulfilment and rejection without changing the value.",
            "Add a timeout race and explain what happens to the losing promise.",
        ],
        "challenge": (
            "Implement `retry(fn, attempts)` on top of then: it retries only rejections, preserves the last "
            "error, and never retries a success. Then implement race and allSettled yourself and compare "
            "their edge cases with the built-ins."
        ),
        "interview": [
            {"q": "Explain promise chaining and what then returns.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the microtask queue and how does it order with setTimeout?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you run independent async tasks in parallel safely?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "go-goroutines": {
        "depth": "full",
        "intro": (
            "In one sentence: a goroutine is a function running concurrently under the Go runtime's "
            "scheduler - cheap in a way a thread is not, but still something with a lifecycle you must know "
            "how to end. This topic models the scheduler, a lost update, a lock, loop-variable capture and a "
            "leak in deterministic Python."
        ),
        "what": (
            "`go f(args)` evaluates the arguments now and schedules the call to run concurrently. The runtime "
            "multiplexes many goroutines (G) onto OS threads (M) with processor contexts (P); each starts with a "
            "small growable stack. There is no goroutine handle: no join, no kill. You coordinate with "
            "sync.WaitGroup, channels, context and mutexes. A goroutine blocked forever on a channel or lock is "
            "leaked - it and everything it references stay alive."
        ),
        "why": (
            "Concurrency is how a server handles many requests, a pipeline overlaps I/O and a batch fans out. Goroutines make the per-task cost tiny compared with a thread, so the natural style is many of them. The catch is that cheap is not free: each has a stack, and unbounded fan-out or a missing exit path turns into memory growth and invisible hangs. Shared memory also needs synchronisation - the scheduler can switch between any two instructions."
        ),
        "where": [
            "One goroutine per connection in an HTTP server",
            "Fan-out calls to several APIs",
            "Background workers and queues",
            "Pipelines with channels between stages",
            "Timers and periodic jobs",
            "Tests that start a server in the background",
        ],
        "how": [
            "`go` evaluates the arguments in the caller, then queues the call - it returns immediately.",
            "The runtime schedules Gs on Ms; blocking syscalls hand the thread off so other goroutines run.",
            "Stacks start small and grow by copying, so thousands are cheap - but each still consumes memory.",
            "Closures capture variables by reference: before Go 1.22 loop variables were shared across iterations; now each iteration gets its own, but `go func(){ use(v) }()` without arguments is still a common trap in older code.",
            "WaitGroup: Add before spawning, Done (usually deferred) in the goroutine, Wait in the parent.",
            "Channels carry results, signal completion and select with timeouts; context carries cancellation.",
            "Unsynchronised read-modify-write loses updates; `go test -race` detects it at runtime.",
            "A goroutine with no exit path (blocked send/receive, ignored context) is a leak.",
        ],
        "tradeoffs": [
            "Goroutine per task is simple but unbounded; a semaphore or errgroup bounds it.",
            "Shared memory plus mutex is fast but deadlock-prone; channels are explicit but add coordination cost.",
            "Unbuffered channels synchronise tightly but couple sender and receiver; buffers decouple but hide backpressure.",
            "Fire-and-forget is simple but loses errors and leaks; waiting adds structure and latency.",
            "Cancel via context is cooperative: code must check it, or the goroutine keeps working after the caller left.",
            "A mutex protects an invariant, not a line: holding it across I/O blocks everyone.",
        ],
        "architecture": [
            "G: goroutine (stack, state), M: OS thread, P: scheduling context",
            "run queues: per-P local plus a global queue; work stealing balances them",
            "`go` -> new G -> run queue -> scheduled on an M",
            "WaitGroup: counter + wait list",
            "channel: buffer ring + send/receive queues",
            "context: cancellation tree propagated to goroutines",
        ],
        "worked_example": (
            "Two goroutines each read a counter, both read 0, both write 1: one increment is lost. With a "
            "mutex around read-modify-write both increments land. A closure over the loop variable returns "
            "the final value for every goroutine ([2, 2, 2]); binding a copy per iteration returns [0, 1, 2]. "
            "A goroutine blocked on a channel nobody sends to never finishes: the scheduler reports 0 "
            "finished and 1 blocked - the leak."
        ),
        "skeleton": """class Scheduler:
    # TODO: a run queue, a blocked list and a finished counter
    # TODO: spawn only queues; run() schedules deterministically
    ...

class Lock:
    # TODO: held flag and a waiter queue
    ...

# TODO: show go returning immediately
# TODO: show a lost update and the locked version
# TODO: show loop-variable capture and a blocked-forever goroutine
""",
        "implementation": """from collections import deque


class Lock:
    def __init__(self):
        self.held = False
        self.waiters = deque()


class Scheduler:
    def __init__(self):
        self.runq = deque()
        self.blocked = []
        self.finished = 0

    def spawn(self, gen):
        # `go f()` returns immediately: the goroutine is only queued
        self.runq.append(gen)

    def run(self):
        while self.runq:
            gen = self.runq.popleft()
            try:
                op = next(gen)
            except StopIteration:
                self.finished += 1
                continue
            kind = op[0]
            if kind == "lock":
                lock = op[1]
                if lock.held:
                    lock.waiters.append(gen)
                else:
                    lock.held = True
                    self.runq.append(gen)
            elif kind == "unlock":
                lock = op[1]
                if lock.waiters:
                    self.runq.append(lock.waiters.popleft())  # ownership moves
                else:
                    lock.held = False
                self.runq.append(gen)
            elif kind == "wait":
                self.blocked.append(gen)  # nothing will ever wake it
            else:
                self.runq.append(gen)  # plain yield: still runnable
        return self.finished, len(self.blocked)


print("--- go returns immediately ---")
order = []


def hello():
    order.append("goroutine ran")
    yield ("yield",)
    order.append("goroutine resumed")


sched = Scheduler()
sched.spawn(hello())
order.append("spawn returned")
print("after spawn:", order)
sched.run()
print("after run:", order)

print("--- shared memory needs a lock ---")
counter = {"value": 0}


def increment(lock=None):
    for _ in range(2):
        if lock is not None:
            yield ("lock", lock)
        current = counter["value"]
        yield ("yield",)  # preempted between read and write
        counter["value"] = current + 1
        if lock is not None:
            yield ("unlock", lock)


sched = Scheduler()
for _ in range(2):
    sched.spawn(increment())
sched.run()
print("without lock:", counter["value"])

counter["value"] = 0
sched = Scheduler()
lock = Lock()
for _ in range(2):
    sched.spawn(increment(lock))
sched.run()
print("with lock:", counter["value"])

print("--- loop variable capture ---")
closures = []
for i in range(3):
    def run():
        return i
    closures.append(run)
print("shared variable:", [run() for run in closures])

fixed = []
for i in range(3):
    def run(i=i):
        return i
    fixed.append(run)
print("per-iteration copy:", [run() for run in fixed])

print("--- a goroutine that never exits ---")


def blocked_on_channel():
    yield ("wait",)
    print("never printed")


sched = Scheduler()
sched.spawn(blocked_on_channel())
finished, blocked = sched.run()
print("finished:", finished, "| blocked forever:", blocked)""",
        "line_notes": [
            "`spawn` only appends to the run queue: `go f()` returns before f runs.",
            "A plain yield re-queues the goroutine - a preemption point between two memory operations.",
            "The lock op is check-and-set inside the scheduler, which is why two goroutines cannot both acquire it.",
            "Unlock hands ownership to a waiter instead of opening a window where a newcomer could grab it.",
            "A wait op with no waker parks the goroutine forever - the scheduler reports it instead of pretending it finished.",
            "The closure loop captures one cell per variable, not one per iteration - the late-binding bug Go had before 1.22.",
        ],
        "expected_output": """--- go returns immediately ---
after spawn: ['spawn returned']
after run: ['spawn returned', 'goroutine ran', 'goroutine resumed']
--- shared memory needs a lock ---
without lock: 2
with lock: 4
--- loop variable capture ---
shared variable: [2, 2, 2]
per-iteration copy: [0, 1, 2]
--- a goroutine that never exits ---
finished: 0 | blocked forever: 1
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A service's memory and goroutine count climb all day. Diagnose with evidence, not guesses: "
            "expose `runtime.NumGoroutine()`, capture a goroutine profile (pprof) and read the blocked stacks. "
            "The usual suspects are fire-and-forget goroutines blocked on a channel nobody closes, a send on "
            "an unbuffered channel whose receiver returned early, a mutex held across a request that was "
            "cancelled, or code that ignores context. Fix by giving every goroutine an exit path: pass "
            "context, close channels from the sender, buffer result channels to capacity, bound fan-out, and "
            "defer wg.Done(). Re-run the profile and confirm the count returns to baseline. Do not add sleeps "
            "or grow the thread stack - the leak is the missing exit, not the scheduler."
        ),
        "followups": [
            {
                "q": "Are goroutines threads?",
                "a": "No. They are runtime-managed tasks multiplexed onto OS threads (M:N). Their stacks start small and grow, context switches happen in user space, and a blocking syscall hands the thread to other goroutines. That is why thousands are cheap - and why a goroutine blocked forever still costs memory and keeps its references alive.",
            },
            {
                "q": "How do you wait for a set of goroutines and collect errors?",
                "a": "sync.WaitGroup for completion, errgroup.Group when you also want the first error and context cancellation, or a results channel when you need every outcome. Add before spawning, defer Done inside, and Wait in the parent. Never reuse a WaitGroup before the previous Wait returned.",
            },
            {
                "q": "How can a goroutine leak, and can you kill it?",
                "a": "It leaks when it blocks forever - channel send/receive, mutex, I/O without timeout - and nothing can kill it from outside; the language has no goroutine handle. The fix is prevention: context cancellation, closing channels, buffered result channels, timeouts. The runtime keeps it and everything it references alive, so memory grows.",
            },
            {
                "q": "What changed about loop variables in Go 1.22?",
                "a": "Each iteration gets a fresh variable, so closures capture that iteration's value. Before 1.22 all closures shared one variable and saw the final value - the classic `go func(){ use(v) }()` bug, fixed with `v := v`. Code targeting older versions still needs the copy, and a closure that takes no argument is worth a second look in any codebase.",
            },
            {
                "q": "Mutex or channel?",
                "a": "Mutex for protecting shared state and invariants with short critical sections; channel for transferring ownership, pipelines, signalling and select timeouts. The saying is 'share memory by communicating', but a counter with a mutex is clearer than a channel. Choose the one that makes the invariant obvious, and never hold a lock across a blocking call.",
            },
        ],
        "spoken_answer": (
            "A goroutine is a lightweight concurrent function scheduled by the Go runtime - many goroutines on a "
            "few OS threads, with small growable stacks. `go f()` evaluates arguments and returns immediately, so "
            "the parent must coordinate with a WaitGroup, a channel or a context. Cheap is not free: every "
            "goroutine needs memory and, more importantly, an exit path. A goroutine blocked on a channel or a "
            "lock forever is a leak, and there is no way to kill it from outside. Shared memory needs a mutex or "
            "channels; unsynchronised read-modify-write loses updates, and the race detector finds it. Loop "
            "variables were shared before Go 1.22 - the classic closure bug. In this repo the server runs in a "
            "daemon thread with a join timeout, and runs are guarded by a lock, which is the same lifecycle "
            "question in Python."
        ),
        "project_drill": [
            {
                "q": "app/server.py:21 starts uvicorn in a daemon thread and stop() sets should_exit then calls `self.thread.join(timeout=10)` at line 43. Map that to goroutine concepts.",
                "a": "The thread is the goroutine, should_exit is a cancellation flag (like context), and join with a timeout is WaitGroup.Wait plus select on time.After. daemon=True means the process will not wait for it at exit. If join times out, stop() returns while the server may still be running - the same way a goroutine that ignores cancellation outlives its caller.",
            },
            {
                "q": "app/api/routes.py:605-628 checks is_running() and then schedules the job with BackgroundTasks; the job sets the running flag under _run_lock. What race remains?",
                "a": "Check-then-act: two requests can both see is_running() False before either job sets it True, so two daily runs are scheduled. The lock protects each write, not the decision. A goroutine equivalent is `if !running { go run() }` with a mutex only inside run - the fix is to compare-and-set the flag under the lock before spawning, or use a one-slot channel/semaphore.",
            },
            {
                "q": "app/coach/routes.py:56 defines _seed_lock and lines 168-171 do a double-checked `if out_of_sync(): with _seed_lock: if out_of_sync(): seed_all(session)`. Why check twice?",
                "a": "The outer check is a fast path; the inner check is the one that matters, because another request may have seeded while this one waited for the lock. It is the standard double-checked pattern, and in Go the shared state would need to be read under the lock or with atomics - the race detector would flag an unsynchronised read. The lock also only coordinates one process.",
            },
            {
                "q": "app/coach/coding.py:72 bans `threading` and `multiprocessing` imports in submitted code. Why does a code runner care?",
                "a": "It must finish deterministically and clean up. A submitted solution that spawns threads or processes can outlive the run, keep writing after the timeout, or escape the runner's assumptions - the same reason you would never let untrusted Go code call `go` without bounding and waiting. The ban is a lifecycle control, not a style rule.",
            },
            {
                "q": "app/api/routes.py schedules the daily run with BackgroundTasks. What does that give and what does it not give, compared with `go job()`?",
                "a": "It gives deferred execution after the response with no handle: no result, no error to the caller, no cancellation, and the exception is only logged. `go job()` is the same shape plus a race detector. If the run must be observable or cancellable, it needs a state row, a lock, and a way to query progress - which the _run_state dict partially provides in-process.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then remove the preemption yield between read and write and explain why "
            "the unprotected counter becomes correct by accident - and why that is not a fix. Then make the "
            "blocked goroutine receive from a channel that a second goroutine sends to, and watch the leak "
            "disappear."
        ),
        "common_errors": [
            "Spawning without a way to wait or cancel.",
            "Capturing a loop variable in a closure without a per-iteration copy (pre-1.22).",
            "Assuming a blocked goroutine will be garbage collected.",
            "Reading and writing shared state without a lock or channel.",
            "Holding a mutex across I/O or a channel send.",
            "Ignoring context cancellation and continuing work after the caller left.",
        ],
        "modifications": [
            "Add a WaitGroup op to the scheduler and wait for three workers.",
            "Add a buffered channel with capacity 1 and compare the blocking behaviour.",
            "Make unlock wake all waiters instead of handing over ownership and explain the bug that appears.",
        ],
        "challenge": (
            "Implement a bounded worker pool with a jobs queue, a results channel and context-style "
            "cancellation, then prove with the scheduler that no worker is left blocked and every job is "
            "processed exactly once."
        ),
        "interview": [
            {"q": "What is a goroutine, and how is it different from a thread?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you prevent and detect goroutine leaks?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Mutex or channel - when do you use each?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sys-memory": {
        "depth": "full",
        "intro": (
            "In one sentence: every allocation needs exactly one owner that frees it - manual code must pair malloc and free, RAII ties release to scope, and Rust makes ownership a compile-time rule. This topic models an allocator, double free, use-after-free, a leak, RAII and reference counting in Python."
        ),
        "what": (
            "Memory is a pool of blocks. malloc takes a free block and returns an address; free returns it exactly once. After free the address dangles - reading or freeing it again is undefined behaviour in C and C++. RAII makes an object's destructor release what its constructor acquired, so scope exit (including exceptions) is the release point. Smart pointers encode ownership in the type: unique_ptr exclusive, shared_ptr reference-counted, weak_ptr observing. Rust moves ownership between bindings and drops at the end of the owner's scope, rejecting use-after-move and double-drop at compile time."
        ),
        "why": (
            "Almost every native bug class is here: leaks, double frees, use-after-free, and dangling references held by caches or callbacks. Knowing the ownership model tells you who must release, when, and what the failure looks like. GC languages trade double-free safety for retention bugs - a cache or listener still holds the object, so it is never collected - and the reasoning about lifetimes is the same."
        ),
        "where": [
            "File, socket and browser handles",
            "Caches and sessions that outlive a request",
            "Native interop and FFI buffers",
            "GPU and image memory",
            "Connection pools and background workers",
            "Any object with a close() or dispose()",
        ],
        "how": [
            "malloc pops a free block; free returns it to the list exactly once.",
            "Double free corrupts the allocator; use-after-free reads memory that may be reused.",
            "A leak is allocated but unreachable and never freed - the pointer is lost, not the block.",
            "RAII: acquire in the constructor, release in the destructor, scope exit is deterministic.",
            "unique_ptr expresses one owner; shared_ptr counts owners; weak_ptr observes without owning.",
            "Rust moves transfer ownership and invalidate the source; drop runs once at scope end.",
            "Interior mutability, unsafe and Rc cycles can still violate or leak - the compiler prevents the common cases, not every logical one.",
            "In Python, reference counting frees promptly and the cycle collector handles cycles; context managers are RAII.",
        ],
        "tradeoffs": [
            "Manual memory: fast and predictable but every mistake is undefined behaviour.",
            "Tracing GC: no double free, but pauses, overhead and logical leaks.",
            "Reference counting: prompt release and predictable, but cycles leak and the count is overhead (atomic for shared_ptr).",
            "RAII: deterministic cleanup, but destructors run during exceptions and at exit, and order matters.",
            "Shared ownership: convenient but obscures who frees; unique ownership plus borrowing is clearer.",
            "Pooling: reuse avoids churn but keeps memory high and hides leaks.",
        ],
        "architecture": [
            "allocator: free list, block metadata, live set",
            "owner: pointer plus validity; drop frees exactly once",
            "shared handle: control block with reference count plus the object",
            "Rust: ownership tree, moves, drop glue at scope end",
            "Python: per-object refcount plus cycle collector; context managers call close",
        ],
        "worked_example": (
            "Three blocks: allocate a and b - live {0, 1}, free list [2]. Moving a keeps address 0 but "
            "invalidates the source. A context-managed allocation at address 2 is freed even when an exception "
            "escapes, so the block returns to the free list. Deleting the owner of `leaked` does not free its "
            "block: the live set still contains it - a leak is a lost pointer, not a missing object. Freeing the "
            "moved address twice fails on the second free. A shared handle with count 2 stays live after one "
            "drop and is freed after the last."
        ),
        "skeleton": """class Memory:
    # TODO: a free list and a live set
    # TODO: malloc, free (reject double free), read (reject use-after-free)
    ...

class Owner:
    # TODO: acquire in __init__, release in drop()
    # TODO: move() invalidates the source
    # TODO: __enter__/__exit__ for RAII
    ...

# TODO: show a leak, a double free and reference counting
""",
        "implementation": """class Memory:
    def __init__(self, blocks):
        self.free_list = list(range(blocks))
        self.live = {}

    def malloc(self, tag):
        if not self.free_list:
            raise MemoryError("out of memory")
        address = self.free_list.pop(0)
        self.live[address] = tag
        return address

    def free(self, address):
        if address not in self.live:
            raise ValueError(f"double free or invalid pointer {address}")
        del self.live[address]
        self.free_list.append(address)

    def read(self, address):
        if address not in self.live:
            raise ValueError(f"use after free at {address}")
        return self.live[address]


class Owner:
    \"\"\"RAII: the owner frees exactly once, even when an exception escapes.\"\"\"

    def __init__(self, memory, tag):
        self.memory = memory
        self.address = memory.malloc(tag)
        self.valid = True

    def get(self):
        if not self.valid:
            raise ValueError("use after drop")
        return self.memory.read(self.address)

    def drop(self):
        if not self.valid:
            raise ValueError("double drop")
        self.memory.free(self.address)
        self.valid = False

    def move(self):
        \"\"\"Transfer ownership: the source is left unusable.\"\"\"
        moved = Owner.__new__(Owner)
        moved.memory, moved.address, moved.valid = self.memory, self.address, True
        self.valid = False
        return moved

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.drop()
        return False


memory = Memory(3)
a = Owner(memory, "a")
b = Owner(memory, "b")
print("after 2 allocations:", memory.live, "| free:", memory.free_list)

moved = a.move()
print("moved get:", moved.get())
try:
    a.get()
except ValueError as exc:
    print("source after move:", exc)
try:
    a.drop()
except ValueError as exc:
    print("source after move:", exc)

b.drop()
with Owner(memory, "scoped") as scoped:
    print("inside with:", scoped.get(), "| live:", memory.live)
print("after with:", memory.live, "| free:", memory.free_list)

try:
    with Owner(memory, "boom") as guarded:
        raise RuntimeError("work failed")
except RuntimeError as exc:
    print("caught:", exc)
print("released despite the error:", memory.live, "| free:", memory.free_list)

leaked = Owner(memory, "leaked")
print("before deleting the owner:", memory.live)
del leaked
print("after deleting the owner:", memory.live, "<- leaked")

try:
    memory.free(moved.address)
    memory.free(moved.address)
except ValueError as exc:
    print("double free:", exc)


class Shared:
    \"\"\"Reference counting: free when the last owner drops.\"\"\"

    def __init__(self, memory, tag):
        self.memory = memory
        self.address = memory.malloc(tag)
        self.count = 1

    def clone(self):
        self.count += 1
        return self

    def drop(self):
        self.count -= 1
        if self.count == 0:
            self.memory.free(self.address)


shared = Shared(Memory(1), "shared")
copy = shared.clone()
print("refcount:", shared.count)
copy.drop()
print("after one drop:", shared.count, "| still live:", shared.address in shared.memory.live)
shared.drop()
print("after last drop:", shared.memory.live)""",
        "line_notes": [
            "`malloc` pops a block from the free list - allocation is bookkeeping, not magic.",
            "`free` checks membership, which is why a double free is a clean error here; in C it is undefined behaviour.",
            "`move` copies the pointer and invalidates the source - no new block, no copy of the resource.",
            "`__exit__` runs on the exception path too; that is RAII's whole point.",
            "`del leaked` drops the Owner object, but the block in `Memory.live` survives - a leak is a lost pointer.",
            "`Shared.clone` increments the count; only the last `drop` frees.",
        ],
        "expected_output": """after 2 allocations: {0: 'a', 1: 'b'} | free: [2]
moved get: a
source after move: use after drop
source after move: double drop
inside with: scoped | live: {0: 'a', 2: 'scoped'}
after with: {0: 'a'} | free: [1, 2]
caught: work failed
released despite the error: {0: 'a'} | free: [2, 1]
before deleting the owner: {0: 'a', 2: 'leaked'}
after deleting the owner: {0: 'a', 2: 'leaked'} <- leaked
double free: double free or invalid pointer 0
refcount: 2
after one drop: 1 | still live: True
after last drop: {}
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A long-running worker's memory grows. First distinguish a leak from retention: take a heap "
            "snapshot (tracemalloc in Python, Valgrind or ASan in C++, pprof in Go, a heap dump in Java), sort "
            "by retained size, and look at what holds the objects - a global cache, a listener list, a session "
            "opened per request and never closed. Reproduce with a loop and print live blocks before and after. "
            "Fix the owner: close in finally or a context manager, bound the cache, use weak references, break "
            "reference cycles. Then verify the live count returns to baseline. Do not 'fix' it with "
            "gc.collect() or a restart - that hides the owner bug."
        ),
        "followups": [
            {
                "q": "What is the difference between a leak and a dangling pointer?",
                "a": "A leak is a block still allocated but unreachable - memory is wasted but nothing reads it. A dangling pointer is a reference to memory that was freed - using it is use-after-free, which can return garbage or corrupt another allocation. A leak wastes; a dangling pointer is undefined behaviour.",
            },
            {
                "q": "Why does Rust prevent double free at compile time?",
                "a": "Ownership: each value has one owner, moving transfers it and invalidates the source, and drop runs exactly once when the owner's scope ends. The borrow checker tracks uses, so freeing or using a moved value is a compile error. unsafe blocks and Rc/RefCell can bypass parts of it, which is why the guarantee is 'safe code', not 'all code'.",
            },
            {
                "q": "unique_ptr vs shared_ptr?",
                "a": "unique_ptr is exclusive ownership with no overhead beyond the pointer and is move-only - the default choice. shared_ptr is reference-counted (atomic increments), useful when lifetime is genuinely shared, but it hides ownership, costs a control block, and cycles leak. weak_ptr observes without owning and breaks cycles. Prefer unique ownership and borrow.",
            },
            {
                "q": "Can a garbage-collected language leak?",
                "a": "Yes, logically: the GC frees unreachable objects, not unwanted ones. Static collections, caches, event listeners, thread locals, unbounded queues and objects with finalizers keep things reachable forever. Python can also retain through reference cycles until the cycle collector runs, and C extensions can leak outside its view.",
            },
            {
                "q": "What does RAII guarantee, and what can still go wrong?",
                "a": "That release runs on every scope exit, including exceptions, as long as the object is constructed. It can still fail if a destructor throws (terminate in C++), if resources are held in raw pointers inside the object, if release has ordering dependencies on other objects, or if the object is leaked before its destructor can run. Ownership must be in the type, not a convention.",
            },
        ],
        "spoken_answer": (
            "Every allocation needs exactly one owner that frees it. In C and C++ that is manual: malloc and "
            "free paired once, and mistakes are undefined behaviour - leaks, double free, use-after-free. RAII "
            "makes scope exit the release point, and smart pointers encode ownership in the type: unique, "
            "shared, weak. Rust goes further and moves ownership between bindings, dropping once at scope end "
            "and rejecting use-after-move at compile time - though unsafe, interior mutability and Rc cycles "
            "can still leak. In GC languages the same reasoning appears as retention: a cache or listener "
            "keeps an object alive, which is a logical leak. I debug by measuring live objects and finding the "
            "owner, not by adding gc calls."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py:48-58 session_scope commits on success, rolls back on exception and closes in finally. Why is close in finally rather than after commit?",
                "a": "Because the session owns a pooled connection and must release it on every path - success, handled error, or exception. Committing does not close. The finally is the destructor of the RAII pattern; without it an exception would leave the connection checked out until garbage collection got around to the session. The rollback in except keeps the transaction contract explicit on top of the release.",
            },
            {
                "q": "app/coach/coding.py:216 creates a temp dir with mkdtemp and lines 289-290 remove it in `finally: shutil.rmtree(tmpdir, ignore_errors=True)`. What does that pair model, and why ignore_errors?",
                "a": "Allocate and release in a finally - the manual version of RAII, because the directory is a resource the child process may still be writing. ignore_errors is deliberate: on Windows a file can still be held by the subprocess, and raising in cleanup would mask the real run result. The leak is bounded (a temp dir), unlike a forgotten session or listener.",
            },
            {
                "q": "app/server.py:45-51 makes ServerThread a context manager that stops the thread in __exit__. What ownership rule does that enforce?",
                "a": "The running server exists only for the with block: acquisition starts it, release stops it even if the body raises. Callers cannot forget stop() on the error path. It is the same shape as C++ RAII - constructor acquires, destructor releases - implemented with Python's protocol.",
            },
            {
                "q": "app/apply/adapters/generic_form.py:157 opens playwright with `with sync_playwright() as p:`. What resources does that scope own?",
                "a": "The Playwright driver process and, inside it, the browser context and pages. The context manager shuts them down on exit; keeping a Page reference after the block is a dangling handle - using it fails or hangs. It is the reason browser automation code keeps the whole interaction inside one with block instead of returning objects out of it.",
            },
            {
                "q": "app/config.py:176 caches get_settings with lru_cache(maxsize=1). Is that a leak?",
                "a": "It is retention by design: one Settings object lives for the process, which is exactly what you want for immutable configuration. It becomes a test bug when an environment change is invisible because the cache still holds the old object - tests/test_integrations.py:134,145 call cache_clear around the monkeypatch. A cache is a leak with a policy: the lifetime is the process, and the invalidation point must be explicit.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then make the with block raise after allocating and confirm the block is "
            "still released. Then hold a second owner of the same address without the validity flag and "
            "reproduce a double free - explain why the runtime cannot always catch it in C."
        ),
        "common_errors": [
            "Freeing the same pointer twice.",
            "Using a pointer after free or after move.",
            "Losing the only pointer to an allocation (a leak).",
            "Assuming a GC means no lifetime bugs.",
            "Sharing ownership without deciding who frees.",
            "Holding a resource in a raw field so the destructor never runs.",
        ],
        "modifications": [
            "Add a `try_alloc` that returns None instead of raising and explain the null-check burden.",
            "Add weak references that do not keep a block alive and show the difference from clone.",
            "Create a reference cycle with two shared owners and show that the count never reaches zero.",
        ],
        "challenge": (
            "Implement a small arena allocator: allocate many objects from one block, free them all at once "
            "at scope end, and explain why that is both faster and safer for a request-scoped workload - and "
            "what it cannot do."
        ),
        "interview": [
            {"q": "What is the difference between a leak, a dangling pointer and a double free?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain unique_ptr, shared_ptr and weak_ptr.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How does Rust prevent use-after-free at compile time?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sys-rust-lifetimes": {
        "depth": "full",
        "intro": (
            "In one sentence: a lifetime is the compiler's proof that a reference never outlives what it points to, and annotations only relate input and output references - they never extend anything. This topic models scopes and references in Python to show elision, the shortest-input rule, dangling returns, borrowed structs and 'static."
        ),
        "what": (
            "Every reference has a lifetime: the region of code where it is valid. The compiler infers them, but a function signature that returns a reference derived from its inputs must say which input it borrows from: `fn longest<'a>(a: &'a str, b: &'a str) -> &'a str`. `'a` is not a new lifetime - it is a name for the intersection, the shortest of the actual lifetimes. Elision rules cover common cases: one input gets it, `&self` gets it, multiple inputs need an explicit annotation. Lifetimes are erased during code generation; they are a compile-time proof, not a runtime counter."
        ),
        "why": (
            "Without lifetimes the compiler would either reject every function returning a borrow or accept ones that return a reference to a local. Annotations let zero-copy APIs stay safe: parsers return slices of their input, structs hold borrowed config, iterators borrow their collection. They also document the dependency: a Parser<'a> cannot outlive its input. The common mistake is expecting annotations to make a value live longer - they only constrain what the compiler accepts."
        ),
        "where": [
            "Parsers returning slices of the input",
            "Structs holding borrowed configuration or rows",
            "Iterators that borrow a collection",
            "Zero-copy serialization and database row views",
            "Async futures borrowing across awaits",
            "Any long-lived cache that should not own the data",
        ],
        "how": [
            "Each reference has a region; usually inferred, so most code has no annotations.",
            "Elision: one input reference -> the output gets it; `&self` -> the output gets self's lifetime; multiple inputs -> annotate.",
            "`longest<'a>(a: &'a str, b: &'a str) -> &'a str`: the returned reference is valid for the shorter of the two.",
            "Annotations constrain, they do not extend: no annotation can keep a local alive after return.",
            "`struct Parser<'a> { input: &'a str }` ties the struct's usability to the input's scope.",
            "`'static` means valid for the whole program: literals, leaked values, or owned data with no borrows.",
            "Non-lexical lifetimes end a borrow at its last use, which is why some borrows compile that look too long.",
            "Returning a reference to a local is error[E0515]; moving to an owned type is the usual fix.",
        ],
        "tradeoffs": [
            "Zero-copy borrows are fast but infect signatures with lifetimes; owning copies are simple but allocate.",
            "'static for shared config is easy but hard to test and to replace at runtime.",
            "Structs with lifetimes avoid clones but make the API harder to store and to return.",
            "Explicit annotations document intent but can over-constrain callers if they tie unrelated inputs.",
            "NLL reduces annotations but error messages still point at the last use, which can be far from the cause.",
            "Interior mutability (RefCell, Mutex) relaxes the aliasing rule at runtime cost and possible panics.",
        ],
        "architecture": [
            "source: references with inferred regions",
            "borrow checker: region constraints - a borrow must outlive its uses, output bounded by inputs",
            "MIR borrow check, then codegen where lifetimes are erased",
            "drop scopes: values dropped at end of scope, in reverse declaration order",
        ],
        "worked_example": (
            "Two nested scopes: `longest` returns the value from the outer scope, but its proven lifetime is the "
            "inner one, because 'a is the minimum of the inputs. When the inner scope ends, using the result is "
            "rejected even though the referent is still alive - the proof is conservative on purpose. A "
            "function returning a reference to its local fails because the local dies at return. A Parser "
            "holding a borrow of the request is unusable after the request scope ends."
        ),
        "skeleton": """class Scope:
    # TODO: nested scopes with an alive flag and a depth
    ...

class Ref:
    # TODO: carry the referent and the proven scope
    # TODO: get() rejects if the scope or the value is gone
    ...

# TODO: longest: 'a is the shorter of the two inputs
# TODO: show a dangling return and a borrowed struct
""",
        "implementation": """class Scope:
    def __init__(self, name, parent=None):
        self.name = name
        self.parent = parent
        self.depth = 0 if parent is None else parent.depth + 1
        self.alive = True

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.alive = False
        return False

    def __repr__(self):
        return f"'{self.name}"


class Value:
    def __init__(self, name, scope):
        self.name = name
        self.scope = scope


class Ref:
    \"\"\"A &'a reference: valid only within the proven lifetime `scope`.\"\"\"

    def __init__(self, value, scope):
        self.value = value
        self.scope = scope

    def get(self):
        if not self.scope.alive:
            raise RuntimeError(f"reference outlives {self.scope}: dangling")
        if not self.value.scope.alive:
            raise RuntimeError(f"borrowed value {self.value.name!r} was dropped")
        return self.value.name


def longest(a, b):
    # fn longest<'a>(a: &'a str, b: &'a str) -> &'a str
    # 'a is the SHORTER of the two input lifetimes
    lifetime = a.scope if a.scope.depth >= b.scope.depth else b.scope
    chosen = a.value if len(a.get()) >= len(b.get()) else b.value
    return Ref(chosen, lifetime)


static = Scope("static")  # never closed

outer = Scope("outer", static)
with outer:
    outer_value = Value("outer-value", outer)
    with Scope("inner", outer) as inner:
        inner_value = Value("inner-value", inner)
        result = longest(Ref(outer_value, outer), Ref(inner_value, inner))
        print("inside both scopes:", result.get())
    try:
        print("after inner ends:", result.get())
    except RuntimeError as exc:
        print("rejected:", exc)


def dangling():
    local_scope = Scope("fn-body", static)
    with local_scope:
        local = Value("local", local_scope)
        return Ref(local, local_scope)  # error[E0515]


try:
    dangling().get()
except RuntimeError as exc:
    print("compile-style rejection:", exc)


def first(items):
    # fn first(s: &str) -> &str: one input lifetime, so the output gets it
    return Ref(items.value, items.scope)


live = Scope("live", static)
with live:
    live_value = Value("live-value", live)
    print("elided:", first(Ref(live_value, live)).get())

settings = Value("settings", static)
print("static:", Ref(settings, static).get())


class Parser:
    # struct Parser<'a> { input: &'a str }
    def __init__(self, input_ref):
        self.input = input_ref

    def first_word(self):
        return self.input.get().split("-")[0]


with Scope("request", static) as request_scope:
    request = Value("alpha-beta", request_scope)
    parser = Parser(Ref(request, request_scope))
    print("parser holds a borrow:", parser.first_word())

try:
    parser.first_word()
except RuntimeError as exc:
    print("parser outlived its input:", exc)

short = Scope("short", static)
with short:
    value = Value("short-lived", short)
    extended = Ref(value, short)
try:
    extended.get()
except RuntimeError as exc:
    print("annotations do not extend:", exc)""",
        "line_notes": [
            "`Scope.alive` models a region ending; a reference carries the region it was proven for.",
            "`Ref` stores the scope as well as the value: the lifetime is a proof about the borrow, not a property of the object.",
            "`longest` picks the deeper scope - 'a is the shorter of the two input lifetimes.",
            "`get` checks the scope before the value: a reference can be rejected even when its referent is still alive.",
            "`dangling` returns a reference tied to a scope that closes before the caller can use it - error[E0515].",
            "`Parser` holds a borrow, so the parser cannot outlive its input; the annotation documents that dependency.",
        ],
        "expected_output": """inside both scopes: outer-value
rejected: reference outlives 'inner: dangling
compile-style rejection: reference outlives 'fn-body: dangling
elided: live-value
static: settings
parser holds a borrow: alpha
parser outlived its input: reference outlives 'request: dangling
annotations do not extend: reference outlives 'short: dangling
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The compiler says 'borrowed value does not live long enough' and points at a struct that seems to "
            "own its data. Read the error from the bottom (the borrow's last use) up to where the value is "
            "dropped. Check, in order: is a field holding a borrow declared before the owner, so it is dropped "
            "first (fields drop in declaration order)? Is a temporary (a lock guard, an iterator, a `&String` "
            "from a `with` block) held across a return? Does the signature promise 'static or tie the output to "
            "the wrong input? Fixes are structural: reorder fields or bind the owner earlier, return an owned "
            "value, take the borrow as a parameter, split the function, or use a guard carefully. Do not slap "
            "'static on it or leak the value - that turns a compile error into a runtime leak."
        ),
        "followups": [
            {
                "q": "Are lifetimes runtime checks?",
                "a": "No - they are purely compile-time region analysis, erased before code generation. There is no counter or tag on a reference at runtime. That is why they cost nothing, and why they cannot make anything live longer: they only prove what the borrow checker accepts.",
            },
            {
                "q": "What are the elision rules?",
                "a": "Each input reference gets its own lifetime. If there is exactly one input reference, the output gets that lifetime. If there are several inputs but one is `&self` or `&mut self`, the output gets self's lifetime. Otherwise the output must be annotated. Elision is convenience, not magic - the explicit form is always available.",
            },
            {
                "q": "What does 'static mean, exactly?",
                "a": "That the reference is valid for the whole program: string literals, leaked allocations, or data with no borrows. For a type bound, `T: 'static` means T contains no short-lived borrows - an owned String qualifies even though it is dropped before the program ends. It is about what the value could outlive, not that it is eternal.",
            },
            {
                "q": "Why does longest return the shorter lifetime even when it returns the first argument?",
                "a": "Because the signature promises `'a` for both inputs, so `'a` is their intersection, and the compiler does not know which branch runs. The caller sees one bound for the result, so the proof must hold in the worst case. You can give the result a longer lifetime only by changing the signature - for example returning the first input's lifetime with a different function - or by returning an owned value.",
            },
            {
                "q": "When do you stop fighting lifetimes and own the data?",
                "a": "When the borrow infects many structs and signatures, at an API boundary that callers will store, when the data is small, or when the value must outlive its source. `to_owned()` or `clone()` is honest and often the right engineering trade-off; measure before optimising the copy away. Lifetimes are a zero-copy tool, not a goal.",
            },
        ],
        "spoken_answer": (
            "Lifetimes are the compiler's proof that a reference never outlives its referent. They are usually "
            "inferred; you annotate when a function returns a reference derived from several inputs, as in "
            "longest - and 'a is the shorter of the actual lifetimes, so the result is conservative even if you "
            "return the longer-lived argument. Annotations never extend a value's life: returning a reference "
            "to a local is an error, not a hint. Elision covers one input and self methods. Structs that hold "
            "borrows carry the lifetime, so they cannot outlive their source. 'static means the whole program, "
            "or a type with no short borrows. When the borrow infects too much, owning the data is a valid "
            "trade-off."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py:48-58 yields a session inside session_scope and closes it in finally; get_session at lines 61-68 is the FastAPI dependency version. What is the lifetime of the yielded session?",
                "a": "Exactly the with block or the request: the generator is resumed at exit, commits or rolls back, then closes. After that the session's identity map is cleared and loaded objects are detached - a lazy attribute access can raise DetachedInstanceError, which is the Python analogue of using a borrow after its scope. The session object itself can start a new transaction if used again, which hides the bug instead of raising, so the discipline is the point.",
            },
            {
                "q": "app/api/main.py:27-35's lifespan creates settings, ensures dirs, initialises the DB and syncs sources before `yield`, then shuts down after. Which values are 'static-like and which are request-scoped?",
                "a": "The settings, engine and app state created before yield live for the whole application - 'static-like, shared by every request. Anything created inside a request handler must not be stored there, or it becomes shared mutable state with a lifetime longer than intended. The yield is the lifetime boundary that makes startup and shutdown symmetric.",
            },
            {
                "q": "app/server.py:45-51 uses `with ServerThread(...) as server:`. How is that a borrow?",
                "a": "The running server is available only inside the block; __exit__ stops the thread. Storing the ServerThread object outside the block is fine, but the running resource is not - calling an endpoint after stop is the dangling-reference analogue. The context manager encodes the rule instead of documenting it.",
            },
            {
                "q": "app/apply/adapters/generic_form.py:157 does `with sync_playwright() as p:`. What would a Rust programmer say about returning a Page out of that block?",
                "a": "That it borrows from a value that is dropped at the end of the block - the driver process is torn down, so the Page handle is dangling. In Rust that is error[E0515] at compile time; in Python it fails at runtime when the page is used. The with block is the scope, and the resource's lifetime is bound to it.",
            },
            {
                "q": "app/config.py:176 marks get_settings with lru_cache(maxsize=1), and tests/test_integrations.py:134,145 clear it around a monkeypatched environment. What lifetime does the cached Settings have?",
                "a": "Process lifetime - effectively 'static. That is why it must be cleared when the environment changes: the cache outlives the test's expectations. It is the same reason a `'static` config in Rust is hard to replace at runtime; the fix is an explicit invalidation point (cache_clear) rather than assuming the value is fresh.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then make `longest` return the inner value instead of the outer one and "
            "confirm the result is still rejected after the inner scope: the lifetime is the minimum, not the "
            "chosen value's. Then give `longest` a single-input signature and see the annotation disappear."
        ),
        "common_errors": [
            "Believing annotations extend a value's life.",
            "Returning a reference to a local.",
            "Storing a borrow in a struct that outlives the source.",
            "Tying unrelated inputs to one lifetime and over-constraining callers.",
            "Adding 'static to silence the borrow checker.",
            "Ignoring field drop order in structs that both own and borrow.",
        ],
        "modifications": [
            "Add a function returning the first of two inputs with its own lifetime and compare the callers.",
            "Make Parser own a String instead of borrowing and compare the API complexity.",
            "Add a RefCell-style runtime check and show what panic replaces the compile error.",
        ],
        "challenge": (
            "Write a tokenizer that returns slices of its input with an explicit lifetime, then a second "
            "version that owns the tokens. Compare what each can be stored in, and when the copy is worth it."
        ),
        "interview": [
            {"q": "What problem do lifetimes solve, and when do you need to annotate?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What does 'static mean for a reference and for a type parameter?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does a struct holding a reference need a lifetime parameter?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
