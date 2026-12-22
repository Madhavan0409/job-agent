"""Deep-topic blueprints, batch BI.

Six hand-written lessons for the generative_ai track: small language models,
edge deployment, the Hugging Face Trainer workflow, LlamaIndex's
document-centric pipeline, the Ollama runtime and OpenAI-compatible APIs.

Nothing here imports the application at module import time. Every
implementation runs on the standard library alone (models and services are
simulated with plain functions), and ``expected_output`` is the exact stdout
of that implementation.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {}

DEEP_BLUEPRINTS.update({
    "adv-slm": {
        "depth": "full",
        "intro": (
            "In one sentence: a small language model is a bet that a task needs less breadth than "
            "a frontier model offers - and the engineering is proving it with an eval, fitting it "
            "in memory, and routing everything else to something bigger. This lesson covers the "
            "capacity arithmetic, the routing policy, working code, a real mis-route and the "
            "follow-ups an interviewer will ask."
        ),
        "what": (
            "An SLM is a model in the millions-to-few-billions range used for a narrow task family: "
            "classification, extraction, routing, tagging, constrained generation. 'Small' is "
            "relative; the defining property is that the model is chosen for a measured task, not "
            "for general world knowledge. Distillation or domain fine-tuning often closes the gap "
            "on that task."
        ),
        "why": (
            "Cost, latency, privacy and control: a 3B model can run on a laptop or phone, needs no "
            "network, and is cheap enough to call per request. The trade is breadth: less world "
            "knowledge, weaker multi-step reasoning, and a tendency to fail confidently on inputs "
            "outside its eval distribution. Choosing by parameter count alone is wrong in both "
            "directions - a big model can be pure waste for extraction, and a small model can "
            "silently fail on a task nobody evaluated."
        ),
        "where": [
            "On-device extraction: dates, amounts and names from documents",
            "Ticket classification and intent routing",
            "Tool selection inside an agent loop",
            "Cheap guardrail checks before a bigger model is called",
            "Draft generation that a larger model verifies or rewrites",
        ],
        "how": [
            "Count parameters from the architecture: per layer, attention is about 4d^2 and the MLP about 8d^2; embeddings add vocab*d.",
            "Convert parameters to memory at the deployment precision: megabytes = params * bits / 8 / 1e6.",
            "Add the KV cache: 2 tensors * layers * kv_heads * head_dim * bytes * context.",
            "Estimate decode speed as memory bandwidth divided by bytes read per token - an upper bound, not a benchmark.",
            "Define the task families and measure every model on a held-out eval set per family, with the same prompts.",
            "Set an accuracy floor per family (a product decision), then route to the cheapest model that clears it.",
            "Escalate when nothing local clears the floor; never lower the floor to make the table look good.",
            "When the gap is capability rather than format, distill the teacher into the student with soft labels and re-evaluate.",
        ],
        "tradeoffs": [
            "Quality vs latency and cost: the small model is one to two orders cheaper, but only sometimes good enough - the eval decides, not the price.",
            "Context vs memory: the KV cache grows linearly with context, so a long request can exhaust a device whose weights fit easily.",
            "Precision vs accuracy: int4 halves memory again over int8 but adds quantisation error; per-group scales reduce it at a small metadata cost.",
            "Routing vs simplicity: a router saves money but adds a policy to test and a new failure mode - the small model being confidently wrong.",
            "Distillation vs plain fine-tuning: soft labels transfer the teacher's uncertainty and class similarity; hard labels are cheaper but throw that signal away.",
            "Privacy vs capability: local inference keeps data on the device, but the model is smaller than what a hosted endpoint offers.",
        ],
        "architecture": [
            "model registry: parameter count, layers, kv heads, head dim, memory per precision",
            "capacity check: weights + KV at the target context vs the device budget",
            "eval table: accuracy per task family per model, measured on held-out prompts",
            "policy: accuracy floor + cost -> chosen model, or escalate",
            "fallback: a larger local model or a hosted endpoint when nothing clears the floor",
            "distillation loop: teacher labels -> student training -> the same eval table again",
        ],
        "worked_example": (
            "In the run below, nano is 33.5M parameters - 17 MB of int4 weights - with a 38 MB KV "
            "cache at 4k context; mini is 334.8M (167 MB) with 201 MB of KV; large is 6.57B "
            "(3287 MB) with 2147 MB of KV and does not fit the 1536 MB budget. The decode ceiling "
            "is inversely proportional to the bytes read per token, so nano's ceiling is about ten "
            "times mini's. On the illustrative eval table, nano clears the 0.85 floor for "
            "classification, extraction needs mini, and reasoning escalates because no local model "
            "reaches the floor."
        ),
        "skeleton": """def transformer_params(layers, d_model, vocab=32000):
    # TODO: 4*d*d attention + 8*d*d MLP per layer, plus vocab*d embeddings
    ...

def kv_mb(layers, kv_heads, head_dim, context, bytes_per=2):
    # TODO: two tensors (K and V), per layer, per token
    ...

MODELS = [("nano", 12, 384, 6, 32), ("mini", 24, 1024, 8, 64), ("large", 32, 4096, 32, 128)]

# TODO: for each model print int4 weight MB, KV MB at 4k, decode ceiling, and whether it fits
# TODO: route each task family to the cheapest model above the accuracy floor
""",
        "implementation": """def transformer_params(layers, d_model, vocab=32000):
    per_layer = 4 * d_model * d_model + 8 * d_model * d_model
    return layers * per_layer + vocab * d_model


def kv_mb(layers, kv_heads, head_dim, context, bytes_per=2):
    return 2 * layers * kv_heads * head_dim * bytes_per * context / 1e6


BANDWIDTH_GB_S = 50      # one device, illustrative
BUDGET_MB = 1536         # memory left for weights plus KV cache

MODELS = [
    ("nano", 12, 384, 6, 32),
    ("mini", 24, 1024, 8, 64),
    ("large", 32, 4096, 32, 128),
]

fits = {}
for name, layers, d_model, kv_heads, head_dim in MODELS:
    params = transformer_params(layers, d_model)
    weights = params * 4 / 8 / 1e6                 # int4
    kv = kv_mb(layers, kv_heads, head_dim, 4096)
    decode = BANDWIDTH_GB_S * 1e3 / weights        # bandwidth-bound upper bound
    fits[name] = weights + kv <= BUDGET_MB
    print(f"{name:5} {params / 1e6:7.1f}M int4={weights:6.0f}MB kv4k={kv:5.0f}MB decode<={decode:6.1f}tok/s fits={fits[name]}")

# Illustrative eval accuracy per task family (not a benchmark).
EVAL = {
    "classify": {"nano": 0.90, "mini": 0.93, "large": 0.94},
    "extract": {"nano": 0.71, "mini": 0.88, "large": 0.91},
    "reason": {"nano": 0.30, "mini": 0.54, "large": 0.81},
}
COST_PER_1K = {"nano": 0.02, "mini": 0.10, "large": 1.20}
FLOOR = 0.85

for task, scores in EVAL.items():
    good = [name for name, score in scores.items() if score >= FLOOR and fits[name]]
    pick = min(good, key=lambda name: COST_PER_1K[name]) if good else "escalate"
    print(f"{task:8} -> {pick}")""",
        "line_notes": [
            "transformer_params follows the repo's own formula: 4d^2 for attention and 8d^2 for the MLP per layer, plus the embedding matrix.",
            "int4 is 0.5 bytes per parameter; the same model at fp16 is four times larger, which is why the precision is part of the deployment decision.",
            "The KV cache is computed from layers, kv heads and head dim - not from the parameter count - so it can dominate at long context.",
            "The decode ceiling divides bandwidth by weight bytes: each generated token reads the whole model once, so fewer bytes means more tokens per second.",
            "'fits' is a budget check (weights plus KV), not a benchmark; the real device also needs OS and application memory.",
            "The EVAL table is illustrative and labelled as such; in a real decision it would come from a held-out set per family.",
            "The router picks the cheapest model above the floor, and returns 'escalate' rather than the best of a bad set.",
        ],
        "expected_output": """nano     33.5M int4=    17MB kv4k=   38MB decode<=2983.1tok/s fits=True
