"""Deep-topic batch AE: Python language and engineering topics.

These blueprints are merged into ``DEEP_BLUEPRINTS`` by ``deep_topics`` when
the package is imported. Nothing here imports the application at import time.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    # ------------------------------------------------------------------ operators
    "python-operators": {
        "depth": "full",
        "intro": (
            "In one sentence: an expression is a tree of operators, and precedence, "
            "associativity and short-circuiting decide which operands are evaluated and "
            "what type comes back. This lesson goes past the operator table: the evaluation "
            "mechanism, the traps, working code, a real bug and the follow-ups."
        ),
        "what": (
            "An operator is a function with syntax: it combines operands into a new value. "
            "Each operator has a precedence level and an associativity, so `1 + 2 * 3` parses "
            "as `1 + (2 * 3)`. Python's operators also have specific return types: `/` always "
            "returns float, `//` floors, `and`/`or` return one of their operands, comparisons "
            "can chain, `is` compares identity while `==` compares value, and bitwise "
            "operators treat integers as bit sets."
        ),
        "why": (
            "Most subtle bugs are not wrong algorithms but wrong expressions: an `or` that is "
            "always truthy, a `//` that truncates where the code needed floor, an `is` that "
            "passes only because CPython interns small strings, a mask check without "
            "parentheses. Reading an expression correctly is the prerequisite for debugging "
            "it, and interviewers use these small cases to see whether you understand the "
            "language or only its common shape."
        ),
        "where": [
            "Guard clauses and defaults, such as `value = cache.get(key) or default`",
            "Permission and feature masks, such as `role & ADMIN`",
            "Range checks, such as `0 <= index < len(items)`",
            "Numeric normalisation, where `//` and `%` must agree (`divmod`)",
            "Identity checks against None, True, False and private sentinels",
            "Boolean filters built from comparisons and `and`/`or`",
        ],
        "how": [
            "Python's precedence, highest to lowest: `**`; unary `+ - ~`; `* / // %`; `+ -`; shifts; `&`; `^`; `|`; comparisons (`in`, `is`, `<`, `==`); `not`; `and`; `or`.",
            "`and` and `or` evaluate left to right and stop at the first operand that decides the result - they return that operand, not a bool.",
            "`/` always returns float; `//` floors toward negative infinity; `%` has the divisor's sign: `-7 // 2 == -4`, `-7 % 2 == 1`.",
            "Chained comparisons such as `0 < x < 10` are the `and` of adjacent comparisons, with the shared middle operand evaluated once.",
            "`==` calls `__eq__` and compares value; `is` compares object identity. Interning can make `is` look correct by accident.",
            "Bitwise operators work on the binary representation of ints: `|` sets bits, `&` tests them, `^` toggles them.",
            "Parentheses override precedence and document intent; when two operators disagree in your head, add them.",
        ],
        "tradeoffs": [
            "Idiomatic one-liners (`x or default`) are short but treat every falsy value - 0, '', [] - as missing.",
            "`is` is fast and exact for singletons, but wrong for values; `==` is correct for values but calls user code.",
            "Bit masks are compact and fast, but less readable than a set once there are many flags.",
            "Chained comparisons read like maths, but a side effect in the middle operand is easy to miss.",
            "Float equality is quick to write and usually wrong; tolerance comparisons cost a helper but handle rounding.",
            "Operator overloading makes `+` expressive, but it can hide cost: string `+` in a loop is not O(1).",
        ],
        "architecture": [
            "expression -> parser applies precedence and associativity -> evaluation tree",
            "short-circuit: `and`/`or` skip the right subtree once the left decides",
            "comparison chain -> adjacent comparisons joined by `and`, middle evaluated once",
            "identity vs equality: object id vs `__eq__`",
            "bit mask: an int viewed as a set of flags",
        ],
        "worked_example": (
            "`-7 // 2` is -4 because -3.5 floors to -4, and `-7 % 2` is 1 because "
            "-7 = 2 * (-4) + 1. `0 or 'fallback'` returns 'fallback' (0 is falsy), "
            "`'left' and 'right'` returns 'right', and `[] or None` returns None. "
            "`checked(0) and checked(1)` calls only the left side: it returns the falsy 0, "
            "so the printed value is 0 and calls is [0]. With `checked(1) and checked(2)` "
            "both run and calls is [1, 2]. `[1, 2] == [1, 2]` is True by value, but `is` is "
            "False because they are two distinct objects; an alias is identical. "
            "role = 1 | 2 = 3, so `3 & 2` is 2 (truthy) and `3 & 4` is 0 (falsy). Finally "
            "`1 + 2 * 3 ** 2` is 19: `**` first (9), then `*` (18), then `+`."
        ),
        "skeleton": """calls = []


def checked(value):
    calls.append(value)
    return value


# TODO: print floor division and the sign of %
# TODO: print what and/or return for falsy and truthy operands
# TODO: print checked(0) and checked(1) and read the calls list
# TODO: chain a comparison
# TODO: compare == with is for two equal lists
# TODO: build a permission mask with | and test it with &
""",
        "implementation": """calls = []


def checked(value):
    calls.append(value)
    return value


