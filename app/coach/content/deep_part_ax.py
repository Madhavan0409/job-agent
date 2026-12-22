"""Deep-topic blueprints, batch AX: Linux, OAuth, CAP, TDD, CSS Grid and
blockchain fundamentals.

Six full-depth entries. Each follows the hand-written format: the mechanism,
real trade-offs, a runnable example with its exact output, a debugging case,
five answered follow-ups, a spoken answer and a project drill grounded in
this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "ops-linux": {
        "depth": "full",
        "intro": (
            "In one sentence: a Linux system is processes and file descriptors, and the shell is the "
            "language you use to inspect and compose them. This lesson covers the process model, "
            "permissions and the two exit-status rules that decide whether a pipeline really failed - "
            "with runnable code, a cron debugging case and the follow-ups."
        ),
        "what": (
            "Linux fundamentals means four things at once. Processes: every running program has a PID, "
            "a parent, file descriptors 0/1/2, an environment and an exit status. Files: almost "
            "everything is read and written through a file descriptor, and permissions are rwx for "
            "user/group/other. Pipes: the shell connects one process's stdout to the next one's stdin, "
            "so small tools compose. Signals and status: a process ends with an exit code (0 means "
            "success) or is stopped by a signal, and the shell reports `$?`."
        ),
        "why": (
            "Because most production debugging is one of these four things: a process that will not "
            "die, a file that cannot be read or written, a pipeline that hides a failure, or a disk "
            "that is full for a reason du cannot see. Knowing the mechanism lets you diagnose instead "
            "of guessing. The classic wrong guess is `chmod 777`, which grants write and execute to "
            "everyone and usually does not fix the actual cause."
        ),
        "where": [
            "A cron or systemd timer that fails only when nobody is watching",
            "A container that cannot write to its mounted data directory",
            "A CI runner where a pipeline step 'passes' despite a failed command",
            "A server where a deleted log file keeps the disk full",
            "Killing a stuck worker without corrupting its database",
            "Reading /proc to see what a process actually has open",
        ],
        "how": [
            "A shell parses a command, expands variables and globs, then fork+execs a child; `$?` is the child's wait status.",
            "A pipeline starts every command concurrently and connects stdout to stdin through a pipe buffer; a slow reader applies backpressure.",
            "Without pipefail the pipeline's status is the last command's status - `false | true` is 0.",
            "Permissions are three octal digits: rwx per user/group/other. Directories need x to traverse, r to list, w to create or delete entries.",
            "`umask` clears bits on creation: 022 makes a new file 644 and a new directory 755.",
            "Signals are asynchronous notifications: SIGTERM asks a process to exit and can be caught, SIGKILL cannot; SIGINT is Ctrl+C.",
            "File descriptors outlive names: deleting a file unlinks the name but the blocks stay until the last descriptor closes.",
            "`df` reports filesystem blocks; `du` walks names - the two disagree exactly when space is held by deleted-but-open files or hidden mounts.",
        ],
        "tradeoffs": [
            "Root versus capabilities: root is simple and dangerous; a narrow capability is safer but harder to configure.",
            "SIGTERM versus SIGKILL: graceful shutdown can hang; SIGKILL always wins but skips cleanup (and can leave locks and temp files).",
            "Pipes compose well but each stage is a process; a single awk program can be faster and harder to read.",
            "`set -e` catches many failures but silently misses commands in conditions, pipelines before the last, and some command substitutions.",
            "`chmod 777` unblocks you immediately and destroys the permission model; fixing ownership or the directory's x bit is slower and correct.",
            "WAL and journaling trade write latency for crash safety; the filesystem decides what a process sees after power loss.",
        ],
        "architecture": [
            "kernel: process table and scheduler, virtual filesystem (VFS), signals, sockets",
            "PID 1 (systemd or similar): starts services, supervises units, reaps orphans",
            "shell: parsing, expansion, pipelines, job control, exit status",
            "coreutils: grep, sort, awk, find, tee and friends reading and writing streams",
            "/proc and /sys: kernel and process state exposed as files",
            "file descriptors: 0 stdin, 1 stdout, 2 stderr; everything else is open()ed",
        ],
        "worked_example": (
            "A backup script runs fine by hand but fails from cron with 'Permission denied'. "
            "`ls -l script.sh` shows -rwxr-xr-x, so the script itself is executable. `namei -l "
            "/opt/backup/script.sh` is the next check: it prints every path component with its "
            "permissions, and one parent directory is drwx------ owned by another user - the x bit on "
            "the directory, not on the file, is what blocks traversal. Then cron's other difference "
            "appears: its PATH is minimal, so `python` may not resolve to the virtualenv that the "
            "interactive shell uses. The shell that works has a different environment, not different "
            "files."
        ),
        "skeleton": r"""def symbolic(bits):
    # TODO: turn each 3-bit group into rwx or ---
    ...


def apply_spec(bits, spec):
    # TODO: parse u+x / go-w / a=r and apply each clause
    ...


def pipeline_status(codes, pipefail=False):
    # TODO: last command's exit code, or the first non-zero with pipefail
    ...


# Try: 0o644 with "u+x", 0o664 with "go-w", umask 022 on 0o666 and 0o777
# Then: pipeline_status([1, 0]) and pipeline_status([1, 0], pipefail=True)
""",
        "implementation": r"""def symbolic(bits):
    out = []
    for shift in (6, 3, 0):
        part = (bits >> shift) & 0o7
        out.append("".join(ch if part & (1 << (2 - i)) else "-" for i, ch in enumerate("rwx")))
    return "".join(out)


def apply_spec(bits, spec):
    shifts = {"u": 6, "g": 3, "o": 0}
    values = {"r": 4, "w": 2, "x": 1}
    for clause in spec.split(","):
        op = next(ch for ch in "+-=" if ch in clause)
        who, perms = clause.split(op)
        who = (who or "a").replace("a", "ugo")
        value = 0
        for ch in perms:
            value |= values[ch]
        for target in who:
            shift = shifts[target]
            if op == "+":
                bits |= value << shift
            elif op == "-":
                bits &= ~(value << shift)
            else:
                bits = (bits & ~(0o7 << shift)) | (value << shift)
    return bits


def mode(bits):
    return f"{bits:04o} {symbolic(bits)}"


print("u+x  on 0644 ->", mode(apply_spec(0o644, "u+x")))
print("go-w on 0664 ->", mode(apply_spec(0o664, "go-w")))
print("a=r  on 0755 ->", mode(apply_spec(0o755, "a=r")))

umask = 0o022
print("umask 022: new file", mode(0o666 & ~umask), "| new dir", mode(0o777 & ~umask))
print("chmod 777 is not a fix:", mode(0o777))


def pipeline_status(codes, pipefail=False):
    if pipefail:
        return next((code for code in codes if code), 0)
    return codes[-1]


print("grep|wc  status:", pipeline_status([1, 0]))
print("pipefail     status:", pipeline_status([1, 0], pipefail=True))""",
        "line_notes": [
            "The rwx string is read straight from the bits: each permission is one bit, and the loop only chooses whether to print it.",
            "A symbolic chmod clause is who + operator + permissions; 'a' expands to ugo, and '=' clears before it sets.",
            "umask is a mask of bits to clear, so creation is base & ~umask - 666 becomes 644, 777 becomes 755.",
            "0777 is printed last on purpose: it shows that granting everything also grants execute to data and write to everyone.",
            "A pipeline's default status is the last command's; pipefail returns the first non-zero so a failed grep cannot be hidden by a successful wc.",
        ],
        "expected_output": """u+x  on 0644 -> 0744 rwxr--r--
