"""Deep-topic blueprints, batch BJ: bit manipulation as a fixed-width model.

One full-depth entry from the CS fundamentals track. It follows the
hand-written format: the mechanism, real trade-offs, a runnable 8-bit register
lesson with its exact output, a debugging case, five answered follow-ups, a
spoken answer and a project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "cs-bit-manipulation": {
        "depth": "full",
        "intro": (
            "In one sentence: a bit is a base-two digit, a word is a fixed number of them, and "
            "every 'weird' result - 127 + 1 = -128, -16 >> 4 = -1 - comes from width and "
            "signedness, not from the operators. This lesson runs an 8-bit register model: "
            "masks, two's-complement interpretation, shifts, field packing, rotation, popcount "
            "and flags, with the exact output and the bugs each one causes."
        ),
        "what": (
            "Bit manipulation is representing sets, flags and small integers as bits and "
            "operating on them with AND, OR, XOR, NOT and shifts. The CS-fundamentals part is "
            "the model underneath: a fixed width w, an unsigned range 0..2^w-1, and a "
            "two's-complement signed interpretation of the very same bit patterns."
        ),
        "why": (
            "The operators are simple but the interpretation is not: the same eight bits are "
            "255 or -1 depending on the type, a right shift of a negative value copies the sign, "
            "and ~x is negative in Python because integers have no width. Interviewers probe "
            "exactly that gap, and real bugs - negative colour channels, wrong nibbles, a hung "
            "loop - come from it. Bitmasks also encode independent flags and small sets in one "
            "integer, which is why protocols, permissions and hardware registers use them."
        ),
        "where": [
            "Hardware registers and device drivers",
            "Network protocols and file formats (headers, flags, bit fields)",
            "Colour values such as 0xRRGGBB",
            "Permission and feature flags",
            "Hash digests and checksums",
            "Compression, chess bitboards and bitmask DP",
        ],
        "how": [
            "A width w fixes the range: unsigned 0..2^w-1; signed -2^(w-1)..2^(w-1)-1.",
            "Unsigned value = sum of b_i * 2^i; two's complement makes the top bit weigh -2^(w-1).",
            "x & (2^w - 1) truncates to the width - what a register does when a result overflows.",
            "AND masks, OR combines, XOR toggles (and cancels equal pairs), NOT flips every bit.",
            "In Python ~x is -x - 1: infinitely many leading ones, so mask before displaying.",
            "Left shift multiplies by 2 and drops bits above the width; right shift divides by 2, rounding down.",
            "Right shift is arithmetic on negative values - it fills with the sign bit. Mask first for a logical shift.",
            "Field extraction is (word >> offset) & mask; packing is (field << offset) | other.",
            "x & (x - 1) clears the lowest set bit; x & -x isolates it.",
        ],
        "tradeoffs": [
            "Arbitrary precision (Python) is safe but has no natural width; fixed width (C, Java, uint8) wraps like hardware but overflows silently.",
            "Bit packing saves memory and matches wire formats but hides meaning; named masks restore readability.",
            "Arithmetic shift preserves the sign and divides negatives correctly; a logical shift is what you want when a field is unsigned.",
            "Hex is compact and aligns with nibbles (4 bits); binary is explicit but long; decimal hides the structure.",
            "Bit tricks are fast but need proofs and tests; a readable loop is often fast enough.",
            "Flags in one integer are compact and cheap to combine, but untyped and easy to pass in the wrong order.",
        ],
        "architecture": [
            "word: w bits, here 8 -> 0..255 unsigned",
            "interpretation: unsigned (all bits positive) vs two's complement (top bit negative)",
            "operators: AND/OR/XOR/NOT act bit by bit; shifts move positions",
            "mask: ones where a field lives; extraction = shift then AND",
            "packing: shift each field into place, then OR",
            "signedness: the same pattern means different numbers - convert at the boundary",
        ],
        "worked_example": (
            "Take 0xF0 = 240 = 1111 0000. Unsigned it is 240; as two's complement the top bit "
            "weighs -128, so 240 - 256 = -16. 0xF0 >> 4 in Python is 15 because 240 is positive. "
            "After signed(0xF0) the value is -16, and -16 >> 4 is -1, not 15: the shift filled "
            "the four new high bits with ones. (0xF0 & 0xFF) >> 4 is 15 again because masking "
            "kept the pattern unsigned. 127 + 1 is the same story: 0111 1111 + 1 = 1000 0000, "
            "which is 128 unsigned but -128 signed. No bit changed meaning - the interpretation did."
        ),
        "skeleton": """WIDTH = 8
