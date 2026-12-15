"""Canonical teaching implementations for the core tracks.

Complements ``mentor_code.py``: concepts already carrying code there are not
repeated here.

Skipped on purpose:
- ``py-git-github``: needs a real git repository and subprocess access, which
  the snippet sandbox does not allow.

Every Python snippet is verified by execution; every SQL snippet is verified
against SQLite.
"""

from __future__ import annotations

from typing import Any

IMPLEMENTATIONS: dict[str, dict[str, Any]] = {
    # ------------------------------------------------------------------ Python
    "python-data-types": {
        "language": "Python",
        "code": """values = [42, 3.14, "text", True, None]
for value in values:
    print(type(value).__name__, repr(value))

print(isinstance(True, int))        # bool is a subclass of int
print(int("7") + float("0.5"))      # explicit conversion
print([1, 2] + [3], "ab" * 2)       # operators depend on the type""",
    },
    "python-mutability-copying": {
        "language": "Python",
        "code": """import copy

original = [[1, 2], [3, 4]]
alias = original            # same object
shallow = original.copy()   # new outer list, shared inner lists
deep = copy.deepcopy(original)

original[0].append(99)

print("alias:", alias)
print("shallow:", shallow)
print("deep:", deep)
print(alias is original, shallow is original, deep[0] is original[0])""",
    },
    "python-operators": {
        "language": "Python",
        "code": """a, b = 17, 5
print(a + b, a - b, a * b, a / b)
print(a // b, a % b, divmod(a, b))       # quotient and remainder
print(a ** 2, 2 ** 10)
print(0 < a < 100, a > b and b > 0)      # chained and logical
print(a & b, a | b, a ^ b, a >> 1)       # bitwise

text = "ab"
print(text + "c", text * 3, "b" in text)""",
    },
    "python-conditionals": {
        "language": "Python",
        "code": """def classify(score):
    if score >= 90:
        return "excellent"
    elif score >= 60:
        return "pass"
    else:
        return "retry"

for value in (95, 72, 40):
    print(value, classify(value))

items = []
print("empty list is falsy:", bool(items))
label = "has items" if items else "fallback"
print(label)
print([x for x in (0, 1, "", "ok", None) if x])   # truthiness filters""",
    },
    "python-loops": {
        "language": "Python",
        "code": """names = ["ada", "linus", "grace"]

for index, name in enumerate(names, start=1):
    print(index, name.title())

total = 0
while total < 10:
    total += 3
print("while total:", total)

for number in range(1, 10):
    if number % 2 == 0:
        continue          # skip evens
    if number > 7:
        break             # stop early
    print("odd:", number)

print(list(zip(names, [36, 54, 85])))""",
    },
    "python-functions": {
        "language": "Python",
        "code": """def greet(name, greeting="hello", *tags, uppercase=False, **extra):
    message = f"{greeting}, {name}"
    if tags:
        message += " " + " ".join(f"#{t}" for t in tags)
    if uppercase:
        message = message.upper()
    return message, extra

result = greet("ada", "hi", "math", "code", uppercase=True, role="mentor")
print(result)

count = 0
def increment():
    global count      # rebind the module-level name
    count += 1

increment()
increment()
print("count:", count)""",
    },
    "python-recursion": {
        "language": "Python",
        "code": """from functools import lru_cache

def factorial(n):
    if n <= 1:            # base case
        return 1
    return n * factorial(n - 1)

@lru_cache(maxsize=None)
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

def flatten(items):
    out = []
    for item in items:
        out.extend(flatten(item) if isinstance(item, list) else [item])
    return out

print(factorial(5), [fib(i) for i in range(10)], flatten([1, [2, [3, 4]], 5]))""",
    },
    "python-collections": {
        "language": "Python",
        "code": """from collections import Counter, defaultdict, deque

items = ["a", "b", "a", "c", "a"]
print(Counter(items))
print(Counter(items).most_common(2))

groups = defaultdict(list)
for word in ["ant", "bear", "bat"]:
    groups[word[0]].append(word)
print(dict(groups))

queue = deque([1, 2, 3])
queue.appendleft(0)
queue.append(4)
print(queue.popleft(), list(queue))

point = (3, 4)                      # tuple: immutable
unique = {1, 2, 2, 3}               # set: unique
index = {"id": 1, "name": "ada"}    # dict: key -> value
print(point[0], sorted(unique), index.get("missing", "default"))""",
    },
    "python-comprehensions": {
        "language": "Python",
        "code": """numbers = range(1, 11)

squares = [n * n for n in numbers]
evens = [n for n in numbers if n % 2 == 0]
lengths = {word: len(word) for word in ["sql", "python", "r"]}
remainders = {n % 3 for n in numbers}
pairs = [(a, b) for a in range(2) for b in "xy"]

print(squares)
print(evens)
print(lengths)
print(sorted(remainders))
print(pairs)

total = sum(n * n for n in numbers)   # generator expression
print("sum of squares:", total)""",
    },
    "python-oop-basics": {
        "language": "Python",
        "code": """class BankAccount:
    kind = "account"                 # class attribute

    def __init__(self, owner, balance=0):
        self.owner = owner           # instance attributes
        self.balance = balance

    def deposit(self, amount):
        self.balance += amount
        return self.balance

    def __repr__(self):
        return f"BankAccount({self.owner!r}, balance={self.balance})"

account = BankAccount("ada")
print(account.deposit(50), account.deposit(25))
print(account, account.kind)""",
    },
    "python-inheritance-polymorphism": {
        "language": "Python",
        "code": """class Shape:
    def area(self):
        raise NotImplementedError

    def describe(self):
        return f"{type(self).__name__} area={self.area():.2f}"

class Rectangle(Shape):
    def __init__(self, width, height):
        self.width, self.height = width, height

    def area(self):
        return self.width * self.height

class Circle(Shape):
    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return 3.14159 * self.radius ** 2

for shape in (Rectangle(3, 4), Circle(2)):
    print(shape.describe(), isinstance(shape, Shape))""",
    },
    "python-encapsulation-abstraction": {
        "language": "Python",
        "code": """class Temperature:
    def __init__(self, celsius=0):
        self._celsius = celsius      # "protected" by convention

    @property
    def celsius(self):
        return self._celsius

    @celsius.setter
    def celsius(self, value):
        if value < -273.15:
            raise ValueError("below absolute zero")
        self._celsius = value

    @property
    def fahrenheit(self):
        return self._celsius * 9 / 5 + 32

temp = Temperature(25)
temp.celsius = 30                 # goes through the setter
print(temp.celsius, temp.fahrenheit)
try:
    temp.celsius = -300
except ValueError as error:
    print("rejected:", error)""",
    },
    "python-exceptions": {
        "language": "Python",
        "code": """class InsufficientFunds(Exception):
    pass

def withdraw(balance, amount):
    if amount > balance:
        raise InsufficientFunds(f"need {amount - balance} more")
    return balance - amount

for amount in (30, 100):
    try:
        new_balance = withdraw(50, amount)
    except InsufficientFunds as error:
        print("error:", error)
    else:
        print("ok, balance:", new_balance)
    finally:
        print("checked", amount)""",
    },
    "python-file-handling": {
        "language": "Python",
        "code": """import io
from pathlib import Path, PurePosixPath

path = PurePosixPath("data/raw/sales.csv")
print(path.name, path.suffix, path.parent)
print(Path("reports") / "summary.md")       # safe path joining

buffer = io.StringIO()                      # in-memory text file
buffer.write("name,score\\nada,95\\nlinus,88\\n")
buffer.seek(0)
for line in buffer:                         # line by line
    print(line.strip().split(","))
print("closed:", buffer.closed)
buffer.close()""",
    },
    "python-iterators-generators": {
        "language": "Python",
        "code": """class Countdown:
    def __init__(self, start):
        self.current = start

    def __iter__(self):
        return self

    def __next__(self):
        if self.current <= 0:
            raise StopIteration
        self.current -= 1
        return self.current + 1

def read_lines(text):
    for line in text.splitlines():
        yield line.strip()

print(list(Countdown(3)))
print([line.upper() for line in read_lines("a\\n b \\n")])

iterator = iter([10, 20])
print(next(iterator), next(iterator, "done"))""",
    },
    "python-modules-packages": {
        "language": "Python",
        "code": """import json
import math

print(math.__name__, math.sqrt(16))
print(json.dumps({"track": "python", "ok": True}))

# A package is a directory of modules; build one in memory to see it.
import sys
import types

package = types.ModuleType("demo_pkg")
package.__path__ = []
module = types.ModuleType("demo_pkg.greeting")
module.hello = lambda name: f"hello {name}"
sys.modules["demo_pkg"] = package
sys.modules["demo_pkg.greeting"] = module

from demo_pkg.greeting import hello
print(hello("mentor"))""",
    },
    "python-gil-concurrency": {
        "language": "Python",
        "code": """import threading

counter = 0
lock = threading.Lock()

def bump(times):
    global counter
    for _ in range(times):
        with lock:              # one thread at a time
            counter += 1

threads = [threading.Thread(target=bump, args=(10_000,)) for _ in range(4)]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()

print("counter:", counter, "threads:", threading.active_count())

# The GIL lets only one thread run Python bytecode at a time:
# threads help with I/O waits, processes help with CPU work.""",
    },
    "python-complexity": {
        "language": "Python",
        "code": """def linear_steps(n):
    steps = 0
    for _ in range(n):          # O(n)
        steps += 1
    return steps

def quadratic_steps(n):
    steps = 0
    for _ in range(n):
        for _ in range(n):      # O(n^2)
            steps += 1
    return steps

for n in (10, 100):
    print(n, linear_steps(n), quadratic_steps(n))

# Space: building a new list costs O(n) extra memory.
print(len([x * 2 for x in range(5)]))""",
    },
    "py-virtual-environments": {
        "language": "Python",
        "code": """import sys

print("interpreter:", sys.version.split()[0])
print("executable:", sys.executable)
print("inside a virtual env:", sys.prefix != sys.base_prefix)
print("prefix:", sys.prefix)
print("first sys.path entries:")
for entry in sys.path[:3]:
    print(" ", entry or "<cwd>")""",
    },
    "py-package-management": {
        "language": "Python",
        "code": """from importlib.metadata import PackageNotFoundError, version

def report(name):
    try:
        return f"{name}=={version(name)}"
    except PackageNotFoundError:
        return f"{name} (not installed)"

for name in ("pip", "numpy", "pandas"):
    print(report(name))

# Dependencies live in sys.path; a lockfile pins exactly what is installed.
import sys
print("site-packages on path:", any("site-packages" in p for p in sys.path))""",
    },
    "py-pytest": {
        "language": "Python",
        "code": """# pytest discovers functions named test_* and reports failing asserts.
def add(a, b):
    return a + b

def test_add_integers():
    assert add(1, 2) == 3

def test_add_strings():
    assert add("a", "b") == "ab"

def test_negative():
    assert add(-1, 1) == 0

failures = 0
for name, test in sorted(globals().items()):
    if name.startswith("test_") and callable(test):
        try:
            test()
        except AssertionError:
            failures += 1
            print("FAILED", name)
        else:
            print("passed", name)
print("failures:", failures)""",
    },
    "py-design-patterns": {
        "language": "Python",
        "code": """# Strategy pattern: swap algorithms behind one interface.
class Pricing:
    def __init__(self, strategy):
        self.strategy = strategy

    def total(self, amount):
        return self.strategy(amount)

def regular(amount):
    return amount

def discount(percent):
    return lambda amount: round(amount * (1 - percent / 100), 2)

for strategy in (regular, discount(10), discount(25)):
    print(Pricing(strategy).total(200.0))

# Singleton via a module-level instance is another common pattern.
_cache = {}
print(_cache is _cache)""",
    },
    "py-clean-code": {
        "language": "Python",
        "code": """from dataclasses import dataclass

@dataclass
class Order:
    unit_price: float
    quantity: int

    def total(self):
        return self.unit_price * self.quantity

def apply_tax(amount, rate=0.18):
    # Return the amount with tax added.
    return round(amount * (1 + rate), 2)

orders = [Order(10.0, 2), Order(5.5, 4)]
subtotal = sum(order.total() for order in orders)
print("subtotal:", subtotal, "with tax:", apply_tax(subtotal))""",
    },

    # --------------------------------------------------------------------- SQL
    "sql-database-fundamentals": {
        "language": "SQL",
        "code": """CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT,
    year INTEGER
);
INSERT INTO books (title, author, year) VALUES
    ('SQL Basics', 'Ada', 2020),
    ('Data Modeling', 'Linus', 2021);

SELECT id, title, author FROM books WHERE year >= 2021;
-- A database is tables (relations) of rows (records) and columns (fields).
-- The primary key uniquely identifies each row; NOT NULL is a constraint.""",
    },
    "sql-ddl-dml-dql": {
        "language": "SQL",
        "code": """CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT, score INTEGER);
INSERT INTO students (name, score) VALUES ('ada', 95), ('linus', 72), ('grace', 88);
UPDATE students SET score = score + 5 WHERE name = 'linus';
DELETE FROM students WHERE score < 80;
SELECT id, name, score FROM students ORDER BY score DESC;
-- DDL: CREATE/ALTER/DROP define structure.
-- DML: INSERT/UPDATE/DELETE change rows.
-- DQL: SELECT reads rows.""",
    },
    "sql-select-where": {
        "language": "SQL",
        "code": """CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price REAL, stock INTEGER);
INSERT INTO products (name, price, stock) VALUES
    ('keyboard', 49.99, 10), ('mouse', 19.99, 0), ('monitor', 199.0, 4);

SELECT name, price FROM products
WHERE price BETWEEN 20 AND 200 AND stock > 0
ORDER BY price DESC
LIMIT 5;

SELECT name FROM products WHERE name LIKE '%o%' AND id IN (1, 2, 3);""",
    },
    "sql-group-by": {
        "language": "SQL",
        "code": """CREATE TABLE sales (region TEXT, product TEXT, amount REAL);
INSERT INTO sales VALUES
    ('north', 'widget', 100), ('north', 'gadget', 50),
    ('south', 'widget', 80),  ('south', 'widget', 20);

SELECT region, COUNT(*) AS orders, SUM(amount) AS total
FROM sales
GROUP BY region
HAVING SUM(amount) > 120
ORDER BY total DESC;

SELECT product, AVG(amount) AS avg_amount FROM sales GROUP BY product;""",
    },
    "sql-joins": {
        "language": "SQL",
        "code": """CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, amount REAL);
INSERT INTO customers VALUES (1, 'ada'), (2, 'linus'), (3, 'grace');
INSERT INTO orders VALUES (10, 1, 50.0), (11, 1, 30.0), (12, 2, 99.0);

SELECT c.name, o.amount
FROM customers AS c
INNER JOIN orders AS o ON o.customer_id = c.id
ORDER BY o.amount DESC;

SELECT c.name, COUNT(o.id) AS orders, COALESCE(SUM(o.amount), 0) AS total
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.id
GROUP BY c.id, c.name;""",
    },
    "sql-subqueries": {
        "language": "SQL",
        "code": """CREATE TABLE employees (id INTEGER PRIMARY KEY, name TEXT, salary REAL, dept TEXT);
INSERT INTO employees (name, salary, dept) VALUES
    ('ada', 120, 'eng'), ('linus', 90, 'eng'), ('grace', 130, 'ops'), ('alan', 70, 'ops');

SELECT name, salary FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees);   -- scalar subquery

SELECT name FROM employees
WHERE dept IN (SELECT dept FROM employees GROUP BY dept HAVING AVG(salary) > 100);

SELECT name FROM employees AS e
WHERE EXISTS (SELECT 1 FROM employees AS m WHERE m.salary > e.salary + 40);""",
    },
    "sql-ctes": {
        "language": "SQL",
        "code": """CREATE TABLE payments (id INTEGER PRIMARY KEY, customer TEXT, amount REAL);
INSERT INTO payments (customer, amount) VALUES
    ('ada', 10), ('ada', 30), ('linus', 20), ('grace', 5), ('grace', 45);

WITH totals AS (
    SELECT customer, SUM(amount) AS total
    FROM payments
    GROUP BY customer
),
big_spenders AS (
    SELECT * FROM totals WHERE total > 20
)
SELECT customer, total FROM big_spenders ORDER BY total DESC;

-- A CTE names a subquery so a long pipeline reads top to bottom.""",
    },
    "sql-indexes": {
        "language": "SQL",
        "code": """CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT, city TEXT);
INSERT INTO users (email, city) VALUES
    ('ada@example.com', 'chennai'), ('linus@example.com', 'helsinki');

CREATE INDEX idx_users_city ON users (city);

EXPLAIN QUERY PLAN SELECT * FROM users WHERE city = 'chennai';
-- SEARCH users USING INDEX idx_users_city (city=?)
-- An index speeds up lookups but adds storage and slows down writes.
SELECT email FROM users WHERE city = 'chennai';""",
    },
    "sql-normalization": {
        "language": "SQL",
        "code": """-- Unnormalized: customer details repeat on every order.
CREATE TABLE raw_orders (order_id INTEGER, customer TEXT, city TEXT, product TEXT);
INSERT INTO raw_orders VALUES (1, 'ada', 'chennai', 'book'), (2, 'ada', 'chennai', 'pen');

-- Normalized: one fact per table, joined back by key.
CREATE TABLE customers_n (id INTEGER PRIMARY KEY, name TEXT, city TEXT);
CREATE TABLE orders_n (id INTEGER PRIMARY KEY, customer_id INTEGER, product TEXT);
INSERT INTO customers_n VALUES (1, 'ada', 'chennai');
INSERT INTO orders_n VALUES (1, 1, 'book'), (2, 1, 'pen');

SELECT c.name, c.city, o.product
FROM orders_n AS o JOIN customers_n AS c ON c.id = o.customer_id;

-- 1NF: atomic values. 2NF: no partial key dependencies. 3NF: no transitive ones.""",
    },
    "sql-transactions": {
        "language": "SQL",
        "code": """CREATE TABLE accounts (id INTEGER PRIMARY KEY, owner TEXT, balance REAL);

BEGIN;
INSERT INTO accounts VALUES (1, 'ada', 100), (2, 'linus', 50);
UPDATE accounts SET balance = balance - 25 WHERE id = 1;
UPDATE accounts SET balance = balance + 25 WHERE id = 2;
COMMIT;
SELECT * FROM accounts;   -- both updates persisted

BEGIN;
UPDATE accounts SET balance = 0 WHERE id = 1;
ROLLBACK;
SELECT * FROM accounts;   -- the rollback undid the change""",
    },
    "sql-query-optimization": {
        "language": "SQL",
        "code": """CREATE TABLE events (id INTEGER PRIMARY KEY, kind TEXT, created_at TEXT);
INSERT INTO events (kind, created_at) VALUES
    ('click', '2024-01-01'), ('view', '2024-01-02'), ('click', '2024-02-01');

-- Slow: a function on the column prevents index use.
EXPLAIN QUERY PLAN SELECT * FROM events WHERE substr(kind, 1, 1) = 'c';

CREATE INDEX idx_events_kind ON events (kind);

-- Fast: compare the bare column so the index can be used.
EXPLAIN QUERY PLAN SELECT * FROM events WHERE kind = 'click';
SELECT kind, COUNT(*) FROM events WHERE kind = 'click' GROUP BY kind;""",
    },
    "sql-null-semantics": {
        "language": "SQL",
        "code": """CREATE TABLE staff (id INTEGER PRIMARY KEY, name TEXT, manager TEXT);
INSERT INTO staff VALUES (1, 'ada', NULL), (2, 'linus', 'ada'), (3, 'grace', NULL);

SELECT name FROM staff WHERE manager = NULL;      -- returns nothing
SELECT name FROM staff WHERE manager IS NULL;     -- correct check
SELECT name, COALESCE(manager, 'none') AS manager FROM staff;
SELECT COUNT(*) AS rows_total, COUNT(manager) AS with_manager FROM staff;
-- NULL means unknown: comparisons with = are UNKNOWN, aggregates skip it.""",
    },
    "sql-practical-database": {
        "language": "SQL",
        "code": """CREATE TABLE authors (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    author_id INTEGER NOT NULL REFERENCES authors(id),
    title TEXT NOT NULL,
    price REAL CHECK (price >= 0)
);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    book_id INTEGER REFERENCES books(id),
    quantity INTEGER NOT NULL DEFAULT 1
);
INSERT INTO authors VALUES (1, 'ada'), (2, 'grace');
INSERT INTO books VALUES (10, 1, 'SQL in Practice', 30.0), (11, 2, 'Data Models', 25.0);
INSERT INTO orders VALUES (100, 10, 2), (101, 10, 1), (102, 11, 4);

SELECT a.name AS author, b.title, SUM(o.quantity) AS sold,
       SUM(o.quantity * b.price) AS revenue
FROM orders AS o
JOIN books AS b ON b.id = o.book_id
JOIN authors AS a ON a.id = b.author_id
GROUP BY a.name, b.title
ORDER BY revenue DESC;""",
    },
    "db-migrations": {
        "language": "SQL",
        "code": """-- v1 schema
CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT);
INSERT INTO users (name) VALUES ('ada'), ('linus');

-- migration 001: add a column with a safe default
ALTER TABLE users ADD COLUMN email TEXT DEFAULT 'unknown';

-- migration 002: backfill existing rows
UPDATE users SET email = lower(name) || '@example.com' WHERE email = 'unknown';

-- migration 003: enforce the new rule (SQLite rebuilds the table)
CREATE TABLE users_new (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL
);
INSERT INTO users_new SELECT id, name, email FROM users;
DROP TABLE users;
ALTER TABLE users_new RENAME TO users;

SELECT * FROM users;
-- Migrations are ordered, repeatable steps tracked by a version table.""",
    },
    "sql-backup-recovery": {
        "language": "SQL",
        "code": """CREATE TABLE invoices (id INTEGER PRIMARY KEY, customer TEXT, amount REAL);
INSERT INTO invoices VALUES (1, 'ada', 100), (2, 'linus', 50), (3, 'grace', 75);

-- Logical backup: copy the table before a risky change.
CREATE TABLE invoices_backup AS SELECT * FROM invoices;

DELETE FROM invoices WHERE id = 3;   -- accidental data loss
SELECT COUNT(*) AS after_delete FROM invoices;

-- Recovery: restore the missing rows from the backup.
INSERT INTO invoices SELECT * FROM invoices_backup
WHERE id NOT IN (SELECT id FROM invoices);
SELECT * FROM invoices ORDER BY id;

-- Real backups also include the schema; test restores regularly.""",
    },

    # ----------------------------------------------------------- Data science
    "ds-descriptive-statistics": {
        "language": "Python",
        "code": """from statistics import mean, median, mode, pstdev, stdev

scores = [72, 85, 85, 90, 95, 61, 85]
print("n:", len(scores))
print("mean:", round(mean(scores), 2))
print("median:", median(scores))
print("mode:", mode(scores))
print("std (sample):", round(stdev(scores), 2), "std (population):", round(pstdev(scores), 2))
sorted_scores = sorted(scores)
print("range:", sorted_scores[-1] - sorted_scores[0])""",
    },
    "ds-probability": {
        "language": "Python",
        "code": """import random

random.seed(7)
rolls = [random.randint(1, 6) for _ in range(10_000)]

for face in range(1, 7):
    empirical = rolls.count(face) / len(rolls)
    print(face, round(empirical, 3), "theory", round(1 / 6, 3))

even = sum(1 for roll in rolls if roll % 2 == 0) / len(rolls)
print("P(even) empirical:", round(even, 3), "theory:", 0.5)
print("P(not 6):", round(1 - rolls.count(6) / len(rolls), 3))""",
    },
    "ds-distributions": {
        "language": "Python",
        "code": """import random
from math import exp, factorial, pi, sqrt

random.seed(1)

# Binomial: number of successes in n trials
def binomial_pmf(k, n, p):
    return factorial(n) / (factorial(k) * factorial(n - k)) * p ** k * (1 - p) ** (n - k)

print("binomial P(3 of 5, p=0.5):", round(binomial_pmf(3, 5, 0.5), 3))

# Normal density
def normal_pdf(x, mu=0.0, sigma=1.0):
    return exp(-((x - mu) ** 2) / (2 * sigma ** 2)) / (sigma * sqrt(2 * pi))

print("normal density at 0:", round(normal_pdf(0), 3))

# Exponential samples: mean should approach 1/lambda
samples = [random.expovariate(2.0) for _ in range(10_000)]
print("exponential mean:", round(sum(samples) / len(samples), 3), "theory:", 0.5)""",
    },
    "ds-hypothesis-testing": {
        "language": "Python",
        "code": """import random

random.seed(42)
control = [random.gauss(10, 2) for _ in range(30)]
variant = [random.gauss(11, 2) for _ in range(30)]

observed = sum(variant) / len(variant) - sum(control) / len(control)

pool = control + variant
extreme = 0
for _ in range(2_000):
    random.shuffle(pool)
    diff = sum(pool[30:]) / 30 - sum(pool[:30]) / 30
    extreme += abs(diff) >= abs(observed)

p_value = extreme / 2_000
print("observed diff:", round(observed, 2))
print("permutation p-value:", round(p_value, 3))
print("reject H0 at 5%:", p_value < 0.05)""",
    },
    "ds-correlation": {
        "language": "Python",
        "code": """from statistics import correlation

hours_studied = [1, 2, 3, 4, 5, 6]
scores = [45, 50, 61, 64, 78, 82]
ice_cream = [10, 30, 40, 55, 60, 70]

print("r(hours, score):", round(correlation(hours_studied, scores), 3))
print("r(ice cream, score):", round(correlation(ice_cream, scores), 3))
# Both correlate, but only a controlled experiment can show causation:
# ice cream sales and scores may share a hidden cause (e.g. season).""",
    },
    "ds-regression": {
        "language": "Python",
        "code": """import numpy as np

x = np.array([1, 2, 3, 4, 5], dtype=float)
y = np.array([2.1, 3.9, 6.2, 7.8, 10.1])

slope, intercept = np.polyfit(x, y, deg=1)
predictions = slope * x + intercept
ss_res = ((y - predictions) ** 2).sum()
ss_tot = ((y - y.mean()) ** 2).sum()

print("slope:", round(slope, 3), "intercept:", round(intercept, 3))
print("R^2:", round(1 - ss_res / ss_tot, 3))
print("predict 6:", round(slope * 6 + intercept, 2))""",
    },
    "ds-data-cleaning": {
        "language": "Python",
        "code": """import pandas as pd

raw = pd.DataFrame({
    "name": [" ada ", "Linus", "ada", None],
    "score": ["95", "88", None, "70"],
    "city": ["Chennai", "chennai ", "Chennai", "Delhi"],
})

clean = raw.copy()
clean["name"] = clean["name"].str.strip().str.title()
clean["city"] = clean["city"].str.strip().str.title()
clean["score"] = pd.to_numeric(clean["score"], errors="coerce")
clean = clean.dropna(subset=["name"])
clean["score"] = clean["score"].fillna(clean["score"].median())
clean = clean.drop_duplicates(subset=["name", "city"])
print(clean)
print(clean.dtypes.to_dict())""",
    },
    "ds-feature-engineering": {
        "language": "Python",
        "code": """import pandas as pd

df = pd.DataFrame({
    "price": [100, 250, 80, 400],
    "units": [2, 1, 5, 2],
    "category": ["book", "laptop", "book", "laptop"],
})

df["revenue"] = df["price"] * df["units"]
df["price_per_unit"] = (df["revenue"] / df["units"]).round(1)
df["is_premium"] = (df["price"] >= 200).astype(int)
df["price_band"] = pd.cut(df["price"], bins=[0, 100, 300, 500], labels=["low", "mid", "high"])
encoded = pd.get_dummies(df, columns=["category"], prefix="cat")

print(df)
print(encoded.filter(like="cat_").astype(int))""",
    },
    "ds-visualization": {
        "language": "Python",
        "code": """import pandas as pd

counts = pd.Series({"python": 42, "sql": 30, "math": 18, "ml": 25}).sort_values()
width = 30

for label, value in counts.items():
    bar = "#" * round(value / counts.max() * width)
    print(f"{label:>6} | {bar} {value}")
# Text bars show the same shape a bar chart would: ranking and relative size.""",
    },
    "ds-pandas-numpy": {
        "language": "Python",
        "code": """import numpy as np
import pandas as pd

df = pd.DataFrame({
    "team": ["a", "a", "b", "b"],
    "score": [10, 20, 5, 15],
})

print(df.groupby("team")["score"].agg(["mean", "sum"]))

values = df["score"].to_numpy()
print("numpy mean:", values.mean(), "std:", values.std().round(2))
print("vectorised:", (values * 2 + 1).tolist())

print(pd.merge(
    df,
    pd.DataFrame({"team": ["a", "b"], "name": ["alpha", "beta"]}),
    on="team",
).head(2))""",
    },
    "ds-statistical-interpretation": {
        "language": "Python",
        "code": """import random

random.seed(3)
control = [random.gauss(50, 10) for _ in range(25)]
treatment = [random.gauss(56, 10) for _ in range(25)]

mean_c = sum(control) / 25
mean_t = sum(treatment) / 25
diff = mean_t - mean_c
pooled = (sum((x - mean_c) ** 2 for x in control)
          + sum((x - mean_t) ** 2 for x in treatment)) / 48
effect = diff / (pooled ** 0.5)      # Cohen's d

diffs = []
for _ in range(1000):
    sample = random.sample(control + treatment, 50)
    diffs.append(sum(sample[25:]) / 25 - sum(sample[:25]) / 25)
diffs.sort()
ci = (round(diffs[24], 2), round(diffs[974], 2))

print("mean diff:", round(diff, 2))
print("Cohen's d:", round(effect, 2))
print("bootstrap 95% CI:", ci)
print("CI excludes 0:", ci[0] > 0 or ci[1] < 0)""",
    },

    # ------------------------------------------------------------- Math/stats
    "math-vectors": {
        "language": "Python",
        "code": """import math

u = [3.0, 4.0]
v = [1.0, 2.0]

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def norm(a):
    return math.sqrt(dot(a, a))

def cosine(a, b):
    return dot(a, b) / (norm(a) * norm(b))

print("u . v =", dot(u, v))
print("||u|| =", norm(u))
print("cosine =", round(cosine(u, v), 3))
projection = [dot(u, v) / dot(v, v) * x for x in v]
print("projection of u onto v =", projection)""",
    },
    "math-matrices": {
        "language": "Python",
        "code": """def matmul(a, b):
    rows, inner, cols = len(a), len(b), len(b[0])
    return [[sum(a[i][k] * b[k][j] for k in range(inner))
             for j in range(cols)] for i in range(rows)]

def transpose(a):
    return [list(row) for row in zip(*a)]

a = [[1, 2], [3, 4]]
b = [[5, 6], [7, 8]]
print("A*B =", matmul(a, b))
print("A^T =", transpose(a))

# Matrix-vector product: a linear transformation of a point.
print("A*point =", matmul(a, [[2], [3]]))

det = a[0][0] * a[1][1] - a[0][1] * a[1][0]
print("det(A) =", det)""",
    },
    "math-probability": {
        "language": "Python",
        "code": """from itertools import product

die = range(1, 7)
outcomes = list(product(die, die))
print("sample space:", len(outcomes))

def probability(event):
    return sum(1 for outcome in outcomes if event(outcome)) / len(outcomes)

print("P(sum = 7):", round(probability(lambda o: sum(o) == 7), 3))
print("P(at least one 6):", round(probability(lambda o: 6 in o), 3))
# Complement rule: P(not A) = 1 - P(A)
print("P(no 6):", round(1 - probability(lambda o: 6 in o), 3))
# Independent events multiply: P(6 then 6) = 1/6 * 1/6
print("P(double 6):", round(probability(lambda o: o == (6, 6)), 3), round(1 / 36, 3))""",
    },
    "math-bayes": {
        "language": "Python",
        "code": """# A test for a rare disease: 1% prevalence, 99% sensitivity, 5% false positives.
prevalence = 0.01
sensitivity = 0.99      # P(positive | sick)
false_positive = 0.05   # P(positive | healthy)

p_positive = sensitivity * prevalence + false_positive * (1 - prevalence)
posterior = sensitivity * prevalence / p_positive

print("P(positive):", round(p_positive, 4))
print("P(sick | positive):", round(posterior, 4))
print("P(healthy | positive):", round(1 - posterior, 4))
# The base rate matters: most positives come from the large healthy group.""",
    },
    "math-descriptive-stats": {
        "language": "Python",
        "code": """data = [4, 8, 15, 16, 23, 42]

def percentile(values, p):
    ordered = sorted(values)
    index = (len(ordered) - 1) * p
    lower = int(index)
    upper = min(lower + 1, len(ordered) - 1)
    weight = index - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight

n = len(data)
mean = sum(data) / n
variance = sum((x - mean) ** 2 for x in data) / (n - 1)   # sample variance
ordered = sorted(data)
median = (ordered[n // 2] if n % 2 else (ordered[n // 2 - 1] + ordered[n // 2]) / 2)

print("mean:", round(mean, 2))
print("median:", median)
print("std:", round(variance ** 0.5, 2))
print("Q1:", percentile(data, 0.25), "Q3:", percentile(data, 0.75))
print("IQR:", round(percentile(data, 0.75) - percentile(data, 0.25), 2))""",
    },
    "math-hypothesis": {
        "language": "Python",
        "code": """import math

# Two-proportion z-test: conversion A 50/1000 vs B 65/1000
a_success, a_n = 50, 1000
b_success, b_n = 65, 1000

p_a, p_b = a_success / a_n, b_success / b_n
pooled = (a_success + b_success) / (a_n + b_n)
se = math.sqrt(pooled * (1 - pooled) * (1 / a_n + 1 / b_n))
z = (p_b - p_a) / se
p_value = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))

print("rates:", round(p_a, 3), round(p_b, 3))
print("z:", round(z, 2))
print("two-sided p:", round(p_value, 4))
print("reject H0 at 5%:", p_value < 0.05)""",
    },
    "math-distributions": {
        "language": "Python",
        "code": """from math import comb, exp, pi, sqrt

# Binomial: n trials, success probability p
def binomial(k, n, p):
    return comb(n, k) * p ** k * (1 - p) ** (n - k)

# Normal probability density function
def normal(x, mu=0.0, sigma=1.0):
    return exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * sqrt(2 * pi))

print("binomial P(2 of 4, p=.5):", round(binomial(2, 4, 0.5), 3))
print("binomial mean:", 4 * 0.5, "variance:", 4 * 0.5 * 0.5)
print("normal pdf(0):", round(normal(0), 3))
print("normal pdf(1):", round(normal(1), 3))
print("68-95-99.7 rule: pdf(0) is the peak, tails decay with |x|")""",
    },
    "math-calculus": {
        "language": "Python",
        "code": """def derivative(f, x, h=1e-6):
    return (f(x + h) - f(x - h)) / (2 * h)

def gradient(f, point, h=1e-6):
    return [(f(*[p + (h if i == j else 0) for j, p in enumerate(point)])
             - f(*[p - (h if i == j else 0) for j, p in enumerate(point)])) / (2 * h)
            for i in range(len(point))]

f = lambda x: x ** 3 - 3 * x
g = lambda x, y: x ** 2 + 3 * x * y

print("f'(2) numeric:", round(derivative(f, 2), 3), "exact:", 3 * 2 ** 2 - 3)
print("grad at (1, 2):", [round(v, 2) for v in gradient(g, [1, 2])], "exact: [8, 3]")""",
    },
    "math-optimization": {
        "language": "Python",
        "code": """# Minimise f(x, y) = (x - 3)^2 + 2 * (y + 1)^2 with gradient descent.
def f(point):
    x, y = point
    return (x - 3) ** 2 + 2 * (y + 1) ** 2

def grad(point):
    x, y = point
    return [2 * (x - 3), 4 * (y + 1)]

point = [0.0, 0.0]
learning_rate = 0.1
for step in range(30):
    g = grad(point)
    point = [p - learning_rate * gi for p, gi in zip(point, g)]
    if step % 10 == 0:
        print(step, [round(p, 3) for p in point], round(f(point), 4))

print("final:", [round(p, 3) for p in point], "loss:", round(f(point), 6))""",
    },
}
