"""Deep-topic blueprints, batch CO: Java and Go interview fundamentals.

Six full-depth entries from the Java track (Optional, JDBC, Spring, JUnit,
Maven) and the Go track (types, structs and methods). Each follows the
hand-written format: the mechanism, real trade-offs, a runnable pure-Python
lesson with its exact output, a debugging case, five answered follow-ups, a
spoken answer and a project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "java-optional": {
        "depth": "full",
        "intro": (
            "In one sentence: Optional is a return-type container that makes absence explicit, "
            "so the caller must decide what to do instead of finding a null later. This lesson "
            "rebuilds Optional in Python - of, map, flatMap, filter, orElse versus orElseGet and "
            "the guarded get - and shows the exact places where it helps and where it is misused."
        ),
        "what": (
            "Optional<T> is a value-based container that either holds one non-null value or is "
            "empty. It models an absent return value: a repository findById, a lookup, a parse. "
            "It is not a general field type, not a method parameter type, and not a replacement "
            "for null inside entities or collections."
        ),
        "why": (
            "A method that returns null gives the caller no signal in the signature: forgetting "
            "the check is the default. Optional moves the absence into the type, so isPresent, "
            "orElse, map or ifPresent are the obvious operations, and an unguarded get() stands "
            "out in review. It does not eliminate null - the value inside is still non-null by "
            "contract - but it makes the empty case a deliberate decision."
        ),
        "where": [
            "Repository findById return values",
            "Parsing an optional query parameter or config value",
            "Chained lookups: find user, then their address, then the city",
            "Service methods whose result may legitimately not exist",
        ],
        "how": [
            "Optional.of(value) rejects null; Optional.ofNullable(value) returns empty for null.",
            "map applies a function only when a value is present; an empty Optional stays empty and the function is never called.",
            "flatMap is for functions that already return Optional - map would nest Optional<Optional<T>>.",
            "filter keeps the value only when the predicate passes, otherwise returns empty.",
            "orElse evaluates its argument eagerly; orElseGet takes a supplier and calls it only when empty.",
            "ifPresent runs a consumer only when present; get() throws when empty and should be guarded.",
            "Optional.empty() equals another empty but is not null - the container is a value, not a null reference.",
        ],
        "tradeoffs": [
            "Explicit absence vs verbosity: every caller must handle the empty case, which is the point but adds noise.",
            "Return types only vs everywhere: as a field or parameter it adds wrapping without adding safety, and it is not serialisable-friendly.",
            "map vs flatMap: map is simpler but nests when the function already returns Optional.",
            "orElse vs orElseGet: orElse is clearer but computes the default even when present; orElseGet is lazy at the cost of a lambda.",
            "get() vs orElseThrow: get() hides the failure reason; orElseThrow names the error.",
            "Optional vs a sentinel/exception: Optional suits expected absence; a checked exception suits a real error.",
        ],
        "architecture": [
            "Optional<T> -> present value or empty singleton",
            "map/flatMap/filter -> transformations that short-circuit on empty",
            "orElse/orElseGet/orElseThrow -> unwrap with a fallback",
            "caller -> decides: default, raise, or ignore via ifPresent",
        ],
        "worked_example": (
            "The demo maps an email to upper case and gets Optional[ASHA@EXAMPLE.COM]. On an empty "
            "Optional the same map returns Optional.empty and the lambda is never called - the "
            "calls list stays empty. orElse(record('eager')) records 'eager' even though the value "
            "is present, because Python evaluates the argument first; orElseGet with the same "
            "supplier records nothing. orElseGet on empty then records 'needed'. flatMap(parse) on "
            "'42' gives Optional[42], while map(parse) gives Optional[Optional[42]] - the nesting "
            "that flatMap exists to remove. Finally get() on empty raises 'No value present'."
        ),
        "skeleton": """class Optional:
    \"\"\"A value that may be absent.\"\"\"

    def __init__(self, value):
        self.value = value

    @classmethod
    def of(cls, value):
        # TODO: reject None
        ...

    @classmethod
    def empty(cls):
        # TODO: the absent instance
        ...

    def map(self, fn):
        # TODO: skip fn when empty
        ...

    def flat_map(self, fn):
        # TODO: like map, but fn already returns Optional
        ...

    def or_else(self, default):
        # TODO: default only when empty
        ...

    def or_else_get(self, supplier):
        # TODO: call supplier only when empty
        ...

    def get(self):
        # TODO: raise when empty
        ...


print(Optional.of("x").map(str.upper))
print(Optional.empty().or_else("fallback"))
""",
        "implementation": """class Optional:
    \"\"\"Java Optional<T>: a container that is either present or empty.\"\"\"

    def __init__(self, value):
        self.value = value

    @classmethod
    def of(cls, value):
        if value is None:
            raise TypeError("of(null) - use ofNullable")
        return cls(value)

    @classmethod
    def of_nullable(cls, value):
        return cls(value)

    @classmethod
    def empty(cls):
        return cls(None)

    def is_present(self):
        return self.value is not None

    def map(self, fn):
        return Optional.empty() if self.value is None else Optional(fn(self.value))

    def flat_map(self, fn):
        return Optional.empty() if self.value is None else fn(self.value)

    def filter(self, predicate):
        if self.value is not None and predicate(self.value):
            return self
        return Optional.empty()

    def or_else(self, default):
        return default if self.value is None else self.value

    def or_else_get(self, supplier):
        return supplier() if self.value is None else self.value

    def if_present(self, consumer):
        if self.value is not None:
            consumer(self.value)

    def get(self):
        if self.value is None:
            raise LookupError("No value present")
        return self.value

    def __eq__(self, other):
        return isinstance(other, Optional) and self.value == other.value

    def __repr__(self):
        return "Optional.empty" if self.value is None else f"Optional[{self.value}]"


calls = []

email = Optional.of("asha@example.com").map(str.upper)
print("map:", email)

print("map on empty:", Optional.empty().map(lambda value: calls.append(value)))
print("calls:", calls)


def record(tag):
    calls.append(tag)
    return tag


print("orElse:", Optional.of("cached").or_else(record("eager")))
print("orElseGet:", Optional.of("cached").or_else_get(lambda: record("lazy")))
print("calls:", calls)

print("orElseGet empty:", Optional.empty().or_else_get(lambda: record("needed")))
print("calls:", calls)

parse = lambda text: Optional.of(int(text)) if text.isdigit() else Optional.empty()
print("flatMap:", Optional.of("42").flat_map(parse))
print("map nests:", Optional.of("42").map(parse))

print("filter keep:", Optional.of(42).filter(lambda n: n > 10))
print("filter drop:", Optional.of(42).filter(lambda n: n > 100))

seen = []
Optional.of("present").if_present(seen.append)
Optional.empty().if_present(seen.append)
print("ifPresent:", seen)

try:
    Optional.empty().get()
except LookupError as exc:
    print("get on empty:", exc)

print("empty is not None:", Optional.empty() is not None)
print("empty equals empty:", Optional.empty() == Optional.empty())
print("ofNullable(None):", Optional.of_nullable(None))
print("nested:", Optional.of(Optional.empty()))""",
        "line_notes": [
            "of rejects null while ofNullable turns it into empty: the two constructors encode two different intents.",
            "map short-circuits: on empty it returns before calling the function, which is why the calls list stays empty.",
            "orElse's argument is evaluated by the caller before the method runs - Python (like Java) is eager - so the side effect happens even when present.",
            "orElseGet takes a supplier, so the default is computed only for the empty case.",
            "flatMap returns the function's own Optional; map wraps it, producing Optional[Optional[42]].",
            "get() is the sharp edge: it raises on empty, so callers should prefer orElseThrow with a real message.",
            "Optional.empty() is a present container object holding no value - it is not None, and two empties compare equal.",
        ],
        "expected_output": """map: Optional[ASHA@EXAMPLE.COM]
