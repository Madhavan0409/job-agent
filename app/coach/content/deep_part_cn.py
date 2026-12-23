"""Deep-topic blueprints, batch CN: frontend, mobile and cloud fundamentals.

Six full-depth entries from the frontend (XSS, design systems, file uploads),
mobile (release and versioning) and cloud/DevOps (Google Cloud, Azure) tracks.
Each follows the hand-written format: the mechanism, real trade-offs, a
runnable pure-Python lesson with its exact output, a debugging case, five
answered follow-ups, a spoken answer and a project drill grounded in this
repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "fe-security-xss": {
        "depth": "full",
        "intro": (
            "In one sentence: XSS happens when untrusted data reaches a sink that interprets it as "
            "code, and the reliable fix is to encode at the sink for its context - not to filter on "
            "the way in. This lesson builds the escaping and URL checks a small renderer needs, shows "
            "exactly where autoescaping stops helping, and ends with a stored-XSS debugging case."
        ),
        "what": (
            "Cross-site scripting is injection into a browser: attacker-controlled data is "
            "interpreted as executable content - HTML, an attribute, a URL, JavaScript or CSS. The "
            "vulnerability lives at the sink (innerHTML, an unescaped template, a javascript: href, a "
            "DOM API), not at the source. The same string is harmless in one context and dangerous in "
            "another."
        ),
        "why": (
            "A comment field, a job title scraped from a posting, a model response or an uploaded "
            "file name can all reach a page. Unescaped, the payload runs with your origin's "
            "privileges: it can call your API, read non-HttpOnly state, rewrite the page or phish the "
            "user. Escaping by context is the primary control; CSP, cookie flags and sanitisation "
            "reduce impact but do not substitute for it."
        ),
        "where": [
            "Comment and profile fields rendered back to the page",
            "Job titles and descriptions imported from external sites",
            "Chat interfaces that render model output as HTML",
            "Uploaded file names and server error messages",
            "Markdown or rich-text rendered in a dashboard",
        ],
        "how": [
            "Classify the sink: HTML text, attribute value, URL, JavaScript, CSS or a DOM API.",
            "Encode for that context: html.escape for HTML text and quoted attributes, a scheme allowlist for URLs, JSON encoding inside scripts, never string-concatenated JavaScript.",
            "Prefer safe sinks: textContent instead of innerHTML, a template engine with autoescape on, DOM APIs that take text nodes.",
            "Sanitise only when HTML input is a requirement - with an allowlist of tags and attributes, and a sanitiser you keep updated.",
            "Add defence in depth: a strict CSP, HttpOnly and SameSite cookies, no inline event handlers.",
            "Test with payloads that break out of each context - quotes, angle brackets, javascript: schemes - not just a <script> tag.",
        ],
        "tradeoffs": [
            "Escaping vs sanitising: escaping makes HTML input impossible; sanitising allows a subset of HTML but is a security-critical parser you must maintain.",
            "Autoescape on vs off: on is safe for HTML but wrong for Markdown or plain text; off moves the responsibility to every call site.",
            "Client-side vs server-side checks: the client is a UX filter; only the server sees the real request.",
            "CSP strictness vs convenience: a nonce-based strict policy breaks inline handlers and many third-party scripts - often the point.",
            "Stored vs reflected vs DOM XSS: stored persists and hits every visitor, reflected needs a crafted link, DOM XSS never reaches the server and is invisible to server-side filters.",
            "Blocklists vs allowlists: blocklists lose to encoding tricks; allowlists fail closed.",
        ],
        "architecture": [
            "source: user input, imported job data, model output, uploaded metadata",
            "sink: HTML text, attribute, URL, script, CSS, DOM API",
            "control at the sink: context-aware encoding, safe DOM API, allowlist sanitiser",
            "defence in depth: CSP, cookie flags, Trusted Types",
            "test: one payload per context plus a browser-level assertion",
        ],
        "worked_example": (
            "The comment 'Nice article <script>steal()</script>' becomes "
            "'Nice article &lt;script&gt;steal()&lt;/script&gt;' in HTML text, so the browser shows "
            "it instead of running it. In an attribute the dangerous character is the quote: "
            "'\" onmouseover=\"steal()' becomes &quot; onmouseover=&quot;steal() and cannot close "
            "the title attribute. The URL check rejects javascript:steal() - and also the padded, "
            "mixed-case '  JaVaScRiPt:steal()' - because it trims and lowercases before comparing the "
            "scheme, while /docs and https://... pass. The manual render shows the same comment "
            "concatenated raw: the script tag is live. Same data, three sinks, three outcomes."
        ),
        "skeleton": """import html


def escape_text(value):
    # TODO: escape for HTML text and quoted attributes
    ...


def render(template, autoescape=True, **values):
    # TODO: escape every value only when autoescape is on
    ...


def safe_url(value):
    # TODO: allow http, https and relative paths only
    ...


comment = 'Nice article <script>steal()</script>'
print(render("<p>{body}</p>", body=comment))
print(render("<p>{body}</p>", autoescape=False, body=comment))
for url in ("https://example.com/a", "javascript:steal()", "  JaVaScRiPt:steal()"):
    print(url, "->", safe_url(url))
""",
        "implementation": """import html


def escape_text(value):
    return html.escape(value, quote=True)


def render(template, autoescape=True, **values):
    data = {
        key: escape_text(str(value)) if autoescape else str(value)
        for key, value in values.items()
    }
    return template.format(**data)


def safe_url(value):
    candidate = value.strip()
    lowered = candidate.lower()
    if lowered.startswith(("http://", "https://", "/")):
        return candidate
    return "#blocked"


comment = 'Nice article <script>steal()</script>'
print("escaped:", escape_text(comment))
print("auto   :", render("<p>{body}</p>", body=comment))
print("manual :", render("<p>{body}</p>", autoescape=False, body=comment))

attr = '" onmouseover="steal()'
print("attr   :", f'<input title="{escape_text(attr)}">')

for url in ("https://example.com/a", "javascript:steal()", "/docs", "  JaVaScRiPt:steal()"):
    print("url    :", repr(url), "->", safe_url(url))""",
        "line_notes": [
            "html.escape(quote=True) encodes &, <, >, double and single quotes - the quote matters inside attributes.",
            "The auto and manual branches render the same template: the template is not the control, the encoding is.",
            "safe_url trims and lowercases before the scheme check, so a padded mixed-case javascript: cannot slip through an exact-prefix test.",
            "An allowlist of schemes fails closed; a blocklist of 'javascript:' fails open on whitespace, entities or case tricks.",
            "Escaping is per context: the same function would be wrong inside a <script> block, where JSON encoding is required.",
        ],
        "expected_output": """escaped: Nice article &lt;script&gt;steal()&lt;/script&gt;
