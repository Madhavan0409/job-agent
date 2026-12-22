"""Deep interview blueprints, batch BP.

Six hand-written topics from the Java, JavaScript, Go and systems tracks:
JVM and bytecode, primitives and autoboxing, JavaScript scope and hoisting,
Go slices and arrays, Go errors, and pointers versus references.
``deep_topics`` imports this module and merges ``DEEP_BLUEPRINTS`` into its
registry, so this file imports nothing from the app and can be verified on
its own.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "java-basics": {
        "depth": "full",
        "intro": (
            "In one sentence: javac turns .java source into JVM bytecode - instructions for a "
            "stack machine - and the JVM interprets that bytecode, profiling it until hot methods "
            "and loops are JIT-compiled to native code; the JDK ships both the compiler and the "
            "runtime. This topic opens the black box: the execution model, the bytecode format, "
            "what 'hot' means, working code, a real class-version debugging case and the follow-ups."
        ),
        "what": (
            "The Java toolchain pipeline. javac parses and type-checks source and emits .class "
            "files containing bytecode for an abstract stack machine with local variable slots. "
            "The java launcher starts a JVM that loads and verifies classes, interprets them and "
            "JIT-compiles hot code. The JDK bundles the JVM plus javac, javadoc and diagnostic "
            "tools such as jcmd and javap."
        ),
        "why": (
            "Bytecode is the contract between languages and the JVM: Java, Kotlin and Scala all "
            "compile to it, and the same .class runs on any OS with a compatible JVM. Knowing the "
            "pipeline explains why platform independence is a binary-level promise, why startup is "
            "interpreted but steady state is fast, why benchmarks need warm-up, and why a javac "
            "error and a runtime error need different debugging."
        ),
        "where": [
            "Running the same jar on Windows and Linux",
            "Diagnosing a version mismatch between compile and run",
            "Reading javap output to see what the compiler emitted",
            "Explaining JIT warm-up when a benchmark looks slow",
            "Separating compile errors from runtime errors in a code runner",
        ],
        "how": [
            "javac parses and type-checks .java, desugars language features, and emits .class bytecode: instructions operate on an operand stack and numbered local slots, not on named registers.",
            "Each method carries a code array plus max stack and max locals; calling a method pushes a frame with its own locals, operand stack and program counter.",
            "The JVM loads classes lazily through class loaders, verifies the bytecode, initialises statics and starts executing main in the interpreter.",
            "The interpreter executes one instruction at a time while profile counters record method invocations and loop back-edges.",
            "When a method or loop crosses a threshold, the JIT compiles it to native code; later calls use the compiled version, and deoptimisation can revert it if assumptions break.",
            "The semantics do not change: bytecode is the specification. Only the cost changes between interpreted and compiled code.",
            "The JDK is the development kit, the JVM is the executor, and the JRE was the runtime subset - modern JDK distributions include the runtime.",
        ],
        "tradeoffs": [
            "Interpretation starts fast and runs slow; JIT runs fast but pays compile time and warm-up. Short-lived CLI tools and long-lived servers therefore have different profiles.",
            "Bytecode is portable across platforms, but native libraries, JDK versions and file paths are not: 'write once, run anywhere' has real caveats.",
            "Stack-machine bytecode is compact and simple to verify, but executes more instructions than a register machine - the JIT recovers that difference.",
            "Ahead-of-time compilation (for example a GraalVM native image) improves startup at the cost of peak throughput and build complexity.",
            "More aggressive JIT optimisation raises peak speed but adds compile time, code cache memory and deoptimisation risk.",
        ],
        "architecture": [
            "source (.java) -> javac (parse, type-check, desugar) -> bytecode (.class) + constant pool",
            "runtime: class loader -> verifier -> interpreter -> profile counters -> JIT -> native code",
            "execution model: frame = locals + operand stack + program counter; a call pushes a frame",
            "tooling: javap -c reads bytecode back; jcmd and jstack inspect a running JVM",
        ],
        "worked_example": (
            "The loop `sum = 0; for (i = 1; i <= 5; i++) sum += i;` compiles to a condition at the "
            "top of the loop and a goto back to it. In the demo VM it costs 69 instructions: 4 to "
            "initialise, 12 per iteration for five iterations (condition plus body), a final "
            "3-instruction condition check that fails, and 2 to load and print the result. The goto "
            "executes five times - that backward branch is the loop's hot edge, exactly what a JIT "
            "profiles and compiles. The result 15 is the same whether it came from the interpreter "
            "or from compiled code; only the cost differs."
        ),
        "skeleton": """PROGRAM = \"\"\"
    iconst 0
    istore 0
loop:
    iload 0
    iconst 1
    iadd
    istore 0
    goto loop
\"\"\"

# TODO: assemble(source) -> [(op, arg)] with two passes: labels first,
# then branch targets.
# TODO: a VM with an operand stack, locals and a program counter.
# TODO: count backward branches - the hot edge a JIT would compile.
""",
        "implementation": """PROGRAM = \"\"\"
    iconst 0
    istore 0
    iconst 1
    istore 1
loop:
    iload 1
    iconst 5
    if_icmpgt done
    iload 0
    iload 1
    iadd
    istore 0
    iload 1
    iconst 1
    iadd
    istore 1
    goto loop
done:
    iload 0
    print
\"\"\"


def assemble(source):
    code = []
    labels = {}
    for line in source.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if line.endswith(":"):
            labels[line[:-1]] = len(code)
            continue
        parts = line.split()
        operand = parts[1] if len(parts) > 1 else None
        if operand is not None and operand.lstrip("-").isdigit():
            operand = int(operand)
        code.append([parts[0], operand])
    for instr in code:
        if instr[0] in {"goto", "if_icmpgt"}:
            instr[1] = labels[instr[1]]
    return [tuple(instr) for instr in code]


class VM:
    def __init__(self, code):
        self.code = code
        self.stack = []
        self.locals = {}
        self.pc = 0
        self.executed = 0
        self.backward_jumps = 0

    def run(self):
        while self.pc < len(self.code):
            op, arg = self.code[self.pc]
            self.executed += 1
            self.pc += 1
            if op == "iconst":
                self.stack.append(arg)
            elif op == "iload":
                self.stack.append(self.locals[arg])
            elif op == "istore":
                self.locals[arg] = self.stack.pop()
            elif op == "iadd":
                right = self.stack.pop()
                left = self.stack.pop()
                self.stack.append(left + right)
            elif op == "if_icmpgt":
                right = self.stack.pop()
                left = self.stack.pop()
                if left > right:
                    self.pc = arg
            elif op == "goto":
                if arg < self.pc:
                    self.backward_jumps += 1
                self.pc = arg
            elif op == "print":
                print("result:", self.stack.pop())


code = assemble(PROGRAM)
print("bytecode:")
for pc, (op, arg) in enumerate(code):
    print(f"{pc:>2}  {op:<10}{'' if arg is None else arg}".rstrip())
vm = VM(code)
vm.run()
print("instructions executed:", vm.executed)
print("backward branches (hot loop):", vm.backward_jumps)
""",
        "line_notes": [
            "The assembler is two-phase: labels are recorded in the first pass and branch operands are fixed up in the second - the same shape as javac emitting branch offsets.",
            "Numeric operands must become ints: when they stayed strings, iadd concatenated and the loop guard never tripped, so the VM hung. The hang was a type bug in the assembler, not in the VM.",
            "The operand stack is where arithmetic happens; locals are numbered slots - exactly the frame layout the JVM specification defines.",
            "`self.pc += 1` before executing is fetch-then-execute: the program counter points at the next instruction while the current one runs.",
            "A backward branch is how a loop is recognised; counting it is the toy version of the profile a JIT uses to decide what to compile.",
            "The final print pops the result: if the stack were not empty afterwards, the max-stack accounting would be wrong.",
        ],
        "expected_output": """bytecode:
 0  iconst    0
 1  istore    0
 2  iconst    1
 3  istore    1
 4  iload     1
 5  iconst    5
 6  if_icmpgt 16
 7  iload     0
 8  iload     1
 9  iadd