MASK = (1 << WIDTH) - 1


def unsigned(value):
    # TODO: keep the low WIDTH bits
    ...


def signed(value):
    # TODO: two's-complement interpretation
    ...


def show(label, value):
    # TODO: print bits, unsigned and signed side by side
    ...


# TODO: show 127 + 1, 0xF0 >> 4 after signed() and after masking
# TODO: extract and repack RGB fields, rotate bits, count set bits, toggle flags
""",
        "implementation": """WIDTH = 8
MASK = (1 << WIDTH) - 1          # 0xFF


def unsigned(value):
    \"\"\"Keep the low WIDTH bits - what a fixed-width register stores.\"\"\"
    return value & MASK


def signed(value):
    \"\"\"Reinterpret those bits as two's complement.\"\"\"
    value = value & MASK
    return value - (1 << WIDTH) if value & (1 << (WIDTH - 1)) else value


def show(label, value):
    raw = unsigned(value)
    print(f"{label:<20} bits={raw:08b} unsigned={raw:3d} signed={signed(raw):4d}")


show("0x41", 0x41)
show("-1", -1)
show("127 + 1", 127 + 1)
show("0b1010_0000 << 1", 0b1010_0000 << 1)
show("0xF0 >> 4", 0xF0 >> 4)
show("signed(0xF0) >> 4", signed(0xF0) >> 4)
show("(0xF0 & 0xFF) >> 4", (0xF0 & MASK) >> 4)

print("~0x0F unmasked:", ~0x0F, "masked:", format(~0x0F & MASK, "08b"))

nibble = 0b1110
extended = (nibble | ~0b1111) & MASK
print("sign-extend 0b1110:", format(extended, "08b"), "=", signed(extended))

value = 0b1011_0000
print("lowbit:", value & -value, "without it:", format(value & (value - 1), "08b"))

colour = 0x0F5C72
red, green, blue = (colour >> 16) & MASK, (colour >> 8) & MASK, colour & MASK
print("rgb:", red, green, blue, "repacked:", (red << 16) | (green << 8) | blue)


def rotate_left(value, places):
    value &= MASK
    return ((value << places) | (value >> (WIDTH - places))) & MASK


print("rotate 0b10000001 by 1:", format(rotate_left(0b10000001, 1), "08b"))

count = 0
n = 0b1011_0110
while n:
    n &= n - 1
    count += 1
print("popcount 0b10110110:", count)
print("odd one out:", 4 ^ 1 ^ 2 ^ 1 ^ 2)

READ, WRITE, EXEC = 1 << 0, 1 << 1, 1 << 2
perms = READ | WRITE
print("flags:", format(perms, "03b"), "read:", bool(perms & READ), "exec:", bool(perms & EXEC))
perms ^= EXEC
print("after toggle exec:", format(perms, "03b"))
perms &= ~WRITE
print("after clear write:", format(perms, "03b"))
""",
        "line_notes": [
            "MASK = (1 << WIDTH) - 1 is 0xFF: w ones, the width limit used everywhere below.",
            "unsigned() is a truncation, not a conversion: it models a register dropping bits above the width.",
            "signed() subtracts 2^w exactly when the top bit is set - that is the two's-complement definition, not a special case.",
            'f"{raw:08b}" prints exactly WIDTH bits; bin() would drop the leading zeros.',
            "127 + 1 masks to 1000 0000: the wrap is explicit in this model, while C and Java overflow silently.",
            "signed(0xF0) >> 4 is -1 because Python's >> is arithmetic on negatives; the masked version is the logical shift.",
            "nibble | ~0b1111 sign-extends: the complement supplies ones above the 4-bit field, then the mask trims to 8.",
            "(colour >> 16) & MASK shifts the field down and masks away everything above it; packing reverses it with << and |.",
            "rotate_left ORs the shifted value with the bits that fell off the top, re-entering at the bottom.",
            "n &= n - 1 deletes one set bit per iteration, so the loop runs popcount times.",
            "perms &= ~WRITE clears a flag by ANDing with its complement; + would carry into the next flag.",
        ],
        "expected_output": """0x41                 bits=01000001 unsigned= 65 signed=  65