print("floor:", -7 // 2, -7 % 2, divmod(-7, 2))
print("float:", 7 / 2, type(7 / 2).__name__)
print("operands:", 0 or "fallback", "left" and "right", [] or None)

print("guard:", checked(0) and checked(1), "calls:", calls)
calls.clear()
print("guard:", checked(1) and checked(2), "calls:", calls)

x = 5
print("chained:", 0 < x < 10)
print("identity:", [1, 2] == [1, 2], [1, 2] is [1, 2])

alias = [1, 2]
same = alias
print("alias:", alias is same, alias == same)

READ, WRITE, ADMIN = 1, 2, 4
role = READ | WRITE
print("mask:", role, bool(role & WRITE), bool(role & ADMIN))
print("precedence:", 1 + 2 * 3 ** 2, (1 + 2) * 3 ** 2)
print("membership:", "b" in "abc", 3 in [1, 2, 3])""",
        "line_notes": [
            "`-7 // 2` is floor division: -4, not -3, because -3.5 floors to -4.",
            "`-7 % 2` is 1: Python's remainder follows the divisor's sign, so `divmod` stays consistent.",
            "`0 or 'fallback'` returns the second operand because 0 is falsy; `and` returns the first falsy operand or the last one.",
            "`checked(0) and checked(1)` calls checked(0), gets a falsy 0 and never evaluates the right side.",
            "`[1, 2] == [1, 2]` is True but `is` is False: equality compares contents, identity compares objects.",
        ],
        "expected_output": """floor: -4 1 (-4, 1)
float: 3.5 float
operands: fallback right None
guard: 0 calls: [0]
guard: 2 calls: [1, 2]
chained: True
identity: True False
alias: True True
mask: 3 True False
precedence: 19 27
membership: True True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dashboard filter `if job.status == 'open' or 'pending':` shows every job, "
            "including rejected ones. The expression is not 'status is open or pending'; it is "
            "'(status == open) or pending', and the non-empty string 'pending' is truthy, so "
            "the condition is always true. Diagnose it by printing the pieces separately - "
            "`print(job.status == 'open', 'pending')` - or by simplifying the condition in a "
            "REPL before touching the data. Fix it with `job.status in {'open', 'pending'}`, "
            "which also scales to a third status, and add a regression test with one row per "
            "status, including one that must be excluded. A cousin of this bug is using `is` "
            "for string equality: it passes in tests because CPython interns literals and "
            "fails on strings built at runtime. Use `==` for values and `is` only for None, "
            "True, False and sentinels."
        ),
        "followups": [
            {
                "q": "Why do `and` and `or` return an operand instead of True/False?",
                "a": "Because they return the value that decided the result: `and` returns the first falsy operand or the last one; `or` returns the first truthy operand or the last one. That is what makes `name or 'anonymous'` and `config.get(key) or default` work. Call `bool()` when you actually need a bool.",
            },
            {
                "q": "Why is `-7 // 2` -4 while `int(-7 / 2)` is -3?",
                "a": "`//` floors toward negative infinity, while converting a float to int truncates toward zero. -3.5 floors to -4 and truncates to -3. `%` follows the same rule: `-7 % 2` is 1 because -7 = 2 * -4 + 1, so the remainder has the divisor's sign.",
            },
            {
                "q": "When is `is` the right operator?",
                "a": "For identity against singletons and sentinels: `x is None`, `flag is True`, `value is _MISSING`. Never for numbers or strings you mean to compare by value, even when interning makes it appear to work - that behaviour is an implementation detail, not a guarantee.",
            },
            {
                "q": "How does a chained comparison evaluate?",
                "a": "`0 < x < 10` is equivalent to `0 < x and x < 10`, except `x` is evaluated once. Each comparison runs left to right and the chain stops at the first false one, so in `a() < b() < c()`, b() is evaluated once and c() is skipped when the first comparison is false.",
            },
            {
                "q": "What precedence mistake do you see most often?",
                "a": "Mixing bitwise and boolean operators. `role & ADMIN or role & WRITE` is fine because `&` binds tighter than `or`, but `role & (ADMIN or WRITE)` checks only ADMIN, because `ADMIN or WRITE` evaluates to ADMIN. Also `not a is b` parses as `not (a is b)`. Parenthesise the intent.",
            },
        ],
        "spoken_answer": (
            "Operators are functions with syntax, and Python fixes their precedence and "
            "associativity, so an expression is really a tree. The traps come from the return "
            "values: `/` is always float, `//` floors and `%` follows the divisor's sign, "
            "`and`/`or` return an operand and short-circuit, comparisons chain, `is` is identity "
            "while `==` is value. I use short-circuiting deliberately for guards and defaults, "
            "and I parenthesise whenever bitwise operators mix with comparisons or boolean "
            "logic. In review I look for `x == 1 or 2`, `is` on strings, and mask checks "
            "without parentheses, because those are almost always bugs rather than style."
        ),
        "project_drill": [
            {
                "q": "app/apply/policy.py does `any(host == d or host.endswith('.' + d) ...)`. Why not simply `d in host`?",
                "a": "Because a substring test would accept `evil-indeed.com` for the authorised domain `indeed.com`. The `or` combines two exact relations: equal host, or a true subdomain ending with a dot before the domain. `any()` then short-circuits on the first match.",
            },
            {
                "q": "app/apply/policy.py sets `threshold = min_score or settings.min_autosubmit_score`. What is the bug hidden in that `or`?",
                "a": "`or` treats every falsy value as missing, so a caller passing `min_score=0` - meaning allow anything - silently gets the 85 default. The correct check is `min_score if min_score is not None else settings.min_autosubmit_score`. This is the `x or default` trap in production code.",
            },
            {
                "q": "app/domain/eligibility.py `finalise` checks FAIL, then insufficient, then a blocking UNKNOWN. Why does order matter?",
                "a": "Because the first matching `any(...)` branch decides the verdict. A hard FAIL must outweigh an UNKNOWN, and an UNKNOWN with `blocking=False` must not stop an ELIGIBLE verdict. Inside the last check, `and` short-circuits, so `c.get('blocking', True)` is only evaluated for UNKNOWN rows.",
            },
            {
                "q": "app/domain/requirements.py `split_required_preferred` uses `any(preferred) and not any(required)`. Why `and not` rather than `or`?",
                "a": "A sentence that mentions both 'preferred' and 'required' must stay in the required bucket; `and not` enforces that. Using `or` would send it to preferred and could turn a hard requirement into a soft one.",
            },
            {
                "q": "app/coach/gaps.py `_plausible_skill` starts with `if not name or name.count('(') != name.count(')') or name.rstrip().endswith('('):`. How does `not` bind here?",
                "a": "`not` binds to `name` only, not to the whole `or` chain: the expression is `(not name) or (unbalanced) or (ends with open paren)`. That is the intent - reject an empty name or an obviously truncated fragment - but it is exactly the kind of expression where adding parentheses makes the reading unambiguous.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change `checked(0)` to `checked(1)` and "
            "predict the calls list before running. Then change `[] or None` to `[] or 'empty'` "
            "and explain both results."
        ),
        "common_errors": [
            "Expecting `and`/`or` to return True or False.",
            "Using `is` for integer or string equality.",
            "Assuming `//` truncates toward zero.",
            "Writing `if x == 1 or 2:` and getting an always-true condition.",
            "Mixing `&` with `==` or `and` without parentheses.",
            "Comparing floats with `==` after arithmetic.",
        ],
        "modifications": [
            "Replace the two `checked(...)` guards with `or` and explain the different call counts.",
            "Change the mask test to `role & (WRITE | ADMIN)` and compare it with the unparenthesised version.",
            "Print `not role & ADMIN` and `not (role & ADMIN)`, then explain why they agree while `not role and ADMIN` is different.",
            "Compare `-7 / 2`, `-7 // 2` and `int(-7 / 2)`.",
        ],
        "challenge": (
            "Write `parse_range(text)` that turns '1-5' or '7' into a list of ints, using `//` "
            "and `%` for validation, `or` for a default, and explicit parentheses. Cover '', "
            "'5-3' and 'a-b' with tests, then explain the precedence in every expression you "
            "wrote."
        ),
        "interview": [
            {"q": "What is the difference between == and is?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does -7 // 2 equal -4?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What do and/or return, and why does it matter?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------- encapsulation/abstraction
    "python-encapsulation-abstraction": {
        "depth": "full",
        "intro": (
            "In one sentence: encapsulation keeps an object's invariants true by routing every "
            "change through code that can check them, and abstraction exposes the behaviour "
            "callers need while hiding how it is stored. This lesson shows convention versus "
            "mangling, properties as validated attributes, copies versus live state, and "
            "abstract interfaces."
        ),
        "what": (
            "Encapsulation bundles state with the methods that maintain it and discourages "
            "direct access from outside. Abstraction hides implementation behind a stable "
            "interface. Python has no access modifiers: it uses naming conventions (`_x`), "
            "name mangling (`__x`), the `@property` descriptor, and abstract base classes or "
            "protocols to express the same ideas."
        ),
        "why": (
            "Invariants are the real goal: a balance that is never negative, a history that "
            "cannot be forged, a configuration path derived from one root. If every caller can "
            "write the attribute directly, every caller must remember the rules. Abstraction "
            "adds a second benefit: the caller depends on `send()`, not on email, so a fake or "
            "a second implementation drops in without touching the caller."
        ),
        "where": [
            "Domain entities with rules, such as an account or a temperature",
            "Settings objects with derived paths",
            "Repository and service interfaces with fakes in tests",
            "Provider clients hiding one vendor's API behind a common shape",
            "Validated request and response models",
            "Context managers hiding resource lifecycles",
        ],
        "how": [
            "A single underscore is a convention: 'internal, do not touch'. Nothing enforces it.",
            "A double underscore is name mangling at class definition time: `__secret` becomes `_Vault__secret`, which prevents accidental subclass clashes, not access.",
            "`@property` is a descriptor: attribute syntax calls the getter, and an optional setter validates writes.",
            "A setter or method is the only write path, so validation cannot be bypassed by accident.",
            "A computed property derives from one source of truth instead of storing a second copy that can drift.",
            "Returning a copy or an immutable view keeps an internal collection from being mutated by callers.",
            "An abstract base class declares the contract; instantiation fails until every abstract method exists.",
            "Depend on the interface and inject the implementation, so tests can swap a fake.",
        ],
        "tradeoffs": [
            "Property vs public attribute: validation and lazy computation vs indirection and surprise.",
            "`_x` vs `__x`: simple and readable vs subclass-safe but harder to debug and test.",
            "ABC vs Protocol: explicit inheritance and isinstance vs structural typing with no coupling.",
            "Copy vs live view: safety vs allocation; a read-only view can offer both.",
            "Abstraction layers: testability vs indirection; an interface with one implementation is often speculative.",
            "Getters and setters for every field are ceremony; expose behaviour instead of data.",
        ],
        "architecture": [
            "object -> private state + public methods that preserve invariants",
            "property -> descriptor protocol -> getter/setter",
            "name mangling -> class creation rewrites `__name` to `_Class__name`",
            "ABC -> metaclass blocks instantiation until abstract methods are implemented",
            "dependency direction: caller -> interface <- implementation",
        ],
        "worked_example": (
            "`Account('Asha', 100)` deposits 50 and withdraws 30, ending at balance 120 with a "
            "history tuple of two entries. `withdraw(1000)` raises before changing anything, so "
            "the invariant 'never negative' holds. `history` builds a new tuple on every read, "
            "so `external += ('tampered',)` rebinds the local name and the account still reports "
            "two entries. The Vault shows `_Vault__secret` in `vars(vault)` - reachable, "
            "therefore not private. `NotifierList` is the abstraction: the caller sends a "
            "message, the list decides the fan-out, and `Notifier()` itself fails with TypeError "
            "because `send` is abstract."
        ),
        "skeleton": """from abc import ABC, abstractmethod


class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        # TODO: store balance and history as internal state

    @property
    def balance(self):
        ...  # TODO

    @property
    def history(self):
        ...  # TODO: return a copy

    def deposit(self, amount):
        ...  # TODO: validate, mutate, record

    def withdraw(self, amount):
        ...  # TODO: validate the invariant


# TODO: show that __secret is only name-mangled
# TODO: define an ABC with an abstract send() and a composite implementation
""",
        "implementation": """from abc import ABC, abstractmethod


class Account:
    def __init__(self, owner, balance=0):
        self.owner = owner
        self._balance = balance
        self._history = []

    @property
    def balance(self):
        return self._balance

    @property
    def history(self):
        return tuple(self._history)          # a copy: callers cannot mutate state

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self._balance += amount
        self._history.append(("deposit", amount))

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("withdrawal must be positive")
        if amount > self._balance:
            raise ValueError("insufficient funds")
        self._balance -= amount
        self._history.append(("withdraw", amount))


account = Account("Asha", 100)
account.deposit(50)
account.withdraw(30)
print(account.balance, account.history)

try:
    account.withdraw(1000)
except ValueError as error:
    print("rejected:", error)

external = account.history
external += ("tampered",)                 # rebinds the local tuple only
print(external)
print(account.history, account.balance)


class Vault:
    def __init__(self):
        self.__secret = 42


vault = Vault()
print("mangled:", list(vars(vault)))
print("still reachable:", vault._Vault__secret)


class Notifier(ABC):
    @abstractmethod
    def send(self, message):
        ...


class EmailNotifier(Notifier):
    def send(self, message):
        return f"email: {message}"


class NotifierList(Notifier):
    def __init__(self, notifiers):
        self._notifiers = notifiers

    def send(self, message):
        return [notifier.send(message) for notifier in self._notifiers]


print(NotifierList([EmailNotifier()]).send("hello"))
try:
    Notifier()
except TypeError as error:
    print("abstract:", "abstract" in str(error))""",
        "line_notes": [
            "`_balance` is a convention, not a lock: a caller can still assign to it.",
            "The history getter returns a tuple, so callers cannot mutate the internal list.",
            "Deposit and withdraw validate before changing state, so the object is never left inconsistent.",
            "`__secret` is stored as `_Vault__secret`: mangling prevents accidental subclass clashes, not access.",
            "`@abstractmethod` makes the contract explicit: `Notifier()` raises TypeError until `send` exists.",
        ],
        "expected_output": """120 (('deposit', 50), ('withdraw', 30))
rejected: insufficient funds
(('deposit', 50), ('withdraw', 30), 'tampered')
(('deposit', 50), ('withdraw', 30)) 120
mangled: ['_Vault__secret']
still reachable: 42
['email: hello']
abstract: True""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A ticket says balances went negative in the dashboard. Reproduce it before "
            "changing anything: another module may be writing `account._balance = -5`, or a "
            "getter may have returned the live history list which a caller then cleared. "
            "Diagnose by finding every write to the attribute (grep for `_balance`), printing "
            "id() and value before and after the suspicious call, and writing a failing "
            "invariant test (`assert account.balance >= 0`). The fix is not a bigger check in "
            "the caller; it is making the write path private in practice: validate in the "
            "setter or method, return copies or immutable views, and treat direct `_attribute` "
            "access as a review comment. Double underscore does not save you either - "
            "`_Vault__secret` is one getattr away."
        ),
        "followups": [
            {
                "q": "Does a leading underscore actually enforce privacy?",
                "a": "No. It is a convention that tells readers and linters 'internal'. Python does not block the access, and tests or debugging often need it. The enforcement is social, plus name mangling for double underscores.",
            },
            {
                "q": "Is `__x` private then?",
                "a": "No. It is mangled to `_Class__x`, still reachable by that name. Mangling exists so a subclass cannot accidentally override a parent's attribute. It is a naming tool, not a security boundary.",
            },
            {
                "q": "Property or explicit get_x()/set_x() methods?",
                "a": "Properties when it should look like an attribute: validation, lazy computation, or a derived value. Explicit methods when the work is expensive or has side effects the name should reveal. Do not wrap every trivial field - that is ceremony, not encapsulation.",
            },
            {
                "q": "When does abstraction hurt?",
                "a": "When the interface leaks its implementation, when there is one implementation and no test seam, or when a layer only forwards calls. Abstraction should remove a real dependency or hide a real decision; otherwise it just adds indirection to debug through.",
            },
            {
                "q": "How do you protect a mutable attribute?",
                "a": "Return a copy or an immutable view (tuple, frozenset, MappingProxyType), validate in the setter, or expose behaviour instead of the data. For value objects, make the object immutable and return new instances from operations.",
            },
        ],
        "spoken_answer": (
            "Encapsulation is about invariants, not secrecy: the object owns its state and "
            "every change goes through code that can validate it. Python expresses that with "
            "conventions - a single underscore - with properties that turn attribute access "
            "into a getter and an optional setter, and with mangling for double underscores, "
            "which is about avoiding subclass collisions, not privacy. Abstraction is the other "
            "half: expose a small interface and hide the implementation, so a caller depends "
            "on send() rather than on email. I use an ABC or a Protocol for the contract, "
            "inject the implementation, and return copies of internal collections. I avoid "
            "wrapping every field in a property; I expose behaviour and keep the invariant in "
            "one place."
        ),
        "project_drill": [
            {
                "q": "app/domain/requirements.py gives Field a `disclosed` property instead of checking `status == 'disclosed'` everywhere. What does the property buy?",
                "a": "One definition of what 'disclosed' means, a readable call site (`field.disclosed`), and a single place to change if the representation changes. Scattered string comparisons drift - one typo and a field silently reads as not disclosed.",
            },
            {
                "q": "Requirements.as_dict spells out every field and converts dates to isoformat. Why not return `self.__dict__`?",
                "a": "`__dict__` exposes internal attribute names and non-JSON values such as datetime. The explicit method defines a stable public shape: callers can serialise it, internal fields can be added without leaking, and dates are handled deliberately.",
            },
            {
                "q": "In app/domain/eligibility.py, callers call EligibilityResult.add() and then finalise() decides the verdict. Why not let each check set the verdict directly?",
                "a": "Because then the verdict depends on the last check that ran, and the priority between a hard FAIL, an UNKNOWN and an insufficient-information result would be duplicated in every check. `finalise` keeps one invariant and one priority order, and each check stays independent and testable.",
            },
            {
                "q": "app/config.py derives db_path, documents_dir and logs_dir from data_dir with properties. Why not store each path as its own field?",
                "a": "Single source of truth. Moving JOB_AGENT_DATA_DIR then moves everything consistently; separate fields could drift or disagree. A property recomputes cheaply and cannot go stale.",
            },
            {
                "q": "app/db/base.py wraps yield/commit/rollback/close in `session_scope`, and repeats the shape in `get_session`. What abstraction is that?",
                "a": "The transaction lifecycle hidden behind a context manager (and a FastAPI generator dependency). Callers cannot forget to roll back on an exception or close the session; the resource protocol is written once. `get_session` repeats it because FastAPI needs a generator that yields, while scripts use `with session_scope()`.",
            },
        ],
        "exercise": (
            "Run it. Then change `history` to return `self._history` and re-run: which lines "
            "change? Then add a `@balance.setter` that rejects negative values and try "
            "`account.balance = -1`."
        ),
        "common_errors": [
            "Believing `__` means private.",
            "Returning the internal list or dict from a getter.",
            "Validating only in `__init__` and not on later writes.",
            "Adding a property getter without a setter, then assigning to it.",
            "Subclassing an ABC without implementing every abstract method.",
            "Building an abstraction that leaks the implementation anyway.",
        ],
        "modifications": [
            "Make `history` return the live list and explain the difference with the tuple version.",
            "Add a balance setter with validation and test both the accepted and rejected paths.",
            "Replace the ABC with a Protocol and note what changes: no TypeError at instantiation, only static checking.",
            "Add a second notifier and a NotifierList with both; observe the fan-out order.",
        ],
        "challenge": (
            "Build a Money value object: immutable, validated on construction, with add and "
            "subtract returning new instances and a read-only breakdown property. Write tests "
            "proving the original is never mutated and that mismatched currencies are rejected."
        ),
        "interview": [
            {"q": "Is Python's underscore private? Explain mangling.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When do you use a property instead of an attribute?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "ABC versus Protocol - what is the trade-off?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # --------------------------------------------------------------- file handling
    "python-file-handling": {
        "depth": "full",
        "intro": (
            "In one sentence: a file is a stream with a position, an encoding and a lifetime, "
            "and every file bug is one of those three - wrong bytes decoded, wrong position "
            "read, or a handle kept open. This lesson covers context managers, explicit "
            "encodings, pathlib, streaming and atomic writes."
        ),
        "what": (
            "A file object is a buffered stream over an OS file descriptor. In text mode it "
            "decodes bytes with an encoding, handles newline translation and reads/writes str; "
            "in binary mode it deals in bytes. pathlib models paths as objects: pure paths do "
            "no I/O, concrete Paths do. A context manager guarantees cleanup even on error."
        ),
        "why": (
            "Omitting `encoding='utf-8'` makes behaviour depend on the platform locale - "
            "cp1252 on a typical Windows machine - so the same code reads one file correctly "
            "and another incorrectly. `read()` on a large file is a memory decision. A handle "
            "left open locks the file on Windows and the next run fails with PermissionError. "
            "These are boring bugs that cost hours in production."
        ),
        "where": [
            "Loading YAML configuration",
            "Streaming PDF-derived text into chunks for embedding",
            "CSV import and export",
            "Writing daily reports and generated lesson files",
            "Saving OAuth tokens atomically",
            "Serving uploaded documents through an allowlist",
        ],
        "how": [
            "`open(path, mode, encoding=...)` returns a file object; `with` calls `__enter__`/`__exit__` and closes it even when the block raises.",
            "Text mode is bytes plus a decoder plus newline translation; pass `newline=''` when the csv module should own line endings.",
            "The stream has a position: after writing it is at the end, so `seek(0)` before reading back.",
            "Iteration reads lazily, line by line; `read()` pulls the whole remainder into memory.",
            "`pathlib.Path` supports `/` joining, `.parent`, `.suffix`, `.stem`, `.name`, and `.read_text`/`.write_text`.",
            "Atomic writes: write a temporary file in the same directory, flush (and fsync if durability matters), then `os.replace(tmp, target)`.",
            "For downloads, validate the requested name against an allowlist instead of joining user input into a path.",
        ],
        "tradeoffs": [
            "`read()` is one line but loads the whole file; iteration is lazy but line-oriented.",
            "Explicit encoding is a few characters and removes platform dependence.",
            "Text mode is convenient; binary mode is required for PDFs and images and avoids premature decoding.",
            "Atomic replace costs a temporary file and a rename, but never leaves a half-written target.",
            "Line iteration is simple; chunked reads give control for binary or huge records.",
            "pathlib is cleaner; os.path is still common in legacy code and some APIs.",
        ],
        "architecture": [
            "path (pure string operations) -> open -> file object (buffer) -> text wrapper (decoder) -> your loop",
            "context manager protocol: setup, block, teardown on every exit path",
            "csv: line iterator -> row parser -> dicts of strings",
            "atomic write: target directory -> temp file -> replace",
        ],
        "worked_example": (
            "`StringIO(raw)` is a file object over a string. `csv.DictReader` consumes it and "
            "returns one dict per line, with every value a string - '95', not 95. Leaving the "
            "`with` block closes the buffer, so `closed` is True. "
            "`PurePosixPath('data/raw/sales.csv')` splits into name sales.csv, stem sales, "
            "suffix .csv and parent data/raw, and `/` joins segments. Iterating the stream and "
            "breaking at 'row 3' leaves the position right after that line, so `read()` returns "
            "only 'row 4'. Writing 'report\\n' leaves the position at 7 - the end - which is why "
            "`seek(0)` is needed before `read()`."
        ),
        "skeleton": r"""import csv
import io
from pathlib import PurePosixPath

raw = "name,score\nada,95\nlinus,88\ngrace,91\n"

# TODO: read rows with csv.DictReader inside a with block
# TODO: decompose a PurePosixPath into name, stem, suffix and parent
# TODO: stream the text line by line and stop early
# TODO: write to a StringIO, then seek(0) and read it back
""",
        "implementation": r"""import csv
import io
from pathlib import PurePosixPath

raw = "name,score\nada,95\nlinus,88\ngrace,91\n"

with io.StringIO(raw, newline="") as buffer:
    rows = list(csv.DictReader(buffer))
print(rows)
print("closed:", buffer.closed)

path = PurePosixPath("data/raw/sales.csv")
print(path.name, path.stem, path.suffix, path.parent)
print(PurePosixPath("data") / "raw" / "sales.csv")
print(path.with_suffix(".json"))

total = 0
for number, line in enumerate(raw.splitlines()[1:], start=2):
    name, score = line.split(",")
    total += int(score)
    print(number, name, score)
print("total:", total)

stream = io.StringIO("\n".join(f"row {i}" for i in range(5)))
for line in stream:
    if line.startswith("row 3"):
        break
print("stopped at:", line.strip())
print("remaining:", stream.read().splitlines())
stream.close()

out = io.StringIO()
out.write("report\n")
print("position after write:", out.tell())
out.seek(0)
print("read back:", repr(out.read()))
out.close()""",
        "line_notes": [
            "`newline=''` hands newline handling to the csv module; otherwise a quoted field containing a newline can be split.",
            "DictReader yields strings: convert and validate numbers yourself.",
            "`buffer.closed` is True after the `with` block even though close() was never called directly.",
            "Iteration and `read()` share one position: breaking mid-loop leaves the remainder for read().",
            "`write()` moves the position to the end; `seek(0)` rewinds before reading.",
        ],
        "expected_output": r"""[{'name': 'ada', 'score': '95'}, {'name': 'linus', 'score': '88'}, {'name': 'grace', 'score': '91'}]
closed: True
sales.csv sales .csv data/raw
data/raw/sales.csv
data/raw/sales.json
2 ada 95
3 linus 88
4 grace 91
total: 274
stopped at: row 3
remaining: ['row 4']
position after write: 7
read back: 'report\n'""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A nightly importer crashes with UnicodeDecodeError on one file, and the next run "
            "fails with PermissionError on Windows. Reproduce with the smallest failing file "
            "and print `locale.getpreferredencoding(False)`: if it is not UTF-8, the missing "
            "encoding argument is the first bug. Second, the exception path skipped close(), "
            "so the handle stayed open and locked the file - wrap every open in `with`. Third, "
            "check whether another process is writing the file concurrently: reading mid-write "
            "gives a partial last line, so the producer should write atomically (temp plus "
            "replace) or the consumer should tolerate and validate the last line. Fix in that "
            "order - encoding, lifetime, concurrency - and add a test with a non-ASCII "
            "character and a forced exception."
        ),
        "followups": [
            {
                "q": "Why `with open(...)` instead of open/close?",
                "a": "Because close() runs on every exit path - exception, return, break - not just the happy path. It is less code, and the context manager protocol is the same mechanism used by locks, DB sessions and temp directories.",
            },
            {
                "q": "Why pass encoding='utf-8' if Python 3 opens text mode by default?",
                "a": "The default encoding is locale-dependent unless UTF-8 mode is enabled, so the same program can decode differently on two machines. Explicit UTF-8 removes that variable. Use errors='replace' only when losing characters is acceptable - and say so.",
            },
            {
                "q": "How do you process a file larger than RAM?",
                "a": "Iterate lines or read fixed-size chunks in a loop, and pass each piece into a pipeline of generators. Never call read() without a size on an unbounded file. For binary formats, read a record header, then exactly the record size.",
            },
            {
                "q": "Text mode or binary mode?",
                "a": "Text mode when you want str, line handling and an encoding; binary mode for PDFs, images, archives, or when you need the exact bytes. Mixing them up is the usual cause of 'str vs bytes' TypeErrors.",
            },
            {
                "q": "How do you write a file safely so a crash cannot truncate it?",
                "a": "Write to a temporary file in the same directory, flush (fsync for durability), then os.replace(tmp, target). The rename is atomic on the same filesystem, so readers see the old file or the new one, never a half-written one.",
            },
        ],
        "spoken_answer": (
            "A file is a stream with a position, an encoding and a lifetime, and I handle all "
            "three explicitly. I always use `with` so the handle closes on every path, I pass "
            "encoding='utf-8' so behaviour does not depend on the platform locale, and I use "
            "pathlib for path arithmetic. For big files I iterate or read chunks instead of "
            "calling read(), because memory is the limit. For writes I prefer a temp file plus "
            "replace so a crash cannot leave a truncated report or token. When a file bug "
            "appears I check in order: was the right encoding used, was the handle closed, and "
            "was another process writing at the same time."
        ),
        "project_drill": [
            {
                "q": "app/config.py `_load_yaml` checks `path.exists()` and then opens with `encoding='utf-8'` inside a `with`. Why both?",
                "a": "The exists check keeps an optional config genuinely optional - a missing file returns {} instead of raising. The `with` guarantees the handle closes; the explicit encoding means a BOM or a non-ASCII character in the YAML reads the same on Windows and Linux. read_text would be equivalent here, but the explicit open makes mode and encoding visible.",
            },
            {
                "q": "app/integrations/gmail.py `save_token` writes a `.tmp` file, chmods it, then calls `tmp.replace(path)`. Why not `path.write_text(...)` directly?",
                "a": "Atomicity: a crash mid-write leaves the old token intact instead of a truncated JSON that breaks the next start. The chmod limits the permissions (a no-op under Windows ACLs, which is why the OSError is caught), and replace is the atomic rename.",
            },
            {
                "q": "app/coach/workspace.py calls `path.parent.mkdir(parents=True, exist_ok=True)` before `path.write_text(content, encoding='utf-8')`. Why both calls?",
                "a": "write_text does not create missing directories. mkdir with parents and exist_ok makes setup idempotent for nested lesson folders; the explicit encoding keeps generated notebooks and Python files identical across platforms.",
            },
            {
                "q": "app/coach/workspace.py `read_file` checks the requested name against an allowlist before joining it to the lesson directory. Why not just `lesson_dir(slug) / name`?",
                "a": "Path traversal: a name like `../../config/profile.yaml` would escape the lesson directory. The allowlist accepts only known generated files, so even a crafted slug or name cannot read anything else - and the docstring says exactly that: 'Allowlisted read for downloads (no traversal)'.",
            },
            {
                "q": "app/coach/content/deep_topics.py globs `sorted((Path(__file__).parent).glob('deep_part_*.py'))` and imports each. Why `__file__` and why sorted?",
                "a": "`__file__` anchors the search to the package directory, not the current working directory, so it works no matter where the app starts. `sorted` makes the import order deterministic across filesystems, which matters when two batches ever define the same slug: the last one wins, and 'last' must not depend on directory order.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then delete the `seek(0)` and predict what "
            "`read back` prints. Then change the break condition to 'row 1' and explain the "
            "remaining output."
        ),
        "common_errors": [
            "Opening text files without an explicit encoding.",
            "Leaving handles open on the exception path.",
            "Reading a huge file with a single read().",
            "Forgetting to seek(0) before reading from a stream you just wrote.",
            "Joining user input into a file path without an allowlist.",
            "Writing a report in place, so a crash leaves a truncated file.",
        ],
        "modifications": [
            "Remove `newline=''` and construct a CSV field containing a newline; observe the difference.",
            "Replace the with block with open/close and raise inside the block; show what leaks.",
            "Change the streaming loop to `read()` and print the memory cost conceptually.",
            "Rewrite the path example with os.path and compare readability.",
        ],
        "challenge": (
            "Write `tail(path, n)` that returns the last n lines of a large text file without "
            "reading the whole file into memory, using binary mode and seeking from the end. "
            "Handle an empty file and a file shorter than n lines, and explain why binary mode "
            "is the right tool."
        ),
        "interview": [
            {"q": "Why does encoding matter, and what is the default?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you process a 10 GB file?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you write a file atomically?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # -------------------------------------------------------------------- complexity
    "python-complexity": {
        "depth": "full",
        "intro": (
            "In one sentence: Big-O describes how the number of operations grows with input "
            "size, and the practical skill is finding the hidden loop inside the line you "
            "thought was O(1) - list membership, slicing, string concatenation, or a query "
            "inside a loop."
        ),
        "what": (
            "Complexity counts the dominant work as n grows: O(1), O(log n), O(n), "
            "O(n log n), O(n squared), O(2 to the n). It ignores constants but not structure: "
            "two sequential loops are O(n), nested loops multiply. Space complexity counts "
            "extra memory, including recursion depth and copies."
        ),
        "why": (
            "A correct solution can still time out or exhaust memory. Interviews expect you to "
            "state complexity before being asked, and to know which Python operations are "
            "cheap: dict and set membership average O(1), list membership O(n), slicing O(k), "
            "sorting O(n log n). Knowing the model lets you choose the data structure instead "
            "of micro-optimising the wrong line."
        ),
        "where": [
            "Choosing a set over a list for membership",
            "Chunking documents to bound memory",
            "Pagination instead of loading every row",
            "Avoiding one query per item (the N+1 problem)",
            "Deciding between sorting and hashing",
            "Explaining a solution in an interview",
        ],
        "how": [
            "Count operations as a function of n, keep the dominant term and drop constants.",
            "Nested loops multiply iteration counts; sequential loops add them.",
            "Built-ins have costs too: `in` scans a list but hashes a set, `list.insert(0)` shifts, slicing copies.",
            "Amortised costs: list.append is O(1) amortised because of over-allocation, while insert at the front is O(n).",
            "Space: each slice or copy allocates; recursion keeps a frame per level.",
            "Measure to confirm: time.perf_counter across growing n, cProfile for hotspots, or an operation counter for theory.",
            "Constants matter at small n; asymptotics decide at large n - benchmark the range you care about.",
        ],
        "tradeoffs": [
            "Time vs space: a set gives O(1) lookups but O(n) memory.",
            "Simplicity vs speed: the quadratic duplicate check is three lines; the linear one needs hashable items.",
            "Sort vs hash: sorting is O(n log n) but preserves order and avoids hashing; a set is average O(n) but unordered.",
            "Caching vs recomputation: memory and freshness for speed.",
            "Micro-optimisation vs algorithm change: the big-O fix dominates, but it can change behaviour.",
        ],
        "architecture": [
            "input size n -> count primitive operations -> dominant term",
            "loop nesting: product of iteration counts",
            "built-in cost model: list, set, dict, sort, slice",
            "space: allocations plus call stack",
            "measurement: growth experiment -> profile -> fix -> re-measure",
        ],
        "worked_example": (
            "For n = 1000, pair_steps does 499,500 additions - n(n-1)/2 - while the set version "
            "probes 1000 times. Grow n tenfold and pairs grow about a hundredfold while set "
            "probes grow tenfold. On [1, 2, 3, 2] the quadratic version finds the duplicate "
            "after 5 comparisons: (0,1), (0,2), (0,3), (1,2), (1,3); the linear one after 4 "
            "probes because the fourth value is already in the set. Concatenating eight "
            "two-character parts copies 2+4+...+16 = 72 characters, while join copies 16 once "
            "- the same quadratic-versus-linear distinction. Finally, two sequential n-loops "
            "give 20 steps at n=5, while a nested pair gives 25."
        ),
        "skeleton": """def pair_steps(n):
    # TODO: count the pairs with a nested loop
    ...


def has_duplicate_quadratic(values):
    # TODO: return (found, comparisons)
    ...


def has_duplicate_linear(values):
    # TODO: use a set and count probes
    ...


# TODO: print the counts for n = 10, 100, 1000
# TODO: count the characters copied by += versus join
""",
        "implementation": """def pair_steps(n):
    steps = 0
    for i in range(n):
        for j in range(i + 1, n):
            steps += 1
    return steps


def has_duplicate_quadratic(values):
    steps = 0
    for i in range(len(values)):
        for j in range(i + 1, len(values)):
            steps += 1
            if values[i] == values[j]:
                return True, steps
    return False, steps


def has_duplicate_linear(values):
    steps = 0
    seen = set()
    for value in values:
        steps += 1
        if value in seen:
            return True, steps
        seen.add(value)
    return False, steps


for n in (10, 100, 1000):
    unique = list(range(n))
    print(n, pair_steps(n), has_duplicate_quadratic(unique), has_duplicate_linear(unique))

repeated = [1, 2, 3, 2]
print(repeated, has_duplicate_quadratic(repeated), has_duplicate_linear(repeated))

parts = ["ab"] * 8
text, copied = "", 0
for part in parts:
    text += part
    copied += len(text)
print("concat copied:", copied, "join copied:", sum(map(len, parts)))

sequential = sum(range(5)) + sum(range(5))
nested = sum(1 for _ in range(5) for _ in range(5))
print("sequential:", sequential, "nested:", nested)""",
        "line_notes": [
            "`pair_steps` counts the real work, so growth is visible without flaky timing.",
            "The set version trades O(n) memory for average O(1) membership.",
            "At n=1000 the quadratic check does about 500 times more work than the linear one, not twice.",
            "The concat counter shows the whole prefix being recopied on each `+=`; join copies once.",
            "Sequential loops add; nested loops multiply - 20 versus 25 at n=5.",
        ],
        "expected_output": """10 45 (False, 45) (False, 10)
100 4950 (False, 4950) (False, 100)
1000 499500 (False, 499500) (False, 1000)
[1, 2, 3, 2] (True, 5) (True, 4)
concat copied: 72 join copied: 16
sequential: 20 nested: 25""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A report page that was instant for 100 jobs times out at 20,000. The tempting fix "
            "is micro-optimising the loop body, but the shape is the bug: "
            "`for job in jobs: if job.id in selected_ids:` with selected_ids as a list is "
            "O(n*m), and a `session.get()` per job is N+1 queries. Diagnose with cProfile or by "
            "counting sizes: print len(jobs), len(selected_ids) and the iteration count before "
            "changing anything. Fix the biggest factor first - make selected_ids a set, batch "
            "the query with `WHERE id IN (...)`, or index the join column - then re-measure the "
            "same input. A fix you cannot measure is a guess. Watch for hidden copies too: "
            "`rows[:100]` inside the loop is O(k) every time."
        ),
        "followups": [
            {
                "q": "Why is list membership O(n) but set membership O(1)?",
                "a": "A list has no index by value, so `in` compares until it finds a match. A set stores a hash table: compute the hash, jump to the bucket, compare a few candidates. It is average O(1); adversarial or badly hashed keys can degrade to O(n).",
            },
            {
                "q": "Are two sequential loops O(n) or O(n squared)?",
                "a": "O(n). n + n = 2n, and constants drop. Only nesting multiplies iteration counts: a loop inside a loop over the same n is O(n squared).",
            },
            {
                "q": "Why is sorting O(n log n), and when is it still the right choice?",
                "a": "Comparison sorting has an n log n lower bound in the general case. It is still right when you need order, stability, or elements that are not hashable - sort plus a linear scan often beats a set because it preserves order.",
            },
            {
                "q": "Does Big-O mean ignore constants?",
                "a": "At large n, yes; at small n constants decide. Two O(n squared) algorithms can differ tenfold by constant factor, and an O(n log n) with a heavy constant can lose to O(n squared) for tiny inputs. Benchmark the range you actually run in.",
            },
            {
                "q": "How do you measure instead of guessing?",
                "a": "Time the same function across growing n with perf_counter, profile with cProfile to find the hotspot, and count operations when timing is noisy. Compare like-for-like inputs, repeat runs, and fix one variable at a time.",
            },
        ],
        "spoken_answer": (
            "Complexity is about growth: I count the work as a function of input size and keep "
            "the dominant term. Nested loops multiply, sequential loops add, and built-ins have "
            "their own costs - list membership scans, set membership hashes, slicing copies. In "
            "Python the most common mistake is assuming a line is O(1) when it hides a loop, "
            "like `x in big_list` or a query inside a loop. I reason about time and space, then "
            "verify with a growth experiment or a profiler before optimising. The fix with the "
            "biggest asymptotic win beats micro-tuning, but constants matter at small n, so I "
            "measure the range that matters."
        ),
        "project_drill": [
            {
                "q": "app/coach/gaps.py selects only requirements, company and source_key, then counts skills with Counter. Explain the cost compared with loading whole DiscoveredJob rows.",
                "a": "Fewer columns means less data read and materialised per row; the job count is unchanged, but the constant factor and memory per row drop. Counter increments are average O(1), so the aggregation is O(jobs * skills) rather than a repeated list scan.",
            },
            {
                "q": "app/coach/mentor.py `pick_exercise` loads every CodingExercise for a track and scores each topic title's words against each exercise. What is the complexity, and when would you push it into SQL?",
                "a": "Per call it is O(exercises * title words). It is fine for dozens of exercises, but called once per topic it becomes O(topics * exercises). If the table grows, filter candidates in SQL by track and tags, or cache the rows, instead of rescanning for every topic.",
            },
            {
                "q": "app/domain/text.py `contains_any` normalises the text once but compiles a regex for every term on every call. What is the cost, and what would you cache?",
                "a": "O(terms * text length) for the searches, plus repeated regex compilation. Normalising once is already the right move; `functools.lru_cache` on `_term_pattern` would remove the compile cost, since the pattern depends only on the term.",
            },
            {
                "q": "app/recruitment/report.py `latest_score` uses `max(job.scores, key=lambda row: row.id or 0)`. What is the complexity, and why is it correct?",
                "a": "O(k) over the scores of one job, with k usually small. Sorting would be O(k log k) for no benefit. Taking the max id picks the newest score row, which is exactly 'latest' when ids are monotonic.",
            },
            {
                "q": "app/domain/matching.py `run_matching` scores jobs one by one and commits every `commit_every` rows. What is the time/space trade-off of batching commits?",
                "a": "Fewer commits are faster but hold the SQLite write lock longer; batching bounds each transaction and lets the dashboard write between batches. Memory is separate: `session.scalars(query).all()` materialises every selected job, so for a huge table you would iterate in chunks instead.",
            },
        ],
        "exercise": (
            "Run it. Then change n from 1000 to 2000 and predict the pair count before running. "
            "Then add a third sequential loop over the same list and show that the count only "
            "doubles rather than squaring."
        ),
        "common_errors": [
            "Counting a hidden O(n) built-in as O(1).",
            "Multiplying sequential loops.",
            "Ignoring space used by copies and recursion.",
            "Assuming dict lookup is always O(1) regardless of hashing.",
            "Benchmarking one noisy run and trusting the milliseconds.",
            "Optimising constants before fixing the algorithm.",
        ],
        "modifications": [
            "Replace the set with a sorted list plus bisect and compare the counted steps.",
            "Make the duplicate check count actual equality comparisons in both versions.",
            "Change parts to 16 entries and recompute the concatenation total.",
            "Add a slice inside the loop and count the copied elements.",
        ],
        "challenge": (
            "Given a function that finds common elements of two lists with nested loops, "
            "rewrite it from O(n*m) to average O(n+m), measure both with growing inputs, and "
            "explain when the hash version is not allowed (unhashable items)."
        ),
        "interview": [
            {"q": "What is the complexity of this code, and why?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When does a set beat a sorted list?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you find a hidden O(n) inside a loop?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # ---------------------------------------------------------------- design patterns
    "py-design-patterns": {
        "depth": "full",
        "intro": (
            "In one sentence: a design pattern is a name for a recurring relationship between "
            "objects, useful only when the problem is actually present - the value in an "
            "interview is naming the problem and its trade-off, not drawing a UML diagram."
        ),
        "what": (
            "Reusable solutions to recurring design problems. Strategy swaps behaviour, Factory "
            "centralises creation, Observer decouples events, Adapter translates an interface, "
            "and Repository isolates persistence. In Python many of them are smaller than their "
            "classic OO versions: a function is a strategy, a module is a singleton, a context "
            "manager is a template."
        ),
        "why": (
            "Shared vocabulary speeds reviews and prevents reinventing a fragile solution. But "
            "patterns are costs: indirection, more classes, more files. The skill is matching "
            "the problem to the simplest pattern and knowing when a plain function is enough."
        ),
        "where": [
            "Swappable model providers or pricing rules",
            "Test fakes behind a repository",
            "Event handlers in a web app",
            "Adapters around third-party APIs",
            "Plugin and registry systems",
            "Context managers for resource lifecycles",
        ],
        "how": [
            "Strategy: pass a callable or object; the context calls it without an if/elif ladder.",
            "Factory: one function maps a key to a configured object and centralises validation.",
            "Observer: a subject keeps a list of handlers and notifies them; handlers know nothing about each other.",
            "Adapter: wrap an incompatible object and translate method names and shapes.",
            "Repository: define the operations the domain needs, then implement with SQL, memory or an API.",
            "Composite: treat a group and a leaf through the same interface, as a list of notifiers does.",
            "Prefer composition: inject behaviour instead of subclassing every combination.",
        ],
        "tradeoffs": [
            "Pattern vs plain function: clarity vs ceremony.",
            "Strategy vs inheritance: runtime swap and no class explosion vs less discoverable behaviour.",
            "Singleton: shared state and one instance vs hidden dependencies and test leakage.",
            "Factory: central creation and defaults vs hiding which type you get.",
            "Adapter: isolation from a third party vs one more layer to debug.",
            "Repository: testability and domain clarity vs duplicating what the ORM already does.",
        ],
        "architecture": [
            "context -> strategy interface -> concrete algorithms",
            "subject -> observer list -> handlers",
            "client -> adapter -> legacy or third-party object",
            "domain -> repository interface <- SQL or fake implementations",
        ],
        "worked_example": (
            "`Checkout(regular).total(200)` returns 200.0; `discount(10)` returns 180.0; "
            "`discount(25)` returns 150.0 - the Checkout code never changes, only the injected "
            "function. An EventBus with two subscribers returns both strings for one event, in "
            "subscription order. The Printer adapts `print_text` to `print`, producing the "
            "uppercase legacy output. MemoryJobs stores by id: `get(1)` returns the Job and "
            "`get(2)` returns None - the same interface a SQL repository would offer, with a "
            "dict as the implementation."
        ),
        "skeleton": """# TODO: strategy - pass a pricing function into Checkout
# TODO: observer - EventBus with subscribe/publish
# TODO: adapter - wrap LegacyPrinter behind print()
# TODO: repository - MemoryJobs with add/get
""",
        "implementation": """from dataclasses import dataclass


# Strategy: interchangeable algorithms behind one callable interface.
def regular(amount):
    return amount


def discount(percent):
    def apply(amount):
        return round(amount * (1 - percent / 100), 2)
    return apply


class Checkout:
    def __init__(self, pricing):
        self.pricing = pricing

    def total(self, amount):
        return self.pricing(amount)


for pricing in (regular, discount(10), discount(25)):
    print(Checkout(pricing).total(200.0))


# Observer: the publisher knows nothing about its subscribers.
class EventBus:
    def __init__(self):
        self._handlers = []

    def subscribe(self, handler):
        self._handlers.append(handler)

    def publish(self, event):
        return [handler(event) for handler in self._handlers]


bus = EventBus()
bus.subscribe(lambda event: f"email:{event}")
bus.subscribe(lambda event: f"log:{event}")
print(bus.publish("applied"))


# Adapter: translate an incompatible interface instead of rewriting it.
class LegacyPrinter:
    def print_text(self, text):
        return f"LEGACY {text.upper()}"


class Printer:
    def __init__(self, legacy):
        self._legacy = legacy

    def print(self, text):
        return self._legacy.print_text(text)


print(Printer(LegacyPrinter()).print("hello"))


# Repository: persistence behind a small interface, a fake in tests.
@dataclass
class Job:
    id: int
    title: str


class MemoryJobs:
    def __init__(self):
        self._rows = {}

    def add(self, job):
        self._rows[job.id] = job

    def get(self, job_id):
        return self._rows.get(job_id)


repo = MemoryJobs()
repo.add(Job(1, "backend engineer"))
print(repo.get(1))
print(repo.get(2))""",
        "line_notes": [
            "The strategy is just a callable - no abstract base class needed.",
            "Checkout does not know which pricing rule it runs; it only calls it.",
            "Subscribers are decoupled: each handler sees the event, not the others.",
            "The adapter changes the interface, not the legacy class's behaviour.",
            "The repository interface is the seam where tests swap SQL for a dict.",
        ],
        "expected_output": """200.0
180.0
150.0
['email:applied', 'log:applied']
LEGACY HELLO
Job(id=1, title='backend engineer')
None""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A settings module grew a Singleton class, an Observer bus and a Factory for one "
            "notifier. Now tests leak state: the singleton keeps the first test's config, and "
            "observers from one test fire in the next. Diagnose by running tests in different "
            "orders and printing id() of the singleton and len(handlers) between tests. The "
            "pattern is not the fix; shared mutable state is the bug. Replace the singleton "
            "with an injected instance (or a module constant for immutable config), scope or "
            "clear observers per test, and delete the factory if it maps one key to one class. "
            "Keep a pattern only when it removes a real variation point, and add a test that "
            "proves the independence."
        ),
        "followups": [
            {
                "q": "Strategy versus inheritance for pricing?",
                "a": "Strategy composes: the pricing rule is injected at runtime, and adding a rule does not touch Checkout. Inheritance fixes behaviour at class creation and every combination becomes a subclass. Use inheritance for a genuine is-a with shared code; use strategy for swappable behaviour.",
            },
            {
                "q": "When is a Singleton a bad idea?",
                "a": "When it is global mutable state in disguise: hidden dependencies, test leakage, concurrency surprises. Prefer dependency injection or a module-level immutable config, and reset state explicitly in tests.",
            },
            {
                "q": "Factory or just calling the constructor?",
                "a": "A factory earns its place when creation involves branching, defaults, validation or configuration. For one class with no choices it hides the obvious. Watch for a factory that returns different types behind one name - document the contract.",
            },
            {
                "q": "Adapter versus Facade?",
                "a": "An Adapter makes one existing interface look like another (LegacyPrinter -> print). A Facade simplifies a whole subsystem behind a coarse interface. Adapter is about compatibility, Facade about convenience.",
            },
            {
                "q": "Does Python need the classic patterns?",
                "a": "Many collapse into language features: first-class functions for strategy, modules for singletons, context managers for template method, decorators for wrappers. The vocabulary still helps you discuss the problem, but the implementation is often smaller.",
            },
        ],
        "spoken_answer": (
            "A design pattern is vocabulary for a recurring problem, not a goal. I pick the "
            "simplest structure that removes the variation: a function for strategy, a small "
            "class only when state is involved. In Python, strategy is often just passing a "
            "callable, observer is a list of handlers, adapter is a thin wrapper at a third-party "
            "boundary, and repository is the seam that lets tests use a dict instead of SQL. I "
            "judge each pattern by what it removes - a branch, a dependency, a test obstacle - "
            "and I delete it when it only adds indirection. The trade-offs are always the same: "
            "flexibility and decoupling against more layers to read and debug."
        ),
        "project_drill": [
            {
                "q": "app/discovery/base.py defines SourceAdapter with a `fetch()` that raises NotImplementedError and a shared `collect()` that dedupes. Which patterns are those?",
                "a": "Template Method and Adapter. The base class owns the invariant pipeline - filter invalid jobs, dedupe by url_hash - while subclasses implement only the source-specific fetch. Callers treat every source through the same interface.",
            },
            {
                "q": "app/recruitment/ats.py calls itself 'Adapters for public applicant-tracking-system job boards'. What is it adapting, and what does the caller get?",
                "a": "It adapts each ATS's public JSON/HTML shape (Greenhouse, Lever, Ashby, ...) into the app's RawJob and BoardResult. The caller does not know which board it hit; it gets a uniform result with ok, jobs and an explicit error - never a silent success.",
            },
            {
                "q": "app/db/base.py `session_scope` is a context manager around yield/commit/rollback/close. Which pattern is that, and what does it buy?",
                "a": "Resource management with a template around the transaction lifecycle. Callers cannot forget rollback on an exception or close on success; the policy lives in one function instead of every script.",
            },
            {
                "q": "app/config.py `get_settings` is `lru_cache`d, which behaves like a Singleton without a Singleton class. Why is that better?",
                "a": "It is a module-level function, easy to import and patch, and it has an explicit reset (`get_settings.cache_clear()`) for tests. There is no class with a hidden instance to reset, and the shared object is a plain value object.",
            },
            {
                "q": "app/apply/policy.py returns an AutomationDecision value instead of setting flags on a global runner. Which principle is that?",
                "a": "A decision as a value object - a small Strategy/Policy outcome (workflow, can_submit, reason, requires_approval). It is easy to test in isolation and the caller cannot half-apply it; a global mutable runner would make order and leakage bugs possible.",
            },
        ],
        "exercise": (
            "Run it. Then add a second pricing rule and a third subscriber without touching "
            "Checkout or EventBus, and explain which pattern each change exercised."
        ),
        "common_errors": [
            "Adding a pattern before the problem exists.",
            "Using inheritance where composition is enough.",
            "A Singleton that is really global mutable state.",
            "A factory that hides which type it returns.",
            "An adapter that swallows the underlying error.",
        ],
        "modifications": [
            "Replace the discount closure with a class that has a `__call__` method; compare.",
            "Make EventBus unsubscribe capable and test it.",
            "Add a SQL-like repository with the same interface and swap the fake.",
            "Remove the Checkout class and use the pricing function directly; what is lost?",
        ],
        "challenge": (
            "Refactor a small if/elif-heavy function into a strategy registry, keep the old "
            "tests green, and write one paragraph justifying whether the refactor actually made "
            "the code better."
        ),
        "interview": [
            {"q": "Strategy vs inheritance for payment methods?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is Singleton often an anti-pattern?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Where would you put an adapter in a FastAPI service?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # --------------------------------------------------------------------- clean code
    "py-clean-code": {
        "depth": "full",
        "intro": (
            "In one sentence: clean code makes the next change cheap - names reveal intent, "
            "functions do one thing, side effects are explicit, and tests pin behaviour so "
            "refactoring is safe."
        ),
        "what": (
            "Readable, changeable code: intention-revealing names, small functions with one "
            "reason to change, explicit inputs and outputs, no hidden mutation, comments that "
            "explain why, dead code deleted, and duplication removed only when it is real."
        ),
        "why": (
            "Code is read and modified far more than it is written; cleverness is a cost paid "
            "later by someone else. In interviews the refactor is the signal: can you name the "
            "problem and improve it without changing behaviour?"
        ),
        "where": [
            "Code review",
            "Legacy refactors",
            "Test design",
            "API design",
            "Any interview coding round",
            "Generated code that a human will maintain",
        ],
        "how": [
            "Rename until the name says what, not how.",
            "Extract a function when it has one job; keep the happy path flat with guard clauses.",
            "Make side effects explicit: return values instead of mutating arguments.",
            "Delete dead code and commented-out blocks; version control remembers them.",
            "Comments explain why and the constraints, not what the next line does.",
            "Duplicate only when the copies change for different reasons - the rule of three.",
            "Write a test for the behaviour before the refactor, and run it after every step.",
        ],
        "tradeoffs": [
            "Terse vs explicit: a comprehension is clear when simple and opaque when nested.",
            "DRY vs coupling: premature deduplication ties unrelated code together.",
            "Abstraction vs duplication: one more layer vs a small copy.",
            "Comments vs names: a comment can hide a bad name.",
            "Performance vs readability: measure before sacrificing clarity.",
        ],
        "architecture": [
            "name -> intent",
            "function -> one job -> testable unit",
            "explicit inputs and outputs -> no hidden state",
            "tests -> behaviour pin -> safe refactor",
            "review checklist: names, size, side effects, duplication, dead code",
        ],
        "worked_example": (
            "The before function `p` returns the same rows as the after function for cutoff 80 "
            "- [('ada', 95), ('grace', 88)] - but it clears its input, so rows is empty "
            "afterwards. The refactor returns the same list and leaves the input untouched, so "
            "a caller can reuse it. `parse_line('ada, 90')` gives ('ada', 90), and "
            "`average_score` reuses it: [90, 80, 100] gives 90.0 and [] gives 0.0 thanks to the "
            "guard. `describe_order` flattens a nested if into guard clauses: None gives "
            "'empty', cancelled gives 'cancelled', paid gives 'paid: 120'."
        ),
        "skeleton": """# TODO: rename and refactor without changing behaviour
def p(rows, cutoff):
    out = []
    for row in rows:
        if row[1] >= cutoff:
            out.append(row)
    rows.clear()
    return out


# TODO: extract parse_line and average_score
# TODO: replace the nested if with guard clauses
""",
        "implementation": """# Before: meaningless names, and the function silently mutates its input.
def p(rows, cutoff):
    out = []
    for row in rows:
        if row[1] >= cutoff:
            out.append(row)
    rows.clear()
    return out


rows = [("ada", 95), ("linus", 72), ("grace", 88)]
kept = p(rows, 80)
print("before:", kept, "rows left:", rows)


# After: intention-revealing names, one job, no hidden side effect.
def passing_rows(rows, cutoff):
    return [row for row in rows if row[1] >= cutoff]


rows = [("ada", 95), ("linus", 72), ("grace", 88)]
kept = passing_rows(rows, 80)
print("after:", kept, "rows left:", rows)


# Small pieces with one job each are directly testable.
def parse_line(line):
    name, raw_score = line.split(",")
    return name.strip(), int(raw_score)


def average_score(lines):
    scores = [score for _name, score in map(parse_line, lines)]
    return round(sum(scores) / len(scores), 1) if scores else 0.0


lines = ["ada, 90", "linus, 80", "grace, 100"]
print(parse_line(lines[0]), average_score(lines), average_score([]))


# Guard clauses keep the happy path at one indentation level.
def describe_order(order):
    if not order:
        return "empty"
    if order["status"] == "cancelled":
        return "cancelled"
    return f"{order['status']}: {order['total']}"


print(describe_order(None))
print(describe_order({"status": "cancelled", "total": 0}))
print(describe_order({"status": "paid", "total": 120}))

assert passing_rows([("ada", 95), ("grace", 88)], 80) == [("ada", 95), ("grace", 88)]
assert average_score([]) == 0.0
print("tests passed")""",
        "line_notes": [
            "The before name `p` says nothing; the after name says what is returned.",
            "`rows.clear()` is invisible at the call site - the hidden side effect is the bug.",
            "The comprehension is shorter because the operation is simple; do not force it when it nests.",
            "The empty-list guard makes `average_score` total: it never divides by zero.",
            "Guard clauses keep the normal path at one indentation level.",
            "Asserts are the smallest regression test; they pin the refactor's behaviour.",
        ],
        "expected_output": """before: [('ada', 95), ('grace', 88)] rows left: []
after: [('ada', 95), ('grace', 88)] rows left: [('ada', 95), ('linus', 72), ('grace', 88)]
('ada', 90) 90.0 0.0
empty
cancelled
paid: 120
tests passed""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A function named `get_active_jobs` also marks rows as seen and commits. A caller "
            "that only wanted to count them changes the database, and a retry returns different "
            "results. Diagnose by reading the function for writes (`session.add`, `commit`, "
            "`.clear()`, attribute assignment), by diffing the DB state before and after a "
            "supposed read, and by writing a test that calls it twice and asserts the second "
            "result is identical. Fix it by separating the query from the mutation, renaming so "
            "the side effect is visible if it must stay, and returning a value instead of "
            "mutating an argument. Then delete the now-dead 'convenience' wrapper."
        ),
        "followups": [
            {
                "q": "What does 'one reason to change' mean?",
                "a": "A function or class should have one axis of change: one responsibility. It is not about line count - a 30-line function that formats a report has one reason; a 5-line function that both queries and emails has two. The test is 'who asks me to change this?'",
            },
            {
                "q": "When is duplication better than DRY?",
                "a": "When the duplicated code changes for different reasons. Merging them creates a function with two callers pulling in opposite directions, full of flags. Wait for the third copy (rule of three) and only merge what is genuinely the same.",
            },
            {
                "q": "What belongs in a comment?",
                "a": "Why, constraints and non-obvious context: a workaround for a vendor bug, a legal reason, an invariant the types cannot express. If the comment explains what the next line does, rename or extract instead.",
            },
            {
                "q": "How do you refactor code with no tests?",
                "a": "Write characterisation tests first: call the code with representative inputs, record the current output (even if odd), and pin it. Then make small structural changes, running the tests after each. If behaviour is truly untestable, add logging and observe production-shaped inputs before touching it.",
            },
            {
                "q": "Is shorter always cleaner?",
                "a": "No. A one-liner that needs a comment to decode is worse than three named steps. Clean means easy to read and change: sometimes that is shorter, sometimes it is more lines with better names and explicit branches.",
            },
        ],
        "spoken_answer": (
            "Clean code is about the cost of the next change. I rename until the intent is "
            "obvious, split functions by responsibility rather than line count, and make side "
            "effects explicit - returning a new value instead of mutating an argument. I keep "
            "the happy path flat with guard clauses, delete dead code, and reserve comments "
            "for why and constraints. Duplication is removed only when the copies really change "
            "together. The safety net is the same everywhere: pin behaviour with a test, make "
            "one small refactor, run the test, repeat. A refactor that changes behaviour is a "
            "rewrite and needs its own review."
        ),
        "project_drill": [
            {
                "q": "app/domain/text.py `clean_text` composes unescape, script/style removal, tag substitution, whitespace collapse and line filtering. Why is that cleaner than one big regex?",
                "a": "Each step has one job and one failure mode, and the order is readable as a pipeline. A single giant regex would be much harder to test and change - adding one case risks breaking the rest - while each small step can be reasoned about independently.",
            },
            {
                "q": "app/recruitment/report.py has tiny helpers `_fmt_date`, `_fmt_dt`, `_join`, `_field_status`. What do the names buy?",
                "a": "Intent at the call site, one place for the 'Not disclosed' formatting policy, and direct testability. The alternative - inline formatting repeated in each field - would drift, and one field would eventually show a raw None.",
            },
            {
                "q": "app/coach/mentor.py `blueprint_for` is long, but it delegates to `_first_python`, `_followups`, `_spoken_answer`, `_project_drill` and `_complete`. Is it clean?",
                "a": "Mostly: it orchestrates, and each helper has one job. Length alone is not the metric. The remaining smell is the number of responsibilities and inline branches in one function, which could be extracted further - but the helpers show the main decomposition is deliberate.",
            },
            {
                "q": "app/domain/eligibility.py defines verdict constants such as ELIGIBLE and NOT_ELIGIBLE instead of writing the strings everywhere. Why?",
                "a": "Typos become attribute errors at import time instead of silent mismatches, the values are defined once, and tests import the same constant. String literals scattered across branches are exactly how a 'NOT ELIGIBLE' typo becomes a bug.",
            },
            {
                "q": "app/coach/gaps.py `_plausible_skill` rejects with early-return guard clauses. Why is that easier to read than nested ifs?",
                "a": "Each rejection reason is independent and flat; the reader does not track a growing set of negations. The final return is the accept rule. Nested ifs would invert the logic and bury the one case that returns True.",
            },
        ],
        "exercise": (
            "Run the code. Then add a test that would have failed against the before function - "
            "assert rows is unchanged - and explain why the after version passes."
        ),
        "common_errors": [
            "Renaming and changing behaviour in the same step.",
            "Extracting an abstraction with one caller.",
            "Comments that restate the code.",
            "Mutating arguments as a convenience.",
            "Deep nesting instead of guard clauses.",
            "Keeping dead code 'just in case'.",
        ],
        "modifications": [
            "Split `describe_order` into an early-return version and a nested-if version; compare.",
            "Make `passing_rows` accept a key function and explain whether that abstraction is earned.",
            "Add a deliberately misleading comment and rewrite it to explain why.",
            "Introduce a duplicate helper and decide whether to merge it.",
        ],
        "challenge": (
            "Take a 40-line function from this repo, write characterisation tests for it, and "
            "refactor it into named steps with the tests green after every step. Show the diff "
            "summary and one sentence per step explaining why it is safer."
        ),
        "interview": [
            {"q": "How do you decide when to refactor?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you keep duplication?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you refactor without tests?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
