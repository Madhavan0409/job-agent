"""Deep-topic blueprints, batch BM: the Gemini and Groq API clients.

Two full-depth entries from the generative-AI track. Each follows the
hand-written format in ``deep_topics``: the mechanism, real trade-offs, a
runnable example with its exact output, a debugging case, five answered
follow-ups, a spoken answer and a project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "genai-gemini-api": {
        "depth": "full",
        "intro": (
            "In one sentence: a Gemini call is a client, a model id, a contents payload built "
            "from parts, and an optional config - and once you see contents as parts, multimodal "
            "input stops looking like a different API. This lesson simulates the google-genai call "
            "shape, shows how text and image parts travel together, why streaming chunks are not "
            "all text, and what a blocked response looks like before you index it."
        ),
        "what": (
            "The Gemini developer API accessed through Google's Gen AI SDK (``google-genai``). "
            "You create ``genai.Client()`` and call "
            "``client.models.generate_content(model=..., contents=..., config=...)`` or "
            "``generate_content_stream(...)``. ``contents`` carries the conversation: commonly a "
            "string (shorthand for one user text part) or content objects with a role and a list "
            "of parts. A part is typed by what it holds - text, inline bytes, or a file URI - and "
            "carries a MIME type where the data is not plain text. ``GenerateContentConfig`` holds "
            "the generation settings: temperature, output budget, system instruction, response "
            "MIME type and more. The reply is a list of candidates, each with content parts, plus "
            "prompt feedback and usage metadata."
        ),
        "why": (
            "One call shape covers text, images, documents and long inputs: the model and the "
            "client stay the same, only the parts change. Keeping model, contents and config "
            "separate makes a request reproducible, lets you swap models from configuration, and "
            "makes the failure modes visible. Those failure modes are concentrated in exactly "
            "those three fields: an alias that moved, a part with the wrong MIME type, a config "
            "that truncated the answer, a prompt that was blocked before any candidate existed, "
            "or a stream whose chunks are not all text. Knowing the shape is what lets you debug "
            "the request instead of guessing at the model."
        ),
        "where": [
            "Multimodal document questions: a scanned page plus a question about it",
            "Long-context summarisation of transcripts, contracts or reports",
            "Image understanding where the image is one part among several",
            "Streaming chat interfaces that render tokens as they arrive",
        ],
        "how": [
            "Create the client once; credentials and project/location come from the environment, never from source code.",
            "Choose the model id deliberately: an alias such as gemini-flash-latest tracks the newest flash model, a pinned version is reproducible.",
            "Build contents from parts: text for the question, inline bytes or a file URI with a MIME type for an image or document.",
            "Put generation settings in the config - temperature, max output tokens, system instruction, response MIME type - not in the prompt text.",
            "Call generate_content for one response, or generate_content_stream and consume chunks incrementally.",
            "Read the response through candidates: take the first candidate's text parts, and check prompt feedback when there are no candidates.",
            "Log usage metadata (prompt, output, total tokens) with latency and the resolved model id for every call.",
            "Handle quota and transient errors with bounded retries and backoff; never retry a request that is not safe to repeat.",
        ],
        "tradeoffs": [
            "The .text convenience vs structured parts: .text is short, but it hides part types and order and gives nothing when there is no text part; walk candidates and parts for anything non-trivial.",
            "Model alias vs pinned version: the alias gets improvements automatically but can change behaviour and availability without a code change; a pinned version is reproducible but eventually retired.",
            "Inline bytes vs a file URI: inline is one request and simple, but it bloats every payload; a URI is reusable but adds an upload step and a lifetime to manage.",
            "Long context vs retrieval: sending the whole document is easy but pays tokens on every call and can bury the instruction; retrieving or summarising sections is cheaper and sharper.",
            "Streaming vs one-shot: streaming improves perceived latency and lets you cancel early, but adds partial chunks, finish reasons and more state to handle.",
            "Automatic continuation vs exact control: the SDK can re-send automatically when a response ends with finish_reason CONTINUATION, which is convenient but multiplies latency, cost and retry surface; set automatic_continuation=False when one request must mean one bill.",
        ],
        "architecture": [
            "client (credentials, transport, timeout) -> models resource",
            "request: model id + contents (role + parts) + config",
            "parts: text | inline bytes + MIME type | file URI + MIME type",
            "response: candidates -> content -> parts, plus prompt_feedback and usage_metadata",
            "stream: an iterator of partial responses; each chunk has its own parts and finish reason",
            "application: retry policy, usage logging, rendering, output validation",
        ],
        "worked_example": (
            "In the run below the request carries two parts - a text question and an image URI "
            "with its MIME type - plus a config with temperature 0.0 and a 64-token budget. The "
            "alias gemini-flash-latest resolves to gemini-2.5-flash, the reply comes back as "
            "one text part with usage 5 prompt + 13 output = 18 tokens, and a plain string call is "
            "shown to be shorthand for a single text part (5 prompt tokens). Streaming the same "
            "answer yields 14 chunks whose joined text equals the one-shot answer; the last chunk "
            "carries finish_reason STOP and no text. A prompt containing 'forbidden' returns no "
            "candidate at all: text is None and prompt_feedback is SAFETY - the case where "
            "indexing candidates[0] would crash."
        ),
        "skeleton": """from dataclasses import dataclass

