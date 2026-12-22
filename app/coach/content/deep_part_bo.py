"""Deep-topic blueprints, batch BO: Git internals, applied cryptography, load
balancing, React effects, performance testing and a churn project.

Six full-depth entries from the technical tracks. Each follows the
hand-written format in ``deep_topics``: the mechanism, real trade-offs, a
runnable example with its exact output, a debugging case, five answered
follow-ups, a spoken answer and a project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ops-git": {
        "depth": "full",
        "intro": (
            "In one sentence: Git stores every version of every file as a content-addressed "
            "object, and a branch is only a movable pointer into the resulting commit graph. "
            "This lesson covers the object model, how a merge finds its base, runnable code "
            "with its exact output, a review bug that let a regression through and the "
            "follow-ups an interviewer will ask."
        ),
        "what": (
            "Git is a distributed version control system built on a content-addressable object "
            "database. A blob is file content, a tree maps names to blobs and other trees, and "
            "a commit points at one tree plus zero or more parent commits and metadata. Every "
            "object is named by the hash of its content, so identical content is stored once "
            "and any change produces a new id. A branch such as main is a ref: a file holding "
            "one commit id. HEAD points at the current branch or directly at a commit. The "
            "index (staging area) is a prepared tree; the working tree is what you edit."
        ),
        "why": (
            "Branching is cheap because a branch is a 41-byte file, not a copy of the code. "
            "History is verifiable because ids are derived from content: a changed commit "
            "cannot keep its old id. Every clone is a full backup with the same graph, so "
            "operations are local and fast. The graph enables merge, rebase, cherry-pick, "
            "bisect and reflog recovery. Understanding the model turns scary commands into "
            "predictable pointer moves instead of magic."
        ),
        "where": [
            "Day-to-day development: branch, commit, review, merge",
            "Release engineering: tags, hotfix branches, cherry-picks",
            "CI: fetching a pull request's merge commit or comparing against its merge base",
            "Incident response: bisect to the first bad commit, revert a bad deploy",
            "Secret-leak response: auditing history before rewriting it",
            "Configuration and content repositories that are deployed straight from Git",
        ],
        "how": [
            "hash-object: id = sha1('blob <length>\\0' + content); the type and length header make different objects hash differently.",
            "Write-tree: snapshot the index into a tree object; subtrees are stored recursively.",
            "Commit: write a commit object with the tree id, parent ids, author, committer and message; then move the branch ref to it.",
            "Branch: create a ref at a commit; checkout moves HEAD and updates the working tree.",
            "Merge: find the merge base (the best common ancestor), compare base/ours/theirs, and auto-merge files changed on only one side.",
            "Conflict: both sides changed the same region differently; Git writes markers and pauses the merge for a human decision.",
            "Rebase: replay commits one by one onto a new base; each replay creates a new commit id.",
            "Reflog: every ref move is logged, so a reset or deleted branch is recoverable until garbage collection.",
        ],
        "tradeoffs": [
            "Merge vs rebase: merge preserves the real history and is safe on shared branches; rebase gives a linear readable history but rewrites ids, so never rebase commits others already have.",
            "Many small commits vs squash: small commits aid bisect and review; a squashed commit keeps main readable. Squash on merge, keep detail in the PR.",
            "Snapshot vs diff storage: snapshots make checkout and branching simple, but large binaries bloat history; use Git LFS or keep generated artefacts out.",
            "Monorepo vs many repos: a monorepo makes atomic cross-project changes easy but clones and CI get big; many repos keep boundaries clean but versioning across them gets hard.",
            "Force-push vs revert: force-push rewrites shared history and can lose work; revert adds an honest inverse commit and is safe on main.",
            "SHA-1 vs SHA-256: SHA-1 is collision-broken in theory, and Git has hardened against known attacks; SHA-256 repos exist but interoperability is still uneven.",
        ],
        "architecture": [
            "object database: blobs, trees, commits, tags, stored by content hash (often packed and delta-compressed)",
            "refs: branches, tags, remotes and HEAD, each a pointer to a commit",
            "index: the staged tree, plus conflict stages during a merge",
            "working tree: the checked-out files you edit",
            "remotes: other repositories plus remote-tracking refs such as origin/main",
            "reflog and garbage collection: recovery window before unreachable objects are pruned",
        ],
        "worked_example": (
            "The demo builds one root commit and two branches from it. Both branches changed "
            "readme.md, while only the feature branch changed app.py. Walking ancestors from "
            "both tips finds the root as the merge base. A three-way merge compares each file "
            "against that base: app.py changed on one side only, so it is taken cleanly; "
            "readme.md changed on both sides to different values, so it is a conflict and the "
            "merged tree contains markers instead of silently picking a winner. Hashes show "
            "that identical content maps to the same id and changed content does not."
        ),
        "skeleton": """import hashlib


def hash_object(kind, data):
    # TODO: hash the type, length and content together
    ...


class Repo:
    def __init__(self):
        # TODO: store commits by id
        ...

    def commit(self, files, parents=(), message=""):
        # TODO: build a stable payload, hash it, store parents and tree
        ...


def merge_base(repo, a, b):
    # TODO: walk ancestors of both commits and return the closest common one
    ...


def merge3(base, ours, theirs):
    # TODO: per file: unchanged, one side changed, or conflict
    ...
""",
        "implementation": """import hashlib


def hash_object(kind, data):
    header = f"{kind} {len(data)}\\0".encode()
    return hashlib.sha1(header + data).hexdigest()


class Repo:
    def __init__(self):
        self.commits = {}

    def commit(self, files, parents=(), message=""):
        tree = tuple(sorted(files.items()))
        payload = repr((tuple(parents), tree, message)).encode()
        oid = hash_object("commit", payload)
        self.commits[oid] = {"parents": tuple(parents), "tree": dict(tree), "message": message}
        return oid


def distances(repo, start):
    dist = {start: 0}
    frontier = [start]
    while frontier:
        nxt = []
        for commit in frontier:
            for parent in repo.commits[commit]["parents"]:
                if parent not in dist:
                    dist[parent] = dist[commit] + 1
                    nxt.append(parent)
        frontier = nxt
    return dist


def merge_base(repo, a, b):
    da, db = distances(repo, a), distances(repo, b)
    common = set(da) & set(db)
    return min(common, key=lambda c: (max(da[c], db[c]), da[c] + db[c], c))


def merge3(base, ours, theirs):
    merged, conflicts = {}, []
    for path in sorted(set(base) | set(ours) | set(theirs)):
        b, o, t = base.get(path), ours.get(path), theirs.get(path)
        if o == t:
            if o is not None:
                merged[path] = o
        elif o == b:
            if t is not None:
                merged[path] = t
        elif t == b:
            merged[path] = o
        else:
            conflicts.append(path)
            merged[path] = f"<<<<<<< ours: {o} ======= theirs: {t} >>>>>>>"
    return merged, conflicts


repo = Repo()
root = repo.commit({"readme.md": "v1", "app.py": "print(1)"}, message="root")
main = repo.commit({"readme.md": "v2", "app.py": "print(1)"}, [root], "main edit")
feature = repo.commit({"readme.md": "v3", "app.py": "print(2)"}, [root], "feature edit")

print("same content, same id:", hash_object("blob", b"hello") == hash_object("blob", b"hello"))
print("changed content, changed id:", hash_object("blob", b"hello") != hash_object("blob", b"hello!"))
print("merge-base is root:", merge_base(repo, main, feature) == root)
merged, conflicts = merge3(repo.commits[root]["tree"], repo.commits[main]["tree"], repo.commits[feature]["tree"])
print("clean file app.py:", merged["app.py"])
print("conflicts:", conflicts)
print("merged readme:", merged["readme.md"])
print("short ids:", root[:7], main[:7], feature[:7])""",
        "line_notes": [
            "The header 'blob <length>\\0' makes the hash depend on the object type and size, not only the bytes - a tree and a blob with the same payload cannot share an id.",
            "sha1 is used here for a short, readable demo. Git's newer SHA-256 repositories use the same idea with a different hash.",
            "A commit's payload includes the parent ids, so amending a parent changes every descendant id - that is why rebase rewrites history.",
            "distances is a breadth-first walk from one commit; its dict is the shortest path to every ancestor.",
            "merge_base intersects the two ancestor sets and prefers the commit with the smallest maximum distance - the closest common ancestor, not just any shared one.",
            "merge3 compares each file with the base: if both sides agree, keep it; if only one side moved, take that side; otherwise it is a real conflict.",
            "Deletion is represented by None: one side deleting a file the other did not touch is a clean delete, but delete-vs-edit conflicts.",
            "The conflict marker embeds both values so a human can resolve it - the tool never guesses.",
        ],
        "expected_output": """same content, same id: True