map on empty: Optional.empty
calls: []
orElse: cached
orElseGet: cached
calls: ['eager']
orElseGet empty: needed
calls: ['eager', 'needed']
flatMap: Optional[42]
map nests: Optional[Optional[42]]
filter keep: Optional[42]
filter drop: Optional.empty
ifPresent: ['present']
get on empty: No value present
empty is not None: True
empty equals empty: True
ofNullable(None): Optional.empty
nested: Optional[Optional.empty]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A NullPointerException appears at `user.getAddress().getCity()` even though findById "
            "returns Optional. The chain mixes Optional and null: `user.getAddress()` returns a "
            "plain Address that may be null, so the Optional was unwrapped too early. Diagnose by "
            "printing each step with its type - Optional[User], Address or None - instead of "
            "guessing. Fix by making every step return Optional and using flatMap for the steps "
            "that already do: findById(id).flatMap(User::address).map(Address::city). If a step "
            "genuinely cannot be absent, document that and unwrap once with orElseThrow. Never "
            "fix it by wrapping the final call in a try/catch: that hides which step was empty."
        ),
        "followups": [
            {
                "q": "Why not use Optional for fields and method parameters?",
                "a": "Because it solves a different problem. A field already has a representation for absence (null or a default) and entities are often serialised by frameworks that do not handle Optional well; a parameter forces every caller to wrap values. Optional is designed for return values, where the caller must handle absence. Use @Nullable annotations or validation for parameters and fields.",
            },
            {
                "q": "What is the difference between map and flatMap?",
                "a": "map applies a function that returns a plain value and wraps the result, so a function returning Optional produces Optional<Optional<T>>. flatMap applies a function that already returns Optional and returns it directly, flattening one level. Use flatMap whenever the next step is another Optional-returning lookup.",
            },
            {
                "q": "Why is Optional.get() considered an anti-pattern?",
                "a": "It throws NoSuchElementException with no context, exactly like dereferencing null but with more ceremony. Prefer orElseThrow(() -> new UserNotFoundException(id)), orElse, or ifPresent, which force you to say what happens when empty. A guarded get() after isPresent is correct but usually hides a better operation.",
            },
            {
                "q": "Is Optional.empty() the same as null?",
                "a": "No. Optional.empty() is a real object that holds no value: it can be compared, stored and passed, and it equals other empties. null means no object at all - calling a method on it throws. A collection can contain Optional.empty() but should not; and Optional can never contain null, which is why Optional.of(null) throws.",
            },
            {
                "q": "When is orElseGet better than orElse?",
                "a": "When the default is expensive or has side effects. orElse(default) evaluates the default even when the Optional is present; orElseGet(supplier) calls the supplier only when empty. For a constant or cheap value orElse reads better; for a database call or object construction use orElseGet.",
            },
        ],
        "spoken_answer": (
            "Optional is a container for a return value that may be absent. It forces the caller to "
            "handle the empty case explicitly with map, flatMap, filter, orElse, orElseGet or "
            "ifPresent. The key ideas: map skips the function when empty; flatMap is for functions "
            "that already return Optional, otherwise map nests; orElse is eager while orElseGet is "
            "lazy; and get() is the anti-pattern because it throws with no context. It is meant for "
            "return types, not fields, parameters or collections, and it does not make null "
            "disappear - it makes absence visible. In a repository findById it is exactly right."
        ),
        "project_drill": [
            {
                "q": "app/domain/requirements.py models a missing value as Field(status=NOT_DISCLOSED) instead of Optional. What does that capture that Optional cannot?",
                "a": "Optional only says present or absent. Field carries a status - disclosed, not_disclosed or ambiguous - plus an evidence string. 'Not stated' and 'stated ambiguously' are different facts and drive different eligibility verdicts, so collapsing them to empty would lose information. A disclosed explicit value (even a negative one) is present, not absent.",
            },
            {
                "q": "Field.disclosed returns self.status == DISCLOSED. Why a property instead of letting callers compare the status string?",
                "a": "One definition of presence, used everywhere. Callers read field.disclosed and the status constants stay an internal detail - the same idea as isPresent(): the container decides what presence means, not each call site. It also leaves room to change the representation without touching consumers.",
            },
            {
                "q": "extract_requirements does req.deadline = req.deadline_field.value if req.deadline_field.disclosed else None. Why keep both the Field and the plain value?",
                "a": "The plain value is convenient for scoring and consumers, while the Field keeps status and evidence for the report. The unwrap is guarded by disclosed - the analogue of checking isPresent before get. Unwrapping unguarded would turn an undisclosed deadline into a misleading None value.",
            },
            {
                "q": "Requirements has min_cgpa: float | None next to cgpa: Field. Why two representations of one fact?",
                "a": "The number feeds calculations; the Field records whether it was disclosed and the evidence snippet. None alone cannot distinguish 'not disclosed' from 'no minimum', which is exactly the Optional limitation the topic warns about. The extractor only fills min_cgpa when a CGPA was actually found.",
            },
            {
                "q": "application_fee defaults to an empty string with a separate fee Field. Is that an Optional-like smell?",
                "a": "Yes. An empty string is a sentinel that mixes absent with present-but-empty, so consumers should check fee.disclosed rather than truthiness. Optional would at least force the check, but Field with a status is richer because it also says why it is absent. The lesson's point applies: absence needs an explicit representation, not a default value.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change orElse to orElseGet in the present "
            "case and explain why the calls list differs. Finally add an or_else_throw method that "
            "raises a named error and use it instead of get()."
        ),
        "common_errors": [
            "Calling get() without a presence check",
            "Using Optional for fields, parameters or collection elements",
            "Returning null from a method whose contract says Optional",
            "Wrapping an Optional in another Optional instead of using flatMap",
            "Using orElse with an expensive default",
        ],
        "modifications": [
            "Add a peek step that records each value the pipeline sees, and show that empty skips it.",
            "Replace the parse lambda with one that raises on bad input and compare map with flatMap.",
            "Add Optional.if_present_or_else(consumer, action) and write the two branches.",
        ],
        "challenge": (
            "Refactor a chain of three nullable lookups into Optional with flatMap, then write the "
            "same chain with exceptions and compare which failure is easier to diagnose."
        ),
        "interview": [
            {"q": "When would you return Optional from a method?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between map and flatMap?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is Optional.get() discouraged?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "java-jdbc": {
        "depth": "full",
        "intro": (
            "In one sentence: a prepared statement sends the SQL template once and binds values "
            "separately, so user input can never change the query's structure. This lesson "
            "implements the JDBC flow in Python with SQLite - connection, prepared insert, bound "
            "select, an injection attempt that stays data, and a transaction that rolls back."
        ),
        "what": (
            "JDBC is the Java API for relational databases: DriverManager or a DataSource gives a "
            "Connection, the connection creates Statement or PreparedStatement objects, and a "
            "ResultSet returns rows. A PreparedStatement has placeholders (?), the driver sends "
            "the template, and setX binds each value. Resources are closed with try-with-resources, "
            "and multiple statements are grouped in an explicit transaction."
        ),
        "why": (
            "Concatenating input into SQL lets a value change the query: the classic ' OR '1'='1 "
            "login bypass or the stacked drop-table payload. Binding keeps the SQL text fixed and "
            "the value typed as data, so quoting tricks are just characters. It also reuses the "
            "parsed plan, and the same discipline gives you correct transactions: commit only when "
            "everything succeeded, roll back otherwise, close always."
        ),
        "where": [
            "A login query that filters by username",
            "Batch inserts of scraped jobs in one transaction",
            "A repository findById or search with optional filters",
            "Any migration or admin script that updates several tables together",
        ],
        "how": [
            "Open a connection; in Java from DriverManager.getConnection(url) or a pooled DataSource.",
            "Create the statement: PreparedStatement sql = conn.prepareStatement('... WHERE name = ?').",
            "Bind values with setString/setInt - one per placeholder, in order.",
            "Execute: executeQuery for SELECT returns a ResultSet; executeUpdate for writes returns a count.",
            "Read rows until rs.next() is false, then close the ResultSet and the statement.",
            "For several writes: setAutoCommit(false), do the work, commit(); on any exception rollback().",
            "Close in finally or try-with-resources so a failure cannot leak the connection.",
        ],
        "tradeoffs": [
            "Prepared statements vs string building: safe and plan-cached, but identifiers (table, column) still cannot be bound and need an allowlist.",
            "Connection per request vs pool: pooling amortises connection cost but adds checkout timeouts and stale connections.",
            "Explicit transaction vs auto-commit: explicit gives atomicity across statements at the cost of holding locks longer.",
            "Fetch size and streaming vs loading all rows: memory versus round trips.",
            "ORM vs JDBC: an ORM removes boilerplate but hides the SQL; JDBC keeps control and shows the cost.",
        ],
        "architecture": [
            "application -> DataSource (pool) -> Connection",
            "Connection -> PreparedStatement (SQL template + bound parameters)",
            "PreparedStatement -> ResultSet (rows) or update count",
            "transaction boundary: autoCommit off -> commit on success / rollback on error -> close",
        ],
        "worked_example": (
            "The demo inserts three users, one of them the payload x'); DROP TABLE users; --. "
            "Because the insert uses VALUES (?, ?), the payload is stored as a literal name: the "
            "count is 3 and selecting by that exact name returns it. A concatenated query with the "
            "same payload would have closed the string and executed the drop. The select by "
            "'Ravi' returns (2, 'Ravi') whether bound or concatenated - the difference is not "
            "correctness on honest input but what happens with hostile input. Then a transaction "
            "updates Asha and inserts Meera, raises an error, and rolls back: both changes "
            "disappear. The same update committed alone persists."
        ),
        "skeleton": """import sqlite3
from contextlib import contextmanager


@contextmanager
def connection():
    # TODO: open, yield and always close
    ...


@contextmanager
def transaction(conn):
    # TODO: commit on success, rollback on error
    ...


with connection() as conn:
    cur = conn.cursor()
    cur.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
    # TODO: insert with (?, ?), never an f-string
    # TODO: show the payload stored as data
    # TODO: roll back a half-done transaction
""",
        "implementation": """import sqlite3
from contextlib import contextmanager


class JdbcError(Exception):
    pass


@contextmanager
def connection():
    \"\"\"try-with-resources: close the connection no matter what.\"\"\"
    conn = sqlite3.connect(":memory:")
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def transaction(conn):
    \"\"\"JDBC setAutoCommit(false): commit on success, rollback on any error.\"\"\"
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise


with connection() as conn:
    cur = conn.cursor()
    cur.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, role TEXT)")

    insert = "INSERT INTO users (name, role) VALUES (?, ?)"
    payload = "x'); DROP TABLE users; --"
    cur.executemany(insert, [("Asha", "admin"), ("Ravi", "engineer"), (payload, "engineer")])
    conn.commit()

    cur.execute("SELECT COUNT(*) FROM users")
    print("rows:", cur.fetchone()[0])
    cur.execute("SELECT name FROM users WHERE name = ?", (payload,))
    print("payload stored as data:", cur.fetchone()[0])

    cur.execute("SELECT id, name FROM users WHERE name = ?", ("Ravi",))
    print("bound parameter:", cur.fetchall())

    name = "Ravi"
    cur.execute("SELECT id, name FROM users WHERE name = '" + name + "'")
    print("concatenated:", cur.fetchall())

    try:
        with transaction(conn):
            cur.execute("UPDATE users SET role = 'lead' WHERE name = 'Asha'")
            cur.execute("INSERT INTO users (name, role) VALUES (?, ?)", ("Meera", "ops"))
            raise JdbcError("later step failed")
    except JdbcError as exc:
        print("rolled back:", exc)

    cur.execute("SELECT name, role FROM users ORDER BY id")
    print("after rollback:", cur.fetchall())

    with transaction(conn):
        cur.execute("UPDATE users SET role = 'lead' WHERE name = 'Asha'")
    cur.execute("SELECT name, role FROM users WHERE name = 'Asha'")
    print("after commit:", cur.fetchone())""",
        "line_notes": [
            "connection() is try-with-resources: the finally closes the connection even when the body raises.",
            "transaction() turns auto-commit off conceptually: it commits only after the block succeeds.",
            "The insert text is a constant template; the payload only ever arrives through the parameters.",
            "Selecting by the payload proves it was stored verbatim as data, not parsed as SQL.",
            "The concatenated select works for 'Ravi' - the danger is invisible on honest input.",
            "The raised error inside the transaction is caught outside, after the rollback.",
            "A commit after the second block persists the update; the first block's writes are gone.",
        ],
        "expected_output": """rows: 3
payload stored as data: x'); DROP TABLE users; --
bound parameter: [(2, 'Ravi')]
concatenated: [(2, 'Ravi')]
rolled back: later step failed
after rollback: [('Asha', 'admin'), ('Ravi', 'engineer'), ("x'); DROP TABLE users; --", 'engineer')]
after commit: ('Asha', 'lead')""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A production report shows duplicated charges after a retry. The code opens a "
            "connection, inserts an order and updates a balance with auto-commit on, and only then "
            "calls the payment API. When the API fails, the retry runs both writes again. Diagnose "
            "by tracing the transaction boundary, not by adding a dedupe query: check whether "
            "auto-commit is on, whether the API call is inside the transaction, and whether the "
            "connection is closed on the error path. Fix: setAutoCommit(false), do both writes, "
            "commit once, and roll back in the catch - or better, make the writes idempotent with a "
            "unique key. Never hold a transaction open across a remote call: it holds locks while "
            "waiting on the network. Finally prove it with a test that fails the second step and "
            "asserts that neither write survived."
        ),
        "followups": [
            {
                "q": "Can a prepared statement ever still be injectable?",
                "a": "Yes, when the SQL text itself is built from input. Parameters cannot stand in for identifiers, so ORDER BY, table names or column names concatenated from a request are injectable even with prepared statements. Use an allowlist of identifiers, and never bind a whole SQL fragment as a parameter and execute it.",
            },
            {
                "q": "Why try-with-resources instead of a finally block?",
                "a": "It closes every resource in reverse order, suppresses secondary exceptions instead of losing the original, and cannot be forgotten when a new resource is added. finally works but is easy to get wrong - a missing close on one branch leaks connections until the pool is empty.",
            },
            {
                "q": "What does auto-commit actually do?",
                "a": "Each statement runs in its own transaction and is committed when it completes. That is fine for single writes, but a multi-statement unit needs setAutoCommit(false), an explicit commit, and a rollback on failure - otherwise a crash between statements leaves half the work applied.",
            },
            {
                "q": "Why use a connection pool instead of opening a connection per request?",
                "a": "Opening a TCP connection plus authentication is expensive, so a pool reuses warm connections. The costs are checkout timeouts, stale connections (hence validation or pool ping), and leaks: a connection not returned starves every later request. The pool size must match the database's capacity, not just the app's.",
            },
            {
                "q": "What is the difference between executeQuery, executeUpdate and execute?",
                "a": "executeQuery returns a ResultSet for SELECT; executeUpdate returns the affected row count for INSERT, UPDATE or DELETE (and DDL); execute is the general form when the statement type is not known in advance, returning a boolean that says whether a ResultSet follows. Use the specific one so the intent and return type are clear.",
            },
        ],
        "spoken_answer": (
            "JDBC is the Java database API: a DataSource or DriverManager gives a Connection, the "
            "connection creates prepared statements, and a ResultSet returns rows. The central "
            "habit is to keep SQL text constant and bind every value with placeholders, because "
            "concatenation lets input change the query structure - that is SQL injection. Binding "
            "does not protect identifiers like table or column names, so those need allowlists. "
            "The second habit is resource and transaction discipline: try-with-resources to close, "
            "auto-commit off, commit on success, rollback on failure. In this repo the SQLAlchemy "
            "session_scope shows exactly that pattern - commit, rollback, close in finally."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py session_scope() commits on success, rolls back on exception and closes in finally. Map it to JDBC.",
                "a": "SessionLocal() is the connection checkout, session.commit() is conn.commit(), the except path is rollback(), and finally: session.close() is try-with-resources. The contextmanager guarantees close on every path, which is the resource discipline the topic describes.",
            },
            {
                "q": "_existing_columns binds :t for table_name but builds PRAGMA table_info({table}) with an f-string. Why is that not inconsistent?",
                "a": "table_name is a value, so it is bound. A table name in PRAGMA is an identifier, and SQL parameters cannot represent identifiers - it has to be interpolated. That is only safe because table comes from the keys of COLUMN_MIGRATIONS, a trusted internal allowlist, never from a request.",
            },
            {
                "q": "Why does app/db/base.py use NullPool for SQLite?",
                "a": "A fixed pool of 15 connections runs out when several background workers and dashboard requests overlap, and later requests wait until timeout. SQLite connections are cheap to open, so NullPool opens one per session instead of queueing for a pooled one - a deliberate choice of connection-per-use over pooling.",
            },
            {
                "q": "What do PRAGMA journal_mode=WAL and busy_timeout=30000 change for concurrent writers?",
                "a": "WAL lets readers continue while one writer works, instead of blocking each other. busy_timeout makes a writer that finds the database locked wait up to 30 seconds instead of failing immediately with 'database is locked'. Together they are the SQLite analogue of configuring isolation and lock waits.",
            },
            {
                "q": "Why is DiscoveredJob.url_hash both unique and indexed in app/db/models.py?",
                "a": "Deduplication looks a job up by its canonical URL hash on every discovery. The unique index makes that lookup fast and makes a duplicate insert fail instead of silently creating a second row - a constraint and an access path in one declaration, exactly like a unique index in DDL.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the payload to a benign name and observe that "
            "only the stored text differs. Finally remove the raise inside the transaction and "
            "explain why the rollback branch no longer runs."
        ),
        "common_errors": [
            "Building SQL with string concatenation or f-strings",
            "Forgetting to close connections and cursors",
            "Committing half a multi-statement unit",
            "Believing parameters can stand in for table or column names",
            "Holding a transaction open across a network call",
            "Catching the exception and continuing without rollback",
        ],
        "modifications": [
            "Add a second prepared statement with three placeholders and bind them out of order to show the error.",
            "Replace try-with-resources with a manual close that is skipped on exception and observe the leak.",
            "Add a unique constraint and show that a duplicate insert aborts the transaction.",
        ],
        "challenge": (
            "Write a transfer(conn, from_id, to_id, amount) that debits and credits atomically, "
            "refuses an overdraft, and is safe to retry - then prove with a forced failure that no "
            "money is lost or created."
        ),
        "interview": [
            {"q": "How do prepared statements prevent SQL injection?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you manage a transaction across several statements?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can an identifier still be injectable?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "java-spring": {
        "depth": "full",
        "intro": (
            "In one sentence: Spring is an inversion-of-control container that creates your "
            "objects (beans), injects their dependencies and routes HTTP requests to controllers - "
            "so your classes depend on interfaces, not on construction details. This lesson builds "
            "a tiny container with singleton and prototype scopes, an MVC route and a test double."
        ),
        "what": (
            "The Spring container reads bean definitions (annotations or @Bean methods), "
            "instantiates them, resolves constructor dependencies and manages their lifecycle and "
            "scope. Spring MVC adds a DispatcherServlet: an HTTP request is matched to a "
            "@Controller method, arguments are bound and validated, and the return value becomes "
            "the response body or view. Services hold business logic; repositories handle data."
        ),
        "why": (
            "Newing dependencies inside a class couples it to concrete implementations and makes "
            "tests need the real database. With injection the wiring lives in one place, "
            "implementations can be swapped (a fake repository in a test), and object lifetime is "
            "explicit: one singleton service, one controller, a new request-scoped object per "
            "request. MVC keeps HTTP concerns (status, parsing) separate from business rules."
        ),
        "where": [
            "A REST endpoint backed by a service and a repository",
            "A datasource bean configured once and shared",
            "Request-scoped authentication context",
            "A scheduler or messaging listener with injected dependencies",
        ],
        "how": [
            "Declare beans: @Component/@Service/@Repository or @Bean methods in a @Configuration class.",
            "The container scans, orders by dependency, and constructs each bean - constructor injection is preferred.",
            "Scope decides sharing: singleton (default) is one instance; prototype gives a new one per lookup; request/session are web-aware.",
            "A @Controller receives the HTTP request; @GetMapping maps method and path.",
            "The controller validates input, calls the service, and chooses a status code and body.",
            "The service depends on a repository interface, so the data layer can be replaced.",
            "In tests, swap the bean (a fake repository) and the same controller code runs unchanged.",
        ],
        "tradeoffs": [
            "DI vs new: less coupling and easier tests, at the cost of indirection - the call graph is no longer visible in the source.",
            "Singleton vs prototype: singletons are cheap but must be stateless or thread-safe; prototypes avoid shared state but cost construction.",
            "Field injection vs constructor injection: field injection is shorter but hides dependencies and blocks final fields and plain unit tests.",
            "Controller vs service responsibility: thin controllers are testable but add layers; fat controllers are quick but mix HTTP and business rules.",
            "Full Spring Boot vs a small container: auto-configuration is fast to start but can hide which bean was chosen.",
        ],
        "architecture": [
            "client -> DispatcherServlet -> handler mapping -> Controller",
            "Controller -> Service (business rules) -> Repository (data)",
            "ApplicationContext: bean definitions -> dependency graph -> singletons",
            "scopes: singleton | prototype | request | session",
        ],
        "worked_example": (
            "The container registers a repository, a service that depends on it, a controller that "
            "depends on the service, and a prototype-scoped object. GET /users/asha asks the "
            "controller, which asks the service, which asks the repository: the response is 200 "
            "with the user dict. GET /users/nobody returns 404 because the service raises and the "
            "controller maps it. Two lookups of the service are the same object (singleton), while "
            "two lookups of the request object differ (prototype). Finally a second container swaps "
            "in a fake repository: the same controller returns the test double - no code changed, "
            "only wiring."
        ),
        "skeleton": """class Repository:
    def find(self, key):
        ...


class Service:
    def __init__(self, repository):
        # TODO: store the dependency
        ...


class Controller:
    def __init__(self, service):
        ...

    def get(self, path):
        # TODO: call the service, map errors to status codes
        ...


class Container:
    # TODO: register(key, factory, scope), get(key), singleton cache
    ...


app = Container()
# TODO: wire repository -> service -> controller
""",
        "implementation": """class UserRepository:
    \"\"\"The interface a service depends on.\"\"\"

    def find_by_name(self, name):
        raise NotImplementedError


class InMemoryUserRepository(UserRepository):
    def __init__(self):
        self.users = {"asha": {"name": "asha", "role": "engineer"}}

    def find_by_name(self, name):
        return self.users.get(name)


class FakeUserRepository(UserRepository):
    def find_by_name(self, name):
        return {"name": name, "role": "test-double"}


class UserService:
    def __init__(self, repository):          # constructor injection
        self.repository = repository

    def profile(self, name):
        user = self.repository.find_by_name(name)
        if user is None:
            raise LookupError(f"user {name!r} not found")
        return user


class UserController:
    def __init__(self, service):
        self.service = service

    def get(self, path):
        name = path.rsplit("/", 1)[-1]
        try:
            return 200, self.service.profile(name)
        except LookupError as exc:
            return 404, {"error": str(exc)}


class Container:
    def __init__(self):
        self.definitions = {}
        self.singletons = {}

    def register(self, key, factory, scope="singleton"):
        self.definitions[key] = (factory, scope)

    def get(self, key):
        factory, scope = self.definitions[key]
        if scope == "singleton":
            if key not in self.singletons:
                self.singletons[key] = factory(self)
            return self.singletons[key]
        return factory(self)


app = Container()
app.register("repository", lambda c: InMemoryUserRepository())
app.register("service", lambda c: UserService(c.get("repository")))
app.register("controller", lambda c: UserController(c.get("service")))
app.register("request", lambda c: object(), scope="prototype")

routes = {"/users/": lambda path: app.get("controller").get(path)}
print("GET /users/asha:", routes["/users/"]("/users/asha"))
print("GET /users/nobody:", routes["/users/"]("/users/nobody"))
print("singleton service:", app.get("service") is app.get("service"))
print("prototype request:", app.get("request") is app.get("request"))

test_app = Container()
test_app.register("repository", lambda c: FakeUserRepository())
test_app.register("service", lambda c: UserService(c.get("repository")))
test_app.register("controller", lambda c: UserController(c.get("service")))
print("test GET:", test_app.get("controller").get("/users/asha"))""",
        "line_notes": [
            "The repository interface is what the service depends on; the concrete class is chosen at wiring time.",
            "UserService takes its dependency in the constructor and never imports a concrete repository.",
            "The controller owns HTTP concerns - path parsing and status codes - and delegates the rule to the service.",
            "Container.get constructs on first use and caches singletons, which is why two lookups return the same object.",
            "The prototype scope skips the cache: each lookup is a new object, like a request-scoped bean in a small model.",
            "The test container registers a fake repository, proving the controller and service did not need to change.",
        ],
        "expected_output": """GET /users/asha: (200, {'name': 'asha', 'role': 'engineer'})
GET /users/nobody: (404, {'error': "user 'nobody' not found"})
singleton service: True
prototype request: False
test GET: (200, {'name': 'asha', 'role': 'test-double'})""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A Spring service works in tests but throws IllegalStateException in production: "
            "'request-scoped bean used outside a request'. The service holds a request-scoped "
            "dependency (the current user) in a singleton field injected by constructor. Diagnose "
            "by following the scope of every dependency: a singleton may not capture a shorter-"
            "lived bean at construction time. Fixes, in order: pass the value as a method parameter; "
            "inject a provider (ObjectProvider or a scoped proxy) and resolve per call; or move the "
            "logic into the request-scoped bean. Also check field injection versus constructor "
            "injection - the constructor makes the mistake obvious because the object is built once. "
            "Reproduce with a test that calls the service outside an HTTP request."
        ),
        "followups": [
            {
                "q": "Why is constructor injection preferred over @Autowired fields?",
                "a": "Constructor injection makes dependencies explicit and final, fails fast if one is missing, and allows plain unit tests with new Service(fakeRepo) - no Spring context needed. Field injection hides dependencies, prevents final fields and needs reflection in tests. With a single constructor, @Autowired is optional.",
            },
            {
                "q": "What is the difference between singleton, prototype and request scope?",
                "a": "Singleton is one instance per container, the default - it must be thread-safe or stateless. Prototype creates a new instance on every lookup/injection. Request scope creates one instance per HTTP request (session per session). Shorter scopes inside longer-lived beans need a proxy or provider, otherwise you capture a stale instance.",
            },
            {
                "q": "How does Spring MVC turn a method into an HTTP response?",
                "a": "DispatcherServlet maps the request to a handler method by path, method and headers. It binds and validates arguments (@PathVariable, @RequestBody, @RequestParam), invokes the method, and handles the return: a ResponseEntity sets status and body, a @RestController object is serialised to JSON, an exception can be mapped by @ExceptionHandler to a status.",
            },
            {
                "q": "What does @Transactional do and where does it break?",
                "a": "It wraps the method in a transaction via a proxy: commit on return, rollback on runtime exceptions (by default). It breaks on self-invocation (an internal call bypasses the proxy), on checked exceptions without rollbackFor, and when a remote call or long computation keeps the transaction open. The boundary belongs on the service method, not on the controller.",
            },
            {
                "q": "Why keep controllers thin?",
                "a": "A controller should translate HTTP to a service call and back: parse, validate, choose a status. Business rules there cannot be reused by a CLI or a scheduler and are hard to test without a web context. Thin controllers plus a service layer give one place for the rule and a cheap unit test for the HTTP mapping.",
            },
        ],
        "spoken_answer": (
            "Spring is an inversion-of-control container: it builds beans, injects their "
            "dependencies and manages scope. Constructor injection is preferred because "
            "dependencies become explicit, final and testable without a context. Singleton is the "
            "default scope; prototype and request scopes are for shorter-lived state, and mixing "
            "them the wrong way is a classic production bug. Spring MVC adds a dispatcher that maps "
            "HTTP requests to controller methods, binds and validates arguments, and turns the "
            "return into a response. Controllers stay thin: services hold the rules, repositories "
            "the data access, and the interfaces between them make test doubles easy. In this repo "
            "the FastAPI wiring plays the same role - create_app registers routers, get_session is "
            "injected per request, and get_settings is a cached singleton."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py create_app() mounts routers and static dirs. How does that compare with Spring's DispatcherServlet and component scan?",
                "a": "create_app is the container wiring: include_router registers controllers, StaticFiles mounts are resource handlers, and the lifespan hook initialises the DB. Spring finds @Controller beans by scanning and routes through the DispatcherServlet; here registration is explicit. Both keep HTTP plumbing out of the service classes.",
            },
            {
                "q": "get_session in app/db/base.py is a generator used with Depends(get_session). Which Spring concepts does it combine?",
                "a": "Dependency injection plus request-scoped lifecycle. FastAPI creates a session per request, injects it into the handler, commits or rolls back at the end and closes it - the analogue of a request-scoped bean combined with @Transactional. Routes in app/api/routes.py declare session: Session = Depends(get_session) and never construct a session themselves.",
            },
            {
                "q": "get_settings() is wrapped in @lru_cache(maxsize=1) in app/config.py. Why is that a singleton bean?",
                "a": "The first call builds Settings from environment and YAML; every later call returns the same instance. That is singleton scope: one shared configuration object. The same caution applies - it is shared mutable state - and the cache is the test seam (cache_clear) when a test needs different settings.",
            },
            {
                "q": "ServerThread in app/server.py takes host, port and app_path as constructor arguments with defaults. Why does that matter for tests?",
                "a": "Constructor injection makes the dependency explicit and replaceable: a test picks a free port and can run the server in-process without touching production settings. A hard-coded global would make parallel tests collide. It is the same argument for constructor injection in Spring - testability comes from the seam, not from the framework.",
            },
            {
                "q": "tests/conftest.py builds a TestClient and an isolated database. What is the Spring equivalent?",
                "a": "It is @SpringBootTest with overridden properties: the full app is assembled, but JOB_AGENT_DATA_DIR and DATABASE_URL point at a temp directory and OLLAMA_HOST is unreachable, so the real wiring runs without external services. The per-test clean_db fixture then gives each test a fresh schema, like a transaction rolled back after each test.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the repository registration to the fake and "
            "explain which lines of the controller and service changed - none. Finally add a "
            "second controller route that returns 201 for a create call."
        ),
        "common_errors": [
            "Field injection everywhere instead of constructor injection",
            "Storing request data in a singleton bean",
            "Business logic inside the controller",
            "Injecting a concrete repository instead of an interface",
            "Assuming @Transactional works on self-invocation",
            "Creating a new container or context per request",
        ],
        "modifications": [
            "Add a second implementation of the repository and switch it at registration only.",
            "Add a @Scope-like 'request' cache to the container and show when it is cleared.",
            "Make the controller return 201 with a Location header for a create route.",
        ],
        "challenge": (
            "Extend the container to detect a circular dependency (A needs B, B needs A) and fail "
            "with a clear message instead of recursing forever, then write the test that proves it."
        ),
        "interview": [
            {"q": "Why constructor injection over field injection?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain bean scopes and when they break.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What happens to a request through Spring MVC?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "java-junit": {
        "depth": "full",
        "intro": (
            "In one sentence: a unit test arranges a small world, acts on one behaviour and "
            "asserts the result - isolated, fast and independent of order. This lesson builds a "
            "mini JUnit runner with @BeforeEach setup, parameterised cases, a boundary fake and a "
            "report that counts passes and failures."
        ),
        "what": (
            "JUnit is the Java testing framework: annotations mark tests and lifecycle hooks, "
            "assertions compare expected with actual, and a runner discovers, executes and reports "
            "them. JUnit 5 (Jupiter) adds parameterised tests, nested classes, tags and extensions. "
            "A unit test targets one behaviour of one unit, usually a class, with collaborators "
            "replaced by test doubles at the boundaries."
        ),
        "why": (
            "Tests are the executable specification of a unit and the safety net for refactoring: "
            "a failing test localises a regression before production does. They only pay off when "
            "they are trustworthy - isolated, deterministic and asserting behaviour. A flaky or "
            "over-wide test that needs a database to check arithmetic is worse than none, because it "
            "teaches the team to ignore red."
        ),
        "where": [
            "A price or tax calculation with edge cases",
            "Input validation tables: valid, invalid, empty",
            "A service with a repository or payment gateway boundary",
            "A regression test for a fixed bug",
            "A parser that should reject malformed input",
        ],
        "how": [
            "Arrange: build the object under test and its inputs; @BeforeEach for shared setup.",
            "Act: call exactly one method - the behaviour under test.",
            "Assert: assertEquals, assertTrue, assertThrows - compare the observable result, not private state.",
            "Parameterise: feed a table of cases to the same assertion instead of copy-pasting tests.",
            "Replace boundaries: a fake or mock for the database, the clock or the payment gateway - not for your own class.",
            "Isolate: a fresh instance and fresh fixtures per test so order never matters.",
            "Report: the runner records pass/fail per test and the suite fails if any test fails.",
        ],
        "tradeoffs": [
            "Many narrow tests vs few broad ones: narrow ones localise failure but cost setup; broad ones are realistic but diagnose poorly.",
            "Mocks vs fakes: mocks verify interactions but couple tests to implementation; fakes behave like the real thing and survive refactors.",
            "Coverage vs quality: coverage shows what ran, not what was asserted - 100% coverage with no assertions proves nothing.",
            "Parameterised vs explicit: a table is compact but one failing row hides which case until the message names it.",
            "Testing through the boundary vs mocking it: integration tests catch wiring bugs, unit tests are faster and more precise.",
        ],
        "architecture": [
            "test class -> lifecycle hooks (setUp/tearDown per test)",
            "test method -> arrange / act / assert",
            "assertions -> pass or AssertionError with expected vs actual",
            "runner -> discovery -> execution -> report (passed/failed)",
            "test doubles at the boundary: fake gateway, temp database, stub clock",
        ],
        "worked_example": (
            "CalculatorTest runs five tests. testAdd passes, testAddTable runs the three rows of "
            "its table (all pass), testDivide passes, testDivideByZero asserts the exception, and "
            "testFailsOnPurpose compares 4 with 5 and fails with 'expected 4 but was 5'. "
            "CheckoutTest fakes the payment gateway: paying 500 records one charge and returns "
            "tx-1; paying 0 raises before the gateway is called, so the charge list stays empty. "
            "The report shows six passes out of seven - deliberately red, because a suite that "
            "never fails is not evidence."
        ),
        "skeleton": """class Calculator:
    def add(self, a, b):
        return a + b


def assertEquals(expected, actual):
    # TODO: raise AssertionError with both values
    ...


class CalculatorTest:
    def setUp(self):
        # TODO: build the object under test
        ...

    def testAdd(self):
        # TODO: arrange, act, assert
        ...


class MiniJUnit:
    # TODO: discover test*, run setUp, record PASS/FAIL
    ...


MiniJUnit().run(CalculatorTest)
""",
        "implementation": """class Calculator:
    def add(self, a, b):
        return a + b

    def divide(self, a, b):
        return a // b


def assertEquals(expected, actual):
    if expected != actual:
        raise AssertionError(f"expected {expected!r} but was {actual!r}")


def assertRaises(expected, fn):
    try:
        fn()
    except expected:
        return
    raise AssertionError(f"expected {expected.__name__}")


def parameterized(cases):
    def wrap(fn):
        def run(self):
            for case in cases:
                fn(self, *case)
        return run
    return wrap


class FakeGateway:
    \"\"\"A test double for an external boundary, not for our own class.\"\"\"

    def __init__(self):
        self.charges = []

    def charge(self, amount):
        self.charges.append(amount)
        return "tx-1"


class Checkout:
    def __init__(self, gateway):
        self.gateway = gateway

    def pay(self, amount):
        if amount <= 0:
            raise ValueError("amount must be positive")
        return self.gateway.charge(amount)


class CalculatorTest:
    def setUp(self):
        self.calc = Calculator()

    def testAdd(self):
        assertEquals(5, self.calc.add(2, 3))

    @parameterized([(2, 3, 5), (0, 0, 0), (-1, 1, 0)])
    def testAddTable(self, a, b, expected):
        assertEquals(expected, self.calc.add(a, b))

    def testDivide(self):
        assertEquals(2, self.calc.divide(5, 2))

    def testDivideByZero(self):
        assertRaises(ZeroDivisionError, lambda: self.calc.divide(1, 0))

    def testFailsOnPurpose(self):
        assertEquals(4, self.calc.add(2, 3))


class CheckoutTest:
    def setUp(self):
        self.gateway = FakeGateway()
        self.checkout = Checkout(self.gateway)

    def testChargeIsSent(self):
        assertEquals("tx-1", self.checkout.pay(500))
        assertEquals([500], self.gateway.charges)

    def testRejectsZero(self):
        assertRaises(ValueError, lambda: self.checkout.pay(0))
        assertEquals([], self.gateway.charges)


class MiniJUnit:
    def __init__(self):
        self.results = []

    def run(self, test_class):
        names = sorted(n for n in dir(test_class) if n.startswith("test"))
        for name in names:
            instance = test_class()          # JUnit creates a new instance per test
            setup = getattr(instance, "setUp", None)
            teardown = getattr(instance, "tearDown", None)
            if setup:
                setup()
            try:
                getattr(instance, name)()
                self.results.append((name, "PASS"))
            except AssertionError as exc:
                self.results.append((name, f"FAIL: {exc}"))
            finally:
                if teardown:
                    teardown()

    def report(self):
        for name, status in self.results:
            print(f"{name}: {status}")
        passed = sum(1 for _, status in self.results if status == "PASS")
        print(f"{passed}/{len(self.results)} passed")


junit = MiniJUnit()
junit.run(CalculatorTest)
junit.run(CheckoutTest)
junit.report()""",
        "line_notes": [
            "assertEquals raises with both values, so a failure reads as expected vs actual instead of a bare assert.",
            "assertRaises fails when the call does not raise: a silent pass would hide a broken guard.",
            "The parameterised wrapper forwards the instance, so one test method covers a table of cases.",
            "FakeGateway is a boundary double with observable state - it records charges instead of contacting a payment API.",
            "The runner instantiates the test class per method, matching JUnit's default per-method lifecycle.",
            "Only AssertionError is caught as a test failure; an unexpected exception still crashes the run, which is what you want.",
            "The final count is computed from the results, not printed by each test.",
        ],
        "expected_output": """testAdd: PASS
testAddTable: PASS
testDivide: PASS
testDivideByZero: PASS
testFailsOnPurpose: FAIL: expected 4 but was 5
testChargeIsSent: PASS
testRejectsZero: PASS
6/7 passed""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A test passes alone but fails when the whole suite runs. That is shared state, not a "
            "flaky assertion: a static field, a singleton with mutable data, a database row left "
            "behind, or a test that depends on execution order. Diagnose by running the suite in "
            "different orders (-Dtest=..., or shuffle), by checking for static caches, and by "
            "printing ids of the objects under test. Fix by creating the fixture per test "
            "(@BeforeEach), resetting the shared state, and making the test assert its own setup. "
            "Never fix it with `@Order` or by sleeping - that hides the coupling and makes the "
            "suite slower and still fragile."
        ),
        "followups": [
            {
                "q": "What is the difference between a mock and a fake?",
                "a": "A mock is configured with expectations and verifies interactions - it couples the test to how collaborators are called. A fake is a working lightweight implementation (an in-memory repository, a recording gateway) that asserts on state. Prefer fakes at boundaries; mocks are fine when the interaction itself is the contract, like 'send exactly one email'.",
            },
            {
                "q": "Why does JUnit create a new test instance per method?",
                "a": "To isolate tests: instance fields cannot leak between methods, so order and parallelism are safe. The cost is that setup runs often - keep it cheap, or use @BeforeAll for expensive read-only resources. If a test relies on a field set by an earlier test, it is already broken.",
            },
            {
                "q": "What makes a good parameterised test?",
                "a": "A table of meaningful cases - boundaries, invalid input, the regression that started it - with a name that shows which row failed. Include the happy path, the edge and the error case; do not include ten rows that all exercise the same branch. The assertion stays one line so every row is checked the same way.",
            },
            {
                "q": "Is high coverage the same as high quality?",
                "a": "No. Coverage says which lines ran, not whether anything was asserted or whether the behaviour matters. A test can execute every line and assert nothing. Use coverage to find untested branches, then judge the tests themselves - a mutation tool or a review of assertions is a better quality signal.",
            },
            {
                "q": "When should a test hit a real database instead of a mock?",
                "a": "When the behaviour under test is the query itself - SQL correctness, constraints, transactions, dialect differences - a mock would only test your assumptions. Keep unit tests for arithmetic and rules, and add a thin integration layer with a real (often in-memory or containerised) database. The mistake is mocking your own repository and thinking you tested persistence.",
            },
        ],
        "spoken_answer": (
            "A unit test follows arrange, act, assert, and one test checks one behaviour. JUnit gives "
            "annotations for tests and lifecycle hooks, assertions, and parameterised cases; I "
            "prefer a fresh fixture per test so order never matters. I test at the boundaries: a "
            "fake repository or gateway for external systems, but never a mock of the class I am "
            "testing. A test should assert an observable result, not an implementation detail, and "
            "it should fail for exactly one reason. Coverage is a hint, not a quality score. In "
            "this repo the content tests are a good example: they assert properties - the graph is "
            "acyclic, generated answers do not claim a company said them - instead of counts."
        ),
        "project_drill": [
            {
                "q": "tests/conftest.py points OLLAMA_HOST at an unreachable URL before importing the app. Why?",
                "a": "The LLM is an external boundary, so the test environment makes it deterministic and offline instead of mocking our own classes. If a test accidentally calls it, it fails fast (timeout 2 seconds) rather than depending on a local server. That is a boundary stub, exactly the kind of double a unit test should use.",
            },
            {
                "q": "The clean_db fixture drops and recreates every table before each test. Which JUnit idea is that?",
                "a": "A fresh fixture per test, like @BeforeEach: no test can depend on another's leftovers. The cost is speed; the benefit is that a failure points at the test, not at the order. A test that passes alone but fails in a suite is almost always shared state.",
            },
            {
                "q": "test_prerequisite_graph_is_closed_and_acyclic walks every topic and asserts no cycle. Why is that better than asserting a count?",
                "a": "It asserts the property the curriculum needs - every prerequisite exists and the graph terminates - instead of an implementation detail. A count can pass while the graph is broken; this test fails with the offending slug. That is 'assert the result, not the implementation' in practice.",
            },
            {
                "q": "test_generated_questions_are_labelled_and_grounded asserts that 'company says' is absent from generated answers. What kind of assertion is that?",
                "a": "A guard on a behavioural invariant: generated answers must be grounded in authored topic fields and must never claim a company said something. It protects trust, not formatting, and it would catch a new generator that starts inventing authority.",
            },
            {
                "q": "test_content_has_no_integrity_problems is a single assert validate() == []. What is the trade-off?",
                "a": "It is terse and stable, and it delegates the rules to validate() so the test does not duplicate them. The downside is localisation: one aggregate failure is less specific than one test per rule. The repo accepts that because validate() returns the human-readable problem list, which the assertion prints.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then make testFailsOnPurpose pass and confirm the count "
            "changes to 7/7. Finally add a test that asserts the checkout does not call the "
            "gateway when the amount is negative, and watch it pass for the right reason."
        ),
        "common_errors": [
            "Asserting nothing and calling it a test",
            "Testing several behaviours in one method",
            "Mocking the class under test",
            "Sharing mutable fixtures between tests",
            "Depending on execution order",
            "Catching every exception in a test so it always passes",
        ],
        "modifications": [
            "Add a tearDown that records cleanup and print the order for a failing test.",
            "Add a test that fails because the assertion is wrong, and read the expected/actual message.",
            "Replace the fake gateway with a mock-style recorder and compare what each test proves.",
        ],
        "challenge": (
            "Write a parameterised test for a password validator with at least six cases covering "
            "length, digits, and a regression, then mutate the validator and show which rows fail."
        ),
        "interview": [
            {"q": "What is the difference between a unit and an integration test?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When do you mock and when do you use a fake?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you test a method that throws?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "java-maven": {
        "depth": "full",
        "intro": (
            "In one sentence: Maven is a standard project model plus an ordered lifecycle - every "
            "goal runs all phases before it, and the first failure stops the build. This lesson "
            "simulates the lifecycle, dependency scopes and nearest-wins mediation, and shows why "
            "`mvn test` is not `mvn package`."
        ),
        "what": (
            "Maven is a build and dependency-management tool driven by pom.xml. The project has a "
            "standard layout (src/main/java, src/test/java, target/), dependencies are declared by "
            "coordinates (groupId:artifactId:version) and resolved transitively, and the default "
            "lifecycle orders phases: validate, compile, test, package, verify, install, deploy. "
            "Plugins do the actual work, bound to phases."
        ),
        "why": (
            "Without a standard, every project reinvents its build script and its directory "
            "layout, and 'works on my machine' comes from unpinned dependencies. Maven makes the "
            "build reproducible: the same coordinates resolve the same tree, the same phases run in "
            "the same order, and CI can run `mvn verify` on a clean checkout. The cost is a rigid, "
            "XML-heavy model and transitive surprises."
        ),
        "where": [
            "CI running `mvn verify` on every push",
            "A test-only dependency kept off the runtime classpath",
            "A multi-module reactor: parent pom plus service and library modules",
            "The Maven wrapper pinning the build version in the repo",
        ],
        "how": [
            "pom.xml declares the coordinates, properties, dependencies and plugins of the project.",
            "The lifecycle runs phases in order; `mvn package` runs validate..package, so it also compiles and tests.",
            "The first failing phase stops the build - a failed test means no jar.",
            "Dependencies resolve transitively; scopes decide which classpath they join.",
            "Nearest definition wins in version mediation; the first declared wins a tie.",
            "Plugins are bound to phases (compiler, surefire for tests, jar for packaging, failsafe for integration tests).",
            "`mvn install` puts the artifact in the local repository for other projects; `deploy` publishes it.",
        ],
        "tradeoffs": [
            "Convention vs flexibility: the standard layout is free structure, but unusual builds fight it.",
            "Transitive dependencies vs explicit ones: less declaration, more surprise upgrades and conflicts.",
            "Scope richness vs confusion: test/provided/runtime keep the classpaths correct but surprise people at run time.",
            "Incremental vs clean builds: incremental is fast, `mvn clean verify` is trustworthy.",
            "Maven vs Gradle: Maven is declarative and stable; Gradle is faster and scriptable at the cost of logic in the build.",
        ],
        "architecture": [
            "pom.xml -> project model (coordinates, dependencies, plugins)",
            "local repository (~/.m2) + remote repositories -> resolved artifacts",
            "lifecycle: validate -> compile -> test -> package -> verify -> install -> deploy",
            "plugins bound to phases -> compiler, surefire, jar, failsafe",
            "reactor: multi-module build order",
        ],
        "worked_example": (
            "`mvn package` prints validate, compile, test and package, then BUILD SUCCESS - it never "
            "reaches verify or install. `mvn test` runs validate, compile and test: still compiles "
            "main code, but produces no jar. A failing test stops `mvn install` after the test "
            "phase with BUILD FAILURE. For scopes, a test-scoped dependency is on the test "
            "classpath only: compile=no, package=no, test=yes, while provided is compiled against "
            "but not packaged. Finally transitive mediation: app depends on lib-a and lib-b, both "
            "need lib-c (1.0 and 2.0); the first path wins, so lib-c resolves to 1.0."
        ),
        "skeleton": """PHASES = ["validate", "compile", "test", "package", "verify", "install"]


class Maven:
    def __init__(self, fail_at=None):
        self.fail_at = fail_at
        self.completed = []

    def run(self, goal):
        # TODO: run every phase up to and including goal
        # TODO: raise BuildFailure at fail_at
        ...


Maven().run("package")
try:
    Maven(fail_at="test").run("install")
except Exception as exc:
    print(exc)
""",
        "implementation": """PHASES = ["validate", "compile", "test", "package", "verify", "install"]

PLUGINS = {
    "compile": "maven-compiler-plugin -> target/classes",
    "test": "maven-surefire-plugin -> run JUnit tests",
    "package": "maven-jar-plugin -> target/app-1.0.jar",
    "verify": "maven-failsafe-plugin -> integration tests",
}


class BuildFailure(Exception):
    pass


class Maven:
    def __init__(self, fail_at=None):
        self.fail_at = fail_at
        self.completed = []

    def run(self, goal):
        stop = PHASES.index(goal)
        print(f"$ mvn {goal}")
        for phase in PHASES[:stop + 1]:
            action = PLUGINS.get(phase, "default lifecycle binding: " + phase)
            print(f"[{phase}] {action}")
            if phase == self.fail_at:
                raise BuildFailure(f"BUILD FAILURE after {phase}")
            self.completed.append(phase)
        print("BUILD SUCCESS")


print("-- mvn package stops before verify and install --")
Maven().run("package")

print("-- mvn test also compiles, but never packages --")
build = Maven()
build.run("test")
print("completed:", build.completed)

print("-- a failing test stops the build --")
try:
    Maven(fail_at="test").run("install")
except BuildFailure as exc:
    print(exc)

SCOPES = {
    # scope -> (compile classpath, packaged runtime, test classpath)
    "compile": ("yes", "yes", "yes"),
    "provided": ("yes", "no", "yes"),
    "runtime": ("no", "yes", "yes"),
    "test": ("no", "no", "yes"),
}

print("-- dependency scopes --")
for scope, (compiled, packaged, tested) in SCOPES.items():
    print(f"{scope:8} compile={compiled} package={packaged} test={tested}")

GRAPH = {
    "app": [("lib-a", "1.0"), ("lib-b", "1.0")],
    "lib-a": [("lib-c", "1.0")],
    "lib-b": [("lib-c", "2.0")],
}


def resolve(root):
    \"\"\"Nearest definition wins; ties go to the first declared.\"\"\"
    chosen = {}
    queue = [(name, version) for name, version in GRAPH[root]]
    while queue:
        name, version = queue.pop(0)
        if name in chosen:
            continue
        chosen[name] = version
        queue.extend(GRAPH.get(name, []))
    return chosen


print("-- transitive mediation --")
print("resolved:", resolve("app"))""",
        "line_notes": [
            "PHASES is ordered: the index of the goal decides how many phases run.",
            "The loop slices up to goal inclusive - that is the lifecycle contract in one line.",
            "A failing phase raises before its name is appended, so completed shows what actually succeeded.",
            "The test failure aborts install: no package, verify or install happens.",
            "The scope table is the classpath truth: provided is compiled against but not packaged; test is test-only.",
            "Resolution is breadth-first, so the nearest path claims a version first; already-chosen artifacts are skipped.",
        ],
        "expected_output": """-- mvn package stops before verify and install --
$ mvn package
[validate] default lifecycle binding: validate
[compile] maven-compiler-plugin -> target/classes
[test] maven-surefire-plugin -> run JUnit tests
[package] maven-jar-plugin -> target/app-1.0.jar
BUILD SUCCESS
-- mvn test also compiles, but never packages --
$ mvn test
[validate] default lifecycle binding: validate
[compile] maven-compiler-plugin -> target/classes
[test] maven-surefire-plugin -> run JUnit tests
BUILD SUCCESS
completed: ['validate', 'compile', 'test']
-- a failing test stops the build --
$ mvn install
[validate] default lifecycle binding: validate
[compile] maven-compiler-plugin -> target/classes
[test] maven-surefire-plugin -> run JUnit tests
BUILD FAILURE after test
-- dependency scopes --
compile  compile=yes package=yes test=yes
provided compile=yes package=no test=yes
runtime  compile=no package=yes test=yes
test     compile=no package=no test=yes
-- transitive mediation --
resolved: {'lib-a': '1.0', 'lib-b': '1.0', 'lib-c': '1.0'}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A build fails on CI but passes locally with 'NoSuchMethodError' at run time, not at "
            "compile time. That is a dependency conflict: two paths pull different versions of the "
            "same library and mediation chose an older one than the code expects. Diagnose with "
            "`mvn dependency:tree -Dincludes=group:artifact` - never by guessing from the pom - and "
            "confirm which version is on the classpath. Fix by declaring the desired version at the "
            "top level (nearest wins), importing a BOM in dependencyManagement, or excluding the "
            "stale transitive path, then re-run `mvn clean verify`. If it only fails on CI, also "
            "check the Maven wrapper version and whether the local repository had a stale snapshot."
        ),
        "followups": [
            {
                "q": "Does mvn package run the tests?",
                "a": "Yes. Phases are cumulative: package runs validate, compile, test and package. `mvn test` stops after test; `mvn package -DskipTests` packages without running them (and -Dmaven.test.skip=true also skips compiling them). CI usually wants `mvn clean verify`, which also runs integration checks.",
            },
            {
                "q": "What do Maven scopes actually change?",
                "a": "They decide which classpath a dependency joins and whether it is transitive. compile is everywhere; provided is compile and test but not packaged; runtime is runtime and test only; test is test only and not transitive to consumers. `import` is special: only in dependencyManagement for BOMs. Wrong scope gives ClassNotFound at run time or bloats the artifact.",
            },
            {
                "q": "How does Maven choose between two versions of the same dependency?",
                "a": "Nearest definition wins: the version at the shallowest depth in the dependency graph. At equal depth the first declaration wins. That is why a direct declaration overrides a transitive one - and why a dependency omitted by another path can silently downgrade. dependency:tree is the ground truth; exclusions and dependencyManagement are the controls.",
            },
            {
                "q": "Why commit the Maven wrapper?",
                "a": "mvnw plus .mvn/wrapper pins the Maven version, so every developer and CI runs the same build tool without installing it. It is the same reproducibility argument as pinning dependencies: the build must not depend on someone's machine configuration.",
            },
            {
                "q": "What is the difference between install and deploy?",
                "a": "install copies the artifact to the local repository (~/.m2) for other local projects; deploy uploads it to a remote repository for everyone. Both run all earlier phases, including tests, which is why a failed test blocks them. `mvn install -DskipTests` is a common local shortcut.",
            },
        ],
        "spoken_answer": (
            "Maven is a standard project model plus a lifecycle. You declare coordinates, "
            "dependencies and plugins in the pom, and Maven resolves the dependency tree and runs "
            "phases in order: validate, compile, test, package, verify, install, deploy. The key "
            "consequence is that every goal includes the earlier phases, so `mvn package` also "
            "tests, and the first failure stops everything. Scopes - compile, provided, runtime, "
            "test - decide the classpaths, and transitive versions are mediated by nearest wins, "
            "which is the source of most 'works locally' surprises. For reproducibility I pin the "
            "wrapper and versions and run clean verify in CI. In this repo the equivalent discipline "
            "is requirements.txt pinning exact versions and the setup script installing them."
        ),
        "project_drill": [
            {
                "q": "requirements.txt pins exact versions with ==. How does that map to Maven?",
                "a": "It is the reproducibility discipline: the same resolution on every machine. Maven mediates versions from ranges and transitive dependencies, so teams inspect dependency:tree and pin via dependencyManagement or the wrapper. Exact pins trade easy upgrades for a build you can trust - the same trade-off as Maven's strict lifecycle.",
            },
            {
                "q": "scripts/setup_windows.ps1 creates a venv, installs requirements.txt, then runs app.cli init-db. Which Maven phases are those?",
                "a": "Venv creation is toolchain setup, akin to having Maven itself; pip install is dependency resolution for the compile classpath; init-db is runtime bootstrap, not a lifecycle phase. pytest would be the test phase. The point is the same: setup is scripted and repeatable instead of a README full of manual steps.",
            },
            {
                "q": "scripts/start.ps1 prefers .venv\\Scripts\\python.exe and falls back to python. Why?",
                "a": "It pins the environment: use the project interpreter when it exists, otherwise the system one. Maven's wrapper does exactly this for the build tool - the version is part of the repository, so the build does not depend on what is installed globally.",
            },
            {
                "q": "requirements.txt mixes runtime and test dependencies (pytest at the bottom). What does Maven do better?",
                "a": "Maven scopes: a test dependency is not on the runtime classpath and not transitive to consumers. requirements.txt has no scopes, so a production install also pulls pytest unless you split files or use extras. Comments in the file document the intent but are not enforced.",
            },
            {
                "q": "deep_topics.py imports every deep_part_*.py and a broken batch raises. How is that like a multi-module Maven build?",
                "a": "Each batch is a module that must import and validate; the aggregator is the reactor. A missing batch is skipped, but a broken one fails the whole import - fail fast instead of silently shipping a partial curriculum. Maven's reactor behaves the same way: one failed module stops the build rather than producing a half-updated set of artifacts.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then run `Maven().run('verify')` and explain the extra "
            "lines. Finally change fail_at to 'package' and see which phases completed."
        ),
        "common_errors": [
            "Thinking `mvn test` is the same as `mvn package`",
            "Declaring a test library in compile scope",
            "Blaming the code for a transitive version conflict",
            "Running deploy when install was meant (or vice versa)",
            "Ignoring the wrapper and relying on the local Maven version",
            "Skipping tests in CI to make the build green",
        ],
        "modifications": [
            "Add a `deploy` phase and show that `mvn install` does not run it.",
            "Add a conflict where a direct dependency overrides a transitive one and print the tree.",
            "Add a `-DskipTests` flag to the simulator and show that package still runs.",
        ],
        "challenge": (
            "Given a pom with two conflicting transitive versions and a failing runtime test, "
            "write the dependency:tree reasoning that identifies the culprit and the minimal fix "
            "(exclusion, direct pin or BOM)."
        ),
        "interview": [
            {"q": "What happens when you run mvn package?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Explain Maven dependency scopes.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you resolve a version conflict?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "go-types": {
        "depth": "full",
        "intro": (
            "In one sentence: Go builds types from structs and methods with receivers - no class "
            "hierarchy - and interfaces are satisfied implicitly by a method set. This lesson shows "
            "value versus pointer receivers, the zero value, implicit interface satisfaction and "
            "embedding as composition."
        ),
        "what": (
            "A Go type is a named set of values: a struct is a record of fields, a method is a "
            "function with a receiver, and an interface is a method set. Any type with those "
            "methods satisfies the interface - no `implements` declaration. Embedding a type in a "
            "struct promotes its fields and methods: composition, not inheritance."
        ),
        "why": (
            "The design avoids deep hierarchies: small interfaces compose, concrete structs own "
            "their data, and methods can be added where they belong. Receivers make the "
            "copy-or-share decision explicit in every signature - a value receiver cannot mutate the "
            "caller, a pointer receiver can. Understanding that distinction prevents the classic "
            "'my method changed nothing' bug."
        ),
        "where": [
            "An io.Writer implementation over a buffer or file",
            "A service struct holding its dependencies as fields",
            "A domain type with a String() method for logging",
            "An interface defined at the consumer, satisfied by several fakes",
        ],
        "how": [
            "Declare a named type: type Point struct { X, Y int }.",
            "Attach methods with a receiver: func (p Point) Length() int is a value receiver; func (p *Point) Scale(n int) is a pointer receiver.",
            "A value receiver gets a copy - mutations are lost unless the method returns a new value.",
            "A pointer receiver receives the address - it can mutate the caller's value when the value is addressable.",
            "An interface is a method set: type Writer interface { Write([]byte) (int, error) }.",
            "Satisfaction is implicit: any type with the methods is a Writer, checked at assignment or call time.",
            "Embed: type Service struct { *Logger } promotes Logger's methods to Service.",
        ],
        "tradeoffs": [
            "Value receiver vs pointer receiver: values are safe and copy-consistent; pointers avoid copies and allow mutation. Be consistent per type, and remember methods with pointer receivers are not in the value's method set.",
            "Small interfaces vs large ones: small interfaces (io.Writer) compose and are easy to fake; large ones are hard to implement and hard to test.",
            "Embedding vs named field: embedding promotes methods and reads shorter, but it exposes the whole API and can create ambiguity; a named field is explicit.",
            "Implicit interfaces vs explicit declarations: implicit gives decoupling, but errors surface at the assignment, not the declaration.",
            "Structs by value vs pointers: values remove aliasing but copies cost; pointers share but invite accidental mutation and nil dereferences.",
        ],
        "architecture": [
            "type definition -> struct fields / underlying type",
            "method set -> value receiver methods (T) + pointer receiver methods (*T)",
            "interface -> method set -> implicit satisfaction at use site",
            "embedding -> promoted fields and methods -> composition",
        ],
        "worked_example": (
            "Point(3, 4) has length^2 25. A copied Point scaled in place becomes Point(30, 40) "
            "while the original stays (3, 4) - a value receiver would see the same copy. Calling the "
            "same method on p itself mutates p. The zero value Point() is (0, 0): every field has "
            "its zero. ListWriter has a write method, log_line accepts anything that has one, and "
            "isinstance(list_writer, Writer) is False while hasattr is True - satisfaction is "
            "implicit, not nominal. Finally Service embeds Logger, so service.log resolves to the "
            "logger's method through promotion."
        ),
        "skeleton": """from dataclasses import dataclass


@dataclass
class Point:
    x: int
    y: int

    def length_squared(self):
        # TODO: value receiver
        ...

    def scale_in_place(self, factor):
        # TODO: pointer receiver - mutate
        ...


class Writer:
    def write(self, text):
        # TODO: the interface method set
        ...


class ListWriter:
    # TODO: implement write, then call a function that accepts any Writer
    ...
""",
        "implementation": """from dataclasses import dataclass, replace


@dataclass
class Point:
    x: int = 0
    y: int = 0

    def length_squared(self):                 # value receiver
        return self.x ** 2 + self.y ** 2

    def scaled(self, factor):                # value receiver: returns a new value
        return Point(self.x * factor, self.y * factor)

    def scale_in_place(self, factor):        # pointer receiver: mutates this value
        self.x *= factor
        self.y *= factor


p = Point(3, 4)
print("length^2:", p.length_squared())

# A value receiver works on a copy: mutating the copy cannot change p.
copy = replace(p)
copy.scale_in_place(10)
print("scaled copy:", copy)
print("original untouched:", p)

# A pointer receiver mutates the caller's value.
p.scale_in_place(10)
print("after pointer receiver:", p)

# The zero value: every field has its zero.
print("zero value:", Point())


class Writer:
    \"\"\"An interface is just a method set.\"\"\"

    def write(self, text):
        raise NotImplementedError


class ListWriter:
    def __init__(self):
        self.lines = []

    def write(self, text):
        self.lines.append(text)


def log_line(writer, text):
    writer.write(text + "\\n")


list_writer = ListWriter()
log_line(list_writer, "hello")
print("through the interface:", list_writer.lines)

# Satisfaction is implicit: no "implements Writer" anywhere.
print("is Writer subclass:", isinstance(list_writer, Writer))
print("has the method set:", hasattr(list_writer, "write"))


class Logger:
    def __init__(self, prefix):
        self.prefix = prefix

    def log(self, message):
        return f"[{self.prefix}] {message}"


class Service:
    def __init__(self, logger, name="svc"):
        self.logger = logger        # embedded field
        self.name = name

    def __getattr__(self, item):
        # Embedding promotes the inner type's methods.
        return getattr(self.logger, item)


service = Service(Logger("db"))
print("promoted method:", service.log("connected"))
print("service name:", service.name)""",
        "line_notes": [
            "The receiver is the first parameter: self in Python, (p Point) or (p *Point) in Go.",
            "length_squared reads only - a value receiver is the honest choice.",
            "scaled returns a new Point instead of mutating: value semantics made explicit.",
            "scale_in_place mutates, so on a copy it proves the copy is independent.",
            "Calling the same method on p mutates p: the receiver is the difference, not the method body.",
            "Point() is the zero value: fields default to 0, which is why Go types are usable without constructors.",
            "log_line only needs write, so it accepts ListWriter without inheriting from Writer.",
            "isinstance is False but the call works: Go satisfies interfaces structurally, not nominally.",
            "__getattr__ delegates to the embedded logger, which is method promotion in Python.",
        ],
        "expected_output": """length^2: 25
scaled copy: Point(x=30, y=40)
original untouched: Point(x=3, y=4)
after pointer receiver: Point(x=30, y=40)
zero value: Point(x=0, y=0)
through the interface: ['hello\\n']
is Writer subclass: False
has the method set: True
promoted method: [db] connected
service name: svc""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A method that is supposed to update a struct does nothing: `func (c Config) Set(k, v "
            "string) { c.values[k] = v }` and the caller sees no change. Diagnose by checking the "
            "receiver: a value receiver gets a copy, so the map field may still share the backing "
            "map while reassigning a field does not. Print the address (&c) inside and outside - "
            "different addresses prove a copy. Fix by making the receiver a pointer (func (c "
            "*Config)) or returning the new value. Check every method of the type: mixed receivers "
            "are a smell, and a method with a pointer receiver is not in the value's method set, "
            "which can silently break interface satisfaction."
        ),
        "followups": [
            {
                "q": "When do you use a pointer receiver?",
                "a": "When the method mutates the receiver, when the struct is large enough that copying costs, or when consistency demands it (if one method needs a pointer, use pointers for all of them). Use a value receiver for small immutable values. The method set matters: *T has both receiver kinds, T only value receivers - so a value stored in an interface may not satisfy the interface if the method has a pointer receiver.",
            },
            {
                "q": "What is the zero value and why does it matter?",
                "a": "Every Go type has a default value when declared without initialisation: 0, false, empty string, nil for pointers/slices/maps, and a struct with every field zeroed. Well-designed types are usable at their zero value (a bytes.Buffer needs no constructor), which removes whole classes of 'not initialised' bugs. The zero-value map is the exception: reading is fine, writing panics - use make.",
            },
            {
                "q": "How is embedding different from inheritance?",
                "a": "Embedding copies the embedded type's fields and promotes its methods at compile time: it is composition with syntactic sugar, not a subtype relationship. There is no overriding - if the outer type defines the same method, it shadows; the outer type is not assignable to the inner type's interface automatically beyond the promoted method set. No virtual dispatch, no base-class pointer.",
            },
            {
                "q": "What is an interface method set?",
                "a": "The set of methods a type must have to satisfy the interface. For T it is the value-receiver methods; for *T it is value plus pointer-receiver methods. That is why a pointer type often satisfies an interface while the value does not. Interfaces are satisfied implicitly, checked when the value is assigned or passed.",
            },
            {
                "q": "Why does Go have no classes or inheritance?",
                "a": "Because composition plus small interfaces covers the use cases with less coupling: structs hold data, methods attach behaviour, embedding reuses implementation, interfaces describe capability. Deep hierarchies make change expensive and testing hard; Go prefers many small types and interfaces defined by the consumer.",
            },
        ],
        "spoken_answer": (
            "Go has named types, structs and methods with receivers, but no class hierarchy. A "
            "method is a function whose first parameter is the receiver: a value receiver gets a "
            "copy, a pointer receiver gets the address and can mutate. That is the single most "
            "important distinction - it explains why an update method silently does nothing. "
            "Interfaces are method sets and are satisfied implicitly: if the type has the methods, "
            "it fits, with no implements keyword. Embedding composes types and promotes methods, "
            "but it is not inheritance. Zero values make types usable without constructors, and "
            "the method set of T versus *T decides interface satisfaction. In this repo the "
            "dataclasses in requirements.py show the same ideas: fields as struct, methods on the "
            "type, and explicit delegation instead of promotion."
        ),
        "project_drill": [
            {
                "q": "Field in app/domain/requirements.py is a dataclass with a disclosed method. How is that a Go struct with a method?",
                "a": "The fields are the struct and disclosed is a method on the receiver. It only reads state, which maps to a value receiver. as_dict also returns a new dict instead of mutating, the same immutable-style method design.",
            },
            {
                "q": "Requirements.as_dict calls each field's as_dict(). Is that embedding and promotion?",
                "a": "It is explicit delegation, not promotion. Requirements holds many Field values and calls each one's method by name. Go embedding would promote an inner method so the outer type could call it directly, but with many embedded types the names would collide - explicit delegation is the composition analogue without the promotion magic.",
            },
            {
                "q": "extract_requirements builds one Requirements and mutates its fields (req.degrees, req.degree = ...). Is that value or pointer semantics?",
                "a": "Pointer semantics: the function mutates a shared object and returns it. If Requirements were a Go struct passed by value, those assignments would modify a copy and be lost - the classic value-receiver bug. Python objects are references, so the mutation is visible to the caller.",
            },
            {
                "q": "Requirements is a @dataclass, which generates __init__, __eq__ and __repr__. How does that differ from Go structs?",
                "a": "Go has no generated boilerplate at the language level: struct literals, field-wise comparability for comparable fields, and zero values are built in, and there are no constructors unless you write them. The dataclass is closer to a Go struct plus generated helpers, but it is mutable and needs default_factory for per-instance defaults, while a Go struct's zero value is ready to use.",
            },
            {
                "q": "Field.value is typed Any and can hold a bool, list, string or None. Is that Go's any?",
                "a": "Yes - any is interface{} and holds any value, losing static type checking; use sites need type switches or assertions. The repo compensates with status and as_dict normalisation (datetime to isoformat). A Go design would more likely use a generic or separate typed fields, which is the trade-off between flexibility and safety.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then remove the replace() copy and call scale_in_place on p "
            "directly, and explain why the original line changes. Finally add a String()-style "
            "__str__ method and show it is promoted through Service."
        ),
        "common_errors": [
            "Using a value receiver for a mutating method",
            "Mixing pointer and value receivers on one type",
            "Expecting embedding to behave like inheritance",
            "Writing to a nil map",
            "Assuming a value receiver can change the caller's struct",
            "Declaring huge interfaces instead of small ones",
        ],
        "modifications": [
            "Add a method with a pointer receiver and show it is missing from the value's method set.",
            "Replace __getattr__ promotion with an explicit field access and compare readability.",
            "Add a Stringer-like __str__ to Point and print it inside an f-string.",
        ],
        "challenge": (
            "Design a small Store interface with two implementations - memory and a fake - and a "
            "service that embeds one. Prove with tests that the service works with either and "
            "that a pointer-receiver method is not accidentally lost."
        ),
        "interview": [
            {"q": "Value versus pointer receiver - when each?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How does Go satisfy interfaces?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is embedding and how is it different from inheritance?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