@dataclass(frozen=True)
class Part:
    text: str | None = None
    uri: str | None = None
    mime_type: str | None = None

@dataclass
class Content:
    role: str
    parts: list

@dataclass
class GenerateContentConfig:
    temperature: float = 1.0
    max_output_tokens: int | None = None
    system_instruction: str | None = None

class Models:
    def generate_content(self, model, contents, config=None):
        # TODO: resolve the model alias, normalise a string to one text part,
        # count prompt tokens, return a response with candidates + usage
        ...

    def generate_content_stream(self, model, contents, config=None):
        # TODO: yield one chunk per word, then a final chunk with finish_reason STOP
        ...

# TODO: send a text + image part, print the resolved model, config, text and usage
# TODO: stream the same answer and prove the concatenation matches the one-shot text
# TODO: send a prompt that is blocked and print why there is no text
""",
        "implementation": """from dataclasses import dataclass


@dataclass(frozen=True)
class Part:
    text: str | None = None
    uri: str | None = None
    mime_type: str | None = None


def text_part(value):
    return Part(text=value)


def image_part(uri, mime_type="image/png"):
    return Part(uri=uri, mime_type=mime_type)


@dataclass
class Content:
    role: str
    parts: list


@dataclass
class GenerateContentConfig:
    temperature: float = 1.0
    max_output_tokens: int | None = None
    system_instruction: str | None = None
    response_mime_type: str | None = None


@dataclass
class UsageMetadata:
    prompt_token_count: int
    candidates_token_count: int

    @property
    def total_token_count(self):
        return self.prompt_token_count + self.candidates_token_count


@dataclass
class Candidate:
    parts: list
    finish_reason: str = "STOP"


@dataclass
class Response:
    candidates: list
    usage_metadata: UsageMetadata
    prompt_feedback: str | None = None

    @property
    def text(self):
        if not self.candidates:
            return None
        return "".join(part.text or "" for part in self.candidates[0].parts)


ALIASES = {"gemini-flash-latest": "gemini-2.5-flash"}
ANSWER = "Cosine similarity compares the angle between two vectors, so it ignores their length."
WORDS = ANSWER.split()


class Models:
    def __init__(self):
        self.calls = 0
        self.last_request = None

    def _resolve(self, model):
        return ALIASES.get(model, model)

    def _as_contents(self, contents):
        if isinstance(contents, str):
            return [Content("user", [text_part(contents)])]
        return contents

    def _prompt_tokens(self, contents):
        return sum(
            len((part.text or "").split()) + (2 if part.uri else 0)
            for content in contents
            for part in content.parts
        )

    def generate_content(self, model, contents, config=None):
        self.calls += 1
        contents = self._as_contents(contents)
        config = config or GenerateContentConfig()
        self.last_request = (self._resolve(model), config)
        usage = UsageMetadata(self._prompt_tokens(contents), len(WORDS))
        prompt = " ".join(part.text or "" for content in contents for part in content.parts)
        if "forbidden" in prompt:
            return Response([], usage, prompt_feedback="SAFETY")
        return Response([Candidate([text_part(ANSWER)])], usage)

    def generate_content_stream(self, model, contents, config=None):
        self.calls += 1
        contents = self._as_contents(contents)
        self.last_request = (self._resolve(model), config or GenerateContentConfig())
        for word in WORDS:
            yield Response([Candidate([text_part(word + " ")], finish_reason="")], UsageMetadata(0, 1))
        yield Response([Candidate([], finish_reason="STOP")], UsageMetadata(0, 0))


class Client:
    def __init__(self):
        self.models = Models()