-1                   bits=11111111 unsigned=255 signed=  -1
127 + 1              bits=10000000 unsigned=128 signed=-128
0b1010_0000 << 1     bits=01000000 unsigned= 64 signed=  64
0xF0 >> 4            bits=00001111 unsigned= 15 signed=  15
signed(0xF0) >> 4    bits=11111111 unsigned=255 signed=  -1
(0xF0 & 0xFF) >> 4   bits=00001111 unsigned= 15 signed=  15
~0x0F unmasked: -16 masked: 11110000
sign-extend 0b1110: 11111110 = -2
lowbit: 16 without it: 10100000
rgb: 15 92 114 repacked: 1006706
rotate 0b10000001 by 1: 00000011
popcount 0b10110110: 5
odd one out: 4
flags: 011 read: True exec: False
after toggle exec: 111
after clear write: 101""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A decoder reads the high nibble of a sensor byte with `value >> 4` after converting "
            "the byte to signed. For 0xF0 the signed value is -16, and -16 >> 4 is -1, not 15: "
            "Python's >> is arithmetic and fills with the sign bit. Java has the same trap from "
            "the other direction - a byte is promoted to int with sign extension, so "
            "(byte)0xF0 >> 4 is -1 and even >>> 4 gives 0x0FFFFFFF, not 15, until you mask with "
            "0xFF first. Diagnose by printing format(value & 0xFF, '08b') next to value >> 4 and "
            "watching ones appear from the left. Fixes: mask before shifting (value & 0xFF) >> 4, "
            "keep the value unsigned until the field is extracted, or use a logical shift where "
            "the language has one. Test both a byte with the top bit set and one without."
        ),
        "followups": [
            {
                "q": "Why does 127 + 1 show signed -128 but unsigned 128?",
                "a": "In eight bits 127 is 0111 1111; adding one gives 1000 0000. Unsigned that is 128. In two's complement the top bit weighs -128, so the same pattern is -128. Java wraps this way for int; C signed overflow is undefined behaviour; Python never wraps - the wrap here is explicit because the lesson masks to eight bits.",
            },
            {
                "q": "Why is ~x negative in Python, and how do you get a width-limited NOT?",
                "a": "Python integers are arbitrary precision, and ~x is defined as -x - 1: it flips infinitely many bits, including the implicit leading zeros. To emulate an 8-bit register, mask the result: ~x & 0xFF. The same applies to any operation that should stay inside a width.",
            },
            {
                "q": "What is the difference between >> and >>>?",
                "a": ">> is arithmetic for signed values: it copies the sign bit into the vacated positions. >>> (Java, JavaScript) is logical: it fills with zeros and treats the pattern as unsigned. Python has only >>, and it is arithmetic on negatives, so emulate logical with (x & MASK) >> n. In C the result for negative values is implementation-defined; C++20 defines it as arithmetic.",
            },
            {
                "q": "Why does x & -x isolate the lowest set bit?",
                "a": "In two's complement -x = ~x + 1. Flipping turns trailing zeros into ones and the lowest set bit into zero; adding one carries back to that bit and clears everything below it. ANDing with x keeps exactly that bit. For example 12 = 1100, -12 = ...0100, and 12 & -12 = 4.",
            },
            {
                "q": "How do you count set bits of a fixed-width word?",
                "a": "Kernighan's loop: while x: x &= x - 1; count += 1 - it runs once per set bit. Alternatives are bin(x).count('1'), int.bit_count() in Python 3.10+, a per-byte lookup table, or a hardware popcount. Mask negatives to the width first, because the clear-low-bit loop never reaches zero on an infinite sign extension.",
            },
        ],
        "spoken_answer": (
            "Bit manipulation is arithmetic on the binary representation, but the interesting "
            "part is the model: a fixed width and a signedness. With eight bits the unsigned "
            "range is 0 to 255, and the same patterns as two's complement run -128 to 127 because "
            "the top bit weighs minus 128. AND masks a field, OR combines, XOR toggles and cancels "
            "pairs, and shifts move bits - left drops the high bits, right copies the sign bit for "
            "negative values. Python hides the width: integers are arbitrary precision, so ~x is "
            "-x - 1 and a clear-low-bit loop on -1 never terminates; you mask to a width to model "
            "a register. That is exactly where real bugs live: extracting a nibble without masking "
            "after a signed shift, or assuming 127 + 1 is 128 in a byte. In this repo the Fenwick "
            "tree's i & -i is the cleanest use of two's complement, and the Java binary search's "
            ">>> 1 is the cleanest use of a logical shift to dodge overflow."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/advanced_dsa.py updates a Fenwick tree with i += i & -i and queries with i -= i & -i. What does that rely on?",
                "a": "The two's-complement identity -i = ~i + 1, so i & -i is the lowest set bit of i. Update adds it to climb to the next node whose range covers i; query subtracts it to peel off one range of the prefix. Both walk O(log n) nodes because each step changes one bit.",
            },
            {
                "q": "app/coach/content/coding.py's java-binary-search solution uses (lo + hi) >>> 1. Why not (lo + hi) / 2?",
                "a": "For a large array lo + hi can exceed Integer.MAX_VALUE and wrap negative; dividing a negative value by two keeps mid negative and the loop breaks. >>> treats the 32-bit pattern as unsigned and fills with zeros, so it returns floor((lo + hi) / 2) even after the wrap. The other standard fix is lo + (hi - lo) / 2. The exercise's own note says >>> 1 avoids overflow.",
            },
            {
                "q": "app/coach/content/deep_part_ah.py's Fenwick debugging case hangs on add(0, 1). Why?",
                "a": "lowbit(0) is 0 & -0 = 0, so i += i & -i never changes i and the loop never ends. The fix is 1-based indices at the boundary or an explicit guard rejecting i < 1. prefix(0) is legal and returns 0, so the guard belongs only on update. The same zero case is why the popcount loop is `while x:` - x & (x - 1) is a no-op at zero.",
            },
            {
                "q": "app/integrations/gmail.py's _pkce_pair hashes the verifier with sha256 and base64-url encodes the digest. Why is the challenge 43 characters?",
                "a": "sha256 outputs 32 bytes = 256 bits, and base64 encodes 6 bits per character, so ceil(256 / 6) = 43. The encoder emits 44 characters with one '=' pad and rstrip(b'=') removes it. Hex would be 64 characters because hex spends 4 bits per character - same bits, different encoding. PKCE needs the binary digest in a URL-safe alphabet, which is exactly base64url.",
            },
            {
                "q": "app/discovery/base.py hashes the canonical URL with sha256, and app/discovery/url_import.py keeps only [:16] hex characters for source_job_id. What does 16 hex characters mean?",
                "a": "Hex is 4 bits per character, so 16 hex characters = 64 bits. The full sha256 is 256 bits = 64 hex characters; truncating keeps ids short while retaining 64 bits, for which accidental collisions stay negligible at the scale of one deployment's listings. And base.hash_url canonicalises before hashing - lowercasing the host, dropping tracking params, trimming the path - so two spellings of the same URL hash equal.",
            },
        ],
        "exercise": (
            "Run it. Then set WIDTH = 4 and predict every line before re-running: signed(0b1000) "
            "should be -8 and MASK becomes 0b1111. Finally make rotate_left accept places=8 and "
            "places=9 - what has to change first?"
        ),
        "common_errors": [
            "Assuming Python ints overflow at 64 bits - they do not; the wrap here is an explicit mask.",
            "Forgetting that >> on a negative value is arithmetic (sign-extending).",
            "Using ~x without masking to the intended width.",
            "Extracting a field with >> but without & mask, so higher bits leak into the result.",
            "Confusing & with and, or | with or: `x & 1 == 0` parses as `x & (1 == 0)`.",
            "Combining flags with + instead of |.",
        ],
        "modifications": [
            "Set WIDTH = 16 and re-run; explain which outputs change and which stay identical.",
            "Replace the popcount loop with int.bit_count() and compare on negative inputs after masking.",
            "Make rotate_left accept any places by reducing places %= WIDTH; test 8 and 9.",
            "Pack a 4-bit version and a 4-bit count into one byte, then unpack them with shift and mask.",
        ],
        "challenge": (
            "Implement a Byte class that wraps every operation to 8 bits - add, and, or, xor, "
            "invert, shifts - displays itself as signed and unsigned, and prove by exhaustive "
            "test that its add matches the unsigned formula for all 256 x 256 pairs."
        ),
        "interview": [
            {"q": "What does 0xFFFFFFFF mean as a signed 32-bit int, and as unsigned?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does (lo + hi) / 2 overflow in binary search, and what are the fixes?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Count the set bits of an integer without bin().", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