mini    334.8M int4=   167MB kv4k=  201MB decode<= 298.7tok/s fits=True
large  6573.5M int4=  3287MB kv4k= 2147MB decode<=  15.2tok/s fits=False
classify -> nano
extract  -> mini
reason   -> escalate""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A team ships a 1.1B model on a 4 GB tablet. Weights fit at int4 (about 550 MB), the "
            "demo is fast, but a week later users report crashes in long chats. Nothing about the "
            "model changed. Diagnose with arithmetic before touching the model: weights plus KV "
            "plus OS reserve at the context users actually reach. At 32k tokens the KV cache alone "
            "is roughly 1.5 GB for a 22-layer GQA model at fp16, so the process is far over budget. "
            "The fixes, cheapest first: cap the context, quantise the KV cache, reduce kv heads "
            "(GQA/MQA), or offload old context to a summary. Do not 'fix' it by quantising the "
            "weights further - the leak is context, not weights - and reproduce at the real context "
            "length, not in a 2k-token demo."
        ),
        "followups": [
            {
                "q": "Why can a 3B model be slower than a 7B one?",
                "a": "Because decode speed depends on bytes moved per token, not parameter count alone: precision, KV-cache size, batch size, memory bandwidth and the runtime all matter. A 3B model at fp16 moves 6 GB per token, a 7B at int4 moves 3.5 GB, so the 7B can win. Measure tokens per second at the same context and batch before believing a size-based guess.",
            },
            {
                "q": "When would you fine-tune or distill instead of routing to a bigger model?",
                "a": "When the failure is format, tone or domain vocabulary and you have labelled data, distillation or fine-tuning removes the call entirely. Route when the big model is already correct and only too expensive. If the small model fails because the task needs knowledge it never saw, training on a few hundred examples will not fix it - escalate instead.",
            },
            {
                "q": "How do you know the eval table is trustworthy?",
                "a": "Held-out prompts per family, the same prompt template for every model, enough examples to see the variance, and a check for contamination (did the model or the prompt set leak?). The numbers in the lesson are illustrative; a decision needs measured numbers with a confidence interval, not a plausible-looking table.",
            },
            {
                "q": "What does distillation actually transfer?",
                "a": "The teacher's full distribution over outputs, not just the argmax. Soft targets encode which classes are similar and how uncertain the teacher is, so the student learns the shape of the decision boundary with fewer examples. Standard practice trains on a temperature-smoothed KL between teacher and student, then evaluates the student on the same task metric.",
            },
            {
                "q": "Why keep a hosted fallback if the local model is 'good enough'?",
                "a": "Because 'good enough' is per family and per input. The fallback covers the hard slice: long documents, unusual formats, open-ended reasoning. The router makes the choice explicit, so you can measure the fraction escalated and its cost instead of discovering the gap through user complaints.",
            },
        ],
        "spoken_answer": (
            "A small language model is chosen for a narrow task, not for general knowledge. I "
            "count its parameters, convert that to weight memory at the deployment precision, add "
            "the KV cache for the context I actually need, and check the total against the device "
            "budget. Decode speed is bounded by memory bandwidth divided by bytes per token, so a "
            "smaller or more quantised model is faster in proportion. Then the important part: I "
            "measure each model per task family and set an accuracy floor. The router sends a task "
            "to the cheapest model above the floor and escalates otherwise. That is the whole SLM "
            "discipline - capacity maths, a measured eval and an explicit escalation policy. In "
            "this repo the local qwen2.5:3b is exactly that: used for enrichment behind a RAM "
            "guard, with a deterministic fallback and a provider chain."
        ),
        "project_drill": [
            {
                "q": "app/config.py defaults to ollama_model='qwen2.5:3b' and ollama_min_free_ram_mb=1200. Why does a local model need a RAM guard?",
                "a": "Because a local model is an edge deployment: the device may not have room, and loading it anyway can thrash memory and freeze the app. The guard turns an opaque timeout into a fast, explained fallback ('free RAM below guard'), which is the same budget check the lesson computes. See app/config.py and app/domain/llm.py.",
            },
            {
                "q": "app/domain/llm.py compares models with m.split(':')[0] == settings.ollama_model.split(':')[0]. What does that catch, and what does it miss?",
                "a": "It catches a model family that is not installed at all - qwen versus llama. It misses a different tag of the same family: qwen2.5:7b passes when the setting is qwen2.5:3b, even though memory and speed differ. It is a partial check, which is why the RAM guard is a second line of defence. See app/domain/llm.py.",
            },
            {
                "q": "app/coach/judge.py get_judge tries Ollama first and falls back to an OpenAI-compatible endpoint. How is that a routing policy?",
                "a": "It is local-first escalation: provider='auto' picks the cheapest available option (the local model), and only when it is unavailable does it use the configured remote endpoint. provider='none' disables both. The policy is explicit and testable, exactly like the EVAL table in the lesson. See app/coach/judge.py.",
            },
            {
                "q": "app/domain/matching.py only calls the LLM when the description is long, the budget is not exhausted and the client is available, and evaluate_job works without llm_extra. Why is that the SLM mindset?",
                "a": "The model is used only where it adds value - a long description worth parsing - and every call is bounded by a budget. The deterministic path is the baseline, and the LLM enriches text matching without being able to add skills the candidate does not have. That is a narrow task with a measured fallback, not a general assistant. See app/domain/matching.py.",
            },
            {
                "q": "tests/conftest.py points OLLAMA_HOST at an unreachable port before importing the app. Why does that matter for testing edge behaviour?",
                "a": "It makes the 'no model on this device' path deterministic and fast: status() fails immediately instead of hanging on a real server or depending on whether a model happens to be running. Edge code must be tested under the constraint, not only on a developer machine with the model loaded. See tests/conftest.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set FLOOR to 0.50 and explain every routing change "
            "using the table: which family moves, and which risk you just accepted? Finally, raise "
            "the context from 4k to 32k in the KV calculation and say which model stops fitting."
        ),
        "common_errors": [
            "Comparing models by parameter count alone, ignoring precision, KV cache and bandwidth.",
            "Forgetting the KV cache when deciding whether a model fits a device.",
            "Treating the bandwidth bound as a measured benchmark.",
            "Lowering the accuracy floor so the router can pick the cheap model.",
            "Evaluating on the same prompts that were used to choose the model.",
        ],
        "modifications": [
            "Add a fourth model and a 16-bit row to the capacity table.",
            "Change the context from 4k to 32k and watch the fits column flip.",
            "Make the router consider latency as well as cost, and explain the new choice.",
            "Replace the eval dict with a function that reads measured scores from a file.",
        ],
        "challenge": (
            "Build a per-family eval set of 20 prompts with expected answers, run two models, and "
            "derive the routing policy from the measured table. Report the accuracy you gave up "
            "per family and the cost you saved, and defend the floor you chose."
        ),
        "interview": [
            {"q": "When is a small model the right choice?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you decide between routing, distillation and a bigger model?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can a smaller model be slower?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
})

DEEP_BLUEPRINTS.update({
    "adv-edge-ai": {
        "depth": "full",
        "intro": (
            "In one sentence: edge AI is deployment under a hard physical budget - memory, "
            "bandwidth, power and heat - so the winner is the model that fits and stays fast on "
            "the device, not the one with the best desktop benchmark. This lesson does the "
            "arithmetic, shows the hidden KV-cache cost, quantises real numbers and walks through "
            "a thermal debugging case."
        ),
        "what": (
            "Running inference close to the user - phone, laptop, browser, embedded board - "
            "instead of in a data centre. The techniques are quantisation, pruning, distillation "
            "and hardware-specific runtimes, and the discipline is measuring on the target device "
            "under sustained load."
        ),
        "why": (
            "Privacy (data never leaves the device), offline operation, latency without a network "
            "round trip and no per-call cost. The constraints are physical: RAM, memory bandwidth, "
            "battery and thermal envelope. A model that is 10% too large does not run 10% slower - "
            "it fails, or swaps, or throttles, which is why the budget must be checked before the "
            "demo."
        ),
        "where": [
            "On-device OCR, transcription and translation",
            "Private assistants on a laptop or phone",
            "Local-first desktop apps, like this repo with SQLite and Ollama",
            "Browser inference over WebGPU or WASM",
            "Robots and IoT boards with a fixed power budget",
        ],
        "how": [
            "Estimate the weights: params * bits / 8 bytes, plus scales and metadata.",
            "Estimate the KV cache: 2 tensors * layers * kv_heads * head_dim * bytes * context.",
            "Check weights + KV against device RAM minus the OS and application reserve.",
            "For decode, compute the bandwidth bound: bandwidth / bytes read per token.",
            "For prefill, compute 2 * params * prompt tokens FLOPs and divide by sustained compute.",
            "Quantise int8 or int4, measure the error on real weights, and prefer per-group scales when outliers matter.",
            "Profile on the device: warm up, run for minutes, and record tokens per second and temperature, not one burst.",
            "Add a server fallback for the slice the device cannot serve, and route by difficulty.",
        ],
        "tradeoffs": [
            "Precision vs memory and speed: int4 halves the bytes again but the error grows, especially with a per-tensor scale and outliers.",
            "Context vs KV memory: a longer context costs memory linearly and bandwidth on every decode step, even when the weights fit.",
            "Latency vs quality: the smallest model answers fastest and is the one most likely to be wrong on hard inputs.",
            "Privacy and offline vs capability: local inference keeps the data, but the model is far smaller than a hosted frontier model.",
            "Battery and heat vs sustained throughput: the first minute is not the workload; throttling decides the real tokens per second.",
            "One device vs many: a benchmark on your laptop says almost nothing about a phone with half the bandwidth.",
        ],
        "architecture": [
            "artifacts: one weight file per precision (fp16, int8, int4) plus tokenizer",
            "device profile: RAM, bandwidth, cores, accelerator support, thermal envelope",
            "runtime: Ollama, llama.cpp, ONNX Runtime, TFLite or a vendor SDK",
            "KV-cache manager: context cap, quantised cache, paging or summarisation",
            "fallback: a server endpoint for requests the device cannot serve",
            "telemetry: latency, tokens per second, memory pressure and throttling events",
        ],
        "worked_example": (
            "In the run below a 1.1B model is 2200 MB at fp16 - it never fits a 2048 MB device with "
            "a 400 MB reserve - 1100 MB at int8 and 550 MB at int4. The KV cache at 32k context is "
            "1476 MB, larger than the whole int4 model, so even int4 fails at 32k while fitting "
            "comfortably at 8k. Decode is bandwidth-bound: on a 25 GB/s device the ceiling doubles "
            "from about 23 to about 45 tokens per second when weights go int8 to int4. The "
            "quantisation demo shows the price: maximum error 0.003 at int8 but 0.03 at int4 on the "
            "same vector."
        ),
        "skeleton": """def weights_mb(params, bits):
    # TODO: params * bits / 8 / 1e6
    ...

def kv_mb(layers, kv_heads, head_dim, context, bytes_per=2):
    # TODO: two tensors (K and V) per layer per token
    ...

def quantize(values, bits):
    # TODO: symmetric scale, integer codes, dequantise, max error
    ...

# TODO: for 16, 8 and 4 bits print weights, KV at 2k/8k/32k, whether it fits, decode ceiling
# TODO: print the quantisation error for the same weight vector at 8 and 4 bits
""",
        "implementation": """def weights_mb(params, bits):
    return params * bits / 8 / 1e6


def kv_mb(layers, kv_heads, head_dim, context, bytes_per=2):
    return 2 * layers * kv_heads * head_dim * bytes_per * context / 1e6


def quantize(values, bits):
    qmax = 2 ** (bits - 1) - 1
    scale = max(abs(v) for v in values) / qmax
    ints = [round(v / scale) for v in values]
    dequant = [round(i * scale, 3) for i in ints]
    error = max(abs(a - b) for a, b in zip(values, dequant))
    return ints, dequant, round(error, 3)


PARAMS = 1_100_000_000
LAYERS, KV_HEADS, HEAD_DIM = 22, 8, 64
DEVICE_RAM_MB = 2048
RESERVE_MB = 400          # OS and app overhead
BANDWIDTH_GB_S = 25      # phone-class memory bandwidth

for bits in (16, 8, 4):
    weights = weights_mb(PARAMS, bits)
    for context in (2048, 8192, 32768):
        kv = kv_mb(LAYERS, KV_HEADS, HEAD_DIM, context)
        total = weights + kv
        fits = total <= DEVICE_RAM_MB - RESERVE_MB
        decode = BANDWIDTH_GB_S * 1e3 / weights   # bandwidth-bound ceiling
        print(f"int{bits:<2} ctx{context:5}: weights={weights:5.0f} kv={kv:5.0f} total={total:5.0f}MB fits={fits} decode<={decode:5.1f}tok/s")

weights = [0.12, -0.98, 0.55, 0.01, 0.73]
for bits in (8, 4):
    print(f"int{bits} quantize:", quantize(weights, bits))""",
        "line_notes": [
            "weights_mb is the whole memory story in one line: parameters times bits over eight.",
            "kv_mb counts K and V separately, per layer, per token - the part that surprises people who only budget for weights.",
            "The device budget subtracts an OS reserve; a model that exactly fills RAM is already broken.",
            "Decode divides bandwidth by weight bytes: it is a ceiling for memory-bound generation, not a promise.",
            "quantize uses one symmetric scale per tensor - simple, and the reason an outlier hurts every other value.",
            "The max error is the number to compare across precisions; the dequantised list shows where it comes from.",
        ],
        "expected_output": """int16 ctx 2048: weights= 2200 kv=   92 total= 2292MB fits=False decode<= 11.4tok/s
int16 ctx 8192: weights= 2200 kv=  369 total= 2569MB fits=False decode<= 11.4tok/s
int16 ctx32768: weights= 2200 kv= 1476 total= 3676MB fits=False decode<= 11.4tok/s
int8  ctx 2048: weights= 1100 kv=   92 total= 1192MB fits=True decode<= 22.7tok/s
int8  ctx 8192: weights= 1100 kv=  369 total= 1469MB fits=True decode<= 22.7tok/s
int8  ctx32768: weights= 1100 kv= 1476 total= 2576MB fits=False decode<= 22.7tok/s
int4  ctx 2048: weights=  550 kv=   92 total=  642MB fits=True decode<= 45.5tok/s
int4  ctx 8192: weights=  550 kv=  369 total=  919MB fits=True decode<= 45.5tok/s
int4  ctx32768: weights=  550 kv= 1476 total= 2026MB fits=False decode<= 45.5tok/s
int8 quantize: ([16, -127, 71, 1, 95], [0.123, -0.98, 0.548, 0.008, 0.733], 0.003)
int4 quantize: ([1, -7, 4, 0, 5], [0.14, -0.98, 0.56, 0.0, 0.7], 0.03)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A demo runs at 40 tokens per second on a laptop, then a phone gets hot and drops to "
            "5 after a minute. Nothing is wrong with the code. Diagnose in order: (1) is it the "
            "same context length and batch? (2) is the model actually int4 on the phone, or did the "
            "runtime fall back to fp16? (3) what is the sustained clock after thermal throttling, "
            "and what is the battery profile? (4) is the phone swapping because the KV cache grew? "
            "Measure tokens per second over minutes, with temperature and memory pressure, before "
            "changing anything. The typical fixes are a smaller context cap, a quantised KV cache, "
            "a lower-power model or offloading the hard slice to a server. A desktop benchmark is "
            "not evidence about a phone."
        ),
        "followups": [
            {
                "q": "Why is decode bandwidth-bound while prefill is compute-bound?",
                "a": "During decode, each new token needs a full pass over the weights and the KV cache but produces only one token - a few FLOPs per byte moved, so the memory bus is the limit. During prefill, the same weights process many prompt tokens at once, so arithmetic intensity is high and the compute units are the limit. That is why prompt length hurts time-to-first-token while context length hurts every decode step.",
            },
            {
                "q": "Why not use int4 everywhere?",
                "a": "Because quantisation is lossy: with a per-tensor scale an outlier compresses the rest of the range, and some components (embeddings, norms, the output head, early layers) are more sensitive than others. int4 is usually fine for large linear weights with per-group scales, and risky for small or outlier-heavy tensors. Measure task accuracy per precision instead of assuming.",
            },
            {
                "q": "How does the KV cache scale, and what do you do about it?",
                "a": "It grows linearly with context, batch and layers, and with kv-heads times head-dim. Levers: fewer kv heads (GQA/MQA), quantised KV, paged allocation, a context cap, or summarising old turns. It is often the largest term at long context, which is why 'the weights fit' is not the same as 'the model fits'.",
            },
            {
                "q": "Why does a desktop benchmark not predict a phone?",
                "a": "Different memory bandwidth, thermal envelope, core mix, OS memory pressure and accelerator support. A laptop can burst far above its sustained power; a phone cannot. The same model can be two to ten times slower on a phone, and the ranking between two models can change. Profile on the target.",
            },
            {
                "q": "When do you stop optimising the model and add a server fallback?",
                "a": "When the device cannot meet the latency or quality floor for a slice of traffic. Keep the small model for the common case, route hard inputs to the server, and measure the escalation rate. Optimising for the worst case on-device often costs more than a fallback that is used 5% of the time.",
            },
        ],
        "spoken_answer": (
            "Edge AI means inference under a device budget. I start with the arithmetic: weights "
            "are parameters times bits over eight; the KV cache is two tensors per layer per token, "
            "so it grows with context; and the device must hold both plus the OS. Decode is "
            "bandwidth-bound - each token reads the model once - so quantisation helps twice, by "
            "fitting and by moving fewer bytes, at the cost of accuracy. Prefill is compute-bound, "
            "so time to first token scales with prompt length. Then I profile on the real device "
            "under sustained load, because thermals and bandwidth, not FLOPs, decide what users "
            "see. If the hard slice still misses the floor, I add a server fallback instead of "
            "over-optimising for the worst case. This repo is a local-first version of the same "
            "idea: SQLite and a local Ollama model, with a RAM guard and a deterministic fallback."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py reads free RAM with ctypes or /proc/meminfo and skips the model when it is below the guard. Why is that an edge-AI decision?",
                "a": "Because the device is the constraint. Loading a model that does not fit causes swapping and stalls the whole app, so the guard treats RAM as a hard budget and falls back deterministically. It is the same check as the 'fits' column in the lesson, just measured at runtime. See app/domain/llm.py and app/config.py.",
            },
            {
                "q": "app/config.py sets a 90-second Ollama timeout and a 1200 MB RAM floor. What do those two settings protect against?",
                "a": "The timeout bounds a slow or hung local server - on a small device a long prompt can take minutes - and the RAM floor prevents a load that would thrash. Together they turn an unbounded local call into a bounded one with a fallback. See app/config.py.",
            },
            {
                "q": "app/db/base.py uses SQLite with WAL, a 30-second busy timeout and NullPool. How does that fit the local-first architecture?",
                "a": "SQLite needs no server and runs on the same device, WAL lets readers and the background writer proceed together, the busy timeout absorbs short lock contention, and NullPool avoids exhausting a fixed pool with several background workers. It is an edge deployment choice: the database is a file on the machine. See app/db/base.py.",
            },
            {
                "q": "requirements.txt pins ollama and langchain-ollama, yet app/domain/llm.py calls Ollama over httpx directly. What does that buy on a constrained device?",
                "a": "A smaller dependency surface and full control of the timeout, payload and fallback - the code you ship is the code that runs, with no framework layer between the app and the local server. The lesson's api() function is deliberately the same shape: a tiny transport you can reason about. See requirements.txt and app/domain/llm.py.",
            },
            {
                "q": "tests/conftest.py points OLLAMA_HOST at an unreachable port. Why is that better than mocking the model?",
                "a": "It tests the real failure path - connection refused - quickly and deterministically, so every test exercises the fallback the device would hit when no model is available. A mock would test a fictional server. See tests/conftest.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change the context to 16384 and find the exact precision "
            "at which the model stops fitting. Finally halve BANDWIDTH_GB_S and explain which lines "
            "change and which do not - and why that is the difference between a memory limit and a "
            "speed limit."
        ),
        "common_errors": [
            "Benchmarking on a desktop and assuming the phone behaves the same.",
            "Budgeting for weights and forgetting the KV cache.",
            "Assuming quantisation is lossless because the output still looks fluent.",
            "Filling the device RAM with no OS reserve.",
            "Measuring one burst instead of sustained throughput after throttling.",
        ],
        "modifications": [
            "Quantise with per-group scales (group size 2) instead of one scale per tensor, and compare the max error.",
            "Add a thermal cap to the decode ceiling and show when it starts to dominate.",
            "Add an MQA model (kv_heads=1) and compare the KV column with GQA.",
            "Make the device budget a parameter and print a recommendation per device.",
        ],
        "challenge": (
            "Given a target device - 2 GB RAM, 25 GB/s, a 10 W sustained envelope - choose the "
            "precision and maximum context for a 1.1B model, defend the choice with the arithmetic, "
            "and name the one measurement you would take before shipping."
        ),
        "interview": [
            {"q": "Why does a quantised model run faster on a phone?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you decide what runs on-device vs in the cloud?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can context length break a model that fits in memory?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
})

DEEP_BLUEPRINTS.update({
    "genai-hf-trainer": {
        "depth": "full",
        "intro": (
            "In one sentence: the Hugging Face Trainer is a correct training loop wrapped around "
            "three decisions you still have to make - the metric, the checkpoint and when to stop "
            "- and the loss is not the metric. This lesson builds a miniature Trainer, shows loss "
            "and accuracy disagreeing, and explains gradient accumulation and early stopping with "
            "the follow-ups an interviewer will ask."
        ),
        "what": (
            "Trainer is a library training loop for standard fine-tuning tasks. TrainingArguments "
            "holds batch size, learning rate, epochs, mixed precision, gradient accumulation, and "
            "the evaluation and checkpoint strategy; Trainer runs the loop, evaluates, logs and "
            "selects checkpoints. compute_metrics turns predictions into your task metric, and "
            "callbacks such as EarlyStoppingCallback act on that metric."
        ),
        "why": (
            "The loop is boilerplate; correctness comes from the data, the metric and the "
            "checkpoint decisions. The default objective is the model's loss, which keeps falling "
            "long after the task metric stops improving - so 'best checkpoint by loss' can ship a "
            "worse model than 'best checkpoint by accuracy or F1'. Trainer makes those decisions "
            "explicit configuration, and a deep answer names them."
        ),
        "where": [
            "Fine-tuning a classifier on labelled text",
            "Parameter-efficient tuning of an instruction model",
            "Reproducible training runs with fixed seeds and logging",
            "Early stopping to save compute on a small dataset",
        ],
        "how": [
            "Tokenise the dataset and build a collator that pads a batch correctly.",
            "Set TrainingArguments: output_dir, learning rate, epochs, per-device batch size, gradient accumulation, eval and save strategy, precision.",
            "Write compute_metrics(EvalPrediction) -> dict: argmax the logits, then compute accuracy or F1 against the labels.",
            "Construct Trainer(model, args, train_dataset, eval_dataset, data_collator, processing_class=tokenizer, compute_metrics=...).",
            "Set metric_for_best_model and greater_is_better, and load_best_model_at_end=True so the best checkpoint is restored.",
            "Keep eval and save strategies aligned; otherwise the best checkpoint may not exist on disk at the end.",
            "Add EarlyStoppingCallback(early_stopping_patience=...) to stop after N evaluations without improvement.",
            "Read the log history afterwards: if loss improves while the metric degrades, you are overfitting on the metric that does not matter.",
        ],
        "tradeoffs": [
            "Loss vs task metric: loss is smooth and differentiable but can reward confidence rather than correctness; the metric is what users see and is often noisy.",
            "More epochs vs early stopping: longer training can improve the metric or overfit; early stopping decides with the validation set, at the cost of a patience hyperparameter.",
            "Bigger batch vs gradient accumulation: accumulation simulates a big batch on one device but does not speed up the forward passes.",
            "Mixed precision vs stability: fp16/bf16 saves memory and time, but fp16 can overflow and needs loss scaling.",
            "Checkpoint frequency vs disk and time: saving every step is wasteful; saving too rarely loses the best point.",
            "One metric vs several: optimising a single metric can hide regressions in another (accuracy up, F1 for the minority class down).",
        ],
        "architecture": [
            "dataset + collator -> batches of tensors",
            "model -> logits -> loss (train) or predictions (eval)",
            "compute_metrics -> task metric dict",
            "TrainingArguments -> loop policy: accumulation, precision, eval/save strategy",
            "callbacks -> logging, early stopping, best-checkpoint selection",
            "trainer.train() -> history -> trainer.evaluate() on the held-out split",
        ],
        "worked_example": (
            "In the run below the toy model reaches its best accuracy (0.875) at epoch 1 and never "
            "beats it, while the loss keeps falling to 0.3862 by epoch 20. Checkpointing on loss "
            "keeps epoch 20; checkpointing on accuracy keeps epoch 1. Early stopping with "
            "patience 5 stops at epoch 6 instead of running the remaining 14 epochs. With "
            "per-device batch 1 and 4 accumulation steps, 8 examples means 2 optimizer steps per "
            "epoch - the effective batch is 4, but the model still saw every example."
        ),
        "skeleton": """import math

def sigmoid(z):
    ...

DATA = [(-1.0, 0), (-0.8, 0), (-0.5, 0), (0.2, 0), (0.4, 1), (0.6, 1), (0.7, 0), (0.9, 1)]

def evaluate(w, b):
    # TODO: return (loss, accuracy) as the compute_metrics callback would
    ...

# TODO: train for 20 epochs, one pass over DATA per epoch
# TODO: record (epoch, loss, accuracy, weight) per epoch
# TODO: print the best checkpoint by loss and by accuracy
# TODO: apply patience 5 to the best accuracy and print where early stopping fires
""",
        "implementation": """import math


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


# One feature, binary label, with one point that cannot be separated.
DATA = [(-1.0, 0), (-0.8, 0), (-0.5, 0), (0.2, 0), (0.4, 1), (0.6, 1), (0.7, 0), (0.9, 1)]


def evaluate(w, b):
    probs = [sigmoid(w * x + b) for x, _ in DATA]
    loss = -sum(
        y * math.log(p + 1e-9) + (1 - y) * math.log(1 - p + 1e-9)
        for p, (_, y) in zip(probs, DATA)
    ) / len(DATA)
    accuracy = sum((p > 0.5) == bool(y) for p, (_, y) in zip(probs, DATA)) / len(DATA)
    return round(loss, 4), round(accuracy, 3)


LR, EPOCHS = 0.5, 20
BATCH_SIZE, ACCUM_STEPS = 1, 4
print("optimizer steps per epoch:", math.ceil(len(DATA) / (BATCH_SIZE * ACCUM_STEPS)))

w = b = 0.0
history = []
for epoch in range(1, EPOCHS + 1):
    for x, y in DATA:
        p = sigmoid(w * x + b)
        w += LR * (y - p) * x
        b += LR * (y - p)
    loss, accuracy = evaluate(w, b)
    history.append((epoch, loss, accuracy, round(w, 2)))

for row in history:
    print(row)

best_loss = min(history, key=lambda row: row[1])
best_metric = max(history, key=lambda row: (row[2], -row[0]))
print("best by loss:    ", best_loss)
print("best by accuracy:", best_metric)

patience = 5
stop = EPOCHS
for epoch, _, accuracy, _ in history:
    if epoch > best_metric[0] and epoch - best_metric[0] >= patience:
        stop = epoch
        break
print("early stopping at epoch", stop)""",
        "line_notes": [
            "evaluate is the compute_metrics callback: it returns the task metric (accuracy) next to the loss.",
            "The training loop updates w and b after every example - batch size 1 - while ACCUM_STEPS says how many micro-batches an optimizer step would sum.",
            "math.ceil(8 / 4) = 2 optimizer steps per epoch: accumulation changes the step count, not the number of examples seen.",
            "history is the Trainer's log: one row per evaluation, which is what you inspect before trusting a checkpoint.",
            "best_metric breaks ties toward the earliest epoch with (row[2], -row[0]), matching save-on-first-improvement.",
            "Patience is counted from the best epoch, so early stopping fires five evaluations later, not five epochs after training starts.",
        ],
        "expected_output": """optimizer steps per epoch: 2
(1, 0.5418, 0.875, 0.77)
(2, 0.4808, 0.875, 1.25)
(3, 0.4504, 0.875, 1.58)
(4, 0.4328, 0.875, 1.83)
(5, 0.4214, 0.875, 2.02)
(6, 0.4135, 0.875, 2.18)
(7, 0.4078, 0.875, 2.32)
(8, 0.4034, 0.875, 2.43)
(9, 0.4001, 0.75, 2.53)
(10, 0.3974, 0.75, 2.62)
(11, 0.3953, 0.75, 2.7)
(12, 0.3935, 0.75, 2.77)
(13, 0.392, 0.75, 2.84)
(14, 0.3908, 0.75, 2.9)
(15, 0.3897, 0.75, 2.95)
(16, 0.3888, 0.75, 3.0)
(17, 0.388, 0.75, 3.05)
(18, 0.3874, 0.75, 3.09)
(19, 0.3868, 0.75, 3.13)
(20, 0.3862, 0.75, 3.17)
best by loss:     (20, 0.3862, 0.75, 3.17)
best by accuracy: (1, 0.5418, 0.875, 0.77)
early stopping at epoch 6""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A fine-tuned classifier looks great in the training log - loss down every epoch - but "
            "the deployed model is worse than the base model. Diagnose in this order: (1) which "
            "checkpoint was loaded? If load_best_model_at_end is False, it is the last one. (2) What "
            "does the eval metric say per epoch? If it peaked early and fell, you overfit. (3) Is "
            "compute_metrics measuring the real task or a proxy that disagrees with it - accuracy "
            "on an imbalanced set, for example? (4) Do the eval and save strategies line up, or is "
            "the best checkpoint simply missing from disk? Fix by setting metric_for_best_model, "
            "greater_is_better and load_best_model_at_end, adding early stopping, and evaluating "
            "the restored checkpoint on a held-out split. Never conclude from the training loss."
        ),
        "followups": [
            {
                "q": "Why is the loss not the metric?",
                "a": "Loss measures how well the model fits the probabilities of the labels; it keeps improving as the model becomes more confident, even when the decisions stop improving or get worse. The task metric measures what users care about - accuracy, F1, exact match - and it is the one to checkpoint on. The lesson's run shows exactly that: loss falls to 0.3862 while accuracy falls from 0.875 to 0.75.",
            },
            {
                "q": "What does gradient accumulation actually do?",
                "a": "It sums (or averages) gradients over several micro-batches before one optimizer step, so the effective batch is micro-batch times accumulation steps. It saves memory because only one micro-batch is held at a time, but it does not reduce the total forward and backward compute. Batch-norm statistics and some schedulers still see the micro-batch, which is a real difference from one large batch.",
            },
            {
                "q": "How do you choose the metric for best-model selection?",
                "a": "Pick the metric that matches the product cost: F1 or recall for the minority class when misses are expensive, exact match for extraction, loss only as a tie-breaker. Then set metric_for_best_model and greater_is_better explicitly, and check the per-epoch table for the point where the metric peaks - that is the checkpoint you want.",
            },
            {
                "q": "Why does early stopping need a patience parameter?",
                "a": "Because validation metrics are noisy: a metric can dip for a few epochs and then improve. Patience trades compute for the chance to recover. Too small stops on noise, too large wastes time and may overfit. It is a hyperparameter chosen on a validation run, not a constant.",
            },
            {
                "q": "What do you check before trusting a Trainer run?",
                "a": "That the data split is held out and not shuffled across train/eval, that the tokenizer and collator match the model, that compute_metrics is tested on a hand-built batch, that the eval and save strategies line up, and that the restored best checkpoint is evaluated once more on an untouched split. Then compare with a simple baseline - a run that beats nothing is not progress.",
            },
        ],
        "spoken_answer": (
            "Trainer is the standard loop, but the interview is about the decisions around it. I "
            "set TrainingArguments for batch size, learning rate, epochs, accumulation and the "
            "eval/save strategy; I write compute_metrics so evaluation reports the task metric, "
            "not just loss; and I set metric_for_best_model with load_best_model_at_end so the "
            "checkpoint I deploy is the best one on that metric, with early stopping to avoid "
            "wasting epochs. The key trap is that loss and the task metric disagree: in the "
            "lesson, loss falls for twenty epochs while accuracy peaks at the first and drops "
            "later. Mixed precision and accumulation are memory tools, not quality tools. Before "
            "trusting a run I check the split, the collator, the metric implementation and the "
            "restored checkpoint."
        ),
        "project_drill": [
            {
                "q": "This repo does not depend on transformers or Trainer. Where does app/coach/evaluation.py apply the same 'metric, not loss' discipline?",
                "a": "The rubric is deterministic first and the final score is always recomputed from the five weighted dimensions, even when a local LLM refines the wording. The LLM cannot rescue a thin answer: its per-dimension change is bounded. That is compute_metrics with a guard - the metric is the authority, and the model output is only an input to it. See app/coach/evaluation.py.",
            },
            {
                "q": "app/coach/judge.py normalise_judgement accepts lists, strings and a points schema, caps every list and drops unknown shapes. Why does a metric callback need that robustness?",
                "a": "Because model output is untrusted: a missing key, a string where a list was expected, or twenty points instead of three would crash the loop or distort the score. Normalising at the boundary keeps the metric total and comparable across runs, exactly as compute_metrics must handle malformed logits or labels. See app/coach/judge.py.",
            },
            {
                "q": "app/coach/content/mentor_code_apps.py stores a minimal train() for the genai-hf-trainer topic. What does it log, and why?",
                "a": "It logs per-epoch loss in a list of dicts - the same history the lesson prints - so you can see the curve rather than only the final weight. The lesson extends that with the task metric and the checkpoint decision, which is the part the snippet leaves out. See app/coach/content/mentor_code_apps.py.",
            },
            {
                "q": "tests/test_coach_evaluation.py exists to pin the rubric. How is that like a metric regression test?",
                "a": "It fixes the expected score for known answers, so a change in weights or heuristics that silently moves the metric is caught. In training, the analogue is evaluating the restored checkpoint on a frozen split and comparing with the recorded number before shipping. See tests/test_coach_evaluation.py.",
            },
            {
                "q": "app/coach/models.py keeps QuestionBankItem rows. Why does a checkpoint need an identity beyond its weights?",
                "a": "Because a weight file without the tokenizer, the label mapping, the metric and the data version is not reproducible - you cannot say what it was trained for. A checkpoint is weights plus configuration plus provenance, which is why a database row or a model card matters as much as the file. See app/coach/models.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then change patience to 1 and 10 and compare where early "
            "stopping fires. Finally set LR to 0.05 and explain why the accuracy peak moves - and "
            "whether the 'best by loss' checkpoint becomes a better one."
        ),
        "common_errors": [
            "Deploying the last checkpoint because the loss looked good.",
            "Using accuracy on an imbalanced dataset without checking the minority class.",
            "Mismatching eval and save strategies with load_best_model_at_end.",
            "Treating gradient accumulation as a speed-up rather than a memory trick.",
            "Comparing runs without the same split, tokenizer and metric.",
        ],
        "modifications": [
            "Replace accuracy with macro F1 in evaluate and see whether the best epoch changes.",
            "Add a second metric and choose the checkpoint by a combined rule.",
            "Implement gradient accumulation explicitly: accumulate the two micro-batch gradients and apply one step, then compare with the per-example loop.",
            "Add a learning-rate decay per epoch and describe its effect on the loss curve.",
        ],
        "challenge": (
            "Design a training run for a small classifier where the deployment metric is recall "
            "at a fixed false-positive rate. Choose the Trainer settings, write compute_metrics, "
            "and explain what you would inspect before shipping."
        ),
        "interview": [
            {"q": "How do you choose the best checkpoint?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What does compute_metrics do and why is it needed?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why does gradient accumulation not speed up training?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
})

DEEP_BLUEPRINTS.update({
    "genai-llamaindex": {
        "depth": "full",
        "intro": (
            "In one sentence: LlamaIndex is document-centric plumbing - Documents become Nodes, "
            "Nodes go into an Index, and a QueryEngine retrieves Nodes and synthesises an answer - "
            "and the part people forget is that synthesis has a context budget. This lesson builds "
            "the pipeline by hand, shows stuff versus map-reduce on the same retrieval, and covers "
            "the follow-ups an interviewer will ask."
        ),
        "what": (
            "A Python framework for ingestion, indexing and querying over private data. A reader "
            "loads Documents (text plus metadata); a node parser splits them into Nodes (chunks "
            "that inherit metadata and can carry relationships to neighbours and parents); an "
            "Index stores the Nodes (vector, keyword, summary or tree); a QueryEngine combines a "
            "Retriever, optional node postprocessors, and a response synthesiser that turns the "
            "retrieved Nodes into an answer with source nodes attached."
        ),
        "why": (
            "The same load-chunk-index-retrieve-synthesise pipeline is rebuilt in every LLM "
            "project. A framework standardises the pieces, so swapping a vector store or adding a "
            "reranker is configuration rather than a rewrite. The cost is indirection: when the "
            "answer is wrong you must still know which stage failed. The pipeline is the durable "
            "knowledge; the API changes."
        ),
        "where": [
            "PDF and handbook assistants with page-level citations",
            "Internal knowledge bases over mixed document types",
            "Chat over a codebase or a set of tickets",
            "Evaluation harnesses that run the same query engine over many questions",
        ],
        "how": [
            "Load: a reader returns Documents with text and metadata (file, page, section).",
            "Parse: a node parser splits Documents into Nodes; metadata is inherited, and relationships (previous, next, parent) can be recorded.",
            "Index: store the Nodes plus their embeddings (or terms) in an index; the index is a retrieval abstraction, not necessarily a vector database.",
            "Retrieve: embed the query and fetch the top-k Nodes, optionally with metadata filters.",
            "Postprocess: rerank, deduplicate or expand Nodes (for example retrieve small and return the parent section).",
            "Synthesise: stuff all Nodes into one prompt, refine sequentially, or map-reduce over Nodes - each with a different call count and context budget.",
            "Answer: return the response together with source_nodes so every claim can be traced to a Node.",
            "Evaluate: recall@k for retrieval, faithfulness and relevance for the answer, separately.",
        ],
        "tradeoffs": [
            "Stuff vs map-reduce vs refine: one call with a hard context budget, many calls with full coverage, or sequential calls that can lose earlier detail - pick by document count and budget.",
            "Framework vs hand-rolled: speed of assembly and standard integrations versus a layer that hides the prompt and the exact context when debugging.",
            "Chunk size: small Nodes retrieve precisely and synthesise cheaply but lose surrounding context; large Nodes keep context and blow the budget.",
            "Node relationships: parent-child or sentence-window retrieval improves answers but adds storage and a second lookup.",
            "Metadata filters: they remove noise and can silently remove the answer if the metadata is wrong.",
            "Index type: vector indexes handle paraphrase, keyword indexes handle exact ids; hybrid costs more and is usually worth it.",
        ],
        "architecture": [
            "readers -> Documents (text + metadata)",
            "node parsers -> Nodes (chunks + inherited metadata + relationships)",
            "index -> Nodes + embeddings or terms",
            "retriever -> top-k Nodes for the query",
            "node postprocessors -> rerank, filter, expand",
            "response synthesiser -> answer + source_nodes",
        ],
        "worked_example": (
            "The query 'leave laptops replaced' retrieves laptop.md#0 first (it matches 'laptops' "
            "and 'replaced'), then leave.md#0 and leave.md#1 (they match 'leave'). Stuffing with a "
            "6-word budget keeps only laptop.md#0: the context limit silently drops both leave "
            "Nodes, so the 12-day fact is gone even though it was retrieved. Map-reduce processes "
            "each Node separately and keeps all three, at four synthesis calls instead of one. The "
            "citations show why Nodes matter: each id maps back to its page, 1 for the laptop and 3 "
            "for leave."
        ),
        "skeleton": """DOCS = [
    {"id": "leave.md", "page": 3, "text": "Casual leave is 12 days. Sick leave is 10 days."},
    {"id": "laptop.md", "page": 1, "text": "Laptops are replaced every three years."},
]

def parse(docs, size=6):
    # TODO: split each document into nodes, inherit the metadata, build an id
    ...

def retrieve(nodes, query, k=3):
    # TODO: score by term overlap, break ties by id
    ...

def stuff(nodes, budget):
    # TODO: keep nodes until the word budget is full
    ...

def map_reduce(nodes, budget):
    # TODO: summarise each node separately, then combine
    ...

# TODO: print hits, what each synthesis keeps, the call counts and the citations
""",
        "implementation": """DOCS = [
    {"id": "leave.md", "page": 3, "text": "Casual leave is 12 days. Sick leave is 10 days."},
    {"id": "laptop.md", "page": 1, "text": "Laptops are replaced every three years."},
    {"id": "expenses.md", "page": 7, "text": "Meals are capped at 1200 INR per day."},
]


def parse(docs, size=6):
    nodes = []
    for doc in docs:
        words = doc["text"].split()
        for start in range(0, len(words), size):
            nodes.append({
                "id": f"{doc['id']}#{start // size}",
                "text": " ".join(words[start:start + size]),
                "page": doc["page"],
            })
    return nodes


def retrieve(nodes, query, k=3):
    terms = set(query.lower().split())
    scored = [(len(terms & set(node["text"].lower().split())), node) for node in nodes]
    ranked = sorted(scored, key=lambda pair: (-pair[0], pair[1]["id"]))
    return [node for score, node in ranked[:k] if score]


def stuff(nodes, budget):
    kept, used = [], 0
    for node in nodes:
        cost = len(node["text"].split())
        if used + cost > budget:
            continue
        kept.append(node)
        used += cost
    return kept


def map_reduce(nodes, budget):
    kept = []
    for node in nodes:
        kept.extend(stuff([node], budget))
    return kept


def has(context, fact):
    return any(fact in node["text"] for node in context)


nodes = parse(DOCS)
hits = retrieve(nodes, "leave laptops replaced")
print("hits:", [node["id"] for node in hits])

for name, synthesise in (("stuff", stuff), ("map_reduce", map_reduce)):
    context = synthesise(hits, budget=6)
    print(f"{name}: ids={[node['id'] for node in context]}",
          f"leave_fact={has(context, '12 days')}",
          f"laptop_fact={has(context, 'three years')}")

print("synthesis calls: stuff=1 map_reduce=", len(hits) + 1)
print("citations:", [(node["id"], node["page"]) for node in hits])""",
        "line_notes": [
            "parse is the node parser: it chunks and, crucially, carries page metadata into every node.",
            "The node id combines document and position - without it you cannot cite or debug a retrieved chunk.",
            "retrieve ranks by overlap and breaks ties by id so the output is reproducible.",
            "stuff is a greedy budget: it skips what does not fit, which is why a later node can vanish silently.",
            "map_reduce calls the synthesis per node, so the budget applies per call and nothing is dropped - at four times the calls here.",
            "citations come from the node metadata, not from the model: the pipeline knows the page because the parser kept it.",
        ],
        "expected_output": """hits: ['laptop.md#0', 'leave.md#0', 'leave.md#1']
stuff: ids=['laptop.md#0'] leave_fact=False laptop_fact=True
map_reduce: ids=['laptop.md#0', 'leave.md#0', 'leave.md#1'] leave_fact=True laptop_fact=True
synthesis calls: stuff=1 map_reduce= 4
citations: [('laptop.md#0', 1), ('leave.md#0', 3), ('leave.md#1', 3)]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A query engine answers 'I don't know' for a question whose document is definitely "
            "loaded. Diagnose from the bottom of the pipeline up, never from the LLM: print "
            "source_nodes first. If it is empty, retrieval failed - check that the embedding model "
            "is the same one used at index time, that the index was persisted and reloaded, that a "
            "metadata filter is not excluding the document, and that the node text is not empty. "
            "If the right nodes are there, the failure is synthesis: the context budget truncated "
            "them (stuff), the prompt tells the model to refuse too eagerly, or the node order puts "
            "the answer past the cut. Fix the stage that failed, then re-run the question that "
            "worked to prove you did not break retrieval."
        ),
        "followups": [
            {
                "q": "Why Nodes instead of working with whole Documents?",
                "a": "Because retrieval precision and context cost are decided at chunk granularity. Nodes carry metadata and relationships, can be embedded individually, and map back to a page for citations. Whole documents are too coarse to rank and too expensive to stuff. The Document is the unit you load; the Node is the unit you retrieve.",
            },
            {
                "q": "How do you choose between stuff, map-reduce and refine?",
                "a": "Stuff when the retrieved context fits the budget and you want one coherent call - the usual case with reranking and a few nodes. Map-reduce when there are many nodes or long documents and you cannot drop any. Refine when the answer benefits from sequential updates but you accept that later calls can overwrite earlier detail. All three are just prompts plus a loop; the budget and call count decide.",
            },
            {
                "q": "How do you evaluate a LlamaIndex pipeline?",
                "a": "Separate retrieval from synthesis. Build questions with known relevant node ids and measure recall@k or MRR. Then hold retrieval fixed and score faithfulness (does the answer follow from the nodes), relevance and citation validity. A wrong answer with low recall is a retrieval problem; high recall and a wrong answer is a prompt or model problem. Framework-level evaluation is the same discipline as any RAG.",
            },
            {
                "q": "When would you not use a framework?",
                "a": "When the pipeline is small and stable - one loader, one chunker, one model - because a direct implementation is easier to read, debug and pin. Frameworks pay off when you need many connectors, provider swaps, indexing abstractions or tracing. The mistake is using one without being able to describe the pipeline it hides.",
            },
            {
                "q": "What do node relationships buy you?",
                "a": "Context repair: retrieve a small precise Node, then expand to its neighbours (sentence window) or its parent section (parent-child). You keep retrieval precision while giving the synthesiser enough surrounding text. The cost is extra storage and a second lookup, plus the risk of blowing the context budget if you expand too much.",
            },
        ],
        "spoken_answer": (
            "LlamaIndex is a document-centric framework for RAG. A reader produces Documents with "
            "metadata, a node parser splits them into Nodes that inherit that metadata, an index "
            "stores the Nodes, and a query engine retrieves the top-k and synthesises an answer "
            "from them. The synthesis strategy matters: stuff is one call but drops context past "
            "the budget, map-reduce covers everything at more calls, refine is sequential and can "
            "lose earlier detail. The response carries source_nodes, which is what makes citations "
            "checkable. I evaluate retrieval with recall@k separately from answer faithfulness, "
            "because a fluent wrong answer usually starts with the wrong Node. The concepts "
            "outlive the library - in this repo the same pipeline is implemented by hand."
        ),
        "project_drill": [
            {
                "q": "requirements.txt does not list llama-index. Where does this repo implement the same document-to-node pipeline by hand?",
                "a": "In app/coach/content/coding.py: the rag-markdown-chunks exercise splits a markdown document on '## ' headings into {'heading', 'body'} chunks. That is exactly a node parser with free metadata - the heading is the node's section - and it is the reason heading-aware chunking usually beats fixed windows on structured docs. See app/coach/content/coding.py.",
            },
            {
                "q": "app/coach/content/deep_part_be.py builds genai-rag-dummy-lab end to end. Which LlamaIndex stages does it reproduce without the framework?",
                "a": "All of them: chunk with section metadata, index with TF-IDF, retrieve by cosine, assemble a numbered prompt with a refusal rule, answer with citations, and evaluate recall@k, citation validity and faithfulness separately. It is a hand-written query engine, which is the best way to understand what the framework is doing. See app/coach/content/deep_part_be.py.",
            },
            {
                "q": "app/coach/content/mentor_code_apps.py stores a LlamaIndex sample as Node, retriever and query_engine functions. What is the framework equivalent of each?",
                "a": "Node is the node object with text and metadata; retriever is the retriever that ranks nodes; query_engine is the query engine that retrieves and synthesises. The sample keeps only the skeleton, which is the point: the framework is those three ideas plus integrations. See app/coach/content/mentor_code_apps.py.",
            },
            {
                "q": "app/coach/content/coding.py also has rag-citation-check. Why is that check necessary if the model was told to cite?",
                "a": "Because a model can cite a number that was never retrieved - the answer looks grounded but points at nothing. The exercise compares cited ids with the retrieved context ids and returns the invalid ones. Citation validity is necessary but not sufficient: the cited passage must also support the claim, which needs a faithfulness check. See app/coach/content/coding.py.",
            },
            {
                "q": "app/coach/content/extended.py lists 'LlamaIndex only works with OpenAI' as a wrong belief. Why does that myth survive, and what is the truth?",
                "a": "Because examples default to a hosted model and the abstraction is invisible. The framework is provider-agnostic: you configure the LLM and embedding model, including local ones. The related confusion is that an index is a vector store - it is a retrieval abstraction that may use one. See app/coach/content/extended.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then raise the stuff budget to 12 and explain why both leave "
            "facts survive while the call count stays at one. Finally, add a node relationship: "
            "when a hit is retrieved, also return the next node of the same document, and say which "
            "failure that fixes and what it costs."
        ),
        "common_errors": [
            "Assuming LlamaIndex only works with one model provider.",
            "Confusing an index with a vector store.",
            "Blaming the LLM when source_nodes were wrong or empty.",
            "Ignoring the context budget of the synthesis step.",
            "Losing metadata nodes without dropping the metadata that citations depend on.",
        ],
        "modifications": [
            "Add a metadata filter (only leave.md) to retrieval and show when filtering beats ranking.",
            "Implement refine synthesis: update the answer node by node and compare with map-reduce.",
            "Add parent-child retrieval: retrieve the chunk, return the whole document section.",
            "Add a reranker that reorders the top three by exact phrase overlap.",
        ],
        "challenge": (
            "Design an indexing and synthesis policy for a 200-page handbook: chunking strategy, "
            "metadata, index type, top-k, reranking and synthesis mode. Justify each choice by the "
            "failure it prevents, and name the two metrics you would track."
        ),
        "interview": [
            {"q": "Walk me through a LlamaIndex RAG pipeline.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you not use a RAG framework?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you debug a query engine that returns no context?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
})

DEEP_BLUEPRINTS.update({
    "genai-ollama-runtime": {
        "depth": "full",
        "intro": (
            "In one sentence: Ollama is a local model server - a store of quantised weights, a "
            "process that keeps a model loaded, and an HTTP API - and the interview is about the "
            "operational details: which model is installed, how many tokens of context fit, how "
            "streaming is assembled and what you do when the device says no. This lesson simulates "
            "the API with the standard library and exercises each failure."
        ),
        "what": (
            "Ollama runs open models on your machine and exposes them over HTTP on OLLAMA_HOST "
            "(default port 11434): /api/tags lists local models, /api/generate takes a prompt, "
            "/api/chat takes messages, /api/embeddings produces vectors, and /api/pull downloads. "
            "Models are quantised weight files identified by name and tag (qwen2.5:3b), loaded on "
            "demand and kept in memory for a while."
        ),
        "why": (
            "It keeps data on the machine, costs nothing per token and works offline - the same "
            "reasons as edge AI. But you inherit the operations: downloading multi-gigabyte models, "
            "watching RAM, choosing context size, setting timeouts and handling a server that may "
            "not be running. Quality and speed depend on model size, quantisation, RAM and GPU, so "
            "a local demo is not automatically a deployment."
        ),
        "where": [
            "Private document processing where text must not leave the machine",
            "Offline experiments and prototypes",
            "Local development against a familiar API shape",
            "Embeddings for a local index",
            "The optional judge and enrichment in this repo",
        ],
        "how": [
            "Pull and list models: ollama pull qwen2.5:3b, then GET /api/tags to see what is installed.",
            "Check availability before the call: the model must be installed and free RAM must clear the guard.",
            "POST /api/generate with model, prompt, stream and options: temperature, num_ctx, num_predict, top_p, seed.",
            "Use format='json' when the caller will parse the output, and still validate the text afterwards.",
            "If streaming, read newline-delimited JSON and concatenate the response field until done is true.",
            "Set a timeout for the call; a local model can be slow on a long prompt.",
            "Handle 404 (model missing), connection errors (server down) and timeouts with a fallback.",
            "Remember that sampling concepts are the same as hosted APIs - the runtime changes, not the statistics.",
        ],
        "tradeoffs": [
            "Privacy and zero per-call cost vs capability: a local 3B model is not a frontier model, and pretending otherwise wastes weeks.",
            "RAM vs context: a larger num_ctx allocates more KV cache and can push the machine into swapping.",
            "Latency vs quality: a bigger local model is better and slower; streaming hides latency but not throughput.",
            "Streaming vs simplicity: partial output feels fast, but you must assemble it and handle a broken stream.",
            "keep_alive vs memory: keeping the model loaded speeds the next call and starves other applications.",
            "Local operations vs API convenience: you own the install, the version, the disk and the uptime.",
        ],
        "architecture": [
            "CLI -> model store (quantised weight blobs) -> server process",
            "server -> model loader (keep_alive, GPU layers, context size) -> inference runner",
            "HTTP API -> /api/tags, /api/generate, /api/chat, /api/embeddings, /api/pull, /api/ps",
            "client -> availability check -> request with options -> stream collector -> parse and validate",
            "fallback -> deterministic path or another provider when the local server cannot serve",
        ],
        "worked_example": (
            "In the run below qwen2.5:3b is installed and llama3.2:3b is not, so the generate call for "
            "llama returns a 404 error instead of a timeout. The streamed response arrives as four "
            "NDJSON lines; concatenating their response fields gives the complete JSON object, and "
            "the last line reports the chunk count. With num_ctx=8 the prompt is truncated to its "
            "last eight words, so the leading INSTRUCTION disappears and saw_instruction is false; "
            "with 2048 it is true. Finally, 800 MB of free RAM against a 1200 MB guard means the "
            "call is skipped, not attempted."
        ),
        "skeleton": """import json

MODELS = ["qwen2.5:3b", "nomic-embed-text:latest"]

def api(method, path, body=None):
    # TODO: simulate /api/tags and /api/generate
    # - unknown model -> 404 with an error message
    # - num_ctx truncates the prompt to what fits
    # - stream=True returns newline-delimited JSON, stream=False one object
    ...

def installed(model):
    # TODO: GET /api/tags and compare the model names
    ...

def collect(raw):
    # TODO: concatenate the response field of every NDJSON line
    ...

# TODO: print a missing model, a streamed reply, the truncation at two context sizes, and a RAM guard
""",
        "implementation": """import json

MODELS = ["qwen2.5:3b", "nomic-embed-text:latest"]


def api(method, path, body=None):
    if path == "/api/tags":
        return 200, {"models": [{"name": name} for name in MODELS]}
    if path == "/api/generate" and method == "POST":
        installed = [name.split(":")[0] for name in MODELS]
        if body["model"].split(":")[0] not in installed:
            return 404, {"error": f"model '{body['model']}' not found"}
        num_ctx = body.get("options", {}).get("num_ctx", 2048)
        kept = body["prompt"].split()[-num_ctx:]        # only what fits is read
        text = json.dumps({"answer": "12 days", "saw_instruction": "INSTRUCTION" in " ".join(kept)})
        if body.get("stream", True):
            pieces = [text[i:i + 14] for i in range(0, len(text), 14)]
            lines = [json.dumps({"model": body["model"], "response": piece, "done": False}) for piece in pieces]
            lines.append(json.dumps({"model": body["model"], "response": "", "done": True, "eval_count": len(pieces)}))
            return 200, "\\n".join(lines)
        return 200, {"model": body["model"], "response": text, "done": True}
    return 404, {"error": "not found"}


def installed(model):
    _, body = api("GET", "/api/tags")
    return any(name.split(":")[0] == model.split(":")[0] for name in [m["name"] for m in body["models"]])


def collect(raw):
    return "".join(json.loads(line)["response"] for line in raw.splitlines())


print("installed:", installed("qwen2.5:3b"), installed("llama3.2:3b"))
print(api("POST", "/api/generate", {"model": "llama3.2:3b", "prompt": "hi"})[1]["error"])

prompt = "INSTRUCTION: answer briefly. How much leave?"
raw = api("POST", "/api/generate", {"model": "qwen2.5:3b", "prompt": prompt, "stream": True})[1]
print("streamed:", collect(raw))
print("chunks:", json.loads(raw.splitlines()[-1])["eval_count"])

long_prompt = "INSTRUCTION: reply in JSON. " + "filler " * 20 + "How much leave?"
for ctx in (8, 2048):
    body = {"model": "qwen2.5:3b", "prompt": long_prompt, "stream": False, "options": {"num_ctx": ctx}}
    print(f"num_ctx={ctx}:", api("POST", "/api/generate", body)[1]["response"])

free_ram_mb, min_free_ram_mb = 800, 1200
print("ram guard:", "skip the call" if free_ram_mb < min_free_ram_mb else "call the model")""",
        "line_notes": [
            "The model check compares base names before the tag - the same partial check this repo makes, and the same limitation.",
            "A 404 for a missing model is a fast, clear failure; letting it become a timeout hides the cause.",
            "Streaming is NDJSON: one JSON object per line, and only the response fields concatenate into text.",
            "The final stream line carries done=true and the counters - it is metadata, not answer text.",
            "num_ctx truncates the prompt: tokens that do not fit are dropped, so an instruction at the start can disappear.",
            "The RAM guard is checked before the call; a device that cannot hold the model should fail fast and fall back.",
        ],
        "expected_output": """installed: True False
model 'llama3.2:3b' not found
streamed: {"answer": "12 days", "saw_instruction": true}
chunks: 4
num_ctx=8: {"answer": "12 days", "saw_instruction": false}
num_ctx=2048: {"answer": "12 days", "saw_instruction": true}
ram guard: skip the call""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A local assistant ignores its system instruction on long chats. The model is fine; the "
            "context is the suspect. First log the exact prompt and the num_ctx the server was "
            "started with, and count the tokens - if the prompt exceeds the context, the earliest "
            "tokens are the ones dropped, and system instructions usually live there. Second, check "
            "whether the stream collector is dropping lines (a broken JSON line should raise, not be "
            "skipped silently). Third, check the model tag actually running versus the one you "
            "pulled. Fix by raising num_ctx within the RAM budget, shortening retrieved context, or "
            "repeating the critical instruction at the end. Then re-run a short prompt and a long "
            "one to prove both paths."
        ),
        "followups": [
            {
                "q": "Why does num_ctx matter if the model supports a long context?",
                "a": "Because context is allocated memory, not a free property: the KV cache grows with num_ctx, and on a small machine a large context can swap or fail. Too small truncates the prompt and silently loses instructions; too large starves the rest of the system. Choose it from the workload's real prompt length plus the expected output, inside the RAM budget.",
            },
            {
                "q": "Why stream the response?",
                "a": "Perceived latency: the first token arrives in a fraction of the time the full answer takes, and users read while the model generates. It also lets you cancel early. The cost is assembly complexity - NDJSON lines, partial text, a final done marker - and the need to handle a stream that breaks midway.",
            },
            {
                "q": "How do you make local output deterministic?",
                "a": "Set temperature to 0, fix the seed if the runtime supports it, pin the model tag and version, and keep the prompt identical. Even then, floating-point non-determinism, batching and different hardware can change a token here or there. For tests, assert on structure (valid JSON, expected keys) rather than exact prose.",
            },
            {
                "q": "Why check /api/tags before generating?",
                "a": "It turns 'the call hangs and then fails' into 'the model is not installed', which is actionable, and it lets the caller fall back before spending the timeout. The check is cheap but partial: base-name matching cannot tell qwen2.5:3b from qwen2.5:7b, so the RAM guard and the error path still matter.",
            },
            {
                "q": "When is a local model the wrong choice?",
                "a": "When the task's quality floor is above what the local model can do, when latency matters and the device is slow, or when the operational burden (disk, updates, memory) exceeds the API cost. Local wins on privacy, offline and marginal cost; it does not win on capability. Route by task, as the judge in this repo does.",
            },
        ],
        "spoken_answer": (
            "Ollama is a local runtime: a store of quantised models, a server that keeps one loaded, "
            "and an HTTP API. I use /api/tags to check what is installed, /api/generate or /api/chat "
            "with options for temperature, num_ctx and num_predict, and I read the NDJSON stream by "
            "concatenating response fields until done. Before the call I check the model and free "
            "RAM, and I always set a timeout, because a local model can be slower than the network "
            "path. The failure modes are worth memorising: a missing model, a context that truncates "
            "the system prompt, a stream that is only partially read, and a device that cannot hold "
            "the weights. When the local model is not good enough, I fall back to a hosted provider "
            "rather than pretending."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py status() calls GET /api/tags, compares model base names and checks free RAM. Why is that sequence right?",
                "a": "Cheap checks first: the tags call tells you whether the model exists at all, the RAM check tells you whether loading it is safe, and only then is a generate call worth making. It converts a slow, opaque failure into a fast, explained fallback. See app/domain/llm.py.",
            },
            {
                "q": "app/domain/llm.py generate_json sends stream=False, format='json' and options with temperature 0, num_ctx 4096, num_predict and top_p. Why those specific settings for a job-description parser?",
                "a": "The task is extraction, so determinism and bounded output matter: temperature 0, a JSON format hint, a context large enough for a description snippet, and num_predict to cap the cost. The code still runs extract_json on the response, because format=json is a hint, not a validation. See app/domain/llm.py.",
            },
            {
                "q": "app/config.py exposes ollama_host, ollama_model, ollama_timeout and ollama_min_free_ram_mb as settings. Why make the runtime configurable rather than hard-coded?",
                "a": "Because the same code runs on a laptop, a test box with no model and a different device with different RAM. Environment settings let you point at another host, choose a smaller model, shorten the timeout or raise the guard without touching code - and tests can set them before import. See app/config.py.",
            },
            {
                "q": "app/coach/judge.py can use Ollama or an OpenAI-compatible endpoint, with provider 'auto', 'ollama', 'openai_compatible' or 'none'. What does that tell you about the runtime's role?",
                "a": "It is one interchangeable backend, not the architecture. The judge logic is provider-agnostic; the runtime only supplies a model call. 'auto' prefers the local one and falls back, 'none' disables judging entirely so the UI can show a self-check. That is the right dependency direction. See app/coach/judge.py.",
            },
            {
                "q": "tests/conftest.py sets OLLAMA_HOST to an unreachable port with a short timeout. What failure does that make deterministic?",
                "a": "The no-model path: connection refused is immediate, so tests never depend on a local server being up or a model being loaded, and the fallback code is exercised every run. Without it, a developer with Ollama running and a CI box without it would see different behaviour. See tests/conftest.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then make the streaming prompt two sentences longer and explain "
            "why the chunk count changes but the concatenated text does not. Finally, set the RAM "
            "guard below 800 MB and say what the program does differently - and what it still cannot "
            "know about the real device."
        ),
        "common_errors": [
            "Assuming a local model is as capable as a hosted frontier model.",
            "Forgetting that num_ctx is a memory limit as well as a truncation limit.",
            "Reading only the first line of a streamed response.",
            "Treating format='json' as validation instead of a hint.",
            "Calling without a timeout or an availability check.",
        ],
        "modifications": [
            "Add /api/chat with a messages list and reuse the same truncation logic.",
            "Add a retry on connection failure with waits 0.5, 1.0 and 2.0 seconds, and print them without sleeping.",
            "Make the stream collector raise on a malformed line instead of skipping it.",
            "Add keep_alive to the request and discuss when it helps and when it hurts.",
        ],
        "challenge": (
            "Design a local-first assistant that degrades gracefully: Ollama when the model is "
            "installed and RAM allows, a smaller model otherwise, and a hosted fallback for the "
            "hard slice. Name every check, timeout and fallback, and the metric that tells you the "
            "fallback rate is acceptable."
        ),
        "interview": [
            {"q": "How do you run an LLM locally and what are the limits?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What does streaming change in the client?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can a local model ignore your system prompt?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
})

DEEP_BLUEPRINTS.update({
    "genai-openai-compatible-apis": {
        "depth": "full",
        "intro": (
            "In one sentence: 'OpenAI-compatible' means the HTTP shape matches, not that the server behaves identically - so the job is one client, one adapter that normalises the differences, and a contract test per provider. This lesson simulates two compatible servers with different quirks, shows where the abstraction leaks, and covers the follow-ups an interviewer will ask."
        ),
        "what": (
            "An HTTP interface matching OpenAI's chat-completions shape - POST "
            "{base_url}/chat/completions with model, messages, temperature, tools, "
            "response_format and stream - implemented by other providers, local servers and "
            "gateways. The OpenAI client is pointed at another base_url with a provider-specific "
            "model name, and the response is read from choices[0].message (or "
            "choices[0].delta while streaming)."
        ),
        "why": (
            "One client library and one code path can talk to hosted, local and gateway models, "
            "which makes switching providers cheap and local development realistic. The catch is "
            "that compatibility is partial: tool-calling formats, JSON mode, streaming chunk shape, "
            "error bodies, usage fields and auth all vary. Treating 'compatible' as 'identical' is "
            "the bug this topic exists to prevent."
        ),
        "where": [
            "Local servers exposing an OpenAI-style endpoint (Ollama's /v1, for example)",
            "Gateways that proxy several providers behind one URL",
            "Switching providers without rewriting the application",
            "Evaluation harnesses that must run the same prompts against many models",
        ],
        "how": [
            "Construct the client with base_url, api_key (often a dummy for local servers), timeout and max_retries.",
            "Send chat.completions.create with model, messages and only the options you need.",
            "Read choices[0].message.content; tool calls live in message.tool_calls with function.arguments (a JSON string in the OpenAI spec).",
            "For streaming, iterate chunks and read choices[0].delta.content, handling finish_reason and the final sentinel.",
            "Probe the features you rely on at startup: JSON mode, tools, streaming shape - and record what the provider supports.",
            "Normalise at the boundary into your own schema: text, tool arguments as a dict, usage fields with defaults.",
            "Retry 429 and 5xx with exponential backoff and jitter (only for idempotent requests), and surface 4xx errors with the provider's message.",
            "Test against every provider you claim to support; a base_url is not a compatibility guarantee.",
        ],
        "tradeoffs": [
            "Portability vs provider-specific features: the common shape exposes the intersection, and the edge features are what make a provider worth choosing.",
            "One client vs the native SDK: less code and one interface versus better typing, error classes and feature support.",
            "Normalisation vs transparency: an adapter hides differences from call sites, but it can also hide a capability gap until production.",
            "Retries vs duplicate side effects: retrying a generation is safe, retrying a tool that writes is not without an idempotency key.",
            "Streaming vs simplicity: better perceived latency, more client state and more failure modes.",
            "Dummy key vs real auth: local servers accept anything, gateways do not - do not let the local habit leak into production config.",
        ],
        "architecture": [
            "application adapter -> OpenAI client (base_url, key, timeout, retries)",
            "provider gateway -> model, with provider-specific ids and features",
            "capability probe -> feature flags per provider",
            "response normaliser -> internal schema (text, tool calls, usage)",
            "retry policy -> backoff, jitter, idempotency",
            "observability -> provider, latency, token usage, error class",
        ],
        "worked_example": (
            "In the run below alpha supports response_format and beta rejects it with 400, so the "
            "adapter retries without it and the caller never sees the difference. Tool arguments "
            "come back as a JSON string from alpha and as a dict from beta, and tool_args normalises "
            "both to {'days': 12}. Streaming chunks carry delta on alpha and message on beta, yet "
            "stream_text yields the same '12 days' for both. A 429 retry schedule of 0.5, 1.0 and "
            "2.0 seconds adds up to 3.5 seconds - the budget you must respect instead of hammering."
        ),
        "skeleton": """import json

PROVIDERS = {
    "http://alpha.local/v1": {"json_mode": True, "tool_args": "str", "stream_key": "delta"},
    "http://beta.local/v1": {"json_mode": False, "tool_args": "dict", "stream_key": "message"},
}

def chat(base_url, payload):
    # TODO: return (status, body) in the chat-completions shape
    # - reject response_format when the provider does not support it (400)
    # - tool arguments: JSON string or dict depending on the provider
    ...

def tool_args(body):
    # TODO: normalise string-or-dict arguments to a dict
    ...

def stream_text(base_url, pieces):
    # TODO: read delta or message depending on the provider
    ...

# TODO: for both providers print the json-mode status (with a retry), the tool args,
# the streamed text, and the retry waits on 429
""",
        "implementation": """import json

PROVIDERS = {
    "http://alpha.local/v1": {"json_mode": True, "tool_args": "str", "stream_key": "delta"},
    "http://beta.local/v1": {"json_mode": False, "tool_args": "dict", "stream_key": "message"},
}


def chat(base_url, payload):
    provider = PROVIDERS[base_url]
    if payload.get("response_format") and not provider["json_mode"]:
        return 400, {"error": {"message": "response_format is not supported"}}
    message = {"role": "assistant", "content": "12 days"}
    if payload.get("tools"):
        arguments = {"days": 12} if provider["tool_args"] == "dict" else json.dumps({"days": 12})
        message["tool_calls"] = [{"function": {"name": "get_leave", "arguments": arguments}}]
    return 200, {"choices": [{"message": message}]}


def tool_args(body):
    arguments = body["choices"][0]["message"]["tool_calls"][0]["function"]["arguments"]
    return arguments if isinstance(arguments, dict) else json.loads(arguments)


def stream_text(base_url, pieces):
    key = PROVIDERS[base_url]["stream_key"]
    return "".join(piece["choices"][0][key].get("content") or "" for piece in pieces)


for base_url in PROVIDERS:
    print(base_url)
    request = {"model": "m", "messages": [], "response_format": {"type": "json_object"}}
    status, body = chat(base_url, request)
    retried = False
    if status == 400:
        request = {key: value for key, value in request.items() if key != "response_format"}
        status, body = chat(base_url, request)
        retried = True
    note = " (after dropping response_format)" if retried else ""
    print(f"  json_mode: {status}{note}")
    status, body = chat(base_url, {"model": "m", "messages": [], "tools": [{"name": "get_leave"}]})
    print("  tool args:", tool_args(body))

chunks_alpha = [
    {"choices": [{"delta": {"content": "12 "}}]},
    {"choices": [{"delta": {"content": "days"}}]},
]
chunks_beta = [
    {"choices": [{"message": {"content": "12 "}}]},
    {"choices": [{"message": {"content": "days"}}]},
]
print("alpha stream:", stream_text("http://alpha.local/v1", chunks_alpha))
print("beta stream: ", stream_text("http://beta.local/v1", chunks_beta))

waits = [0.5, 1.0, 2.0]
print("retry waits on 429:", waits, "total", sum(waits), "s")""",
        "line_notes": [
            "base_url selects the provider; the payload shape stays the same - that is the whole promise of compatibility.",
            "The 400 is a real compatibility failure: response_format exists in the client but not in this server.",
            "The retry drops only the unsupported field instead of failing the user request.",
            "Tool arguments are a JSON string in the OpenAI spec, but some servers return a dict - normalise once at the boundary.",
            "stream_text reads delta or message depending on the provider, so the caller sees one string.",
            "The retry waits are computed, not slept: the lesson shows the budget without making you wait for it.",
        ],
        "expected_output": """http://alpha.local/v1
  json_mode: 200
  tool args: {'days': 12}
http://beta.local/v1
  json_mode: 200 (after dropping response_format)
  tool args: {'days': 12}
alpha stream: 12 days
beta stream:  12 days
retry waits on 429: [0.5, 1.0, 2.0] total 3.5 s""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "It works against OpenAI and breaks against a compatible gateway. Capture the raw "
            "request and response before changing code: status, headers and body. Then compare "
            "shapes. A 400 usually means an unsupported field (response_format, a tool schema, "
            "logprobs). A KeyError in the parser usually means tool arguments were a dict instead "
            "of a string, or the stream used message instead of delta. A missing usage block means "
            "your cost logging silently records zero. An unparsed error means the gateway does not "
            "use OpenAI's error envelope. Fix each difference inside the adapter, add a contract "
            "test that runs against the gateway, and never conclude 'the gateway is broken' until "
            "you have diffed a real request and response."
        ),
        "followups": [
            {
                "q": "What actually breaks when you switch to an OpenAI-compatible provider?",
                "a": "The edges, not the core: tool-calling schema details, JSON mode, streaming chunk shape, error envelopes, usage fields, auth (real key versus dummy), timeouts and rate limits. The basic messages-in, text-out call usually works. Probe the features you rely on and normalise them in one adapter.",
            },
            {
                "q": "Is the model name portable across providers?",
                "a": "No. Model ids are provider-specific strings - the same weights may be called qwen2.5:3b locally and something else on a gateway. Keep the model name in configuration next to the base_url, and never assume a name from one provider works on another.",
            },
            {
                "q": "How do you handle rate limits and retries?",
                "a": "Retry 429 and 5xx with exponential backoff plus jitter, honour Retry-After when present, cap the attempts, and only retry requests that are safe to repeat. Log the provider, attempt and wait. A generation is idempotent enough; a tool call that writes is not without an idempotency key.",
            },
            {
                "q": "Why keep an adapter instead of calling the SDK directly everywhere?",
                "a": "Because the differences between providers then live in one tested place: base_url, auth, response normalisation, retries and feature probes. Call sites stay provider-agnostic, and adding a provider is a small change with a contract test instead of edits scattered through the codebase.",
            },
            {
                "q": "When would you use the native SDK instead?",
                "a": "When you need provider-only features - a specific caching mode, logprobs, a file API, native tool types - or its typed errors and streaming helpers. The compatibility layer buys portability; the native SDK buys depth. Many teams use the compatible client for the common path and the native SDK for the one feature that needs it.",
            },
        ],
        "spoken_answer": (
            "OpenAI-compatible means the HTTP contract matches: chat completions with messages and "
            "model, and a response under choices[0].message, or delta when streaming. I point the "
            "client at another base_url with the provider's model name and keep everything else the "
            "same. The discipline is that compatibility is partial: JSON mode, tool-call argument "
            "types, streaming chunk shapes, usage and error bodies all differ. So I probe the "
            "features I use, normalise responses in one adapter, retry 429 and 5xx with backoff and "
            "jitter, and run a contract test against every provider I support. In this repo the "
            "judge is the adapter: it can talk to Ollama or an OpenAI-compatible endpoint, and the "
            "rest of the code does not care which."
        ),
        "project_drill": [
            {
                "q": "app/coach/judge.py OpenAICompatibleJudge posts to {base_url}/chat/completions with a Bearer key and reads choices[0].message.content. Which compatibility rules does it apply?",
                "a": "It treats base_url and key as configuration, uses the standard chat-completions path and auth header, and reads only the field it needs from the response. It also catches HTTPError, KeyError, IndexError and ValueError - the exact classes of failure a partially compatible provider produces - and returns None instead of crashing the coach. See app/coach/judge.py.",
            },
            {
                "q": "get_judge in the same file prefers Ollama and falls back to the compatible endpoint. Why is that ordering sensible?",
                "a": "Local first is cheaper and private; the compatible endpoint is the escalation when the local model is unavailable. provider='auto' encodes that policy, and provider='none' turns judging off entirely so the UI can degrade to a self-check. It is a routing decision with an explicit fallback, not a hard dependency. See app/coach/judge.py.",
            },
            {
                "q": "app/domain/llm.py talks to Ollama's native /api/generate instead of its OpenAI-compatible /v1 endpoint. What does each shape give you?",
                "a": "The native shape exposes Ollama-specific options - format, num_ctx, num_predict, keep_alive - directly, while the /v1 shape buys portability to other providers. This repo chooses the native shape for control and pays with a provider-specific client. The lesson's adapter is the other choice: one shape, normalised edges. See app/domain/llm.py.",
            },
            {
                "q": "app/coach/content/mentor_code_apps.py stores the compatible example as chat_payload plus response['choices'][0]['message']['content']. What does that capture?",
                "a": "The two halves of the contract: the request body the client sends and the exact path the reply is read from. It is deliberately boring - that is the point of a compatible API - and the lesson adds the parts the snippet omits: streaming, tool calls, feature differences and retries. See app/coach/content/mentor_code_apps.py.",
            },
            {
                "q": "app/config.py keeps ollama_host, model and timeout in settings. Why should base_url never be hard-coded in the judge?",
                "a": "Because it differs per machine, per deployment and per test: a laptop, a gateway, an unreachable test host. Configuration keeps environment differences out of code, lets tests override them before import, and makes the provider choice visible in one place. See app/config.py.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then make beta also lack tool support and extend chat to return a "
            "400 for tools, so the adapter has to fall back to a plain text request. Finally, change "
            "the retry waits to include jitter and explain why jitter matters when many clients hit "
            "the same limit."
        ),
        "common_errors": [
            "Assuming every compatible server supports every OpenAI feature.",
            "Porting model names between providers.",
            "Parsing tool arguments as a dict when the spec says JSON string (or the reverse).",
            "Retrying without backoff, or retrying non-idempotent calls.",
            "Letting a local dummy API key leak into production configuration.",
        ],
        "modifications": [
            "Add a capability probe that records json_mode and tools per provider at startup.",
            "Add a normaliser that returns a single schema {text, tool_calls, usage} for both providers.",
            "Simulate a 500 and add a retry with a maximum of three attempts.",
            "Add a second model per provider and show why the model id belongs next to base_url.",
        ],
        "challenge": (
            "Design a provider layer for an app that must run against OpenAI, a gateway and a local "
            "server: the adapter interface, the capability probe, the retry policy and the contract "
            "tests. Explain what stays provider-specific and why."
        ),
        "interview": [
            {"q": "What breaks when you switch to an OpenAI-compatible provider?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you design a provider abstraction?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you retry a rate-limited LLM call safely?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
})