go-w on 0664 -> 0644 rw-r--r--
a=r  on 0755 -> 0444 r--r--r--
umask 022: new file 0644 rw-r--r-- | new dir 0755 rwxr-xr-x
chmod 777 is not a fix: 0777 rwxrwxrwx
grep|wc  status: 0
pipefail     status: 1""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A service writes 'Permission denied' for a log file it owns, mode 644. Before chmod, ask "
            "who the process really is: `ps -o user,group,pid -p <pid>`, `id`, and whether it is in a "
            "container with a mapped user. Then walk the path with `namei -l`: a missing x on any "
            "parent directory denies access no matter how permissive the file is. Check the mount "
            "options too - `mount | grep noexec` blocks execution even with 755 - and check whether the "
            "file was rotated and recreated by root while the process kept the old descriptor. If the "
            "file is a script, confirm the shebang exists and has Unix line endings (`head -1 script | "
            "od -c` shows ^M at the end of a CRLF shebang). Only after those do you look at ACLs and "
            "SELinux/AppArmor. The fix is ownership, a directory bit, or a mount option; 777 hides the "
            "problem and opens the file to everyone."
        ),
        "followups": [
            {
                "q": "You delete a 10 GB log file but df still shows the disk full. Why?",
                "a": "The name is gone but a process still holds the file descriptor, and the blocks are only freed when the last descriptor closes. `lsof +L1` (or /proc/<pid>/fd) finds the holder; truncating the file (`: > file`) frees space immediately, or restart the process. df counts blocks, du walks names, which is why they disagree.",
            },
            {
                "q": "Why is chmod 777 usually the wrong fix for Permission denied?",
                "a": "Because the cause is often something 777 cannot change: a missing execute bit on a parent directory, a noexec mount, a different user in a container, an ACL, SELinux, or a file that was rotated underneath the process. And when it does change the outcome, it also gives every user write and execute access. Diagnose the identity, the path and the mount first.",
            },
            {
                "q": "What is the difference between SIGTERM and SIGKILL?",
                "a": "SIGTERM is a request: the process can catch it, flush state, close connections and exit. SIGKILL cannot be caught or ignored; the kernel destroys the process, so buffers, locks and temp files may be left behind. Send TERM first, wait, then KILL as a last resort. SIGINT (Ctrl+C) is the same idea for foreground jobs.",
            },
            {
                "q": "Why is `false | true` reported as success, and how do you fix it?",
                "a": "The shell returns the last command's status for a pipeline: true is 0. `set -o pipefail` makes the pipeline return the rightmost non-zero status instead, and `set -e` then aborts. This matters in CI: a test command piped into tee can fail while the job goes green. Capture PIPESTATUS (bash) if you need every stage.",
            },
            {
                "q": "Zombie versus orphan process?",
                "a": "A zombie has exited but its parent has not reaped it with wait(), so its exit status entry remains. An orphan is still alive but its parent died; init (or a subreaper) adopts it. Zombies cannot be killed - you fix or restart the parent. Orphans are normal in daemons and are cleaned up by their new parent.",
            },
        ],
        "spoken_answer": (
            "On Linux everything is a process or a file descriptor. A process has a parent, an "
            "environment, open descriptors and an exit status; the shell forks and execs it, and `$?` "
            "carries the status back. Pipes connect stdout to stdin so small tools compose, but the "
            "pipeline's default status is only the last command's - that is why pipefail matters in CI. "
            "Files are permission bits per user, group and other, and directories are special: x means "
            "traverse, w means create or delete entries. A new file gets 666 & ~umask. When something "
            "fails I check identity, the whole path with namei, mount options, line endings, and open "
            "descriptors - not chmod 777. For stuck processes I send SIGTERM, wait, and only then "
            "SIGKILL, because KILL skips cleanup."
        ),
        "project_drill": [
            {
                "q": "scripts/run_daily.ps1 runs the CLI and then does `$code = $LASTEXITCODE` and `exit $code`. Why is that necessary?",
                "a": "PowerShell's $ErrorActionPreference = 'Stop' covers cmdlet errors, but a native program's non-zero exit code is not an exception - it lands in $LASTEXITCODE. Without capturing it and exiting with it, the script would end 'successfully' and a scheduler or CI step would never see the failure. It is the PowerShell analogue of propagating a child's wait status in a shell; bash's pipefail is the same idea for pipelines.",
            },
            {
                "q": "Why does run_daily.ps1 pipe through Tee-Object into a dated log file instead of just redirecting?",
                "a": "Tee-Object writes the stream to the console and appends it to the file at the same time - the same job as `tee -a` on Linux. You keep live output while debugging and still have the full transcript afterwards; the log name includes the date so runs do not overwrite each other. The trade-off is that the pipeline now involves one more process, which is exactly why capturing $LASTEXITCODE separately matters.",
            },
            {
                "q": "run_daily.ps1 puts logs under JOB_AGENT_DATA_DIR or LOCALAPPDATA\\job-agent. Why not inside the repository?",
                "a": "Runtime state does not belong in version control: logs grow, contain personal data, and would dirty `git status` on every run. The Linux analogue is /var/log for logs and /var/lib for state, with the code in /opt or /srv. It also makes the app portable: the same checkout can run against different data directories, and tests point the variable at a temp directory (tests/conftest.py does exactly that).",
            },
            {
                "q": "scripts/start.ps1 binds the dashboard to 127.0.0.1 by default. What is the Linux-level meaning and why does it matter?",
                "a": "127.0.0.1 is the loopback interface: only processes on the same machine can connect. Binding 0.0.0.0 would listen on every interface and expose the dashboard to the network - and its own comment says it can read your CV and approve applications. This is the same reasoning as not running a debug service on a public interface: least exposure first, authentication second.",
            },
            {
                "q": "tests/conftest.py sets environment variables before importing app modules. Why before?",
                "a": "Because configuration is read at import time: app.config caches settings, and app.db.base creates the engine from DATABASE_URL when the module loads. Setting the variables later would be like exporting a shell variable after the process has already started - the child never sees it. The shell analogy is exact: environment is inherited at exec, so you `export` first, then run.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then set umask to 0o077 and predict the mode of a new "
            "file and a new directory before printing them. Finally explain why `chmod 600` on a file "
            "does not stop another user from deleting it if they can write its directory."
        ),
        "common_errors": [
            "Reaching for chmod 777 instead of diagnosing the path, owner or mount option.",
            "Assuming a directory's permissions do not matter - traversal needs x on every parent.",
            "Using kill -9 first, leaving locks, temp files and half-written output.",
            "Trusting a pipeline's exit status without pipefail.",
            "Parsing `ls` output instead of using find or globs (filenames contain spaces and newlines).",
            "Running as root because sudo made the error disappear.",
        ],
        "modifications": [
            "Add support for multiple clauses and verify `chmod u=rw,go=r file` gives 0644.",
            "Change pipeline_status to return all non-zero codes and explain which one a shell reports with pipefail.",
            "Delete a file held open by a process and show why the space returns only after the descriptor closes (lsof if available).",
        ],
        "challenge": (
            "Write a decision tree for 'Permission denied': identity, path traversal, mount options, "
            "line endings, ACLs and labels, each with the command that confirms or rejects it - and no "
            "chmod 777 anywhere."
        ),
        "interview": [
            {"q": "A cron job works by hand but fails from cron. What do you check first?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "SIGTERM versus SIGKILL - how do you stop a service?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Disk full, but du finds nothing. How do you investigate?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "sec-oauth": {
        "depth": "full",
        "intro": (
            "In one sentence: OAuth 2.0 delegates access with short-lived tokens, and OpenID Connect "
            "adds an identity token on top - but the security lives in the validations, not in the flow "
            "diagram. This lesson covers authorization code + PKCE, state, exact redirect matching, "
            "token audiences, and a runnable mini authorization server."
        ),
        "what": (
            "OAuth 2.0 is an authorization framework: a client obtains an access token from an "
            "authorization server and presents it to a resource server, all without seeing the user's "
            "password. Four roles: resource owner (the user), client (your app), authorization server, "
            "resource server (the API). OpenID Connect (OIDC) is an identity layer on top: the same flow "
            "also returns an ID token - a signed JWT saying who authenticated, issued for the client. "
            "The access token is for the API; the ID token is for the client. They are not "
            "interchangeable."
        ),
        "why": (
            "Because 'Sign in with Google' is one of the most common integrations in real products, and "
            "the failure modes are security bugs, not cosmetic ones: a loose redirect URI lets an "
            "attacker steal the authorization code, a missing state check enables login CSRF, using an "
            "access token as identity trusts a token minted for a different audience, and a verifier "
            "regenerated between requests makes every exchange fail with invalid_grant. Knowing the "
            "validations lets you both debug the integration and defend the design."
        ),
        "where": [
            "Sign in with Google, GitHub or Microsoft",
            "A CLI or native app using the device flow or a loopback redirect",
            "An API gateway validating bearer tokens from an identity provider",
            "Single sign-on across internal tools",
            "A dashboard connecting to a user's Gmail or Drive with incremental scopes",
            "Machine-to-machine access with the client credentials grant",
        ],
        "how": [
            "The client redirects to the authorization endpoint with client_id, redirect_uri, scope, state, response_type=code and a PKCE code_challenge (method S256).",
            "The authorization server authenticates the user, asks for consent, and redirects back to the exact registered redirect URI with a short-lived single-use code and the state echoed back.",
            "The client validates state against the value it stored, then POSTs the code, its verifier, client_id and the same redirect_uri to the token endpoint.",
            "The server checks the code is unused and unexpired, the client and redirect match the authorization request, and sha256(verifier) equals the stored challenge.",
            "It returns an access token (and a refresh token, and an ID token for OIDC), with scopes and an expiry.",
            "The client calls the API with Authorization: Bearer; the resource server validates signature, issuer, audience, expiry and scope.",
            "When the access token expires the client refreshes with the refresh token - or repeats the whole flow if it was revoked.",
            "For OIDC the client validates the ID token: signature via JWKS, iss, aud == client_id, exp, and the nonce it sent.",
        ],
        "tradeoffs": [
            "Short access tokens limit damage but need refresh machinery; long ones are simpler and riskier.",
            "JWT access tokens verify locally without a round trip but are hard to revoke before expiry; opaque tokens need introspection but revoke instantly.",
            "Fine-grained scopes reduce blast radius and increase consent friction.",
            "PKCE adds a step for confidential clients but protects every client from code interception; the spec now recommends it everywhere.",
            "Serving the API and the auth server from one origin avoids CORS and cookie complexity but couples them.",
            "Storing refresh tokens server-side enables revocation at the cost of a database lookup; client-side storage must be OS keychain or an encrypted file.",
            "Implicit flow is simpler to implement and worse in every security property - tokens in URLs leak through history, referrers and logs.",
        ],
        "architecture": [
            "resource owner (browser/user) -> client (dashboard, CLI, mobile)",
            "client -> authorization server: /authorize (front channel, user agent) then /token (back channel, TLS)",
            "authorization server: user authentication, consent, code and token issuance, JWKS",
            "resource server (API): validates bearer token, enforces scopes",
            "client-side state: state value, PKCE verifier, nonce - must survive the redirect and belong to this user's session",
            "refresh path: refresh token -> new access token without user interaction",
        ],
        "worked_example": (
            "A Gmail connection. The client generates a 64-byte verifier with a CSPRNG "
            "(secrets.token_urlsafe(64)), hashes it with SHA-256 and base64url-encodes the 32-byte digest "
            "without padding: 43 characters. It stores the verifier server-side under a random state "
            "and sends only state + challenge in the URL. The user consents; Google redirects back with "
            "code and state. The client looks up the verifier by state, pops it so it cannot be reused, "
            "and exchanges code + verifier + redirect_uri. The server recomputes the challenge and "
            "compares. The returned access token has an audience for Gmail's API and a one-hour expiry; "
            "the refresh token (requested with access_type=offline) is what makes tomorrow's run work "
            "without the user."
        ),
        "skeleton": r"""import base64
import hashlib

CLIENT_ID = "coach-dashboard"
REDIRECT_URI = "http://127.0.0.1:8077/integrations/gmail/callback"
API_AUDIENCE = "api://coach"


def b64url(raw):
    # TODO: urlsafe base64 without '=' padding
    ...


def challenge_for(verifier):
    # TODO: S256 = b64url(sha256(verifier))
    ...


class AuthServer:
    # TODO: authorize() validates redirect_uri, state, PKCE method
    # TODO: token() pops the code, checks redirect and verifier, issues a token
    # TODO: api() validates audience and expiry
    ...


def check_state(expected, received):
    # TODO: constant-time-ish equality is not the point here; binding is
    ...
""",
        "implementation": r"""import base64
import hashlib

CLIENT_ID = "coach-dashboard"
REDIRECT_URI = "http://127.0.0.1:8077/integrations/gmail/callback"
API_AUDIENCE = "api://coach"


def b64url(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def challenge_for(verifier):
    return b64url(hashlib.sha256(verifier.encode("ascii")).digest())


class AuthServer:
    def __init__(self):
        self.now = 1_000_000
        self.codes = {}
        self.tokens = {}

    def authorize(self, client_id, redirect_uri, state, challenge, method="S256", scope="gmail.readonly"):
        if redirect_uri != REDIRECT_URI:
            return "error: redirect_uri not registered"
        if client_id != CLIENT_ID:
            return "error: unknown client"
        if not state:
            return "error: state missing"
        if method != "S256" or not challenge:
            return "error: PKCE S256 required"
        code = f"code-{len(self.codes) + 1}"
        self.codes[code] = {"redirect": redirect_uri, "challenge": challenge, "scope": scope}
        return code

    def token(self, code, verifier, redirect_uri):
        entry = self.codes.pop(code, None)
        if entry is None:
            return {"error": "invalid_grant: unknown or reused code"}
        if redirect_uri != entry["redirect"]:
            return {"error": "invalid_grant: redirect_uri mismatch"}
        if challenge_for(verifier) != entry["challenge"]:
            return {"error": "invalid_grant: PKCE verifier mismatch"}
        token = f"at-{len(self.tokens) + 1}"
        self.tokens[token] = {"aud": API_AUDIENCE, "exp": self.now + 3600, "scope": entry["scope"]}
        return {"access_token": token, "expires_in": 3600}

    def api(self, token):
        entry = self.tokens.get(token)
        if not entry:
            return "401 invalid token"
        if entry["exp"] <= self.now:
            return "401 token expired"
        if entry["aud"] != API_AUDIENCE:
            return "401 wrong audience"
        return f"200 gmail messages ({entry['scope']})"


def check_state(expected, received):
    return "ok" if expected == received else "reject: state mismatch"


verifier = "demo-verifier-4f8a1c9e2b7d6a3f5e8c1b4d7a2f9e6c"
challenge = challenge_for(verifier)
print("challenge:", challenge)

server = AuthServer()
state = "state-7c1e"
code = server.authorize(CLIENT_ID, REDIRECT_URI, state, challenge)
print("authorize:", code)

grant = server.token(code, verifier, REDIRECT_URI)
print("exchange:", f"access_token={grant['access_token']} expires_in={grant['expires_in']}")
print("api:", server.api(grant["access_token"]))
print("replay:", server.token(code, verifier, REDIRECT_URI)["error"])

code2 = server.authorize(CLIENT_ID, REDIRECT_URI, "state-2", challenge)
print("wrong verifier:", server.token(code2, "x" * 43, REDIRECT_URI)["error"])

code3 = server.authorize(CLIENT_ID, REDIRECT_URI, "state-3", challenge)
print("token redirect mismatch:", server.token(code3, verifier, "http://127.0.0.1:9999/cb")["error"])

print("redirect:", server.authorize(CLIENT_ID, "https://evil.example/cb", "state-4", challenge))
print("state:", check_state(state, "state-attacker"))

server.tokens["at-9"] = {"aud": "api://other", "exp": server.now + 60, "scope": "gmail.readonly"}
print("wrong audience:", server.api("at-9"))

server.now += 3600
print("after 1 hour:", server.api(grant["access_token"]))""",
        "line_notes": [
            "The challenge is a hash, not a secret: it travels in the front channel, and only the verifier can satisfy it later.",
            "rstrip(b'=') is required by the PKCE and JWS encodings - padding is not part of base64url in these specs.",
            "authorize validates before issuing: registered redirect, known client, non-empty state, S256 challenge.",
            "token pops the code first, so even a failed exchange cannot be retried with the same code - single use by construction.",
            "The API validates audience and expiry, not just the signature: a valid token for another service must not work here.",
        ],
        "expected_output": """challenge: 2hrkZ9JVzcrpcZcCFwMIMWKQH10GpK6naoocB5DkcmI
authorize: code-1
exchange: access_token=at-1 expires_in=3600
api: 200 gmail messages (gmail.readonly)
replay: invalid_grant: unknown or reused code
wrong verifier: invalid_grant: PKCE verifier mismatch
token redirect mismatch: invalid_grant: redirect_uri mismatch
redirect: error: redirect_uri not registered
state: reject: state mismatch
wrong audience: 401 wrong audience
after 1 hour: 401 token expired""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A Gmail connection fails at the token exchange with invalid_grant - the user sees the "
            "consent screen and then an error. Work from the server's perspective: the code is "
            "single-use and short-lived, the redirect_uri in the token request must be byte-identical "
            "to the one in the authorize request, the verifier must belong to the same flow that "
            "created the challenge, and the client_id must match. The usual culprits are a callback "
            "handled twice (browser prefetch or a refresh re-submitting the code), a verifier stored "
            "in an in-memory dict while a second worker handles the callback, or a redirect URI that "
            "differs by a trailing slash, port or http/https. Log the code id (not the code), the "
            "stored challenge prefix, the received redirect and whether the entry was already "
            "consumed. A separate failure is state mismatch: the pending state is gone because the "
            "session cookie was dropped (SameSite, http vs https, localhost vs 127.0.0.1) or the user "
            "finished the login in a different browser. Do not 'fix' either by disabling the check."
        ),
        "followups": [
            {
                "q": "OAuth versus OpenID Connect - which one proves who the user is?",
                "a": "Neither proves it by itself: OAuth only delegates access. OIDC adds the ID token, a signed assertion about the authentication event, and that is what the client validates (signature, iss, aud == client_id, exp, nonce). An access token is for the resource server and must never be treated as proof of identity - it may be opaque, and its audience is the API, not your app.",
            },
            {
                "q": "Why does PKCE protect a public client if the challenge is public?",
                "a": "Because the challenge is useless without the verifier, and the verifier is never sent through the browser redirect. An attacker who intercepts the authorization code (a malicious app registered for the same custom scheme, a leaked URL) still cannot exchange it. The challenge is a one-way commitment: sha256(verifier). It also binds the code to the client instance that started the flow.",
            },
            {
                "q": "Why is exact redirect URI matching so important?",
                "a": "The redirect is where the authorization server sends the code. If it accepts a prefix, a wildcard or an open redirect on a registered host, an attacker can redirect the code to their own endpoint and exchange it. Exact matching (with the spec's explicit exceptions for native loopback ports) closes that. It is also why you re-check the redirect at the token endpoint.",
            },
            {
                "q": "Access token versus ID token - what do you send to the API?",
                "a": "The access token. Its audience is the resource server and it carries scopes. The ID token is for the client: it says who logged in, its audience is the client_id, and the API must reject it. Sending an ID token to an API that only checks 'is this a valid JWT' is a real vulnerability - the API must validate the audience it expects.",
            },
            {
                "q": "What do refresh token rotation and reuse detection actually protect?",
                "a": "A stolen refresh token is long-lived. With rotation, each refresh returns a new refresh token and invalidates the old one; if the old one is used again (the attacker or the legitimate client), the server detects reuse and revokes the whole token family, forcing re-authorization. It turns a silent long-term compromise into a detectable one.",
            },
        ],
        "spoken_answer": (
            "OAuth is delegated authorization: the client sends the user to the authorization server "
            "with a state value and a PKCE challenge, gets back a short-lived code, and exchanges it - "
            "with the verifier and the same redirect URI - for an access token. The access token is for "
            "the API; OIDC additionally returns an ID token that the client validates for identity. "
            "The security is in the checks: exact redirect matching, state binding, single-use codes, "
            "PKCE verification, audience and expiry on every token. I have debugged invalid_grant by "
            "comparing the authorize and token requests field by field; the fix is almost never to "
            "loosen a check, it is to find which binding was lost - often a verifier stored in memory "
            "while another worker handled the callback."
        ),
        "project_drill": [
            {
                "q": "app/integrations/gmail.py `_pkce_pair` uses secrets.token_urlsafe(64) and strips '=' from the challenge. Why secrets, and why strip?",
                "a": "The verifier is the only secret a public client has, so it must come from a CSPRNG - `random` is predictable and unsuitable for anything security-related. The '=' stripping is not cosmetic: PKCE specifies base64url without padding, and some servers compare the challenge as an exact string, so a padded value fails. 64 random bytes give a 86-character verifier, comfortably inside the 43-128 range.",
            },
            {
                "q": "`new_state` stores the verifier in a module-level `_PENDING` dict with a timestamp, and `consume_state` pops before checking the TTL. Why that order?",
                "a": "Pop-first makes the state single-use even when it is expired: a replayed callback cannot succeed twice, and the entry is removed either way. The TTL bounds how long a half-finished login occupies memory and how long a stolen state is useful. Keeping the verifier server-side rather than in the browser cookie means an attacker who can guess state still cannot produce the verifier.",
            },
            {
                "q": "In `authorization_url`, what do access_type=offline, prompt=consent and include_granted_scopes=true change?",
                "a": "access_type=offline asks for a refresh token so the daily pipeline can run without the user present; prompt=consent forces the consent screen so a refresh token is issued again on re-connection; include_granted_scopes enables incremental authorization, so connecting Gmail later does not drop an earlier granted scope. The code_challenge and method=S256 are the PKCE commitment; response_type=code selects the flow.",
            },
            {
                "q": "`exchange_code` sends redirect_uri and code_verifier again, and only includes client_secret if it is configured. Why?",
                "a": "The token endpoint re-checks every binding from the authorization request: the redirect must match exactly, and sha256(verifier) must equal the stored challenge - that is what makes an intercepted code useless. The client_secret is optional because this client can be a public/native app (loopback redirect) where no secret can be kept; PKCE is the protection there. A confidential web client adds the secret, which proves the client's identity but does not replace PKCE.",
            },
            {
                "q": "`access_token` refreshes when expires_at is within 60 seconds of now rather than at zero. Why the margin?",
                "a": "The token is checked before the request is made; a token that is valid at check time can expire while the request is in flight or queued, producing a spurious 401. A 60-second skew margin absorbs clock differences between the machine and the provider and the request latency. The refreshed token is written back to the data directory so the next process reuses it instead of refreshing on every call - the trade-off is that the token file is sensitive and must stay out of Git.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the redirect URI in the token call to a "
            "different path and predict the error before running. Finally, make the client send a new "
            "verifier on retry and explain why even a correct redirect cannot recover the code."
        ),
        "common_errors": [
            "Calling OAuth authentication and using the access token as the user's identity.",
            "Skipping state validation, or accepting a state that was never stored.",
            "Wildcard or prefix redirect URI matching.",
            "Regenerating the PKCE verifier between the authorize and token requests.",
            "Validating a JWT's signature but not its audience, issuer or expiry.",
            "Sending the ID token to the API, or the access token to the OIDC userinfo as if it were an ID token.",
        ],
        "modifications": [
            "Add a refresh-token path with rotation and show that reusing the old token revokes the family.",
            "Add an `aud` check for the ID token that must equal the client id and explain why the API audience differs.",
            "Make the code expire after 60 seconds and show the invalid_grant path.",
        ],
        "challenge": (
            "Threat-model the Gmail connection: list each value that crosses the browser redirect, what "
            "an attacker who sees it can do, and which check stops them. Then show one change that "
            "would weaken the flow and the test that would catch it."
        ),
        "interview": [
            {"q": "Walk me through the authorization code flow with PKCE.", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "Access token versus ID token - which goes to the API?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What goes wrong when redirect URI matching is loose?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "sd-cap": {
        "depth": "full",
        "intro": (
            "In one sentence: CAP says that while the network is split you must choose between a "
            "consistent answer and an answer at all, and PACELC adds that even with no split you are "
            "trading latency against consistency. This lesson covers what C, A and P precisely mean, "
            "quorum arithmetic with a runnable simulation, and the mistakes interviewers listen for."
        ),
        "what": (
            "CAP is a theorem about a replicated register during a network partition. Consistency (C) "
            "means linearizability: every read sees the latest acknowledged write, as if there were one "
            "copy. Availability (A) means every request to a non-failing node gets a non-error "
            "response - it does not mean the answer is fresh. Partition tolerance (P) means the system "
            "keeps operating when messages between groups are lost or delayed. The theorem: during a "
            "partition you cannot have both C and A. PACELC extends it: if Partition, choose A or C; "
            "Else, choose Latency or Consistency - even a healthy network has a cost for waiting on "
            "replicas."
        ),
        "why": (
            "Because 'pick two of three' is repeated in interviews and is wrong in a way that leads to "
            "bad designs. Partitions are a fact of networks, not a design choice, so a distributed "
            "system is CP or AP during one - and many systems choose per operation. The quorum formulas "
            "are also a daily tool: N=3, W=2, R=2 survives one replica loss; W=1 trades that guarantee "
            "for speed. Understanding the arithmetic tells you exactly which guarantee you gave up."
        ),
        "where": [
            "A bank ledger that must reject a write rather than show a wrong balance",
            "A like counter that would rather be available and converge later",
            "Choosing consistency levels per query in a distributed database",
            "Leader election and dual-primary incidents after a network split",
            "Cache invalidation and read-your-writes in a web app",
            "Multi-region deployment decisions: latency versus strong reads",
        ],
        "how": [
            "Replicate one value across N nodes. A write is acknowledged after W replicas store it; a read contacts R replicas and returns the highest version it sees.",
            "With R + W > N the read set and the write set must intersect, so the read sees the latest acknowledged write - if no other write used a smaller W.",
            "During a partition the minority side cannot gather W acks: it must reject writes (CP) or accept them and risk conflicts (AP).",
            "The same choice appears on reads: requiring R answers makes the minority read unavailable instead of stale.",
            "W=N makes any single node failure block writes; W=1 makes every partition side writable but lets versions diverge.",
            "Without a partition, waiting for more replicas is the latency cost of consistency (PACELC's else branch): higher W or R means a slower tail.",
            "Conflict resolution is the price of AP: last-write-wins loses updates, vector clocks detect concurrency, CRDTs merge deterministically.",
            "Strong consistency usually needs a single leader or consensus (Paxos/Raft), not just quorum arithmetic.",
        ],
        "tradeoffs": [
            "Availability during a partition versus a single consistent history.",
            "Latency versus consistency even when healthy: quorum reads wait for the slowest of R replicas.",
            "Larger W is safer but fails more often; larger R is fresher but slower.",
            "Last-write-wins is simple and silently loses concurrent writes; vector clocks keep causality and grow metadata.",
            "CRDTs converge automatically but only for data types with a defined merge.",
            "A single leader gives strong consistency and makes the minority unavailable; multi-leader is available and forces conflict handling.",
            "Per-operation tuning is flexible and easy to get wrong: one W=1 write removes the guarantee for every later read.",
        ],
        "architecture": [
            "client -> coordinator node -> N replicas",
            "replication factor N, per-operation consistency levels R and W",
            "consensus layer (leader, log, quorum) for strong operations",
            "anti-entropy: read repair, hinted handoff, Merkle-tree comparison",
            "conflict resolution: version numbers, vector clocks, or CRDT merge for AP data",
            "monitoring: replication lag and conflict rate are the health signals of an AP store",
        ],
        "worked_example": (
            "N=3 replicas {a,b,c}, all holding balance=100 at version 0. The network splits {a,b} | "
            "{c}. With W=2, R=2 a write of balance=90 acks on a and b; a read from the minority needs "
            "two answers and gets one, so it fails - that is CP: the system chose consistency and paid "
            "with availability. With W=1, R=1 the same partition accepts a write of balance=80 on a, "
            "and the minority still answers with the old balance=100 - that is AP, and the stale value "
            "is the price. After the heal, a quorum read from {b,c} returns version 1 (90), not the "
            "newest version 2 (80), because the W=1 write never reached a quorum. The guarantee follows "
            "the weakest write, not the read's R."
        ),
        "skeleton": r"""NODES = ("a", "b", "c")


def write(store, value, version, w, reachable):
    # TODO: ack from reachable nodes only; fail if fewer than w
    ...


def read(store, r, reachable):
    # TODO: collect reachable answers; fail if fewer than r; return the highest version
    ...


# Try: W=2 R=2 during a partition, then W=1 R=1, then a read after healing.
# Then print the consistency guarantee for W+R > N.
""",
        "implementation": r"""NODES = ("a", "b", "c")


def write(store, value, version, w, reachable):
    acks = [node for node in NODES if node in reachable]
    if len(acks) < w:
        return f"write UNAVAILABLE: {len(acks)} of {w} acks"
    for node in acks:
        store[node] = (version, value)
    return f"write OK: {len(acks)} of {w} acks"


def read(store, r, reachable):
    answers = [store[node] for node in NODES if node in reachable]
    if len(answers) < r:
        return f"read UNAVAILABLE: {len(answers)} of {r} answers"
    version, value = max(answers)
    return f"read OK: v{version} {value}"


store = {node: (0, "balance=100") for node in NODES}

print("-- W=2 R=2 (quorum), partition {a,b} | {c} --")
print(write(store, "balance=90", 1, w=2, reachable={"a", "b"}))
print("majority read:", read(store, r=2, reachable={"a", "b"}))
print("minority read:", read(store, r=2, reachable={"c"}))

print("-- W=1 R=1, still partitioned --")
print(write(store, "balance=80", 2, w=1, reachable={"a"}))
print("minority read:", read(store, r=1, reachable={"c"}))
print("majority read:", read(store, r=2, reachable={"a", "b"}))

print("-- after heal: a read that misses the newest write --")
print(read(store, r=2, reachable={"b", "c"}))

print("-- PACELC: what each quorum waits for (N=3) --")
for w, r in ((3, 3), (2, 2), (1, 1)):
    print(f"W={w} R={r}: write waits for {w}, read waits for {r}, consistent={'yes' if w + r > 3 else 'no'}")""",
        "line_notes": [
            "The store is a dict per replica; a version number makes 'newest' well defined for max().",
            "write only counts reachable nodes - that is the partition model, not a network error.",
            "A failed write leaves the reachable replicas untouched, so the store stays at the old version.",
            "read fails when it cannot gather R answers: refusing is the CP choice, returning one stale answer would be AP.",
            "The last read after healing shows why R+W>N is a property of each write: a W=1 write has no quorum to intersect.",
        ],
        "expected_output": """-- W=2 R=2 (quorum), partition {a,b} | {c} --
write OK: 2 of 2 acks
majority read: read OK: v1 balance=90
minority read: read UNAVAILABLE: 1 of 2 answers
-- W=1 R=1, still partitioned --
write OK: 1 of 1 acks
minority read: read OK: v0 balance=100
majority read: read OK: v2 balance=80
-- after heal: a read that misses the newest write --
read OK: v1 balance=90
-- PACELC: what each quorum waits for (N=3) --
W=3 R=3: write waits for 3, read waits for 3, consistent=yes
W=2 R=2: write waits for 2, read waits for 2, consistent=yes
W=1 R=1: write waits for 1, read waits for 1, consistent=no""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An incident: after a network blip between two data centres, two primaries each accepted "
            "writes and the dashboard showed an old balance after recovery. Reconstruct the timeline "
            "from replication logs: was the partition actually detected, or did both sides keep a "
            "leader (split brain)? Which write had the lower W or the sloppier quorum? Did read repair "
            "ever run, and did last-write-wins silently discard the newer version because clocks "
            "differed? The CAP answer is not 'the database is broken': the system was AP for that "
            "operation and the application had no conflict resolution. Fixes: fence the old leader "
            "(leases/epochs), require a quorum for writes that need consistency, and for AP data use a "
            "mergeable type or keep both versions and ask. Measure the replication lag before and after."
        ),
        "followups": [
            {
                "q": "Is 'CA' a real CAP choice?",
                "a": "For a single node with no replicas to partition, yes - there is no partition between copies to lose. For any distributed system, no: a network can always split, so during a partition you are CP or AP. Saying 'we choose CA' usually means 'we have not thought about partitions', which is the answer interviewers are listening for.",
            },
            {
                "q": "Why doesn't R + W > N guarantee linearizability?",
                "a": "It guarantees that a read intersects the latest acknowledged write only under assumptions: same N for both operations, no sloppy quorums or hinted handoff, a single version per key, and reads that take the highest version. It does not order concurrent writes, does not stop a read overlapping an in-flight write, and a W=1 write breaks the overlap for later reads. True linearizability needs a consensus or single-writer protocol (or careful repair).",
            },
            {
                "q": "What does PACELC add to CAP?",
                "a": "CAP only describes the partition case. PACELC says: during Partition choose Availability or Consistency; Else (healthy network) choose Latency or Consistency. That second half is the everyday trade-off - quorum reads wait for the slowest replica, and synchronous replication adds write latency even with no failures.",
            },
            {
                "q": "Bank balance versus like counter - which side do you choose?",
                "a": "A balance needs CP for the debit/credit decision: reject the operation on the minority side rather than risk double spending or a wrong balance; the money path uses a consensus-backed store. A like counter can be AP: accept increments on both sides and merge (a counter CRDT or per-node counts), because a temporarily wrong count is harmless. The rule is to choose per operation by the cost of a stale or conflicting answer.",
            },
            {
                "q": "How do you get read-your-writes without going fully CP?",
                "a": "Bind the read to the write: sticky sessions to the same replica, reading from the leader for a short window after a write, or a version token returned by the write and required by the read (the read waits until it sees that version). These give a per-user guarantee at a much lower cost than global linearizability - exactly the kind of per-operation tuning CAP discussions should lead to.",
            },
        ],
        "spoken_answer": (
            "CAP is about one replicated value during a network partition: you can keep answering "
            "every request, or you can keep a single consistent history, not both. Availability in the "
            "theorem means a non-error response, not a fresh one, and 'CA' is only meaningful for a "
            "single node. In practice we use quorums: W write acks, R read answers, and R+W>N gives "
            "overlap so a read sees the latest acknowledged write - if no write used a smaller W. "
            "PACELC adds that even without a partition, waiting for more replicas costs latency. So I "
            "tune per operation: balances need CP and consensus, counters can be AP with CRDTs, and "
            "after any AP incident I check conflicts, not just replication lag."
        ),
        "project_drill": [
            {
                "q": "app/db/base.py sets PRAGMA journal_mode=WAL. What does that buy, and where does SQLite sit on CAP?",
                "a": "WAL lets readers continue on the last committed snapshot while one writer appends to the write-ahead log, instead of readers and the writer blocking each other. SQLite is a single-node embedded database: there is no replica set to partition, so CAP's partition branch does not describe it - the interesting axis is PACELC's else branch, where WAL lowers read latency while still serialising writers. If you put the database file on network storage or replicate it yourself, you inherit the partition questions.",
            },
            {
                "q": "Why set busy_timeout=30000 in the same block?",
                "a": "SQLite allows one writer; a second writer gets SQLITE_BUSY. With a busy timeout it waits up to 30 seconds instead of failing immediately - a deliberate availability-over-latency choice (bounded). For a background scoring job holding the write lock, waiting is better than a user-visible error; for a request thread, 30 seconds of waiting is already a latency incident, which is why batching commits and keeping transactions short matters more than the timeout.",
            },
            {
                "q": "NullPool is used because a fixed pool of 15 connections ran out. How is that related to CAP?",
                "a": "It is resource exhaustion rather than the CAP trade-off: under many background workers, sessions block waiting for a connection, so requests time out even though the database is healthy. Opening one connection per session (SQLite connections are cheap) removes the artificial cap. The CAP lesson is adjacent: 'available' has to mean a timely response, and a pool timeout is unavailability caused by your own layer, not by the network.",
            },
            {
                "q": "session_scope commits on success and rolls back on exception. Why is that the consistency boundary that matters here?",
                "a": "A job application update touches several rows - the application, its status history, the job's counters. The transaction makes them visible together or not at all, so a crash cannot leave a half-applied write. That is the same 'one atomic operation' assumption CAP's register model starts from: quorum or consensus protocols protect a single logical operation, and the app decides what that operation is.",
            },
            {
                "q": "init_db creates schema_migrations and applies additive column migrations under a single write transaction. What does that design assume?",
                "a": "It assumes one writer and idempotence: every start runs the same code, checks which versions and columns already exist, and applies only the missing ones. SQLite serialises the DDL, so two processes starting together cannot both apply the same migration - the second waits and then sees the row. The CAP reading: schema changes are strongly consistent operations on the metadata; do not run them concurrently with long writes, and always make them replayable.",
            },
        ],
        "exercise": (
            "Small step: run the simulation with W=1 and R=3. Which reads become unavailable, and which "
            "stale value can still be returned? Then set W=2, R=2 and find the partition size where both "
            "sides stay available - and explain why that is possible only when a side has two replicas."
        ),
        "common_errors": [
            "Saying 'we chose CA' for a distributed system.",
            "Treating availability as 'returns the correct answer'.",
            "Believing R+W>N alone gives linearizability.",
            "Forgetting that one W=1 write breaks the guarantee for later reads.",
            "Ignoring conflict resolution after choosing AP.",
            "Thinking CAP applies when there is no partition (that is PACELC's second half).",
        ],
        "modifications": [
            "Add a read-repair step: on a quorum read, write the highest version back to stale replicas and show the next minority read changes.",
            "Give each replica a vector clock and print two concurrent writes instead of overwriting by version.",
            "Simulate a sloppy quorum (write to any reachable nodes plus hinted handoff) and show the overlap guarantee failing.",
        ],
        "challenge": (
            "Design the consistency choices for a job tracker: application submission, dashboard counts "
            "and the 'saved job' flag. For each, pick CP or AP, justify it with the cost of a stale "
            "answer, and name the quorum or merge strategy - then find the one operation where you would "
            "choose differently under load."
        ),
        "interview": [
            {"q": "Explain CAP and when it actually applies.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "With N=3, which W and R would you pick for a bank balance? Why?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What does PACELC add to CAP?", "company": "Razorpay", "evidence": "COMMON PATTERN"},
        ],
    },
    "test-tdd": {
        "depth": "full",
        "intro": (
            "In one sentence: TDD is a design loop - write one failing test for the next behaviour, make "
            "it pass with the smallest change, then refactor with the suite green. This lesson shows a "
            "real four-cycle log for a slugify function, what makes a test worth keeping, and when TDD "
            "is the wrong tool."
        ),
        "what": (
            "Test-driven development is the alternation of three states: red (a new test fails for the "
            "expected reason), green (all tests pass after a minimal implementation), refactor (the "
            "design improves while every test stays green). The test list - not the code - drives what "
            "you do next. Kent Beck's three laws phrase it strictly: no production code until a failing "
            "test exists, no more test than is needed to fail, no more production code than is needed to "
            "pass. The point is not coverage; it is that the test is a executable specification written "
            "from the caller's point of view, and that testability pressure exposes design problems "
            "early."
        ),
        "why": (
            "Because tests written first are the only tests proven able to fail, they pin the behaviour "
            "you just agreed on, and they force small units with explicit dependencies. The refactor step "
            "is where the payoff compounds: a suite that actually fails on a plausible bug is a licence "
            "to change the implementation. The discipline also has honest limits - TDD does not prove "
            "absence of bugs, does not replace exploratory testing, and can be counterproductive on a "
            "throwaway spike - so knowing when to use it is part of knowing it."
        ),
        "where": [
            "A parser or formatter grown one input at a time",
            "A bug reproduced as a failing test before any fix",
            "A legacy function covered by characterisation tests before refactoring",
            "An API contract where each status code is a test",
            "A data pipeline where each transformation has an example",
            "A library with a public interface and no UI to click through",
        ],
        "how": [
            "Keep a test list: the next behaviours you know you need, in the order you want to learn them.",
            "Pick the smallest item, write one test with a name that states the behaviour and one reason to fail.",
            "Run it and read the failure - it must fail on the assertion, not on an import or typo, or the test proves nothing.",
            "Make it pass with the smallest change; faking a return value is allowed if the next test forces the real thing.",
            "Run the whole suite, not just the new test: a fix that breaks an old test is a design signal.",
            "Refactor now that it is green - rename, extract, remove duplication - and re-run after every step.",
            "When a test is hard to write, treat it as design feedback: hidden dependency, global state, or a function doing too much.",
            "For a bug: write the failing reproduction first, fix it, and keep the test as the regression lock.",
        ],
        "tradeoffs": [
            "Small steps are slower in the moment and faster in review and debugging; large steps feel productive and hide mistakes.",
            "Unit tests localise failures but can miss integration bugs; the pyramid puts fewer, slower, higher tests on top.",
            "Testing through the public interface survives refactors; testing internals is precise but brittle.",
            "Mocks isolate a unit and can encode the wrong assumption about the collaborator; fakes are more realistic and heavier.",
            "TDD on a spike slows discovery; a spike without tests leaves untested code that must not be shipped as-is.",
            "A fast suite is run constantly; a slow one is skipped - speed is a correctness feature.",
        ],
        "architecture": [
            "test list -> one failing test -> minimal code -> green -> refactor",
            "sut (subject under test) with explicit dependencies, ideally pure where possible",
            "test runner: discovers, isolates and reports; fixtures set up and tear down state",
            "assertion library: one failure with expected and actual",
            "suite layers: unit (fast, isolated), integration (real boundaries), end-to-end (few)",
            "coverage/mutation tooling as signals, not as the goal",
        ],
        "worked_example": (
            "The slugify log below is four cycles. Cycle 1: 'Hello' -> 'hello' fails on the identity "
            "function, then lower() passes. Cycle 2: 'Hello World' -> 'hello-world' fails on lower(), "
            "then replace(' ', '-') passes. Cycle 3: '  Hello   World  ' -> 'hello-world' fails badly "
            "('--hello---world--') because replace models spaces as characters, and the better model - "
            "split on runs of whitespace and join - is discovered only because the test failed first. "
            "Cycle 4: punctuation fails, and the regex version passes. The final refactor changes the "
            "implementation again while the four tests stay untouched: that is the invariant TDD buys."
        ),
        "skeleton": r"""import re


def slugify(text):
    # TODO: cycle 1 - only lowercase
    ...


def run_suite(label, fn, cases):
    # TODO: run every case, print PASS/FAIL with expected and actual,
    # then print RED or GREEN with the passed count
    ...


cases = []
# TODO: add one test at a time, run it against the current version,
# watch it fail, then write the next version and run the whole suite.
""",
        "implementation": r"""import re


def slugify_v1(text):
    return text


def slugify_v2(text):
    return text.lower()


def slugify_v3(text):
    return text.lower().replace(" ", "-")


def slugify_v4(text):
    return "-".join(text.lower().split())


def slugify_v5(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def run_suite(label, fn, cases):
    passed = 0
    for text, expected in cases:
        got = fn(text)
        ok = got == expected
        passed += ok
        print(f"  {'PASS' if ok else 'FAIL'} {fn.__name__}: {text!r} -> {got!r} (want {expected!r})")
    print(f"{label}: {'GREEN' if passed == len(cases) else 'RED'} ({passed}/{len(cases)})")


cases = []
print("cycle 1: the first test")
cases.append(("Hello", "hello"))
run_suite("v1", slugify_v1, cases)
run_suite("v2", slugify_v2, cases)

print("cycle 2: spaces are not slugs")
cases.append(("Hello World", "hello-world"))
run_suite("v2", slugify_v2, cases)
run_suite("v3", slugify_v3, cases)

print("cycle 3: leading and repeated spaces")
cases.append(("  Hello   World  ", "hello-world"))
run_suite("v3", slugify_v3, cases)
run_suite("v4", slugify_v4, cases)

print("cycle 4: punctuation")
cases.append(("Hello, World!", "hello-world"))
run_suite("v4", slugify_v4, cases)
run_suite("v5", slugify_v5, cases)

print("refactor: same tests, clearer implementation")
_SEPARATOR = re.compile(r"[^a-z0-9]+")


def slugify(text):
    return _SEPARATOR.sub("-", text.lower()).strip("-")


run_suite("slugify", slugify, cases)""",
        "line_notes": [
            "v1 is deliberately naive: it exists so the first test can fail for the right reason.",
            "Each version keeps the previous tests passing - the suite grows, the old guarantees do not disappear.",
            "The failure message prints both values: a test that only says FAIL forces you to re-run with prints.",
            "Cycle 3 is the useful one: a failing test exposed the wrong model (replace) and the fix was a better one (split/join).",
            "The final refactor changes the implementation with no test change - exactly what a green suite is for.",
        ],
        "expected_output": """cycle 1: the first test
  FAIL slugify_v1: 'Hello' -> 'Hello' (want 'hello')
v1: RED (0/1)
  PASS slugify_v2: 'Hello' -> 'hello' (want 'hello')
v2: GREEN (1/1)
cycle 2: spaces are not slugs
  PASS slugify_v2: 'Hello' -> 'hello' (want 'hello')
  FAIL slugify_v2: 'Hello World' -> 'hello world' (want 'hello-world')
v2: RED (1/2)
  PASS slugify_v3: 'Hello' -> 'hello' (want 'hello')
  PASS slugify_v3: 'Hello World' -> 'hello-world' (want 'hello-world')
v3: GREEN (2/2)
cycle 3: leading and repeated spaces
  PASS slugify_v3: 'Hello' -> 'hello' (want 'hello')
  PASS slugify_v3: 'Hello World' -> 'hello-world' (want 'hello-world')
  FAIL slugify_v3: '  Hello   World  ' -> '--hello---world--' (want 'hello-world')
v3: RED (2/3)
  PASS slugify_v4: 'Hello' -> 'hello' (want 'hello')
  PASS slugify_v4: 'Hello World' -> 'hello-world' (want 'hello-world')
  PASS slugify_v4: '  Hello   World  ' -> 'hello-world' (want 'hello-world')
v4: GREEN (3/3)
cycle 4: punctuation
  PASS slugify_v4: 'Hello' -> 'hello' (want 'hello')
  PASS slugify_v4: 'Hello World' -> 'hello-world' (want 'hello-world')
  PASS slugify_v4: '  Hello   World  ' -> 'hello-world' (want 'hello-world')
  FAIL slugify_v4: 'Hello, World!' -> 'hello,-world!' (want 'hello-world')
v4: RED (3/4)
  PASS slugify_v5: 'Hello' -> 'hello' (want 'hello')
  PASS slugify_v5: 'Hello World' -> 'hello-world' (want 'hello-world')
  PASS slugify_v5: '  Hello   World  ' -> 'hello-world' (want 'hello-world')
  PASS slugify_v5: 'Hello, World!' -> 'hello-world' (want 'hello-world')
v5: GREEN (4/4)
refactor: same tests, clearer implementation
  PASS slugify: 'Hello' -> 'hello' (want 'hello')
  PASS slugify: 'Hello World' -> 'hello-world' (want 'hello-world')
  PASS slugify: '  Hello   World  ' -> 'hello-world' (want 'hello-world')
  PASS slugify: 'Hello, World!' -> 'hello-world' (want 'hello-world')
slugify: GREEN (4/4)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A test passes alone and fails in the full suite. That is almost never the assertion: it is "
            "shared state or order. Check, in order: module-level mutable data (a `cases` list appended "
            "by another test), a database not reset between tests, cached settings or env vars changed "
            "by an earlier test, time or randomness without a freeze, a leaked file or socket, and test "
            "ordering plugins. Reproduce with the two tests in both orders, then with `-p no:randomly`. "
            "The fix is isolation - a fresh fixture per test, no globals, frozen time - not a longer "
            "sleep or a retry. And the opposite bug is worse: a test that can never fail. Prove a test "
            "can fail by mutating the implementation on purpose and watching it go red."
        ),
        "followups": [
            {
                "q": "Isn't writing the test after the code the same thing?",
                "a": "No. A test written after the code has never been seen to fail, so it may assert what the code already does rather than what it should do. Test-first forces you to specify the behaviour from the outside and gives you a failure you have read. Tests-after still catch regressions - they are just weaker specifications and do not drive the design.",
            },
            {
                "q": "How small is a step?",
                "a": "As small as the next thing you can assert. If the next test needs three new concepts, split it. Faking a return value to pass a test is fine: the next test forces the general solution. The cycle should be minutes, not hours - if it is long, the test is too big or the design is fighting you.",
            },
            {
                "q": "What do you mock, and what should you never mock?",
                "a": "Mock the boundary you do not control or cannot afford: network, clock, payment provider, filesystem at the edge. Prefer a fake with real behaviour over a strict mock that encodes call order. Never mock the subject under test or its pure logic - then the test proves nothing about your code. If a unit needs five mocks, it has too many dependencies, which is design feedback.",
            },
            {
                "q": "How do you TDD a bug fix?",
                "a": "Reproduce it as a failing test with the smallest input that shows the bug - it must fail for the bug's reason, not an unrelated one. Then fix, watch it go green, and keep the test forever as a regression lock. This is TDD's best-value use: the test proves the bug existed and that it is fixed, and it prevents the same bug from returning silently.",
            },
            {
                "q": "How do you test non-deterministic or UI-heavy code?",
                "a": "Push determinism to the edges: inject a clock and a random source, assert on the decision rather than the timestamp. For UI, test the state logic as pure functions and keep a few end-to-end tests for wiring; snapshot tests catch changes but need review or they rot. For flaky infrastructure, test the retry/backoff policy with a fake clock, not by sleeping.",
            },
        ],
        "spoken_answer": (
            "TDD is a loop: one failing test for the next behaviour, the smallest change to pass it, then "
            "refactor with everything green. The test is a specification from the caller's side, and "
            "because it failed first I know it can fail. I keep a test list and take the smallest item; "
            "when a test is hard to write I change the design, not the test. It does not prove the "
            "absence of bugs - it is a design and regression tool. For bugs I reproduce first and keep "
            "the test. In this repo the content tests are a good example: they assert invariants over "
            "the whole curriculum - counts, prerequisite closure, five follow-ups per blueprint - so "
            "adding content cannot silently skip the contract."
        ),
        "project_drill": [
            {
                "q": "tests/test_coach_content.py tests that the prerequisite graph is closed and acyclic with a DFS. Why that instead of one example?",
                "a": "Because the property must hold for every topic, including ones added later. The test builds the topic map, asserts every prerequisite exists, then visits with `visiting` (on the current path) and `visited` sets: a prerequisite that is already `visiting` is a cycle. It is a small property test written by hand - any new topic is covered automatically, which no hand-picked example would be.",
            },
            {
                "q": "test_content_has_no_integrity_problems asserts validate() == []. Is that too weak an assertion?",
                "a": "The assertion is one line, but the contract is the aggregator: validate() collects every integrity problem it knows about, so an empty list means all of them passed. The failure message is the list itself, which is readable. It is weaker than separate tests when a failure is hard to localise - but this one prints exactly which rule and slug failed, and the individual rules stay in one place so they cannot drift apart.",
            },
            {
                "q": "tests/conftest.py sets environment variables before importing app modules. Why does that matter for test design?",
                "a": "Tests must be hermetic and order-independent: settings are cached at import, so the env must be decisive before anything reads it. The conftest points the data directory at a temp dir, sets AGENT_LIVE_SUBMIT=0, an unreachable OLLAMA host and a test secret - so no test can touch real data, submit an application or call a real model. That is a fixture doing the job of a sandbox, and it is why the suite can run anywhere.",
            },
            {
                "q": "conftest.py's clean_db drops and recreates every table for each test. What does that trade away?",
                "a": "Speed for isolation. Dropping and creating is slower than rolling back a transaction, but it guarantees no leftover rows or schema changes can leak between tests, which is exactly the class of flakiness that is hardest to debug. The session-scoped temp directory and engine disposal show the other half: expensive setup once, cheap cleanup per test.",
            },
            {
                "q": "tests/test_coach_labs.py test_deep_blueprints_are_full_and_complete loops over every blueprint and asserts five follow-ups. How does that shape new content?",
                "a": "It turns the format into a testable contract: any new deep part must have depth full, non-empty tradeoffs/worked example/debugging/spoken answer/project drill, five answered follow-ups and a known slug. The loop means the test grows with the registry - I do not add a test per file, I add content that must satisfy the same invariant. That is the difference between testing an example and testing the rule.",
            },
        ],
        "exercise": (
            "Small step: add a fifth cycle for 'Cafe  Del Mar' -> 'cafe-del-mar' - predict which version fails and how, then write the next version. Finally, mutate slugify on purpose (return text instead of text.lower()) and confirm the suite goes red: a test you have never seen fail is a rumour."
        ),
        "common_errors": [
            "Writing a test that cannot fail (no assertion, or asserting the mock).",
            "Skipping the red step and never seeing the failure.",
            "Testing internals so every refactor breaks the suite.",
            "Fixing a bug without a reproduction test.",
            "One test asserting five unrelated behaviours, so a failure says nothing.",
            "Letting the suite get slow enough that nobody runs it.",
        ],
        "modifications": [
            "Add a test for non-ASCII input and decide the expected behaviour before changing the implementation.",
            "Replace the case list with pytest.mark.parametrize and compare what the failure output looks like.",
            "Write a mutation: change strip('-') to strip() and find which test (if any) catches it; add the missing test.",
        ],
        "challenge": (
            "Take one function from this repository that has no direct test, write characterisation tests "
            "for its current behaviour (including one edge case you suspect is a bug), then refactor it "
            "under green - or fix the bug with a red test first if the characterisation proves it."
        ),
        "interview": [
            {"q": "Walk me through a TDD cycle on a small function.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you TDD a bug fix?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When is TDD a bad fit?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "fe-css-grid": {
        "depth": "full",
        "intro": (
            "In one sentence: CSS Grid lays out items on a two-dimensional track system whose sizes are "
            "computed from the container, the content and the gaps - in that order. This lesson covers "
            "fr distribution, minmax and the automatic minimum size that causes most grid overflow, "
            "auto-fit versus auto-fill, and a runnable track-sizing simulator."
        ),
        "what": (
            "A grid container (`display: grid`) turns its children into grid items placed into cells "
            "formed by intersections of rows and columns. Tracks are defined explicitly "
            "(grid-template-columns/rows/areas) or created implicitly by auto-placement "
            "(grid-auto-rows/columns). `fr` is a flex factor over the free space left after fixed tracks "
            "and gaps; `minmax(min, max)` sets a floor and a ceiling; `auto-fit`/`auto-fill` repeat "
            "tracks to fill the line. Items can be placed by line number, span, named area or auto-flow, "
            "and aligned with justify/align. It is layout-in (you define the grid first), unlike Flexbox, "
            "which is content-out along a single axis."
        ),
        "why": (
            "Because Grid is how modern page shells and card galleries are built, and its failures are "
            "subtle: a `1fr` column that overflows because its minimum is the content's min-content "
            "width, an `auto-fit` gallery that looks identical to `auto-fill` until the last row is "
            "half empty, or a fixed 240px minimum that overflows a 320px phone. Knowing how tracks are "
            "sized lets you predict the layout instead of adding media queries and `overflow-x: hidden` "
            "until it looks right."
        ),
        "where": [
            "A dashboard shell: sidebar plus content, named areas",
            "A responsive card gallery with repeat(auto-fit, minmax(...))",
            "Form layouts with aligned labels and fields",
            "Data tables and stat tiles that must line up across rows",
            "A media object where only the image column is fixed",
            "Overlaying badges on images with the same grid area",
        ],
        "how": [
            "The container establishes a grid formatting context; the explicit template defines lines and tracks.",
            "Items are placed: explicit position first, then auto-placement fills the remaining cells (row-major by default).",
            "Track sizing: each track starts from its base size - fixed lengths, or the minimum of minmax, or the content's min-content for auto/1fr.",
            "Gaps are subtracted from the container before any free space is distributed to fr tracks.",
            "Free space is distributed among fr tracks in proportion to their flex factors; minmax caps and floors apply.",
            "A plain `1fr` track has an automatic minimum of min-content, so a long unbreakable token can make it wider than its share; `minmax(0, 1fr)` removes that floor.",
            "`repeat(auto-fill, minmax(240px, 1fr))` computes the track count from the container and keeps every track; `auto-fit` collapses the empty ones and the remaining tracks absorb their space.",
            "Items align inside their cells with justify-self/align-self; tracks align inside the container with justify-content/align-content.",
        ],
        "tradeoffs": [
            "Grid for two-dimensional layout and page structure; Flexbox for a row or column of components - using both is normal.",
            "`fr` is intuitive but its automatic minimum surprises; `minmax(0, 1fr)` is explicit and verbose.",
            "auto-fit fills the row with fewer items; auto-fill preserves the rhythm of a fixed number of columns - pick by what an empty track should mean.",
            "A 240px card minimum is comfortable until the viewport is 320px minus padding; `min(240px, 100%)` or a media query handles it.",
            "Dense packing fills holes and can reorder items visually, which hurts keyboard and screen-reader order.",
            "Named areas are readable but rigid; line-based placement is flexible and harder to read.",
            "Explicit rows are predictable; implicit rows need grid-auto-rows or content decides the height.",
        ],
        "architecture": [
            "grid container: establishes tracks, gaps and alignment",
            "grid items: placed into cells; a cell can hold overlapping items in the same area",
            "track sizing algorithm: base sizes -> resolve intrinsic minimums -> distribute free space to fr",
            "explicit grid (template) versus implicit grid (auto rows/columns for placed items)",
            "alignment layers: justify/align-content for tracks, -items for all items, -self for one item",
            "media queries or auto-fit for responsiveness - two different tools for two different jobs",
        ],
        "worked_example": (
            "A 1000px container, gap 16, four equal columns: gaps take 48, leaving 952, so each fr track "
            "is 238. For repeat(auto-fit, minmax(240px, 1fr)) the track count is "
            "floor((1000 + 16) / (240 + 16)) = 3; with five cards each track is 240 + 248/3 = 322.67. "
            "With two cards, auto-fill keeps three tracks (the third empty) while auto-fit collapses it "
            "and the two cards become 492 each - the same markup, a visibly different layout. And "
            "`1fr` with a 500px unbreakable token in a 400px container gives a 500px track (overflow), "
            "while `minmax(0, 1fr)` gives 400 and lets the content wrap or clip."
        ),
        "skeleton": r"""import re


def parse_track(token, min_content):
    # TODO: "240px" -> fixed, "2fr" -> flex with min_content as its floor,
    # "minmax(240px, 1fr)" -> floor 240, flex 1
    ...


def expand(template, container, gap, items, min_content):
    # TODO: handle "repeat(N, ...)", "repeat(auto-fit, ...)", "repeat(auto-fill, ...)"
    # and a plain space-separated list (careful: spaces inside minmax(...))
    ...


def track_sizes(container, template, gap=0, items=1, min_content=0):
    # TODO: subtract gaps, give every track its floor, share the free space by weight
    ...

# Try: 4 equal columns, then auto-fit versus auto-fill with 2 cards,
# then 1fr versus minmax(0, 1fr) with a 500px token.
""",
        "implementation": r"""import re


def tokens(template):
    parts, depth, current = [], 0, ""
    for ch in template:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch.isspace() and depth == 0:
            if current:
                parts.append(current)
                current = ""
        else:
            current += ch
    if current:
        parts.append(current)
    return parts


def parse_track(token, min_content):
    m = re.fullmatch(r"minmax\((\d+)(?:px)?,\s*([\d.]+)fr\)", token)
    if m:
        return {"min": float(m.group(1)), "weight": float(m.group(2))}
    if token.endswith("fr"):
        return {"min": float(min_content), "weight": float(token[:-2])}
    if token.endswith("px"):
        return {"min": float(token[:-2]), "weight": 0.0}
    raise ValueError(f"unsupported track: {token}")


def expand(template, container, gap, items, min_content):
    m = re.fullmatch(r"repeat\((auto-fit|auto-fill|\d+),\s*(.+)\)", template)
    if not m:
        return [parse_track(token, min_content) for token in tokens(template)]
    count_token, inner = m.groups()
    spec = parse_track(inner, min_content)
    if count_token.isdigit():
        return [spec] * int(count_token)
    count = max(1, int((container + gap) // (spec["min"] + gap)))
    if count_token == "auto-fit":
        count = min(count, items)
    return [spec] * count


def track_sizes(container, template, gap=0, items=1, min_content=0):
    specs = expand(template, container, gap, items, min_content)
    total_gap = gap * (len(specs) - 1)
    free = container - total_gap - sum(spec["min"] for spec in specs)
    weight = sum(spec["weight"] for spec in specs)
    sizes = []
    for spec in specs:
        size = spec["min"]
        if free > 0 and weight:
            size += free * spec["weight"] / weight
        sizes.append(round(size, 2))
    return sizes


print("repeat(4, 1fr), 1000px, gap 16:", track_sizes(1000, "repeat(4, 1fr)", gap=16))
print("auto-fit,  5 cards:", track_sizes(1000, "repeat(auto-fit, minmax(240px, 1fr))", gap=16, items=5))
print("auto-fill, 2 cards:", track_sizes(1000, "repeat(auto-fill, minmax(240px, 1fr))", gap=16, items=2))
print("auto-fit,  2 cards:", track_sizes(1000, "repeat(auto-fit, minmax(240px, 1fr))", gap=16, items=2))
print("1fr with a 500px token:", track_sizes(400, "1fr", min_content=500))
print("minmax(0, 1fr) instead:", track_sizes(400, "minmax(0, 1fr)", min_content=500))
print("coach.css .split 2:1:", track_sizes(1200, "minmax(0, 2fr) minmax(0, 1fr)", gap=16))""",
        "line_notes": [
            "tokens() splits on whitespace only at paren depth 0 - `minmax(0, 1fr)` contains a space and is one track, not two.",
            "Every track has a floor: fixed length, minmax minimum, or the item's min-content for a bare fr.",
            "Gaps are subtracted before the free space is shared - that is why fr tracks shrink when gap grows.",
            "The fr share is proportional to the weight, so 2fr gets twice the free space of 1fr, not twice the total.",
            "auto-fit only changes the track count (min with the item count); the sizing after that is identical to auto-fill.",
        ],
        "expected_output": """repeat(4, 1fr), 1000px, gap 16: [238.0, 238.0, 238.0, 238.0]
auto-fit,  5 cards: [322.67, 322.67, 322.67]
auto-fill, 2 cards: [322.67, 322.67, 322.67]
auto-fit,  2 cards: [492.0, 492.0]
1fr with a 500px token: [500.0]
minmax(0, 1fr) instead: [400.0]
coach.css .split 2:1: [789.33, 394.67]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A page scrolls sideways on a phone and the grid is the suspect. First open the grid overlay "
            "in devtools and read the computed track sizes - do not start with overflow-x: hidden, which "
            "only hides the symptom. The usual causes, in order: a bare `1fr` column whose automatic "
            "minimum is a long word, URL or table (fix: minmax(0, 1fr) plus overflow-wrap); a "
            "repeat(auto-fit, minmax(240px, 1fr)) inside a 320px viewport with padding, where the 240px "
            "floor plus gaps is wider than the container (fix: min(240px, 100%) or a smaller minimum); "
            "an image or iframe with intrinsic width (max-width: 100%); a fixed track wider than the "
            "viewport; or a child with width: 100vw. Confirm by toggling one suspect rule at a time and "
            "watching the computed size, then remove the rule that changed it."
        ),
        "followups": [
            {
                "q": "auto-fit versus auto-fill - what actually differs?",
                "a": "Both compute the same maximum number of tracks. auto-fill keeps all of them, so empty tracks still occupy their space and the items keep their column rhythm. auto-fit collapses the empty tracks to zero and the remaining tracks absorb the space, so two cards stretch across the row. If the row is always full, they are identical - the difference only shows when there are fewer items than tracks.",
            },
            {
                "q": "Why does `1fr` overflow with long content, and why does minmax(0, 1fr) fix it?",
                "a": "A flex track's automatic minimum is min-content, so the track cannot shrink below the widest unbreakable word. `minmax(0, 1fr)` sets the floor to 0, allowing the track to shrink to its share; then overflow-wrap or ellipsis decides what the content does. The same fix applies to a grid item with min-width: auto - set min-width: 0 or overflow: hidden on the item.",
            },
            {
                "q": "When do you reach for Flexbox instead of Grid?",
                "a": "When the layout is one-dimensional and driven by content: a toolbar, a row of chips, a media object, aligning a few items inside a card. Grid pays off when rows and columns constrain each other - page shells, card galleries, forms with aligned labels. Mixing is normal: grid for the page, flex for the components inside the cells.",
            },
            {
                "q": "Does Grid change the document's reading order?",
                "a": "The DOM order is the reading and tab order; Grid only changes the visual position. Explicit placement, `order` or `grid-auto-flow: dense` can put an item visually before another while the keyboard and screen reader still follow the DOM - a real accessibility bug. Keep visual order aligned with source order, or fix the DOM instead of the CSS.",
            },
            {
                "q": "justify-items versus justify-content - what is the difference?",
                "a": "justify-items aligns items inside their grid cells; justify-content aligns the whole track set inside the container (only visible when the tracks do not fill it, e.g. fixed-width tracks). The same split exists for align. Confusing them is why 'why won't my centered card center' has a one-word answer: you were moving the tracks, not the item.",
            },
        ],
        "spoken_answer": (
            "Grid is a two-dimensional layout: I define tracks, items are placed into cells, and the "
            "browser sizes the tracks from the container, the content and the gaps. fr shares the free "
            "space left after fixed tracks and gaps; minmax sets a floor and a ceiling. The gotcha is "
            "the automatic minimum of a fr track - it is min-content, so long content overflows unless "
            "I write minmax(0, 1fr). repeat(auto-fit, minmax(240px, 1fr)) is the responsive card recipe: "
            "computed track count, and auto-fit collapses empty tracks while auto-fill keeps them. I "
            "choose Grid for page structure and Flexbox for one-axis components, and I debug overflow "
            "with the grid overlay before hiding it."
        ),
        "project_drill": [
            {
                "q": "app/coach/static/coach.css line 41 uses `minmax(0, 2fr) minmax(0, 1fr)` for `.split`. Why wrap the fr values in minmax(0, ...)?",
                "a": "Because the right column can contain long unbroken strings - slugs, file paths, code - and a bare `1fr` track's automatic minimum is min-content, which would push the left column narrower or overflow the page. Setting the floor to 0 lets the tracks keep their 2:1 share and the content wrap or scroll inside. With a 1200px container and a 16px gap, the tracks are 789.33 and 394.67 - exactly the 2:1 split of the remaining 1184.",
            },
            {
                "q": "Line 42 adds `@media (max-width: 900px) { .split { grid-template-columns: 1fr; } }`. Why a media query instead of auto-fit?",
                "a": "Because this is a structural decision, not a card gallery: below 900px the sidebar under the content is more useful than two cramped columns. auto-fit would decide by the track minimum alone and could keep two columns at a width where the content is unreadable. An explicit breakpoint encodes a design judgement; auto-fit encodes a content-driven one. Both are legitimate - the question is which one you can defend.",
            },
            {
                "q": "Lines 164-165 define `.grid.two` with minmax(320px, 1fr) and `.grid.three` with minmax(240px, 1fr). Where do those numbers come from?",
                "a": "They are the comfortable minimum width of the content, not device widths: a two-up panel needs about 320px to stay readable, a three-up tile about 240px. auto-fit then decides how many fit at the current width, and collapses empty tracks - so a single card in a `.grid.three` fills the row instead of sitting in a third of it. That is why the same class works on every page without a media query per component.",
            },
            {
                "q": "`.dim` at line 117 is `grid-template-columns: 170px 1fr 46px` and line 120 shrinks the fixed tracks at 640px. What is the layout reasoning?",
                "a": "It is a label / bar / number row: the label column must be the same width on every row so the bars start aligned, the bar flexes, and the number needs a fixed slot so it does not jump. Flexbox would need explicit widths anyway and would not align across rows; grid does it with one declaration. At 640px the fixed tracks would eat the bar, so they shrink (120/40) rather than collapsing to one column - the row still reads.",
            },
            {
                "q": "plan.html line 68 uses `class=\"grid two\"` and practice.html line 40 uses `grid three`. How does the same CSS class serve different pages?",
                "a": "Because the class only says how many comfortable columns to aim for; the actual count is auto-fit's decision from the viewport and the minimum. A plan page has wide blocks (two-up), a practice page has compact tiles (three-up). The templates choose the density, the CSS chooses the behaviour, and no page needs its own media query - which is exactly the trade-off of putting the breakpoint in the track minimum instead of in the page.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the container to 320 and the template to "
            "repeat(auto-fit, minmax(240px, 1fr)) with 3 items and explain why the single track is 240, not "
            "320. Finally add a 32px padding to the model (subtract it from the container) and decide "
            "whether the card minimum or the padding should shrink first."
        ),
        "common_errors": [
            "Using overflow-x: hidden instead of finding the track that overflows.",
            "Forgetting that `1fr` has a min-content floor (the minmax(0, 1fr) fix).",
            "Expecting auto-fit and auto-fill to differ when the row is full.",
            "Using grid for a one-dimensional row and fighting alignment all the way.",
            "Confusing justify-items (items in cells) with justify-content (tracks in container).",
            "Visual reordering with dense/order that desynchronises keyboard order.",
        ],
        "modifications": [
            "Add support for `minmax(240px, 2fr)` and verify the weight is relative to the other fr tracks.",
            "Model `gap: 16px 0` (row gap and column gap separately) and print a two-row example.",
            "Add `auto` as a track minimum that uses min_content and show when it overflows.",
        ],
        "challenge": (
            "Take the `.split` layout and make it responsive without a media query, then argue both ways: "
            "which version would you ship for a dashboard, and what would you lose? Prove the claim with "
            "the simulator's numbers at 1200, 900 and 600px."
        ),
        "interview": [
            {"q": "auto-fit versus auto-fill - give an example where it matters.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does a 1fr column overflow, and how do you fix it?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Grid or Flexbox - how do you choose?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
        ],
    },
    "bc-fundamentals": {
        "depth": "full",
        "intro": (
            "In one sentence: a blockchain is an append-only list of hash-linked blocks plus a consensus "
            "protocol that decides which list is canonical. This lesson builds a tiny chain with proof "
            "of work, tampers with it, shows why rewriting costs the whole suffix, and exposes the "
            "serialization bug that makes two different blocks hash identically."
        ),
        "what": (
            "A block is a header plus a list of transactions. The header commits to the parent block's "
            "hash, a Merkle root of the transactions, a timestamp, a difficulty target and a nonce. "
            "Because the parent hash is inside the child's preimage, the chain is a linked list where "
            "every block commits to all history before it. Nodes replicate the chain, validate every "
            "rule (hash linkage, proof of work, signatures, no double spend), and follow the chain with "
            "the most accumulated work. The data structure gives tamper-evidence; consensus gives "
            "agreement on one history among mutually distrusting nodes. It is not magic trust and it is "
            "not encryption - all data is public."
        ),
        "why": (
            "Because the hash-link idea is the part interviews actually probe, and because 'immutable "
            "and unhackable' is the misconception that hides the real failure modes: a 51% attacker can "
            "reorg and double-spend, a bridge or contract bug steals funds, and a phished key ends "
            "everything without touching the chain. Understanding that immutability is economic - the "
            "cost of redoing the suffix versus the value of the reward - is what separates a real answer "
            "from a slogan. The serialization lesson applies far beyond blockchains: hash exactly the "
            "bytes you mean, canonically."
        ),
        "where": [
            "Auditing a transaction history where each entry commits to the previous one",
            "A Merkle proof that one transaction is in a block without downloading all of them",
            "Supply-chain attestations: signed, content-addressed build records",
            "Permissioned ledgers between organisations that do not trust one database owner",
            "Understanding a block explorer: height, parent hash, confirmations",
            "Any append-only log with tamper-evident hashing (even outside crypto)",
        ],
        "how": [
            "Transactions are collected and hashed pairwise into a Merkle root; the header commits to that root.",
            "The header also commits to the parent hash, timestamp, target and a nonce.",
            "Miners vary the nonce until sha256(header) is below the target - proof of work is expensive to produce and trivial to verify.",
            "A node receiving a block checks the parent exists, the hash meets the target, every transaction is valid and nothing is double spent.",
            "The chain with the most cumulative work wins; a fork is resolved when one side extends further.",
            "Editing an old transaction changes the Merkle root, hence the block hash, hence every child's parent field - every later block must be re-mined.",
            "Confirmations are probabilistic finality: each block on top makes a reorg exponentially more expensive; BFT chains can add explicit finality.",
            "Consensus handles the part hashing cannot: who is allowed to append, and how conflicting histories are ranked.",
        ],
        "tradeoffs": [
            "Proof of work: open participation and costly Sybil resistance, at real energy and hardware cost.",
            "Proof of stake: capital cost and no mining race, but needs slashing and weak-subjectivity assumptions for new nodes.",
            "Throughput versus decentralisation: bigger blocks or fewer validators are faster and raise the cost of running a node.",
            "Probabilistic finality (more confirmations) versus instant BFT finality with a validator quorum.",
            "On-chain execution is verifiable and slow; layer-2 rollups move execution off-chain and inherit security from posted data/proofs.",
            "Immutability protects history and also preserves bugs - governance and social forks are the escape hatch, not code.",
            "Public chains are permissionless and exposed; permissioned chains are fast and trust a known validator set.",
        ],
        "architecture": [
            "transactions -> mempool -> block builder/miner -> block",
            "block header: parent hash, Merkle root, timestamp, target, nonce, version",
            "block body: transaction list (or commitments in some designs)",
            "peer-to-peer gossip of blocks and transactions; each node validates independently",
            "consensus: most-work chain (Nakamoto-style) or BFT/leader-based finality",
            "state machine: replaying blocks deterministically turns the chain into a ledger state",
            "light clients: headers plus Merkle proofs instead of the full chain",
        ],
        "worked_example": (
            "The code mines three blocks at difficulty 2 - about 256 hashes expected per block, so the "
            "nonces land at 93, 91 and 410. The chain validates. Appending one fake transaction to block "
            "2 makes it invalid at block 2, because its stored hash no longer matches its header. "
            "Re-mining block 2 fixes that block but block 3's parent pointer is now stale, so the chain "
            "fails at block 3. Rebuilding block 3 restores validity. At difficulty 2 that is a few "
            "milliseconds; at real difficulty it is the entire tail of the chain, which is exactly the "
            "cost consensus turns into a security assumption. The last line shows a different bug: "
            "['x;y'] and ['x', 'y'] serialize to the same header - the hash is fine, the encoding is "
            "ambiguous."
        ),
        "skeleton": r"""import hashlib


def digest(text):
    # TODO: sha256, truncated for display
    ...


class Block:
    # TODO: index, prev, txs, nonce, hash
    # TODO: header() -> the exact bytes/string that gets hashed
    # TODO: mine(difficulty) -> increment nonce until hash starts with zeros
    ...


def check(blocks, difficulty):
    # TODO: verify linkage, content and proof of work; return the first failure
    ...


# Build 3 blocks, validate, edit one, re-mine, rebuild the suffix.
""",
        "implementation": r"""import hashlib


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()[:12]


class Block:
    def __init__(self, index, prev, txs):
        self.index = index
        self.prev = prev
        self.txs = list(txs)
        self.nonce = 0
        self.hash = ""

    def header(self):
        return f"{self.index}|{self.prev}|{';'.join(self.txs)}|{self.nonce}"

    def mine(self, difficulty):
        target = "0" * difficulty
        while True:
            self.hash = digest(self.header())
            if self.hash.startswith(target):
                return self.nonce
            self.nonce += 1


def build_chain(difficulty):
    blocks, prev = [], "0" * 12
    for index, txs in enumerate(
        [["alice->bob: 5"], ["bob->carol: 3"], ["carol->dave: 1"]], start=1
    ):
        block = Block(index, prev, txs)
        block.mine(difficulty)
        blocks.append(block)
        prev = block.hash
    return blocks


def check(blocks, difficulty):
    prev = "0" * 12
    for block in blocks:
        if block.prev != prev:
            return f"INVALID at block {block.index}: prev hash does not match"
        if block.hash != digest(block.header()):
            return f"INVALID at block {block.index}: content changed"
        if not block.hash.startswith("0" * difficulty):
            return f"INVALID at block {block.index}: proof of work missing"
        prev = block.hash
    return "VALID"


chain = build_chain(2)
for block in chain:
    print(f"block {block.index}: nonce={block.nonce} hash={block.hash} prev={block.prev[:8]}")
print("chain:", check(chain, 2))

chain[1].txs.append("mallory->mallory: 999")
print("after editing block 2:", check(chain, 2))

chain[1].mine(2)
print("after re-mining block 2:", check(chain, 2))

chain[2].prev = chain[1].hash
chain[2].mine(2)
print("after rebuilding block 3 too:", check(chain, 2))

a = Block(1, "0" * 12, ["x;y"])
b = Block(1, "0" * 12, ["x", "y"])
print("ambiguous header:", a.header() == b.header(), a.header())""",
        "line_notes": [
            "The header is the hash preimage: everything committed must be in it, and nothing ambiguous.",
            "mine() only changes the nonce; the target check is the entire proof-of-work rule.",
            "check() recomputes the hash instead of trusting block.hash - a stored hash is a cache, not evidence.",
            "Editing block 2 is caught twice: its own content check, then block 3's parent check after re-mining.",
            "The last line proves the encoding bug: two different transaction lists produce the same header.",
        ],
        "expected_output": """block 1: nonce=93 hash=004f7b76035c prev=00000000
block 2: nonce=91 hash=008056fd924d prev=004f7b76
block 3: nonce=410 hash=004e4cb47381 prev=008056fd
chain: VALID
after editing block 2: INVALID at block 2: content changed
after re-mining block 2: INVALID at block 3: prev hash does not match
after rebuilding block 3 too: VALID
ambiguous header: True 1|000000000000|x;y|0""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Two nodes report different hashes for the same block, or a block that looked confirmed is "
            "rejected after a restart. The hash is a function of bytes, so the bug is in the bytes: one "
            "node serializes JSON fields in a different order, hashes decoded values instead of the raw "
            "wire bytes, uses a different integer endianness for the nonce, duplicates the odd Merkle node "
            "by a different rule, or formats the timestamp in local time. The concrete failure in the "
            "code is the ambiguous header: ';'.join(['x;y']) and ';'.join(['x', 'y']) are both 'x;y'. "
            "Diagnose by logging the exact serialized header (repr, not a pretty print), recomputing the "
            "hash on both sides, and diffing field by field. The fix is one canonical serializer used by "
            "both the wire format and the hash, with length-prefixed variable fields or a Merkle root - "
            "plus fixed test vectors so the two implementations cannot drift again."
        ),
        "followups": [
            {
                "q": "Why does changing an old block invalidate every later block?",
                "a": "Each block's hash covers its header, and its header contains the parent's hash. Change a transaction in block 5 and block 5's hash changes, so block 6's parent field no longer matches, and so on. The chain is a commitment to all prior history: tamper-evidence is structural, not a check that someone remembers to run.",
            },
            {
                "q": "What stops someone from just re-mining the chain?",
                "a": "Nothing structural - the code does exactly that and ends VALID. What stops it in a real network is cost plus consensus: re-mining the suffix at current difficulty costs the same work honest miners did, and the rest of the network keeps extending the original chain, so the attacker must outrun everyone to have the most-work chain. The hash chain makes rewriting detectable and expensive; consensus and economics make it unprofitable. A 51% attacker can reorg and double-spend, but cannot forge signatures or steal coins.",
            },
            {
                "q": "What does a Merkle proof prove, and what does it not?",
                "a": "It proves that one transaction is included under a given Merkle root, using O(log n) sibling hashes: the verifier recomputes the path to the root and compares. It does not prove the block is valid, that the transaction is not a double spend, or that the chain is canonical - only inclusion. The header (with the root) must itself be trusted, usually via proof of work and the most-work chain.",
            },
            {
                "q": "Is a blockchain unhackable?",
                "a": "No. The hash links resist silent edits, but keys are phished and stolen, smart contracts and bridges have bugs, exchanges get compromised, and a majority of mining or stake can reorg recent history. A blockchain is a trust-minimising system, not a trust-free one: you still trust cryptography, the protocol, your key management and the economic assumptions. The honest answer names the assumptions.",
            },
            {
                "q": "What does consensus add to the hash-linked data structure?",
                "a": "The structure alone lets anyone build their own valid-looking history. Consensus decides which history is canonical: Sybil resistance (who may propose), fork choice (most work or BFT finality), and incentives (rewarding honest behaviour). Without it you have a tamper-evident log with no agreement on the log - useful for auditing, insufficient for a ledger between strangers.",
            },
        ],
        "spoken_answer": (
            "A blockchain is blocks of transactions linked by hashes: each header commits to the parent "
            "hash and a Merkle root of its transactions, so editing history changes every later block's "
            "parent pointer. Proof of work makes appending costly to fake and cheap to verify; nodes "
            "validate all the rules and follow the most-work chain. I built a tiny chain to show it: "
            "tampering is caught at the block, re-mining it breaks the next block, and rebuilding the "
            "suffix restores validity - which is why security is economic, not just cryptographic. "
            "Consensus adds what hashing cannot: Sybil resistance and agreement on one history. And it "
            "is not unhackable: 51% reorgs, contract bugs, bridge bugs and stolen keys are the real threat "
            "model. The subtle engineering lesson is canonical serialization - hash exactly the bytes "
            "you mean."
        ),
        "project_drill": [
            {
                "q": "app/discovery/base.py hash_url() canonicalizes a URL before sha256. How is that the same lesson as the block header?",
                "a": "Both hash a canonical representation, not raw input. If you hash the raw URL, the same job posted with utm_source or a trailing slash gets a different hash and is stored twice. Canonicalize first, hash second, and the identity follows the meaning. The block version of the same bug is the ambiguous header: the hash is only as meaningful as the serialization it commits to.",
            },
            {
                "q": "canonicalize_url strips tracking parameters, lowercases the host, removes www, forces https and drops the fragment. Why is each safe - or not?",
                "a": "Tracking params and the fragment do not change the resource: the fragment is never sent to the server, and utm_* is marketing metadata - dropping them merges duplicates. Host case and a www prefix are the same host by DNS. Forcing https assumes the same content is served; if http and https are genuinely different, that is a deliberate normalisation risk. The path and meaningful query parameters are kept, because those usually select the resource. The rule: normalise only what provably does not change identity, and document the assumption.",
            },
            {
                "q": "DedupeKey falls back to sha256 of 'company|title|location' lowercased. Why a hash instead of the raw string?",
                "a": "A fixed 64-character key is indexable, comparable and free of separators or weird characters from the source data - the same reason a block hash is the identity of a block rather than its full contents. It is still a commitment: the same triple gives the same key, a different triple gives a different key. Lowercasing before hashing is canonicalization again, so 'Acme' and 'acme' are one identity.",
            },
            {
                "q": "app/db/models.py line 90 makes url_hash unique and indexed. If the code already dedupes, why the constraint?",
                "a": "Because code-level checks race: two discovery workers can both read 'not present' before either inserts. The unique index is the database-level guarantee - the second insert fails instead of creating a duplicate - and the index makes the lookup fast. It is defence in depth: the hash is the key, the constraint is the invariant. The blockchain analogue is that validation is done by every node, not just the block producer.",
            },
            {
                "q": "app/materials/generator.py line 327 stores content_hash = sha256(text) with each generated material. What can that hash prove, and what can it not?",
                "a": "It gives content identity: two stored versions with the same hash hold the same bytes, and a changed hash means changed text - useful for comparison and cache-style dedup. It cannot prove authorship or integrity against an attacker, because anyone can recompute sha256 of modified text; there is no key. That needs a MAC or a signature with a secret or private key. In blockchain terms, it is a hash commitment without consensus - tamper-evident only if the expected hash is stored somewhere the attacker cannot also change.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change difficulty to 3 and time the mining before and after - "
            "explain the factor. Finally fix the ambiguity by length-prefixing each transaction (or by "
            "hashing each transaction first) and show the two blocks now get different headers."
        ),
        "common_errors": [
            "Calling a blockchain 'unhackable' or 'trustless' - it minimises trust, it does not remove it.",
            "Confusing the hash chain (tamper-evident) with consensus (agreement on history).",
            "Hashing a concatenation of variable-length fields without length prefixes or separators that cannot appear in the data.",
            "Trusting a stored hash instead of recomputing it from the content.",
            "Thinking 51% can steal coins - it can reorg and double-spend, not forge signatures.",
            "Assuming immutability means bugs can't be fixed - social forks and governance exist.",
        ],
        "modifications": [
            "Replace the transaction list in the header with a Merkle root and print an inclusion proof for one transaction.",
            "Add a timestamp and a difficulty target to the header and check that both are covered by the hash.",
            "Implement last-write-wins between two competing chains of equal length and explain why 'longest' is really 'most work'.",
        ],
        "challenge": (
            "Write the canonical block serializer for a toy chain: length-prefixed fields, fixed endianness, "
            "no separators that can appear in data. Then build two blocks that collided under the old "
            "serializer and prove they differ under the new one - and add a test vector so a second "
            "implementation cannot disagree."
        ),
        "interview": [
            {"q": "Why does changing an old block invalidate the chain?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is a Merkle root used for?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Is a blockchain immutable? When not?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
