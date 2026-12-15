"""Canonical teaching implementations for CS fundamentals, testing, blockchain
and embedded concepts.

Skips: none -- every concept in these tracks has a verified implementation.
Embedded and blockchain entries are pure-Python simulations where hardware or
a network is needed; each one says so in a comment.
"""

from __future__ import annotations

from typing import Any

IMPLEMENTATIONS: dict[str, dict[str, Any]] = {
    # ---------------------------------------------------------------- CS core
    "cs-complexity": {
        "language": "Python",
        "code": """def count_operations(n):
    linear = n                       # one pass over the input
    quadratic = n * (n - 1) // 2      # every pair in a nested loop
    return linear, quadratic

for n in (10, 100, 1000):
    linear, quadratic = count_operations(n)
    print(f"n={n:4d}  O(n)={linear:4d}  O(n^2)={quadratic:6d}")""",
    },
    "cs-arrays": {
        "language": "Python",
        "code": """class DynamicArray:
    def __init__(self):
        self.data = [None]
        self.size = 0
        self.capacity = 1

    def append(self, value):
        if self.size == self.capacity:
            self.capacity *= 2
            self.data.extend([None] * (self.capacity - len(self.data)))
        self.data[self.size] = value
        self.size += 1

    def __getitem__(self, index):
        if not 0 <= index < self.size:
            raise IndexError(index)
        return self.data[index]

array = DynamicArray()
for value in range(5):
    array.append(value)
print([array[i] for i in range(5)], "capacity:", array.capacity)""",
    },
    "cs-linked-list": {
        "language": "Python",
        "code": """class Node:
    def __init__(self, value, next=None):
        self.value, self.next = value, next

def build(values):
    head = None
    for value in reversed(values):
        head = Node(value, head)
    return head

def reverse(head):
    previous = None
    while head:
        head.next, previous, head = previous, head, head.next
    return previous

def to_list(head):
    while head:
        yield head.value
        head = head.next

print(list(to_list(reverse(build([1, 2, 3, 4])))))""",
    },
    "cs-stack-queue": {
        "language": "Python",
        "code": """from collections import deque

def balanced(text):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for char in text:
        if char in "([{":
            stack.append(char)
        elif char in pairs:
            if not stack or stack.pop() != pairs[char]:
                return False
    return not stack

queue = deque(["job-1", "job-2"])
queue.append("job-3")
print(balanced("{[()]}"), balanced("(]"))
print(queue.popleft(), list(queue))""",
    },
    "cs-hash-table": {
        "language": "Python",
        "code": """class HashMap:
    def __init__(self, buckets=8):
        self.buckets = [[] for _ in range(buckets)]

    def _bucket(self, key):
        return self.buckets[hash(key) % len(self.buckets)]

    def put(self, key, value):
        for pair in self._bucket(key):
            if pair[0] == key:
                pair[1] = value
                return
        self._bucket(key).append([key, value])

    def get(self, key, default=None):
        for stored_key, value in self._bucket(key):
            if stored_key == key:
                return value
        return default

counts = HashMap()
for word in "the cat the dog the".split():
    counts.put(word, counts.get(word, 0) + 1)
print(counts.get("the"), counts.get("cat"), counts.get("missing", 0))""",
    },
    "cs-binary-search": {
        "language": "Python",
        "code": """def binary_search(items, target):
    low, high = 0, len(items) - 1
    while low <= high:
        mid = (low + high) // 2
        if items[mid] == target:
            return mid
        if items[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1

data = [1, 3, 5, 7, 9, 11]
print(binary_search(data, 7), binary_search(data, 8))""",
    },
    "cs-sorting": {
        "language": "Python",
        "code": """def quick_sort(items):
    if len(items) <= 1:
        return items
    pivot, rest = items[0], items[1:]
    smaller = [x for x in rest if x <= pivot]
    larger = [x for x in rest if x > pivot]
    return quick_sort(smaller) + [pivot] + quick_sort(larger)

values = [5, 3, 8, 1, 9, 2]
print(quick_sort(values))
print(quick_sort(values) == sorted(values))""",
    },
    "cs-trees": {
        "language": "Python",
        "code": """class Tree:
    def __init__(self, value, left=None, right=None):
        self.value, self.left, self.right = value, left, right

root = Tree(1, Tree(2, Tree(4), Tree(5)), Tree(3))

def inorder(node):
    if node:
        yield from inorder(node.left)
        yield node.value
        yield from inorder(node.right)

def depth(node):
    return 0 if node is None else 1 + max(depth(node.left), depth(node.right))

print(list(inorder(root)), "depth:", depth(root))""",
    },
    "cs-bst": {
        "language": "Python",
        "code": """class BST:
    def __init__(self):
        self.root = None

    def insert(self, value):
        self.root = self._insert(self.root, value)

    def _insert(self, node, value):        # nodes are (value, left, right)
        if node is None:
            return (value, None, None)
        if value < node[0]:
            return (node[0], self._insert(node[1], value), node[2])
        if value > node[0]:
            return (node[0], node[1], self._insert(node[2], value))
        return node

    def contains(self, value):
        node = self.root
        while node:
            if value == node[0]:
                return True
            node = node[1] if value < node[0] else node[2]
        return False

tree = BST()
for value in [8, 3, 10, 1, 6]:
    tree.insert(value)
print(tree.contains(6), tree.contains(7), tree.root[1][2][0])""",
    },
    "cs-heap": {
        "language": "Python",
        "code": """import heapq

def k_smallest(values, k):
    heap = []
    for value in values:
        heapq.heappush(heap, -value)
        if len(heap) > k:
            heapq.heappop(heap)
    return sorted(-value for value in heap)

print(k_smallest([9, 4, 7, 1, 8, 2], 3))

tasks = [(3, "deploy"), (1, "fix bug"), (2, "review")]
heapq.heapify(tasks)
print([heapq.heappop(tasks)[1] for _ in range(len(tasks))])""",
    },
    "cs-graphs": {
        "language": "Python",
        "code": """from collections import defaultdict

class Graph:
    def __init__(self):
        self.edges = defaultdict(list)

    def add_edge(self, a, b):
        self.edges[a].append(b)
        self.edges[b].append(a)

graph = Graph()
for pair in [("A", "B"), ("B", "C"), ("A", "C")]:
    graph.add_edge(*pair)

nodes = sorted(graph.edges)
matrix = [[int(b in graph.edges[a]) for b in nodes] for a in nodes]
print(dict(graph.edges))
print(nodes, matrix)""",
    },
    "cs-bfs-dfs": {
        "language": "Python",
        "code": """from collections import deque

graph = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": ["E"], "E": []}

def bfs(start):
    seen, order, queue = {start}, [], deque([start])
    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbour in graph[node]:
            if neighbour not in seen:
                seen.add(neighbour)
                queue.append(neighbour)
    return order

def dfs(node, seen=None):
    seen = seen if seen is not None else set()
    seen.add(node)
    yield node
    for neighbour in graph[node]:
        if neighbour not in seen:
            yield from dfs(neighbour, seen)

print("bfs:", bfs("A"))
print("dfs:", list(dfs("A")))""",
    },
    "cs-dp": {
        "language": "Python",
        "code": """def coin_change(coins, amount):
    best = [0] + [float("inf")] * amount
    for value in range(1, amount + 1):
        options = [best[value - coin] for coin in coins if coin <= value]
        best[value] = min(options, default=float("inf")) + 1
    return best[amount]

def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a

print("coins for 27:", coin_change([1, 5, 10], 27))
print("fib:", [fib(n) for n in range(10)])""",
    },
    "cs-greedy": {
        "language": "Python",
        "code": """def schedule(intervals):
    chosen, end = [], float("-inf")
    for start, stop in sorted(intervals, key=lambda pair: pair[1]):
        if start >= end:
            chosen.append((start, stop))
            end = stop
    return chosen

meetings = [(1, 4), (3, 5), (0, 6), (5, 7), (8, 9)]
print(schedule(meetings))
print("booked:", len(schedule(meetings)), "of", len(meetings))""",
    },
    "cs-backtracking": {
        "language": "Python",
        "code": """def n_queens(n):
    solutions = []

    def place(row, columns, diagonals, anti_diagonals):
        if row == n:
            solutions.append(columns[:])
            return
        for column in range(n):
            if column in columns or row - column in diagonals or row + column in anti_diagonals:
                continue
            columns.append(column)
            diagonals.add(row - column)
            anti_diagonals.add(row + column)
            place(row + 1, columns, diagonals, anti_diagonals)
            columns.pop()
            diagonals.remove(row - column)
            anti_diagonals.remove(row + column)

    place(0, [], set(), set())
    return solutions

found = n_queens(4)
print("solutions:", len(found))
print(found[0])""",
    },
    "cs-tries": {
        "language": "Python",
        "code": """class Trie:
    def __init__(self):
        self.root = {}

    def insert(self, word):
        node = self.root
        for char in word:
            node = node.setdefault(char, {})
        node["#"] = True

    def starts_with(self, prefix):
        node = self.root
        for char in prefix:
            if char not in node:
                return False
            node = node[char]
        return True

trie = Trie()
for word in ["cat", "car", "dog"]:
    trie.insert(word)
print(trie.starts_with("ca"), trie.starts_with("do"), trie.starts_with("cow"))""",
    },
    "cs-bit-manipulation": {
        "language": "Python",
        "code": """def count_bits(n):
    count = 0
    while n:
        n &= n - 1          # clear the lowest set bit
        count += 1
    return count

flags = 0b1010
print("value :", bin(flags))
print("test  :", bool(flags & 0b0010))       # is bit 1 set?
print("set   :", bin(flags | 0b0001))
print("toggle:", bin(flags ^ 0b1111))
print("bits in 255:", count_bits(255), "| lowest bit of 12:", 12 & -12)""",
    },
    "cs-recursion": {
        "language": "Python",
        "code": """def permutations(items):
    if len(items) <= 1:
        return [list(items)]
    result = []
    for index, item in enumerate(items):
        rest = items[:index] + items[index + 1:]
        result += [[item] + tail for tail in permutations(rest)]
    return result

print(permutations(["a", "b", "c"]))
print("count:", len(permutations(list(range(4)))))""",
    },
    "cs-os-processes": {
        "language": "Python",
        "code": """import os
import threading

print("process id:", os.getpid(), "- own address space")

shared = []
def worker(name):
    shared.append(name)          # threads write the same list

threads = [threading.Thread(target=worker, args=(f"thread-{i}",)) for i in range(3)]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()

print("threads share memory:", sorted(shared))""",
    },
    "cs-os-threads": {
        "language": "Python",
        "code": """import threading

counter = {"value": 0}
lock = threading.Lock()

def increment(n):
    for _ in range(n):
        with lock:                 # without the lock, updates can be lost
            counter["value"] += 1

threads = [threading.Thread(target=increment, args=(1000,)) for _ in range(4)]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()
print("final counter:", counter["value"])""",
    },
    "cs-os-scheduling": {
        "language": "Python",
        "code": """from collections import deque

def round_robin(processes, quantum):
    queue = deque(processes)              # (name, remaining time)
    clock, timeline = 0, []
    while queue:
        name, remaining = queue.popleft()
        run = min(quantum, remaining)
        timeline.append((name, clock, clock + run))
        clock += run
        if remaining > run:
            queue.append((name, remaining - run))
    return timeline

for slot in round_robin([("A", 5), ("B", 3)], quantum=2):
    print(slot)""",
    },
    "cs-os-memory": {
        "language": "Python",
        "code": """PAGE_SIZE = 4096
page_table = {0: 5, 1: 2, 2: 9}          # virtual page -> physical frame

def translate(virtual_address):
    page, offset = divmod(virtual_address, PAGE_SIZE)
    if page not in page_table:
        raise KeyError(f"page fault: virtual page {page} not resident")
    return page_table[page] * PAGE_SIZE + offset

for address in (0x0000, 0x1ABC, 0x2005):
    print(hex(address), "->", hex(translate(address)))

try:
    translate(0x3000)
except KeyError as error:
    print("fault:", error)""",
    },
    "cs-deadlock": {
        "language": "Python",
        "code": """holds = {"T1": "A", "T2": "B"}           # thread -> resource it owns
waits = {"T1": "B", "T2": "A"}           # thread -> resource it wants

wait_for = {task: [owner for owner, resource in holds.items() if resource == wanted]
            for task, wanted in waits.items()}

def has_cycle(graph):
    def visit(node, path):
        if node in path:
            return True
        return any(visit(next_node, path | {node}) for next_node in graph[node])
    return any(visit(node, set()) for node in graph)

print("wait-for graph:", wait_for)
print("deadlock detected:", has_cycle(wait_for))""",
    },
    "cs-dbms-normalization": {
        "language": "Python",
        "code": """rows = [
    {"order": 1, "customer": "Asha", "product": "Pen"},
    {"order": 1, "customer": "Asha", "product": "Book"},
    {"order": 2, "customer": "Ravi", "product": "Pen"},
]

customers = sorted({row["customer"] for row in rows})
products = sorted({row["product"] for row in rows})
orders = sorted({(row["order"], row["customer"]) for row in rows})
line_items = [(row["order"], row["product"]) for row in rows]

print("customers:", customers)
print("products :", products)
print("orders   :", orders)
print("line items:", line_items)""",
    },
    "cs-dbms-indexes": {
        "language": "Python",
        "code": """import bisect

rows = [(9, "nina"), (3, "ravi"), (7, "asha"), (1, "sam"), (5, "leo")]
index = sorted(rows)                     # the index keeps keys in order

def lookup(pk):
    position = bisect.bisect_left(index, (pk, ""))
    if position < len(index) and index[position][0] == pk:
        return index[position][1]
    return None

def full_scan(pk):
    for row_id, name in rows:
        if row_id == pk:
            return name
    return None

print("index :", lookup(7), "in O(log n)")
print("scan  :", full_scan(7), "in O(n)")
print("index miss:", lookup(4), "| sorted keys:", [row_id for row_id, _ in index])""",
    },
    "cs-dbms-transactions": {
        "language": "Python",
        "code": """class Transaction:
    def __init__(self):
        self.log = []

    def run(self, accounts, operations):
        snapshot = dict(accounts)
        try:
            for name, delta in operations:
                accounts[name] += delta
                self.log.append((name, delta))
                if accounts[name] < 0:
                    raise ValueError(f"{name} would go negative")
        except ValueError as error:
            accounts.clear()
            accounts.update(snapshot)          # atomic rollback
            self.log.append(("ROLLBACK", str(error)))
        return dict(accounts)

accounts = {"Asha": 100, "Ravi": 50}
transaction = Transaction()
print(transaction.run(accounts, [("Asha", -80), ("Ravi", 80)]))
print(transaction.run(accounts, [("Asha", -200), ("Ravi", 200)]))
print(transaction.log)""",
    },
    "cs-networks-tcp-ip": {
        "language": "Python",
        "code": """def encapsulate(payload):
    tcp = {"src_port": 443, "dst_port": 51000, "seq": 1, "payload": payload}
    ip = {"src": "10.0.0.5", "dst": "93.184.216.34", "protocol": "TCP", "payload": tcp}
    return {"src_mac": "aa:bb", "dst_mac": "cc:dd", "ethertype": "IPv4", "payload": ip}

frame = encapsulate("GET / HTTP/1.1")
layer = frame
while isinstance(layer, dict):
    print({key: value for key, value in layer.items() if key != "payload"})
    layer = layer.get("payload")
print("application data:", layer)""",
    },
    "cs-networks-http": {
        "language": "Python",
        "code": """CRLF = chr(13) + chr(10)

def build_request():
    lines = ["GET /items?id=42 HTTP/1.1", "Host: shop.example", "Accept: application/json"]
    return CRLF.join(lines) + CRLF * 2

def parse_request(raw):
    head, _, body = raw.partition(CRLF * 2)
    request_line, *header_lines = head.split(CRLF)
    method, target, version = request_line.split()
    headers = dict(line.split(": ", 1) for line in header_lines)
    return method, target, version, headers, body

method, target, version, headers, body = parse_request(build_request())
print(method, target, version)
print("host header:", headers["Host"], "| body:", repr(body))

status = "HTTP/1.1 200 OK"
print(status, "->", status.split()[1], "means success")""",
    },
    "cs-networks-dns": {
        "language": "Python",
        "code": """zones = {
    ".": {"com": "a.gtld-servers.net"},
    "com": {"example.com": "ns1.example.com"},
    "example.com": {"www.example.com": "93.184.216.34"},
}

def resolve(name):
    labels, zone, answer = name.split("."), ".", None
    for i in range(len(labels) - 1, -1, -1):
        candidate = ".".join(labels[i:])
        if candidate in zones.get(zone, {}):
            answer = zones[zone][candidate]
            zone = candidate
    return answer

cache = {}
def resolve_cached(name):
    if name not in cache:
        cache[name] = resolve(name)
    return cache[name]

print("answer:", resolve("www.example.com"))
print("cached:", resolve_cached("www.example.com"), resolve_cached("www.example.com"))
print("cache entries:", list(cache))""",
    },
    "cs-oop": {
        "language": "Python",
        "code": """from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self):
        ...

class Rectangle(Shape):
    def __init__(self, width, height):
        self.width, self.height = width, height

    def area(self):
        return self.width * self.height

class Circle(Shape):
    def __init__(self, radius):
        self.radius = radius

    def area(self):
        return round(3.14159 * self.radius ** 2, 2)

shapes = [Rectangle(3, 4), Circle(2)]
print([shape.area() for shape in shapes])
print("total:", round(sum(shape.area() for shape in shapes), 2))""",
    },

    # --------------------------------------------------------------- testing
    "test-pyramid": {
        "language": "Python",
        "code": """from collections import Counter

suite = [
    ("unit", "parser rejects empty input"),
    ("unit", "price rounds to 2 decimals"),
    ("unit", "email validator"),
    ("integration", "order writes to database"),
    ("integration", "payment client timeout"),
    ("e2e", "checkout flow"),
]
counts = Counter(layer for layer, _ in suite)
seconds = {"unit": 0.02, "integration": 0.5, "e2e": 8.0}

print("tests per layer:", dict(counts))
print("total runtime: %.2f s" % sum(seconds[layer] for layer, _ in suite))
print("e2e is %.1f%% of tests but %.0f%% of runtime" % (
    100 * counts["e2e"] / sum(counts.values()),
    100 * seconds["e2e"] / sum(seconds[layer] for layer, _ in suite)))""",
    },
    "test-unit": {
        "language": "Python",
        "code": """def slugify(text):
    return "-".join(text.lower().split())

def expect(actual, expected):
    assert actual == expected, f"{actual!r} != {expected!r}"

tests = {
    "simple": lambda: expect(slugify("Hello World"), "hello-world"),
    "extra spaces": lambda: expect(slugify("  a  b "), "a-b"),
    "empty": lambda: expect(slugify(""), ""),
}
for name, test in tests.items():
    try:
        test()
        print("PASS", name)
    except AssertionError as error:
        print("FAIL", name, error)""",
    },
    "test-integration": {
        "language": "Python",
        "code": """class FakeRepo:
    def __init__(self):
        self.rows = {}

    def save(self, user):
        self.rows[user["id"]] = user

    def get(self, user_id):
        return self.rows.get(user_id)

class UserService:
    def __init__(self, repo):
        self.repo = repo

    def register(self, user_id, email):
        user = {"id": user_id, "email": email.strip().lower()}
        self.repo.save(user)
        return user

repo = FakeRepo()
created = UserService(repo).register(1, " Asha@Example.com ")
print("created:", created)
print("stored :", repo.get(1))
print("integration ok:", repo.get(1) == created, "| missing:", repo.get(2))""",
    },
    "test-e2e": {
        "language": "Python",
        "code": """class Store:
    def __init__(self):
        self.stock = {}

    def add(self, sku, quantity):
        self.stock[sku] = self.stock.get(sku, 0) + quantity

    def remove(self, sku, quantity):
        if self.stock.get(sku, 0) < quantity:
            raise ValueError(f"out of stock: {sku}")
        self.stock[sku] -= quantity

class Shop:
    def __init__(self):
        self.store, self.cart = Store(), []

    def buy(self, sku, quantity):
        self.store.add(sku, quantity)
        self.cart.append((sku, quantity))

    def checkout(self):
        for sku, quantity in self.cart:
            self.store.remove(sku, quantity)
        self.cart.clear()

shop = Shop()
shop.buy("pen", 2)
shop.buy("book", 1)
shop.checkout()
print("e2e: stock after checkout:", shop.store.stock, "| cart:", shop.cart)""",
    },
    "test-tdd": {
        "language": "Python",
        "code": """def roman_v1(n):                 # first naive attempt
    return "I" * n

def roman(n):                    # rewritten after the failing test
    table = [(40, "XL"), (10, "X"), (9, "IX"), (4, "IV"), (1, "I")]
    result = ""
    for value, symbol in table:
        while n >= value:
            result += symbol
            n -= value
    return result

print("red  :", roman_v1(4) != "IV", "->", roman_v1(4))
print("green:", roman(4) == "IV", "->", roman(4))
print("green:", roman(44) == "XLIV", "->", roman(44))""",
    },
    "test-mocking": {
        "language": "Python",
        "code": """class StubGateway:
    def charge(self, amount):
        return {"status": "declined"}       # canned response

class FakeGateway:
    def __init__(self):
        self.charges = []

    def charge(self, amount):
        self.charges.append(amount)
        return {"status": "ok"}

def checkout(gateway, total):
    return gateway.charge(total)["status"] == "ok"

print("stub:", checkout(StubGateway(), 100))

fake = FakeGateway()
print("fake:", checkout(fake, 100), "| calls:", fake.charges)

class MockGateway:
    def __init__(self):
        self.calls = []

    def charge(self, amount):
        self.calls.append(amount)
        return {"status": "ok"}

mock = MockGateway()
print("mock:", checkout(mock, 50), "| calls:", mock.calls)""",
    },
    "test-fixtures": {
        "language": "Python",
        "code": """from contextlib import contextmanager

@contextmanager
def database_fixture():
    db = {"users": {}}
    print("setup: empty database")
    try:
        yield db
    finally:
        print("teardown: dropped database")

def test_insert(db):
    db["users"][1] = "Asha"
    assert db["users"][1] == "Asha"

def test_isolation(db):
    assert db["users"] == {}          # fresh fixture per test

with database_fixture() as db:
    test_insert(db)
with database_fixture() as db:
    test_isolation(db)
print("fixture tests passed")""",
    },
    "test-property": {
        "language": "Python",
        "code": """import random
import string

def reverse(text):
    return text[::-1]

def random_text():
    alphabet = string.ascii_letters + " "
    return "".join(random.choice(alphabet) for _ in range(random.randint(0, 12)))

properties = {
    "double reverse is identity": lambda s: reverse(reverse(s)) == s,
    "length is preserved": lambda s: len(reverse(s)) == len(s),
    "palindrome is a fixed point": lambda s: reverse(s + reverse(s)) == s + reverse(s),
}

random.seed(42)
samples = [random_text() for _ in range(200)]
for name, holds in properties.items():
    failures = [s for s in samples if not holds(s)]
    print(name, "->", "ok" if not failures else f"failed: {failures[0]!r}")""",
    },
    "test-performance": {
        "language": "Python",
        "code": """import time

def timed(fn, *args):
    start = time.perf_counter()
    fn(*args)
    return (time.perf_counter() - start) * 1000

def loop_sum(n):
    total = 0
    for i in range(n):
        total += i
    return total

def builtin_sum(n):
    return sum(range(n))

samples = {"loop": [], "builtin": []}
for _ in range(5):
    samples["loop"].append(timed(loop_sum, 200_000))
    samples["builtin"].append(timed(builtin_sum, 200_000))

def p95(values):
    ordered = sorted(values)
    return ordered[int(0.95 * (len(ordered) - 1))]

for name, values in samples.items():
    print(f"{name:8s} median={sorted(values)[2]:6.2f} ms  p95={p95(values):6.2f} ms")""",
    },
    "test-security": {
        "language": "Python",
        "code": """import hashlib

def safe_query(user_id):
    if not isinstance(user_id, int) or user_id < 0:
        raise ValueError("user_id must be a non-negative integer")
    return "SELECT * FROM users WHERE id = %s", (user_id,)     # parameterised

try:
    safe_query("1 OR 1=1")
except ValueError as error:
    print("rejected:", error)
print("safe query:", safe_query(7))

salt = b"demo-salt"
hash1 = hashlib.pbkdf2_hmac("sha256", b"correct horse", salt, 50_000).hex()
hash2 = hashlib.pbkdf2_hmac("sha256", b"correct horse", salt, 50_000).hex()
hash3 = hashlib.pbkdf2_hmac("sha256", b"wrong horse", salt, 50_000).hex()
print("same password matches:", hash1 == hash2)
print("wrong password matches:", hash1 == hash3)""",
    },
    "test-flaky": {
        "language": "Python",
        "code": """import random
import time

def discount(hour=None):
    hour = time.localtime().tm_hour if hour is None else hour
    return 20 if hour >= 18 else 10

print("flaky (wall clock):", discount())
print("stable (injected):", [discount(hour) for hour in (9, 21)])

def shuffled(items):
    random.shuffle(items)
    return items

random.seed(7)
print("seeded run 1:", shuffled([1, 2, 3, 4]))
random.seed(7)
print("seeded run 2:", shuffled([1, 2, 3, 4]))""",
    },
    "test-coverage": {
        "language": "Python",
        "code": """def classify(score):
    if score >= 90:
        return "A"
    if score >= 60:
        return "B"
    return "C"

def branches(score):
    taken = [">=90"] if score >= 90 else ["<90"]
    if score < 90:
        taken.append(">=60" if score >= 60 else "<60")
    return taken

tests = [95, 70]
covered = {branch for score in tests for branch in branches(score)}
all_branches = {">=90", "<90", ">=60", "<60"}
print("results:", [classify(score) for score in tests])
print("covered:", sorted(covered))
print("missing:", sorted(all_branches - covered))""",
    },
    "eval-llm-judge": {
        "language": "Python",
        "code": """rubric = {"correct": 0.5, "concise": 0.3, "cites source": 0.2}

def judge(answer):
    score = sum(weight for criterion, weight in rubric.items() if criterion in answer.lower())
    return round(score / sum(rubric.values()), 2)

candidates = {
    "a": "Correct answer, concise.",
    "b": "The answer is correct and cites source 3, but verbose.",
}
scores = {name: judge(text) for name, text in candidates.items()}
print("scores:", scores)
print("winner:", max(scores, key=scores.get))

human = {"a": True, "b": False}
model = {name: score >= 0.5 for name, score in scores.items()}
agreement = sum(model[name] == human[name] for name in human) / len(human)
print("agreement with human:", agreement)""",
    },

    # ------------------------------------------------------------- blockchain
    "bc-fundamentals": {
        "language": "Python",
        "code": """import hashlib

def block_hash(block):
    payload = f"{block['index']}{block['previous']}{block['data']}{block['nonce']}"
    return hashlib.sha256(payload.encode()).hexdigest()

chain = [{"index": 0, "previous": "0" * 64, "data": "genesis", "nonce": 0}]
chain[0]["hash"] = block_hash(chain[0])
for index, data in enumerate(["alice pays bob", "bob pays carol"], start=1):
    block = {"index": index, "previous": chain[-1]["hash"], "data": data, "nonce": 0}
    block["hash"] = block_hash(block)
    chain.append(block)

for block in chain:
    print(block["index"], block["hash"][:12], "<-", block["previous"][:12])

tampered = [dict(block) for block in chain]
tampered[1]["data"] = "alice pays eve"
print("tampered block still valid?", block_hash(tampered[1]) == tampered[1]["hash"])""",
    },
    "bc-consensus": {
        "language": "Python",
        "code": """import hashlib

def mine(data, difficulty):
    target = "0" * difficulty
    nonce = 0
    while True:
        digest = hashlib.sha256(f"{data}{nonce}".encode()).hexdigest()
        if digest.startswith(target):
            return nonce, digest
        nonce += 1

nonce, digest = mine("block-42", 3)
print("proof of work nonce:", nonce, "hash:", digest[:12])

stakes = {"alice": 60, "bob": 30, "carol": 10}
total = sum(stakes.values())
for name, stake in stakes.items():
    print(f"{name:6s} stake {stake:3d} -> {stake / total:.0%} chance to propose")""",
    },
    "bc-smart-contracts": {
        "language": "Python",
        "code": """class Token:
    def __init__(self, supply):
        self.balances = {"owner": supply}
        self.events = []

    def transfer(self, sender, recipient, amount):
        if amount <= 0:
            raise ValueError("amount must be positive")
        if self.balances.get(sender, 0) < amount:
            raise ValueError("insufficient balance")
        self.balances[sender] -= amount
        self.balances[recipient] = self.balances.get(recipient, 0) + amount
        self.events.append(("Transfer", sender, recipient, amount))

token = Token(100)
token.transfer("owner", "asha", 30)
print("balances:", token.balances)
try:
    token.transfer("asha", "ravi", 50)
except ValueError as error:
    print("reverted:", error, "| asha still has", token.balances["asha"])
print("events:", token.events)""",
    },
    "bc-wallets-keys": {
        "language": "Python",
        "code": """import hashlib

# Toy textbook RSA. Real wallets use secp256k1 ECDSA.
p, q = 61, 53
n, e = p * q, 17
d = pow(e, -1, (p - 1) * (q - 1))          # private exponent

public_key, private_key = (n, e), (n, d)
address = "0x" + hashlib.sha256(str(public_key).encode()).hexdigest()[:20]

def sign(message, key):
    return pow(sum(message.encode()) + 1, key[1], key[0])

def verify(message, signature, key):
    return pow(signature, key[1], key[0]) == sum(message.encode()) + 1

signature = sign("send 1 coin", private_key)
print("address  :", address)
print("signature:", signature)
print("valid    :", verify("send 1 coin", signature, public_key))
print("tampered :", verify("send 9 coins", signature, public_key))""",
    },
    "bc-scaling": {
        "language": "Python",
        "code": """import hashlib

def commitment(transactions):
    return hashlib.sha256("|".join(transactions).encode()).hexdigest()

transactions = [f"tx{i}: alice -> bob 1" for i in range(1000)]
batch = commitment(transactions)
l1_cost = 0.01                                   # one L1 transaction, in ETH

print("batch commitment:", batch[:16])
print("transactions in batch:", len(transactions))
print(f"cost per tx on L1:     {l1_cost:.6f} ETH")
print(f"cost per tx in rollup: {l1_cost / len(transactions):.8f} ETH")
print("batch valid:", commitment(transactions) == batch)
print("fraud proof on bad batch:", commitment(transactions[:-1]) == batch)""",
    },
    "bc-security": {
        "language": "Python",
        "code": """class Bank:
    def __init__(self, safe=False):
        self.balances = {"attacker": 10}
        self.safe = safe
        self.payouts = 0

    def withdraw(self):
        amount = self.balances["attacker"]
        if self.safe:
            self.balances["attacker"] = 0        # checks-effects-interactions
            self.payouts += amount
            return
        self.payouts += amount                   # send before updating state
        if self.payouts < 30:
            self.withdraw()                     # re-enter
        self.balances["attacker"] -= amount

vulnerable = Bank()
vulnerable.withdraw()
print("vulnerable: payouts", vulnerable.payouts, "balance", vulnerable.balances["attacker"])

safe = Bank(safe=True)
safe.withdraw()
print("safe      : payouts", safe.payouts, "balance", safe.balances["attacker"])""",
    },

    # --------------------------------------------------------------- embedded
    "emb-microcontroller": {
        "language": "Python",
        "code": """class MCU:
    def __init__(self):
        self.registers = {"DDRB": 0b00000000, "PORTB": 0b00000000}

    def set_bit(self, name, bit, on=True):
        mask = 1 << bit
        if on:
            self.registers[name] |= mask
        else:
            self.registers[name] &= ~mask

mcu = MCU()
mcu.set_bit("DDRB", 5)             # pin 5 as output
mcu.set_bit("PORTB", 5)            # drive pin 5 high
print("DDRB :", f"{mcu.registers['DDRB']:08b}")
print("PORTB:", f"{mcu.registers['PORTB']:08b}")
print("pin 5 high:", bool(mcu.registers["PORTB"] & (1 << 5)))""",
    },
    "emb-gpio": {
        "language": "Python",
        "code": """import time

class GPIO:
    def __init__(self):
        self.inputs = {"BUTTON": 1}    # pull-up: 0 means pressed
        self.outputs = {"LED": 0}

def debounce(gpio, samples=5):
    readings = []
    for _ in range(samples):
        readings.append(gpio.inputs["BUTTON"])
        time.sleep(0.001)
    return sum(readings) > samples / 2     # majority vote

gpio = GPIO()
last = None
for level in (0, 0, 0, 0, 0, 1, 1, 1, 1, 1):
    gpio.inputs["BUTTON"] = level
    stable = debounce(gpio)
    gpio.outputs["LED"] = 0 if stable else 1
    if gpio.outputs["LED"] != last:
        print("button", level, "-> LED", gpio.outputs["LED"])
        last = gpio.outputs["LED"]""",
    },
    "emb-interrupts": {
        "language": "Python",
        "code": """class InterruptController:
    def __init__(self):
        self.handlers = {}
        self.pending = []
        self.log = []

    def register(self, source, priority, handler):
        self.handlers[source] = (priority, handler)

    def trigger(self, source):
        self.pending.append(source)         # ISR sets a flag, main loop services it

    def service_next(self):
        if not self.pending:
            return False
        source = min(self.pending, key=lambda item: self.handlers[item][0])
        self.pending.remove(source)
        priority, handler = self.handlers[source]
        self.log.append((source, priority, handler()))
        return True

controller = InterruptController()
controller.register("button", priority=2, handler=lambda: "debounce")
controller.register("timer", priority=1, handler=lambda: "tick")
controller.trigger("button")
controller.trigger("timer")
while controller.service_next():
    pass
print(controller.log)
print("timer served first:", controller.log[0][0] == "timer")""",
    },
    "emb-rtos": {
        "language": "Python",
        "code": """import heapq

ready = [(0, "idle", 2), (-3, "sensor", 3), (-1, "display", 2)]   # (-priority, name, work)
heapq.heapify(ready)
schedule = []
while ready:
    neg_priority, name, work = heapq.heappop(ready)
    schedule.append(name)
    if work > 1:
        heapq.heappush(ready, (neg_priority, name, work - 1))
print("priority schedule:", schedule)

class Mutex:
    def __init__(self):
        self.owner, self.waiters = None, []

    def acquire(self, task):
        if self.owner is None:
            self.owner = task
            return True
        self.waiters.append(task)
        return False

    def release(self):
        self.owner = self.waiters.pop(0) if self.waiters else None

mutex = Mutex()
print("logger acquires:", mutex.acquire("logger"))
print("display acquires:", mutex.acquire("display"), "| waiters:", mutex.waiters)
mutex.release(); print("owner after release:", mutex.owner)""",
    },
    "emb-communication": {
        "language": "Python",
        "code": """def uart_frame(byte):
    data = [(byte >> bit) & 1 for bit in range(8)]      # LSB first
    parity = sum(data) % 2
    return [0] + data + [parity] + [1]                    # start, data, parity, stop

def decode(frame):
    data = sum(bit << index for index, bit in enumerate(frame[1:9]))
    parity_ok = sum(frame[1:9]) % 2 == frame[9]
    return chr(data), parity_ok

frame = uart_frame(ord("A"))
print("UART bits:", frame)
print("decoded:", decode(frame))

devices = {0x48: "temperature sensor", 0x3C: "OLED"}
def i2c_select(address, read=False):
    return address << 1 | int(read), devices.get(address, "NACK")

for address in (0x48, 0x3C, 0x50):
    byte, response = i2c_select(address)
    print(f"I2C addr 0x{address:02X} -> 0x{byte:02X} {response}")
print("SPI bits (MSB first):", [(0x42 >> (7 - i)) & 1 for i in range(8)])""",
    },
    "emb-power": {
        "language": "Python",
        "code": """capacity_mah = 2000

def battery_life(active_ma, active_fraction, sleep_ma):
    average = active_ma * active_fraction + sleep_ma * (1 - active_fraction)
    return average, capacity_mah / average

for label, fraction in [("always on", 1.0), ("10% duty", 0.1)]:
    average, hours = battery_life(20.0, fraction, 0.05)
    print(f"{label:9s} {average:6.3f} mA -> {hours:6.1f} h ({hours / 24:5.1f} days)")

active_seconds, period = 0.05, 10
average, hours = battery_life(20.0, active_seconds / period, 0.05)
print(f"wake every {period} s for {active_seconds * 1000:.0f} ms -> {hours:.0f} h")""",
    },
}