auto   : <p>Nice article &lt;script&gt;steal()&lt;/script&gt;</p>
manual : <p>Nice article <script>steal()</script></p>
attr   : <input title="&quot; onmouseover=&quot;steal()">
url    : 'https://example.com/a' -> https://example.com/a
url    : 'javascript:steal()' -> #blocked
url    : '/docs' -> /docs
url    : '  JaVaScRiPt:steal()' -> #blocked
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dashboard shows a job title as an alert box. The title came from an imported posting "
            "and was written with innerHTML. First reproduce with a harmless payload like <b>x</b>: if "
            "it renders bold, the sink parses HTML. Then check whether the value was stored (stored "
            "XSS) or reflected, and search the rendering path for innerHTML, insertAdjacentHTML and "
            "|safe. Fix at the sink - textContent or context-aware escaping - not by stripping "
            "'<script>' at the source, because <img src=x onerror=...> needs no script tag. Add a "
            "strict CSP as defence in depth and a regression test that asserts the node's textContent "
            "equals the payload and that it contains no element."
        ),
        "followups": [
            {
                "q": "Why isn't escaping once at input time enough?",
                "a": "Because the same value may be stored and later used in several contexts. Encoding at input mangles the data for other uses and still fails when the sink changes. Encode at output, for the specific context - that is the only place that knows what the context is.",
            },
            {
                "q": "Is React immune to XSS?",
                "a": "No. JSX text and most props are escaped, but dangerouslySetInnerHTML, a javascript: href, or writing innerHTML through a ref bypass the protection. Framework defaults shrink the attack surface; they do not remove the sinks.",
            },
            {
                "q": "What does CSP actually protect against?",
                "a": "It limits where scripts can load from and whether inline scripts run, which blocks many injected payloads and reduces blast radius. It does not stop HTML injection itself, and a permissive policy (unsafe-inline, wildcard sources) provides little.",
            },
            {
                "q": "How do you safely render Markdown from users?",
                "a": "Render with a configured renderer, then sanitise the HTML output with an allowlist - no scripts, no event handlers, safe URL schemes. Keep the autoescape decision explicit and never pass raw Markdown output into the page as trusted HTML.",
            },
            {
                "q": "What is DOM XSS and why do server-side filters miss it?",
                "a": "The payload never reaches the server: JavaScript reads location.hash or a stored JSON value and writes it into an HTML sink. Only client-side analysis - or safe sinks plus Trusted Types - catches it. Server logs show nothing suspicious.",
            },
        ],
        "spoken_answer": (
            "XSS is injection into the browser: untrusted data reaches a sink that treats it as code. "
            "The key idea is that safety is a property of the sink and its context, not of the string. "
            "HTML text, an attribute, a URL and a script block all need different encoding, so I encode "
            "at output. I prefer safe sinks - textContent, autoescaping templates - and I sanitise only "
            "when rich HTML is a real requirement. CSP and cookie flags are defence in depth, not the "
            "fix. In this repo the HTML templates autoescape while the Markdown environment deliberately "
            "does not, which is exactly the kind of boundary I want documented and tested."
        ),
        "project_drill": [
            {
                "q": "app/materials/generator.py builds two Jinja environments: one with select_autoescape(['html', 'xml']) and one with autoescape=False for Markdown. Why is that split correct - and what does it cost?",
                "a": "HTML templates (resume.html, cover_letter.html) are parsed as HTML, so autoescape turns untrusted values into text instead of markup. package.md.j2 is Markdown: escaping would mangle its syntax, so autoescape is off - but that means raw HTML inside the values survives into the rendered Markdown. The cost is that the Markdown path must receive trusted profile data, or its HTML output must be sanitised before it is shown.",
            },
            {
                "q": "app/domain/text.py clean_text calls html.unescape before stripping tags. Why that order?",
                "a": "Because entity-encoded markup - &lt;script&gt; - only becomes a real tag after unescaping. Unescape first, then remove script/style blocks and tags: the encoded payload is removed too. The reverse order would leave encoded tags in the text, which a browser could decode later. And clean_text is for text, not for safe HTML output: the escaping still has to happen at the sink.",
            },
            {
                "q": "app/api/static/app.js never writes innerHTML; the copy helper reads data-copy and sets textContent. Why does that matter?",
                "a": "textContent creates a text node - the browser never parses the value as markup - so a copied value containing <img onerror=...> stays inert. innerHTML would parse it. The data-copy attribute is safe by itself because attributes are not executed, but the template that writes the attribute must still escape the value. The sink decides.",
            },
            {
                "q": "app/api/templates/harness.html renders {{ job.title }} and {{ job.company }} - values that originate outside the app - through Jinja2Templates. Where does autoescape protect you, and where would it not?",
                "a": "Starlette's Jinja2Templates uses select_autoescape() by default, so values in HTML text and quoted attributes are escaped: job.title cannot open a tag. It would not protect a value placed inside a <script> block, a URL such as href=\"{{ url }}\" (javascript: survives escaping), inside the inline <style>, or a |safe filter. The rule is per context, not per template engine.",
            },
            {
                "q": "app/integrations/gmail.py strips tags from email HTML and app/coach/company.py parses HTML with BeautifulSoup. Where is the XSS risk in that pipeline?",
                "a": "Email HTML is untrusted. Regex tag-stripping is fine for extracting text, but it is not a sanitiser: attributes and malformed markup can survive. If any of that HTML is ever rendered in the dashboard, it must go through an allowlist sanitiser or be inserted as text. Never pass it to |safe or innerHTML - the safe pattern in this repo is app.js writing textContent.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then remove quote=True from html.escape and explain "
            "which line changes and why. Finally add a payload that tries to break out of an <a href> "
            "and confirm safe_url blocks it."
        ),
        "common_errors": [
            "Relying on a blocklist of <script>",
            "Escaping for HTML text and reusing the result in an attribute or URL",
            "Passing Markdown or HTML through |safe",
            "Assuming a framework removes every sink",
            "Trusting the file extension or the client's content type",
        ],
        "modifications": [
            "Add a safe attribute helper that only allows keys matching [a-z-]+.",
            "Add JSON encoding for a <script> context and compare it with html.escape.",
            "Write a payload table with the expected encoding per context and assert it.",
        ],
        "challenge": (
            "Build a tiny comment renderer with two modes - plain text and an allowlist of <b>, <i> "
            "and <a href> - and prove with tests that an onerror payload survives neither mode and "
            "that a javascript: href is neutralised in the second."
        ),
        "interview": [
            {"q": "Where does XSS live: input or output?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you fix a stored XSS in a job title field?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between escaping and sanitising?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "fe-design-systems": {
        "depth": "full",
        "intro": (
            "In one sentence: a design system is the shared layer between design decisions and "
            "product code - tokens that name decisions, primitives that consume them, and a versioning "
            "policy that keeps consumers working. This lesson builds a primitive/semantic token layer "
            "and an intent-based button, then changes the theme without touching the component."
        ),
        "what": (
            "A design system is more than a component library. It is design tokens (primitive values "
            "plus semantic aliases), component primitives with intent-based APIs, accessibility built "
            "into those primitives, documentation, and a versioning policy. Tokens centralise "
            "decisions; components centralise behaviour and semantics."
        ),
        "why": (
            "Without it, every page re-decides spacing and colour, dark mode becomes a per-selector "
            "patch, and accessibility is re-implemented - or forgotten - per screen. A token layer "
            "makes a decision once and changes it everywhere; primitives keep behaviour consistent "
            "while pages stay small. The failure mode is a 'system' that is only a pile of components: "
            "inconsistent styling comes back the moment a page needs something the library lacks."
        ),
        "where": [
            "A dashboard with light and dark themes",
            "Buttons, inputs and badges repeated across pages",
            "A marketing site and an app sharing brand tokens",
            "A PWA with OS-level manifest colours",
            "Several teams consuming one component package",
        ],
        "how": [
            "Name primitives by value (blue.600, space.4) and semantics by intent (color.action, space.sm).",
            "Components consume semantic tokens only - a theme then changes aliases, not components.",
            "Resolve aliases at render time (CSS variables) or build time (JSON/Sass), and know which you chose.",
            "Expose intent variants (primary, ghost) instead of raw style props.",
            "Put accessibility - labels, focus, required, roles - in the primitive so pages cannot forget it.",
            "Version the token API: add, migrate, deprecate, remove.",
        ],
        "tradeoffs": [
            "Primitive vs semantic tokens: primitives are stable but meaningless to a component; semantics are meaningful but add indirection.",
            "CSS variables vs build-time tokens: runtime theming vs type safety and explicit failure for missing tokens.",
            "Few flexible components vs many specific ones: flexibility hides misuse; specificity multiplies maintenance.",
            "In-repo tokens vs a published package: a package needs versioning and release overhead; in-repo couples every consumer.",
            "Documentation-first vs code-first: docs drift, but code without docs gets misused. Generate what you can.",
            "Strict variants vs escape hatches: a style prop is convenient and destroys consistency; a documented override is a compromise.",
        ],
        "architecture": [
            "primitives: raw scales (colour, spacing, type, radius, z-index)",
            "semantic layer: intent aliases that reference primitives",
            "theme: overrides semantic aliases (light, dark, brand)",
            "components: consume semantics, expose intent variants, own accessibility and states",
            "docs + versioning: token reference, changelog, deprecation policy",
        ],
        "worked_example": (
            "primary resolves padding space.sm -> 4px, background color.action -> blue.600 -> #1d4ed8 "
            "and text color.surface -> white. ghost uses the same action colour for text but a "
            "transparent background. Changing the primitive blue.600 to #0ea5e9 changes every "
            "component that references color.action - proof that components depend on the alias, not "
            "the value. Remapping color.action to color.text shows a semantic change: the chain "
            "resolves to slate.900 and the button follows with no component edit."
        ),
        "skeleton": """PRIMITIVES = {"blue.600": "#1d4ed8", "white": "#ffffff"}
SEMANTIC = {"color.action": "blue.600", "color.surface": "white", "space.sm": "4px"}


def resolve(name, tokens):
    # TODO: follow aliases until you reach a value
    ...


def button(variant, tokens):
    # TODO: read semantic tokens only, return a style dict
    ...


tokens = {**PRIMITIVES, **SEMANTIC}
print(button("primary", tokens))
# TODO: change a primitive, then a semantic alias, and print both results
""",
        "implementation": """PRIMITIVES = {
    "blue.600": "#1d4ed8",
    "slate.900": "#0f172a",
    "white": "#ffffff",
}

SEMANTIC = {
    "color.action": "blue.600",
    "color.text": "slate.900",
    "color.surface": "white",
    "space.sm": "4px",
}


def resolve(name, tokens):
    while isinstance(tokens.get(name), str) and tokens[name] in tokens:
        name = tokens[name]
    return name, tokens[name]


def button(variant, tokens):
    styles = {"padding": resolve("space.sm", tokens)[1]}
    if variant == "primary":
        styles["background"] = resolve("color.action", tokens)[1]
        styles["color"] = resolve("color.surface", tokens)[1]
    elif variant == "ghost":
        styles["background"] = "transparent"
        styles["color"] = resolve("color.action", tokens)[1]
    return styles


tokens = {**PRIMITIVES, **SEMANTIC}
print("primary:", button("primary", tokens))
print("ghost  :", button("ghost", tokens))

tokens["blue.600"] = "#0ea5e9"
print("after primitive change:", button("primary", tokens)["background"])

tokens["color.action"] = "color.text"
name, value = resolve("color.action", tokens)
print("after semantic remap :", name, "->", value)
print("button now           :", button("primary", tokens)["background"])""",
        "line_notes": [
            "resolve follows the alias chain, so a component never needs to know whether a token is direct or indirect.",
            "button reads only semantic names (color.action, space.sm); primitives remain an implementation detail.",
            "The theme is just a dict: light and dark are different overrides of the same semantic keys.",
            "Changing a primitive propagates to every alias that points at it - that leverage is also the risk.",
            "Remapping a semantic token changes meaning without touching a single component.",
        ],
        "expected_output": """primary: {'padding': '4px', 'background': '#1d4ed8', 'color': '#ffffff'}
ghost  : {'padding': '4px', 'background': 'transparent', 'color': '#1d4ed8'}
after primitive change: #0ea5e9
after semantic remap : slate.900 -> #0f172a
button now           : #0f172a
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A dark-mode button is unreadable: white text on a light background. Inspect resolved "
            "values, not the CSS rules: color.on-action was defined in light mode but never overridden "
            "in the dark block, so it still points at white. The component is fine; the theme is "
            "incomplete. First print every semantic token under both themes and diff the keys - a "
            "missing override shows as an unchanged value. Then check the alias chain for a cycle "
            "(a -> b -> a), which would hang or fall back silently. Fix by completing the theme, add a "
            "contract test that every semantic token resolves under every theme, and a contrast check "
            "for text/background pairs."
        ),
        "followups": [
            {
                "q": "Are design tokens the same as CSS variables?",
                "a": "No. CSS variables are one delivery mechanism; tokens also exist as JSON, Sass or platform constants. Tokens are the decision; variables are how a browser gets them at runtime.",
            },
            {
                "q": "How do you handle a one-off design that does not fit the system?",
                "a": "First decide whether it is a missing variant or a genuinely new pattern. If it is one-off, keep it local and document it; if it repeats twice, it is a candidate for the system. Forcing everything into a variant is how systems become unusable.",
            },
            {
                "q": "What is the difference between a design system and a component library?",
                "a": "A library is code. A system also includes tokens, usage rules, accessibility, documentation and versioning. A library without tokens and docs is a pile of components.",
            },
            {
                "q": "How do you version tokens without breaking consumers?",
                "a": "Treat them as an API: additive changes are minor, renames and removals are major. Keep deprecated aliases for a window, grep every consumer, and remove only when the count reaches zero.",
            },
            {
                "q": "Why put accessibility in primitives?",
                "a": "Because every page that re-implements a control forgets something - a label, a focus ring, aria-invalid. A primitive tested once is fixed once, and pages cannot opt out.",
            },
        ],
        "spoken_answer": (
            "I treat a design system as three layers: tokens, primitives and a versioning policy. "
            "Primitive tokens hold raw values; semantic tokens name intent and point at primitives. "
            "Components read semantic tokens only, so a theme change is an override of aliases, not a "
            "rewrite of components. The component API exposes intent - primary, ghost - rather than "
            "raw CSS, and accessibility lives in the primitive because that is the only place it is "
            "tested once. The trade-offs are indirection versus meaning, runtime variables versus "
            "build-time safety, and flexibility versus consistency. If I can change a brand colour in "
            "one place and every screen follows without touching a component, the token layer is "
            "doing its job."
        ),
        "project_drill": [
            {
                "q": "app/api/static/style.css defines colours as custom properties on :root and redefines them inside @media (prefers-color-scheme: dark). Why is that a token layer rather than a theme hack?",
                "a": "Every rule consumes var(--bg), var(--accent) and so on; the dark block changes values, not consumers. That is the definition of a token layer - one place decides, many places use. A hack would override individual selectors; this overrides the decision once.",
            },
            {
                "q": "app/api/templates/base.html is extended by every page. How is that like a component primitive, and what is the contract?",
                "a": "It owns the document shell (meta tags, stylesheet, nav, flash, footer) and exposes blocks (title, head, content). Pages supply content, not layout. Like a Button with variants, the caller expresses intent and the primitive owns the styling - a page that re-implements the header breaks the contract.",
            },
            {
                "q": "manifest.webmanifest hardcodes theme_color #0f172a while style.css has --bg: #f4f7f9 in light mode and #0e171c in dark. Is that a design-system violation?",
                "a": "It is a boundary, not a violation: the manifest is JSON read by the browser or OS before any page CSS exists, so it cannot read a CSS variable. The duplication is real though - change the palette and the splash screen drifts. The honest fix is to generate the manifest from the same token source at build time, or document that it is a separate surface.",
            },
            {
                "q": "harness.html marks the resume field with <span class=\"req\">*</span> and the input with required. Why is that accessibility-in-primitives rather than decoration?",
                "a": "The asterisk is visual; required is what the browser and assistive technology act on, and the label is linked with for/id. If the primitive only drew a red star, a screen-reader user would not know the field is required. Semantics belong in the primitive, not in each page.",
            },
            {
                "q": "How would you version a token change in this repo without breaking pages?",
                "a": "Treat tokens as an API: add the new token, migrate consumers, then remove the old one after a deprecation window. A rename is a breaking change; a value change is a patch. Because CSS variables fail silently (var(--missing) resolves to nothing), grep every consumer and keep the old alias until the count is zero.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a danger variant that uses color.danger and check that "
            "changing its primitive updates it. Finally write a dark theme dict that overrides only "
            "the semantic layer and print both themes."
        ),
        "common_errors": [
            "Colour and spacing hardcoded inside components",
            "A component API that takes CSS properties instead of intent",
            "Dark mode implemented as per-selector overrides",
            "Tokens renamed without migrating consumers",
            "Accessibility added by pages instead of primitives",
        ],
        "modifications": [
            "Add a contrast calculation for text/background token pairs.",
            "Add a size variant that maps to a spacing scale.",
            "Generate the manifest theme colour from the token source and compare it with manifest.webmanifest.",
        ],
        "challenge": (
            "Design a token API for a small dashboard: primitives, semantic aliases, light and dark "
            "themes, three component variants - and a contract test that every semantic token "
            "resolves in every theme."
        ),
        "interview": [
            {"q": "Design a design system for a 20-page dashboard", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do tokens support dark mode?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you not build a design system?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "fe-file-uploads": {
        "depth": "full",
        "intro": (
            "In one sentence: an upload is untrusted bytes crossing a boundary, so the server must "
            "bound the size, sniff the real type, scan, rename and store it somewhere that is not "
            "served as a web page. This lesson implements the accept/reject pipeline and a chunked "
            "stream, with exact output for a valid PDF, a valid PNG, a lying extension and an "
            "oversized file."
        ),
        "what": (
            "A file upload moves bytes from a browser to a server - multipart/form-data or a streamed "
            "body - and then into storage. The hard part is not the transfer: it is deciding what the "
            "file really is, whether it is safe, where it lives and how the user learns what happened."
        ),
        "why": (
            "Uploads are both a UX path (resumes, images, imports) and an attack surface: oversized "
            "payloads, lying extensions, polyglot files, path-traversal names and files served back as "
            "executable HTML. Validating only in the browser or only by extension is the classic "
            "mistake. The server must sniff, bound, scan, rename and store outside the web root."
        ),
        "where": [
            "Resume upload on an application form",
            "Document import for a RAG assistant",
            "Avatar and profile images",
            "CSV imports for analytics",
            "Attachments in a chat app",
        ],
        "how": [
            "Client: choose the file, check size and type for fast feedback, show progress, send multipart or a resumable stream.",
            "Server: enforce a body-size limit at the proxy and in the app before reading everything.",
            "Sniff the real type from magic bytes and compare it with the declared type and extension.",
            "Never use the client filename for storage: derive a name from a hash or UUID plus an allowlisted extension.",
            "Scan for malware, store outside the web root or in object storage, and serve through an authorised route with a safe content type.",
            "Return an id and metadata; keep progress, retry and resume state for large files.",
        ],
        "tradeoffs": [
            "Memory vs disk: reading the whole upload into memory is simple and dangerous; spooling to disk bounds RAM but needs cleanup.",
            "Magic bytes vs extension vs declared type: magic bytes are the strongest cheap signal, but polyglots can still pass.",
            "Synchronous vs asynchronous scanning: inline is simple but slow; queue-based returns an id earlier but needs a pending state.",
            "Single request vs resumable chunks: one request is simpler; resumability costs protocol and state but survives flaky networks.",
            "Private storage vs CDN: private needs an authorised route per download; public is fast and leaks.",
            "Strict allowlists vs permissive acceptance: strict rejects legitimate files; permissive invites the attack.",
        ],
        "architecture": [
            "client: input[type=file] -> client-side hint -> multipart or chunked stream",
            "edge: proxy body limit, timeouts, TLS",
            "application: authenticate -> bound size -> sniff type -> scan -> rename -> store -> return id",
            "storage: object store or a data directory outside the web root",
            "download: authorised route -> Content-Type plus Content-Disposition: attachment",
        ],
        "worked_example": (
            "A 14-byte PDF passes: magic bytes are %PDF and the size is under 32, so it is stored under "
            "a hash-derived name with a .pdf extension. A PNG is accepted the same way with .png. A "
            "30-byte HTML file named resume.pdf is rejected - the extension lied and the sniffed type is "
            "text/html. A 36-byte PDF is rejected for size even though the type is right. Streaming the "
            "good file in 6-byte chunks prints progress 6/14, 12/14, 14/14 without buffering the file."
        ),
        "skeleton": r"""ALLOWED = {"application/pdf", "image/png"}
MAX_BYTES = 32


def sniff(data):
    # TODO: magic bytes -> real type (PDF, PNG, HTML, unknown)
    ...


def accept(filename, data):
    # TODO: size + type checks, generated storage name or errors
    ...


def stream(data, size=6):
    # TODO: yield offset, chunk, progress
    ...


good = b"%PDF-1.4\nsmall"
fake = b"<html><script>alert(1)</script>"
big = b"%PDF" + b"x" * 32
print(accept("resume.pdf", good))
print(accept("resume.pdf", fake))
print(accept("resume.pdf", big))
for offset, chunk, progress in stream(good):
    print("chunk", offset, chunk, progress)
""",
        "implementation": r"""import hashlib

ALLOWED = {"application/pdf", "image/png"}
MAX_BYTES = 32
EXTENSION = {"application/pdf": ".pdf", "image/png": ".png"}


def sniff(data):
    if data.startswith(b"%PDF"):
        return "application/pdf"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.lstrip().lower().startswith((b"<html", b"<!doctype html", b"<script")):
        return "text/html"
    return "application/octet-stream"


def accept(filename, data):
    errors = []
    kind = sniff(data)
    if len(data) > MAX_BYTES:
        errors.append(f"too large: {len(data)} > {MAX_BYTES}")
    if kind not in ALLOWED:
        errors.append(f"type not allowed: {kind}")
    if errors:
        return {"ok": False, "errors": errors, "stored_as": None}
    stored = hashlib.sha256(data).hexdigest()[:12] + EXTENSION[kind]
    return {"ok": True, "errors": [], "stored_as": stored}


def stream(data, size=6):
    for offset in range(0, len(data), size):
        chunk = data[offset:offset + size]
        yield offset, chunk, f"{offset + len(chunk)}/{len(data)}"


good = b"%PDF-1.4\nsmall"
png = b"\x89PNG\r\n\x1a\n" + b"data"
fake = b"<html><script>alert(1)</script>"
big = b"%PDF" + b"x" * 32

print("good:", accept("resume.pdf", good))
print("png :", accept("photo.png", png))
print("fake:", accept("resume.pdf", fake))
print("big :", accept("resume.pdf", big))
for offset, chunk, progress in stream(good):
    print("chunk", offset, chunk, progress)""",
        "line_notes": [
            "sniff looks at the bytes, not the filename or the client's content type - both are attacker-controlled.",
            "The size check happens before any storage decision; a rejected file never gets a stored name.",
            "The stored name is derived from content, so identical uploads deduplicate and ../../x.pdf cannot survive.",
            "ALLOWED is an allowlist: unknown types fail closed.",
            "stream yields offset and progress, which is what a progress bar needs without buffering the file.",
        ],
        "expected_output": r"""good: {'ok': True, 'errors': [], 'stored_as': '4621afa2c8a1.pdf'}
png : {'ok': True, 'errors': [], 'stored_as': '0a8658df1c97.png'}
fake: {'ok': False, 'errors': ['type not allowed: text/html'], 'stored_as': None}
big : {'ok': False, 'errors': ['too large: 36 > 32'], 'stored_as': None}
chunk 0 b'%PDF-1' 6/14
chunk 6 b'.4\nsma' 12/14
chunk 12 b'll' 14/14
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Users report that a 'PDF' upload opens blank and sometimes runs a script. It was accepted "
            "because the code checked filename.endswith('.pdf'). Hex-dump the first bytes: the file is "
            "HTML. Then check how it is served - if it comes back as Content-Type: text/html from the "
            "app's origin, it is stored XSS. Fix in order: validate magic bytes on upload, store under "
            "a generated name with an allowlisted extension, serve with the sniffed type and "
            "Content-Disposition: attachment (or a sandboxed origin), and scan. Add regression tests "
            "with a PDF-named HTML file and an oversized file; assert both are rejected and that "
            "nothing is written for them."
        ),
        "followups": [
            {
                "q": "Why is checking the extension in the browser useless?",
                "a": "Because accept and the File API's type are hints the client controls. A curl request can send anything. The server must re-check.",
            },
            {
                "q": "How would you upload a 1 GB file reliably?",
                "a": "Chunk it or use a resumable protocol, persist per-chunk state, checksum each chunk and the whole file, retry with backoff, and finalise only when every chunk is present. Bound the total size and clean up abandoned sessions.",
            },
            {
                "q": "Where should uploaded files live?",
                "a": "Outside the web root or in object storage - never in a directory served as static assets. Downloads go through an authorised route that sets a safe content type and disposition.",
            },
            {
                "q": "Is a magic-byte check enough?",
                "a": "No. It stops extension spoofing but not polyglots or malicious PDFs and office macros. Add a malware scanner, an allowlist, size limits and safe serving. Treat the file as untrusted forever.",
            },
            {
                "q": "How do you test an upload path?",
                "a": "Table-driven tests with real byte fixtures: valid, wrong magic bytes, oversized, empty, a path-traversal filename, duplicate content. Assert the stored name, the rejection reason, and that nothing is persisted for rejects.",
            },
        ],
        "spoken_answer": (
            "An upload is untrusted input that happens to be a file. The browser can check size and "
            "type for UX, but the server re-does everything: bound the size at the proxy and the app, "
            "sniff magic bytes instead of trusting the extension, scan for malware, generate a storage "
            "name from a hash or UUID, and keep the file outside the web root or in object storage. "
            "Downloads go through an authorised route with a safe content type and attachment "
            "disposition. Large files need chunking, progress, retries and resume state. The trade-offs "
            "are memory versus disk, inline versus queued scanning, and strict versus permissive "
            "acceptance. In this repo the harness form accepts a resume, but the route only checks the "
            "filename - the exact gap this topic is about."
        ),
        "project_drill": [
            {
                "q": "app/api/routes.py accepts resume: UploadFile but only checks resume.filename. What validation is missing before the file is trusted?",
                "a": "Everything after presence: a size limit, a content-type and magic-byte check, a malware scan, a generated storage name - and actually reading the bytes. The handler never touches resume.file, so the upload is validated by name only: a file called resume.pdf containing HTML passes. The fix is to read a bounded number of bytes, sniff the type, reject mismatches, store under a hash or UUID outside the web root, and only then record it.",
            },
            {
                "q": "harness.html sets accept='.pdf,.docx,.html'. Why is that not a security control - and why is .html a risky type to accept?",
                "a": "accept is a browser hint; any HTTP client can post any bytes, so the server must re-validate. Accepting .html is risky because an uploaded HTML file served back inline from the app's origin is stored XSS. Either reject it, or store it with a non-executable content type and Content-Disposition: attachment.",
            },
            {
                "q": "app/config.py keeps documents under %LOCALAPPDATA%/job-agent/documents, outside the repo and outside app/api/static. Why is that separation a security property?",
                "a": "Anything under a mounted StaticFiles directory is served to anyone who can reach the app; uploaded documents are user data and must not be. Keeping them in the data dir means access goes through an explicit route with an allowlist, and the files never become web assets. It also keeps personal documents out of Git.",
            },
            {
                "q": "app/apply/adapters/generic_form.py locates the resume input by label text and refuses to guess: if a required file field is not filled it returns unknown_fields. Why is refusing better than uploading to the first file input?",
                "a": "A form can have several file inputs - resume, cover letter, portfolio. Uploading the resume to the wrong one leaks the document or fails the application. Label text with an explicit unknown fallback keeps the agent honest and lets a human intervene. It is the same 'validate, do not assume' rule as the server side.",
            },
            {
                "q": "app/materials/generator.py renders profile text into resume.html. Where does escaping matter and where does it not?",
                "a": "The HTML template needs autoescaping because values can contain < and &. The Markdown template deliberately does not autoescape, so raw HTML in a value survives - that path needs trusted input or later sanitisation. And the DOCX output is not HTML at all: python-docx adds text runs, so the analogous rule is to add text as text, never as raw XML.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then raise MAX_BYTES to 40 and predict which two cases "
            "change. Then craft a polyglot that starts with %PDF and explain why magic bytes alone "
            "would accept it."
        ),
        "common_errors": [
            "Trusting the file extension or the browser content type",
            "Storing the original filename",
            "Saving under the web root",
            "Buffering the whole upload in memory",
            "No size limit before reading",
        ],
        "modifications": [
            "Add a per-type size limit (images smaller than documents).",
            "Add a chunk checksum and a final hash comparison.",
            "Add an authorised download route that sets Content-Disposition: attachment.",
        ],
        "challenge": (
            "Implement a resumable upload session: create -> upload chunks with offsets -> verify a "
            "final hash -> finalise or expire. Show how a duplicate chunk and a missing chunk are "
            "handled."
        ),
        "interview": [
            {"q": "How would you upload a 1 GB file reliably?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you prevent stored XSS through uploads?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Where do you validate file type, and why?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "mob-app-release": {
        "depth": "full",
        "intro": (
            "In one sentence: a release is a signed artifact with a strictly increasing build number, "
            "a staged exposure, a monitored crash signal and a plan for the case where the build is "
            "bad - because users cannot be downgraded on demand. This lesson models version bumps, "
            "versionCode monotonicity and a rollout that halts before 100%."
        ),
        "what": (
            "App release is the pipeline that turns a commit into an installable artifact: signing, a "
            "monotonic build number plus a user-facing version, staged rollout, crash monitoring and a "
            "rollback path. On Android that is versionCode/versionName and a signed bundle; on iOS "
            "CFBundleVersion/CFBundleShortVersionString and a phased release."
        ),
        "why": (
            "Users update on their own schedule, stores add review latency, and a bad build can be "
            "removed only by the user. A monotonic build number makes upgrades deterministic; signing "
            "proves the artifact is yours; staged rollout limits the blast radius; monitoring decides "
            "whether to continue. Shipping is a process, not an upload."
        ),
        "where": [
            "Android Play Console staged rollout",
            "iOS TestFlight and phased release",
            "A PWA served from a service worker",
            "Desktop shortcuts pointing at a local build",
            "Internal QA builds and hotfixes",
        ],
        "how": [
            "Version: the build number strictly increases (versionCode/CFBundleVersion); the marketing version describes the change (semver-ish).",
            "Sign with the release key, keep it out of the repo, and never ship a debug-signed build.",
            "Package a bundle/AAB or IPA, run smoke tests, upload to a track.",
            "Roll out to 5-20%, watch crash rate and ANRs for a window, then expand or halt.",
            "Halting leaves the previous build live; a bad-but-live build needs a forward fix, not a delete.",
            "Monitor crashes, ANRs, startup time and support reports - and keep the mapping file to deobfuscate stacks.",
        ],
        "tradeoffs": [
            "Staged vs full rollout: slower exposure but slower feedback; full is fast and irreversible.",
            "versionCode from semver vs a plain counter: semver is readable but collides if minor or patch exceed the encoding width; a counter never collides.",
            "Feature flags vs releases: flags decouple deploy from enable and add configuration risk.",
            "Hotfix forward vs rollback: stores rarely allow downgrades, so rollback is often a halt plus a fix.",
            "Frequent small releases vs big releases: small is easier to bisect; big means fewer store cycles.",
            "PWA vs native: instant updates vs store-mediated trust, OS integration and review.",
        ],
        "architecture": [
            "source -> CI: tests, version bump, signed artifact",
            "artifact -> track: internal -> closed -> open -> production with staged percentages",
            "client: install, migrate local data, run, report crashes",
            "telemetry: crash/ANR/analytics -> release dashboard",
            "decision: expand, pause, halt or forward-fix",
        ],
        "worked_example": (
            "From 2.4.1 with versionCode 20401: a patch is 2.4.2 (20402), a minor 2.5.0 (20500), a major "
            "3.0.0 (30000) - all strictly increasing. The rollout starts at 5% with a 0.2% crash rate, "
            "continues at 20% with 0.4%, then the 50% stage reports 2.1%, above the 1% threshold: the "
            "rollout halts and the 20% build stays live. The 100% stage never runs. That is the point of "
            "a staged rollout - the bad build reached 50%, not 100%."
        ),
        "skeleton": """def version_code(version):
    # TODO: major * 10000 + minor * 100 + patch
    ...


def bump(version, kind):
    # TODO: patch, minor, major with resets
    ...


def rollout(stage, crash_rate, threshold=0.01):
    # TODO: halt above threshold, continue below 100
    ...


for kind in ("patch", "minor", "major"):
    print(kind, bump("2.4.1", kind))
for stage, crash in ((5, 0.002), (50, 0.021)):
    print(rollout(stage, crash))
""",
        "implementation": """def version_code(version):
    major, minor, patch = map(int, version.split("."))
    return major * 10000 + minor * 100 + patch


def bump(version, kind):
    major, minor, patch = map(int, version.split("."))
    if kind == "major":
        return f"{major + 1}.0.0"
    if kind == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def rollout(stage, crash_rate, threshold=0.01):
    if crash_rate > threshold:
        return f"{stage}%: halt and roll back (crash {crash_rate:.1%})"
    if stage < 100:
        return f"{stage}%: continue (crash {crash_rate:.1%})"
    return f"{stage}%: full release (crash {crash_rate:.1%})"


current = "2.4.1"
for kind in ("patch", "minor", "major"):
    candidate = bump(current, kind)
    print(f"{kind:5} {current} -> {candidate} (code {version_code(candidate)})")

print("same name, new code:", version_code("2.4.2"), ">", version_code("2.4.1"))

for stage, crash in ((5, 0.002), (20, 0.004), (50, 0.021), (100, 0.003)):
    verdict = rollout(stage, crash)
    print(verdict)
    if "halt" in verdict:
        print("release stopped; the 20% build stays live")
        break""",
        "line_notes": [
            "version_code is monotonic in every component - the only contract the store actually enforces.",
            "bump changes one component and resets the rest: semver rules made explicit.",
            "rollout compares the crash rate with a threshold; the stage only decides the message.",
            "The loop breaks on halt, so later stages cannot run after a bad signal.",
            "Halting leaves the last good build live; it does not uninstall the bad one.",
        ],
        "expected_output": """patch 2.4.1 -> 2.4.2 (code 20402)
minor 2.4.1 -> 2.5.0 (code 20500)
major 2.4.1 -> 3.0.0 (code 30000)
same name, new code: 20402 > 20401
5%: continue (crash 0.2%)
20%: continue (crash 0.4%)
50%: halt and roll back (crash 2.1%)
release stopped; the 20% build stays live
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Users on 2.4.2 report an immediate crash on launch, but only on one Android version. "
            "First read the release dashboard stack with the mapping file - a minified stack is "
            "unreadable without it. Check whether it is a data migration (did the new build migrate "
            "the local database before crashing?) and whether it is device-specific. If the rollout is "
            "at 20%, halt it: that stops new installs but does not fix existing users. Fix forward "
            "with 2.4.3, which must handle both migrated and un-migrated data, and add a startup smoke "
            "test on the old schema. A staged rollout buys detection time only if you watch it."
        ),
        "followups": [
            {
                "q": "What is the difference between versionCode and versionName?",
                "a": "versionCode is the integer the store uses to decide an update; it must increase. versionName is the string users see. A hotfix can keep the visible version and must raise the code.",
            },
            {
                "q": "Why is major*10000+minor*100+patch fragile?",
                "a": "It collides when minor or patch reaches 100, and it implies semver rules the store does not care about. A plain incrementing counter, or a documented scheme with reserved digits, is safer.",
            },
            {
                "q": "What does 'halt rollout' actually do?",
                "a": "It stops the staged percentage from expanding and can pause distribution; devices that already installed it keep it. You still need a forward fix or a server-side kill switch.",
            },
            {
                "q": "How do you roll back a mobile app?",
                "a": "Usually you cannot - stores do not downgrade users. You halt, ship a fix, or disable the feature remotely with a flag. Design for forward recovery, not rollback.",
            },
            {
                "q": "What should you monitor after a release?",
                "a": "Crash-free sessions, ANR rate, startup time, key funnel metrics and support volume, segmented by app version and device. Aggregate numbers hide a crash on one OS version.",
            },
        ],
        "spoken_answer": (
            "A release starts with two versions: a build number that must strictly increase, and a "
            "marketing version that describes the change. The artifact is signed with a release key "
            "and goes to a track, not to everyone. I roll out in stages and watch crash-free sessions "
            "and ANRs; if the rate crosses the threshold I halt, which keeps the previous build live "
            "but does not uninstall the bad one. So the real plan is forward recovery: a fix, a flag, "
            "or both. The common mistakes are reusing a build number, shipping a debug-signed build, "
            "rolling out 100% on day one and having no mapping file to read a crash. A staged rollout "
            "is only useful if someone is watching it."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py declares FastAPI(version='1.0.0') while app/domain/scoring.py sets SCORE_VERSION='v3'. How are those two versions different in kind?",
                "a": "The API version describes the service contract - what clients can expect. SCORE_VERSION describes the output of an algorithm: it is stored on every JobMatchScore row and filtered in queries, so bumping it invalidates old scores rather than breaking clients. One is a release label; the other is a data provenance key. Conflating them is how stale scores get joined to fresh jobs.",
            },
            {
                "q": "app/db/base.py records applied migrations in schema_migrations with an integer version. Why is that closer to Android's versionCode than to versionName?",
                "a": "It is an ordered integer with exactly-once semantics: each version is applied in order and recorded, and init_db is safe on every start because applied versions are skipped. versionName is a human label that can repeat; versionCode must strictly increase. A migration ledger has the same monotonic contract.",
            },
            {
                "q": "app/api/static/sw.js caches the app shell as 'job-agent-shell-v1' and deletes every other cache on activate. What happens if you ship new CSS without bumping that name?",
                "a": "The service worker keeps serving the old cached CSS, so the release is invisible to installed clients. Bumping the cache name is the release step; the activate handler then deletes the old cache. It is a safe upgrade path only because cache.addAll fails the install if any asset is missing - a useful gate.",
            },
            {
                "q": "manifest.webmanifest declares start_url, display standalone and icons. What release problems does an installed PWA create that a website does not have?",
                "a": "Installed clients run an app shell that can outlive a deploy, so cache versioning and backwards-compatible APIs matter more. Icon and name changes may not propagate until reinstall. And there is no store review - you deploy instantly, which means your staged rollout is the service worker and your crash monitoring is the browser console and server logs. Faster, with fewer guard rails.",
            },
            {
                "q": "scripts/install_app_shortcut.ps1 creates a shortcut that runs scripts/start.ps1. How is that your release channel?",
                "a": "The shortcut points at a script in the working tree, so every start runs the current checkout - there is no packaged artifact to roll back. Convenient for a local tool, but the opposite of a signed bundle: a broken commit is live immediately. A real process would pin a version, keep the previous one, and switch the shortcut only after smoke tests pass.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change the 50% crash rate to 0.008 and confirm that 100% "
            "is reached. Then change version_code to major*100+minor*10+patch and show a version pair "
            "that collides."
        ),
        "common_errors": [
            "Reusing a versionCode",
            "Shipping a debug-signed build",
            "Rolling out to 100% on day one",
            "No crash monitoring or mapping file",
            "Assuming a store rollback is possible",
        ],
        "modifications": [
            "Add a minimum-supported-version gate that refuses to run against an old database schema.",
            "Add a hotfix path that bumps only the build number.",
            "Add a feature-flag check that can disable a bad feature without a release.",
        ],
        "challenge": (
            "Design a release process for this repo's PWA shell (sw.js plus manifest): cache "
            "versioning, staged rollout by feature flag, and a rollback plan that does not require "
            "users to clear storage."
        ),
        "interview": [
            {"q": "Walk me through your release process", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you roll back a bad mobile release?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "versionCode vs versionName - what does the store enforce?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ops-gcp": {
        "depth": "full",
        "intro": (
            "In one sentence: Google Cloud is a resource hierarchy (organisation, folders, projects, "
            "resources) with IAM policies inherited downward - and BigQuery's cost model follows from "
            "its columnar, storage/compute split. This lesson resolves inherited permissions on a "
            "bucket and prices a partitioned scan."
        ),
        "what": (
            "Google Cloud organises resources in a hierarchy - organisation, folders, projects, "
            "resources - with IAM policies attached at any level and inherited below it. Core "
            "products: Compute Engine (VMs), GKE (managed Kubernetes), Cloud Run (serverless "
            "containers), Cloud Storage (objects), BigQuery (serverless analytics) and Cloud SQL "
            "(managed databases)."
        ),
        "why": (
            "The hierarchy answers most 'why can't I?' and 'who can see this?' questions: a role "
            "granted at the organisation applies to every project below it, and a project is the "
            "boundary for billing, APIs and quotas. BigQuery's storage/compute split explains its "
            "cost: you pay for storage and for bytes scanned, so partitioning and column selection "
            "are cost controls, not just performance tricks."
        ),
        "where": [
            "Deploying a container to Cloud Run",
            "Granting a service account access to one bucket",
            "BigQuery cost spikes from SELECT *",
            "GKE workloads accessing a database",
            "A multi-team organisation with folders per environment",
        ],
        "how": [
            "An organisation node owns all projects; folders group them (prod, data, teams); a project owns resources and is attached to a billing account.",
            "IAM policy bindings attach a role to a principal (user, group, service account) at a node; effective permissions are inherited down.",
            "APIs are enabled per project; a service account is both an identity and a resource.",
            "Compute: VMs on Compute Engine, containers on GKE or Cloud Run - Cloud Run scales to zero and bills per use.",
            "Storage: Cloud Storage buckets are global namespaces of objects with IAM; BigQuery has datasets, tables and jobs.",
            "BigQuery on-demand bills bytes scanned: partition pruning, clustering and selecting only needed columns reduce the scan.",
        ],
        "tradeoffs": [
            "Org/folder/project granularity: fewer projects are simpler but blur billing and blast radius; more projects isolate but multiply IAM setup.",
            "Primitive roles (Owner/Editor/Viewer) vs predefined/custom: primitive is convenient and far too broad.",
            "Cloud Run vs GKE: serverless simplicity vs control for long-running or stateful workloads.",
            "BigQuery on-demand vs flat-rate: predictable cost at scale vs pay-per-scan simplicity.",
            "Cloud Storage vs a database for documents: cheap objects vs queryable metadata.",
            "Managed services vs self-hosted: less ops vs less control and possible lock-in.",
        ],
        "architecture": [
            "resource hierarchy: organisation -> folder -> project -> resource",
            "identity: user/group/service account -> IAM policy binding (role) at a node",
            "compute: Cloud Run / GKE / Compute Engine",
            "storage: Cloud Storage objects; BigQuery datasets; Cloud SQL",
            "observability: Cloud Logging, Monitoring, Trace",
            "billing: billing account attached to projects; BigQuery bytes scanned",
        ],
        "worked_example": (
            "A bucket in the analytics project: a viewer binding at the organisation grants read, and "
            "a bigquery.user binding at the project grants query. Both reach the bucket because "
            "bindings at ancestors apply to descendants. A web project under prod inherits editor "
            "from the prod folder, so it can write; it gets no query because no BigQuery role reaches "
            "it. Cost: 30 daily partitions of 2 GiB is 60 GiB scanned, about $0.37 at the example "
            "on-demand price; querying one day instead of thirty is 2 GiB, about $0.012 - partition "
            "pruning is a 30x cost cut for the same result."
        ),
        "skeleton": """HIERARCHY = {"bucket:raw": "project:analytics", "project:analytics": "folder:data", "folder:data": "org:acme", "org:acme": None}
ROLES = {"viewer": {"read"}, "bigquery.user": {"query"}}
BINDINGS = [("org:acme", "viewer"), ("project:analytics", "bigquery.user")]


def ancestry(node):
    # TODO: walk up to the organisation
    ...


def allowed(node, permission):
    # TODO: check every ancestor for a matching binding
    ...


print(allowed("bucket:raw", "read"))
# TODO: price 30 days vs 1 day of 2 GiB partitions
""",
        "implementation": """HIERARCHY = {
    "bucket:raw": "project:analytics",
    "project:analytics": "folder:data",
    "folder:data": "org:acme",
    "project:web": "folder:prod",
    "folder:prod": "org:acme",
    "org:acme": None,
}

ROLES = {
    "viewer": {"read"},
    "editor": {"read", "write"},
    "bigquery.user": {"query"},
}

BINDINGS = [
    ("org:acme", "viewer"),
    ("project:analytics", "bigquery.user"),
    ("folder:prod", "editor"),
]


def ancestry(node):
    chain = []
    while node:
        chain.append(node)
        node = HIERARCHY[node]
    return chain


def allowed(node, permission):
    for scope in ancestry(node):
        for bound, role in BINDINGS:
            if bound == scope and permission in ROLES[role]:
                return f"yes via {scope} ({role})"
    return "no"


for node, permission in (
    ("bucket:raw", "read"),
    ("bucket:raw", "query"),
    ("project:web", "write"),
    ("project:web", "query"),
):
    print(node, permission, "->", allowed(node, permission))

PARTITION_GIB = 2
PRICE_PER_TIB = 6.25


def scan_cost(days):
    gib = days * PARTITION_GIB
    return gib, gib / 1024 * PRICE_PER_TIB


for days in (30, 1):
    gib, cost = scan_cost(days)
    print(f"scan {days:2d} day(s): {gib:2d} GiB -> ${cost:.4f}")""",
        "line_notes": [
            "ancestry walks child -> parent -> organisation, which is exactly the order IAM inheritance follows.",
            "allowed returns on the first match but searches every ancestor: a grant higher up still counts.",
            "BINDINGS is a list of (scope, role): the same principal can hold different roles at different nodes.",
            "PARTITION_GIB makes the cost model explicit: a scan of one partition is a thirtieth of a month.",
            "The price is a lesson constant, not a promise - check current pricing before quoting a bill.",
        ],
        "expected_output": """bucket:raw read -> yes via org:acme (viewer)
bucket:raw query -> yes via project:analytics (bigquery.user)
project:web write -> yes via folder:prod (editor)
project:web query -> no
scan 30 day(s): 60 GiB -> $0.3662
scan  1 day(s):  2 GiB -> $0.0122
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A data analyst can query one dataset but gets permission denied on another in the same "
            "project. First print the effective policy for the exact resource with "
            "gcloud projects get-iam-policy (or the asset inventory), not the console's role list: "
            "inherited bindings are invisible in most UIs. Check whether the denial is an IAM deny "
            "policy, a VPC Service Controls perimeter, or a missing dataset-level grant - those are "
            "different fixes. Also check that the API is enabled and the billing account is healthy: "
            "a 403 can be a disabled API. Fix by granting the narrowest role at the lowest scope that "
            "works, then re-test with the same principal and resource."
        ),
        "followups": [
            {
                "q": "Does a role at the organisation level apply to every project?",
                "a": "Yes - IAM inherits down the hierarchy. That is why org-level Editor is dangerous: it is the whole company. Grant at the lowest node that works.",
            },
            {
                "q": "Why does BigQuery charge by bytes scanned rather than rows?",
                "a": "It is columnar: a query reads only the columns it needs and only the partitions that match. Cost tracks I/O, so SELECT * and unpartitioned filters are the expensive habits.",
            },
            {
                "q": "What is the difference between a service account and a user account?",
                "a": "Both are principals in IAM, but a service account is an identity for a workload (VM, CI, app) with no interactive login. It can be impersonated and should carry minimal roles.",
            },
            {
                "q": "Cloud Run or GKE?",
                "a": "Cloud Run for request-driven stateless containers that benefit from scale-to-zero; GKE when you need Kubernetes APIs, daemons, long-running or stateful workloads, or fine-grained scheduling.",
            },
            {
                "q": "Project vs folder vs organisation - where do you put a new app?",
                "a": "A project per app and environment (billing and quota boundary), grouped in folders by environment or team, under the organisation. Folders carry inherited policy; projects carry resources.",
            },
        ],
        "spoken_answer": (
            "Google Cloud is a hierarchy: organisation, folders, projects, resources. IAM bindings attach "
            "at any level and inherit downward, so the first question about any permission problem is "
            "which scope granted or denied it. Projects are the practical boundary - billing, APIs, "
            "quotas. Compute choices are Cloud Run for request-driven containers, GKE when Kubernetes "
            "features are needed, Compute Engine for VMs. BigQuery separates storage from compute and "
            "charges on-demand by bytes scanned, which is why partitioning and avoiding SELECT * are "
            "cost controls. And the provider services do not map one-to-one from AWS: learn the concept "
            "- identity, scope, managed compute - then the product name."
        ),
        "project_drill": [
            {
                "q": "app/config.py keeps the SQLite database, documents, logs and browser cookies under %LOCALAPPDATA%/job-agent. If you moved this app to GCP, which local path maps to which service?",
                "a": "SQLite file -> Cloud SQL (or Firestore for serverless documents); documents/ -> Cloud Storage; logs/ -> Cloud Logging; cookies and the browser profile -> Secret Manager for the OAuth token plus an ephemeral disk for the browser; the FastAPI process -> Cloud Run or GKE. The mapping is not one-to-one: local files are storage and configuration at once, while GCP separates them into services with their own IAM.",
            },
            {
                "q": "app/integrations/gmail.py uses Google OAuth with PKCE and the gmail.readonly scope. Which GCP object owns that client, and how does IAM relate to the scope?",
                "a": "The OAuth client and consent screen belong to a GCP project, but IAM does not grant Gmail access - the user's consent and the gmail.readonly scope do. IAM controls the project's resources (buckets, service accounts); the mailbox is the user's Google identity. Keeping them separate is why the app never sees the password and the user can revoke it.",
            },
            {
                "q": "app/apply/adapters/generic_form.py drives a Playwright browser and app/config.py stores browser/ and cookies/ on disk. Why is that a poor fit for scale-to-zero Cloud Run?",
                "a": "The browser is stateful and CPU/memory heavy, and its session lives on disk - Cloud Run instances are ephemeral and can scale to zero, so a running browser can vanish mid-application and the cookie jar is lost. You need a sticky, long-running worker (GKE or a VM) or an external browser service, plus durable storage for session state. Serverless is a bad shape for a long-lived stateful process.",
            },
            {
                "q": "app/coach/skills.py maps 'GCP' to ['gcp', 'google cloud'] and 'Azure' to ['azure'] in one synonym table. What does that say about the right abstraction level for a cloud curriculum?",
                "a": "That the transferable part is the concept - IAM, resource hierarchy, object storage, managed compute - and provider names are vocabulary. A learner who knows AWS IAM can map it to GCP roles or Azure RBAC once concepts are separated from product names. The extractor is deliberately provider-neutral; the lesson should be too.",
            },
            {
                "q": "The app is single-user and local, with a default secret_key in app/config.py. If you deployed it on GCP, what IAM and secret changes come first?",
                "a": "Move the default secret to Secret Manager, run as a dedicated service account with least privilege (object admin only on the documents bucket, Cloud SQL client, Secret Accessor), and never use Owner or a downloaded service-account key. On GKE, Workload Identity binds a Kubernetes service account to the GCP service account so no key file exists. It is the same least-privilege idea as the local .env, enforced by IAM instead of file permissions.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a binding on the bucket itself and show that it also "
            "applies even though the organisation binding exists (effective permissions are the union "
            "of allows). Finally change the BigQuery example to 31 days and explain why clustering "
            "helps less than partitioning for a date filter."
        ),
        "common_errors": [
            "Granting roles at the organisation or project level out of convenience",
            "Downloading service-account keys instead of using workload identity",
            "SELECT * in BigQuery and then wondering why the bill jumped",
            "Treating projects as folders",
            "Assuming GCP services map one-to-one to AWS",
        ],
        "modifications": [
            "Add deny-policy simulation: a deny at a node overrides an allow below.",
            "Add a second billing account and show which project is attached to which.",
            "Model a service account with objectViewer on one bucket and test access on another.",
        ],
        "challenge": (
            "Design the GCP resource hierarchy and IAM for a three-environment app (dev/staging/prod) "
            "with one shared data project - and list every binding, its scope and why it is not higher."
        ),
        "interview": [
            {"q": "How does IAM inheritance work in GCP?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why did a BigQuery query cost more than last month's?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "When would you choose Cloud Run over GKE?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ops-azure": {
        "depth": "full",
        "intro": (
            "In one sentence: Azure separates the identity plane (Entra ID) from the resource hierarchy "
            "(tenant, management groups, subscriptions, resource groups, resources), and RBAC grants "
            "are inherited down that hierarchy - so scope decides both access and blast radius. This "
            "lesson resolves role assignments and models resource-group lifecycle."
        ),
        "what": (
            "Azure organises resources in a hierarchy: a tenant with Entra ID (identity), management "
            "groups, subscriptions (billing and scale boundary), resource groups (lifecycle boundary) "
            "and resources. RBAC assignments at a scope are inherited by its children. Core services: "
            "App Service, Functions, AKS, Blob Storage, Azure SQL and Key Vault."
        ),
        "why": (
            "Most Azure mistakes are scope mistakes: a role at subscription level is every resource, "
            "deleting a resource group takes everything in it, and treating Entra ID like on-prem "
            "Active Directory confuses identity with the cloud hierarchy. Managed identity removes "
            "secrets from configuration, which is a security and an operational win at once."
        ),
        "where": [
            "Deploying a FastAPI app to App Service",
            "Granting an app read access to one Blob container",
            "Key Vault references instead of secrets in settings",
            "Resource groups per environment",
            "Entra ID sign-in for a dashboard",
        ],
        "how": [
            "Tenant -> management groups -> subscriptions -> resource groups -> resources; each level is a scope.",
            "A subscription is the billing and quota boundary; a resource group is a logical container whose lifetime the deployment controls.",
            "Entra ID authenticates users, groups, service principals and managed identities; Azure RBAC authorises actions at a scope.",
            "A role assignment is principal + role definition + scope; it inherits downward and effective permissions are the union of assignments.",
            "A managed identity gives a resource an Entra ID identity, so the app can get tokens for Key Vault or Storage without a secret.",
            "Deleting a resource group deletes everything inside; deleting a resource does not delete the group.",
        ],
        "tradeoffs": [
            "Many subscriptions vs one: isolation and billing clarity vs overhead and duplicated setup.",
            "Resource group per app vs per service: one group is easy to delete together; mixed groups make independent lifecycles harder.",
            "Managed identity vs service-principal secret: identity removes rotation but needs role assignment and can be too broad.",
            "RBAC at resource group vs resource: narrower scope is safer but needs more assignments and can miss dependencies.",
            "App Service vs Container Apps vs AKS: managed simplicity vs control and cost.",
            "Key Vault vs app settings: secret isolation and audit vs latency and configuration complexity.",
        ],
        "architecture": [
            "identity plane: Entra ID (users, groups, service principals, managed identities)",
            "resource hierarchy: tenant -> management group -> subscription -> resource group -> resource",
            "authorisation: Azure RBAC (role assignment at a scope, inherited downward)",
            "compute: App Service / Functions / AKS / Container Apps",
            "data: Blob Storage, Azure SQL, Key Vault",
            "observability: Azure Monitor, Log Analytics, Application Insights",
        ],
        "worked_example": (
            "identity:app can write blobs on the storage account because storage.blob.contributor is "
            "assigned at rg:data and inherited - and it can also write to the SQL server in the same "
            "group, because the scope is the group, not the storage account. group:ops can read "
            "(Reader at the subscription) but cannot restart the web app; identity:app can, through "
            "app.operator at rg:web. Deleting rg:data removes storage and SQL together; deleting rg:web "
            "removes only the app. Scope decides both access and blast radius."
        ),
        "skeleton": """HIERARCHY = {"storage:acmedata": "rg:data", "app:acmeapp": "rg:web", "rg:data": "sub:1", "rg:web": "sub:1", "sub:1": None}
ACTIONS = {"reader": {"read"}, "storage.blob.contributor": {"read", "write-blob"}}
ASSIGNMENTS = [("sub:1", "reader", "group:ops"), ("rg:data", "storage.blob.contributor", "identity:app")]


def ancestry(node):
    # TODO: walk up to the subscription
    ...


def can(principal, node, action):
    # TODO: check every scope for a matching assignment
    ...


print(can("identity:app", "storage:acmedata", "write-blob"))
# TODO: show what deleting rg:data removes
""",
        "implementation": """HIERARCHY = {
    "storage:acmedata": "rg:data",
    "sql:acmejobs": "rg:data",
    "app:acmeapp": "rg:web",
    "rg:data": "sub:1",
    "rg:web": "sub:1",
    "sub:1": None,
}

ACTIONS = {
    "reader": {"read"},
    "storage.blob.contributor": {"read", "write-blob"},
    "app.operator": {"read", "restart"},
}

ASSIGNMENTS = [
    ("sub:1", "reader", "group:ops"),
    ("rg:data", "storage.blob.contributor", "identity:app"),
    ("rg:web", "app.operator", "identity:app"),
]


def ancestry(node):
    chain = []
    while node:
        chain.append(node)
        node = HIERARCHY[node]
    return chain


def can(principal, node, action):
    for scope in ancestry(node):
        for bound, role, who in ASSIGNMENTS:
            if bound == scope and who == principal and action in ACTIONS[role]:
                return f"yes via {scope} ({role})"
    return "no"


for principal, node, action in (
    ("identity:app", "storage:acmedata", "write-blob"),
    ("identity:app", "sql:acmejobs", "write-blob"),
    ("group:ops", "app:acmeapp", "restart"),
    ("identity:app", "app:acmeapp", "restart"),
):
    print(principal, node, action, "->", can(principal, node, action))


def delete_group(group, resources=("storage:acmedata", "sql:acmejobs", "app:acmeapp")):
    return [resource for resource in resources if HIERARCHY[resource] == group]


print("delete rg:data ->", delete_group("rg:data"))
print("delete rg:web  ->", delete_group("rg:web"))
print("auth: managed identity ->", "no secret in config")
print("auth: connection string ->", "secret in config, rotate and move to Key Vault")""",
        "line_notes": [
            "ancestry is the RBAC inheritance path: resource -> group -> subscription.",
            "can checks every ancestor, so a role at the subscription applies to every resource below.",
            "The SQL write is allowed by the storage role because the assignment scope is the whole resource group - scope is coarser than intent.",
            "delete_group shows the resource group as a lifecycle boundary: one call removes every member.",
            "Managed identity removes the secret from configuration; a connection string keeps it there.",
        ],
        "expected_output": """identity:app storage:acmedata write-blob -> yes via rg:data (storage.blob.contributor)
identity:app sql:acmejobs write-blob -> yes via rg:data (storage.blob.contributor)
group:ops app:acmeapp restart -> no
identity:app app:acmeapp restart -> yes via rg:web (app.operator)
delete rg:data -> ['storage:acmedata', 'sql:acmejobs']
delete rg:web  -> ['app:acmeapp']
auth: managed identity -> no secret in config
auth: connection string -> secret in config, rotate and move to Key Vault
""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A deployed app gets 403 from Blob Storage while the developer's account works. Compare "
            "the principal, not the person: the app runs as a managed identity, and the developer's "
            "role assignment does not apply to it. Print the effective role assignments for the "
            "identity's object id at the storage scope; check for a deny assignment, a wrong "
            "subscription, or a role that allows management-plane actions but not data-plane reads "
            "(Reader on a storage account does not read blobs). Fix by granting a data-plane role "
            "(Storage Blob Data Reader) at the container scope to that identity, then restart the app "
            "so it picks up a fresh token."
        ),
        "followups": [
            {
                "q": "Is Entra ID the same as Active Directory?",
                "a": "No. Entra ID (formerly Azure AD) is a cloud identity provider for users, apps and service principals; on-prem AD is a domain service with Group Policy, LDAP and Kerberos. They can be synced, but they are different systems.",
            },
            {
                "q": "What is a managed identity?",
                "a": "An Entra ID identity attached to an Azure resource. System-assigned shares the resource's lifetime; user-assigned is independent and shareable. The app gets tokens from the platform - no secret in config.",
            },
            {
                "q": "Resource group vs subscription?",
                "a": "A resource group is a logical lifecycle container; a subscription is a billing, quota and access boundary. You can delete a group without touching the subscription.",
            },
            {
                "q": "How does RBAC inheritance work?",
                "a": "An assignment at a scope applies to that scope and all child scopes. Effective permissions are the union of assignments; deny assignments can override allows.",
            },
            {
                "q": "How would you store a connection string safely?",
                "a": "In Key Vault, referenced from the app setting, with a managed identity that has Key Vault Secrets User. Better: avoid the connection string entirely and use identity-based authentication to the data service.",
            },
        ],
        "spoken_answer": (
            "Azure has two planes that people conflate: identity in Entra ID, and the resource hierarchy of "
            "tenant, management groups, subscriptions, resource groups and resources. RBAC assignments "
            "attach to a scope and inherit downward, so the scope is the whole story - a role at "
            "subscription level is every resource, and a resource group is a lifecycle boundary that "
            "deletes its contents together. Managed identity gives a resource an Entra ID identity so "
            "the app can get tokens without a secret in config, which is the first thing I would change "
            "in a real deployment. Entra ID is not on-prem Active Directory, and Reader on a storage "
            "account does not read blobs - data-plane roles are separate. I would keep every assignment "
            "as narrow as the workload allows and prove it with the effective-permissions view."
        ),
        "project_drill": [
            {
                "q": "app/integrations/gmail.py authenticates the user with Google OAuth. If the app were deployed in Azure, where would Entra ID fit - and where would it not?",
                "a": "Entra ID would handle identity for the app itself: the app registration, user sign-in, and managed identity for Azure resources. It would not replace the Gmail OAuth flow - the mailbox is a Google identity. Two identity planes: the cloud control plane (Entra) and the external API (Google). Confusing them is the classic Azure mistake.",
            },
            {
                "q": "app/config.py stores db_url, secret_key and a data_dir. Map those to Azure equivalents.",
                "a": "db_url -> Azure SQL (or keep SQLite on an App Service disk for a demo); secret_key and SMTP credentials -> Key Vault; data_dir and documents -> Blob Storage; the FastAPI process -> App Service or Container Apps; logs -> Log Analytics. The .env becomes a mix of Key Vault references and managed identity - no secrets in app settings.",
            },
            {
                "q": "A resource group is a lifecycle boundary. app/config.py groups data into documents/, logs/, screenshots/, browser/ and cookies/ under one data dir. How is that grouping similar - and where does the analogy break?",
                "a": "Similar: one owner and one lifetime - deleting the data dir removes all of it, like deleting the resource group. It breaks because the resource group is an Azure control-plane object with RBAC and policy attached, while the folders are plain filesystem paths. The analogy is useful for lifecycle, not for access control.",
            },
            {
                "q": "The app is single-user, but Azure RBAC is scoped. Design the smallest role set for an app that reads and writes its own documents in Blob Storage and reads a secret.",
                "a": "A user-assigned managed identity with Storage Blob Data Contributor scoped to one container (not the whole storage account), Key Vault Secrets User scoped to one vault, and Reader at the resource group only if the portal view is needed. No Owner or Contributor at subscription level. The app should not even be able to read other tenants' data - scope, not trust, enforces that.",
            },
            {
                "q": "app/api/static/sw.js caches only static assets and never HTML or API responses, citing privacy. How does that choice interact with an Azure deployment of multiple instances?",
                "a": "It makes the client cache safe to share across users because it holds no personal HTML or API data. On the server, multiple instances mean session state cannot live in process memory - use a shared store (Azure Cache for Redis) or stateless auth. The privacy rule and the scaling rule point the same way: push state out of the ephemeral instance.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then narrow the blob assignment from rg:data to "
            "storage:acmedata and show that SQL access disappears. Finally add a deny for identity:app "
            "on one resource and explain how it changes the effective permissions."
        ),
        "common_errors": [
            "Assigning Owner at subscription level",
            "Storing secrets in app settings",
            "Treating Entra ID as on-prem Active Directory",
            "Deleting a resource group to delete one resource",
            "Assuming a role at resource-group scope applies to only one service",
        ],
        "modifications": [
            "Add management-group level inheritance.",
            "Model a user-assigned identity shared by two apps.",
            "Add a Key Vault resource and a secrets-user role check.",
        ],
        "challenge": (
            "Design the Azure scope layout and RBAC for this job agent: one app, one storage account, "
            "one Key Vault, dev and prod subscriptions - with the smallest set of assignments and a "
            "justification for each scope."
        ),
        "interview": [
            {"q": "Explain the Azure resource hierarchy", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When do you use a managed identity?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Resource group vs subscription - what is each boundary for?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