client = Client()
contents = [Content("user", [text_part("Summarise this page."), image_part("page-01.png")])]
config = GenerateContentConfig(
    temperature=0.0,
    max_output_tokens=64,
    system_instruction="Be brief.",
)
response = client.models.generate_content("gemini-flash-latest", contents, config)
model, applied = client.models.last_request
print("model:", model)
print("parts:", [(part.text or part.uri, part.mime_type) for part in contents[0].parts])
print("config:", applied.temperature, applied.max_output_tokens, applied.system_instruction)
print("text:", response.text)
print(
    "usage:",
    response.usage_metadata.prompt_token_count,
    response.usage_metadata.candidates_token_count,
    response.usage_metadata.total_token_count,
)

short = client.models.generate_content("gemini-flash-latest", "One line on cosine similarity.")
print("string shorthand prompt tokens:", short.usage_metadata.prompt_token_count)

chunks = list(
    client.models.generate_content_stream(
        "gemini-flash-latest", [Content("user", [text_part("Summarise this page.")])]
    )
)
streamed = "".join(chunk.text or "" for chunk in chunks if chunk.text)
print("stream chunks:", len(chunks))
print("stream matches one-shot:", streamed.strip() == ANSWER)
print("last chunk:", chunks[-1].candidates[0].finish_reason, repr(chunks[-1].text))

blocked = client.models.generate_content(
    "gemini-flash-latest", [Content("user", [text_part("the forbidden topic")])]
)
print("blocked text:", blocked.text)
print("blocked feedback:", blocked.prompt_feedback)
print("alias:", ALIASES["gemini-flash-latest"], "(gemini-flash-latest can move)")
print("calls:", client.models.calls)""",
        "line_notes": [
            "The client is created once; credentials come from the environment, so nothing secret appears in the lesson.",
            "contents accepts a plain string as shorthand for one user text part, or structured contents whose parts are typed - the same field carries text, image bytes and file URIs.",
            "An image part carries a URI (or bytes) plus a MIME type; without the MIME type the model cannot interpret the data.",
            "config is separate from contents: temperature, the output budget and the system instruction are request settings, not prompt text, which keeps the request reproducible.",
            "generate_content returns candidates, and .text is only a convenience over the first candidate's text parts - check that a candidate exists before reading it.",
            "The stream yields partial responses; the final chunk can carry a finish reason and no text, so filter on chunk.text instead of assuming every chunk has words.",
            "The alias table is the lesson's model of a moving target: gemini-flash-latest resolves to a version today and can point elsewhere tomorrow; pin when reproducibility matters.",
            "The token counter is deliberately a toy - a flat 2 for an image - because real image token costs depend on resolution and the model; the lesson is that usage is returned and must be logged.",
        ],
        "expected_output": """model: gemini-2.5-flash