10  istore    0
11  iload     1
12  iconst    1
13  iadd
14  istore    1
15  goto      4
16  iload     0
17  print
result: 15
instructions executed: 69
backward branches (hot loop): 5
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a jar that runs on a developer machine dies on a server with "
            "UnsupportedClassVersionError: class file version 65.0. Diagnose in order. "
            "(1) Print `java -version` and `javac -version` on both machines: class file 65 means "
            "Java 21, 61 means 17, so the runtime is older than the compiler. (2) Check which java "
            "the service actually launches - PATH, JAVA_HOME, a bundled JRE or a container image - "
            "not the one in your shell. (3) Check dependencies for multi-release jars compiled for "
            "a newer release. Fix by aligning the runtime or compiling with `javac --release 17` "
            "so the bytecode targets the older JVM, then re-run the same jar. Do not just switch "
            "java on PATH without confirming the service's launch command: the mismatch usually "
            "lives in a wrapper script or an image, and 'works in my terminal' proves nothing."
        ),
        "followups": [
            {
                "q": "If the JVM interprets bytecode, why is Java considered fast?",
                "a": "Because the interpreter is only the start. The JIT compiles hot methods and loops to native code, inlines across calls and optimises using profile data, so steady-state throughput is close to statically compiled languages. The cost is warm-up: a short-lived process may spend most of its life interpreted. That is why benchmarks need warm-up iterations and why server startup and CLI latency are different problems from peak throughput.",
            },
            {
                "q": "What exactly does 'write once, run anywhere' guarantee?",
                "a": "That the same .class file runs on any conforming JVM. It does not guarantee identical behaviour across JDK versions, native libraries, file paths, default charsets or platform-dependent defaults, and it says nothing about source compatibility. The portability is at the bytecode level, which is also why Kotlin and Scala can target the same runtime.",
            },
            {
                "q": "Why is bytecode a stack machine instead of a register machine?",
                "a": "Stack instructions are compact, need no register allocation at compile time, and are simple to verify - the JVM must validate untrusted bytecode. The cost is more instructions executed, which the JIT recovers by mapping the stack to real registers. Android's original Dalvik chose a register machine for different trade-offs (fewer instructions, more work at install time).",
            },
            {
                "q": "How do javac errors differ from JVM runtime errors?",
                "a": "javac catches type errors, missing symbols, bad overrides and unreachable code before anything runs, so a compile failure means no test case can execute. Runtime errors - NullPointerException, ClassCastException, OutOfMemoryError, NoClassDefFoundError - depend on data and environment and appear only when the code runs. A runner must separate the two because retrying a compile error is pointless while a runtime error needs the failing case and stack trace.",
            },
            {
                "q": "What is JIT warm-up and why does it matter in a benchmark?",
                "a": "The first executions are interpreted and profiled; compiled versions arrive later, and deoptimisation can revert code mid-flight. A benchmark that measures the first seconds measures the interpreter, not the steady state. Standard practice is warm-up iterations, then measurement of steady-state throughput or latency percentiles - and reporting both if startup matters for your workload.",
            },
        ],
        "spoken_answer": (
            "Java runs in two stages. javac type-checks source and emits bytecode for a stack "
            "machine with local slots, and the JVM loads, verifies and executes it. The interpreter "
            "runs first and profiles methods and loop back-edges; when code is hot the JIT compiles "
            "it to native, so steady-state speed is close to compiled languages while startup "
            "remains interpreted. That is the whole explanation for warm-up. Portability is at the "
            "bytecode level: the same class runs on any conforming JVM, though JDK version, native "
            "libraries and platform defaults still differ - which is why a jar can fail with a "
            "class-version error on a server. When debugging I separate compile errors from "
            "runtime errors first, then look at bytecode or profiles only if the behaviour is "
            "surprising."
        ),
        "project_drill": [
            {
                "q": "app/coach/coding.py's _run_java compiles with javac and then runs java for every case. Why two steps instead of one?",
                "a": "Because source must become bytecode before the JVM can execute it, and separating the steps gives better errors: a compile failure returns once with javac's diagnostics ('Fix the compile errors first.') and no case is run, while a successful compile lets every stdin/stdout case run against the same class file with its own timeout.",
            },
            {
                "q": "The same runner launches java with -Xmx256m and -XX:ActiveProcessorCount=1. Why tune the JVM instead of the submission?",
                "a": "Heap size and processor count are runtime properties, not source properties. The flags bound memory and make scheduling deterministic for a small grading workload; a submission cannot 'fix' an out-of-memory bug by being cleverer source. It is also the same reason a production service tunes -Xmx from a measured live set instead of guessing.",
            },
            {
                "q": "scan_java blocks java.io, java.nio and java.net imports before compiling. What does that buy, and what does it not?",
                "a": "It buys a cheap, best-effort restriction: most submissions that would touch the network or files fail fast with a clear message. It is not a sandbox - the docstring in app/coach/coding.py says exactly that - because bytecode executes with the process's authority and reflection or native code can bypass an import scan. Real isolation needs OS-level limits, which is why the runner also sets timeouts and flags.",
            },
            {
                "q": "app/coach/content/coding.py ships java-binary-search and java-reverse-words with `public class Solution`. Why must the class name and the file name agree?",
                "a": "javac requires a public class to live in a file named after it, so the runner writes `{class_name}.java` using the exercise entrypoint (default Solution). If they disagreed, the run would fail before the JVM started - a compile error, not a runtime error - which is why the runner derives one from the other instead of trusting the submission.",
            },
            {
                "q": "Why does the same jar sometimes behave differently on another machine if bytecode is portable?",
                "a": "Because the JVM is compatible, but the environment is not: a different JDK version (class file version errors), missing native libraries, different default charset or file paths, or different dependency versions. Portability is a guarantee about bytecode semantics, not about everything the program touches.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the bound from 5 to 3 and predict the instruction "
            "count before running: the loop count drops by two but the prologue and epilogue stay. "
            "Then add a nested loop and watch the backward-branch count - explain which loop a JIT "
            "would consider hotter and why invocation count alone is not enough."
        ),
        "common_errors": [
            "Saying Java is 'interpreted' and stopping there, as if there were no compilation.",
            "Confusing the JDK, the JVM and the JRE.",
            "Expecting identical behaviour from the same bytecode on different JDK versions.",
            "Blaming the JVM for what is a javac error.",
            "Raising -Xmx when the real problem is a dependency or version mismatch.",
        ],
        "modifications": [
            "Make the VM count executions per opcode and print the top three - that is the profile a JIT would use.",
            "Add an `ifeq` opcode and an if/else program, then verify the jump targets by hand.",
            "Make the assembler reject an unknown label with a clear error instead of a KeyError.",
        ],
        "challenge": (
            "Add a tiny 'JIT': after a backward branch executes three times, compile the loop body "
            "into a Python function that takes the loop variable and sum, run it to completion, and "
            "prove the final state matches the interpreter exactly. Report both the instruction "
            "count saved and the compile cost paid."
        ),
        "interview": [
            {"q": "What happens from javac to main running?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why can the same jar fail on another machine?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How does the JIT decide what to compile?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "java-types": {
        "depth": "full",
        "intro": (
            "In one sentence: Java has eight primitive types that are raw values and wrapper classes "
            "that are objects, and autoboxing silently converts between them - with identity, null "
            "and allocation traps. This topic covers the value/object split, the Integer cache, "
            "unboxing null, working code that reproduces each trap, and the follow-ups."
        ),
        "what": (
            "Java's type system splits primitives (int, long, double, boolean and the rest) from "
            "reference types. Each primitive has a final wrapper class (Integer, Long, Double, "
            "Boolean...) holding one field, needed wherever an object is required: generics, "
            "collections and nullable APIs. Autoboxing is compiler-inserted Integer.valueOf(...) "
            "and intValue() calls at the boundary."
        ),
        "why": (
            "The conversions look free but are not. valueOf may allocate, == on wrappers compares "
            "references, and unboxing a null throws NullPointerException at the point of use, often "
            "far from where the null was assigned. Generics require wrappers, so List<Integer> is a "
            "list of references to objects, not a packed int array. Understanding the boundary "
            "prevents subtle bugs and explains memory and CPU costs in hot paths."
        ),
        "where": [
            "Map<Integer, String> keys",
            "A null count unboxed into an int field",
            "Streams of primitives versus Stream<Integer>",
            "JSON parsing where a missing number arrives as null",
            "Caching small values in hot code",
        ],
        "how": [
            "Eight primitives - byte, short, int, long, float, double, char, boolean - are values with no identity and no null; they live in locals or inline in objects.",
            "Each has a wrapper class: an object with a field, an identity and possibly null.",
            "Autoboxing: where an Integer is expected and an int is given, javac inserts Integer.valueOf(x).",
            "Unboxing: where an int is expected and an Integer is given, javac inserts x.intValue(), which throws NullPointerException on null.",
            "Integer.valueOf caches -128..127; the JVM may extend the upper bound with -XX:AutoBoxCacheMax, and Boolean.valueOf always returns the two constants.",
            "== on two wrappers compares references; equals compares values. If one operand is a primitive, == unboxes and compares values - so the same expression can mean different things.",
            "Generics require reference types: List<Integer>, never List<int>.",
            "Cost: every boxed value carries an object header plus the field; int[] is packed while ArrayList<Integer> is an array of references.",
        ],
        "tradeoffs": [
            "Convenience versus predictability: boxing lets primitives flow through object APIs but hides allocation and identity.",
            "Caching makes small values identical, which is a legal implementation detail that programs accidentally depend on.",
            "Wrappers can express 'absent' (null) where primitives cannot - but unboxing absent is a runtime crash instead of a compile error.",
            "Memory: boxed values cost several times a primitive, and an array of wrappers costs an extra reference per element.",
            "API design: OptionalInt and IntStream exist to avoid boxing; Optional<Integer> is for reference types and adds a layer.",
        ],
        "architecture": [
            "primitive int -> value on the stack or in a local",
            "wrapper Integer -> reference -> object header + int field",
            "autobox: int -> Integer.valueOf -> cache hit or new object",
            "unbox: Integer -> intValue -> NullPointerException if null",
            "generics: type-erased references, so every element is boxed",
        ],
        "worked_example": (
            "Integer.valueOf(100) twice returns the same cached object, so identity is true; "
            "Integer.valueOf(1000) twice returns two objects, so identity is false even though "
            "equals is true. A HashMap lookup with a fresh Integer(1000) still succeeds because "
            "HashMap uses hashCode and equals, not ==. Unboxing null fails immediately - which is "
            "why an Integer field left null and read as int is a classic NPE. The count of cached "
            "identities in range(-200, 200) is exactly 256: the 256 values from -128 to 127."
        ),
        "skeleton": """class Integer:
    _cache = {}

    # TODO: valueOf with the -128..127 cache
    # TODO: equals by value, identity by object


def unbox(box):
    # TODO: raise like intValue() on null
    ...


# TODO: show identity inside and outside the cache
# TODO: show a map lookup that succeeds where == fails
""",
        "implementation": """class NullPointerException(Exception):
    pass


class Integer:
    _cache = {}

    def __init__(self, value):
        self.value = value

    @classmethod
    def valueOf(cls, value):
        if -128 <= value <= 127:
            if value not in cls._cache:
                cls._cache[value] = cls(value)
            return cls._cache[value]
        return cls(value)

    def intValue(self):
        return self.value

    def __eq__(self, other):
        return isinstance(other, Integer) and self.value == other.value

    def __hash__(self):
        return hash(self.value)

    def __repr__(self):
        return f"Integer({self.value})"


def unbox(box):
    if box is None:
        raise NullPointerException("cannot unbox null to int")
    return box.intValue()


a = Integer.valueOf(100)
b = Integer.valueOf(100)
print("Integer.valueOf(100) is Integer.valueOf(100):", a is b)
c = Integer.valueOf(1000)
d = Integer.valueOf(1000)
print("Integer.valueOf(1000) is Integer.valueOf(1000):", c is d)
print("1000 equals 1000:", c == d)
print(
    "cached identities in range(-200, 200):",
    sum(Integer.valueOf(i) is Integer.valueOf(i) for i in range(-200, 200)),
)
print("unbox(Integer.valueOf(7)):", unbox(Integer.valueOf(7)))
try:
    unbox(None)
except NullPointerException as exc:
    print("unbox(null):", exc)
lookup = {Integer.valueOf(1000): "found"}
print("map lookup with a different wrapper:", lookup[Integer.valueOf(1000)])
""",
        "line_notes": [
            "`valueOf` is the method autoboxing calls: a cache hit returns an existing object, a miss allocates.",
            "The cache is keyed by value and bounded by the small range; `is` is the only way to observe it.",
            "`__eq__` mirrors Integer.equals, while `is` mirrors == on two references - the two operators answer different questions.",
            "`__hash__` must agree with `__eq__`; that is why a map lookup with a different wrapper finds the entry.",
            "`unbox(None)` is the NPE case: the failure happens at the conversion, not where the null was assigned.",
            "Counting `is` over range(-200, 200) gives 256 - the cached interval - which is the measured size of the trap.",
        ],
        "expected_output": """Integer.valueOf(100) is Integer.valueOf(100): True
Integer.valueOf(1000) is Integer.valueOf(1000): False
1000 equals 1000: True
cached identities in range(-200, 200): 256
unbox(Integer.valueOf(7)): 7
unbox(null): cannot unbox null to int
map lookup with a different wrapper: found
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: code keyed by Integer ids works in unit tests (ids 1..100) and misbehaves in "
            "production (ids above 127), or `if (a == b)` is true in tests and false in prod. "
            "Diagnose by printing the values, System.identityHashCode(a) and a.equals(b) - and "
            "a.intValue() == b.intValue() if null is impossible. The cause is == comparing "
            "references while the Integer cache makes small values accidentally identical. Fix "
            "with Objects.equals(a, b), or unbox both to int when null cannot happen. Add a test "
            "with values above the cache range. A second classic: `Integer count = null; count++` "
            "throws NPE - decide whether null means zero or unknown before 'fixing' it with 0."
        ),
        "followups": [
            {
                "q": "Why is 127 == 127 true for Integers but 128 == 128 false?",
                "a": "Because Integer.valueOf caches -128..127, so the two boxing conversions return the same object inside the range and two objects outside it. Two caveats: the cache upper bound is implementation-dependent (the JVM can extend it), and if either operand is a primitive int, == unboxes and compares values, so the same-looking expression changes meaning with the declared types. Never use == on wrappers.",
            },
            {
                "q": "Is the Integer cache guaranteed by the specification?",
                "a": "The -128..127 behaviour is part of the boxing contract for those values (and Integer.valueOf documents it), but implementations may cache more, and none of that makes == the right tool. The guarantee is a floor for identity, not an invitation to depend on it. equals is the specified comparison; identity is an optimisation detail.",
            },
            {
                "q": "What happens when you put an int into a List<Integer>?",
                "a": "It is boxed with Integer.valueOf at the call site, and the list stores a reference to the wrapper. Retrieval returns the wrapper, and assigning it to an int unboxes it. Consequences: memory overhead per element (header plus reference), possible null elements, and identity comparisons that surprise you. A primitive array or IntStream avoids all three.",
            },
            {
                "q": "Why does unboxing null throw NullPointerException?",
                "a": "Because unboxing compiles to calling intValue() on the reference, and invoking a method on null fails. The failure happens at the conversion site, which may be far from where the null was stored; modern JVMs add a helpful message naming the expression. Fix the meaning of the null - default it, validate it, or use OptionalInt - rather than catching NPE.",
            },
            {
                "q": "Where would you deliberately use a primitive instead of a wrapper?",
                "a": "In hot loops, numeric arrays and arithmetic where identity and null are meaningless. Use the wrapper only where an object is required: generics, collections, nullable API fields, and reflection. If you need 'maybe absent' for a primitive, OptionalInt exists so you do not pay for boxing just to model absence.",
            },
        ],
        "spoken_answer": (
            "Java has primitives, which are raw values with no identity or null, and wrapper "
            "classes, which are objects. Autoboxing is javac inserting Integer.valueOf and "
            "intValue at the boundary. The three traps follow from that: valueOf caches small "
            "values so == on wrappers is true for 100 and false for 1000; unboxing null throws "
            "NPE at the conversion; and generics force boxing, so List<Integer> is an array of "
            "references, not a packed int array. equals compares values, == compares references, "
            "and a mixed primitive/wrapper == unboxes. I use primitives in hot numeric code, "
            "wrappers only where null or generics require an object, and I never compare wrappers "
            "with ==."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/coding.py's java-binary-search takes an int[] and compares ints. What changes if you rewrite it with ArrayList<Integer>?",
                "a": "Every element gets boxed: the list holds references to Integer objects instead of packed 4-byte ints, so memory and cache locality get worse. Comparisons must use equals or unbox, because `list.get(i) == target` compares references (cache-dependent) while `list.get(i) < target` unboxes. The int[] version is the right choice for numeric hot code; the list version is the right choice only if you need null or generics.",
            },
            {
                "q": "In the same exercise Scanner.nextInt() returns int, not Integer. Why does that matter?",
                "a": "It is a primitive all the way through: no allocation, no null, no boxing at the read boundary. If you instead read a line and parsed it into an Integer, malformed input could be null and the next unboxing would throw NPE. Keeping the primitive forces the validation to happen where the input is parsed, not at some later arithmetic operation.",
            },
            {
                "q": "app/coach/coding.py's _run_java compiles with javac before running. Where does autoboxing happen - in the JVM or before it?",
                "a": "In javac: boxing and unboxing are compile-time rewrites into Integer.valueOf and intValue calls in the bytecode. The JVM never sees an implicit conversion; it just invokes methods. That is why the runner's import scan and the compiled class are the only things the JVM sees, and why a source-level 'but they are the same value' argument does not survive compilation.",
            },
            {
                "q": "app/coach/content/extended.py's java-types entry says generics cannot use primitives. Why does List<int> fail while int[] works?",
                "a": "Generics are implemented by erasure: the type parameter becomes Object (or a bound), and every element must be a reference. int[] is a real object with a primitive element type, but List<int> would need references. That is why the standard library has IntStream and OptionalInt - to recover primitive performance where boxing would dominate.",
            },
            {
                "q": "app/coach/evaluation.py stores its checklists as Python lists. In Java terms, is that closer to int[] or ArrayList<Integer>?",
                "a": "ArrayList<Integer>: a Python list is an array of references to boxed objects, and every str or int element is a heap object. Java's int[] is packed primitives with no per-element object. That distinction explains why numeric code in Java picks primitive arrays, while Python pays the boxing cost everywhere and optimises inside the interpreter instead.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Predict the two identity lines before running. Then raise the "
            "cache bound from 127 to 1000 and re-run: which lines flip, and what does that prove "
            "about relying on ==? Finally, remove __hash__ and explain why the map lookup fails."
        ),
        "common_errors": [
            "Using == to compare two wrappers.",
            "Assuming the cache range is fixed or guaranteed everywhere.",
            "Unboxing a null that meant 'absent'.",
            "Autoboxing inside a hot loop and then wondering about the allocation rate.",
            "Writing List<int> and being surprised it does not compile.",
        ],
        "modifications": [
            "Extend the cache to -1000..1000 and show which identity checks flip.",
            "Add a Long wrapper with its own cache and compare the ranges.",
            "Count allocations in a loop that boxes every value versus one that uses a primitive list."
        ],
        "challenge": (
            "Design a small numeric API that avoids boxing for primitives - an int-specialised "
            "stream or an OptionalInt analogue - and prove with a counter where it saves "
            "allocations compared with the generic version."
        ),
        "interview": [
            {"q": "Why can == be true for 127 but false for 128?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is autoboxing and when does it hurt?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does unboxing null throw NPE?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "js-scope": {
        "depth": "full",
        "intro": (
            "In one sentence: `var` is function-scoped and starts as undefined, while `let` and "
            "`const` are block-scoped and stay in a temporal dead zone until their declaration "
            "executes - and every closure captures the binding, not a copy of the value. This "
            "topic builds a tiny scope engine to make hoisting, TDZ, const mutation and the "
            "loop-closure classic visible, then connects them to real code."
        ),
        "what": (
            "Scope is the set of names visible at a point in a program. JavaScript has function "
            "scope for `var` and block scope for `let`/`const`; all declarations are hoisted, but "
            "only `var` is initialised to undefined at entry. `let`/`const` bindings exist yet are "
            "uninitialised until their line runs - the temporal dead zone. `const` prevents "
            "rebinding, not mutation of the referenced object."
        ),
        "why": (
            "Most 'weird' JavaScript bugs are scope bugs: callbacks in a loop that all see the "
            "last index, a `let` read before its line, a `const` object that changes anyway, an "
            "accidental global from an assignment without declaration. Knowing the mechanism "
            "turns them into predictable behaviour and makes var/let/const a deliberate choice "
            "instead of a style habit."
        ),
        "where": [
            "Loop handlers that all act on the last item",
            "A config object that is const but still mutated",
            "A module-level let accessed before initialisation",
            "Accidental globals from an undeclared assignment",
            "Block-scoped temporaries inside a switch or if",
        ],
        "how": [
            "Before any code in a scope runs, its declarations are hoisted: the names exist, but their state depends on the kind.",
            "`var` is scoped to the nearest function (or global), created at function entry and initialised to undefined; the assignment happens later.",
            "`let`/`const` are scoped to the nearest block, created at block entry but uninitialised; reading or writing before the declaration throws ReferenceError (the TDZ).",
            "`const` adds a rebinding restriction; the object it points at can still be mutated unless frozen.",
            "A `for (let i ...)` loop creates a fresh binding per iteration, so closures capture different bindings; `var` has one binding for the whole function.",
            "A closure captures the environment (the binding), not a snapshot of the value - which is why a counter works and why a stale closure reads an old value.",
            "Calling a function creates a new scope; an IIFE is just a function called immediately to get a private one.",
        ],
        "tradeoffs": [
            "`var` is simple and universally supported but leaks out of blocks and invites loop bugs; `let`/`const` are safer and the TDZ errors are helpful rather than hostile.",
            "`const` documents intent and prevents rebinding, but gives false comfort if you expect deep immutability - Object.freeze is the explicit (shallow) tool.",
            "Per-iteration bindings cost a little allocation but make closures correct by default.",
            "Closures give encapsulation at the cost of retaining captured values for as long as the function lives.",
            "Global scope is convenient in scripts and dangerous in applications; modules and IIFEs bound it.",
        ],
        "architecture": [
            "engine: environment records chained to a parent (function env or block env)",
            "binding: name -> {value, initialised} so the TDZ is representable",
            "closure: function + the environment it was created in",
            "loop with let: a new binding per iteration; with var: one binding for the function",
        ],
        "worked_example": (
            "In the demo environment a `var` declared but not yet assigned reads as undefined, "
            "while a `let` read throws 'Cannot access before initialization'. In the loop, `var` "
            "gives one binding whose final value is 3, so all three closures return 3; `let` gives "
            "each iteration its own binding, so the closures return 0, 1, 2. A `const` object "
            "cannot be rebound - assignment throws - but its property still changes from dark to "
            "light. That is the whole distinction in one run."
        ),
        "skeleton": """class Environment:
    # TODO: parent chain, declare(kind), get/set with a TDZ check
    ...


# TODO: var before its line -> undefined
# TODO: let before its line -> ReferenceError
# TODO: const rebinding vs object mutation
# TODO: loop closures with var vs let
""",
        "implementation": """class ReferenceError(Exception):
    pass


class Undefined:
    def __repr__(self):
        return "undefined"


UNDEFINED = Undefined()


class Binding:
    def __init__(self, kind, value=UNDEFINED, initialized=True):
        self.kind = kind
        self.value = value
        self.initialized = initialized


class Environment:
    def __init__(self, parent=None):
        self.parent = parent
        self.bindings = {}

    def function_scope(self):
        env = self
        while env.parent is not None:
            env = env.parent
        return env

    def _declare(self, name, binding):
        if name in self.bindings:
            raise SyntaxError(f"Identifier '{name}' has already been declared")
        self.bindings[name] = binding
        return binding

    def declare(self, name, kind):
        if kind == "var":
            return self.function_scope()._declare(name, Binding("var", UNDEFINED, True))
        return self._declare(name, Binding(kind, UNDEFINED, False))

    def resolve(self, name):
        env = self
        while env is not None:
            if name in env.bindings:
                return env.bindings[name]
            env = env.parent
        raise ReferenceError(f"{name} is not defined")

    def initialize(self, name, value):
        binding = self.resolve(name)
        if binding.kind == "const" and binding.initialized:
            raise TypeError("Assignment to constant variable.")
        binding.value = value
        binding.initialized = True

    def get(self, name):
        binding = self.resolve(name)
        if not binding.initialized:
            raise ReferenceError(f"Cannot access '{name}' before initialization")
        return binding.value

    def set(self, name, value):
        binding = self.resolve(name)
        if binding.kind == "const":
            raise TypeError("Assignment to constant variable.")
        binding.value = value
        return value


env = Environment()
env.declare("x", "var")
print("var before its line:", env.get("x"))
env.initialize("x", 1)
print("var after:", env.get("x"))

env.declare("y", "let")
try:
    env.get("y")
except ReferenceError as exc:
    print("let before its line:", exc)
env.initialize("y", 2)
print("let after:", env.get("y"))

env.declare("CONFIG", "const")
env.initialize("CONFIG", {"mode": "dark"})
try:
    env.set("CONFIG", {})
except TypeError as exc:
    print("const rebinding:", exc)
env.get("CONFIG")["mode"] = "light"
print("const object mutated:", env.get("CONFIG"))

block = Environment(env)
block.declare("inner", "let")
block.initialize("inner", "visible here")
print("block let:", block.get("inner"))
try:
    env.get("inner")
except ReferenceError as exc:
    print("outside the block:", exc)


def loop_closures(kind):
    outer = Environment()
    outer.declare("fns", "let")
    outer.initialize("fns", [])
    fns = outer.get("fns")
    if kind == "var":
        outer.declare("i", "var")
        for index in range(3):
            outer.set("i", index)
            fns.append(lambda env=outer: env.get("i"))
        outer.set("i", 3)
    else:
        for index in range(3):
            block = Environment(outer)
            block.declare("i", "let")
            block.initialize("i", index)
            fns.append(lambda env=block: env.get("i"))
    return [fn() for fn in fns]


print("var loop closures:", loop_closures("var"))
print("let loop closures:", loop_closures("let"))
""",
        "line_notes": [
            "`declare` models hoisting: the name exists before the declaration line executes; only the initialisation state differs.",
            "A var binding is created in the function scope with the value UNDEFINED, which is why reading it early is legal.",
            "A let/const binding is created uninitialised - `get` raises until `initialize` runs. That window is the TDZ.",
            "`resolve` walks the parent chain, which is exactly how an inner block sees outer names.",
            "`const` is enforced in `set`, but `get(...)[\"mode\"] = ...` bypasses it: the binding is constant, the object is not.",
            "The loop closures capture the Environment object, not the number: `var` shares one env, `let` makes a new one per iteration.",
            "Setting i to 3 after the var loop models the final i++ that fails the condition - that is why all closures print 3, not 2.",
        ],
        "expected_output": """var before its line: undefined
var after: 1
let before its line: Cannot access 'y' before initialization
let after: 2
const rebinding: Assignment to constant variable.
const object mutated: {'mode': 'light'}
block let: visible here
outside the block: inner is not defined
var loop closures: [3, 3, 3]
let loop closures: [0, 1, 2]
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: three buttons created in a loop all act on the last item. Diagnose by "
            "logging the captured index inside each handler: all three print the same final "
            "value. If the loop uses `var`, every handler closed over the one function-scoped "
            "binding. Fix by using `let`, or by capturing the value explicitly with an IIFE or a "
            "data attribute. Do not 'fix' it with a delay or a copy of the array - those hide the "
            "binding semantics. A second symptom: a module-level `let` used by a function called "
            "earlier throws ReferenceError even though the declaration is further down the file - "
            "that is the TDZ, not a missing import, so move the call after the initialisation or "
            "move the declaration up."
        ),
        "followups": [
            {
                "q": "Is var still hoisted when the declaration is inside an if block?",
                "a": "Yes. `var` is hoisted to the top of the enclosing function regardless of the block it appears in; the assignment stays conditional. Reading the name before the branch executes gives undefined, not ReferenceError. That is precisely the leak `let` fixes: with `let` the name is scoped to the block and inaccessible outside it.",
            },
            {
                "q": "Why does const not make an object immutable?",
                "a": "Because `const` binds a name to a value; it prevents reassigning the name, not mutating the object the name points to. `CONFIG.mode = 'light'` is legal. For immutability you need Object.freeze (shallow), a deep-freeze helper, or an immutable data structure - and even frozen objects can hold mutable nested objects.",
            },
            {
                "q": "What is the temporal dead zone, exactly?",
                "a": "The period between entering a scope and executing a `let`/`const` declaration during which the binding exists but is uninitialised. Any read or write - including typeof - throws ReferenceError. It exists so that using a binding before its declaration is an error instead of silently seeing undefined, which is what var does.",
            },
            {
                "q": "How does a closure capture a loop variable declared with let?",
                "a": "The loop creates a fresh binding for each iteration, copying the previous iteration's value into it. Each closure keeps the environment of its own iteration, so the three handlers see 0, 1 and 2. With `var` there is one binding for the function, so all closures see its final value. Closures capture bindings, not values - the per-iteration binding is what makes the difference.",
            },
            {
                "q": "What happens if you assign to an undeclared variable in strict mode?",
                "a": "ReferenceError. Without strict mode the assignment creates a property on the global object, which is the accidental-global bug. app/coach/static/coach.js is wrapped in an IIFE with 'use strict' exactly to make that failure loud instead of silent.",
            },
        ],
        "spoken_answer": (
            "JavaScript hoists declarations before running a scope. var is function-scoped and "
            "starts as undefined; let and const are block-scoped and stay uninitialised in the "
            "temporal dead zone until their line executes, so early access throws. const stops "
            "rebinding, not mutation. Closures capture the binding, not a copy: with var in a "
            "loop all callbacks share one binding and see the final value; with let each "
            "iteration gets its own. I choose let/const by default, use var only in old code, "
            "and when a loop handler misbehaves I look for the shared binding before anything "
            "else."
        ),
        "project_drill": [
            {
                "q": "app/coach/static/coach.js wraps everything in `(function () { ... })();`. Why does that matter for var?",
                "a": "Because `var` is function-scoped: inside the IIFE the countdown, editor and counter variables are private to that function instead of becoming properties of the global object. The IIFE is the scope boundary. Without it, every `var` at the top level would leak globally and collide with other scripts - the exact hoisting behaviour the lesson demonstrates.",
            },
            {
                "q": "In the countdown code, `remaining` is declared with var inside a forEach callback and read by `tick`. Why is each countdown independent?",
                "a": "Each forEach invocation creates a new function scope, so each callback call gets its own `remaining` binding, and `tick` closes over that binding. If `remaining` were declared once outside the loop, all countdowns would share it and decrement each other. This is the same per-invocation binding that `let` gives in a for loop - here the callback boundary provides it.",
            },
            {
                "q": "`tick` does `remaining -= 1` and schedules itself with setTimeout. What does that prove about closures?",
                "a": "That the closure captures the binding, not a snapshot of the value: the handler sees the updated remaining on every call, which is why the countdown decreases. It also shows the retention cost - the closure keeps the binding alive for as long as the timer chain runs. A stale closure, by contrast, would keep reading the value from its creation time.",
            },
            {
                "q": "`var dirty = false` at line 40 is shared by the input listener and the submit listener. Is that sharing deliberate?",
                "a": "Yes: `dirty` is function-scoped to the IIFE, so the input handler can set it and the beforeunload handler can read it. That is exactly the shared-state behaviour var provides. A `let` inside the input listener would be invisible to the other handler; the scope, not the keyword fashion, is what makes the feature work.",
            },
            {
                "q": "app/api/static/app.js uses `const` inside its handler while coach.js uses `var`. What is the practical difference?",
                "a": "`const` prevents rebinding and documents that the value is set once; `var` allows reassignment and leaks to the function scope. In the app.js handler, `const target`, `const value` and `const original` are each assigned once, so const catches accidental reassignment at runtime. In coach.js, `remaining` is deliberately reassigned, so var (or let) is the honest choice.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then move `env.declare(\"y\", \"let\")` below the try block "
            "and explain the new error. Then change the const cache to a frozen dict and see "
            "which line fails. Finally, make the var loop use a fresh Environment per iteration "
            "and confirm it behaves like let - then explain what you changed in binding terms."
        ),
        "common_errors": [
            "Assuming const makes an object immutable.",
            "Using a var-declared loop variable inside callbacks.",
            "Reading a let before its declaration and blaming the import system.",
            "Creating accidental globals by assignment without declaration.",
            "Thinking a closure copies the value at creation time.",
        ],
        "modifications": [
            "Add a `switch` block with two `let` declarations of the same name in different cases and show why braces fix the SyntaxError.",
            "Freeze the config object and re-run: which line now fails, and is it the binding or the object?",
            "Replace the per-iteration Environment with a single env that is re-initialised, and show the closures all see the last value."
        ],
        "challenge": (
            "Implement a tiny JS-like interpreter for the statements var/let/const, assignment "
            "and a for loop, then run the same program under var and let and diff the closure "
            "results. Report which environment record each binding lives in."
        ),
        "interview": [
            {"q": "Why do closures in a var loop all see the last value?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the temporal dead zone?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Does const make an object immutable?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "go-slices": {
        "depth": "full",
        "intro": (
            "In one sentence: a Go slice is a three-word descriptor - pointer, length, capacity - "
            "over a shared backing array, so copying the slice copies the descriptor while append "
            "may write through the same array or allocate a new one; arrays, by contrast, are "
            "fixed-size values that copy entirely. This topic models the header in Python to make "
            "aliasing, growth and the in-place filter bug visible."
        ),
        "what": (
            "An array is a fixed-size value. A slice is a view: a pointer to an element of an "
            "array plus a length and a capacity. Indexing addresses within length; slicing "
            "`s[low:high]` makes a new header over the same array with length high-low and "
            "capacity cap-low; append writes in place when length < capacity, otherwise it "
            "allocates a new, usually larger, array and copies."
        ),
        "why": (
            "This explains why two slices unexpectedly change each other, why append sometimes "
            "mutates the source and sometimes does not, why passing a slice lets a function "
            "mutate elements but not the caller's length, and why preallocating capacity or "
            "copying deliberately matters. It is the most common source of 'impossible' data "
            "corruption in Go review."
        ),
        "where": [
            "Filtering a slice in place",
            "Appending to a sub-slice and corrupting its parent",
            "Passing a slice to a function that is expected to be independent",
            "Preallocating a result slice",
            "Memory retention from a small sub-slice of a huge array",
        ],
        "how": [
            "A slice header holds a pointer, a length and a capacity; assignment copies the header, not the elements.",
            "`s[low:high]` requires 0 <= low <= high <= cap(s), so a slice can be resliced beyond its length up to capacity; the result shares the array.",
            "append writes at index len when len < cap and returns a header with length+1 - the same array.",
            "When len == cap, append allocates a new array (growth is typically geometric), copies the old elements and appends.",
            "Two slices share elements as long as their ranges overlap in the same array: a write through one is visible through the other.",
            "The in-place filter `out := s[:0]` reuses the array, so appending overwrites elements of s as it goes.",
            "Passing a slice to a function copies the header: the function can mutate elements but its appends do not change the caller's length.",
        ],
        "tradeoffs": [
            "Views avoid copying and are cheap, but aliasing makes bugs subtle; copies are safe but cost memory and time.",
            "Preallocating capacity avoids repeated reallocation and copying; over-allocating wastes memory.",
            "`s[:0]` filtering is allocation-free but destroys the source; a new slice preserves it.",
            "A small sub-slice of a huge array keeps the whole backing array alive - a memory-retention shape, not a leak in the GC sense.",
            "append's growth policy is unspecified: do not rely on exact capacity numbers across versions.",
        ],
        "architecture": [
            "slice header = {pointer, length, capacity}",
            "backing array = contiguous elements, shared by every slice that points into it",
            "append: write in place if len < cap, else grow + copy",
            "slicing: new header over the same array, cap reduced by the low offset",
            "array: value type, copied entirely on assignment",
        ],
        "worked_example": (
            "Start with a length-2 capacity-4 slice over a four-element array. `b := a.append(9)` "
            "writes 9 at index 2 without reallocating, so `a[:3]` - legal because 3 <= cap - sees "
            "[1 2 9]. Filling to capacity then appending forces a reallocation: d gets a new array "
            "and c keeps [1 2 9 10]. Finally `out := nums[:0]` followed by appending the evens "
            "overwrites nums in place, leaving [2 4 3 4]: the source is corrupted because the "
            "filter shared its array."
        ),
        "skeleton": """class Slice:
    # TODO: header fields array, start, length, capacity
    # TODO: __getitem__ with slice support (high may reach capacity)
    # TODO: append: write in place if length < capacity, else grow and copy
    ...


# TODO: show a and b sharing an array
# TODO: show the in-place filter overwriting its source
""",
        "implementation": """class Slice:
    def __init__(self, array, start=0, length=None, capacity=None):
        self.array = array
        self.start = start
        self.length = len(array) - start if length is None else length
        self.capacity = len(array) - start if capacity is None else capacity

    def __getitem__(self, key):
        if isinstance(key, slice):
            low = 0 if key.start is None else key.start
            high = self.length if key.stop is None else key.stop
            if not 0 <= low <= high <= self.capacity:
                raise IndexError("slice bounds out of range")
            return Slice(self.array, self.start + low, high - low, self.capacity - low)
        if not 0 <= key < self.length:
            raise IndexError("index out of range")
        return self.array[self.start + key]

    def __setitem__(self, key, value):
        if not 0 <= key < self.length:
            raise IndexError("index out of range")
        self.array[self.start + key] = value

    def append(self, value):
        if self.length < self.capacity:
            self.array[self.start + self.length] = value
            return Slice(self.array, self.start, self.length + 1, self.capacity)
        new_capacity = max(1, self.capacity * 2)
        new_array = [None] * new_capacity
        for index in range(self.length):
            new_array[index] = self[index]
        new_array[self.length] = value
        return Slice(new_array, 0, self.length + 1, new_capacity)

    def __repr__(self):
        body = " ".join(str(self[index]) for index in range(self.length))
        return f"[{body}] len={self.length} cap={self.capacity}"


a = Slice([0, 0, 0, 0], 0, 2, 4)
a[0], a[1] = 1, 2
print("a:", a)
b = a.append(9)
print("b = a.append(9):", b)
print("a[:3]:", a[:3], "<- b wrote through the shared array")
print("same backing array:", a.array is b.array)
c = b.append(10)
print("c = b.append(10):", c)
d = c.append(11)
print("d = c.append(11):", d)
print("c unchanged:", c)
print("d reallocated:", c.array is not d.array)

nums = Slice([1, 2, 3, 4], 0, 4, 4)
out = nums[:0]
for index in range(nums.length):
    if nums[index] % 2 == 0:
        out = out.append(nums[index])
print("filtered:", out)
print("source now:", nums, "<- the filter overwrote the source")
""",
        "line_notes": [
            "The header is three fields; append returns a new header because the length changes even when the array does not.",
            "`__getitem__` with a slice allows `high` up to capacity, matching Go's rule that slices can be resliced beyond their length.",
            "The capacity of a sub-slice is the parent's capacity minus the offset - that is why `a[:3]` can see index 2.",
            "In the growth branch the copy loop reads through the old header before the new array is used - order matters.",
            "The filter example is the classic Go bug: `nums[:0]` is a zero-length view, not a copy.",
            "Reallocation is observable as `c.array is not d.array`; in Go you would compare the address of the first element (carefully, for empty slices).",
        ],
        "expected_output": """a: [1 2] len=2 cap=4
b = a.append(9): [1 2 9] len=3 cap=4
a[:3]: [1 2 9] len=3 cap=4 <- b wrote through the shared array
same backing array: True
c = b.append(10): [1 2 9 10] len=4 cap=4
d = c.append(11): [1 2 9 10 11] len=5 cap=8
c unchanged: [1 2 9 10] len=4 cap=4
d reallocated: True
filtered: [2 4] len=2 cap=4
source now: [2 4 3 4] len=4 cap=4 <- the filter overwrote the source
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: after adding a filter step, the original list is corrupted or the API "
            "returns wrong rows. Print len, cap and the address of the first element for every "
            "slice involved: if two slices share a backing array, appends to one overwrite the "
            "other. Look for `s[:0]`, append on a sub-slice, or a function that appends to its "
            "argument and returns nothing. Fix by allocating a new slice (`make([]T, 0, len(s))`) "
            "when the source must survive, or by documenting and testing the in-place contract. "
            "Add a test that keeps a copy of the input and asserts it is unchanged - the bug "
            "usually returns the moment someone 'optimises' the allocation away."
        ),
        "followups": [
            {
                "q": "Does append always copy?",
                "a": "No. If the slice has spare capacity, append writes into the existing backing array and returns a header with a larger length. Only when len == cap does it allocate and copy. That is why the result must always be assigned back (`s = append(s, x)`) and why two slices can alias after an append.",
            },
            {
                "q": "Why can you mutate a slice's elements inside a function but not its length?",
                "a": "The slice header is passed by value: a copy of pointer, length and capacity. The pointer still targets the caller's array, so element writes are visible. But `append` inside the function changes only the local header (and may reallocate), so the caller's length is unchanged. If the function must grow the caller's slice, return the new slice or pass a pointer to it.",
            },
            {
                "q": "Why does `s[:3]` compile when len(s) is 2?",
                "a": "Because for slices the high bound is checked against capacity, not length: 0 <= low <= high <= cap. That lets you extend a slice into spare capacity - useful after append, and exactly why a hidden element written by an aliased append becomes visible.",
            },
            {
                "q": "How do you actually copy a slice?",
                "a": "`copy(dst, src)` for an existing destination, or `append([]T(nil), src...)` / `slices.Clone(src)` for a new one. `dst := src` copies only the header. Remember that both are shallow: if the element type is a pointer or a struct containing pointers, the elements still refer to the same objects.",
            },
            {
                "q": "What is the memory risk of `big[100:110]`?",
                "a": "The sub-slice keeps the entire backing array alive, because the GC sees the pointer into it - a ten-element view can retain gigabytes. Copy the elements into a fresh slice when the big array should be released. This is the same retention shape as a long-lived closure over a large object in JavaScript.",
            },
        ],
        "spoken_answer": (
            "A Go slice is a header - pointer, length, capacity - over a shared backing array. "
            "Copying the slice copies the header, so two slices can see each other's writes. "
            "append writes in place while length is below capacity and reallocates otherwise, "
            "which is why you always assign the result back. Slicing can go up to capacity, not "
            "just length, and the capacity of a sub-slice shrinks by the offset. The classic bugs "
            "are filtering with s[:0] and corrupting the source, and appending to a sub-slice "
            "that aliases its parent. I reason about len and cap explicitly, copy when I need "
            "independence, and preallocate when I know the final size."
        ),
        "project_drill": [
            {
                "q": "app/coach/gaps.py returns `missing[:limit]`, `covered[:limit]` and `uncovered[:200]`. In Go, what would be different about those slices?",
                "a": "In Python each slice is a new list, so a caller mutating the result cannot touch `missing`. In Go the same expression is a view over the same backing array: appending to the returned slice could overwrite elements of the report's source data, and the caller keeps the whole array alive. The Python version is the safe-by-copy default; a Go version must decide between a view (fast, aliased) and an explicit copy.",
            },
            {
                "q": "app/coach/mentor.py's _with_cases does `list(exercise.cases)[:1]`. Why copy before slicing?",
                "a": "It makes an independent list containing only the first case. In Go, `exercise.Cases[:1]` would share the backing array, so appending to the trimmed exercise could corrupt the original, and the one-case view would retain the whole cases array. `list(...)` followed by `[:1]` is two copies in Python; `append([]Case(nil), cases[:1]...)` is the explicit Go equivalent.",
            },
            {
                "q": "app/coach/gaps.py builds `items` and then derives missing, covered and uncovered with list comprehensions. How would a Go programmer typically write that, and what is the trap?",
                "a": "With a shared backing array: `missing := items[:0]` and appending matches, which filters in place. That is allocation-free but overwrites items as it goes - if covered is derived afterwards from items, it sees filtered data. Python's comprehensions allocate new lists, so the three results are independent. The Go version must either allocate (`make([]Item, 0, len(items))`) or derive everything from a preserved copy.",
            },
            {
                "q": "app/coach/mentor.py's _spoken_answer uses `topic.key_points[:3]`. What memory difference does Python's copy have versus a Go sub-slice?",
                "a": "Python creates a new list of three references, so the full key_points list can be freed if nothing else holds it. A Go `topic.KeyPoints[:3]` keeps the entire backing array alive through the sub-slice pointer. For three elements the cost is trivial, but the same pattern on a large buffer is a real retention bug - the reason Go reviewers ask for `slices.Clone` on long-lived small views.",
            },
            {
                "q": "app/coach/content/extended.py's go-slices entry says 'a slice aliases its backing array' and 'append can reallocate'. Which lines of the lesson's implementation prove each claim?",
                "a": "Aliasing: after `b := a.append(9)`, `a[:3]` prints [1 2 9] and `a.array is b.array` is True - two headers, one array. Reallocation: `d := c.append(11)` when c is full returns len=5 cap=8 and `c.array is not d.array`, and c is unchanged. The filter example is the practical consequence of the first claim.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the in-place filter to allocate a new slice "
            "and confirm the source is no longer corrupted. Then append to a full slice and to "
            "a slice with spare capacity and explain the two outcomes using len and cap. Finally, "
            "pass a slice to a helper that appends inside it: show that the caller's length does "
            "not change but its elements can."
        ),
        "common_errors": [
            "Assuming a slice argument is an independent copy.",
            "Forgetting to assign the result of append.",
            "Filtering with s[:0] and then reading s.",
            "Expecting cap to stay constant across appends.",
            "Holding a tiny sub-slice of a huge array and wondering why memory stays high.",
        ],
        "modifications": [
            "Make the filter preserve the source and compare allocations conceptually.",
            "Add a `copy` method and show that it is shallow for nested lists.",
            "Simulate passing a slice to a function: mutate an element, append, and print both headers."
        ],
        "challenge": (
            "Implement a ring buffer using a slice with a head index, and prove that wrapping "
            "with append reuses the array until the length exceeds capacity. Report every "
            "reallocation with its old and new capacity."
        ),
        "interview": [
            {"q": "What is a slice, and how is it different from an array?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does appending to one slice change another?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you filter a slice without corrupting the original?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "go-errors": {
        "depth": "full",
        "intro": (
            "In one sentence: Go errors are ordinary values returned alongside results, and "
            "wrapping with %w builds a chain that errors.Is and errors.As can inspect - so control "
            "flow never depends on matching strings. This topic models that chain in Python, then "
            "contrasts a preserved cause with a lossy formatted message."
        ),
        "what": (
            "The error interface is `Error() string`; any type with that method is an error. "
            "Functions return `(value, error)` and callers check `if err != nil`. Wrapping with "
            "`fmt.Errorf(\"context: %w\", err)` stores the original in the chain; `errors.Is` "
            "matches a sentinel anywhere in the chain; `errors.As` finds the first error of a "
            "given type and extracts it."
        ),
        "why": (
            "Errors in Go are part of the API, not an afterthought: they carry context, can be "
            "inspected programmatically and are cheap. Wrapping preserves the cause while adding "
            "where and why; sentinels let callers branch; custom types carry structured details. "
            "Matching on message text breaks when someone edits a string and cannot distinguish "
            "two causes - the classic mistake this topic fixes."
        ),
        "where": [
            "Mapping a not-found error to HTTP 404",
            "Adding request context to a database error",
            "Retry logic that checks for a timeout sentinel",
            "Validation errors carrying a field name",
            "Logging the full chain while returning a stable sentinel",
        ],
        "how": [
            "An error is a value: return it, compare it, wrap it, store it - no exception unwinding required.",
            "A sentinel is one shared value (`var ErrNotFound = errors.New(\"not found\")`); callers compare with errors.Is, not ==, because wrapping hides the original.",
            "A custom error type carries fields; errors.As finds it in the chain and hands the caller the details.",
            "Wrapping builds a linked chain: a message plus a reference to the cause; Unwrap exposes the next link.",
            "errors.Is walks the chain comparing identity (honouring custom Is methods); errors.As walks it checking assignability.",
            "Formatting with %v or an f-string flattens the chain to text: the message survives, the inspectability does not.",
            "The caller decides: log the full chain at the boundary, return a stable error upward, or map it to a status code.",
        ],
        "tradeoffs": [
            "Wrapping adds context, but every layer can add noise; log once at the boundary rather than at every layer.",
            "Sentinels are simple and stable but coarse; custom types carry detail but add API surface.",
            "String matching is easy and brittle; errors.Is/As are robust but require exporting the targets.",
            "Returning errors as values is explicit but verbose; exceptions are terser but hide control flow.",
            "panic/recover is for programmer errors and server boundaries, not for expected failures.",
        ],
        "architecture": [
            "caller -> (value, error) -> wrap with %w -> chain: outer -> cause -> sentinel",
            "errors.Is: walk the chain, compare identity",
            "errors.As: walk the chain, type-assert",
            "boundary: log the full chain, map to a status or a retry decision",
        ],
        "worked_example": (
            "`load(7)` returns `loading job 7: not found`. errors.Is finds the NOT_FOUND sentinel "
            "at the bottom; a string match happens to find 'not found' too; errors.As for "
            "ValidationError finds nothing. A validation failure produces `handling request: "
            "validation failed for 'id'`: errors.Is is false because no sentinel is in the chain, "
            "but errors.As extracts the ValidationError and its field. Rebuilding that message "
            "with an f-string keeps the text and loses the chain - errors.As then returns None."
        ),
        "skeleton": """class GoError(Exception):
    # TODO: message + optional cause, __str__, unwrap
    ...


def errors_is(err, target):
    # TODO: walk the chain comparing identity
    ...


def errors_as(err, kind):
    # TODO: walk the chain checking the type
    ...


# TODO: a sentinel, a typed error, a wrapped chain and a lossy message
""",
        "implementation": """class GoError(Exception):
    def __init__(self, message, cause=None):
        super().__init__(message)
        self.message = message
        self.cause = cause

    def __str__(self):
        if self.cause is None:
            return self.message
        return f"{self.message}: {self.cause}"

    def unwrap(self):
        return self.cause


class ValidationError(GoError):
    def __init__(self, field):
        super().__init__(f"validation failed for {field!r}")
        self.field = field


NOT_FOUND = GoError("not found")


def errors_is(err, target):
    while err is not None:
        if err is target:
            return True
        err = err.unwrap()
    return False


def errors_as(err, kind):
    while err is not None:
        if isinstance(err, kind):
            return err
        err = err.unwrap()
    return None


def find(job_id):
    if job_id == 7:
        return None, NOT_FOUND
    return {"id": job_id}, None


def load(job_id):
    job, err = find(job_id)
    if err is not None:
        return None, GoError(f"loading job {job_id}", err)
    return job, None


job, err = load(7)
print("err:", err)
print("errors.Is(err, NOT_FOUND):", errors_is(err, NOT_FOUND))
print("string match:", "not found" in str(err))
print("errors.As(err, ValidationError):", errors_as(err, ValidationError))


def parse(payload):
    if "id" not in payload:
        return None, ValidationError("id")
    return payload["id"], None


def handle(payload):
    value, err = parse(payload)
    if err is not None:
        return None, GoError("handling request", err)
    return value, None


value, err = handle({})
print("err:", err)
print("errors.Is(err, NOT_FOUND):", errors_is(err, NOT_FOUND))
found = errors_as(err, ValidationError)
print("errors.As(...).field:", found.field if found else None)
lossy = GoError(f"handling request: {err}")
print("lossy:", lossy)
print("lossy errors.As:", errors_as(lossy, ValidationError))
""",
        "line_notes": [
            "`__str__` prints the message then the cause, which is why the chain reads like a sentence from outside in.",
            "`unwrap` is the only link to the cause; inspection must walk it, not parse the message.",
            "`errors_is` compares identity, not equality: sentinels are one shared object.",
            "`errors_as` checks the type at each link and returns the first match.",
            "`GoError(f\"...: {err}\")` formats the cause into the message - the text is preserved but `cause` is None.",
            "Returning `(None, err)` instead of raising keeps the failure visible at every call site, like Go's `if err != nil`.",
        ],
        "expected_output": """err: loading job 7: not found
errors.Is(err, NOT_FOUND): True
string match: True
errors.As(err, ValidationError): None
err: handling request: validation failed for 'id'
errors.Is(err, NOT_FOUND): False
errors.As(...).field: id
lossy: handling request: handling request: validation failed for 'id'
lossy errors.As: None
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: an API returns 500 for a missing job while the logs say 'not found'. The "
            "handler string-matched the message, then someone changed the wording to 'job not "
            "found: id 7' and the branch stopped matching. Diagnose by logging the full chain and "
            "the type of each link, and check whether the code uses errors.Is against an "
            "exported sentinel or compares text. Fix by exporting ErrNotFound (or a typed "
            "NotFoundError), wrapping with %w at every layer, and mapping to 404 at the boundary "
            "with errors.Is. Add a test that wraps the sentinel twice and asserts the mapping - "
            "that test protects the contract instead of the wording."
        ),
        "followups": [
            {
                "q": "Why not compare `err == ErrNotFound`?",
                "a": "Because wrapping hides the sentinel: the outer error is a different value. `==` only works while the error is unwrapped, which is fragile - one added layer of context breaks it. errors.Is walks the chain and compares identity at each link, so it keeps working no matter how much context is added.",
            },
            {
                "q": "When do you use a sentinel and when a custom type?",
                "a": "A sentinel when callers only need to branch on a condition ('not found', 'conflict'). A custom type when they need details - which field failed, whether the error is retryable, an HTTP status. Sentinels are cheap and stable; types are richer but become part of your API. Many codebases use both: a typed error that wraps a sentinel.",
            },
            {
                "q": "What does %w do that %v does not?",
                "a": "%w records the cause in the chain, so errors.Is and errors.As can see through it; %v only formats the text into the message. Both produce a readable string, which is why the difference is invisible until someone tries to inspect the error. If a caller might branch on the cause, use %w.",
            },
            {
                "q": "Where should you log an error?",
                "a": "Once, at the boundary that handles it - the HTTP handler, the worker loop - with the full chain. Logging and returning at every layer produces duplicate noise and hides the original context. Library code should wrap and return; application boundaries should decide: log, map to a response, or retry.",
            },
            {
                "q": "Is panic ever appropriate?",
                "a": "For programmer errors and impossible states, or during initialisation when continuing is meaningless. Recover at a server boundary to keep one request's panic from killing the process. It is not an error-handling mechanism for expected failures like bad input, missing rows or network timeouts - those are values.",
            },
        ],
        "spoken_answer": (
            "In Go an error is a value implementing Error() string, returned as the last result. "
            "Callers check it, add context by wrapping with %w, and inspect the chain with "
            "errors.Is for sentinels and errors.As for typed details. That keeps the cause "
            "machine-readable while the message stays human-readable. Formatting with %v or an "
            "f-string loses the chain: the text survives, errors.As returns nothing. I export "
            "sentinels for conditions callers branch on, use typed errors when details matter, "
            "and log the full chain once at the boundary. Panic is for programmer errors, not "
            "expected failures."
        ),
        "project_drill": [
            {
                "q": "app/discovery/feeds.py wraps a parse failure with `raise RuntimeError(f\"RSS parse error ({exc}): {self.feed_url}\") from exc`. Which part is %w and which is %v?",
                "a": "`from exc` is the %w part: it records __cause__ so the original ET.ParseError stays in the chain for tracebacks and programmatic inspection. `f\"... ({exc}) ...\"` is the %v part: it copies the text into the message. Both are present here, which is fine for a human log, but code that wants to distinguish a parse error from a network error should inspect __cause__ or catch ET.ParseError, not match the string.",
            },
            {
                "q": "app/coach/coding.py's runner returns RunResult(False, error=\"...\") instead of raising. Why is that Go-like?",
                "a": "It is errors as values: the failure is part of the return type, and the caller must check the success flag before using the result. Go uses `(T, error)` and `if err != nil`; Python uses a bool plus a nullable error string. The discipline problem is the same in both: nothing forces the caller to check, so the boundary must be tested.",
            },
            {
                "q": "When javac fails, _run_java returns early with feedback={'note': 'Fix the compile errors first.'}. How is that like wrapping?",
                "a": "It adds a layer of actionable context - the raw compiler output plus a note about what to do - without discarding the original diagnostics. In Go terms it is `fmt.Errorf(\"compiling solution: %w\", err)` plus a typed error the caller can map to a message. The alternative, returning just 'failed', loses the cause.",
            },
            {
                "q": "app/discovery/feeds.py catches ET.ParseError specifically rather than Exception. What does that buy?",
                "a": "It handles the expected failure (bad XML) and lets unexpected ones (bugs, I/O errors) propagate instead of being disguised as a parse problem. That is the errors.As mindset: match the type you can handle, not every error. Catching Exception would also swallow programming mistakes and make the logs lie.",
            },
            {
                "q": "How would you map a not-found error to HTTP 404 in this repo's API style?",
                "a": "Translate at the boundary: keep the domain layer returning a sentinel or typed error, and let the route handler catch or inspect it and raise HTTPException(status_code=404, detail=...). That is exactly the Go pattern of returning a wrapped ErrNotFound upward and mapping it once at the edge - the handler owns HTTP, the service owns the condition.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then remove `cause` from the first wrap and explain which "
            "lines change. Then add a RetryableError type and a retry loop that uses errors.As "
            "instead of message matching. Finally, rebuild the validation chain with a plain "
            "f-string and prove that errors.As can no longer find the field."
        ),
        "common_errors": [
            "Comparing error strings for control flow.",
            "Using == against a sentinel that may be wrapped.",
            "Formatting with %v and expecting errors.Is to work.",
            "Logging the same error at every layer.",
            "Using panic for expected failures.",
        ],
        "modifications": [
            "Add an `Is` method to the error class and show how errors.Is could consult it.",
            "Add a multi-cause error (a list of causes) and decide what Unwrap should return.",
            "Make the retry loop treat a timeout sentinel as retryable and everything else as fatal."
        ],
        "challenge": (
            "Model Go 1.20's joined errors (errors.Join): an error with several causes where "
            "errors.Is succeeds if any branch matches. Draw the chain as a tree and explain why "
            "a single Unwrap is no longer sufficient."
        ),
        "interview": [
            {"q": "How do you inspect an error in Go without matching strings?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between errors.Is and errors.As?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Where do you add context to an error, and where do you stop?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sys-pointers": {
        "depth": "full",
        "intro": (
            "In one sentence: a pointer stores an address you can reseat and null, a reference is a "
            "non-null alias bound once, and Rust turns the same idea into a compile-time borrow "
            "check - so the languages differ in what the compiler proves, not in what memory is. "
            "This topic models an address space to show aliasing, dangling pointers, null "
            "dereference and the shared-or-mutable rule."
        ),
        "what": (
            "A pointer is a value holding an address; dereferencing reads or writes the pointee. A "
            "C++ reference is an alias bound at initialisation - never null, never reseated. A Rust "
            "reference is checked at compile time: many shared (&T) or one mutable (&mut T), and it "
            "cannot outlive the value it borrows."
        ),
        "why": (
            "All three express indirect access, but their failure modes and guarantees differ: C++ "
            "trusts the programmer, Rust proves aliasing and lifetime properties, and both compile "
            "to the same machine loads and stores. Knowing which mistakes the compiler catches - "
            "and which it does not - is the core of systems interviews and of choosing a language "
            "for a job."
        ),
        "where": [
            "Linked structures in C++",
            "Borrowing data in Rust",
            "Passing large structs without copying",
            "Out-parameters (ref/out in C#)",
            "Debugging a crash from a freed object",
        ],
        "how": [
            "Memory is a mapping address -> bytes; a pointer is an address plus a type that says how to interpret the bytes.",
            "Two pointers can hold the same address: writing through one is visible through the other (aliasing).",
            "A null pointer holds no address; dereferencing it is a fault in safe languages and undefined behaviour in C++.",
            "Freeing an object invalidates every pointer to it; use-after-free may crash, corrupt or silently 'work'.",
            "A C++ reference is sugar for a pointer that cannot be null or reseated; assignment through it writes the pointee.",
            "Rust's borrow checker enforces at compile time: many shared borrows XOR one mutable borrow, and a borrow cannot outlive the owner.",
            "Non-lexical lifetimes end a borrow at its last use, so the rules are less restrictive than they first look.",
        ],
        "tradeoffs": [
            "C++ pointers: maximum control, zero overhead, no safety net - dangling, null and aliasing bugs are runtime undefined behaviour.",
            "C++ references: safer syntax for the same underlying risk; they cannot express 'maybe absent' without a pointer or optional.",
            "Rust references: compile-time aliasing and lifetime safety at the cost of annotation friction; some patterns need RefCell or Mutex.",
            "Garbage collection removes dangling entirely but trades determinism and adds pause or throughput overhead.",
            "Smart pointers add ownership semantics (unique/shared) on top of raw addresses, with their own costs and cycles to break.",
        ],
        "architecture": [
            "address space: address -> object",
            "raw pointer: {address, type}, nullable and reseatable",
            "reference: an alias bound once; C++ enforces no reseat, Rust enforces no aliasing",
            "Rust: owner plus borrows tracked at compile time",
            "runtime failure modes: null deref, dangling, double free, data race",
        ],
        "worked_example": (
            "Two Pointer objects with the same address: `p is q` is false - they are two pointer "
            "objects - but `p.address == q.address` is true, so appending through q is visible "
            "through p. Freeing the address makes both dangling; dereferencing raises in the "
            "model, while real C++ is undefined behaviour. A Reference binds to the address once "
            "and cannot be reseated. The borrow checker allows two shared borrows, rejects a "
            "mutable one while they live, and allows it after they are released - the Rust rule "
            "enforced before the access instead of after the crash."
        ),
        "skeleton": """class Memory:
    # TODO: slots address -> object, allocate, free, load, store
    ...


class Pointer:
    # TODO: address (maybe None), deref that checks null and dangling
    ...


# TODO: alias two pointers, free, dereference
# TODO: a reference that cannot be reseated
# TODO: a borrow checker with many-shared-or-one-mutable
""",
        "implementation": """class Memory:
    def __init__(self):
        self.slots = {}
        self.next_address = 0x100

    def allocate(self, value):
        address = self.next_address
        self.slots[address] = value
        self.next_address += 8
        return address

    def free(self, address):
        del self.slots[address]

    def load(self, address):
        if address not in self.slots:
            raise RuntimeError(f"invalid memory access at {address:#x}")
        return self.slots[address]

    def store(self, address, value):
        if address not in self.slots:
            raise RuntimeError(f"invalid memory access at {address:#x}")
        self.slots[address] = value


class Pointer:
    def __init__(self, address=None):
        self.address = address

    def deref(self, memory):
        if self.address is None:
            raise RuntimeError("null pointer dereference")
        return memory.load(self.address)


class Reference:
    def __init__(self, address):
        self._address = address

    @property
    def address(self):
        return self._address


class BorrowChecker:
    def __init__(self):
        self.shared = 0
        self.exclusive = False

    def borrow(self):
        if self.exclusive:
            raise RuntimeError("cannot borrow as shared while mutably borrowed")
        self.shared += 1
        return self

    def end_borrow(self):
        self.shared -= 1

    def borrow_mut(self):
        if self.exclusive:
            raise RuntimeError("cannot borrow as mutable more than once")
        if self.shared:
            raise RuntimeError("cannot borrow as mutable while shared borrows exist")
        self.exclusive = True
        return self

    def end_mut(self):
        self.exclusive = False


memory = Memory()
p = Pointer(memory.allocate([1, 2, 3]))
q = Pointer(p.address)
print("p address:", hex(p.address))
print("p is q:", p is q, "| same address:", p.address == q.address)
q.deref(memory).append(4)
print("through p:", p.deref(memory))

null = Pointer()
try:
    null.deref(memory)
except RuntimeError as exc:
    print("null:", exc)

ref = Reference(p.address)
print("reference bound to:", hex(ref.address))
try:
    ref.address = q.address
except AttributeError:
    print("reference cannot be reseated")

memory.free(p.address)
try:
    p.deref(memory)
except RuntimeError as exc:
    print("use-after-free:", exc)
print("q still holds the address:", hex(q.address))

checker = BorrowChecker()
checker.borrow()
checker.borrow()
print("two shared borrows:", checker.shared)
try:
    checker.borrow_mut()
except RuntimeError as exc:
    print("mutable while shared:", exc)
checker.end_borrow()
checker.end_borrow()
checker.borrow_mut()
print("after shared released, mutable borrow:", checker.exclusive)
checker.end_mut()
checker.borrow()
print("shared after mutable released:", checker.shared)
""",
        "line_notes": [
            "Addresses are keys in a dict: the pointer is the key, the object is the value - indirection in one line.",
            "`p is q` asks whether they are the same pointer object; `p.address == q.address` asks whether they point at the same thing - different questions.",
            "`del self.slots[address]` invalidates every pointer to that address; nothing scans them.",
            "The model raises on a dangling dereference for visibility; real C++ is undefined behaviour and may not crash.",
            "The Reference property has no setter, which is exactly 'cannot reseat' - in C++ assigning to a reference writes through it instead.",
            "The borrow checker counts shared borrows and an exclusive flag: many-or-one, enforced before the access.",
        ],
        "expected_output": """p address: 0x100
p is q: False | same address: True
through p: [1, 2, 3, 4]
null: null pointer dereference
reference bound to: 0x100
reference cannot be reseated
use-after-free: invalid memory access at 0x100
q still holds the address: 0x100
two shared borrows: 2
mutable while shared: cannot borrow as mutable while shared borrows exist
after shared released, mutable borrow: True
shared after mutable released: 1
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a crash or corrupted data after an object is destroyed, often in a place "
            "far from the free. Diagnose with AddressSanitizer or Valgrind in C++, or Miri in "
            "Rust, and by logging the pointer address and the object's lifetime: a use-after-free "
            "often 'works' until the allocator reuses the memory. Fix the ownership - make the "
            "owner outlive the pointer with RAII or a smart pointer, or in Rust follow the "
            "lifetime error to the real owner. Do not silence it by setting the pointer to null "
            "after free: that hides the double free but not the dangling copies."
        ),
        "followups": [
            {
                "q": "Are references just pointers?",
                "a": "At the machine level usually yes - a reference is typically implemented as an address. Semantically no: a reference is an alias that cannot be null or reseated, while a pointer is a value you can copy, compare, null and repoint. C++ uses that distinction in its type system; Rust turns the reference into a tracked borrow.",
            },
            {
                "q": "What does 'undefined behaviour' mean for a dangling pointer?",
                "a": "The standard gives no meaning to the program: the compiler may assume it never happens and optimise accordingly, so the result can be a crash, a wrong value, or apparently correct output. That is why 'it worked in testing' proves nothing. Sanitizers, valgrind and Miri detect many such cases, but the only real fix is ownership.",
            },
            {
                "q": "How does Rust prevent use-after-free?",
                "a": "Ownership: a value has one owner and is dropped when that owner goes out of scope; borrows are tracked so the owner cannot be dropped while a reference is live. Lifetimes are checked at compile time, so the dangling case is a compile error instead of a runtime bug. Unsafe blocks are where you take that responsibility back.",
            },
            {
                "q": "Why can't you have two mutable references in Rust?",
                "a": "Because aliasing plus mutation enables data races, iterator invalidation and surprising caches. The XOR rule - many shared or one mutable - makes those states unrepresentable. It is the same reasoning as C++'s const-correctness, but enforced. Interior mutability (RefCell, Mutex) is the explicit escape hatch that moves the check to runtime.",
            },
            {
                "q": "When would you still use raw pointers in Rust?",
                "a": "In FFI with C, in performance-critical data structures that the borrow checker cannot express, and when implementing unsafe abstractions like a Vec or a lock. The rule is to keep the unsafe region small, document the invariant that makes it sound, and expose a safe API on top. Most application code never needs one.",
            },
        ],
        "spoken_answer": (
            "A pointer is an address value: nullable, reseatable, and dereferencing it is only as "
            "safe as the programmer. A C++ reference is an alias bound once - non-null but the "
            "same underlying risk. Rust keeps the address idea but adds a compile-time borrow "
            "check: many shared references or one mutable, never both, and never outliving the "
            "owner. The runtime failure modes - null deref, use-after-free, double free, data "
            "races - are the same in all three; what changes is how many are caught before the "
            "program runs. I use smart pointers or GC to encode ownership when the structure is "
            "complex, and sanitizers or Miri when I have to debug the remaining raw cases."
        ),
        "project_drill": [
            {
                "q": "app/coach/evaluation.py declares its lists with field(default_factory=list). In pointer terms, what would default=[] do?",
                "a": "Every Evaluation instance would hold the same reference to one list - two objects, one pointee - so appending to one would change the other. default_factory=list calls list() per instance, giving each its own object. That is the difference between copying a pointer and allocating a new object, and it is why dataclasses reject default=[] outright.",
            },
            {
                "q": "app/coach/models.py's JSON columns use default=list. Why is a callable different from a shared list there?",
                "a": "SQLAlchemy invokes the callable for each inserted row, so every row gets a fresh list. A bare [] would be one object reused across rows and mapped columns - the classic shared-reference bug. It is the same reasoning as default_factory: the default is a factory (new allocation), not an address.",
            },
            {
                "q": "app/coach/mentor.py's _with_cases copies with list(exercise.cases)[:1]. What is shared and what is independent?",
                "a": "The outer list is a new object, so the trimmed exercise cannot change the original list's length or order. The case objects inside are shared references - a shallow copy. In C++ terms it is a new vector of the same pointers; in Rust it would be a Vec of references or a clone of the elements if they were Clone. Mutating a case object would still be visible through both.",
            },
            {
                "q": "app/coach/static/coach.js holds DOM nodes in variables while `dirty` is a boolean. How does JavaScript's reference/value split show up there?",
                "a": "Objects - DOM nodes, arrays, functions - are held by reference: `answer` points at the textarea and two listeners see the same node. Primitives - the boolean dirty - are values: each closure holds its own copy of the binding, and reassigning dirty inside the input handler updates the shared IIFE-scoped binding that the unload handler reads. JavaScript hides the pointer, but the aliasing rules are the same.",
            },
            {
                "q": "app/coach/gaps.py returns `missing[:limit]` and `covered[:limit]` in one dict. Are those lists aliased?",
                "a": "No: Python slicing allocates new lists, so they are independent objects even though their elements are shared references to the same dicts. In C++ the equivalent would be a new container of pointers; in Go it would be a sub-slice sharing the backing array. Knowing which of the three you are holding is what prevents a caller's mutation from corrupting the report.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a second pointer to the same address before the "
            "free, and show that both become dangling. Then give Reference a setter and explain "
            "why that would model C++ assignment-through-reference rather than reseating. "
            "Finally, release the shared borrows one at a time and find the exact moment the "
            "mutable borrow becomes legal."
        ),
        "common_errors": [
            "Assuming a copied pointer is a copied object.",
            "Dereferencing after free because it 'still works'.",
            "Believing a C++ reference can be reseated.",
            "Thinking the Rust borrow checker forbids all mutation.",
            "Using shared_ptr everywhere and creating reference cycles.",
        ],
        "modifications": [
            "Add a `use_count` field to model shared_ptr and show what a cycle does to it.",
            "Add `memcpy`-style shallow copy of a nested list and contrast with a deep copy.",
            "Make the borrow checker model non-lexical lifetimes by ending the borrow at the last use."
        ],
        "challenge": (
            "Implement a tiny arena allocator: allocate objects in one list, hand out integer "
            "handles instead of pointers, and free by generation counter so a stale handle is "
            "detected instead of corrupting a reused slot. Explain why this is the idea behind "
            "generational indices and weak references."
        ),
        "interview": [
            {"q": "What is the difference between a pointer and a reference?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you debug a use-after-free?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does Rust need the borrow checker if C++ has RAII?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
