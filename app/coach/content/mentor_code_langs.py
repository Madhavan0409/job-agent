"""Canonical teaching implementations for the java, javascript, go and systems tracks.

Every snippet is runnable Python: it demonstrates the concept with the standard
library and names the original-language construct in a comment where that helps.
Each snippet was verified by exec() before being added here.

Skipped slugs: none (every slug in these four tracks has a verified snippet).
"""

from __future__ import annotations

from typing import Any

IMPLEMENTATIONS: dict[str, dict[str, Any]] = {
    # --- java ---------------------------------------------------------------
    "java-basics": {
        "language": "Python",
        "code": """# JDK = tools + libraries; JVM = the runtime that executes bytecode.
class JVM:
    def __init__(self, program):
        self.program, self.stack, self.pc = program, [], 0

    def run(self):
        while self.pc < len(self.program):
            op, *arg = self.program[self.pc]
            self.pc += 1
            if op == "push":
                self.stack.append(arg[0])
            elif op == "add":
                self.stack.append(self.stack.pop() + self.stack.pop())
            elif op == "mul":
                self.stack.append(self.stack.pop() * self.stack.pop())
            elif op == "print":
                print("result =", self.stack.pop())

# javac compiles "2 + 3 * 4" to bytecode; java runs it on the JVM.
bytecode = [("push", 2), ("push", 3), ("push", 4), ("mul",), ("add",), ("print",)]
JVM(bytecode).run()""",
    },
    "java-types": {
        "language": "Python",
        "code": """# Java has 8 primitives and a wrapper class for each; autoboxing converts.
class Integer:
    _cache = {}

    def __new__(cls, value):
        if -128 <= value <= 127:              # Integer cache range
            if value not in cls._cache:
                obj = super().__new__(cls)
                obj.value = value
                cls._cache[value] = obj
            return cls._cache[value]
        obj = super().__new__(cls)
        obj.value = value
        return obj

a, b = Integer(100), Integer(100)
c, d = Integer(1000), Integer(1000)
print("Integer(100) is Integer(100):", a is b)
print("Integer(1000) is Integer(1000):", c is d)
print("equals, not ==:", c.value == d.value)
print("unboxed arithmetic:", a.value + 1)""",
    },
    "java-strings": {
        "language": "Python",
        "code": """# Java String is immutable: every + creates a new object.
s = "java"
t = s + "-strings"
print("original unchanged:", s, "| new string:", t)

# StringBuilder mutates one buffer instead of copying on every append.
class StringBuilder:
    def __init__(self):
        self.parts = []
    def append(self, text):
        self.parts.append(text)
        return self
    def __str__(self):
        return "".join(self.parts)

builder = StringBuilder()
for word in ["java", "-", "strings"]:
    builder.append(word)
print("builder:", builder)

# In a loop, + copies the whole string each time; the builder does not.
joined = ""
for i in range(5):
    joined += str(i)
print("repeated +:", joined)""",
    },
    "java-collections": {
        "language": "Python",
        "code": """# Java's collections framework maps onto Python's built-ins.
array_list = []                     # ArrayList: resizable array
hash_map = {}                       # HashMap: key -> value
hash_set = set()                    # HashSet: unique elements

for name in ["go", "java", "python", "java"]:
    array_list.append(name)
    hash_map[name] = hash_map.get(name, 0) + 1
    hash_set.add(name)

tree_map = dict(sorted(hash_map.items()))     # TreeMap: sorted keys
print("ArrayList:", array_list)
print("HashMap:", hash_map)
print("TreeMap keys:", list(tree_map))
print("HashSet:", sorted(hash_set))
print("contains:", "go" in hash_set)
print("getOrDefault:", hash_map.get("rust", 0))""",
    },
    "java-generics": {
        "language": "Python",
        "code": """# Java generics are a compile-time check; the JVM erases the type argument.
from typing import Generic, TypeVar

T = TypeVar("T")

class Box(Generic[T]):
    def __init__(self, item: T) -> None:
        self.item = item

def first(items: list[T]) -> T:
    return items[0]

box: Box[int] = Box(42)
print("first:", first([10, 20, 30]))
print("boxed:", box.item)

# Erasure: nothing stops a String at runtime inside a Box[int].
box.item = "a String in a Box[int]"
print("after erasure:", box.item)
print("raw type still works:", Box("untyped").item)""",
    },
    "java-exceptions": {
        "language": "Python",
        "code": """# Java: checked exceptions must be declared or handled; unchecked ones need not.
class Exception_(Exception):
    pass

class IOException(Exception_):        # checked
    pass

class RuntimeException(Exception_):   # unchecked
    pass

def read_config(path):                # throws IOException
    if not path:
        raise IOException("path is empty")
    return "config:" + path

def parse(text):                      # NumberFormatException is unchecked
    return int(text)

try:
    print(read_config("app.yaml"))
except IOException as exc:            # the caller is forced to handle it
    print("handled checked:", exc)

try:
    parse("not a number")
except ValueError as exc:             # equivalent of an unchecked exception
    print("unchecked bubbled up:", type(exc).__name__)""",
    },
    "java-oop": {
        "language": "Python",
        "code": """# Inheritance is "is-a"; composition is "has-a" and usually ages better.
class Engine:
    def start(self):
        return "engine on"

class Vehicle:
    def move(self):
        return "moving"

class Car(Vehicle):                   # inheritance
    def __init__(self):
        self.engine = Engine()        # composition
    def drive(self):
        return self.engine.start() + ", " + self.move()

class ElectricCar:                    # composition without inheritance
    def __init__(self):
        self.engine = Engine()
    def drive(self):
        return self.engine.start() + " quietly"

print("car:", Car().drive())
print("electric:", ElectricCar().drive())""",
    },
    "java-interfaces": {
        "language": "Python",
        "code": """from abc import ABC, abstractmethod

class Greeter(ABC):                      # interface
    @abstractmethod
    def greet(self): ...

    def greet_twice(self):               # default method
        return self.greet() + " " + self.greet()

class English(Greeter):
    def greet(self):
        return "hello"

class BaseService(ABC):                  # abstract class: state + template
    def __init__(self, name):
        self.name = name

    @abstractmethod
    def run(self): ...

    def describe(self):
        return self.name + ": " + self.run()

class JobService(BaseService):
    def run(self):
        return "jobs processed"

print(English().greet_twice())
print(JobService("worker").describe())""",
    },
    "java-concurrency": {
        "language": "Python",
        "code": """import threading

# Java: synchronized gives mutual exclusion; volatile guarantees visibility.
counter = 0
lock = threading.Lock()            # like synchronized (this)
stop = threading.Event()          # like volatile boolean

def worker():
    global counter
    for _ in range(1000):
        with lock:
            counter += 1

threads = [threading.Thread(target=worker) for _ in range(4)]
[t.start() for t in threads]
[t.join() for t in threads]
print("counter without races:", counter)

# volatile: a write in one thread is seen by the others.
seen = []
reader = threading.Thread(target=lambda: seen.append(stop.wait(1)))
reader.start()
stop.set()
reader.join()
print("volatile flag observed:", seen)""",
    },
    "java-executor": {
        "language": "Python",
        "code": """import time
from concurrent.futures import ThreadPoolExecutor

# Executors.newFixedThreadPool(2): a pool that reuses two threads.
def task(n):
    time.sleep(0.01)                  # pretend to do I/O
    return n * n

with ThreadPoolExecutor(max_workers=2) as pool:      # executor.close()
    futures = [pool.submit(task, n) for n in range(1, 6)]
    results = [future.result() for future in futures]  # Future.get()
print("squares:", results)

# invokeAll / map: submit everything and block until all are done.
with ThreadPoolExecutor(max_workers=3) as pool:
    print("cubes:", list(pool.map(lambda n: n ** 3, range(1, 6))))

# Submitting after shutdown is rejected, like a closed ExecutorService.
pool = ThreadPoolExecutor(max_workers=1)
pool.shutdown()
try:
    pool.submit(task, 1)
except RuntimeError as exc:
    print("rejected:", exc)""",
    },
    "java-memory": {
        "language": "Python",
        "code": """import gc
import sys

# Stack: locals of a running method. Heap: every object created with new.
class Node:
    def __init__(self, name):
        self.name, self.child = name, None
    def __repr__(self):
        return "Node(" + self.name + ")"

root = Node("root")
root.child = Node("child")
print("reachable:", root, "->", root.child)

# A cycle with no external references is garbage the GC can collect.
root.child.child = root
del root
freed = gc.collect()
print("cycle collected:", freed > 0)

# Stack references are copied; heap objects are shared.
a = [1, 2, 3]            # reference on the stack, list on the heap
b = a                   # copies the reference, not the object
b.append(4)
print("same object:", a is b, a)

# Refcount approximates "how many references point at this heap object".
print("references:", sys.getrefcount(a) >= 2)""",
    },
    "java-streams": {
        "language": "Python",
        "code": """# Java streams: source -> lazy intermediate ops -> terminal op.
def source(items):
    for item in items:
        yield item

def map_(fn, items):
    for item in items:
        yield fn(item)

def filter_(pred, items):
    for item in items:
        if pred(item):
            yield item

trace = []
def peek(label, items):
    for item in items:
        trace.append(label)
        yield item

pipeline = filter_(lambda n: n % 2 == 0,
                   peek("mapped", map_(lambda n: n * n, source(range(8)))))
print("nothing ran yet:", trace)
result = list(pipeline)              # terminal operation: collect
print("even squares:", result)
print("elements processed:", len(trace))

# Short-circuiting terminal ops stop pulling early.
print("first square > 20:", next(filter(lambda n: n > 20, map(lambda n: n * n, range(10)))))""",
    },
    "java-optional": {
        "language": "Python",
        "code": """# Java Optional<T>: a container that is either present or empty.
class Optional:
    def __init__(self, value):
        self.value = value
    @classmethod
    def of(cls, value):
        if value is None:              # Optional.of rejects null
            raise TypeError("of(null)")
        return cls(value)

    @classmethod
    def empty(cls):
        return cls(None)

    def map(self, fn):
        return Optional.empty() if self.value is None else Optional(fn(self.value))

    def or_else(self, default):
        return default if self.value is None else self.value

    def __repr__(self):
        return "Optional.empty" if self.value is None else "Optional[" + str(self.value) + "]"

email = Optional.of("asha@example.com").map(str.upper)
print(email, "| orElse:", Optional.empty().map(int).or_else(-1))
try:
    Optional.of(None)
except TypeError as exc:
    print("of(null):", exc)
print("chained:", Optional.of("42").map(int).map(lambda n: n + 1))""",
    },
    "java-records": {
        "language": "Python",
        "code": """from dataclasses import dataclass

# Java record Point(int x, int y): final fields + equals, hashCode, toString.
@dataclass(frozen=True)
class Point:
    x: int
    y: int
p, q = Point(1, 2), Point(1, 2)
print("toString:", p, "| equals:", p == q, "| hashCode:", hash(p) == hash(q))
try:
    p.x = 10                          # records are immutable
except Exception as exc:
    print("immutable:", type(exc).__name__)

# A record can validate in a compact constructor and add methods.
@dataclass(frozen=True)
class Range:
    start: int
    end: int
    def __post_init__(self):
        if self.end < self.start:
            raise ValueError("end < start")
    def length(self):
        return self.end - self.start

print("length:", Range(3, 7).length())
try:
    Range(7, 3)
except ValueError as exc:
    print("validated:", exc)""",
    },
    "java-jdbc": {
        "language": "Python",
        "code": """import sqlite3

# JDBC: Connection -> PreparedStatement -> ResultSet.
conn = sqlite3.connect(":memory:")          # DriverManager.getConnection(url)
cur = conn.cursor()
cur.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")

insert = "INSERT INTO users (name) VALUES (?)"      # prepared statement
cur.executemany(insert, [("Asha",), ("Ravi",), ("x'); DROP TABLE users; --",)])
conn.commit()

cur.execute("SELECT id, name FROM users WHERE name = ?", ("Ravi",))
print("where name = ?:", cur.fetchall())

# The injection attempt was stored as data; the table still exists.
cur.execute("SELECT COUNT(*) FROM users")
print("rows after injection attempt:", cur.fetchone()[0])

# String concatenation is unsafe: it builds SQL from data.
name = "Ravi"
cur.execute("SELECT id FROM users WHERE name = '" + name + "'")
print("concatenated (works, but never do this):", cur.fetchall())

conn.close()""",
    },
    "java-spring": {
        "language": "Python",
        "code": """# Spring: a bean container (DI), singleton beans and an MVC dispatcher.
class Service:                                  # @Service
    def __init__(self, repo):
        self.repo = repo
    def profile(self, name):
        return self.repo(name)

def fake_repo():                                # @Bean
    return lambda name: {"name": name, "role": "engineer"}

class Container:
    def __init__(self):
        self.definitions, self.singletons = {}, {}
    def register(self, cls, *deps):
        self.definitions[cls] = deps
    def get(self, cls):
        if cls not in self.singletons:                   # singleton scope
            deps = [self.get(d) for d in self.definitions.get(cls, ())]
            self.singletons[cls] = cls(*deps)            # constructor injection
        return self.singletons[cls]

app = Container()
app.register(Service, fake_repo)
routes = {"/users/": lambda path: {"status": 200,
                                   "body": app.get(Service).profile(path.split("/")[-1])}}
print("GET:", routes["/users/"]("/users/asha"))
print("same bean:", app.get(Service) is app.get(Service))""",
    },
    "java-junit": {
        "language": "Python",
        "code": """# A mini JUnit: test methods, assertions and a pass/fail report.
class Calculator:
    def add(self, a, b):
        return a + b
    def divide(self, a, b):
        return a // b
def assertEquals(expected, actual):
    assert expected == actual, f"expected {expected!r} but was {actual!r}"

class CalculatorTest:
    def setUp(self):
        self.calc = Calculator()
    def testAdd(self):
        assertEquals(5, self.calc.add(2, 3))
    def testDivideByZero(self):
        try:
            self.calc.divide(1, 0)
        except ZeroDivisionError:
            return
        raise AssertionError("expected ZeroDivisionError")

test = CalculatorTest(); test.setUp()
results = {}
for name in [n for n in dir(test) if n.startswith("test")]:
    try:
        getattr(test, name)()
        results[name] = "PASS"
    except AssertionError as exc:
        results[name] = "FAIL: " + str(exc)
print(results)""",
    },
    "java-maven": {
        "language": "Python",
        "code": """# Maven runs ordered lifecycle phases; the first failure stops the build.
class Maven:
    def __init__(self, fail_at=None):
        self.fail_at = fail_at
        self.artifacts = []
    def phase(self, name, action):
        print(f"[{name}] {action}")
        if name == self.fail_at:
            raise RuntimeError(f"BUILD FAILURE at {name}")
        self.artifacts.append(name)
    def build(self, goal="package"):
        steps = {"validate": "check pom.xml",
                 "compile": "javac -> target/classes",
                 "test": "run JUnit",
                 "package": "jar target/app.jar"}
        for phase in ["validate", "compile", "test", "package"]:
            self.phase(phase, steps[phase])
            if phase == goal:
                break
        print("BUILD SUCCESS")

print("mvn package:")
Maven().build("package")
print("mvn test with a failing test:")
try:
    Maven(fail_at="test").build()
except RuntimeError as exc:
    print(exc)""",
    },
    # --- javascript ---------------------------------------------------------
    "js-types": {
        "language": "Python",
        "code": """# JavaScript is dynamically typed; operators coerce operands.
def typeof(value):
    if value is None:
        return "object"                 # typeof null === "object" (famous bug)
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if callable(value):
        return "function"
    return "object"

print([typeof(v) for v in [1, 1.5, "1", True, None, lambda: None]])

# + concatenates when either side is a string ...
print("'5' + 1 =", "5" + str(1))
# ... but -, * and / always convert to numbers.
print("'5' - 1 =", int("5") - 1)
print("'5' * '2' =", int("5") * int("2"))

# Falsy values: false, 0, "", null, undefined, NaN.
print("truthy:", [bool(v) for v in [0, 1, "", "0", None]])

# == coerces types; === also compares the type (prefer ===).
print("1 == '1':", 1 == int("1"), "| 1 === '1':", False)
print("NaN === NaN:", float("nan") == float("nan"))""",
    },
    "js-scope": {
        "language": "Python",
        "code": """# var is function-scoped and hoisted (initialised to undefined);
# let/const are block-scoped and stay in the TDZ until declared.
def demo_var():
    value = None                       # hoisting: var value -> undefined
    print("var before assignment:", value)
    value = 10

def demo_let():
    try:
        print("let before declaration:", value)    # TDZ: ReferenceError
    except NameError as exc:
        print("let before declaration:", type(exc).__name__)
    value = 10

demo_var()
demo_let()

def block_scope():
    if True:
        block_let = "let stays inside the block"
    try:
        return block_let
    except NameError:
        return "let is not visible outside the block"

print(block_scope())""",
    },
    "js-closures": {
        "language": "Python",
        "code": """# A closure keeps its lexical environment alive after the outer call returns.
def make_counter():
    count = 0                              # captured by the inner function
    def increment(step=1):
        nonlocal count
        count += step
        return count
    return increment

counter = make_counter()
other = make_counter()                     # each call gets a fresh environment
print("counter:", counter(), counter(), counter(5))
print("independent:", other())

# The classic loop bug: var shares one binding, let creates one per iteration.
handlers_var = []
for i in range(3):
    j = i                                  # like `for (var i ...)`: one cell
    handlers_var.append(lambda: j)
print("var closures:", [handler() for handler in handlers_var])

handlers_let = [lambda i=i: i for i in range(3)]    # like `let i`
print("let closures:", [handler() for handler in handlers_let])""",
    },
    "js-this": {
        "language": "Python",
        "code": """# `this` depends on how a function is called, not where it was defined.
class Method:
    def __init__(self, name):
        self.name = name
    def describe(self):
        return "this is " + self.name       # method call: this = the object

obj = Method("object")
print(obj.describe())

# Extracting the method loses `this` (the classic bug).
fn = obj.describe
try:
    fn()                                   # this = undefined
except TypeError as exc:
    print("lost this:", exc)

# Fixes: bind / arrow functions / call with a receiver.
bound = obj.describe.__get__(obj)           # fn.bind(obj)
print("bind:", bound())
arrow = lambda: obj.describe()              # arrow captures the outer this
print("arrow:", arrow())
print("call:", Method.describe(obj))        # fn.call(obj)""",
    },
    "js-prototypes": {
        "language": "Python",
        "code": """# Prototype chain: lookup walks from the object up to its prototype.
class Prototype:
    def __init__(self, name, props):
        self.name, self.props = name, props
        self.parent = None
    def set_prototype(self, parent):
        self.parent = parent
    def get(self, key):
        obj = self
        while obj is not None:
            if key in obj.props:
                return obj.props[key] + " (from " + obj.name + ")"
            obj = obj.parent
        return "undefined"

animal = Prototype("Animal", {"eats": "food"})
dog = Prototype("Dog", {"barks": "woof"})
dog.set_prototype(animal)               # Dog.prototype = Object.create(Animal.prototype)

print("own:", dog.get("barks"))
print("inherited:", dog.get("eats"))
print("missing:", dog.get("flies"))

dog.props["eats"] = "dog food"          # shadowing
print("shadowed:", dog.get("eats"))""",
    },
    "js-promises": {
        "language": "Python",
        "code": """# A minimal Promise: states, callbacks and then/catch chaining.
class Promise:
    def __init__(self, executor):
        self.state, self.value, self.callbacks = "pending", None, []
        executor(self._resolve, self._reject)
    def _resolve(self, value):
        self.state, self.value = "fulfilled", value
        for callback in self.callbacks:
            callback(value)
    def _reject(self, reason):
        self.state, self.value = "rejected", reason
        for callback in self.callbacks:
            callback(reason)
    def then(self, on_ok, on_fail=lambda reason: None):
        if self.state == "fulfilled":
            on_ok(self.value)
        elif self.state == "rejected":
            on_fail(self.value)
        else:
            self.callbacks.append(on_ok)
        return self
    def catch(self, on_fail):
        return self.then(lambda value: value, on_fail)

Promise(lambda resolve, reject: resolve(21)).then(lambda v: print("resolved:", v))
Promise(lambda resolve, reject: reject("boom")).catch(lambda e: print("caught:", e))""",
    },
    "js-async-await": {
        "language": "Python",
        "code": """import asyncio

# async/await is syntax sugar over promises: await pauses, it does not block.
async def fetch_user(user_id):
    await asyncio.sleep(0.01)                 # simulate I/O
    return {"id": user_id, "name": f"user{user_id}"}

async def fetch_orders(user):
    await asyncio.sleep(0.01)
    return [f"order-{user['id']}-{n}" for n in range(1, 3)]

async def main():
    user = await fetch_user(7)                # sequential awaits
    orders = await fetch_orders(user)
    print("user:", user, "| orders:", orders)

    # Promise.all: run concurrently, wait for all.
    users = await asyncio.gather(*(fetch_user(i) for i in range(3)))
    print("all users:", [u["name"] for u in users])

    # try/catch around await maps to try/except.
    async def fail():
        await asyncio.sleep(0)
        raise ValueError("request failed")
    try:
        await fail()
    except ValueError as exc:
        print("caught:", exc)

asyncio.run(main())""",
    },
    "js-event-loop": {
        "language": "Python",
        "code": """# The event loop drains all microtasks after each macrotask.
from collections import deque

macrotasks = deque(["setTimeout(A)", "setTimeout(B)"])
microtasks = deque(["Promise.then(1)"])         # queued while the script ran
log = ["sync start", "sync end"]                # the script itself is a macrotask

while macrotasks or microtasks:
    while microtasks:                          # microtasks run before the next macrotask
        log.append("micro: " + microtasks.popleft())
    if macrotasks:
        task = macrotasks.popleft()
        log.append("macro: " + task)
        microtasks.append("Promise.then(from " + task + ")")

print("\\n".join(log))""",
    },
    "js-arrays": {
        "language": "Python",
        "code": """# Array methods are higher-order: they take functions instead of loops.
numbers = [1, 2, 3, 4, 5]

print("map:", [n * 2 for n in numbers])
print("filter:", [n for n in numbers if n % 2])
print("reduce:", sum(numbers))                 # [1..5].reduce((a, b) => a + b)
print("some:", any(n > 4 for n in numbers))
print("every:", all(n > 0 for n in numbers))
print("find:", next(n for n in numbers if n > 2))
print("flat:", [x for pair in [[1, 2], [3]] for x in pair])
print("sort by length:", sorted(["bbb", "a", "cc"], key=len))

# Chaining: keep evens, square them, then sum.
print("chained:", sum(n * n for n in numbers if n % 2 == 0))

# map over an iterator is lazy: it only runs as values are pulled.
import itertools
mapped = map(str, numbers)
print("take 2:", list(itertools.islice(mapped, 2)))
print("remaining:", list(mapped))""",
    },
    "js-modules": {
        "language": "Python",
        "code": """# ES modules: one instance per module, shared live bindings.
cache = {}

def import_math():
    if "math" not in cache:
        exports = {"add": lambda a, b: a + b, "counter": {"value": 0}}
        cache["math"] = exports
    return cache["math"]

m1, m2 = import_math(), import_math()
print("add:", m1["add"](2, 3))
print("same module instance:", m1 is m2)        # modules are cached

m1["counter"]["value"] += 1                     # live binding: both see it
print("live binding:", m2["counter"]["value"])

# CommonJS: require() also caches module.exports.
require_cache = {}
def require(name):
    if name not in require_cache:
        require_cache[name] = {"default": name + "-exports"}
    return require_cache[name]

print("require cached:", require("fs") is require("fs"))
print("exports:", require("fs"))""",
    },
    "js-dom": {
        "language": "Python",
        "code": """# A tiny DOM: element tree, listeners and event bubbling.
class Element:
    def __init__(self, tag, parent=None):
        self.tag, self.parent, self.children = tag, parent, []
        self.listeners = []
        if parent:
            parent.children.append(self)
    def add_event_listener(self, event, handler):
        self.listeners.append((event, handler))
    def dispatch_event(self, event):
        node = self                          # bubbles from target to root
        while node is not None:
            for name, handler in node.listeners:
                if name == event:
                    handler(node)
            node = node.parent
    def __repr__(self):
        return "<" + self.tag + ">"

document = Element("document")
button = Element("button", parent=Element("div", parent=document))
button.add_event_listener("click", lambda node: print("button handler:", node))
document.add_event_listener("click", lambda node: print("document handler:", node))

button.dispatch_event("click")
print("tree:", document.children[0].children)""",
    },
    "js-fetch": {
        "language": "Python",
        "code": """# fetch resolves even for HTTP errors and rejects on network failure,
# so always check response.ok before parsing.
import json

class Response:
    def __init__(self, status, body):
        self.status, self.body = status, body
    @property
    def ok(self):
        return 200 <= self.status < 300
    def json(self):
        return json.loads(self.body)

def fake_fetch(url):                       # deterministic stand-in for the network
    routes = {"/api/users": (200, '[{"id": 1, "name": "Asha"}]'),
              "/api/missing": (404, '{"error": "not found"}')}
    status, body = routes.get(url, (500, '{"error": "server error"}'))
    return Response(status, body)

for url in ["/api/users", "/api/missing", "/api/boom"]:
    response = fake_fetch(url)
    if response.ok:
        print(url, "->", response.json())
    else:
        print(url, "-> HTTP", response.status, response.json())

try:
    raise ConnectionError("getaddrinfo failed")    # fetch() rejects on this
except ConnectionError as exc:
    print("fetch rejected:", exc)""",
    },
    "js-typescript": {
        "language": "Python",
        "code": """# TypeScript types are checked by tsc and then erased: nothing runs them.
def add(a: int, b: int) -> int:
    return a + b

print("typed call:", add(2, 3))
print("erased at runtime:", add("2", "3"))   # tsc would reject this
print("annotations:", add.__annotations__)

value: int = "not an int"                    # tsc error; runtime is fine
print("value:", value)

# Narrowing is a compile-time flow analysis over unions.
def format_id(value):
    if isinstance(value, int):
        return f"id-{value:03d}"
    return f"id-{value.upper()}"

print("narrowed:", format_id(7), format_id("abc"))""",
    },
    "js-generics-ts": {
        "language": "Python",
        "code": """# TypeScript generics <T> parameterise types; Python's TypeVar is the analogue.
from typing import Generic, SupportsInt, TypeVar

T = TypeVar("T")

class Stack(Generic[T]):
    def __init__(self):
        self.items: list[T] = []
    def push(self, item: T) -> None:
        self.items.append(item)
    def pop(self) -> T:
        return self.items.pop()

def first(items: list[T]) -> T:
    return items[0]

numbers: Stack[int] = Stack()
numbers.push(1)
numbers.push(2)
print("pop:", numbers.pop())
print("first:", first(["a", "b"]))

# Constraint: T extends number -> a bounded TypeVar.
N = TypeVar("N", bound=SupportsInt)
def total(values: list[N]) -> int:
    return sum(int(v) for v in values)
print("bounded:", total([1, "2", 3.5]))""",
    },
    "js-react-basics": {
        "language": "Python",
        "code": """# React: UI is a function of state; a new tree is diffed against the old one.
def render(element):
    if isinstance(element, str):
        return element
    tag, props, *children = element
    attrs = "".join(f' {k}="{v}"' for k, v in props.items())
    return f"<{tag}{attrs}>" + "".join(render(c) for c in children) + f"</{tag}>"

def diff(old, new):
    if old == new:
        return []
    if not isinstance(old, tuple) or old[0] != new[0]:
        return ["replace " + repr(old) + " with " + repr(new)]
    changes = []
    for key, value in new[1].items():
        if old[1].get(key) != value:
            changes.append(f"prop {key}: {old[1].get(key)} -> {value}")
    if old[2:] != new[2:]:
        changes.append("re-render children")
    return changes

old_tree = ("button", {"onClick": "inc"}, "count is 0")
new_tree = ("button", {"onClick": "inc"}, "count is 1")
print("html:", render(new_tree))
print("patches:", diff(old_tree, new_tree))
print("unchanged:", diff(new_tree, new_tree))""",
    },
    "js-hooks": {
        "language": "Python",
        "code": """# React hooks: state lives in the renderer, indexed by call order.
class Component:
    def __init__(self):
        self.hooks, self.cursor = [], 0
    def use_state(self, initial):
        index = self.cursor
        self.cursor += 1
        if index >= len(self.hooks):
            self.hooks.append(initial)
        def set_state(value):
            self.hooks[index] = value
        return self.hooks[index], set_state
    def render(self, component):
        self.cursor = 0                     # hooks are matched by call order
        return component(self)

def counter(component):
    count, set_count = component.use_state(0)
    set_count(count + 1)                    # like setCount(c => c + 1)
    return "count is " + str(count)

app = Component()
print(app.render(counter))
print(app.render(counter))                  # state persists between renders
print("hooks:", app.hooks)""",
    },
    "js-testing": {
        "language": "Python",
        "code": """# A mini Jest: it/expect with a pass/fail summary.
results = []

def it(name, fn):
    try:
        fn()
        results.append((name, "pass"))
    except AssertionError as exc:
        results.append((name, "fail: " + str(exc)))

class Expect:
    def __init__(self, actual):
        self.actual = actual
    def to_be(self, expected):
        assert self.actual == expected, f"expected {expected!r}, got {self.actual!r}"

def expect(value):
    return Expect(value)

print("sum_list")
it("adds numbers", lambda: expect(sum([1, 2, 3])).to_be(6))
it("handles empty", lambda: expect(sum([])).to_be(0))
it("reports a real bug", lambda: expect(sum([1]) + 1).to_be(99))

for name, status in results:
    print(" ", status, name)
print("passed:", sum(1 for _, status in results if status == "pass"), "/", len(results))""",
    },
    "js-npm": {
        "language": "Python",
        "code": """# package.json semver ranges, a lockfile, and why versions must be pinned.
def parse(version):
    return tuple(int(part) for part in version.split("."))

def satisfies(version, range_):
    current = parse(version)
    if range_.startswith("^"):              # ^1.2.0 -> >=1.2.0 <2.0.0
        base = parse(range_[1:])
        return current >= base and current[0] == base[0]
    if range_.startswith("~"):              # ~1.2.0 -> >=1.2.0 <1.3.0
        base = parse(range_[1:])
        return current >= base and current[:2] == base[:2]
    return version == range_

dependencies = {"left-pad": "^1.2.0", "tiny-router": "~2.1.0"}
registry = {"left-pad": ["1.1.0", "1.2.3", "2.0.0"],
            "tiny-router": ["2.1.0", "2.1.7", "2.2.0"]}

resolved = {}
for name, range_ in dependencies.items():
    resolved[name] = max((v for v in registry[name] if satisfies(v, range_)), key=parse)
print("resolved:", resolved)

# The lockfile pins exact versions so every machine installs the same tree.
lockfile = dict(resolved)
print("lockfile satisfies package.json:",
      all(satisfies(lockfile[n], dependencies[n]) for n in lockfile))""",
    },
    # --- go -----------------------------------------------------------------
    "go-types": {
        "language": "Python",
        "code": """# Go structs are values; methods with pointer receivers can mutate them.
from dataclasses import dataclass

@dataclass
class Point:
    x: int
    y: int

    def length_squared(self):              # value receiver: works on a copy
        return self.x ** 2 + self.y ** 2

    def scale(self, factor):               # pointer receiver: mutates in place
        self.x *= factor
        self.y *= factor

p = Point(3, 4)
print("length^2:", p.length_squared())

copy = Point(p.x, p.y)
copy.scale(10)                            # like (&copy).scale(10)
print("scaled copy:", copy)
print("original untouched:", p)           # value semantics: p was copied

print("zero value:", Point(0, 0))          # var q Point -> all fields zeroed""",
    },
    "go-slices": {
        "language": "Python",
        "code": """# A Go slice is a header: (pointer, len, cap) over a backing array.
class Slice:
    def __init__(self, array, length, capacity):
        self.array, self.len, self.cap = array, length, capacity
    def append(self, value):
        if self.len == self.cap:               # full: grow into a new array
            self.array = self.array[:self.len] + [None] * self.cap
            self.cap = max(1, self.cap * 2)
        self.array[self.len] = value
        self.len += 1
        return self
    def __repr__(self):
        return f"len={self.len} cap={self.cap} {self.array[:self.len]}"

shared = [0, 1, 2, 3, 4, 5]
a = Slice(shared, 2, 6)        # s := arr[:2]
b = Slice(shared, 3, 6)        # t := arr[:3]
a.append(99)                  # fits in capacity: writes shared[2]
print("a:", a)
print("b sees it:", b)         # same backing array

c = Slice(shared, 6, 6)
c.append(7)                   # no capacity left: allocates
print("c:", c)
print("shared unchanged:", shared)""",
    },
    "go-maps": {
        "language": "Python",
        "code": """# Go maps: missing keys return the zero value, and reads use "comma ok".
counts = {}
for word in ["go", "map", "go"]:
    counts[word] = counts.get(word, 0) + 1      # zero value for missing keys
print("counts:", counts)

print("missing key:", counts.get("rust", 0))     # zero value, no KeyError

value, ok = counts.get("go", 0), "go" in counts  # v, ok := m[k]
print("comma ok:", value, ok)
value, ok = counts.get("rust", 0), "rust" in counts
print("comma ok missing:", value, ok)

# A nil map can be read but not written (panic: assignment to entry in nil map).
nil_map = None
print("read from nil map:", (nil_map or {}).get("x", 0))
try:
    nil_map["x"] = 1
except TypeError as exc:
    print("write to nil map:", exc)

# Maps are references: assigning shares the same data.
alias = counts
alias["rust"] = 1
print("shared:", counts)""",
    },
    "go-interfaces": {
        "language": "Python",
        "code": """# Go interfaces are satisfied implicitly: no "implements" keyword.
from typing import Protocol

class Shape(Protocol):                    # interface { Area() float64 }
    def area(self) -> float: ...

class Rectangle:
    def __init__(self, w, h):
        self.w, self.h = w, h
    def area(self):
        return self.w * self.h

class Circle:
    def __init__(self, r):
        self.r = r
    def area(self):
        return round(3.14159 * self.r ** 2, 2)

def total_area(shapes: list[Shape]) -> float:    # accepts anything with area()
    return round(sum(shape.area() for shape in shapes), 2)

print("rect+circle:", total_area([Rectangle(2, 3), Circle(1)]))
# Any type with the method satisfies the interface, even one defined later.
class Triangle:
    def __init__(self, base, height):
        self.base, self.height = base, height
    def area(self):
        return self.base * self.height / 2

print("triangle:", total_area([Triangle(4, 5)]))""",
    },
    "go-errors": {
        "language": "Python",
        "code": """# Go returns errors as values: result, err := f(). No exceptions.
class WrapError(Exception):
    def __init__(self, message, cause=None):
        super().__init__(message)
        self.cause = cause

def div(a, b):
    if b == 0:
        return None, WrapError("division by zero")
    return a / b, None

result, err = div(10, 2)
print("ok:", result, err)                 # if err != nil { ... }
result, err = div(1, 0)
print("failed result:", result, "| err:", err)

# Wrapping keeps the cause: fmt.Errorf("read config: %w", err).
def read_config():
    _, err = div(1, 0)
    if err is not None:
        return WrapError("read config: " + str(err), err)
    return "config"

err = read_config()
print("wrapped:", err)
print("errors.Is equivalent:", str(err.cause) == "division by zero")

# Sentinel errors are compared by identity.
NOT_FOUND = WrapError("not found")
print("sentinel:", (None, NOT_FOUND)[1] is NOT_FOUND)""",
    },
    "go-goroutines": {
        "language": "Python",
        "code": """import threading

# go f() starts a goroutine; the barrier proves they run at the same time.
started = threading.Barrier(3, timeout=5)
results = []
lock = threading.Lock()

def worker(name):
    started.wait()                       # every goroutine must arrive
    with lock:
        results.append(name)

threads = [threading.Thread(target=worker, args=(f"g{i}",)) for i in range(3)]
[t.start() for t in threads]
[t.join() for t in threads]               # like WaitGroup.Wait()
print("all ran concurrently:", sorted(results))

# Goroutines share memory: the mutex protects results. Without it,
# concurrent appends can lose data or corrupt the list.""",
    },
    "go-channels": {
        "language": "Python",
        "code": """import queue
import threading
# Unbuffered channel: a send blocks until a receive is ready.
class Channel:
    def __init__(self):
        self.value, self.sent, self.cond = None, False, threading.Condition()
    def send(self, value):
        with self.cond:
            while self.sent:
                self.cond.wait()
            self.value, self.sent = value, True
            self.cond.notify_all()
            while self.sent:               # wait for the receiver
                self.cond.wait()
    def recv(self):
        with self.cond:
            while not self.sent:
                self.cond.wait()
            self.sent = False
            self.cond.notify_all()
            return self.value

ch = Channel()
producer = threading.Thread(target=lambda: [ch.send(v) for v in ["ping", "pong"]])
producer.start()
print("received:", ch.recv(), ch.recv())
producer.join()
# select: take whichever channel is ready first.
a, b = queue.Queue(), queue.Queue(); b.put("b is ready")
print("select:", [(name, q.get_nowait()) for name, q in [("a", a), ("b", b)] if not q.empty()])""",
    },
    "go-context": {
        "language": "Python",
        "code": """import time

# context.Context carries cancellation and deadlines down a call chain.
class Context:
    def __init__(self, parent=None, deadline=None):
        self.parent, self.deadline = parent, deadline
        self.cancelled = False
    def done(self):
        if self.cancelled:
            return True
        if self.deadline is not None and time.time() > self.deadline:
            return True
        return self.parent is not None and self.parent.done()
    def cancel(self): self.cancelled = True

def query(ctx, name):                     # ctx is always the first argument
    rows = []
    for i in range(10):
        if ctx.done():                   # select { case <-ctx.Done(): return }
            return name, rows, "cancelled"
        rows.append(i)
    return name, rows, "complete"

root = Context()
child = Context(root)                     # request -> handler -> db call
print(query(child, "normal"))
root.cancel()                             # client disconnected
print(query(child, "after cancel"))
print(query(Context(deadline=time.time() - 1), "deadline"))""",
    },
    "go-defer": {
        "language": "Python",
        "code": """from contextlib import contextmanager

# defer runs LIFO when the function returns; recover stops a panic.
@contextmanager
def defer(action):
    try:
        yield
    finally:
        action()                          # runs on return or exception

def read_file():
    with defer(lambda: print("close file")):        # defer f.Close()
        with defer(lambda: print("unlock mutex")):  # defer mu.Unlock()
            print("reading")
    return "contents"

print(read_file())

# panic/recover: a panic unwinds until a deferred recover.
def safe_divide(a, b):
    try:
        return a / b
    except ZeroDivisionError as exc:       # recover() inside a deferred func
        print("recovered:", exc)
        return None

print("result:", safe_divide(10, 2))
print("result:", safe_divide(1, 0))""",
    },
    "go-modules": {
        "language": "Python",
        "code": """# go.mod declares requirements; MVS picks the maximum version any module asks for.
def parse(version):
    return tuple(int(part) for part in version.lstrip("v").split("."))

go_mod = {"module": "example.com/app", "go": "1.22",
          "require": {"github.com/lib/pq": "v1.10.2", "github.com/stretchr/testify": "v1.8.0"}}
print("go.mod require:", go_mod["require"])

# Each module's own go.mod can require others; the build list takes the max.
graph = {
    "app": {"github.com/lib/pq": "v1.10.2", "github.com/stretchr/testify": "v1.8.0"},
    "github.com/stretchr/testify": {"github.com/davecgh/go-spew": "v1.1.1"},
    "github.com/davecgh/go-spew": {"github.com/davecgh/go-spew": "v1.1.0"},
}
selected = {}
for module, deps in graph.items():
    for dep, version in deps.items():
        if dep not in selected or parse(version) > parse(selected[dep]):
            selected[dep] = version
print("build list (MVS):", selected)

# go get bumps a version; go.sum pins hashes of the final build list.
selected["github.com/lib/pq"] = "v1.10.9"
print("after go get:", selected["github.com/lib/pq"])""",
    },
    "go-testing": {
        "language": "Python",
        "code": """# Table-driven tests and benchmarks, like `go test` and `go test -bench`.
import time

def add(a, b):
    return a + b

def test_add():
    cases = [("positive", 2, 3, 5), ("zero", 0, 0, 0), ("negative", -1, 1, 0)]
    failed = 0
    for name, a, b, want in cases:
        try:
            assert add(a, b) == want, f"add({a},{b}) != {want}"
            print("--- PASS: TestAdd/" + name)
        except AssertionError as exc:
            failed += 1
            print("--- FAIL: TestAdd/" + name + ": " + str(exc))
    return failed

print("failed:", test_add())

# Benchmarks: run b.N times and report ns/op.
def benchmark(fn, iterations=10000):
    start = time.perf_counter_ns()
    for _ in range(iterations):
        fn()
    return (time.perf_counter_ns() - start) / iterations

print(f"BenchmarkAdd-8: {benchmark(lambda: add(1, 2)):.1f} ns/op")""",
    },
    "go-http": {
        "language": "Python",
        "code": """# net/http: a Handler is anything with ServeHTTP(w, r); ServeMux routes paths.
class Request:
    def __init__(self, method, path):
        self.method, self.path = method, path
class Writer:
    def __init__(self):
        self.status, self.body = 200, ""
    def write(self, text):
        self.body += text
    def __str__(self):
        return f"{self.status} {self.body}"

def home(w, r):
    w.write("welcome")

def user(w, r):
    w.write("user: " + r.path.rsplit("/", 1)[-1])
mux = {"/": home, "/users/": user}                 # http.ServeMux
def serve_http(w, r):
    handler = mux.get(r.path) or next((h for p, h in mux.items() if r.path.startswith(p)), None)
    if handler is None:
        w.status = 404
        w.write("404 page not found")
    else:
        handler(w, r)

for path in ["/", "/users/42", "/nope"]:
    w = Writer()
    serve_http(w, Request("GET", path))
    print(path, "->", w)""",
    },
    "go-generics": {
        "language": "Python",
        "code": """# Go 1.18+ generics: type parameters constrained by an interface.
from typing import Generic, Iterable, TypeVar

T = TypeVar("T")

def map_slice(fn, items: Iterable[T]) -> list[T]:
    return [fn(item) for item in items]
# Constraint: ~int | ~float64 -> a TypeVar restricted to those types.
Number = TypeVar("Number", int, float)
def sum_all(values: Iterable[Number]) -> Number:
    total = 0
    for value in values:
        total += value
    return total

print("map:", map_slice(str.upper, ["go", "generics"]))
print("sum ints:", sum_all([1, 2, 3]))
print("sum floats:", sum_all([1.5, 2.5]))
# Generic type: Set[T] works for any comparable T.
class Set(Generic[T]):
    def __init__(self):
        self.items = {}
    def add(self, item: T) -> None:
        self.items[item] = True
    def contains(self, item: T) -> bool:
        return item in self.items

s = Set()
s.add("go")
print("contains go:", s.contains("go"), "| rust:", s.contains("rust"))""",
    },
    "go-memory": {
        "language": "Python",
        "code": """# Escape analysis: a value that outlives its function moves to the heap.
class DynamicArray:
    def __init__(self):
        self.items, self.capacity, self.copies = [], 0, 0
    def append(self, value):
        if len(self.items) == self.capacity:
            self.copies += len(self.items)        # reallocate + copy
            self.capacity = max(1, self.capacity * 2)
        self.items.append(value)

a = DynamicArray()
for i in range(16):
    a.append(i)
print("capacity:", a.capacity, "| elements copied:", a.copies)

# Escape: returning a closure keeps its environment alive on the heap.
def make_counter():
    count = [0]
    def next_():
        count[0] += 1
        return count[0]
    return next_

c = make_counter()
print("escaped closure:", c(), c())
print("independent instance:", make_counter()())""",
    },
    # --- systems ------------------------------------------------------------
    "sys-pointers": {
        "language": "Python",
        "code": """import ctypes

# A pointer stores an address; * dereferences, & takes an address.
value = ctypes.c_int(42)              # int value = 42;
pointer = ctypes.pointer(value)       # int* p = &value;

print("value:", value.value)
print("address is nonzero:", bool(ctypes.addressof(value)))
print("dereference:", pointer.contents.value)     # *p

pointer.contents.value = 7           # *p = 7;
print("written through pointer:", value.value)

# Pointer arithmetic moves by sizeof(int).
array = (ctypes.c_int * 3)(10, 20, 30)
head = ctypes.cast(array, ctypes.POINTER(ctypes.c_int))
print("array:", [head[i] for i in range(3)])
second = ctypes.cast(ctypes.addressof(array) + ctypes.sizeof(ctypes.c_int),
                    ctypes.POINTER(ctypes.c_int))
print("head + 1:", second.contents.value)

# Null pointer: Java throws NullPointerException; here it raises.
null = ctypes.POINTER(ctypes.c_int)()
try:
    null.contents
except ValueError as exc:
    print("null dereference:", exc)""",
    },
    "sys-memory": {
        "language": "Python",
        "code": """# Manual memory: an allocator hands out blocks and free() returns them.
class Allocator:
    def __init__(self, size):
        self.free_list = list(range(size))
        self.live = set()
    def malloc(self):
        if not self.free_list:
            raise MemoryError("out of memory")
        address = self.free_list.pop(0)
        self.live.add(address)
        return address
    def free(self, address):
        if address not in self.live:
            raise ValueError(f"double free or invalid pointer {address}")
        self.live.remove(address)             # forget this -> leak
        self.free_list.append(address)

alloc = Allocator(4)
a, b = alloc.malloc(), alloc.malloc()
print("allocated:", sorted(alloc.live), "| free list:", alloc.free_list)
alloc.free(a)
print("after free:", sorted(alloc.live), "| free list:", alloc.free_list)
try:
    alloc.free(a)                             # double free: undefined in C
except ValueError as exc:
    print("caught:", exc)
print("leaked block:", b in alloc.live)        # never freed""",
    },
    "sys-raii": {
        "language": "Python",
        "code": """# RAII: a resource is released exactly when its owner goes out of scope.
from contextlib import contextmanager
@contextmanager
def file_handle(name):
    print("open", name)                      # constructor acquires
    try:
        yield name
    finally:
        print("close", name)                 # destructor releases, even on error

with file_handle("data.txt") as name:         # like std::ifstream
    print("using", name)

# shared_ptr: ref-counted ownership; unique_ptr has exactly one owner.
class SharedPtr:
    def __init__(self, value):
        self.value, self.count = value, [1]
    def clone(self):
        self.count[0] += 1
        return self
    def release(self):
        self.count[0] -= 1
        if self.count[0] == 0:
            print("freed", self.value)

p = SharedPtr("widget")
q = p.clone()
print("ref count:", p.count[0])
q.release()
print("after release:", p.count[0])""",
    },
    "sys-templates": {
        "language": "Python",
        "code": """# C++ templates are instantiated per type at compile time; Python resolves
# types at runtime, but the "one algorithm, many types" idea is the same.
from typing import Callable, Iterable, TypeVar

T = TypeVar("T")

def max_by(items: Iterable[T], key: Callable[[T], int]) -> T:
    best = None
    for item in items:
        if best is None or key(item) > key(best):
            best = item
    return best

print("longest word:", max_by(["go", "python", "c"], len))
print("largest number:", max_by([3, 41, 15], lambda n: n))

# Template instantiation: the same factory generates a class per type.
def make_pair(type_):
    class Pair:
        def __init__(self, first, second):
            self.first, self.second = first, second
        def __repr__(self):
            return f"Pair[{type_.__name__}]({self.first!r}, {self.second!r})"
    return Pair

PairInt, PairStr = make_pair(int), make_pair(str)
print(PairInt(1, 2))
print(PairStr("a", "b"))""",
    },
    "sys-move": {
        "language": "Python",
        "code": """# std::move does not move: it casts to an rvalue so a move constructor
# can steal the buffer and leave the source empty.
class Buffer:
    def __init__(self, data):
        self.data, self.moved = data, False
    def __repr__(self):
        return "Buffer(moved-from)" if self.moved else f"Buffer({self.data!r})"
    def move_from(self, other):                # Buffer(Buffer&& other)
        self.data = other.data
        other.data, other.moved = [], True

def by_value(buffer):                          # takes ownership
    return len(buffer.data)

source = Buffer([1, 2, 3])
print("before:", source)
dest = Buffer([])
dest.move_from(source)                         # dest = std::move(source)
print("after move:", source, "->", dest)
print("size:", by_value(dest))

# Copy duplicates; move transfers and invalidates.
copy = Buffer(list(dest.data))                  # copy constructor
print("copy:", copy, "| original still valid:", dest)
print("independent buffers:", copy.data is not dest.data)

# Rule: use a moved-from object only for assignment or destruction.
print("moved-from is empty:", source.data == [])""",
    },
    "sys-csharp-types": {
        "language": "Python",
        "code": """# C#: classes are reference types, structs are value types.
class PersonClass:                             # class Person
    def __init__(self, name):
        self.name = name
class PointStruct:                             # struct Point
    def __init__(self, x):
        self.x = x

a = PersonClass("Asha")
b = a                                          # copies the reference
b.name = "Ravi"
print("class aliases:", a.name, b.name, "| same object:", a is b)

p = PointStruct(1)
q = p                                          # copies the value
q.x = 99
print("struct copies:", p.x, q.x)

# Nullable<int> (int?): has a value or not.
value = None
print("int? has value:", value is not None, "| GetValueOrDefault:", value or 0)

# string is a reference type but immutable, so it behaves like a value.
s1 = "hello"
s2 = s1
s2 += " world"
print("immutable strings:", s1, "|", s2)

# == on classes is reference equality unless Equals is overridden.
print("class == default:", PersonClass("x") == PersonClass("x"))""",
    },
    "sys-linq": {
        "language": "Python",
        "code": """# LINQ: deferred, composable queries over any sequence.
def where(predicate, source):
    for item in source:
        if predicate(item):
            yield item

def select(selector, source):
    for item in source:
        yield selector(item)

trace = []
def tracked(label, source):
    for item in source:
        trace.append(label)
        yield item

query = select(lambda n: n * n, where(lambda n: n % 2 == 0, tracked("where", range(10))))
print("nothing executed yet:", trace)

result = list(query)                    # foreach materialises the query
print("even squares:", result)
print("executions:", len(trace))

# Deferred execution: every enumeration re-runs the query.
again = list(query)
print("re-enumerated:", again == result)

# Query syntax: from n in numbers where n % 3 == 0 select n ** 3
print("cubes:", [n ** 3 for n in range(6) if n % 3 == 0])""",
    },
    "sys-async": {
        "language": "Python",
        "code": """import asyncio

# C# async Task<T> == JS Promise == Python coroutine returning a value.
async def fetch_price(item):
    await asyncio.sleep(0.01)                 # I/O-bound work
    return {"apple": 3, "banana": 2}[item]

async def checkout(items):
    # Task.WhenAll: start all tasks, then await them together.
    tasks = [fetch_price(item) for item in items]
    prices = await asyncio.gather(*tasks)
    return sum(prices)

async def main():
    print("total:", await checkout(["apple", "banana"]))

    # Sequential awaits take longer than concurrent ones.
    first = await fetch_price("apple")
    second = await fetch_price("banana")
    print("sequential:", first + second)

    # async void is dangerous; return Task and always await it.
    try:
        await checkout(["apple", "missing"])
    except KeyError as exc:
        print("exception propagated:", exc)

asyncio.run(main())""",
    },
    "sys-rust-ownership": {
        "language": "Python",
        "code": """# Rust ownership: every value has one owner; assignment moves it.
class Owned:
    def __init__(self, name):
        self.name, self.alive = name, True
    def __repr__(self):
        return f"Owned({self.name})"

def consume(value):
    if not value.alive:
        raise RuntimeError(f"borrow of moved value: {value.name}")
    value.alive = False                     # dropped at end of scope
    return len(value.name)

s = Owned("hello")
print("use:", consume(s))
try:
    consume(s)
except RuntimeError as exc:
    print("compile error:", exc)

# Clone: an explicit deep copy makes a second owner.
a = Owned("data")
b = Owned(a.name)                          # a.clone()
print("two owners:", a, b, "| independent:", a is not b)

# Moving a collection moves its elements.
items = [Owned("x"), Owned("y")]
print("moved into fn:", len(items))
print("Rust would reject using items here; Python does not.")""",
    },
    "sys-rust-borrow": {
        "language": "Python",
        "code": """# Borrowing rules: many &T (shared) XOR one &mut T (exclusive).
class BorrowChecker:
    def __init__(self):
        self.shared, self.mutable = 0, 0
    def borrow(self):
        if self.mutable:
            raise RuntimeError("cannot borrow as immutable: mutable borrow exists")
        self.shared += 1
    def borrow_mut(self):
        if self.mutable or self.shared:
            raise RuntimeError("cannot borrow as mutable: other borrows exist")
        self.mutable += 1
    def release(self):
        self.shared, self.mutable = max(0, self.shared - 1), 0

checker, data = BorrowChecker(), [1, 2, 3]
checker.borrow(); checker.borrow()          # many shared borrows are fine
print("shared borrows:", checker.shared)
try:
    checker.borrow_mut()
except RuntimeError as exc:
    print("rejected:", exc)
checker.release(); checker.release()

checker.borrow_mut()                       # one exclusive borrow
data.append(4)
print("mutated:", data)
checker.release()""",
    },
    "sys-rust-lifetimes": {
        "language": "Python",
        "code": """# Lifetimes guarantee that a reference never outlives its owner.
class Value:
    def __init__(self, name):
        self.name, self.alive = name, True

class Ref:
    def __init__(self, value):
        self.value = value
    def get(self):
        if not self.value.alive:
            raise RuntimeError("`value` does not live long enough")
        return self.value.name

def longest(a, b):                     # fn longest<'a>(a: &'a str, b: &'a str) -> &'a str
    return a if len(a.get()) >= len(b.get()) else b

outer = Value("outer")
print("longest:", longest(Ref(outer), Ref(Value("temporary"))).get())

# Returning a reference to a local: error[E0515].
def dangling():
    local = Value("local")
    ref = Ref(local)
    local.alive = False               # end of scope: local is dropped
    return ref

try:
    dangling().get()
except RuntimeError as exc:
    print("rejected:", exc)""",
    },
    "sys-rust-result": {
        "language": "Python",
        "code": """# Result<T, E>: errors are values; ? propagates them.
class Result:
    def __init__(self, value=None, error=None):
        self.value, self.error = value, error
    def unwrap(self):
        if self.error is not None:
            raise RuntimeError("called unwrap on " + repr(self))
        return self.value
    def unwrap_or(self, default):
        return default if self.error is not None else self.value
    def map(self, fn):
        return Result(error=self.error) if self.error is not None else Result(fn(self.value))
    def __repr__(self):
        return "Err(" + self.error + ")" if self.error is not None else "Ok(" + str(self.value) + ")"

def parse(text):
    try:
        return Result(int(text))
    except ValueError as exc:
        return Result(error=str(exc))

def double(text):                        # fn double(s: &str) -> Result<i32, ParseIntError>
    value = parse(text)
    if value.error is not None:           # the ? operator returns early
        return value
    return Result(value.unwrap() * 2)

print(double("21"), double("nope"))
print("mapped:", parse("5").map(lambda n: n + 1))
print("default:", parse("bad").unwrap_or(0))""",
    },
    "sys-compilation": {
        "language": "Python",
        "code": """# Compilation pipeline: source -> tokens -> AST -> bytecode -> execution.
import re

source = "x = 2 + 3 * 4"
tokens = re.findall(r"\\d+|[a-z]=?|[-+*]", source)
print("tokens:", tokens)

# Parser output: precedence is encoded in the tree (* below +).
ast = ("assign", "x", ("+", ("num", 2), ("*", ("num", 3), ("num", 4))))
# Code generation: post-order traversal emits stack bytecode.
def compile_(node):
    if node[0] == "num":
        return [("push", node[1])]
    if node[0] in ("+", "*"):
        return compile_(node[1]) + compile_(node[2]) + [("add" if node[0] == "+" else "mul",)]
    if node[0] == "assign":
        return compile_(node[2]) + [("store", node[1])]

bytecode = compile_(ast)
print("bytecode:", bytecode)
stack, env = [], {}
for op, *arg in bytecode:
    if op == "push":
        stack.append(arg[0])
    elif op == "store":
        env[arg[0]] = stack.pop()
    else:
        b, a = stack.pop(), stack.pop()
        stack.append(a + b if op == "add" else a * b)
print("environment:", env)""",
    },
    "sys-concurrency": {
        "language": "Python",
        "code": """import threading
import time
# Mutex: only one thread updates the counter at a time.
counter = [0]
def increment(lock):
    for _ in range(1000):
        with lock:
            counter[0] += 1

lock = threading.Lock()
threads = [threading.Thread(target=increment, args=(lock,)) for _ in range(4)]
[t.start() for t in threads]
[t.join() for t in threads]
print("mutex-protected:", counter[0])

# Semaphore: at most two workers inside the section at once.
slots = threading.Semaphore(2)
active, peak, peak_lock = [0], [0], threading.Lock()
def worker():
    with slots:
        with peak_lock:
            active[0] += 1
            peak[0] = max(peak[0], active[0])
        time.sleep(0.01)
        with peak_lock:
            active[0] -= 1

threads = [threading.Thread(target=worker) for _ in range(6)]
[t.start() for t in threads]; [t.join() for t in threads]
print("max concurrent:", peak[0])""",
    },
}