parts: [('Summarise this page.', None), ('page-01.png', 'image/png')]
config: 0.0 64 Be brief.
text: Cosine similarity compares the angle between two vectors, so it ignores their length.
usage: 5 13 18
string shorthand prompt tokens: 5
stream chunks: 14
stream matches one-shot: True
last chunk: STOP ''
blocked text: None
blocked feedback: SAFETY
alias: gemini-2.5-flash (gemini-flash-latest can move)
calls: 4""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A multimodal request returns an empty answer. Reproduce with the exact same "
            "contents and print, in order: the resolved model id, the number and types of parts, "
            "the config, then response.candidates and response.prompt_feedback before touching "
            "response.text. Three common causes: (1) the image part has bytes or a URI but no "
            "MIME type, or the URI is not readable by the API, so the model sees nothing useful; "
            "(2) the prompt was blocked - prompt_feedback carries the reason and there are no "
            "candidates, which is not a model-quality bug; (3) the model id is an alias that "
            "moved, or a name the project never enabled, which normally surfaces as a 400/404 "
            "rather than empty text. Fix the data first (correct MIME type, supported file), "
            "then the request (model id from configuration), then the prompt. Re-run both the "
            "failing request and a text-only control to prove which change mattered."
        ),
        "followups": [
            {
                "q": "Why send an image as a part instead of pasting a description of it?",
                "a": "A description is lossy and is already your interpretation of the image. A part keeps the original bytes or URI plus the MIME type in the same request as the question, so the model can ground its answer in what is actually there - which matters most for charts, tables and layout that are hard to describe accurately.",
            },
            {
                "q": "What is the difference between generate_content and generate_content_stream?",
                "a": "Same model and payload; the stream returns partial responses as they are produced. Streaming improves perceived latency and lets you render or cancel early, but you must handle chunks, finish reasons and partial state. One-shot is simpler and easier to validate as a whole, which is why extraction and evaluation usually use it.",
            },
            {
                "q": "Why pin a model version instead of always using gemini-flash-latest?",
                "a": "An alias tracks the newest flash model: you get improvements automatically, but behaviour, cost and availability can change without a code change. A pinned version is reproducible for tests and evaluations. Use the alias for experiments, pin it for production or whenever you compare results over time.",
            },
            {
                "q": "What can make response.text empty even when the call succeeded?",
                "a": "No candidate at all (a prompt block or an empty generation), a candidate with only non-text parts (for example a function call), or a finish reason such as MAX_TOKENS before any text was produced. Read prompt_feedback, candidates and finish_reason rather than concluding the model had nothing to say.",
            },
            {
                "q": "How do you control cost when the input is a long document?",
                "a": "Bound the output tokens, log usage per request, and avoid resending the whole document every turn: reuse or cache context where the provider supports it, summarise sections, or retrieve only the relevant passages. The usage metadata is the feedback signal - without logging it you cannot see which calls are expensive.",
            },
        ],
        "spoken_answer": (
            "A Gemini call is a client, a model, contents and a config. I create the client once, "
            "pick the model id deliberately - an alias tracks the newest model, a pinned version is "
            "reproducible - and build contents from typed parts: text for the question, and for an "
            "image either inline bytes or a file URI with its MIME type. The config holds "
            "temperature, the output budget, the system instruction and the response format, so "
            "the request is reproducible. generate_content returns candidates with parts and usage "
            "metadata; generate_content_stream yields partial responses, and the last chunk may "
            "carry a finish reason and no text, so I filter on text. I check prompt_feedback when "
            "there is no candidate instead of indexing blindly. I log the resolved model, token "
            "usage and latency, and I retry quota errors with bounded backoff. The one-line summary: "
            "the API is the same for text and images, and the parts are the reason."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/extended.py describes the Gemini surface as client.models.generate_content(_stream), contents as text or typed parts, and config for generation settings. Why is 'contents as parts' the key point rather than 'send a prompt'?",
                "a": "Because a prompt is only the text case. Once contents is a list of typed parts, the same call carries an image URI or inline bytes with a MIME type, or several text parts in one request. The string form is a convenience that collapses to one text part. Understanding that keeps multimodal input from looking like a different API. See app/coach/content/extended.py.",
            },
            {
                "q": "app/coach/content/mentor_code_apps.py builds gemini_payload as {'contents': [{'parts': [{'text': prompt}]}]} and reads reply['candidates'][0]['content']['parts'][0]['text']. What request/response contract does that encode?",
                "a": "The request nests contents -> parts -> text; the response nests candidates -> content -> parts -> text. Text is not a top-level response field, which is why the SDK offers a .text convenience over the traversal. The moment a response has multiple parts or a non-text part you have to walk the structure yourself - and if there is no candidate, index [0] is the bug. See app/coach/content/mentor_code_apps.py.",
            },
            {
                "q": "tests/test_coach_coverage.py asserts that 'Gemini API' is AUTHORED with a topic slug, using app/coach/coverage.py's roadmap. Why is that better than listing skills without evidence?",
                "a": "It makes coverage auditable: every roadmap item is either matched to a real topic slug or marked planned, and the matcher is deliberately conservative. A skill list claiming 'Gemini API' with no topic behind it would be a claim; the test turns it into evidence. It also catches regressions - delete the topic and the roadmap test fails. See tests/test_coach_coverage.py and app/coach/coverage.py.",
            },
            {
                "q": "app/coach/workspace.py turns a blueprint into a notebook with the skeleton, run command, exact expected output and implementation. Why must a lesson's expected output be deterministic?",
                "a": "Because it is the contract the learner compares against: if the output changes every run, 'did I fix it?' becomes unanswerable. That is why this lesson simulates the model instead of calling it. The notebook also separates runnable code from notes, so a learner can execute the skeleton and the full version in order. See app/coach/workspace.py.",
            },
            {
                "q": "app/coach/mentor.py's _complete marks a topic 'full' only when a stored blueprint or a DEEP_BLUEPRINTS entry exists. Why not upgrade every topic automatically?",
                "a": "Because depth is a claim about hand-authored content. Auto-filling a guided lesson would make the label lie: the test asserts depth == 'full' and checks the real sections - tradeoffs, worked example, debugging case, exactly five follow-ups. DEEP_BLUEPRINTS is the gate that keeps 'full' meaning something. See app/coach/mentor.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add a second text part to the request and predict the "
            "prompt token count before running. Change the blocked call to a normal prompt and "
            "explain why text is no longer None. Finally set temperature to 1.0 and explain why "
            "the simulated answer does not change - and what would change with a real model."
        ),
        "common_errors": [
            "Treating a string and a list of parts as different endpoints - they are the same contents field.",
            "Sending image bytes without a MIME type, then blaming the model for a vague answer.",
            "Reading response.text without checking candidates and prompt_feedback.",
            "Hard-coding an alias as if it were a stable model version.",
            "Assuming every streaming chunk contains text.",
            "Ignoring usage metadata until the bill arrives.",
        ],
        "modifications": [
            "Add a second image part and print how the toy prompt token count changes.",
            "Set response_mime_type to application/json and return a JSON string; parse and validate its keys.",
            "Make the first call raise a fake 429 and retry once with a printed backoff.",
            "Change the alias table mid-run to simulate the alias moving; show what a pinned id protects.",
            "Make the blocked response carry a detailed prompt_feedback reason and print it.",
        ],
        "challenge": (
            "Build a tiny multimodal request builder: it accepts a question plus any number of "
            "text, image and file parts, resolves the model from configuration, calls the "
            "simulated client, and returns a structured result {text, model, usage, block_reason}. "
            "Then add three tests: text only, image plus text, and a blocked prompt."
        ),
        "interview": [
            {"q": "Walk me through the shape of a Gemini API request and response.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you send an image and a question in one call?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you stream, and what does streaming complicate?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-groq-api": {
        "depth": "full",
        "intro": (
            "In one sentence: Groq is an OpenAI-shaped chat-completions client on a very fast "
            "inference platform, so the hard parts are not the call syntax but the edges - "
            "provider-specific model ids, rate limits, timeouts, and streams whose chunks are not "
            "all content. This lesson simulates the client, retries a 429 and a timeout with the "
            "right waits, and reconstructs a streamed answer."
        ),
        "what": (
            "Low-latency inference through the Groq Python SDK. The client mirrors the common "
            "chat-completions shape: ``client.chat.completions.create(messages, model, "
            "temperature, max_completion_tokens, stream)``. A non-streaming call returns choices "
            "with a message; with ``stream=True`` it returns chunks whose "
            "``choices[0].delta.content`` carries the incremental text, a final finish reason, and "
            "sometimes usage. The platform is built for fast inference, and the usual "
            "rate-limit, timeout and connection handling still applies. Model ids are "
            "provider-specific strings."
        ),
        "why": (
            "Latency is a product feature: in chat and in agent loops, the next token is the "
            "feedback the user or the loop is waiting for. Groq's speed makes token-by-token "
            "interaction feel immediate, but speed does not remove the failure modes - a 429 is "
            "still a 429, a timeout is still ambiguous, and an OpenAI model id is still not a "
            "Groq model id. The skill this topic tests is treating the SDK as a network client: "
            "bound the waits, retry only what is safe, stream what you can, and account for what "
            "you spend."
        ),
        "where": [
            "Latency-sensitive chat where time to first token is the experience",
            "Agent loops that make many short model calls",
            "Fast batch generation with concurrency limits",
            "Drafting or classification where a quick first pass is enough",
        ],
        "how": [
            "Create the client with an explicit timeout and a bounded retry policy; credentials come from the environment.",
            "Keep model ids in configuration per provider - a logical name ('fast') mapped to the provider's id - and validate at startup.",
            "Send messages with roles, a model, sampling settings and a completion budget; use max_completion_tokens to bound only the generated part.",
            "Read the non-streaming response from choices[0].message.content and the usage block.",
            "For streaming, iterate chunks and append choices[0].delta.content or '' - the first chunk often has a role and no content, and the last has a finish reason.",
            "Accumulate usage from the final chunk when it is present; do not assume every chunk carries it.",
            "On a 429, honour Retry-After first, then exponential backoff with jitter; cap attempts and total wait.",
            "On a timeout, retry only if repeating the request is safe; log the attempt, error class and wait.",
        ],
        "tradeoffs": [
            "Speed vs completeness: a fast first token is great for chat, but a long answer still takes time - stream to hide it, and measure time to first token separately from total latency.",
            "Retries vs duplicate work: repeating a generation is safe; repeating a tool call that writes is not unless it has an idempotency key.",
            "Backoff vs user latency: longer waits reduce 429s but make the user wait; cap the total budget and surface the failure when it runs out.",
            "Jitter vs determinism: jitter prevents synchronized retries from many clients but makes tests non-deterministic; seed or inject the RNG in tests.",
            "max_completion_tokens vs quality: a tight budget bounds cost and latency but can truncate the answer - the finish reason tells you which happened.",
            "Provider-specific ids vs portability: keeping ids in config is honest, but every provider switch becomes a config change, not just a base_url change.",
        ],
        "architecture": [
            "client (API key, base URL, timeout, max retries) -> chat.completions",
            "request: messages + model + sampling params + max_completion_tokens + stream",
            "response: choices[0].message.content, usage",
            "stream: chunks with choices[0].delta.content, a final finish_reason, maybe usage",
            "errors: RateLimitError (429), APITimeoutError, APIConnectionError, BadRequestError (400)",
            "application: retry policy with backoff and jitter, idempotency, observability",
        ],
        "worked_example": (
            "In the run below the first call is rejected with a 429 carrying Retry-After 1.0, the "
            "retry times out (so it waits the exponential 2.0), and the third attempt succeeds - "
            "waits [1.0, 2.0]. The successful call records the parameters it actually sent "
            "(temperature, max_completion_tokens, stream). Streaming returns 12 chunks: the first "
            "carries a role and delta.content None, the next ten carry words, and the last carries "
            "finish_reason stop plus usage. Joining delta.content or '' reconstructs the full "
            "answer, which is exactly why the or '' is required. Finally, an OpenAI model id is "
            "rejected with a 400 by the simulated provider."
        ),
        "skeleton": """class RateLimitError(Exception): ...
class APITimeoutError(Exception): ...

MODEL_IDS = {"fast": "llama-3.1-8b-instant"}

class Completions:
    def create(self, messages, model, temperature=0.2, max_completion_tokens=64, stream=False):
        # TODO: raise RateLimitError once, then APITimeoutError once, then answer
        # TODO: for stream=True return chunks with delta.content, then a final usage chunk
        ...

def backoff(attempt, retry_after=None):
    # TODO: honour Retry-After, otherwise exponential with a cap
    ...

# TODO: retry until success and print the waits
# TODO: consume the stream handling None deltas, and print the final usage
# TODO: call with an OpenAI model id and print the 400
""",
        "implementation": """class RateLimitError(Exception):
    def __init__(self, retry_after):
        super().__init__(f"429 rate limited, retry after {retry_after}s")
        self.status_code = 429
        self.retry_after = retry_after


class APITimeoutError(Exception):
    pass


class BadRequestError(Exception):
    def __init__(self, message):
        super().__init__(message)
        self.status_code = 400


MODEL_IDS = {"fast": "llama-3.1-8b-instant", "reasoning": "openai/gpt-oss-20b"}
KNOWN_MODELS = set(MODEL_IDS.values())


class Delta:
    def __init__(self, content=None):
        self.content = content


class Choice:
    def __init__(self, delta, finish_reason=None):
        self.delta = delta
        self.finish_reason = finish_reason


class Chunk:
    def __init__(self, choices, usage=None):
        self.choices = choices
        self.usage = usage


class Completions:
    def __init__(self):
        self.calls = 0
        self.rate_limited_once = True
        self.timed_out_once = True
        self.last_params = None

    def create(self, messages, model, temperature=0.2, max_completion_tokens=64, stream=False):
        self.calls += 1
        if model not in KNOWN_MODELS:
            raise BadRequestError(f"unknown model id {model!r} for this provider")
        self.last_params = {
            "temperature": temperature,
            "max_completion_tokens": max_completion_tokens,
            "stream": stream,
        }
        if self.rate_limited_once:
            self.rate_limited_once = False
            raise RateLimitError(retry_after=1.0)
        if self.timed_out_once:
            self.timed_out_once = False
            raise APITimeoutError("read timed out")
        text = "Rate limits are per model, so back off and retry."
        if not stream:
            return {
                "choices": [{"message": {"role": "assistant", "content": text}}],
                "usage": {"prompt_tokens": 18, "completion_tokens": len(text.split())},
            }
        return self._stream(text)

    def _stream(self, text):
        words = text.split()
        chunks = [Chunk([Choice(Delta())])]
        for index, word in enumerate(words):
            piece = word + (" " if index < len(words) - 1 else "")
            chunks.append(Chunk([Choice(Delta(piece))]))
        chunks.append(
            Chunk(
                [Choice(Delta(), finish_reason="stop")],
                usage={"prompt_tokens": 18, "completion_tokens": len(words)},
            )
        )
        return chunks


class Chat:
    def __init__(self):
        self.completions = Completions()


class Groq:
    def __init__(self):
        self.chat = Chat()


def backoff(attempt, base=1.0, cap=8.0, retry_after=None):
    if retry_after is not None:
        return retry_after
    return min(cap, base * 2 ** (attempt - 1))


def chat_with_retry(client, attempts=3):
    waits = []
    for attempt in range(1, attempts + 1):
        try:
            return client.chat.completions.create(
                messages=[{"role": "user", "content": "Why back off?"}],
                model=MODEL_IDS["fast"],
                temperature=0.2,
                max_completion_tokens=64,
            ), waits
        except RateLimitError as exc:
            waits.append(backoff(attempt, retry_after=exc.retry_after))
        except APITimeoutError:
            waits.append(backoff(attempt))
    raise RuntimeError("out of attempts")


client = Groq()
reply, waits = chat_with_retry(client)
print("retry waits:", waits)
print("reply:", reply["choices"][0]["message"]["content"])
print("params:", client.chat.completions.last_params)

stream = client.chat.completions.create(
    messages=[{"role": "user", "content": "Why stream?"}],
    model=MODEL_IDS["fast"],
    stream=True,
)
print("first delta:", stream[0].choices[0].delta.content)
text = "".join(chunk.choices[0].delta.content or "" for chunk in stream)
print("stream chunks:", len(stream))
print("stream text:", text)
print("final usage:", stream[-1].usage)

try:
    client.chat.completions.create(messages=[], model="gpt-4o-mini")
except BadRequestError as exc:
    print("bad model:", exc.status_code, exc)""",
        "line_notes": [
            "The client is one object and chat.completions is the resource that mirrors the OpenAI shape, so the same message list works across providers.",
            "Model ids come from a provider-specific table: gpt-4o-mini is an OpenAI id, not a Groq one, and the server rejects it with 400.",
            "max_completion_tokens bounds only the generated part; the prompt still costs what it costs.",
            "A 429 carries Retry-After, so honour it first; exponential backoff is the fallback when the header is absent.",
            "A timeout is ambiguous - the request may have been processed - so retry only if repeating the generation is safe.",
            "The first stream chunk often carries a role and no content: delta.content is None, so or '' is not cosmetic.",
            "In this simulation usage arrives on the final chunk; real streams may omit it unless requested, so accumulate it when present and never assume it on every chunk.",
        ],
        "expected_output": """retry waits: [1.0, 2.0]
reply: Rate limits are per model, so back off and retry.
params: {'temperature': 0.2, 'max_completion_tokens': 64, 'stream': False}
first delta: None
stream chunks: 12
stream text: Rate limits are per model, so back off and retry.
final usage: {'prompt_tokens': 18, 'completion_tokens': 10}
bad model: 400 unknown model id 'gpt-4o-mini' for this provider""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A chat call works locally and fails in production with 429s and occasional hangs. "
            "First separate the failure classes: a 429 is rate limiting (check the error body, "
            "the model, and Retry-After), a timeout is a transport or latency problem (check the "
            "configured timeout and the time to first token), and a 400 is a bad request - often "
            "a model id copied from another provider or an unsupported parameter. Then "
            "instrument: log the attempt number, error class, wait, and whether the request is "
            "safe to retry. Do not retry a non-idempotent tool call blindly; cap attempts; add "
            "jitter so all clients do not retry in lockstep. If only streaming hangs, the "
            "timeout may apply to reading the next chunk rather than the initial response - test "
            "a non-streaming call to localise it. Finally reproduce with the smallest script "
            "that uses the same client settings."
        ),
        "followups": [
            {
                "q": "Why does low latency not remove the need for streaming?",
                "a": "Latency is the wait before the first token; total generation time still scales with answer length. Streaming lets the user read while the rest is generated, so perceived latency drops even on a fast provider. It also exposes partial failures earlier and lets the user cancel. The cost is more complex client state.",
            },
            {
                "q": "Are Groq model ids the same as OpenAI's?",
                "a": "No. Model ids are provider-specific strings; the same model can be named differently per provider, and an id from another provider returns a 400 or 404. Keep the id in configuration next to the provider, map logical names to ids, and validate at startup instead of discovering it in production.",
            },
            {
                "q": "How do you handle a 429 correctly?",
                "a": "Honour Retry-After when present, otherwise use exponential backoff with jitter. Cap the attempts and the total wait, retry only requests that are safe to repeat, and log the attempt and wait. For batch work, reduce concurrency instead of retrying harder - the limit is per account or model, so more retries do not create capacity.",
            },
            {
                "q": "What is the difference between a timeout and a rate limit?",
                "a": "A rate limit is a definite rejection (HTTP 429): the request did not run, so retrying is safe. A timeout is ambiguous: the server may have processed the request, so retrying can duplicate work - especially a tool call. Both need bounded retries, but only the timeout needs an idempotency story.",
            },
            {
                "q": "Why is the OpenAI-shaped client both an advantage and a trap?",
                "a": "The advantage is one message format and one mental model across providers. The trap is that OpenAI-shaped is not OpenAI-identical: supported parameters, model ids, streaming details, tool-call formats and error classes differ. Keep the differences in one adapter and contract-test the features you actually use.",
            },
        ],
        "spoken_answer": (
            "Groq gives me an OpenAI-shaped chat-completions client on a very fast inference "
            "platform. I create the client with an explicit timeout, keep the provider's model "
            "id in configuration rather than hard-coding it, and send messages with a completion "
            "budget. For chat I stream: I iterate chunks and append delta.content or empty "
            "string, because the first chunk is a role with no content and the last is a finish "
            "reason; usage may only arrive at the end, so I accumulate it. The failure handling is "
            "the real interview topic: a 429 is safe to retry - honour Retry-After, then "
            "exponential backoff with jitter, capped - while a timeout is ambiguous and may "
            "duplicate work, so I retry only idempotent requests. A 400 usually means a model id "
            "or parameter from another provider. Speed is why I choose Groq; discipline about "
            "limits and timeouts is why it stays reliable."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/extended.py names max_completion_tokens among the Groq call parameters. Why bound the completion rather than just the whole request?",
                "a": "Because prompt tokens are already spent when the call starts; the completion budget is the part you can still control. An explicit cap bounds latency and cost, and the finish reason tells you whether the answer was truncated. Keeping it next to temperature in the request also makes the budget visible in review. See app/coach/content/extended.py.",
            },
            {
                "q": "app/coach/content/mentor_code_apps.py computes tokens/sec as completion_tokens / total_time_ms * 1000. Why is that a better throughput signal than total latency alone?",
                "a": "Total latency conflates queueing, time to first token and generation speed. Tokens per second isolates how fast the answer is produced once it starts, while time to first token captures responsiveness. You optimise them differently - prompt and routing for the first, model and output length for the second - so report both. See app/coach/content/mentor_code_apps.py.",
            },
            {
                "q": "app/coach/content/deep_part_bi.py warns that 'OpenAI-compatible' means the shape matches, not the behaviour. What should you probe before trusting Groq's OpenAI-shaped client?",
                "a": "The features you actually use: which parameters are supported, the streaming chunk shape, whether usage is present in the stream, tool-call formats and error classes. Normalise the differences in one adapter and run a contract test per provider. The base URL matching is not evidence that a feature works. See app/coach/content/deep_part_bi.py.",
            },
            {
                "q": "app/coach/judge.py's OpenAICompatibleJudge posts to {base_url}/chat/completions, reads choices[0].message.content, catches httpx.HTTPError, KeyError, IndexError and ValueError, returns None, and does not retry. Which parts would you keep for a latency-sensitive agent and which would you change?",
                "a": "Keep the fail-soft return for a coach that must not crash, the explicit timeout from config, and the broad parse guards. Change the retry story: 429s and timeouts need bounded retries with backoff and jitter, while a 400 should fail fast. Also log the error class and attempt, and treat content None as a parse failure rather than indexing it. See app/coach/judge.py.",
            },
            {
                "q": "app/config.py keeps the provider host, model and timeout in settings. Why should base_url, model id and timeout not be constants inside the client code?",
                "a": "They differ per machine, deployment and test: a laptop, a gateway, an unreachable test host. Settings let tests override them before import, keep environment differences out of code, and make the provider choice visible in one place. A hard-coded timeout also hides hangs instead of surfacing them. See app/config.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Make the rate limiter fire twice and show the waits "
            "[1.0, 2.0]. Remove the or '' in the stream consumer and explain the TypeError on the "
            "role-only chunk. Finally change the model id to an OpenAI one and read the 400."
        ),
        "common_errors": [
            "Copying model ids between providers.",
            "Retrying a timeout without checking idempotency.",
            "Retrying without backoff or jitter.",
            "Indexing chunk.choices[0].delta.content without handling None.",
            "Ignoring usage on the final chunk and reporting zero cost.",
            "Forgetting to set a timeout, so a hang looks like a slow model.",
        ],
        "modifications": [
            "Add a second model id and route by a logical name.",
            "Add jitter to the backoff and print the schedule with a seeded RNG.",
            "Simulate a 500 and retry it, then a 400 and do not.",
            "Track time to first token separately from total tokens using simulated chunk timestamps.",
            "Accumulate usage across chunks instead of reading only the last one.",
        ],
        "challenge": (
            "Write a provider-neutral chat() wrapper around the simulated Groq client: explicit "
            "timeout, bounded retries that honour Retry-After and fall back to exponential backoff "
            "with jitter, an idempotency flag, and usage accumulation. Prove with a scripted fake "
            "that a 429 then a timeout then success returns the text and the waits, while a 400 "
            "fails immediately."
        ),
        "interview": [
            {"q": "How would you make an LLM chat endpoint low-latency and resilient?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why are model ids provider-specific, and how do you manage them?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you retry rate limits and timeouts differently?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