changed content, changed id: True
merge-base is root: True
clean file app.py: print(2)
conflicts: ['readme.md']
merged readme: <<<<<<< ours: v2 ======= theirs: v3 >>>>>>>
short ids: 751763f 988ee18 3b2d3d7""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A reviewer approved a pull request after reading `git diff main..feature` and "
            "concluded that only two files changed. After the merge, a third file regressed. "
            "Two-dot compares the two tips directly; three-dot compares the feature tip with "
            "the merge base, which is what a PR actually contains. The two-dot view also showed "
            "main's newer commits inverted, hiding the file that feature had changed. Reproduce "
            "with `git merge-base main feature`, then compare `git diff --stat main..feature` "
            "with `git diff --stat main...feature`, and read the graph with `git log --graph "
            "--oneline --all --decorate`. A second common failure happens during the conflict "
            "resolution itself: `git checkout --ours readme.md` keeps the current branch's copy "
            "and silently drops the other side, and the merge commit looks clean. Check with "
            "`git log --merge -p`, rerun the tests, and prefer resolving by hand over taking a "
            "whole side. For a leaked secret the order matters even more: deleting the file in a "
            "later commit leaves it in history, so rotate the credential first, then rewrite "
            "history as docs/SECURITY.md describes, then force-push with `--force-with-lease` "
            "and tell every clone holder to re-clone. Diagnose before rewriting: `git log --all "
            "--oneline -- .env` and `git grep <pattern> $(git rev-list --all)` show exactly how "
            "far the secret spread."
        ),
        "followups": [
            {
                "q": "What is a commit, really?",
                "a": "A commit is an immutable object containing a tree id (the full snapshot), zero or more parent ids, author and committer metadata, and a message. It is not a diff, although tools display it as one by comparing with its parent. Its id is the hash of that payload, so any edit - including changing a parent - creates a new commit. Branches are just refs pointing at commits.",
            },
            {
                "q": "When do you merge and when do you rebase?",
                "a": "Merge when the branch is shared or already pushed: it preserves what really happened and never rewrites ids. Rebase local, unpushed work onto a fresh main to keep a linear history and resolve conflicts one commit at a time. The rule is about other people, not aesthetics: never rebase commits someone else may have based work on. A common policy is rebase locally, then merge with --no-ff or squash on the shared branch.",
            },
            {
                "q": "How does Git decide that a merge is conflicted?",
                "a": "It finds the merge base, then does a three-way comparison per file region. If only one side differs from the base, that side wins automatically. If both sides differ from the base in the same region - or one deletes and the other edits, or both add the same path with different content - Git writes conflict markers and stops. Non-overlapping hunks in the same file usually merge cleanly, which is why two people can edit one file without conflict.",
            },
            {
                "q": "How do you recover from a bad reset or a deleted branch?",
                "a": "The reflog records every ref movement for about 90 days: `git reflog` finds the old commit id, then `git branch rescue <id>` or `git reset --hard <id>`. `git fsck --lost-found` finds dangling commits that no ref reaches. If the work was never committed, Git cannot help - that is what editors and backups are for. Check `git stash list` and ORIG_HEAD too.",
            },
            {
                "q": "Why is a secret still exposed after you delete it in a new commit?",
                "a": "History keeps the old commit, and every clone, fork, CI cache and pull-request ref may keep a copy. Deleting the file only changes the tip. The credential must be rotated first, then history rewritten with filter-repo or BFG, then the rewritten refs force-pushed with lease, and collaborators must re-clone. Assume the secret was already public from the moment it was pushed.",
            },
        ],
        "spoken_answer": (
            "Git is a content-addressed object database plus refs. A blob is file content, a "
            "tree maps names to blobs, and a commit points at a tree and its parents; the id is "
            "the hash of the content, so history is tamper-evident and every clone is a full "
            "backup. A branch is a movable pointer, which is why branching is cheap. Merge finds "
            "the best common ancestor, the merge base, and does a three-way comparison: changes "
            "on one side only apply cleanly, changes on both sides to the same region conflict. "
            "Rebase replays commits onto a new base and rewrites their ids, so it is for local "
            "work only. The reflog makes most mistakes recoverable. And because history is "
            "permanent, a leaked secret needs rotation first, then a history rewrite."
        ),
        "project_drill": [
            {
                "q": ".gitignore keeps *.db, /documents/, *.pdf and *.docx out of Git, but docs/screenshots/*.png is deliberately tracked. What is the reasoning, and what does .gitignore not protect against?",
                "a": "Runtime state and generated documents can contain personal data - job applications, resumes, cookies - so they stay out of history; screenshots are curated documentation of the UI and are intentionally committed. But .gitignore only stops untracked files from being added: `git add -f` overrides it, an already tracked file stays tracked after being ignored, and it is not a security boundary for a secret that was once committed. The real protections are keeping data outside the repo (README line 394 says runtime state lives in %LOCALAPPDATA%\\job-agent) and rotating anything that leaks.",
            },
            {
                "q": "README.md tells users to clone https://github.com/Madhavan0409/job-agent.git, and app/config.py defaults the data directory to %LOCALAPPDATA%. Why keep state outside the clone instead of just gitignoring it?",
                "a": "Gitignored state is still inside the working tree: one `git add -A` before .gitignore is updated, one archive of the folder, or one OneDrive sync and it moves around. Keeping the SQLite database, generated PDFs and browser profiles in a separate data directory makes the repository a pure code artefact and makes backup, deletion and permission rules independent of Git. It also prevents the database from being locked or synced while the app runs.",
            },
            {
                "q": "docs/SECURITY.md says: if a secret is committed, rotate it first, then rewrite history. Why is that order non-negotiable?",
                "a": "Rewriting history only changes your copies of the commits. The secret was already readable by anyone who fetched, forked, cached a CI checkout or scraped the remote. If you rewrite first, the credential stays valid the whole time and the rewrite gives false comfort. Rotating first makes the leaked value worthless; then the rewrite removes it from future clones. You also need `--force-with-lease`, coordination with collaborators, and a note that forks and caches may still hold the old object.",
            },
            {
                "q": "deep_topics.py merges every deep_part_*.py with DEEP_BLUEPRINTS.update(...). What can go wrong when two batches are merged, and what check would you add?",
                "a": "The update is silent last-wins: if two part files define the same slug, the later filename wins with no error, and a merge conflict resolved by keeping both entries can quietly delete one topic's content. The current tests iterate the merged dict, so they cannot see the duplicate. A cheap guard is to make each part expose its own dict and assert pairwise disjoint keys before updating, or to record the source file per slug and fail on a second definition. Running the aggregator in CI after a merge is what catches it.",
            },
            {
                "q": "The repository is checked out on feature/combined-agent with a clean working tree. How do you establish exactly what this branch adds before merging it?",
                "a": "`git merge-base main HEAD` gives the fork point. `git log --oneline main..HEAD` lists only commits unique to the branch, and `git diff main...HEAD` shows the net change against the merge base - the three-dot form, unlike `main..HEAD`, which compares the tips directly and shows main's newer work inverted. `git status` proves nothing outstanding, and `git log --graph --decorate --all` shows whether the branch already contains main. Running the test suite on the branch, not just on the merge result, is the last check.",
            },
        ],
        "exercise": (
            "Run the code, then add a third branch that deletes readme.md while feature edits "
            "it, and explain why the merge reports a conflict instead of a clean delete. Then "
            "change merge_base to return any common ancestor instead of the closest one and "
            "show which of the demo's results stop being true."
        ),
        "common_errors": [
            "Committing .env, tokens, databases or generated documents",
            "Rebasing or force-pushing a shared branch",
            "Resolving a conflict by taking one whole side and dropping the other",
            "Merging without running the tests on the merged result",
            "Using git add . and staging unrelated files",
            "Assuming deleting a secret in a new commit removes it from history",
            "Treating the reflog as permanent - it is pruned",
            "Editing a commit message with amend after it was pushed",
        ],
        "modifications": [
            "Add a branch that deletes a file the other side edited and print the conflict stage for that path.",
            "Make the merge base function prefer the nearest ancestor and test it on a criss-cross history where two bases tie.",
            "Add an octopus merge (three parents) and show why pairwise merging is simpler to reason about.",
            "Store a commit's diff as well as its snapshot and compare memory use for long histories.",
        ],
        "challenge": (
            "Implement `git log --oneline --graph` for your mini repo: a topological walk from "
            "a set of tips that prints each commit once, marks branch tips, and draws a simple "
            "graph for merges. Then implement a rebase that replays a chain of commits onto a "
            "new base and prints how every id changed."
        ),
        "interview": [
            {"q": "Explain what happens internally when you run git commit.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Merge versus rebase: how do you choose?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you recover a deleted branch?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "What is a merge conflict and how do you resolve one safely?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sec-crypto": {
        "depth": "full",
        "intro": (
            "In one sentence: applied cryptography is choosing the primitive that matches the "
            "goal - hash for integrity, MAC for authenticity, AEAD for confidential and "
            "authenticated data, a slow salted KDF for passwords - and then managing keys and "
            "nonces correctly. This lesson covers those choices, runnable code with its exact "
            "output, a real key-management bug and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Cryptography gives a small set of guarantees that are easy to mix up. A hash "
            "(SHA-256) is a one-way fingerprint: integrity only, no key, no secrecy. A MAC "
            "(HMAC-SHA256) is a keyed fingerprint: integrity plus authenticity between parties "
            "sharing a key. A digital signature gives authenticity with a public verification "
            "key. Encryption gives confidentiality, and an AEAD cipher (AES-GCM, "
            "ChaCha20-Poly1305) gives confidentiality plus integrity in one operation. A "
            "password KDF (Argon2id, scrypt, bcrypt, PBKDF2) is deliberately slow and salted, "
            "because passwords are low-entropy guesses. Randomness comes from "
            "secrets/os.urandom, never from random for anything security-relevant."
        ),
        "why": (
            "Attackers rarely break the cipher. They find an unsalted fast hash of a password, "
            "a MAC compared with ==, a reused GCM nonce, a secret in Git, encryption without "
            "authentication, or a home-made scheme that looked clever. Knowing which guarantee "
            "each primitive gives prevents the classic mistakes: using a hash as a MAC, using "
            "encryption as authentication, or using a general hash for passwords. The goal is "
            "not to invent cryptography; it is to select the right standard construction and "
            "then handle keys, nonces, rotation and storage correctly."
        ),
        "where": [
            "Password storage and login verification",
            "Session cookies, API keys and signed tokens",
            "OAuth refresh tokens at rest, such as the Gmail token in this project",
            "Signed webhooks and request authentication between services",
            "TLS, which is how most of this is used in practice",
            "File and disk encryption, backups and secrets managers",
        ],
        "how": [
            "State the goal first: integrity, authenticity, confidentiality, password verification or key agreement.",
            "Passwords: generate a per-user random salt, use Argon2id (or scrypt/bcrypt) with a tuned cost, store algorithm, parameters, salt and digest together.",
            "Tokens: either 32 random bytes stored hashed server-side, or an HMAC over session-bound data with a server key; verify with compare_digest.",
            "Encryption: use an AEAD with a unique nonce per key, authenticate associated context (user id, purpose), and never reuse a nonce with the same key.",
            "Keys: load from the environment or a secrets manager, one key per purpose, rotate on a schedule or on suspicion, and fail closed on a placeholder default.",
            "Randomness: secrets.token_bytes or os.urandom for salts, nonces, ids and keys.",
            "Compare: hmac.compare_digest for every secret-dependent comparison, never ==.",
            "At rest: minimise what you keep, restrict file permissions, rely on OS-level encryption for the disk, and test the failure paths (wrong password, tampered tag, missing key).",
        ],
        "tradeoffs": [
            "PBKDF2 vs Argon2id: PBKDF2 is everywhere in the standard library, but Argon2id also resists GPU and memory-time trade-offs; use Argon2id unless you are constrained.",
            "HMAC vs signature: HMAC is small and fast but the verifier holds the signing key; a signature lets others verify without being able to forge, at the cost of key management and size.",
            "Opaque random tokens vs signed tokens: opaque tokens need a lookup store but are revocable instantly; signed tokens are stateless but cannot be revoked before expiry without a denylist.",
            "AEAD vs encrypt-then-MAC: AEAD is one standard construction with nonce rules; encrypt-then-MAC composes a cipher and a MAC but is easy to get subtly wrong.",
            "Longer password hashing costs vs login latency and DoS: the same cost that slows attackers also burns your CPU under a flood, so rate-limit.",
            "Token lifetime vs exposure: short-lived tokens limit damage but force refresh flows; long-lived ones are convenient until a backup leaks.",
        ],
        "architecture": [
            "client: TLS, then sends a credential once; the server never logs it",
            "app: picks the primitive per purpose - KDF for passwords, HMAC/AEAD for tokens",
            "key source: environment or secret manager, never a committed default",
            "at-rest store: OS user profile with ACLs plus optional disk encryption; a token file with restrictive permissions",
            "rotation: key ids in the data, old keys accepted for verification during a window",
            "tests: known-answer vectors, tamper cases and wrong-key cases",
        ],
        "worked_example": (
            "The demo hashes the same password 'hunter2' with two different salts and gets two "
            "different digests, so a precomputed table cannot cover both. The correct password "
            "verifies through constant-time compare; a wrong one does not. The unsalted SHA-256 "
            "digest is then matched from a tiny wordlist, which is exactly what happens to a "
            "leaked rainbow-table database. HMAC over a transfer message validates, fails after "
            "the amount is changed and fails under the wrong key. Finally a toy stream cipher "
            "shows that flipping ciphertext bits flips plaintext bits predictably: role=guest "
            "becomes role=admin without the key. The HMAC over the ciphertext rejects that "
            "tampered ciphertext, which is why encryption alone is not enough."
        ),
        "skeleton": """import hashlib
import hmac


def pbkdf2(password, salt, iterations=50_000):
    # TODO: derive a slow, salted digest
    ...


def sign(key, message):
    # TODO: keyed hash, not a plain hash
    ...


def verify(key, message, tag):
    # TODO: recompute and compare in constant time
    ...


def xor_stream(data, key):
    # TODO: teaching-only keystream so we can show malleability
    ...
""",
        "implementation": """import hashlib
import hmac


def pbkdf2(password, salt, iterations=50_000):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, iterations).hex()


def sha256(text):
    return hashlib.sha256(text.encode()).hexdigest()


def sign(key, message):
    return hmac.new(key, message, hashlib.sha256).hexdigest()


def verify(key, message, tag):
    return hmac.compare_digest(sign(key, message), tag)


def xor_stream(data, key):
    # Teaching only: a real system uses AES-GCM or ChaCha20-Poly1305.
    out = bytearray()
    for offset in range(0, len(data), 32):
        block = hashlib.sha256(key + offset.to_bytes(4, "big")).digest()
        for i, byte in enumerate(data[offset:offset + 32]):
            out.append(byte ^ block[i])
    return bytes(out)


alice = pbkdf2("hunter2", b"alice-salt")
bob = pbkdf2("hunter2", b"bob-salt")
print("same password, different salt:", alice != bob)
print("correct password verifies:", hmac.compare_digest(alice, pbkdf2("hunter2", b"alice-salt")))
print("wrong password verifies:", hmac.compare_digest(alice, pbkdf2("hunter3", b"alice-salt")))

leaked = sha256("hunter2")
cracked = next(p for p in ["password", "hunter2", "letmein"] if sha256(p) == leaked)
print("unsalted sha256 cracked from a wordlist:", cracked)

key = b"server-signing-key"
message = b"transfer 100 to alice"
tag = sign(key, message)
print("valid tag:", verify(key, message, tag))
print("tampered message:", verify(key, b"transfer 900 to alice", tag))
print("wrong key:", verify(b"other-key", message, tag))

stream_key = b"stream-key"
plain = b"role=guest"
cipher = xor_stream(plain, stream_key)
target = b"role=admin"
flipped = bytes(c ^ p ^ t for c, p, t in zip(cipher, plain, target))
print("attacker turns role=guest into:", xor_stream(flipped, stream_key).decode())
print("tag on tampered ciphertext:", verify(key, flipped, sign(key, cipher)))""",
        "line_notes": [
            "pbkdf2_hmac is deliberately slow: the iteration count is the cost knob, and a per-user salt makes identical passwords hash differently.",
            "A salt is not secret; it only defeats precomputation and cross-user comparison. A pepper is a secret added on top and stored elsewhere.",
            "compare_digest compares without an early exit, so response timing does not reveal how many leading bytes matched.",
            "The unsalted SHA-256 line is the anti-pattern: fast hashes are exactly what a wordlist or GPU attack wants.",
            "hmac.new is a keyed MAC. sha256(secret + message) is not a MAC - length extension breaks it.",
            "xor_stream is a teaching cipher, not encryption you may ship: no nonce, no authentication, keystream from a hash.",
            "Flipping ciphertext bits flips the corresponding plaintext bits because XOR is linear; the attacker does not need the key.",
            "The final HMAC over the ciphertext is the authentication layer that rejects the tampered message.",
        ],
        "expected_output": """same password, different salt: True
correct password verifies: True
wrong password verifies: False
unsalted sha256 cracked from a wordlist: hunter2
valid tag: True
tampered message: False
wrong key: False
attacker turns role=guest into: role=admin
tag on tampered ciphertext: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A staging deployment signed session tokens with the default "
            "APP_SECRET_KEY value 'change-me-in-your-own-env' because the environment variable "
            "was never set, so anyone who read the public source could forge a token for any "
            "session. Diagnose without printing the secret: log a key fingerprint (the first 8 "
            "hex chars of its SHA-256), assert at startup that the key is not the default and is "
            "at least 32 random bytes, and grep .env, the CI configuration and the deployment "
            "manifest for where it should come from. Rotate the key, invalidate all sessions, "
            "and make startup fail closed. A second bug hides in the same code: a developer "
            "'simplified' HMAC to sha256(secret + message). That is vulnerable to length "
            "extension - an attacker who knows a tag for one message can compute a valid tag "
            "for message + padding + extra without the secret - so the fix is HMAC, not a bigger "
            "hash. Finally inspect the token file at rest: app/integrations/gmail.py writes JSON "
            "in plaintext and calls chmod(0o600), which is mostly a no-op on Windows, so the real "
            "control is the user-profile ACL plus disk encryption; a backup or OneDrive sync can "
            "copy it elsewhere. Prefer the OS credential store or an encrypted file, keep the "
            "lifetime short, and always support revocation."
        ),
        "followups": [
            {
                "q": "Hashing, encryption and a MAC - what goal does each solve?",
                "a": "A hash gives integrity (and is one-way, unkeyed): anyone can recompute it. A MAC gives integrity plus authenticity between parties sharing a key: only a key holder can produce it. Encryption gives confidentiality: without the key the plaintext is unreadable. They compose: AEAD encrypts and authenticates, and a password KDF is a slow hash used for verification, not encryption. Using one for another's job - a hash as a MAC, encryption as authentication - is the classic bug.",
            },
            {
                "q": "Why not use SHA-256 for passwords?",
                "a": "Because it is fast by design, and fast is exactly what an attacker wants. A GPU tries billions of SHA-256 guesses per second, so an 8-character password falls quickly; a leaked unsalted digest is also crackable with precomputed tables. A password KDF like Argon2id is deliberately slow and memory-hard, with a per-user salt and tunable cost. Even then, rate-limit login and encourage passphrases - the KDF buys time, not immunity.",
            },
            {
                "q": "What is the difference between a salt and a pepper?",
                "a": "A salt is a unique, non-secret random value stored next to each hash; it stops precomputation and hides that two users share a password. A pepper is a single secret value kept outside the database - in an HSM, environment or key store - mixed in during hashing. If the database leaks but not the pepper, cracking gets much harder. Peppers need rotation strategy and can break verification if lost, so they complement a salt rather than replace it.",
            },
            {
                "q": "What goes wrong if a GCM nonce is reused with the same key?",
                "a": "GCM's confidentiality and integrity both collapse: XOR of two ciphertexts equals XOR of the two plaintexts, so an attacker learns relationships and can recover plaintext; the authentication key can also be recovered, enabling forged messages. Nonces must be unique per key - a counter or random 96-bit value - and keys must be rotated before the counter wraps. If you cannot guarantee uniqueness, use a random nonce with enough margin or a misuse-resistant construction like AES-GCM-SIV.",
            },
            {
                "q": "Why hmac.compare_digest instead of ==?",
                "a": "== on strings or bytes usually exits at the first differing byte, so the time it takes leaks how long a matching prefix is. An attacker who can measure many attempts can recover a token byte by byte. compare_digest runs in time that depends only on the length, not the content. It is a small change that closes a real side channel; it does not help if the comparison result is itself logged or the token is exposed elsewhere.",
            },
        ],
        "spoken_answer": (
            "Applied cryptography starts with the goal, not the algorithm. For password "
            "verification I use a slow salted KDF - Argon2id if available - and compare in "
            "constant time. For integrity and authenticity between services I use HMAC, or a "
            "signature when the verifier must not be able to forge. For confidentiality plus "
            "integrity I use an AEAD with a unique nonce per key. Randomness comes from the OS, "
            "keys come from the environment or a secret manager, and a placeholder key must fail "
            "closed. The failure modes I look for are fast unsalted hashes, hash-as-MAC, "
            "encryption without authentication, nonce reuse, == on secrets, and keys committed "
            "to Git - rotation first if that happens, then history rewrite."
        ),
        "project_drill": [
            {
                "q": "app/config.py defaults secret_key to 'change-me-in-your-own-env' and reads APP_SECRET_KEY at line 151. What does that default enable, and what should the app do about it?",
                "a": "Any deployment that forgets the environment variable shares a publicly known key, so tokens, CSRF values or signed state can be forged across all such deployments. The app should fail closed at startup in production when the value is the default or shorter than 32 random bytes, print a fingerprint rather than the key, and document rotation. docs/SECURITY.md already says the setup script generates a random secret; the missing piece is enforcement, because a default that silently works is a default that will be used.",
            },
            {
                "q": "app/api/main.py line 78 compares the remote-UI token with secrets.compare_digest. Why that function, and what is still weak about taking the token from the query string?",
                "a": "compare_digest avoids leaking the matching prefix through timing, which is the right primitive for a secret comparison. The query string is the weak part: URLs land in browser history, proxy logs, Referer headers and screenshots. The code sets an HttpOnly, SameSite=Lax cookie after a query-token request, which is better for subsequent calls, but the first token still travelled in the URL. A header or a short-lived one-time exchange would be cleaner; at minimum, never log the query string and keep the token out of shared links.",
            },
            {
                "q": "app/integrations/gmail.py writes the OAuth token as plaintext JSON and chmods it to 0o600. What is that chmod worth on Windows, and what actually protects the file?",
                "a": "Almost nothing: Windows does not honour POSIX mode bits, and the code catches OSError for exactly that reason. The real protection is the ACL of the user profile plus full-disk encryption, and the token lifetime/revocation at Google. The token file lives under %LOCALAPPDATA%\\job-agent, outside Git and the database (app/db/models.py notes it is never stored in the table), which is good. Stronger options: the Windows credential store, DPAPI, or encrypting the file with a key from the environment; plus short-lived access tokens and a visible revoke path.",
            },
            {
                "q": "tests/conftest.py sets APP_SECRET_KEY to 'test-secret'. Is that a problem?",
                "a": "No, and it is intentional: tests need deterministic values and must never touch real credentials. The risk is copying that value into anything deployed, or writing tests that depend on the exact secret instead of behaviour. It also means tests will not catch 'default key is accepted' unless you add an explicit test that startup rejects a placeholder. Keep test secrets clearly fake and never reuse them in staging or production.",
            },
            {
                "q": "docs/SECURITY.md says to rotate a leaked secret before rewriting history, and app/db/models.py says the OAuth token stays out of the database. Why does storage location matter for incident response?",
                "a": "A database is copied by backups, SQL dumps and analytics exports far more often than a single file in the user profile, so a token in a table spreads to every backup. Keeping it in one file with one owner narrows the blast radius and makes deletion and revocation simple. Rotation order matters because a rewrite only cleans your copies: the credential must be dead everywhere first. After rotation, delete the local token, revoke it at the provider, then clean history if it was ever committed.",
            },
        ],
        "exercise": (
            "Run the code, then replace pbkdf2 with plain sha256 and show that the two users "
            "now have identical digests and that the wordlist cracks both. Change the HMAC key "
            "and explain which checks fail. Finally add a context string such as 'transfer' to "
            "the signed message and show that a tag for a transfer no longer validates for a "
            "different action with the same amount."
        ),
        "common_errors": [
            "Using SHA-256 or MD5 for password storage",
            "Reusing a salt or using no salt at all",
            "Using a plain hash as a MAC (sha256(secret + message))",
            "Comparing secrets with ==",
            "Reusing a nonce with the same AEAD key",
            "Using random.randint or random.random for tokens",
            "Shipping a placeholder or hard-coded key",
            "Encrypting without authenticating, or authenticating ciphertext with a different key context",
            "Rolling your own cipher or protocol instead of using a standard library",
        ],
        "modifications": [
            "Add a pepper from an environment-like constant and show it changes verification when missing.",
            "Replace the toy stream cipher with encrypt-then-MAC (stream + HMAC) and test tampering on both parts.",
            "Add key rotation: sign with key-2 while still verifying key-1, and print which tokens pass.",
            "Time the KDF at two iteration counts with time.perf_counter and relate the result to login latency and attacker cost.",
        ],
        "challenge": (
            "Build a small token service: issue an opaque random token and store only its "
            "HMAC in a dict; verify in constant time; support expiry and revocation; rotate the "
            "server key while old tokens remain valid for a grace window. Then write the test "
            "matrix - valid, expired, revoked, tampered, wrong key - and explain which layer "
            "catches each case."
        ),
        "interview": [
            {"q": "How do you store user passwords?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between hashing, encryption and a MAC?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What happens if you reuse a GCM nonce?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How do you manage and rotate application secrets?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Why is constant-time comparison important?", "company": "PayPal", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-load-balancing": {
        "depth": "full",
        "intro": (
            "In one sentence: a load balancer turns one server into a pool by choosing a backend "
            "for every request, and the interesting part is what it does when a backend is slow, "
            "full or dead. This lesson covers the algorithms, health checks, consistent hashing, "
            "runnable simulation code with its exact output, a real multi-worker bug and the "
            "follow-ups an interviewer will ask."
        ),
        "what": (
            "Load balancing is the distribution of requests or work across several replicas so "
            "that no single one is a bottleneck or a single point of failure. The balancer sees a "
            "virtual address - DNS, an anycast IP, a proxy - and forwards each connection or "
            "request to a healthy backend. Layer 4 balances TCP flows without reading the "
            "payload; layer 7 parses HTTP and can route by path, host or header, terminate TLS "
            "and retry. The choice algorithm, the health-check policy and the affinity rule are "
            "the design. In front of stateful services, the hard part is not spreading requests; "
            "it is keeping shared state consistent across the replicas."
        ),
        "why": (
            "One process has one CPU budget, one failure domain and one deploy window. A pool "
            "gives horizontal throughput, removes single points of failure, enables rolling "
            "deploys and lets you scale by adding replicas. It also introduces new problems: "
            "where sessions live, how retries amplify load, how a slow backend is detected, and "
            "how in-process state - locks, caches, counters - behaves when there are suddenly "
            "several copies. Understanding the algorithms makes those failures predictable "
            "instead of mysterious."
        ),
        "where": [
            "HTTP APIs behind nginx, HAProxy, Envoy or a cloud load balancer",
            "Database read replicas and connection poolers",
            "Queue consumers competing for messages",
            "Cache clusters, where consistent hashing decides key ownership",
            "gRPC and internal service meshes",
            "Multi-region traffic management with DNS or anycast",
        ],
        "how": [
            "A client resolves a name or connects to a virtual IP; the balancer accepts the connection.",
            "The balancer picks a healthy backend: round robin, weighted, least connections, least response time, or a hash of a key.",
            "Health checks remove bad backends: active probes such as GET /health, and passive ejection on errors or timeouts.",
            "Affinity: hash the client or session key when a backend holds per-user state; prefer stateless services plus a shared store.",
            "Retries and timeouts: cap attempts, use a budget, and retry only idempotent requests or you will duplicate side effects.",
            "Draining: stop sending new requests to a backend, wait for in-flight work, then remove it - the basis of zero-downtime deploys.",
            "Observability: per-backend request rate, error rate, latency percentiles and in-flight count; alert on imbalance, not only on total errors.",
            "For stateful tiers: one writer or consensus for writes, read replicas for reads, and a pooler so connections do not overwhelm the database.",
        ],
        "tradeoffs": [
            "Round robin vs least connections: RR is trivial and fine for uniform, short requests; least connections adapts to slow requests but needs shared counters and can herd on ties.",
            "Sticky sessions vs stateless: stickiness avoids a session store but concentrates load, breaks on restart and complicates draining; stateless with shared state scales better.",
            "Modulo hashing vs consistent hashing: modulo is one line but remaps nearly every key when N changes; a ring moves only about 1/N.",
            "L4 vs L7: L4 is fast and protocol-agnostic but cannot route by path or retry a request; L7 is flexible but terminates connections and costs more.",
            "Client-side vs server-side balancing: client-side avoids one hop and spreads load well but pushes policy into every client; a central balancer is easier to control.",
            "Retries vs overload: retries hide transient failures but multiply traffic exactly when the system is already struggling; use budgets and jitter.",
            "Managed vs self-hosted: managed removes ops work and adds cost, vendor limits and less control over health-check semantics.",
        ],
        "architecture": [
            "DNS / anycast VIP -> highly available balancer pair (active-passive or active-active)",
            "balancer -> backend pool, with health checks and connection draining",
            "backends -> shared datastore (one writer, read replicas) and shared cache/session store",
            "observability: per-backend metrics, traces, and load-generator data",
            "control plane: pool membership, weights, draining and rollout",
        ],
        "worked_example": (
            "The simulation sends six requests at three servers: one expensive request of cost "
            "5, then five cheap ones of cost 1. Round robin assigns by position, so the heavy "
            "request and a later cheap one land on the same server while others are idle - "
            "makespan 6, counts 2/2/2. Least loaded sends each request to the server that frees "
            "up first - makespan 5, counts 1/3/2 - because it keeps the heavy server busy and "
            "piles cheap work onto the idle ones. For key ownership, adding a fourth node to a "
            "modulo scheme moves 9 of 12 keys (almost everything, invalidating caches); adding "
            "it to a consistent-hash ring moves only 3 of 12."
        ),
        "skeleton": """import hashlib
from bisect import bisect_right


def simulate(costs, servers, strategy):
    # TODO: track when each server frees up; assign each cost
    ...


def point(text):
    # TODO: hash a string to an integer
    ...


class Ring:
    # TODO: virtual nodes, sorted points, clockwise lookup with wraparound
    ...
""",
        "implementation": """import hashlib
from bisect import bisect_right


def simulate(costs, servers, strategy):
    free = {s: 0 for s in servers}
    served = {s: 0 for s in servers}
    for i, cost in enumerate(costs):
        if strategy == "round_robin":
            server = servers[i % len(servers)]
        else:
            server = min(servers, key=lambda name: (free[name], name))
        free[server] += cost
        served[server] += 1
    return max(free.values()), served


costs = [5] + [1] * 5
servers = ["a", "b", "c"]
rr_makespan, rr_served = simulate(costs, servers, "round_robin")
ll_makespan, ll_served = simulate(costs, servers, "least_loaded")
print("round robin makespan:", rr_makespan, "counts:", [rr_served[s] for s in servers])
print("least loaded makespan:", ll_makespan, "counts:", [ll_served[s] for s in servers])


def point(text):
    return int(hashlib.sha256(text.encode()).hexdigest()[:8], 16)


class Ring:
    def __init__(self, nodes, vnodes=50):
        self.points = sorted((point(f"{node}#{i}"), node) for node in nodes for i in range(vnodes))
        self.keys = [p for p, _ in self.points]

    def get(self, key):
        return self.points[bisect_right(self.keys, point(key)) % len(self.points)][1]


keys = [f"user-{i}" for i in range(12)]
ring3 = Ring(["a", "b", "c"])
ring4 = Ring(["a", "b", "c", "d"])
moved_modulo = sum(1 for k in keys if point(k) % 3 != point(k) % 4)
moved_ring = sum(1 for k in keys if ring3.get(k) != ring4.get(k))
print("modulo keys moved when adding d:", moved_modulo, "of", len(keys))
print("ring keys moved when adding d:", moved_ring, "of", len(keys))
print("ring assignment:", [ring3.get(k) for k in keys])""",
        "line_notes": [
            "free[s] is the time server s finishes its current work; the makespan is the maximum of those times.",
            "Round robin uses the request index and ignores how long each request takes - fine for uniform work, bad for a mix.",
            "Least loaded picks the smallest (free time, name) pair; the name makes ties deterministic.",
            "Counting per-server requests is not the same as balancing work: RR shows 2/2/2 while the makespans differ.",
            "point() maps any string to a 32-bit integer position; a real ring uses 160-bit positions.",
            "Virtual nodes give each physical node many ring positions, smoothing ownership; with one point per node the arcs are wildly uneven.",
            "bisect_right finds the next clockwise point; the modulo wraps past the largest point back to the first.",
            "When a node joins, only its neighbours' arcs split, so only keys in those arcs move - the property modulo hashing lacks.",
        ],
        "expected_output": """round robin makespan: 6 counts: [2, 2, 2]
least loaded makespan: 5 counts: [1, 3, 2]
modulo keys moved when adding d: 9 of 12
ring keys moved when adding d: 3 of 12
ring assignment: ['a', 'b', 'c', 'b', 'a', 'c', 'c', 'b', 'c', 'b', 'c', 'a']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports that the daily job ran twice and sent duplicate emails after a "
            "deploy added a second uvicorn worker behind a proxy. The cause is in-process "
            "state: app/api/routes.py keeps _run_lock and _run_state as module globals, so each "
            "worker has its own lock and both accept a run; SQLite then throws 'database is "
            "locked' under two writers. Diagnose by logging the process id in the run, counting "
            "agent_runs rows for the same minute, and checking how many workers the server was "
            "started with - app/cli.py runs uvicorn without a workers argument today, so the "
            "second worker came from a deployment change. Fix it with one worker, or move the "
            "lock and state to the database or Redis and use PostgreSQL for concurrent writers; "
            "make the job idempotent with a unique run key as a backstop. A related symptom "
            "appears at app/api/main.py: the access guard checks request.client.host, and "
            "behind a reverse proxy every request arrives from 127.0.0.1, so remote clients are "
            "treated as local. Log the socket peer and X-Forwarded-For, trust the header only "
            "from a known proxy, and never accept it directly from the internet."
        ),
        "followups": [
            {
                "q": "What is the difference between L4 and L7 load balancing?",
                "a": "L4 balances TCP/UDP flows: it sees addresses and ports, is fast and protocol-agnostic, and cannot inspect HTTP. L7 terminates and parses the application protocol: it can route by path or header, retry a request, add headers, do TLS termination and per-route policies, at the cost of more CPU and state. Many stacks use both: an L4 layer for the edge and L7 for service routing.",
            },
            {
                "q": "How should health checks work?",
                "a": "Active probes should hit a cheap endpoint that verifies the things a request needs - process alive, database reachable within a timeout - and return quickly. Passive checks eject backends on error rate or timeouts, which catches failures between probes. A backend must be removed from rotation before it stops, and in-flight requests drained; a probe that only checks 'process is up' keeps routing traffic to a process that cannot serve. Beware shared dependencies: if all backends fail their database check, the balancer removes everything and the outage becomes total.",
            },
            {
                "q": "When are sticky sessions acceptable?",
                "a": "When the backend holds per-user state that cannot move cheaply - an in-memory session, a websocket, a long-lived upload - and the cost of a shared store outweighs the imbalance. They are a compromise: a restarted backend loses its users, load concentrates, and draining becomes slow. Prefer stateless services with a shared session store; if you must be sticky, use consistent hashing on the user key so a backend loss only affects its share, and accept re-login for those users.",
            },
            {
                "q": "Why does consistent hashing matter for caches?",
                "a": "With modulo hashing, going from N to N+1 nodes remaps almost every key, so every cache misses at once and the database sees a stampede. A consistent-hash ring moves only the keys owned by the changed node's arcs - roughly 1/N - so most cache entries survive a scale event. Virtual nodes smooth the distribution, and replicas of each key on the next few nodes give failover. The same reasoning applies to shard assignment, not just caches.",
            },
            {
                "q": "Why can retries make an outage worse?",
                "a": "If a backend is slow because it is overloaded, retrying adds more requests to an already saturated system, and each retry may have already done work. Without a budget or jitter, clients retry in lockstep and create a retry storm. Use capped attempts, exponential backoff with jitter, a retry budget as a fraction of normal traffic, idempotency keys for non-idempotent operations, and circuit breakers to stop sending to a failing backend. Retries are a scaling tool only when the failure is transient and the capacity exists.",
            },
        ],
        "spoken_answer": (
            "A load balancer spreads requests across replicas to remove a single point of "
            "failure and add throughput. At L4 it forwards TCP flows; at L7 it can route by "
            "path, terminate TLS and retry. The algorithm matters: round robin is fine for "
            "uniform short requests, least connections adapts to slow ones, and consistent "
            "hashing preserves affinity with minimal remapping when the pool changes. Health "
            "checks and connection draining decide how quickly a bad backend leaves rotation. "
            "The hard part is state: sessions, locks and caches that lived in one process now "
            "need a shared store, or the second replica will double-run work and corrupt "
            "assumptions. In this project the single uvicorn process and SQLite are exactly "
            "what would break first under a second worker."
        ),
        "project_drill": [
            {
                "q": "docs/ARCHITECTURE.md calls this 'a single Python process' with SQLite as the source of truth, and app/cli.py runs one uvicorn process. What would break first if you put two replicas behind a load balancer?",
                "a": "In-process state: app/api/routes.py keeps _run_lock and _run_state as module globals and schedules runs with BackgroundTasks, so two replicas can run the daily job twice. SQLite is a single-writer database, so concurrent writes produce 'database is locked' and retries rather than parallelism. The browser worker also writes screenshots and documents to a local data directory, which each replica would have separately. You would first move the lock/state to the database or Redis, make the job idempotent, switch to PostgreSQL (the app already accepts a PostgreSQL URL), and share object storage for generated files."
            },
            {
                "q": "app/api/main.py's access guard reads request.client.host and allows LOCAL_HOSTS. What changes when a reverse proxy or load balancer sits in front?",
                "a": "Every request now arrives from the proxy's address, usually 127.0.0.1, so the guard treats all remote users as local and the remote-token check never runs. That is a security regression caused by a topology change. The proxy should be the only trusted source, and the app should read a forwarded header only when the immediate peer is a known proxy, then apply the token check to the real client. The current LOCAL_HOSTS includes 'testclient' for tests, which is another reminder that host-string checks are easy to spoof if the socket peer is not what you think."
            },
            {
                "q": "The app exposes /health in app/api/routes.py. Is it a good load-balancer health check as written?",
                "a": "Partly: it reports database health and LLM status, so it is informative. But it constructs an Ollama client and refreshes model status, which can be slow when the LLM is unreachable, and a slow health check causes the balancer to mark a backend unhealthy exactly when it is merely waiting on an optional dependency. A liveness probe should be cheap and local, a readiness probe should check only the dependencies needed to serve, and the LLM status belongs in a separate diagnostics endpoint. Keep timeouts short and never let an optional service fail the whole pool."
            },
            {
                "q": "README.md documents remote access with REMOTE_UI_TOKEN, and main.py stores it in an HttpOnly, SameSite=Lax cookie. How does that interact with horizontal scaling?",
                "a": "The token is compared against an environment variable, so every replica must share the same value - which is easy. The cookie is set by whichever replica handled the query-token request, but because it is just the token and each replica validates against the same environment, any replica can serve later requests. If the token ever becomes per-instance or sessions are stored in memory, stickiness or a shared store appears immediately. Stateless authentication like this is exactly what makes a pool easy; stateful sessions are what make it hard."
            },
            {
                "q": "If you had to load-test this dashboard, what would you measure and what would you avoid?",
                "a": "Measure the read endpoints and the expensive search/score paths separately, with percentiles and error rates, against a fixed dataset; note that a single SQLite writer serialises mutations. Avoid hammering /run/daily - it starts real background work - and avoid the live-submission paths entirely; use the dry-run and local harness. Warm up first, use an open-loop generator for latency, and compare against the 3440s pytest baseline only for context, not as a load test. The bottleneck will likely be SQLite writes or the synchronous Ollama calls, so measure with the LLM unreachable as well as available."
            },
        ],
        "exercise": (
            "Run the code, then change the expensive request from 5 to 3 and explain why round "
            "robin and least loaded converge. Add a fourth server to the modulo comparison and "
            "to the ring, and print how many keys move in each case. Finally make one server "
            "fail halfway through the simulation and implement re-routing to the remaining "
            "servers."
        ),
        "common_errors": [
            "Balancing by request count while requests have wildly different costs",
            "Sticky sessions without a plan for backend loss",
            "A health check that fails on an optional dependency and removes the whole pool",
            "Retrying non-idempotent requests and duplicating side effects",
            "Assuming in-process locks or caches still work across replicas",
            "Trusting X-Forwarded-For from any client",
            "Using modulo hashing for cache ownership and suffering a stampede on scale-up",
            "Forgetting connection draining during deploys",
        ],
        "modifications": [
            "Add weights to the servers and implement weighted round robin; compare makespans.",
            "Add passive health checks: a server with two consecutive errors is removed and re-added after a cooldown.",
            "Implement power-of-two choices: pick two random servers and take the less loaded one; compare against exact least-loaded.",
            "Add a shared session store version of the assignment and show why stickiness disappears.",
        ],
        "challenge": (
            "Extend the simulation to a full request trace: arrivals at a fixed rate, per-server "
            "queues, random request costs from a fixed seed, one server failing at t=10 and "
            "recovering at t=20. Report per-server utilisation, p95 latency for round robin, "
            "least loaded and consistent hashing, and explain which algorithm wins under which "
            "workload."
        ),
        "interview": [
            {"q": "Design a load balancer. Which algorithm and why?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do health checks and draining work?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Explain consistent hashing and where you would use it.", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How do you scale a stateful web app horizontally?", "company": "Flipkart", "evidence": "COMMON PATTERN"},
        ],
    },
    "fe-react-effects": {
        "depth": "full",
        "intro": (
            "In one sentence: useEffect is for synchronising a component with the world outside "
            "React after render, and its dependency array is the contract that decides when the "
            "synchronisation is torn down and redone. This lesson covers the render/commit/effect "
            "cycle, cleanup and race conditions, runnable simulation code with its exact output, "
            "a stale-response bug and the follow-ups an interviewer will ask."
        ),
        "what": (
            "In React, rendering must be pure: given props and state it returns UI and changes "
            "nothing else. An effect is the escape hatch for everything that is not pure UI - "
            "subscriptions, timers, imperative DOM calls, analytics, network requests - and it "
            "runs after the commit has been applied to the DOM. useEffect(setup, deps) compares "
            "the dependency array element by element with Object.is; when it differs, or on "
            "mount, React runs the previous run's cleanup and then the new setup. On unmount it "
            "runs the final cleanup. useLayoutEffect does the same before the browser paints, "
            "for measurements that must not flicker. Effects are not for deriving state from "
            "props, and not every fetch belongs in one."
        ),
        "why": (
            "Most UI bugs around effects are contract bugs: a missing dependency makes the "
            "effect read stale values, an unstable object makes it run every render, a missing "
            "cleanup leaks a timer or lets an old response overwrite a new one. Understanding "
            "the cycle explains why the fix is usually 'change the code', not 'disable the lint "
            "rule'. The same discipline applies without React: the vanilla JS in this project "
            "attaches listeners and timers by hand, and it has the same cleanup obligations."
        ),
        "where": [
            "Subscriptions: websockets, event emitters, IntersectionObserver",
            "Timers and countdowns, such as the interview timer in this project's coach UI",
            "Imperative DOM work: focus, scroll position, canvas drawing",
            "Data fetching in client components, usually via a library or framework loader",
            "Syncing with browser storage, media queries or online/offline status",
            "Analytics and logging of view or interaction events",
        ],
        "how": [
            "Render must be pure: compute UI from props and state, no side effects, no mutation of props.",
            "React commits the DOM changes, then flushes effects in order.",
            "For each effect, compare deps with the previous render: no array means every render; [] means mount only; [a, b] means when a or b changes by Object.is.",
            "If it should run, call the stored cleanup first, then the new setup, and store the returned cleanup.",
            "On unmount, call all cleanups; on StrictMode in development, mount effects are run, cleaned up and run again to expose missing cleanup.",
            "Fetch pattern: create an AbortController inside the effect, pass its signal, and abort in cleanup; or use an ignore flag if the API cannot abort.",
            "Do not lie about deps. If adding one causes a loop, the cause is an unstable value or a state update inside the effect - fix that.",
            "Prefer event handlers for user actions; use effects only to synchronise with external systems.",
        ],
        "tradeoffs": [
            "Effect vs event handler: effects sync continuously with external state; handlers react to a specific action. Fetching on click belongs in the handler, not in an effect watching a click counter.",
            "Empty deps vs no deps: [] runs once and can capture stale values forever; no array runs after every render and often loops. Exact deps are the middle ground.",
            "Abort vs ignore flag: abort actually cancels the request and frees resources; an ignore flag only discards the result. Abort needs API support.",
            "useEffect vs useLayoutEffect: layout effects run before paint and block it - right for measurement, wrong for slow work.",
            "Manual effects vs a data library: a library gives caching, deduplication, retries and cancellation, but adds weight; manual effects are fine for one small call and dangerous at scale.",
            "Client fetch vs server render/loader: server fetching removes waterfalls and loading states, but needs a server runtime and changes the architecture.",
            "StrictMode double-invoke vs convenience: it is annoying in development and catches real cleanup bugs before production.",
        ],
        "architecture": [
            "render phase: component functions run, pure, producing a tree",
            "commit phase: React applies DOM mutations",
            "passive effects: flushed after paint, in order, with cleanup-before-setup per effect",
            "hook storage: a per-component list of slots in call order - hence the rules of hooks",
            "dependency comparison: Object.is per element, with length checked",
            "unmount: all cleanups run in order",
        ],
        "worked_example": (
            "The demo models a component with a clock effect on [] and a fetch effect on "
            "[user]. First render runs both. A second render with identical deps runs nothing. "
            "When user changes to 'b', the fetch cleanup runs before the new fetch. A render "
            "where the clock has no dependency array runs its cleanup and setup every time. "
            "Unmounting cleans up both. Then two requests are started for 'a' and 'b'; 'b' "
            "returns first. Without cleanup, the slow 'a' response arrives last and overwrites "
            "the fresh data. With a per-run token that cleanup marks stale, only 'b' is applied."
        ),
        "skeleton": """def same(a, b):
    # TODO: compare dependency arrays element by element
    ...


class Component:
    def __init__(self):
        # TODO: one slot per effect, keyed by name for the demo
        ...

    def render(self, effects):
        # TODO: skip unchanged deps; otherwise cleanup the old run and set up the new one
        ...

    def unmount(self):
        # TODO: run every cleanup
        ...


def race(use_cleanup):
    # TODO: start two requests, resolve out of order, optionally ignore stale ones
    ...
""",
        "implementation": """def same(a, b):
    return a is not None and b is not None and len(a) == len(b) and all(x == y for x, y in zip(a, b))


class Component:
    def __init__(self):
        self.slots = {}
        self.log = []

    def render(self, effects):
        self.log = []
        for name, deps, setup in effects:
            old = self.slots.get(name)
            if old is not None and same(old["deps"], deps):
                continue
            if old is not None and old["cleanup"]:
                old["cleanup"]()
            self.slots[name] = {"deps": deps, "cleanup": setup()}
        return self.log

    def unmount(self):
        self.log = []
        for slot in self.slots.values():
            if slot["cleanup"]:
                slot["cleanup"]()
        self.slots = {}
        return self.log


component = Component()


def effect(name):
    def setup():
        component.log.append("run " + name)

        def cleanup():
            component.log.append("cleanup " + name)

        return cleanup

    return setup


print("render 1:", component.render([("clock", [], effect("clock")), ("fetch", ["a"], effect("fetch"))]))
print("render 2 same deps:", component.render([("clock", [], effect("clock")), ("fetch", ["a"], effect("fetch"))]))
print("render 3 user changed:", component.render([("clock", [], effect("clock")), ("fetch", ["b"], effect("fetch"))]))
print("render 4 no deps:", component.render([("clock", None, effect("clock")), ("fetch", ["b"], effect("fetch"))]))
print("unmount:", component.unmount())


def fetch_sim(query):
    return {"a": (30, "A-data"), "b": (10, "B-data")}[query]


def race(use_cleanup):
    applied = []
    token = {"stale": False}
    pending = []
    for query in ["a", "b"]:
        if use_cleanup:
            token["stale"] = True
        mine = {"stale": False}
        token = mine
        latency, result = fetch_sim(query)
        pending.append((latency, mine, result))
    for latency, mine, result in sorted(pending, key=lambda row: row[0]):
        if use_cleanup and mine["stale"]:
            continue
        applied.append(result)
    return applied


print("race without cleanup:", race(False))
print("race with cleanup:", race(True))""",
        "line_notes": [
            "same() returns False when either array is None, so a missing dependency array means 'run every render' - matching React.",
            "Real hooks are stored positionally in call order, which is why hooks cannot be conditional; the demo keys by name for readability.",
            "The cleanup runs before the next setup, never after: the old subscription must be gone before the new one starts.",
            "A setup returns its cleanup; storing it is what makes unmount and re-run possible.",
            "unmount iterates the slots in insertion order and clears them, so a component that disappears leaves nothing behind.",
            "In the race, each effect run gets its own token and the next run marks the previous token stale - the analogue of an AbortController.",
            "Without that, responses are applied in arrival order, so the slow stale request wins simply because it finished last.",
            "Sorting by latency simulates the network reordering the two responses, which is the whole bug.",
        ],
        "expected_output": """render 1: ['run clock', 'run fetch']
render 2 same deps: []
render 3 user changed: ['cleanup fetch', 'run fetch']
render 4 no deps: ['cleanup clock', 'run clock']
unmount: ['cleanup clock', 'cleanup fetch']
race without cleanup: ['B-data', 'A-data']
race with cleanup: ['B-data']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A search box fires a request on every keystroke and the results flicker back to an "
            "older query. The effect depends on [query] and calls fetch then setResults, with "
            "no cleanup. Type 'ab' quickly: request for 'a' is slow, request for 'ab' is fast, "
            "'ab' renders, then 'a' resolves and overwrites it. Diagnose by logging each "
            "request's query and completion order, or by adding a delay to one response in the "
            "network panel. Fix it by creating an AbortController in the effect, passing the "
            "signal to fetch, aborting in cleanup, and ignoring AbortError; if the client "
            "cannot abort, use a per-run ignore flag. A second classic: the effect sets state "
            "and also depends on an object or array recreated every render, so it runs, sets "
            "state, re-renders, and runs again - an infinite loop. Log render and effect counts, "
            "remove dependencies one at a time, and you will see the unstable identity. The fix "
            "is to depend on primitives, memoise the value, or move the work to an event "
            "handler. The same bugs exist without React: app/coach/static/coach.js starts a "
            "setTimeout chain for the countdown and never clears it, so a removed node keeps a "
            "timer alive; the discipline is identical even though the API is manual."
        ),
        "followups": [
            {
                "q": "Why does my effect run twice in development?",
                "a": "React StrictMode intentionally mounts, unmounts and remounts components in development to expose effects that lack proper cleanup. It is not a bug and does not happen in production builds. The right response is to make the effect idempotent and its cleanup complete - abort the request, clear the timer, unsubscribe. If the double run creates a visible duplicate, the effect is doing work that belongs in an event handler or is missing cleanup.",
            },
            {
                "q": "When should fetching happen in an effect, and when in an event handler?",
                "a": "If the request is caused by a specific user action - clicking search, submitting a form - do it in the handler, where you have the parameters and can show immediate feedback. If the component must stay in sync with external state - a query prop from the URL, a subscription - an effect with exact dependencies and cancellation is appropriate. Modern React often moves fetching to a framework loader or a data library, which removes the effect entirely and brings caching and deduplication with it.",
            },
            {
                "q": "How do you fix an infinite effect loop?",
                "a": "Find what changes every render. Common causes: an object/array/function created inline in the deps, a state update inside the effect that the effect also depends on, or a missing vs extra dependency that makes it re-subscribe constantly. Use the lint rule as evidence, log render and effect counts, and stabilise the value with useMemo/useCallback or by moving the computation out. Removing the dependency array silences the symptom but keeps the loop, so do not do that.",
            },
            {
                "q": "What is a stale closure in an effect?",
                "a": "Each render creates new variables and functions; an effect that runs once with [] keeps the values from the render in which it was created. A timer that logs count forever logs the initial count, not the current one. The fixes are to include the value in the deps so the effect re-runs, to read it from a ref that is updated each render, or to use a functional state update. The stale value is not a React bug; it is the normal semantics of a closure over a render snapshot.",
            },
            {
                "q": "useEffect or useLayoutEffect?",
                "a": "useEffect runs after paint and is right for almost everything: subscriptions, analytics, non-blocking fetches. useLayoutEffect runs synchronously after DOM mutations but before paint, so it is for measurements that must be applied before the user sees anything - tooltip positioning, scroll restoration, focus - and it blocks paint, so keep it fast. On the server, layout effects warn; effects do not run there at all.",
            },
        ],
        "spoken_answer": (
            "An effect synchronises a component with something outside React after render. "
            "The dependency array is the contract: [] runs once, no array runs every render, "
            "and a list re-runs when any element changes by Object.is. Cleanup runs before the "
            "next setup and on unmount, which is where subscriptions, timers and in-flight "
            "requests are torn down. Most effect bugs are either an unstable dependency "
            "causing a loop or a missing cleanup causing a race or a leak. I fix the deps "
            "rather than disabling the lint rule, and I prefer an event handler for anything "
            "triggered by a user action. The same discipline applies to the vanilla JS in this "
            "repo: whoever starts a timer or listener owns stopping it."
        ),
        "project_drill": [
            {
                "q": "app/coach/static/coach.js starts a recursive setTimeout for the countdown and never clears it. What is the effect-analogue bug, and how would you fix it in this file?",
                "a": "It is an effect with a missing cleanup: the timer keeps running after the node is removed or the interview ends, and a re-render or navigation can start a second chain. Keep the timer id in a variable, check node.isConnected (or a cancelled flag) before scheduling the next tick, and clear it on pagehide or beforeunload. If you later migrate to React, this becomes an effect with [] deps whose cleanup calls clearTimeout - the same code, expressed as a contract.",
            },
            {
                "q": "coach.js adds a beforeunload listener that reads a dirty flag, and resets the flag on form submit. What edge cases does that miss?",
                "a": "If the form is submitted with fetch or the page navigates through a link, the submit handler may not fire, so the warning appears after a successful save. If the answer text is changed back to its original value, dirty stays true. The listener is added once globally, which is fine, but in a component model it must be removed on unmount. A more robust rule compares the current value with the saved baseline rather than tracking a boolean, and removes the handler when there is nothing to lose.",
            },
            {
                "q": "app/api/static/app.js awaits the clipboard write and then schedules a setTimeout to restore the button text. What can go wrong in that async handler?",
                "a": "After the await, the element may have been removed or re-rendered, so the timeout writes to a detached node - harmless but wasteful - and a second click before the timeout restores the wrong text. The clipboard call can also reject (permissions, insecure context), which is handled with a prompt fallback. In effect terms this is a cleanup problem: store and clear the previous timeout, and check that the node is still connected before mutating it. The event listener itself is attached to document once, so it does not need per-render cleanup.",
            },
            {
                "q": "app/api/static/sw.js registers a service worker on window load. What must its lifecycle code get right, and what should never be cached?",
                "a": "A service worker is the most stateful effect in the app: install, activate, fetch handling and update all have lifetimes longer than any component. It must avoid caching authenticated HTML or personal documents - the privacy rule in this project keeps only static assets cacheable - and must clean old caches on activate so a deploy does not serve stale JavaScript. Registration is idempotent, but updates take control only on the next navigation unless skipWaiting is used, which has its own risk of mixing old and new assets.",
            },
            {
                "q": "The coach UI is server-rendered Jinja with vanilla JS, and the repo has no package.json or React dependency. If you introduced React, which existing behaviours would become effects and which would stay event handlers?",
                "a": "The countdown, the beforeunload subscription and the character-counter listener are effects: they synchronise with external systems across renders and need cleanup. The Tab-to-spaces keydown, the submit confirmation and the copy-on-click action are event handlers: they respond to a specific user action and should not be modelled as effects watching state. The service worker stays outside React - it is a global lifecycle. This split is the main design skill with effects: if it happens because the user did something, handle it at the event; if it must stay in sync while the component lives, use an effect.",
            },
        ],
        "exercise": (
            "Run the code, then change render 3 to keep the fetch deps at ['a'] and explain which "
            "cleanup line disappears. Add a third request 'c' with latency 5 and show what the "
            "no-cleanup race applies. Then rewrite the race with a real AbortController-style "
            "exception and prove the stale result never reaches the applied list."
        ),
        "common_errors": [
            "Disabling the exhaustive-deps lint rule instead of fixing the dependency",
            "Creating an object or array inline in the dependency array",
            "Setting state in an effect that depends on that state",
            "Forgetting cleanup for timers, subscriptions and requests",
            "Applying an out-of-order fetch response without a stale check",
            "Using an effect to derive state from props",
            "Reading a stale closure value inside a [] effect",
            "Blocking paint with slow work in useLayoutEffect",
        ],
        "modifications": [
            "Add a third effect for a websocket subscription and show cleanup on unmount.",
            "Replace the ignore-token with an abort exception and count how many requests were cancelled.",
            "Memoise a dependency and show that an inline list would re-run while a stable tuple does not.",
            "Add StrictMode-style double invocation to render 1 and observe the cleanup/setup pair.",
        ],
        "challenge": (
            "Implement a tiny hook runtime: useState and useEffect with positional slots, a "
            "render function that can be called repeatedly, and an unmount. Drive a counter "
            "component through three renders and an unmount, print state values and effect "
            "order, and then introduce a bug - a missing dependency - and show which printed "
            "value goes stale."
        ),
        "interview": [
            {"q": "What does useEffect actually do, and when does it run?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle race conditions in data fetching?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does StrictMode run effects twice?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "What is a stale closure and how do you fix it?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
        ],
    },
    "test-performance": {
        "depth": "full",
        "intro": (
            "In one sentence: a performance test is an experiment that reports a latency "
            "distribution and an error rate under a defined workload - the mean is not the "
            "result and a single run is not evidence. This lesson covers percentiles, open vs "
            "closed loops, warmup, profiling and test-suite speed, with runnable code and its "
            "exact output, a slow-suite debugging case and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Performance testing measures how a system behaves under load: how long requests "
            "take (latency), how many complete per second (throughput), how many fail (error "
            "rate) and how close resources are to their limit (saturation). Load tests use the "
            "expected workload; stress tests go beyond it to find the breaking point; soak tests "
            "run for hours to expose leaks; spike tests check sudden bursts. The same statistics "
            "apply to a test suite: its duration is a distribution of per-test setup and body "
            "time, and optimising it without measuring is guessing. A benchmark is a "
            "microscope; a load test is a simulation; both need a fixed environment, warmup and "
            "repeated runs before you trust a number."
        ),
        "why": (
            "Averages hide tails, and users experience the tail: if one request in a hundred "
            "takes two seconds, the mean looks fine and the product feels broken. Closed-loop "
            "clients - send, wait, send again - systematically hide queueing, because they stop "
            "sending exactly when the system is slow. Without warmup, JIT, caches and connection "
            "pools make the first samples meaningless. Without a recorded environment, numbers "
            "cannot be compared across machines. And without profiling, optimisation moves "
            "effort to the wrong place: the scariest-looking test file is often not where the "
            "aggregate time goes."
        ),
        "where": [
            "API latency and throughput before a release",
            "Database query and index tuning",
            "ML inference and batch pipeline throughput",
            "Frontend load time and interaction latency",
            "CI suite duration, which is a performance problem with a test runner",
            "Capacity planning and autoscaling thresholds",
        ],
        "how": [
            "State the question and the threshold: p95 latency under N requests per second at a given payload and dataset, or suite time under X minutes.",
            "Model the workload: request mix, think time, data size, concurrency; use a fixed seed so runs are comparable.",
            "Warm up first and discard those samples; pin versions and record hardware, as docs/TEST_RESULTS.md does.",
            "Prefer open-loop generation for latency: arrivals continue regardless of completion, so queueing is measured.",
            "Report p50, p95, p99, max, error rate and throughput together; never a lone mean.",
            "Separate setup from the measured section - for tests, time fixture setup versus test body.",
            "Profile before optimising: cProfile or py-spy for Python, EXPLAIN for SQL, --durations for pytest.",
            "Repeat runs, compare distributions, and only then set a CI gate with generous tolerances to avoid flakiness.",
        ],
        "tradeoffs": [
            "Microbenchmark vs end-to-end: micro isolates one function and is stable but misses I/O and contention; end-to-end is realistic but noisy.",
            "Synthetic load vs production replay: synthetic is controllable and safe; replay captures real mix but needs sanitised data and coordination.",
            "Closed loop vs open loop: closed is simple and models limited clients; open models real arrivals and reveals queueing, but needs care not to overwhelm the generator.",
            "Short vs soak: short runs are cheap but miss leaks and cache growth that only appear over hours.",
            "Mean vs percentile: the mean is easy to compare but describes nobody; percentiles need more samples to be stable.",
            "Strict CI gate vs none: a gate prevents regressions but a noisy metric produces flaky failures; use relative thresholds and several runs.",
            "Parallel tests vs shared resources: workers shorten wall time until the CPU, database or browser pool saturates and each test slows down.",
        ],
        "architecture": [
            "workload generator (open or closed loop, fixed seed) -> system under test",
            "metrics: per-request latency, errors, throughput, CPU/memory/DB waits",
            "collector -> percentile analysis and comparison with a baseline",
            "for a test suite: pytest durations, fixture timing, markers for slow groups, parallel workers",
            "profiler -> flame graph or top functions -> fix -> re-measure the same way",
        ],
        "worked_example": (
            "Twenty samples include one 900 ms outlier: the mean is 56.95 ms, but p50 is 12 ms "
            "and p95 is 15 ms - the mean describes no actual request. A 2-second stall in a "
            "service is then measured two ways: a closed-loop client reports p95 100 ms and one "
            "slow sample, because it stops sending while the server is stuck, while an "
            "open-loop client reports p95 2100 ms with fifteen requests over a second - the "
            "users who would have kept arriving. Finally three warmup samples of 80/70/60 ms "
            "raise the mean from 10 ms to 19 ms, which is why warmup samples are discarded."
        ),
        "skeleton": """import math


def percentile(values, p):
    # TODO: nearest-rank percentile
    ...


def open_loop(...):
    # TODO: arrivals at a fixed rate, independent of completion
    ...


def closed_loop(...):
    # TODO: send the next request only after the previous finishes
    ...
""",
        "implementation": """import math


def mean(values):
    return sum(values) / len(values)


def percentile(values, p):
    ordered = sorted(values)
    rank = max(1, math.ceil(p / 100 * len(ordered)))
    return ordered[rank - 1]


samples = [12, 13, 11, 14, 12, 13, 12, 11, 15, 12, 13, 14, 12, 11, 13, 12, 14, 13, 12, 900]
print("n:", len(samples))
print("mean:", round(mean(samples), 2))
print("p50:", percentile(samples, 50), "p95:", percentile(samples, 95), "p99:", percentile(samples, 99))


def open_loop(count=20, rate=100, base=100, stall_at=5, stall=2000):
    free = 0
    waits = []
    for i in range(count):
        sent = i * rate
        start = max(sent, free)
        free = start + base + (stall if i == stall_at else 0)
        waits.append(free - sent)
    return waits


def closed_loop(count=20, base=100, stall_at=5, stall=2000):
    return [base + (stall if i == stall_at else 0) for i in range(count)]


open_waits = open_loop()
closed_waits = closed_loop()
print("open-loop p95:", percentile(open_waits, 95), "max:", max(open_waits))
print("closed-loop p95:", percentile(closed_waits, 95), "max:", max(closed_waits))
print("open-loop waits over 1000ms:", sum(1 for w in open_waits if w > 1000))
print("closed-loop waits over 1000ms:", sum(1 for w in closed_waits if w > 1000))

warm = [80, 70, 60] + [10] * 17
print("mean with warmup:", round(mean(warm), 2), "mean after warmup:", round(mean(warm[3:]), 2))""",
        "line_notes": [
            "Nearest-rank percentile: sort, take ceil(p/100 * n), then index rank-1. It is simple and always returns a real sample.",
            "With 20 samples, p99 is just the maximum - percentiles at the tail need many samples to be stable.",
            "The mean is pulled by the outlier: 56.95 describes no request in the list.",
            "open_loop advances arrivals by the fixed rate regardless of when the server frees up, so queueing appears in the wait.",
            "closed_loop records only service time because the client cannot send while it waits - the queue is invisible.",
            "The stall is one sample for the closed loop and fifteen for the open loop; that difference is coordinated omission.",
            "Warmup samples include JIT, import and cache effects; trimming them changes the reported mean from 19 to 10.",
        ],
        "expected_output": """n: 20
mean: 56.95
p50: 12 p95: 15 p99: 900
open-loop p95: 2100 max: 2100
closed-loop p95: 100 max: 2100
open-loop waits over 1000ms: 15
closed-loop waits over 1000ms: 1
mean with warmup: 19.0 mean after warmup: 10.0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The pytest suite takes 3440.61 seconds for 344 tests - about ten seconds per test "
            "- so someone optimises the file with the scariest name and the total barely moves. "
            "Diagnose before touching code: `python -m pytest -q --durations=20` lists the "
            "individual slowest tests, and `--durations-min=1` stops hiding the long tail; "
            "timing the fixtures shows that the autouse clean_db fixture in tests/conftest.py "
            "drops and recreates every table for every test, and the Playwright tests in "
            "test_apply_e2e.py are the next suspect. The aggregate is what matters: rank by "
            "total time per file and per fixture, not by the maximum of one test. A cheaper "
            "isolation strategy - a transaction rolled back per test, or truncating only touched "
            "tables - keeps correctness while removing most setup cost; marking e2e tests so the "
            "fast suite runs on every save is a policy change, not a micro-optimisation. The "
            "mirror-image bug appears in a custom benchmark: a closed-loop generator that waits "
            "for each response reports p95 100 ms during a 2-second stall, while real users who "
            "arrived meanwhile waited 2.1 s. The generator omitted the queue. Use open-loop "
            "arrivals, or correct the latency by the queueing time, before you trust the number."
        ),
        "followups": [
            {
                "q": "Why report p95 and p99 instead of the mean?",
                "a": "Latency is skewed: most requests are fast and a few are very slow, so the mean lands where almost no request lives and is dominated by outliers. Percentiles answer 'how bad is it for the worst 5% or 1% of users', which is what people actually feel and what SLOs are written against. Report several: p50 for the typical experience, p95/p99 for the tail, max for the worst case, plus error rate and throughput. With few samples, p99 is just the max, so say how many samples you have.",
            },
            {
                "q": "What is coordinated omission?",
                "a": "A measurement artefact where the load generator stops sending while the system is slow - closed loop - so the requests that real users would have issued during the stall are never measured. The reported latency looks good because the worst period contains few samples. Fix it by generating at a fixed rate independent of responses (open loop), or by computing latency from the intended send time rather than the actual one. It is the reason a benchmark can show p95 100 ms while monitoring shows a multi-second outage.",
            },
            {
                "q": "Why warm up, and how many runs do you need?",
                "a": "The first iterations pay one-off costs: imports, JIT, connection pools, caches, lazy loading. Including them inflates the mean and adds variance. Run until the metric stabilises, discard that phase, then measure - and repeat the whole measurement several times to see run-to-run noise before claiming a difference. A small effect needs more runs than a 2x regression; report the distribution, not one number. On shared CI machines, compare medians of several runs and use generous relative thresholds.",
            },
            {
                "q": "How do you make a performance test not flaky?",
                "a": "Control what you can: fixed data and seed, warmup, isolated environment, pinned versions, and a metric that is a distribution rather than a single wall-clock sample. Use relative thresholds against a baseline measured on the same machine, allow a generous margin, run several iterations and take a median. Separate correctness tests from performance tests so a noisy gate does not block every pull request. If the variance is still too high, the metric is probably too close to the noise floor - make the workload bigger or measure something more deterministic, like operation counts.",
            },
            {
                "q": "How do you profile a slow test suite?",
                "a": "Start with `pytest --durations=20` and `--durations-min`, then time fixtures and collection separately (`--setup-show`, or a quick plugin). Look at the aggregate per file, not just the maximum. Suspect autouse fixtures, database resets, network calls, browser launches and sleeps; check whether tests can use a transaction rollback instead of a full schema rebuild, whether expensive objects can be session-scoped safely, and whether the slow group can be marked and run less often. Parallelise only after you know the bottleneck is not a shared resource.",
            },
        ],
        "spoken_answer": (
            "A performance test is an experiment: define the workload and the threshold, warm "
            "up, measure latency as a distribution plus error rate and throughput, and repeat "
            "before believing a difference. I report p50, p95, p99 and max, never just the "
            "mean, because latency is skewed. I use open-loop arrivals when latency is the "
            "question, because a closed loop hides queueing - coordinated omission. For a test "
            "suite I treat duration the same way: --durations to find where the aggregate goes, "
            "then fix fixtures or isolation rather than the scariest file. And I profile before "
            "optimising, because intuition about bottlenecks is wrong often enough that "
            "measuring first is always cheaper."
        ),
        "project_drill": [
            {
                "q": "docs/TEST_RESULTS.md reports '344 passed, 13 warnings in 3440.61s'. What does that number hide, and what would you add to the report?",
                "a": "It hides the distribution: ~10s per test on average says nothing about whether 300 tests take 1s and 44 take 75s. Add p50/p95 per test, the slowest files, the time spent in fixtures versus test bodies, and a breakdown of e2e/Playwright versus unit tests. The hardware context (i5, 11.9GB, Python 3.14.5, Chromium) is already recorded, which is good - without it the number cannot be compared. Also record whether it was a cold or warm run and which dependencies were installed."
            },
            {
                "q": "tests/conftest.py has an autouse clean_db fixture that drops and recreates all tables for every test. Why is that a performance suspect, and what is the safe alternative?",
                "a": "Drop/create is DDL per test: it serialises on SQLite, invalidates connections and dominates short tests, so the per-test overhead swamps the test body. The safe alternative is to open a transaction, run the test, and roll it back - the schema is created once per session, data isolation is preserved, and no DDL happens per test. The catch: code that commits inside the test (or uses a separate connection) escapes the transaction, so the fixture must nest or use savepoints, and tests that genuinely need a fresh schema can opt in. Measure before and after; do not assume."
            },
            {
                "q": "tests/test_apply_e2e.py drives Playwright. How should those tests be treated in a performance plan?",
                "a": "As a separate, expensive bucket: browser launch, navigation and real form filling are seconds each, and they are the most valuable but least frequent tests. Mark them (e2e), run them on a schedule or before release, keep a small smoke subset on every pull request, and reuse a browser/context where isolation allows. Their variance is high, so a strict wall-clock gate is a flake factory - measure them for trend, not for a hard threshold. If they dominate total time, that is a signal about coverage strategy, not just speed."
            },
            {
                "q": "app/domain/scoring.py is pure scoring logic with no database. How would you benchmark it honestly?",
                "a": "Build a fixed set of JobInput/Profile objects once outside the timed region, warm up with a few hundred calls, then time many calls with time.perf_counter and report the distribution - p50 and p95 - not one number. Avoid measuring imports, fixture construction or the LLM path. Compare against a baseline commit on the same machine, and profile it with cProfile to see whether regex extraction, text normalisation or the weighting dominates. Because it is pure, the result is far more stable than an end-to-end number, which makes it a good regression gate."
            },
            {
                "q": "requirements.txt pins pytest but no benchmark plugin. Would you add pytest-benchmark?",
                "a": "Only if the team needs its fixtures, history and statistical comparison - it is well-maintained and gives calibrated output. The cost is another dependency in a project that deliberately stays small, plus its own learning curve. `pytest --durations` already finds slow tests, and a ten-line perf_counter harness covers most microbenchmarks. I would start with the built-in tools, measure, and add the plugin when I actually need regression tracking or statistical significance."
            },
        ],
        "exercise": (
            "Run the code, then change the stall to 200ms and explain why the closed-loop p95 "
            "does not move while the open-loop one does. Add a second outlier and watch p99 "
            "versus the mean. Finally trim the warmup samples from the first list and recompute "
            "the mean by hand."
        ),
        "common_errors": [
            "Reporting only the mean",
            "No warmup, so JIT and cache effects dominate",
            "Closed-loop load generation for latency measurement",
            "Comparing runs on different hardware, versions or datasets",
            "Optimising the slowest single test instead of the largest aggregate",
            "A strict wall-clock CI gate that flakes",
            "Measuring setup, imports or network in a microbenchmark",
            "One run and a claim of significance",
        ],
        "modifications": [
            "Add p99.9 and show how unstable it is with 20 samples.",
            "Implement a fixed-rate open loop with random think time and compare its p95 to the closed loop.",
            "Add a warmup phase to the samples and compute both trimmed and untrimmed statistics.",
            "Time a pure function from app/domain/scoring.py in a separate benchmark and report the spread over five runs.",
        ],
        "challenge": (
            "Build a small benchmark harness: warmup, N repeats, p50/p95/max, a baseline file, "
            "and a verdict that only flags a regression above a relative threshold with several "
            "consistent runs. Then deliberately make a function 2x slower and tune the harness "
            "until it detects the slowdown reliably without false positives on an unchanged "
            "function."
        ),
        "interview": [
            {"q": "How do you measure and report API latency?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is coordinated omission and how do you avoid it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you speed up a 57-minute test suite?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "When is a performance test flaky, and what do you do?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "proj-churn": {
        "depth": "full",
        "intro": (
            "In one sentence: a churn project is not a model - it is a decision problem with a "
            "label, an observation window, leakage-free features, a cost-aware threshold and a "
            "way to prove the retention action worked. This lesson covers that framing, runnable "
            "evaluation code with its exact output, the leakage bug that makes offline scores "
            "look perfect, and the follow-ups an interviewer will ask."
        ),
        "what": (
            "Customer churn prediction estimates, for each customer at a decision point, the "
            "probability that they will leave during a future window - cancel a subscription, "
            "stop buying, close an account. The label needs an explicit definition and horizon: "
            "'no login for 30 days' is not the same as 'contract cancelled', and both differ from "
            "'downgraded'. Features must be known at the decision point, the split must respect "
            "time, and the evaluation must match the action: ranking customers for a limited set "
            "of retention offers is recall@k, not accuracy. The deliverable is a decision: whom "
            "to contact, at what cost, with what expected value, and how to measure whether the "
            "contact helped."
        ),
        "why": (
            "Churn is imbalanced - most customers stay - so a model that predicts 'nobody "
            "churns' can be 95% accurate and worthless. The costs are asymmetric: missing a "
            "churner loses their future value, while a wasted offer costs a discount. Leakage is "
            "rampant because the data warehouse contains post-churn events, and a random split "
            "lets the same customer's future appear in training. A model that ranks well "
            "offline can still fail in production if the threshold, calibration or base rate "
            "drifts. Getting the framing right is most of the job; the algorithm is the last 10%."
        ),
        "where": [
            "Subscription SaaS and telecom retention",
            "Bank account and credit-card attrition",
            "E-commerce repeat-purchase lapse",
            "Gym, insurance and streaming memberships",
            "B2B account renewal and expansion",
            "Any ranking problem with a costly positive class, such as fraud or lead scoring",
        ],
        "how": [
            "Define the label precisely: event, horizon and censoring rule; write it down and test it on edge cases.",
            "Fix the observation point and only use features available before it - no cancellation date, no post-churn tickets, no future aggregates.",
            "Split by time: train on the past, validate on a later period that mirrors deployment.",
            "Establish baselines: the base rate, 'always no churn', and a simple rule such as contract type plus tenure.",
            "Model for ranking (logistic regression is a strong, interpretable start), handle imbalance with class weights rather than resampling blindly.",
            "Evaluate with PR-AUC, recall@k for the campaign capacity, and calibration - not accuracy alone.",
            "Choose the threshold from expected value: offer cost, save probability and customer lifetime value, not from F1 by reflex.",
            "Segment and explain: risk by contract and tenure tells the business what to do, not only whom to call.",
            "Deploy as batch scores, monitor drift and calibration, and keep a holdout to measure uplift rather than mere prediction.",
        ],
        "tradeoffs": [
            "Precision vs recall: at a fixed number of offers, raising recall means calling lower-risk customers; the cost ratio decides.",
            "Interpretable vs powerful: logistic regression explains and calibrates well; gradient boosting may rank better but needs more data and explanation work.",
            "Global vs segment models: one model shares strength across segments; per-segment models fit contract-specific behaviour but overfit small groups.",
            "Batch vs real-time: daily batch scoring is cheap and enough for campaigns; real-time is needed for in-session interventions.",
            "More features vs leakage risk: every extra field is another chance to include something unavailable at decision time.",
            "Random split vs time split: random looks better and lies; time split is harder and honest.",
            "Predict churn vs predict uplift: churn risk says who will leave; uplift says who will stay because of the offer. The second is the real question and needs an experiment.",
        ],
        "architecture": [
            "warehouse -> as-of feature table (one row per customer per snapshot date)",
            "label table: churn event and date, joined only for training",
            "time-based train/validation split -> model -> PR curve, calibration, segment report",
            "threshold policy: offer cost, save rate, value -> expected value per customer",
            "score table -> campaign tool -> holdout group -> uplift measurement",
            "monitoring: score distribution, calibration by segment, churn rate drift",
        ],
        "worked_example": (
            "Twelve customers with tenure, monthly charge and contract: monthly customers "
            "churn at 0.67, annual at 0.17, and predicting 'nobody churns' is already 58% "
            "accurate - the trap of accuracy on an imbalanced target. A logistic-style risk "
            "score is evaluated at two thresholds. At 0.8: tp=3, fp=2, fn=2, precision 0.60, "
            "recall 0.60. At 0.5: tp=4, fp=2, fn=1, precision 0.67, recall 0.80 - the lower "
            "threshold catches one more churner with no extra false positive. Once an offer "
            "costs 50 and a saved churner is worth 120, expected value is 110 at 0.8 and 180 at "
            "0.5, so the value-maximising threshold is 0.5 even though F1 would also pick it here "
            "by coincidence; with different costs the two criteria diverge."
        ),
        "skeleton": """import math

CUSTOMERS = [
    # (tenure months, monthly charge, contract, churned)
    ...,
]


def risk(customer):
    # TODO: a simple score from tenure, charge and contract
    ...


def evaluate(threshold):
    # TODO: confusion matrix, precision, recall, f1
    ...


def expected_value(threshold):
    # TODO: offer cost vs saved value
    ...
""",
        "implementation": """import math

# (tenure months, monthly charge, contract, churned)
CUSTOMERS = [
    (1, 95, "monthly", True),
    (2, 80, "monthly", True),
    (3, 70, "monthly", False),
    (4, 60, "monthly", True),
    (5, 55, "monthly", False),
    (6, 50, "annual", False),
    (7, 45, "monthly", True),
    (8, 40, "annual", False),
    (9, 35, "annual", False),
    (10, 30, "annual", True),
    (12, 25, "annual", False),
    (14, 20, "annual", False),
]


def risk(customer):
    tenure, monthly, contract, _ = customer
    z = 1.5 - 0.35 * tenure + 0.02 * monthly + (1.0 if contract == "monthly" else -0.8)
    return 1 / (1 + math.exp(-z))


def evaluate(threshold):
    tp = fp = fn = tn = 0
    for customer in CUSTOMERS:
        predicted = risk(customer) >= threshold
        actual = customer[3]
        if predicted and actual:
            tp += 1
        elif predicted and not actual:
            fp += 1
        elif not predicted and actual:
            fn += 1
        else:
            tn += 1
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return tp, fp, fn, tn, precision, recall, f1


def expected_value(threshold):
    tp, fp, _, _, _, _, _ = evaluate(threshold)
    # An offer costs 50; a saved churner is worth 300 * 40% save rate = 120.
    return tp * (120 - 50) - fp * 50


for contract in ("monthly", "annual"):
    rows = [c for c in CUSTOMERS if c[2] == contract]
    rate = sum(c[3] for c in rows) / len(rows)
    print(contract, "n:", len(rows), "churn rate:", round(rate, 2))

baseline = sum(1 for c in CUSTOMERS if not c[3]) / len(CUSTOMERS)
print("baseline (always no churn) accuracy:", round(baseline, 2))

for threshold in (0.8, 0.5):
    tp, fp, fn, tn, precision, recall, f1 = evaluate(threshold)
    print(
        f"threshold {threshold}: tp={tp} fp={fp} fn={fn} tn={tn} "
        f"precision={precision:.2f} recall={recall:.2f} f1={f1:.2f}"
    )

thresholds = (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8)
for threshold in (0.8, 0.5):
    print(f"expected value at {threshold}:", expected_value(threshold))
best = max(thresholds, key=lambda t: (expected_value(t), -t))
print("best threshold by expected value:", best, "value:", expected_value(best))""",
        "line_notes": [
            "risk uses only tenure, monthly charge and contract - all known at the decision point; adding the churn flag itself would be the classic leak.",
            "The linear score in the exponent is a hand-set logistic model: transparent for a lesson, and easy to replace with a trained one.",
            "evaluate builds the confusion matrix one customer at a time; every metric is derived from those four counts.",
            "precision = tp / (tp + fp) answers 'of those we called, how many churned'; recall = tp / (tp + fn) answers 'of churners, how many we called'.",
            "f1 is the harmonic mean - useful as a summary, but it assumes precision and recall cost the same.",
            "expected_value encodes the real cost: every offer costs 50, a saved churner returns 120, and a false positive only costs the offer.",
            "The baseline accuracy line shows why accuracy is misleading: 58% by always saying no.",
            "max over thresholds with a -t tie-break picks the lower threshold on ties, deterministically.",
        ],
        "expected_output": """monthly n: 6 churn rate: 0.67
annual n: 6 churn rate: 0.17
baseline (always no churn) accuracy: 0.58
threshold 0.8: tp=3 fp=2 fn=2 tn=5 precision=0.60 recall=0.60 f1=0.60
threshold 0.5: tp=4 fp=2 fn=1 tn=5 precision=0.67 recall=0.80 f1=0.73
expected value at 0.8: 110
expected value at 0.5: 180
best threshold by expected value: 0.5 value: 180""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The offline notebook reports AUC 0.99 and the retention team sees no effect. The "
            "first suspect is leakage. Check every feature's timestamp against the snapshot "
            "date: 'days since last support ticket' may include tickets opened after "
            "cancellation, 'contract end date' may be updated at cancellation, and a random "
            "train/test split lets the same customer appear on both sides. Remove post-outcome "
            "fields, split by time, and the AUC usually drops to something honest - say 0.75 - "
            "which is still useful. The second suspect is the metric: with 5% churn, a model "
            "tuned for accuracy predicts almost nobody churns, so recall is near zero while "
            "accuracy is 95%. Plot the precision-recall curve, pick a threshold from the number "
            "of offers and their value, and check calibration: if the top decile is predicted "
            "at 0.6 but churns at 0.2, the ranking may survive while the threshold does not. "
            "The third suspect is the decision: even a good score is wasted if the offer does "
            "not change behaviour - keep a holdout and measure uplift. In this repository the "
            "same discipline appears in app/domain/scoring.py: hard blockers run before the "
            "weighted score, thresholds are explicit constants, and config/profile.yaml is the "
            "single source of truth, which is exactly the 'no feature you cannot justify at "
            "decision time' rule."
        ),
        "followups": [
            {
                "q": "Why is accuracy a bad metric for churn?",
                "a": "Because churn is rare: if 5% leave, predicting 'nobody leaves' is 95% accurate and does nothing. Accuracy collapses the two error types into one number and is dominated by the negative class. Use recall at a fixed campaign size, PR-AUC, or expected value - metrics that reflect the cost of a missed churner versus a wasted offer. Report the base rate alongside any accuracy so the comparison is honest.",
            },
            {
                "q": "How do you detect and prevent leakage?",
                "a": "Prevent it by construction: build features as of the snapshot date from a table that cannot contain future events, and join the label only afterwards. Detect it by auditing feature timestamps, dropping suspicious fields one at a time, checking that a time split performs much worse than a random split, and being suspicious of any single feature with huge importance. Post-outcome fields - cancellation date, final refund, support tickets after churn - are the usual culprits. If the score looks too good, it is.",
            },
            {
                "q": "PR-AUC or ROC-AUC?",
                "a": "ROC-AUC measures ranking across all thresholds and is insensitive to the base rate, which makes it look optimistic when positives are rare. PR-AUC focuses on the positive class and drops when precision is poor at high recall, so it reflects what a campaign actually experiences. For imbalanced, cost-sensitive problems use the precision-recall curve plus recall@k for the k offers you can afford; use ROC when you need a threshold-independent view of separation. Report the base rate with either.",
            },
            {
                "q": "How do you choose the threshold?",
                "a": "From the decision, not from a default 0.5. Estimate the offer cost, the probability it saves a churner, and the value of retaining them: expected value per contact = p(churn) * save_rate * value - cost. Sweep thresholds and pick the maximum, subject to a budget or a fairness constraint. Then check calibration at that threshold and monitor it in production - a threshold chosen on last quarter's base rate can quietly stop matching reality.",
            },
            {
                "q": "How do you prove the retention offer worked?",
                "a": "With a randomised holdout: eligible customers are split into contacted and not contacted, and you compare churn between groups, not predicted versus actual. Prediction accuracy only says who would leave; uplift says whether the offer changed it. Some high-risk customers leave anyway, and some low-risk ones would have stayed - the offer can even annoy. Measure incremental retention, subtract the cost, and segment the uplift. Without a holdout you are measuring who you called, not what the call did.",
            },
        ],
        "spoken_answer": (
            "A churn project is a decision problem first. I define churn and the horizon, "
            "snapshot features at the decision point, split by time and baseline against the "
            "base rate. Because churn is rare and asymmetric, I evaluate with PR-AUC, recall at "
            "the campaign size and calibration, and I pick the threshold from expected value - "
            "offer cost against saved customer value - not from accuracy. I segment the risk "
            "so the business can act on it, and I keep a holdout to measure uplift rather than "
            "just prediction. The two failure modes I watch for are leakage from post-outcome "
            "features and a great offline score that never changes a decision."
        ),
        "project_drill": [
            {
                "q": "app/domain/scoring.py computes a weighted match score and bands it at 85 and 70; config/preferences.yaml sets min_score_to_autosubmit and min_score_to_prepare. How is that a precision/recall policy?",
                "a": "The high band (>=85) is the high-precision region where the system may submit automatically; the middle band (70-85) trades precision for human review; below 70 it rejects to protect limited attention. Exactly like a churn threshold: the cost of a wrong positive (a bad application, a wasted offer) and a wrong negative (a missed job, a lost customer) differ, so the cut is a business decision, not a property of the model. The numbers are explicit and configurable, which is what makes them reviewable."
            },
            {
                "q": "tests/test_scoring.py asserts a strong GenAI match scores >= 85 in the high band and a senior role is rejected at <= 40. What are the churn equivalents of those tests?",
                "a": "They are contract tests around the decision boundary: the strong case must land in the action band, and the obviously wrong case must be blocked. For churn, the equivalents are: a customer with a cancelling contract and no login must score above the contact threshold; a long-tenured annual customer must not; the threshold policy must produce the documented expected value on a fixed fixture; and the metric functions must agree with hand-computed tp/fp/fn/tn. Regression tests on a score version (the repo has SCORE_VERSION = 'v3' and a dedicated test_scoring_regressions.py) are what stop a 'small' feature change from moving everyone's band."
            },
            {
                "q": "app/apply/policy.py requires a score threshold plus eligibility, verification, live flags and an authorised domain before auto-submit. Why should a churn offer have similar rules around the model?",
                "a": "Because a model score is one input to a decision with hard constraints. The job agent refuses ineligible or unverified jobs no matter how high the score, and requires explicit live permission; a retention campaign should likewise exclude customers who already cancelled, who are in a complaint flow, or who must not receive discounts (fairness, legal, margin caps), and it should cap the number of offers. Rules encode constraints the model does not see and make the decision auditable. The score ranks; the policy decides."
            },
            {
                "q": "config/profile.yaml is the only source for application materials, and the README insists nothing is invented. How does that principle map to churn features?",
                "a": "It is the same truthfulness rule: do not manufacture a fact to improve a number. For the job agent, a skill or year of experience must trace to the profile; for churn, a feature must trace to data that existed before the decision point and to a real customer event. If you cannot explain where a feature came from and when it was known, drop it - that is exactly how leakage enters. It also keeps the model explainable to the business, who will ask why a customer is on the list."
            },
            {
                "q": "docs/TEST_RESULTS.md reports the suite and hardware, and the scoring tests are versioned. What should a churn project's evaluation report contain?",
                "a": "The equivalent of that discipline: dataset size, date range, base rate, split strategy, metric values with confidence intervals, the chosen threshold and its expected value, calibration by decile, segment breakdowns, and the exact code/config version. Plus the negative results - what did not work - and the leakage audit. A single AUC number is as uninformative as a single average latency; the report is what lets someone else reproduce or challenge the decision."
            },
        ],
        "exercise": (
            "Run the code, then add one customer with tenure 9, charge 50, monthly contract, "
            "not churned, and recompute the precision and recall at 0.5. Change the offer cost "
            "to 200 and explain how the best threshold moves. Finally add one post-outcome "
            "feature such as 'cancelled == True' to risk and watch the metrics become perfect - "
            "then remove it and write the test that would have caught it."
        ),
        "common_errors": [
            "Using accuracy on an imbalanced target",
            "Leaking post-churn fields into features",
            "A random split where the same customer appears in train and test",
            "Choosing the threshold before knowing the offer cost",
            "Reporting AUC without a precision-recall view or calibration",
            "Training on one season and deploying in another without checking drift",
            "Measuring prediction instead of uplift",
            "Treating churn probability as if every customer were worth the same",
        ],
        "modifications": [
            "Add customer value to the expected-value formula and show how the ranking changes.",
            "Add calibration bins: predicted risk vs observed churn rate per bin.",
            "Compare a hand-set score with a tiny trained logistic regression on the same fixtures.",
            "Remove the contract feature and explain which segment becomes invisible.",
        ],
        "challenge": (
            "Build the complete decision memo for this dataset: the full threshold sweep with "
            "expected value and a cost curve, a calibration table, a segment breakdown, and a "
            "one-page recommendation naming the threshold, the expected value, the assumptions "
            "(save rate, offer cost, value) and the experiment that would falsify it."
        ),
        "interview": [
            {"q": "Walk me through an end-to-end churn prediction project.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Which metric would you optimise for churn, and why?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you detect leakage in a feature set?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How do you measure whether a retention campaign worked?", "company": "Flipkart", "evidence": "COMMON PATTERN"},
        ],
    },
}
