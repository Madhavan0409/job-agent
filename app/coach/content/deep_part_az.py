"""Deep blueprints for the remaining generative-AI and agent topics.

Six full topics: instruction tuning, LoRA/QLoRA, Graph RAG, reasoning models,
CrewAI-style crews and AutoGen-style conversations. Each blueprint is merged
into ``DEEP_BLUEPRINTS`` by ``deep_topics`` when this module is imported, so
this file imports nothing from the app at import time. The implementations are
stdlib-only and every stored expected output was captured from an actual run.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "genai-instruction-tuning": {
        "depth": "full",
        "intro": (
            "In one sentence: supervised fine-tuning teaches a model to follow "
            "instructions by training on demonstrations, and the loss is counted on "
            "the answer only. This lesson shows the label-masking mechanism, why the "
            "chat template must be identical at inference, and why a task evaluation "
            "beats a falling loss."
        ),
        "what": (
            "Instruction tuning (supervised fine-tuning, SFT) trains on "
            "(instruction, response) pairs. Each example is rendered with the "
            "tokenizer's chat template - system, user, assistant - and tokenised. The "
            "label vector holds the answer token ids, and every prompt position is set "
            "to -100 so the cross-entropy ignores it. The loss is the mean negative "
            "log-likelihood over the answer tokens: the model learns to produce the "
            "response given the instruction, not to reproduce the instruction."
        ),
        "why": (
            "A base model is a text completer: given 'capital of France' it may continue "
            "'is' instead of answering. Demonstrations show the desired behaviour - "
            "format, tone, refusal style, tool-call shape. Masking the prompt matters "
            "because otherwise most of the gradient goes to predicting the user's own "
            "words, which the model can do well without learning to answer. But SFT "
            "shapes behaviour, not knowledge: it does not reliably add facts, and a lower "
            "loss only means a better fit to the training distribution. That is why the "
            "real signal is a held-out task evaluation compared with the base model."
        ),
        "where": [
            "Adapting a base model to a product's answer format",
            "Teaching tool-call or JSON output conventions",
            "Tone, style and refusal behaviour for a domain assistant",
            "Formatting a local model for a specific extraction task",
            "Not for injecting changing facts - use retrieval for that",
        ],
        "how": [
            "Render the example with the chat template: system + user + assistant.",
            "Tokenise the full text once; the prompt is simply its prefix.",
            "Build labels: -100 for every prompt position, the answer ids after it.",
            "Shift labels by one for next-token prediction (the toy below aligns them position-wise to keep the arithmetic visible).",
            "Cross-entropy ignores -100 positions, so only answer tokens contribute.",
            "Average over the supervised tokens: each answer token gets weight 1/N_supervised.",
            "Without masking the weight is 1/N_total, so prompt tokens dilute the answer signal.",
            "At inference, render with the same template and stop at the same end token.",
            "Evaluate on unseen instructions with a task metric (exact match, rubric, judge), not with loss.",
            "Compare the tuned model with the base model on the same prompts before declaring success.",
        ],
        "tradeoffs": [
            "Data quality vs quantity: a few thousand clean demonstrations usually beat a large noisy set; duplicates and contradictions teach the wrong behaviour.",
            "Epochs vs overfitting: more epochs lower training loss and can memorise; checkpoint by validation task accuracy, not by the last step.",
            "Full SFT vs LoRA: full updates the whole model and can change more, at much higher memory cost; LoRA is cheaper and swappable but lower capacity.",
            "Loss vs task metric: loss is smooth and cheap, accuracy is what you actually want; they can disagree sharply.",
            "Masked vs full-sequence training: masking is right for SFT; full-sequence is right for continued pretraining, not for teaching answers.",
            "Template consistency vs flexibility: one render function prevents train/serve skew but makes changing formats a deliberate edit.",
            "Catastrophic forgetting: narrow SFT can degrade unrelated skills, so mix in general examples or keep the base available.",
        ],
        "architecture": [
            "data: instruction/response pairs -> chat template -> token ids + labels (-100 on the prompt)",
            "train: model forward -> logits -> masked cross-entropy -> gradient -> update",
            "evaluate: held-out prompts -> generate -> exact match / rubric / judge",
            "serve: same template -> generate -> stop token -> answer",
        ],
        "worked_example": (
            "For 'capital of France' -> 'Paris' the rendered sequence has 21 tokens and "
            "only 4 are supervised: Paris, <|, end, |>. If prompt tokens have log-prob -0.01 and answer "
            "tokens -2.0, the masked loss is 2.000 while the unmasked loss is 0.389 - the "
            "unmasked number looks five times better although the answer is unchanged. The "
            "per-token gradient weight is 1/4 = 0.250 masked versus 1/21 = 0.048 unmasked, a "
            "5.25x difference in how much each answer token matters. The held-out exact "
            "match is 0/3: the toy model learned the format and always says 'Paris', which "
            "is exactly the gap between loss and behaviour."
        ),
        "skeleton": """SYSTEM = "You are a terse assistant."


def render(user, answer=None):
    # TODO: one template for training and inference
    ...


def training_example(user, answer):
    # TODO: tokenise, then label the prompt -100 and the answer with its tokens
    ...


def masked_loss(logprobs, labels):
    # TODO: average only the positions whose label is not -100
    ...


# TODO: compare masked vs unmasked loss and the per-token weight
# TODO: show a template mismatch and a held-out exact-match score
""",
        "implementation": """SYSTEM = "You are a terse assistant."


def render(user, answer=None):
    # One chat template for training and inference.
    text = f"<|system|> {SYSTEM} <|user|> {user} <|assistant|>"
    if answer is not None:
        text += f" {answer} <|end|>"
    return text


def tokens(text):
    return text.replace("<|", "<| ").replace("|>", " |> ").split()


def training_example(user, answer):
    prompt = tokens(render(user))
    full = tokens(render(user, answer))
    labels = [-100] * len(prompt) + full[len(prompt):]
    return full, labels


def masked_loss(logprobs, labels):
    kept = [lp for lp, label in zip(logprobs, labels) if label != -100]
    return -sum(kept) / len(kept)


def unmasked_loss(logprobs, labels):
    return -sum(logprobs) / len(logprobs)


user, answer = "capital of France", "Paris"
full, labels = training_example(user, answer)
logprobs = [-0.01 if label == -100 else -2.0 for label in labels]
supervised = sum(label != -100 for label in labels)

print(f"tokens: {len(full)} | supervised: {supervised}")
print("labels tail:", labels[-6:])
print(f"masked loss: {masked_loss(logprobs, labels):.3f}")
print(f"unmasked loss: {unmasked_loss(logprobs, labels):.3f}")
print(f"weight per answer token: {1 / supervised:.3f} masked vs {1 / len(full):.3f} unmasked")

ad_hoc = f"User: {user}\\nAssistant:"
print("shared template trains the inference prefix:", render(user, answer).startswith(render(user)))
print("ad-hoc template trains the inference prefix:", render(user, answer).startswith(ad_hoc))

HELD_OUT = [
    ("What is 2 + 3?", "5"),
    ("Return cat in uppercase.", "CAT"),
    ("Capital of Japan?", "Tokyo"),
]


def model_answer(_prompt):
    # Learned the format, not the task: always the most frequent response.
    return "Paris"


hits = sum(model_answer(p) == expected for p, expected in HELD_OUT)
print(f"held-out exact match: {hits}/{len(HELD_OUT)}")""",
        "line_notes": [
            "One render function is used for training and inference: that removes the train/serve template mismatch.",
            "The prompt is tokenised as a prefix of the full text, so labels align by construction.",
            "-100 is the ignore index: PyTorch's cross-entropy skips it, so prompt tokens contribute no gradient.",
            "Averaging over supervised tokens, not all tokens, is what raises each answer token's weight.",
            "The toy aligns labels position-wise; a real trainer shifts labels by one for next-token prediction.",
            "The held-out exact match is the point: the model can fit the format perfectly and still answer nothing.",
        ],
        "expected_output": """tokens: 21 | supervised: 4
labels tail: [-100, -100, 'Paris', '<|', 'end', '|>']
masked loss: 2.000
unmasked loss: 0.389
weight per answer token: 0.250 masked vs 0.048 unmasked
shared template trains the inference prefix: True
ad-hoc template trains the inference prefix: False
held-out exact match: 0/3""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The symptom: training loss falls from 2.1 to 0.3, but the assistant's answers "
            "get worse. Do not touch hyperparameters yet. First print one fully rendered "
            "training string and one inference string and diff them - a different role "
            "format or a missing assistant marker means the model is out of distribution "
            "at serving time. Second, assert the labels: same length as the input ids, the "
            "first non -100 position is the first answer token, and no answer token is "
            "masked. Third, check the shift: an off-by-one trains the model to predict the "
            "last prompt token from the answer. Fourth, check leakage: if the evaluation "
            "instructions appear in training, the score is fiction. Fifth, generate a few "
            "held-out answers and compare with the base model on the same prompts. Fix the "
            "data and template first; only then tune the learning rate."
        ),
        "followups": [
            {
                "q": "Why mask prompt tokens instead of training on the whole sequence?",
                "a": "If the prompt contributes to the loss, most of the gradient goes to predicting the user's own words and the model can score well without learning to answer. Masking puts all credit on the response, which is what inference requires. Full-sequence training still makes sense for continued pretraining, not for teaching instruction following.",
            },
            {
                "q": "What does a lower training loss guarantee?",
                "a": "Only a better fit to the training distribution. It says nothing about held-out behaviour: the demo's loss looks excellent while exact match is 0/3. Evaluate on unseen instructions with a task metric and compare against the base model.",
            },
            {
                "q": "Why does the chat template matter so much?",
                "a": "The model learns the exact token pattern around the instruction. A different role format at inference puts it out of distribution before it even sees the question. One render function for both paths removes that whole class of bug.",
            },
            {
                "q": "How would you detect overfitting in SFT?",
                "a": "Validation loss rising while training loss falls, and task accuracy peaking before it does. Keep the checkpoint with the best task metric rather than the last epoch, and look for memorised training answers.",
            },
            {
                "q": "When would you prefer LoRA over full SFT?",
                "a": "When memory is the constraint, when you need many task variants over one base, or when you want to keep the original weights untouched and swap adapters. Full SFT wins when you can afford it and need the largest behaviour change.",
            },
        ],
        "spoken_answer": (
            "Instruction tuning is supervised fine-tuning on instruction-response pairs. "
            "I render each example with the chat template, tokenise it, and build labels "
            "where the prompt is -100 and only the answer tokens count. That masking is "
            "the mechanic: it puts all the gradient on the response instead of the user's "
            "own words. I use the same template at inference, stop at the same end token, "
            "and evaluate on held-out instructions with a task metric, always comparing "
            "against the base model. The trap is trusting the loss - it can fall while "
            "the assistant gets worse. SFT teaches format and behaviour; for facts I use "
            "retrieval, and for truthfulness I check the output against the profile."
        ),
        "project_drill": [
            {
                "q": "app/coach/judge.py's judge_prompt asks for one verdict per reference point instead of a single 0-100 score. Why is that a better eval signal?",
                "a": "A single number cannot say which point was missed. Per-point verdicts (correct/wrong/missing) localise the error and are comparable across answers - the same reason SFT masks the prompt: credit should go to the specific tokens that were wrong.",
            },
            {
                "q": "app/materials/truthfulness.py checks generated text against the profile after generation. Why not trust the model's fluency or loss?",
                "a": "Lower loss means the text fits the training distribution, not that it is true. check_material re-derives claims (years of experience, emails, metrics) from the profile, exactly as a held-out exact-match eval re-derives the answer instead of trusting the training loss.",
            },
            {
                "q": "app/domain/llm.py's generate_json sets temperature 0 and format json. How is that the inference half of the 'same chat template' rule?",
                "a": "Training teaches a format; inference must request the same format. A JSON-only, zero-temperature call is the inference contract that matches training on structured answers. A different format at inference is the ad-hoc template bug.",
            },
            {
                "q": "app/coach/judge.py normalise_judgement accepts either a 'points' list or flat covered/missing/error lists. Why normalise before scoring?",
                "a": "Because model output is not a reliable schema by itself. Normalisation gives the scorer one canonical structure - the analogue of aligning labels before computing loss. Without it a format change silently changes the metric.",
            },
            {
                "q": "app/coach/interviewer.py's submit_answer updates topic progress and schedules revision from the judged score. Why is that better than counting words or answers?",
                "a": "It ties the update to the measured outcome (score below 70 schedules revision tomorrow) instead of a proxy. That is the SFT lesson at product level: act on the task metric, not on an easy-to-game number.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then delete the two ad-hoc template "
            "lines and predict the output before running again. Finally change the answer "
            "to 'Paris, France' and explain why both the token count and the supervised "
            "count change."
        ),
        "common_errors": [
            "Training on the prompt tokens and calling it instruction tuning",
            "A different chat template at inference than in training",
            "Judging the fine-tune by training loss instead of a held-out task metric",
            "Leaking evaluation instructions into the training set",
            "Forgetting to mask padding tokens as well",
            "An off-by-one in the label shift",
        ],
        "modifications": [
            "Add a second example and average the loss over both, then compare the masked and unmasked averages.",
            "Print the complete label vector and mark where the answer starts.",
            "Implement exact match for a model that simply echoes the prompt; show the score is high while the answer is useless.",
        ],
        "challenge": (
            "Build a tiny masked-loss plus exact-match harness for a rule-based 'model' "
            "and construct a change that lowers the loss while leaving exact match "
            "unchanged. Explain what that proves about single-number evaluation."
        ),
        "interview": [
            {"q": "How would you fine-tune a model to follow your product's answer format?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can a lower SFT loss make a worse assistant?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate a fine-tune beyond loss?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "genai-qlora-peft": {
        "depth": "full",
        "intro": (
            "In one sentence: LoRA freezes the base weights and learns a thin low-rank "
            "correction, and QLoRA shrinks the frozen base to 4-bit so a large model fits "
            "on one GPU. This lesson works the parameter and memory arithmetic, checks a "
            "merge numerically, and shows what 4-bit quantisation actually costs."
        ),
        "what": (
            "Parameter-efficient fine-tuning (PEFT) updates a small set of new parameters "
            "instead of every weight. LoRA decomposes the update for a layer into two "
            "matrices: W' = W + (alpha/r) * B @ A, where W is d_out x d_in and r is much "
            "smaller than either dimension. W stays frozen, A and B are trained. QLoRA "
            "stores the frozen base in 4-bit (NormalFloat4), applies double quantisation "
            "to the scale factors, and uses paged optimisers, so the weights cost a "
            "quarter of fp16 while the adapters stay in higher precision."
        ),
        "why": (
            "Full fine-tuning must store gradients and Adam state for every weight: for a "
            "7B model that is roughly 12 bytes per parameter in mixed precision, around "
            "84 GB before activations. Adapters need optimiser state only for their own "
            "parameters, and a 4-bit base cuts the weight copy from 14 GB to 3.5 GB. The "
            "result is fine-tuning on one consumer GPU, many task adapters over one base, "
            "and less catastrophic forgetting because the base stays intact. The catch is "
            "that capacity is limited by the rank and quantisation adds error."
        ),
        "where": [
            "Fine-tuning on a single consumer GPU",
            "Many task adapters served over one shared base",
            "Domain adaptation where the base must stay auditable",
            "Fast experiments before committing to full fine-tuning",
            "Not a substitute for retrieval when the goal is new facts",
        ],
        "how": [
            "Pick the target modules - often all linear layers, or just q_proj and v_proj.",
            "Choose rank r and alpha; the scale alpha/r multiplies B @ A.",
            "Initialise A randomly and B to zero, so the adapter starts as a no-op.",
            "Freeze W; train only A and B on the same masked SFT loss.",
            "Keep the base in 4-bit for QLoRA; dequantise on the fly for each matmul.",
            "Store optimiser state only for the adapters.",
            "At inference either keep the adapter separate (switchable) or merge W + (alpha/r)BA (no overhead).",
            "Evaluate the merged model, not only the adapter, on the held-out tasks.",
        ],
        "tradeoffs": [
            "Rank vs capacity: higher r fits more but costs memory and can overfit; start at 8-16 and measure.",
            "Alpha vs learning rate: alpha/r changes the effective update scale, so alpha and LR interact.",
            "Which layers: adapting every linear layer is more capable and more expensive than q/v only.",
            "4-bit base vs quality: quantisation error is real; QLoRA is the memory/quality compromise, not a free lunch.",
            "Merge vs keep separate: merging removes inference overhead but loses adapter switching.",
            "Adapters vs full FT: cheaper and less forgetting, but lower capacity for a large behaviour change.",
            "Sequence length: activations often dominate memory, so truncation or gradient checkpointing can beat more quantisation.",
        ],
        "architecture": [
            "frozen base W (4-bit for QLoRA) -> down-projection A (r x d_in) -> up-projection B (d_out x r) -> scaled delta",
            "forward: y = W x + (alpha/r) B(A x)",
            "backward: gradients only for A and B; W is untouched",
            "optimiser: state only for A and B",
            "inference: separate adapter, or merge W' = W + (alpha/r) BA",
        ],
        "worked_example": (
            "For a 4096x4096 layer, rank 8 trains 8*(4096+4096) = 65,536 parameters "
            "against 16,777,216 frozen ones - 0.39%. On a 7B base that means 3.5 GB of "
            "4-bit weights instead of 14 GB of fp16, and about 4 GB total for QLoRA "
            "(weights plus fp32 adapter state) versus roughly 84 GB for a full mixed-"
            "precision fine-tune. The 4-bit mean absolute quantisation error on the demo "
            "matrix is 0.01833 versus 0.00156 at 8-bit - about twelve times larger, which "
            "is the quality price of the memory win."
        ),
        "skeleton": """# TODO: build a small W, a down matrix and an up matrix
# TODO: compute delta = (alpha / r) * up @ down and W_merged = W + delta
# TODO: show W @ x, delta @ x and W_merged @ x agree
# TODO: quantise to 8-bit and 4-bit and print the reconstruction error
# TODO: print LoRA vs full parameter counts and the 7B memory table
""",
        "implementation": """# LoRA and QLoRA: freeze the base, learn a thin correction, quantise the base.


def matmul(A, B):
    return [
        [sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))]
        for i in range(len(A))
    ]


def add(A, B):
    return [[a + b for a, b in zip(ra, rb)] for ra, rb in zip(A, B)]


def scale(M, s):
    return [[x * s for x in row] for row in M]


def vecmat(v, M):
    return [sum(v[i] * M[i][j] for i in range(len(v))) for j in range(len(M[0]))]


W = [
    [0.10, 0.20, 0.30, 0.40, 0.50, 0.60],
    [0.11, 0.21, 0.31, 0.41, 0.51, 0.61],
    [0.12, 0.22, 0.32, 0.42, 0.52, 0.62],
    [0.13, 0.23, 0.33, 0.43, 0.53, 0.63],
    [0.14, 0.24, 0.34, 0.44, 0.54, 0.64],
    [0.15, 0.25, 0.35, 0.45, 0.55, 0.65],
]
down = [[0.1, 0.0, 0.1, 0.2, 0.0, 0.1], [0.0, 0.1, 0.1, 0.0, 0.2, -0.1]]  # r x d_in
up = [[0.5, 0.0], [0.0, 0.5], [0.5, 0.0], [0.0, 0.5], [0.5, 0.0], [0.0, 0.5]]  # d_out x r
alpha, r = 4, 2

delta = scale(matmul(up, down), alpha / r)  # W' = W + (alpha/r) * up @ down
W_merged = add(W, delta)
x = [1, 0, 0, 0, 0, 0]
print("base Wx: ", [round(v, 3) for v in vecmat(x, W)])
print("adapter: ", [round(v, 3) for v in vecmat(x, delta)])
print("merged:  ", [round(v, 3) for v in vecmat(x, W_merged)])
print("merge equals base + adapter:", all(
    abs(a - (b + c)) < 1e-12
    for a, b, c in zip(vecmat(x, W_merged), vecmat(x, W), vecmat(x, delta))
))


def quantize_absmax(values, bits):
    qmax = 2 ** (bits - 1) - 1
    step = max(abs(v) for v in values) / qmax
    codes = [round(v / step) for v in values]
    return [c * step for c in codes]


flat = [v for row in W_merged for v in row]
for bits in (8, 4):
    restored = quantize_absmax(flat, bits)
    error = sum(abs(a - b) for a, b in zip(flat, restored)) / len(flat)
    print(f"{bits}-bit mean abs error: {error:.5f}")

print("--- parameter budget ---")
for d_in, d_out in [(4096, 4096), (4096, 11008)]:
    for rank in (4, 8, 16):
        trainable = rank * (d_in + d_out)
        total = d_in * d_out
        print(f"{d_in}x{d_out} r={rank}: {trainable:,} trainable ({100 * trainable / total:.2f}%)")

print("--- memory for a 7B base ---")
params = 7_000_000_000
adapter = 40_000_000
print(f"fp16 weights: {params * 2 / 1e9:.1f} GB")
print(f"4-bit weights: {params * 0.5 / 1e9:.1f} GB")
print(f"full fine-tune (fp16 w+g, fp32 Adam m,v): {params * 12 / 1e9:.0f} GB")
print(f"LoRA adapters fp32 + Adam: {adapter * 12 / 1e9:.2f} GB")
print(f"QLoRA total: {(params * 0.5 + adapter * 12) / 1e9:.2f} GB")""",
        "line_notes": [
            "down is r x d_in and up is d_out x r, so up @ down has the shape of W.",
            "The alpha/r factor is part of the adapter: merge it once, never twice.",
            "The merge check compares vectors, not just matrices: it catches a missing or doubled scale.",
            "Absmax quantisation stores one scale per group; 4-bit halves the levels and roughly doubles the step.",
            "The parameter lines show why rank matters little for wide layers: r*(d_in+d_out) is tiny against d_in*d_out.",
            "The memory table counts weights and optimiser state only - activations are extra and often dominate.",
        ],
        "expected_output": """base Wx:  [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
adapter:  [0.1, 0.0, 0.1, 0.2, 0.0, 0.1]
merged:   [0.2, 0.2, 0.4, 0.6, 0.5, 0.7]
merge equals base + adapter: True
8-bit mean abs error: 0.00156
4-bit mean abs error: 0.01833
--- parameter budget ---
4096x4096 r=4: 32,768 trainable (0.20%)
4096x4096 r=8: 65,536 trainable (0.39%)
4096x4096 r=16: 131,072 trainable (0.78%)
4096x11008 r=4: 60,416 trainable (0.13%)
4096x11008 r=8: 120,832 trainable (0.27%)
4096x11008 r=16: 241,664 trainable (0.54%)
--- memory for a 7B base ---
fp16 weights: 14.0 GB
4-bit weights: 3.5 GB
full fine-tune (fp16 w+g, fp32 Adam m,v): 84 GB
LoRA adapters fp32 + Adam: 0.48 GB
QLoRA total: 3.98 GB""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The symptom: the adapter's training loss falls nicely, but the merged model "
            "is worse than the adapter. First compare the two on one fixed input vector, "
            "as the merge check does - the discrepancy is usually arithmetic: the scale "
            "was applied twice (once inside the adapter and once at merge), the merge was "
            "done into the quantised weights instead of the dequantised ones, or the wrong "
            "adapter was loaded. Second, confirm the target modules actually received "
            "gradients. Third, check the LR: LoRA tolerates a much higher learning rate "
            "than full fine-tuning, and too low looks like 'no learning'. If the problem is "
            "memory instead, measure before quantising further: reduce sequence length or "
            "enable gradient checkpointing first, because activations often dominate."
        ),
        "followups": [
            {
                "q": "Why does LoRA save memory if activations dominate?",
                "a": "It does not shrink activations. It removes gradients and optimiser state for the frozen weights, and QLoRA shrinks the stored weights. For long sequences activations can still dominate, which is why gradient checkpointing and sequence length matter as much as rank.",
            },
            {
                "q": "Why initialise B to zero?",
                "a": "So the adapter starts as a no-op: W + BA equals W at step zero. The model begins at its pretrained behaviour and learns a correction from there. Randomising both matrices would perturb the base immediately and make early training unstable.",
            },
            {
                "q": "What does alpha control?",
                "a": "The scale alpha/r applied to B @ A. Raising alpha raises the effective size of the update, so alpha and the learning rate interact. A common convention is alpha = 2r and then tune r.",
            },
            {
                "q": "Does merging change the output?",
                "a": "No, up to floating-point error: W' = W + (alpha/r)BA is exactly what the adapter computes. The demo checks one input vector. The benefit is no inference overhead; the cost is losing the ability to switch adapters.",
            },
            {
                "q": "How do you choose the rank?",
                "a": "Start small (8 or 16), measure the task metric, and raise it only if the model underfits. Higher rank adds parameters and memory but does not automatically improve quality. Target modules usually matter more than rank.",
            },
        ],
        "spoken_answer": (
            "LoRA freezes the base weights and learns a low-rank correction: W prime "
            "equals W plus alpha over r times B A. The base is untouched, so gradients and "
            "Adam state exist only for the small matrices. QLoRA goes further and stores "
            "the frozen base in 4-bit with double-quantised scales and paged optimisers, so "
            "a 7B model costs about 3.5 GB of weights instead of 14. For a 4096x4096 layer "
            "at rank 8 that is 0.39 percent trainable parameters. The trade-offs are rank "
            "versus capacity and quantisation error versus memory - the 4-bit error in the "
            "demo is about twelve times the 8-bit error. I verify the merge numerically "
            "and evaluate the merged model, because merging is where subtle scale bugs "
            "hide."
        ),
        "project_drill": [
            {
                "q": "app/domain/llm.py calls free_ram_mb() and compares it with settings.ollama_min_free_ram_mb before using a model. How is that the QLoRA mindset?",
                "a": "QLoRA exists because weight memory is the constraint. The guard refuses a call when free RAM is below the configured floor instead of risking a swap death - the same trade: fit the memory budget or degrade gracefully.",
            },
            {
                "q": "app/config.py defaults to qwen2.5:3b with a 90-second timeout. What do those two numbers say about the intended deployment?",
                "a": "A small model that fits consumer hardware, and a latency budget for a call. Choosing a small base is the cheapest PEFT-like decision; the timeout bounds the cost of a slow one.",
            },
            {
                "q": "app/coach/judge.py get_judge tries Ollama first and only then an OpenAI-compatible endpoint. Why prefer the local model?",
                "a": "Privacy, zero marginal cost and offline operation; the hosted model is the fallback for quality. It is the adapter idea at the provider level: keep the base local and swap the thin layer.",
            },
            {
                "q": "app/domain/llm.py's OllamaClient caches status() in self._checked. What does that have to do with training adapters?",
                "a": "Both avoid recomputing something expensive and rarely changing. The status probe hits /api/tags; a forward pass through a frozen base is similarly expensive, so adapters reuse it and train only the small part. refresh=True is the deliberate invalidation.",
            },
            {
                "q": "app/coach/interviewer.py takes llm as an optional argument and falls back to a self-check when no judge is available. Why is that degradation important?",
                "a": "Because the deterministic path still works without a model. Optional adapters - and optional models - should extend a working product, not be a prerequisite; the same reason a LoRA adapter can be removed and the base still serves.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then change r to 1 and to 4 and compare the adapter "
            "vector and the parameter lines. Finally quantise to 3-bit and explain the jump "
            "in error using the number of levels."
        ),
        "common_errors": [
            "Thinking LoRA updates the base weights",
            "Applying alpha/r twice at merge time",
            "Assuming a lower rank is always better",
            "Quantising further when activations are the memory problem",
            "Evaluating the adapter but shipping the merged model",
        ],
        "modifications": [
            "Set alpha equal to r and to 2r and compare the merged vectors.",
            "Quantise the base before computing delta and show how the error enters the forward pass.",
            "Compute the rank at which LoRA reaches 10% of a layer's parameters for a given shape.",
        ],
        "challenge": (
            "Given a fixed GPU memory budget, decide between rank 16 at sequence length "
            "1024 and rank 8 at 2048. Estimate weights, adapter state and activations, and "
            "state which measurement would settle it."
        ),
        "interview": [
            {"q": "Explain LoRA and why it saves memory.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What does QLoRA add to LoRA?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When would you merge adapters, and when not?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "adv-graph-rag": {
        "depth": "full",
        "intro": (
            "In one sentence: Graph RAG retrieves connected evidence by matching entities "
            "and walking their relations, instead of hoping one text chunk contains the "
            "whole answer. This lesson builds a tiny knowledge graph, shows a multi-hop "
            "query that chunk retrieval cannot justify, and shows why entity resolution "
            "is the difference between a dead end and an answer."
        ),
        "what": (
            "A knowledge graph stores entities as nodes and typed relations as edges: "
            "(Ravi, works_at, Acme). Graph RAG indexes that graph, links a question to "
            "seed entities, expands a bounded number of hops, and serialises the collected "
            "triples - or community summaries - as context for the answer. It complements "
            "vector retrieval: vectors find passages, the graph connects them."
        ),
        "why": (
            "A vector index retrieves chunks that look like the question. Multi-hop "
            "questions need facts that no single chunk contains: who employs Ravi and who "
            "is that company's CEO may live in two documents. A graph makes the connection "
            "explicit, gives an explainable path, and can answer entity-centric questions "
            "across documents. The price is extraction, entity resolution and maintenance: "
            "a wrong edge or a split entity produces a confidently wrong path."
        ),
        "where": [
            "Cross-document questions in enterprise knowledge bases",
            "Entity-centric search (people, companies, products)",
            "Investigations where the path must be explainable",
            "Hybrid retrieval: vector seeds plus graph expansion",
            "Not where a single passage already answers the question",
        ],
        "how": [
            "Extract entities and relations from documents (rules, NER, or an LLM with a schema).",
            "Resolve duplicates: aliases, normalisation, fuzzy matching, canonical ids.",
            "Store triples with provenance - the source sentence and document id.",
            "Index an adjacency structure (and optionally community summaries).",
            "Link the question to seed entities, using aliases and longest match.",
            "Expand k hops, pruning by relation type and context budget.",
            "Serialise the subgraph as triples or sentences and answer from it.",
            "Evaluate entity resolution and end-to-end answer accuracy separately.",
        ],
        "tradeoffs": [
            "Graph vs vector: the graph connects facts but needs clean extraction; vectors are cheap but lose structure.",
            "Hops vs context: each hop multiplies neighbours, so more evidence competes with noise and tokens.",
            "Resolution aggressiveness: missed merges split the graph; false merges create wrong paths.",
            "Extraction cost: an LLM extractor is accurate but expensive and must be re-run on updates.",
            "Schema vs open extraction: a schema makes queries predictable, open extraction is flexible but noisy.",
            "Community summaries help global questions but cost a full pass over the graph.",
            "Provenance costs storage but is the only way to verify an answer.",
        ],
        "architecture": [
            "offline: documents -> extraction -> triples -> entity resolution -> graph + provenance",
            "online: question -> entity linking -> k-hop expansion -> pruning -> serialised subgraph -> answer",
            "evaluation: entity-resolution precision/recall and answer accuracy with and without the graph",
        ],
        "worked_example": (
            "The question 'Who is the CEO of the company where Ravi works?' has no single "
            "chunk answer: the top chunk is 'Ravi works at Acme as an engineer.' The graph "
            "starts at Ravi, walks works_at to Acme, then ceo_of back to Asha. If extraction "
            "left the node as 'Acme Corp', the walk dead-ends and the CEO is None; "
            "canonicalising the alias gives Acme and the answer Asha. Two hops yield six "
            "triples versus four without resolution - more evidence, but also more noise "
            "to prune."
        ),
        "skeleton": """RAW_TRIPLES = [
    ("Ravi", "works_at", "Acme Corp"),
    ("Asha", "ceo_of", "Acme"),
    # TODO: add the other relations
]

ALIASES = {"Acme Corp": "Acme"}


def canonical(triples):
    # TODO: replace aliases with canonical names
    ...


def expand(graph, start, hops):
    # TODO: BFS over both edge directions, collecting triples
    ...


def answer_for(triples, person):
    # TODO: find the company, then its CEO
    ...


# TODO: compare a naive chunk ranker with the graph path
""",
        "implementation": """# Graph RAG: find the entity, walk the edges, feed the subgraph.

RAW_TRIPLES = [
    ("Ravi", "works_at", "Acme Corp"),
    ("Asha", "ceo_of", "Acme"),
    ("Acme", "headquartered_in", "Pune"),
    ("Ravi", "reports_to", "Asha"),
    ("Asha", "mentors", "Ravi"),
    ("Acme", "acquired", "Beta Labs"),
    ("Beta Labs", "makes", "Solar widgets"),
]

ALIASES = {"Acme Corp": "Acme", "Beta Labs Pvt Ltd": "Beta Labs"}

CHUNKS = [
    "Ravi works at Acme as an engineer.",
    "Asha is the chief executive officer of Acme.",
    "Acme is headquartered in Pune.",
    "Beta Labs makes solar widgets and was acquired by Acme.",
]

STOP = {"who", "is", "the", "of", "where", "a", "an", "at", "in", "does", "do", "and", "to", "for", "what"}


def terms(text):
    return {word.strip("?.,").lower() for word in text.split()} - STOP


def retrieve(question, k=1):
    ranked = sorted(CHUNKS, key=lambda chunk: (-len(terms(question) & terms(chunk)), chunk))
    return ranked[:k]


def canonical(triples):
    return [(ALIASES.get(head, head), rel, ALIASES.get(tail, tail)) for head, rel, tail in triples]


def expand(graph, start, hops):
    frontier, seen, found = {start}, {start}, []
    for _ in range(hops):
        nxt = set()
        for head, rel, tail in graph:
            if (head in frontier or tail in frontier) and (head, rel, tail) not in found:
                found.append((head, rel, tail))
                other = tail if head in frontier else head
                if other not in seen:
                    seen.add(other)
                    nxt.add(other)
        frontier = nxt
    return found


def answer_for(triples, person):
    company = next((tail for head, rel, tail in triples if head == person and rel == "works_at"), None)
    ceo = next((head for head, rel, tail in triples if rel == "ceo_of" and tail == company), None)
    return company, ceo


question = "Who is the CEO of the company where Ravi works?"
print("naive top chunk:", retrieve(question)[0])

raw = expand(RAW_TRIPLES, "Ravi", hops=2)
company, ceo = answer_for(raw, "Ravi")
print("without resolution: company", company, "| CEO", ceo)

resolved = canonical(RAW_TRIPLES)
graph = expand(resolved, "Ravi", hops=2)
company, ceo = answer_for(graph, "Ravi")
print("with resolution:    company", company, "| CEO", ceo)
print("triples fed to the model:", len(graph), "vs", len(raw))
print("path: Ravi -[works_at]->", company, "<-[ceo_of]-", ceo)

mentor_q = "Who mentors Ravi?"
print("naive chunk for a multi-hop question:", retrieve(mentor_q)[0])
mentor = next((head for head, rel, tail in graph if rel == "mentors" and tail == "Ravi"), None)
print("graph answer:", mentor)""",
        "line_notes": [
            "Raw triples contain a duplicate entity name: 'Acme Corp' and 'Acme' are the same company.",
            "canonical() is entity resolution in one line; without it the walk stops at a node with no outgoing edges.",
            "expand() treats edges as undirected for traversal, a deliberate choice - direction still matters for answering.",
            "The seen set keeps the expansion from revisiting nodes, so hops bound the work.",
            "answer_for() is strict: it needs ceo_of for the company Ravi actually works at, which is why the unresolved graph returns None.",
            "The naive chunk ranker returns a passage that looks relevant but cannot justify the answer - that gap is the motivation for the graph.",
        ],
        "expected_output": """naive top chunk: Ravi works at Acme as an engineer.
without resolution: company Acme Corp | CEO None
with resolution:    company Acme | CEO Asha
triples fed to the model: 6 vs 4
path: Ravi -[works_at]-> Acme <-[ceo_of]- Asha
naive chunk for a multi-hop question: Ravi works at Acme as an engineer.
graph answer: Asha""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A graph question returns the wrong entity. Diagnose in order and print at "
            "every step. First, the seed: which entity did the linker pick, and was the "
            "question's mention actually in the alias table? Second, the subgraph: dump "
            "the triples - if the needed edge is missing, extraction failed; if the node "
            "is split into two spellings, resolution failed. They look identical from the "
            "answer alone. Third, the hop count: one hop may stop before the connecting "
            "edge, two may add noise. Fourth, the answer extraction: it may be looking for "
            "the wrong relation direction. Fix extraction and resolution before widening "
            "the search, and keep provenance on every triple so you can check the source "
            "sentence."
        ),
        "followups": [
            {
                "q": "Why keep the source text for each triple?",
                "a": "Because the graph is an index, not evidence. An answer must be checkable against the sentence it came from; without provenance you cannot detect an extraction error or cite the claim.",
            },
            {
                "q": "How do you evaluate entity resolution?",
                "a": "Build a labelled set of mention pairs and measure precision and recall of merges, then measure end-to-end answer accuracy with and without resolution. False merges are worse than misses because they create wrong paths that look confident.",
            },
            {
                "q": "How many hops should you expand?",
                "a": "As many as the questions need and no more: each hop multiplies the neighbourhood. Use the question type, a relation allowlist and a context budget, and print the triples to see when noise beats signal.",
            },
            {
                "q": "Graph RAG or vector RAG?",
                "a": "Vector RAG for passage lookup and paraphrase; graph for multi-hop, entity-centric questions and explainable paths. Most systems use both - retrieve passages, then connect them through the graph, or use the graph to pick seeds.",
            },
            {
                "q": "What is the hardest part of production Graph RAG?",
                "a": "Keeping the graph correct and fresh: extraction errors, duplicate entities, stale edges after document updates. Querying is easy once the graph is trustworthy.",
            },
        ],
        "spoken_answer": (
            "Graph RAG uses a knowledge graph - entities and typed relations - as the "
            "index. I extract triples with provenance, resolve duplicate entities to "
            "canonical ids, then at query time link the question to seed entities, expand "
            "a bounded number of hops and serialise the subgraph as context. It wins on "
            "multi-hop questions where no single chunk holds the answer, and it gives an "
            "explainable path. The costs are extraction, entity resolution and noise: each "
            "hop multiplies neighbours, and a missed merge silently dead-ends the walk. In "
            "the demo, 'Acme Corp' versus 'Acme' is the difference between no CEO and "
            "Asha. I would evaluate resolution separately from answer accuracy and always "
            "keep the source sentence for each triple."
        ),
        "project_drill": [
            {
                "q": "app/coach/prep.py _prereq_order topologically sorts selected topics by their prerequisites. What graph property does it rely on?",
                "a": "Edges topic to prerequisite, and a seen set to avoid visiting a node twice. It is a DFS post-order: prerequisites are appended before the topic that needs them. The seen check would silently tolerate a cycle, which is why prerequisite data must stay a DAG.",
            },
            {
                "q": "app/recruitment/query.py expand_role expands a requested title through the candidate's preference families by token overlap. How is that one-hop graph expansion?",
                "a": "Titles are nodes and shared meaningful tokens are edges; matching the request to a family is entity linking, then that family's titles are added to the plan. It deliberately stops at one hop, because further expansion would add noise - the docstring says nothing is invented beyond those two rules.",
            },
            {
                "q": "app/domain/requirements.py models extracted job requirements as structured fields. Why is that the entity layer a graph RAG needs?",
                "a": "Graphs are built from entities and relations, not raw text. Structured requirements are already resolved entities (degree, years, batch) with relations to the job, so downstream rules can traverse them instead of re-parsing prose.",
            },
            {
                "q": "app/domain/eligibility.py evaluate_eligibility runs separate checks (degree, experience, marks, backlog, age, location) and accumulates reasons. Why per-check evidence instead of one verdict?",
                "a": "Each check is one edge in the evidence path; a rejection must say which requirement failed. That is the graph RAG answer with provenance - the path, not just the answer.",
            },
            {
                "q": "app/coach/prep.py _rank_topics scores skill matches then caps topics per track. What graph-retrieval trade-off does it encode?",
                "a": "Relevance versus diversity. Pure top-score expansion would return only generative_ai topics; MAX_PER_TRACK forces coverage. Graph RAG needs the same pruning, because k hops can flood the context with one dense neighbourhood.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then set hops to 1 and explain why the CEO is "
            "missing. Finally add a second 'works_at' edge for a new person and trace "
            "which answer the strict extraction returns."
        ),
        "common_errors": [
            "Trusting the graph without provenance",
            "Skipping entity resolution and blaming extraction",
            "Expanding too many hops and flooding the context",
            "Treating a graph answer as automatically more correct than a vector one",
            "Forgetting that relations have direction when extracting the answer",
        ],
        "modifications": [
            "Add a relation allowlist to expand() and compare the triples retrieved.",
            "Add a false alias merge and show how it creates a wrong but confident path.",
            "Serialise the subgraph as sentences instead of triples and compare readability.",
        ],
        "challenge": (
            "Design the evaluation for a Graph RAG system: one metric for entity "
            "resolution, one for retrieval, one for the final answer, and a rule for which "
            "one to blame when the answer is wrong."
        ),
        "interview": [
            {"q": "Design a Graph RAG system for enterprise documents.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate entity resolution?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "When does Graph RAG lose to vector RAG?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "adv-reasoning-models": {
        "depth": "full",
        "intro": (
            "In one sentence: a reasoning model spends extra tokens on intermediate steps "
            "or search before answering, which helps on multi-step verifiable problems and "
            "wastes money everywhere else. This lesson measures the accuracy gained, shows "
            "a valid chain built on a false premise, and derives a routing rule."
        ),
        "what": (
            "Inference-time compute: instead of one forward pass to an answer, the model "
            "generates intermediate steps, may explore several candidate solutions, and "
            "may check them before committing. Chain-of-thought prompting does a version "
            "of this with any model; a reasoning model is trained - often with "
            "reinforcement learning on verifiable rewards - to do it by default. The "
            "answer is the last step; the tokens spent are the price."
        ),
        "why": (
            "Some problems have several dependent steps, and a single greedy pass commits "
            "to the first plausible move. Spending compute lets the model explore, "
            "backtrack and verify, which raises accuracy on maths, code and planning. But "
            "reasoning cannot create facts: from a false premise it produces a valid, "
            "confident, wrong chain. It is also not free - latency and tokens grow with the "
            "steps - so the right question is always 'compared with what, on which task'."
        ),
        "where": [
            "Multi-step maths and data analysis",
            "Debugging where hypotheses must be tested",
            "Planning with dependencies",
            "Not for extraction, classification, lookup or formatting",
            "As a second attempt when a cheap pass fails",
        ],
        "how": [
            "Detect task difficulty - number of dependent steps, not the prompt length.",
            "Route easy tasks to a one-pass call, hard ones to reasoning.",
            "Generate candidate steps, expanding a frontier rather than committing greedily.",
            "Score or prune candidates with a verifier (a test, a calculator, a rule, evidence).",
            "Stop when the verifier accepts or the token budget is spent.",
            "Compare accuracy, latency and cost against the one-pass baseline on your own set.",
            "Inspect the steps for repetition and for unsupported premises.",
        ],
        "tradeoffs": [
            "Accuracy vs latency: more search means more tokens and higher response time.",
            "Breadth vs depth: exploring many branches is expensive; going deep commits early.",
            "Verifier quality: search is only as good as the scoring - a weak check confidently picks wrong branches.",
            "Reasoning vs retrieval: step tokens cannot supply a missing fact; retrieval can.",
            "Reasoning vs a plain rule: a known decision tree is cheaper and auditable.",
            "Hidden reasoning tokens: they cost money even when the final answer is short.",
            "Overthinking: simple inputs get slower with no accuracy gain.",
        ],
        "architecture": [
            "router: task difficulty -> one-pass or reasoning",
            "reasoning loop: propose step -> expand candidates -> verify -> keep or prune -> stop",
            "budget: max steps and max tokens",
            "verification: independent check (test, rule, calculator, cited evidence)",
            "evaluation: accuracy, latency and cost per solved task vs baseline",
        ],
        "worked_example": (
            "In the weighted graph, greedy from S takes the cheapest edge to A (cost 1) "
            "and then the only edge to T (100): total 101 after 2 expansions. Best-first "
            "search keeps both candidates and finds S->B->T for cost 5 after 4 expansions. "
            "At 25 tokens per expansion that is 50 versus 100 tokens - twice the price for "
            "a much better answer. The penguin chain shows the other side: the steps are "
            "valid ('all birds fly, penguins are birds'), so more steps cannot fix it; only "
            "the external check against known facts says penguins do not fly."
        ),
        "skeleton": """EDGES = {"S": [("A", 1), ("B", 2)], "A": [("T", 100)], "B": [("T", 3)], "T": []}


def greedy(start, goal):
    # TODO: always take the cheapest next edge
    ...


def best_first(start, goal):
    # TODO: keep a frontier, expand the cheapest partial path
    ...


# TODO: compare cost, expansions and a token proxy
# TODO: check a chain against a fact table and show a false premise survives reasoning
# TODO: route tasks by number of dependent steps
""",
        "implementation": """# Reasoning models: buy accuracy with tokens, but verify the premise.

EDGES = {
    "S": [("A", 1), ("B", 2)],
    "A": [("T", 100)],
    "B": [("T", 3)],
    "T": [],
}


def greedy(start, goal):
    path, node, cost, steps = [start], start, 0, 0
    while node != goal:
        nxt, weight = min(EDGES[node], key=lambda edge: edge[1])
        steps += 1
        path.append(nxt)
        cost += weight
        node = nxt
    return path, cost, steps


def best_first(start, goal):
    frontier = [(0, [start])]
    expanded = 0
    while frontier:
        cost, path = min(frontier)
        frontier.remove((cost, path))
        node = path[-1]
        expanded += 1
        if node == goal:
            return path, cost, expanded
        for nxt, weight in EDGES[node]:
            frontier.append((cost + weight, path + [nxt]))
    return [], 0, expanded


g_path, g_cost, g_steps = greedy("S", "T")
b_path, b_cost, b_steps = best_first("S", "T")
print("greedy:", "->".join(g_path), "cost", g_cost, "expanded", g_steps)
print("search:", "->".join(b_path), "cost", b_cost, "expanded", b_steps)
TOKENS_PER_STEP = 25
print(f"token proxy: greedy {g_steps * TOKENS_PER_STEP}, search {b_steps * TOKENS_PER_STEP}")

FACTS = {
    "penguin": {"bird": True, "can_fly": False},
    "sparrow": {"bird": True, "can_fly": True},
}


def check(claims):
    for subject, prop, value in claims:
        known = FACTS.get(subject, {}).get(prop)
        if known is None:
            return f"unknown fact: {subject}.{prop}"
        if known != value:
            return f"contradiction: chain says {subject}.{prop}={value}, facts say {known}"
    return "consistent"


chain = [("penguin", "bird", True), ("penguin", "can_fly", True)]
print("chain conclusion: penguins can fly (valid steps, false premise)")
print("external check:", check(chain))


def route(problem_steps, budget=2):
    return "one-pass" if problem_steps <= budget else "reasoning"


print("routing:", [(task, route(steps)) for task, steps in
                   [("extract email", 1), ("shortest path", 4), ("multi-step maths", 3)]])""",
        "line_notes": [
            "greedy() commits to the locally cheapest edge and never reconsiders - the one-pass model.",
            "best_first() keeps partial paths in a frontier and expands the cheapest - search over candidate steps.",
            "expanded is the token proxy: every expansion is another step of generated text.",
            "The penguin chain is logically valid, which is why check() consults an external fact table rather than the chain itself.",
            "route() is the cost control: the same reasoning that helps the path problem is waste on extraction.",
        ],
        "expected_output": """greedy: S->A->T cost 101 expanded 2
search: S->B->T cost 5 expanded 4
token proxy: greedy 50, search 100
chain conclusion: penguins can fly (valid steps, false premise)
external check: contradiction: chain says penguin.can_fly=True, facts say False
routing: [('extract email', 'one-pass'), ('shortest path', 'reasoning'), ('multi-step maths', 'reasoning')]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The symptom: you switched to a reasoning model and simple extraction got "
            "slower with no accuracy gain. Do not conclude that reasoning is bad. Sample "
            "twenty labelled inputs, compare accuracy, latency and tokens against the "
            "one-pass baseline, and inspect the steps for repetition or restating the "
            "input. That almost always shows overthinking, and the fix is routing, not a "
            "different model. For a wrong multi-step answer, check the premise first: the "
            "chain can be valid and still wrong, so verify each intermediate against an "
            "independent source. Then check the verifier - if it is the same model that "
            "proposed the answer, it is not an independent check. Finally reduce the "
            "search breadth and see whether the accuracy actually came from the search."
        ),
        "followups": [
            {
                "q": "When is a reasoning model a waste?",
                "a": "On single-step extraction, classification or lookup, where a one-pass answer is already correct. You pay latency and tokens for no accuracy gain; route by measured difficulty instead.",
            },
            {
                "q": "How do you evaluate a reasoning model?",
                "a": "On verifiable tasks with known answers, comparing accuracy, latency and cost against a non-reasoning baseline on your own data. Inspect intermediate steps for the failure type and watch for overthinking.",
            },
            {
                "q": "Why is more reasoning not automatically more factual?",
                "a": "Reasoning can only derive from what the model knows or was given. A false premise yields a valid but wrong chain; the fix is retrieval or verification against an external source, not more steps.",
            },
            {
                "q": "What is a verifier and why does it matter?",
                "a": "A separate check of a candidate answer - a test, a calculator, a rule, another model with the evidence. Search is only as good as its scoring; a weak verifier confidently picks the wrong branch.",
            },
            {
                "q": "How would you control the cost?",
                "a": "Budget the tokens, route easy tasks to one pass, cap search breadth, cache results, and stop when the verifier passes. Measure cost per solved task, not cost per call.",
            },
        ],
        "spoken_answer": (
            "A reasoning model spends extra computation at inference: it writes "
            "intermediate steps, explores several candidates and checks them before "
            "answering. That improves multi-step tasks like maths, debugging and planning, "
            "where a single greedy pass commits too early - in the demo, greedy costs 101 "
            "while a bounded search finds 5, at twice the token proxy. But reasoning is not "
            "knowledge: a valid chain from a false premise is still wrong, and only an "
            "external check catches it. It is also not free, so I route by difficulty, "
            "measure accuracy, latency and cost against a one-pass baseline on my own "
            "tasks, and always ask what the verifier actually verifies."
        ),
        "project_drill": [
            {
                "q": "app/coach/judge.py judge_prompt asks for a verdict per reference point and then a why_followup. Why is that decomposition better than one holistic score?",
                "a": "Each reference point is an independently checkable step; the verdicts make the reasoning auditable and the follow-up targets the first gap. It is test-time decomposition with a verifier built into the output schema.",
            },
            {
                "q": "app/coach/judge.py normalise_judgement caps every list at 8 entries and truncates strings. What is that in reasoning terms?",
                "a": "A budget. Unbounded reasoning output costs tokens and can bury the real error; caps keep the verdict readable and the latency predictable.",
            },
            {
                "q": "app/domain/llm.py generate_json passes num_predict=320 by default. Why bound the reasoning budget?",
                "a": "Because tokens are the cost unit. A short structured extraction rarely needs more; the caller can raise it for a harder task. That is the route-by-difficulty rule at the API level.",
            },
            {
                "q": "app/coach/interviewer.py submit_answer schedules revision in one day for a score below 70 and four days otherwise. What does it use as ground truth?",
                "a": "The graded outcome, not the model's self-report. A reasoning model can be confidently wrong, so the product trusts the judge's measured score and the schedule reacts to it.",
            },
            {
                "q": "app/apply/policy.py decide_workflow is a deterministic decision tree over eligibility, verification, score and policy. When is that better than a reasoning model?",
                "a": "When the rules are known and must be auditable. The decision has to be explainable (it returns a reason) and repeatable; spending tokens to rediscover a fixed threshold adds cost and variance with no accuracy gain.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add an edge A->T with cost 4 and see whether "
            "greedy improves. Finally change the penguin fact to can_fly=True and explain "
            "why the external check now agrees with the chain - and why that does not make "
            "the chain a proof."
        ),
        "common_errors": [
            "Assuming longer reasoning means higher accuracy",
            "Using a reasoning model for every call",
            "Trusting a model to verify its own answer",
            "Forgetting that a valid chain can start from a false premise",
            "Judging cost per call instead of cost per solved task",
        ],
        "modifications": [
            "Add a step budget to best_first and report the best cost found within it.",
            "Replace the fact check with a check that only validates arithmetic and show it cannot catch the penguin error.",
            "Add a confidence-based router and compare its total token use with the step-count router.",
        ],
        "challenge": (
            "Design an evaluation that separates 'the model reasoned badly' from 'the "
            "premise was wrong' from 'the verifier was weak'. Give one metric and one "
            "diagnostic trace for each."
        ),
        "interview": [
            {"q": "How do you decide when reasoning is worth the cost?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can a reasoning model be confidently wrong?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you evaluate reasoning on your own task?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-crewai": {
        "depth": "full",
        "intro": (
            "In one sentence: a crew is a set of agents with roles, goals and tools, each running tasks under a sequential or hierarchical process - and the abstraction hides the prompts and tokens it generates. This lesson counts both."
        ),
        "what": (
            "CrewAI-style orchestration has three primitives: an Agent (role, goal, "
            "backstory, tools), a Task (description, expected output, assigned agent) and "
            "a Crew (agents, tasks, process). In the sequential process tasks run in order "
            "and later agents receive earlier outputs as context; in the hierarchical "
            "process a manager agent decides who handles each task. The role prompt is a "
            "convenient way to specialise instructions, not a capability or a permission."
        ),
        "why": (
            "Splitting work by role can make prompts clearer and responsibilities "
            "readable: a researcher gathers, a writer drafts, a reviewer checks. It also "
            "mirrors how teams talk about work, which makes the workflow easy to explain. "
            "The danger is that the abstraction looks free: every handoff is another model "
            "call that repeats role, goal, task and prior outputs, so cost grows faster "
            "than the visible work. Roles are also not security boundaries - the tools you "
            "pass are."
        ),
        "where": [
            "Content pipelines with distinct research, draft and review stages",
            "Report generation where each stage has a different rubric",
            "Prototypes of multi-agent workflows before committing to a graph",
            "Not for a three-line transformation that one function can do",
        ],
        "how": [
            "Define agents with a role, a goal, and only the tools they actually need.",
            "Define tasks with a concrete description and expected output.",
            "Choose sequential for determinism or hierarchical when delegation is genuinely dynamic.",
            "Run the crew and capture every prompt, output and token count.",
            "Compare the trace with a single-agent or plain-function version.",
            "Trim duplicated context and roles that add calls without adding information.",
        ],
        "tradeoffs": [
            "Readability vs hidden prompts: roles are nice to read, but you must inspect what is sent.",
            "Sequential vs hierarchical: sequential is deterministic and cheaper; hierarchical adds a manager call per task.",
            "Context passing vs cost: each task receives prior outputs, so tokens grow with the chain.",
            "Role specialisation vs one agent with tools: crews win when instructions really differ.",
            "More agents vs more reliability: every extra agent is a new failure point and a new bill.",
            "Abstraction vs debuggability: a framework shortcut can hide the one prompt that mattered.",
        ],
        "architecture": [
            "Agent(role, goal, tools) -> Task(description, expected_output, agent) -> Crew(agents, tasks, process)",
            "sequential: task 1 -> context -> task 2 -> context -> task 3",
            "hierarchical: manager call -> delegation -> worker call -> manager call -> ...",
            "observability: prompt, output, tokens and tool calls per agent-task pair",
        ],
        "worked_example": (
            "Three tasks run sequentially with 3 calls and 63 prompt words: the researcher "
            "sees role + goal + task, the writer also gets the notes, the reviewer gets both "
            "the notes and the draft. The same tasks run hierarchically take 6 calls and 120 "
            "prompt words because the manager speaks before every worker - roughly double "
            "the cost for the same three outputs. The tool demo shows the boundary: the "
            "researcher is denied write_file, the reviewer is denied web_search, and the "
            "publisher is allowed write_file, purely because of the tools list attached to each agent."
        ),
        "skeleton": """from dataclasses import dataclass, field


@dataclass
class Agent:
    role: str
    goal: str
    tools: list[str] = field(default_factory=list)


# TODO: define tasks, sequential and hierarchical runners
# TODO: count calls and prompt words per run
# TODO: show that a role name grants nothing - the tools list does
""",
        "implementation": """# CrewAI-style crews: role, goal, task, and the process that runs them.

from dataclasses import dataclass, field


@dataclass
class Agent:
    role: str
    goal: str
    tools: list[str] = field(default_factory=list)


@dataclass
class Task:
    description: str
    agent: Agent
    expected: str


@dataclass
class Call:
    agent: str
    prompt_words: int
    output: str


AGENTS = [
    Agent("researcher", "find three facts", ["web_search"]),
    Agent("writer", "draft a short brief"),
    Agent("reviewer", "check the draft against the facts"),
    Agent("publisher", "publish the approved brief", ["write_file"]),
]

TASKS = [
    Task("Research the topic", AGENTS[0], "notes"),
    Task("Write the brief", AGENTS[1], "draft"),
    Task("Review the draft", AGENTS[2], "final"),
]

FINDINGS = "LoRA trains adapters; QLoRA quantises the base; merging removes overhead"


def reply(agent, task, context):
    if agent.role == "researcher":
        return f"notes: {FINDINGS}"
    if agent.role == "writer":
        return f"draft: base frozen, thin correction ({context[-1]})"
    if agent.role == "reviewer":
        return "final: approved, 3 facts cited"
    return "published"


def run_sequential(tasks):
    calls, outputs = [], []
    for task in tasks:
        prompt = " ".join([task.agent.role, task.agent.goal, task.description] + outputs)
        output = reply(task.agent, task, outputs)
        calls.append(Call(task.agent.role, len(prompt.split()), output))
        outputs.append(output)
    return calls


def run_hierarchical(tasks):
    manager = Agent("manager", "delegate each task to the best agent")
    calls, outputs = [], []
    for task in tasks:
        prompt = " ".join([manager.role, manager.goal, "agents:"] + [a.role for a in AGENTS] + [task.description])
        calls.append(Call(manager.role, len(prompt.split()), f"delegate {task.description} to {task.agent.role}"))
        worker_prompt = " ".join([task.agent.role, task.agent.goal, task.description, "delegated by manager"] + outputs)
        output = reply(task.agent, task, outputs)
        calls.append(Call(task.agent.role, len(worker_prompt.split()), output))
        outputs.append(output)
    return calls


for name, run in [("sequential", run_sequential), ("hierarchical", run_hierarchical)]:
    calls = run(TASKS)
    print(f"--- {name} ---")
    for call in calls:
        print(f"{call.agent:<10} {call.prompt_words:>3} words -> {call.output}")
    print(f"calls: {len(calls)} | prompt words: {sum(c.prompt_words for c in calls)}")


def call_tool(agent, tool, arg):
    if tool not in agent.tools:
        return f"denied: {agent.role} has no {tool}"
    return f"ran {tool}('{arg}') as {agent.role}"


print("--- tool boundary ---")
print(call_tool(AGENTS[0], "write_file", "brief.md"))
print(call_tool(AGENTS[2], "web_search", "lora"))
print(call_tool(AGENTS[3], "write_file", "brief.md"))""",
        "line_notes": [
            "Agent and Task are plain data: the role is a prompt label, not code.",
            "run_sequential passes all prior outputs as context, so the reviewer's prompt is the largest.",
            "run_hierarchical adds a manager call before each worker call - the cost is structural, not incidental.",
            "Prompt words are a proxy for tokens; the ratio between the two processes is the point, not the exact number.",
            "call_tool() checks only the tools list: the publisher can write because write_file was granted, not because of its name.",
            "Nothing here retries or validates - a real crew needs the same gates as any agent pipeline.",
        ],
        "expected_output": """--- sequential ---
researcher   7 words -> notes: LoRA trains adapters; QLoRA quantises the base; merging removes overhead
writer      19 words -> draft: base frozen, thin correction (notes: LoRA trains adapters; QLoRA quantises the base; merging removes overhead)
reviewer    37 words -> final: approved, 3 facts cited
calls: 3 | prompt words: 63
--- hierarchical ---
manager     16 words -> delegate Research the topic to researcher
researcher  10 words -> notes: LoRA trains adapters; QLoRA quantises the base; merging removes overhead
manager     16 words -> delegate Write the brief to writer
writer      22 words -> draft: base frozen, thin correction (notes: LoRA trains adapters; QLoRA quantises the base; merging removes overhead)
manager     16 words -> delegate Review the draft to reviewer
reviewer    40 words -> final: approved, 3 facts cited
calls: 6 | prompt words: 120
--- tool boundary ---
denied: researcher has no write_file
denied: reviewer has no web_search
ran write_file('brief.md') as publisher""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The symptom: the crew produced a plausible brief with one wrong fact. Open "
            "the per-agent trace, not the final text. Check what the reviewer actually "
            "received - if the notes were not in its context, it reviewed the draft alone "
            "and its approval means nothing. Check the manager's delegations against the "
            "task list: a hierarchical manager can assign the same task twice or skip one. "
            "Check tool calls: the researcher may have had no search tool, so the notes "
            "came from the model's memory. Then count prompt words per call - duplicated "
            "context is the usual reason a crew costs several times a single agent. Fix the "
            "context wiring or drop the role that adds calls without information; do not "
            "add another agent to review the reviewer."
        ),
        "followups": [
            {
                "q": "When is a crew worse than one agent with tools?",
                "a": "When the tasks are small and sequential: every handoff duplicates context into a new prompt and adds a failure point. Use a crew when roles genuinely need different instructions or outputs, not to look sophisticated.",
            },
            {
                "q": "What does the manager add in hierarchical mode?",
                "a": "Delegation decisions and a place to enforce task order. It also adds a call per task and its own prompt, so it must earn that cost - often a fixed pipeline is better.",
            },
            {
                "q": "Are roles a security boundary?",
                "a": "No. A role is a prompt label; what an agent can do is the tools and permissions passed to it. In the demo the publisher writes a file while the reviewer cannot, because only the tools lists differ.",
            },
            {
                "q": "How do you debug a crew?",
                "a": "Log every prompt, output, token count and tool call. Reproduce one agent-task pair in isolation, check the context it received, and only then look at the orchestration.",
            },
            {
                "q": "What is the biggest hidden cost?",
                "a": "Context duplication: each agent receives prior outputs plus its role and goal, so prompt tokens grow with every step. That is why the hierarchical demo costs about twice the sequential one.",
            },
        ],
        "spoken_answer": (
            "CrewAI organises a workflow as agents with roles, goals and tools, tasks with "
            "expected outputs, and a crew that runs them sequentially or hierarchically "
            "with a manager. The appeal is readability: each stage has a clear "
            "responsibility. The catch is that the abstraction hides real prompts and "
            "costs - in my demo, three tasks are 3 calls and 63 prompt words sequentially, "
            "but 6 calls and 120 words hierarchically, because the manager speaks before "
            "every worker. I always log the prompt and token count per agent-task pair, "
            "and I treat roles as labels, not permissions: the tool list is the security "
            "boundary. A crew is worth it only when the roles genuinely need different "
            "instructions."
        ),
        "project_drill": [
            {
                "q": "app/pipeline.py run_daily logs Step 1/6 through Step 6/6 in a fixed order. What does that give you that a free-form crew does not?",
                "a": "Predictable order, one stage per concern and a place to attach failures. A crew can reorder or duplicate work invisibly; the numbered pipeline is a process you can debug stage by stage.",
            },
            {
                "q": "app/pipeline.py _prepare_one logs workflow.decided with the policy and can_submit metadata. Why is that the right audit unit?",
                "a": "It records the decision and the inputs behind it, so 'why was this submitted?' has an answer later. A conversational transcript alone would not show the policy inputs.",
            },
            {
                "q": "app/apply/policy.py grants automation only from policy, live-submit flag, authorised domains, score, verification and eligibility. What does that say about agent roles?",
                "a": "Permissions come from explicit configuration, not from an agent's role name. A publisher role is not a security boundary; the tools and the policy checks are.",
            },
            {
                "q": "app/coach/mentor.py blueprint_for selects how deep to answer a topic request. Why route instead of always running the most expensive path?",
                "a": "Cost and latency. A guided answer is enough when the topic has no deep blueprint; routing spends the full path only where it exists. It is the same route-by-difficulty trade as reasoning models.",
            },
            {
                "q": "app/coach/prep.py build_role_prep assembles sections from ranked topics, behavioural questions and projects. What is the crew-like part, and where does it differ?",
                "a": "It is role-specialised composition like a crew, but the stages are plain functions with explicit data flow, not agents negotiating. That is why it is cheaper and easier to test.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then add a fourth task and predict the new call "
            "and prompt-word counts for both processes before running. Finally give the "
            "reviewer the web_search tool and explain what changed - and what did not."
        ),
        "common_errors": [
            "Treating role names as permissions",
            "Assuming the crew beats one agent without measuring",
            "Forgetting that each handoff re-sends context",
            "Letting a hierarchical manager duplicate or skip tasks",
            "Reviewing the final text instead of the per-agent trace",
        ],
        "modifications": [
            "Pass only the last output instead of all outputs and compare prompt words.",
            "Add a manager that can pick a different agent per task and log the choice.",
            "Replace the reviewer agent with a plain validation function and compare cost and reliability.",
        ],
        "challenge": (
            "Given a fixed token budget, decide between a three-agent crew and a single "
            "agent with three tools for a research-and-write task. State the measurements "
            "that would settle it."
        ),
        "interview": [
            {"q": "When is a crew worse than one agent with tools?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you debug a multi-agent workflow?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Are agent roles a security boundary?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "ag-autogen": {
        "depth": "full",
        "intro": (
            "In one sentence: AutoGen-style systems coordinate agents by letting them exchange messages, which is flexible exactly because it is unbounded - so termination, turn limits and sandboxing are not optional. This lesson implements each of those."
        ),
        "what": (
            "Conversable agents: each agent has a name and a reply function that reads the "
            "message history and returns text. A typical setup pairs an assistant with a "
            "user proxy (which stands in for the human) and a code executor that runs "
            "generated code. A group chat adds a manager that chooses the next speaker. "
            "Coordination is not a fixed graph - it is whatever the conversation does next."
        ),
        "why": (
            "Some tasks improve through iterative critique: propose, critique, revise. "
            "Conversation is a natural protocol for that and lets agents hand off without a "
            "predefined edge. The same openness is the problem: two polite agents can refine "
            "forever, the transcript grows quadratically in cost, and generated code is "
            "untrusted. So the real engineering is the stopping condition, the turn bound "
            "and the sandbox - not the chat."
        ),
        "where": [
            "Code review dialogues between a proposer and a critic",
            "Planner plus executor workflows",
            "Group chats that brainstorm then converge on a marker",
            "Not for a deterministic pipeline with known steps",
        ],
        "how": [
            "Define agents with narrow, explicit reply behaviour.",
            "Seed the conversation with a task message.",
            "Set max_turns unconditionally - it is the backstop.",
            "Add a terminator that checks something actually verifiable (a test, a marker, a validator).",
            "Log every message with turn number and token count.",
            "Execute code only through an allowlisted sandbox with no network, filesystem or secrets.",
            "Log tool side effects separately from the transcript.",
        ],
        "tradeoffs": [
            "Flexibility vs predictability: free conversation adapts but can loop or drift.",
            "Iterative quality vs cost: each round re-sends the history, so cost grows with the square of turns.",
            "Self-critique vs independence: a critic with the same knowledge is not a verifier.",
            "Sandbox capability vs safety: richer tools enable more tasks and bigger blast radius.",
            "Transcript vs audit log: messages are not side effects.",
            "Group chat manager vs round robin: the manager is smarter but adds a model call and its own failure mode.",
        ],
        "architecture": [
            "agents: reply(history) -> message",
            "loop: pick speaker -> append message -> check terminator or max_turns",
            "tools: sandboxed executor -> result message + separate side-effect log",
            "group chat: manager.choose(history) -> next speaker",
        ],
        "worked_example": (
            "Two chatty agents with max_turns=6 produce 7 messages and stop only because of "
            "the bound - nothing in the conversation was converging. Adding a terminator "
            "that looks for 'FINAL:' stops the same kind of exchange after 3 turns. The "
            "sandbox evaluates '2 + 3 * 4' to 14, but rejects both "
            "'__import__('os').system('dir')' and 'open('x').read()' before any evaluation, "
            "because a Call node is not in the allowlist."
        ),
        "skeleton": """import ast


class Agent:
    def __init__(self, name, reply):
        self.name = name
        self.reply = reply


def converse(agents, seed, max_turns, terminator=None):
    # TODO: alternate speakers, append messages, stop on terminator or bound
    ...


# TODO: show an unbounded pair hitting max_turns and a FINAL marker stopping earlier
# TODO: implement a rule-based group-chat manager
# TODO: allowlist AST nodes and reject a Call before evaluating
""",
        "implementation": """# AutoGen-style conversations: chat is the protocol, so bound it and sandbox tools.

import ast


class Agent:
    def __init__(self, name, reply):
        self.name = name
        self.reply = reply


def converse(agents, seed, max_turns, terminator=None):
    messages = [seed]
    for turn in range(max_turns):
        agent = agents[turn % len(agents)]
        messages.append(f"{agent.name}: {agent.reply(messages)}")
        if terminator and terminator(messages):
            return messages, f"terminated after {turn + 1} turn(s)"
    return messages, f"hit max_turns={max_turns}"


def optimist(messages):
    return "Looks good - one more pass?"


def critic(messages):
    return "Agreed, but let's refine the intro."


chatty = [Agent("optimist", optimist), Agent("critic", critic)]
messages, reason = converse(chatty, "user: improve the essay", max_turns=6)
print(reason, "| messages:", len(messages))


def writer(messages):
    rounds = sum(m.startswith("writer:") for m in messages)
    return "FINAL: essay v1" if rounds else "draft: essay v1"


def editor(messages):
    rounds = sum(m.startswith("editor:") for m in messages)
    return "FINAL: essay v2" if rounds else "please tighten paragraph 2"


bounded = [Agent("writer", writer), Agent("editor", editor)]
messages, reason = converse(
    bounded, "user: improve the essay", max_turns=8,
    terminator=lambda ms: "FINAL:" in ms[-1],
)
print(reason, "| last:", messages[-1])

GROUP = {
    "planner": "plan: split into intro, body, conclusion",
    "coder": "code: implement the plan",
    "critic": "critique: the code misses a test",
}


def choose(transcript):
    if not any("plan:" in m for m in transcript):
        return "planner"
    if not any("code:" in m for m in transcript):
        return "coder"
    if not any("critique:" in m for m in transcript):
        return "critic"
    return None


transcript = ["user: build a feature"]
turns = 0
while (speaker := choose(transcript)) and turns < 5:
    transcript.append(f"{speaker}: {GROUP[speaker]}")
    turns += 1
print("group chat order:", [m.split(":")[0] for m in transcript[1:]])

ALLOWED = (
    ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant,
    ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Mod, ast.Pow, ast.USub, ast.UAdd,
)


def evaluate(node):
    if isinstance(node, ast.Expression):
        return evaluate(node.body)
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.BinOp):
        left, right = evaluate(node.left), evaluate(node.right)
        op = {
            ast.Add: lambda a, b: a + b,
            ast.Sub: lambda a, b: a - b,
            ast.Mult: lambda a, b: a * b,
            ast.Div: lambda a, b: a / b,
            ast.Mod: lambda a, b: a % b,
            ast.Pow: lambda a, b: a ** b,
        }[type(node.op)]
        return op(left, right)
    if isinstance(node, ast.UnaryOp):
        value = evaluate(node.operand)
        return -value if isinstance(node.op, ast.USub) else value
    raise ValueError(type(node).__name__)


def safe_run(code):
    try:
        tree = ast.parse(code, mode="eval")
    except SyntaxError:
        return "rejected: syntax"
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED):
            return f"rejected: {type(node).__name__}"
    return evaluate(tree)


print("2 + 3 * 4 ->", safe_run("2 + 3 * 4"))
print("__import__('os').system('dir') ->", safe_run("__import__('os').system('dir')"))
print("open('x').read() ->", safe_run("open('x').read()"))""",
        "line_notes": [
            "converse() always has max_turns, even when a terminator is supplied - the bound is the backstop.",
            "The chatty pair has no goal check, so it stops only because of the bound.",
            "The FINAL marker is a terminator the agents can actually satisfy; a vague 'are we done?' is not.",
            "choose() is a rule-based manager: cheap, deterministic, and easy to replace with a model.",
            "safe_run() parses first, allowlists AST node types, and only then evaluates - the Call node is rejected before anything runs.",
            "The sandbox is a capability limit, not a proof: a real executor also needs no network, no filesystem and a timeout.",
        ],
        "expected_output": """hit max_turns=6 | messages: 7
terminated after 3 turn(s) | last: writer: FINAL: essay v1
group chat order: ['planner', 'coder', 'critic']
2 + 3 * 4 -> 14
__import__('os').system('dir') -> rejected: Call
open('x').read() -> rejected: Call""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The symptom: the conversation never ends and the bill climbs. Log the turn "
            "number, speaker and token count of every message. Check that max_turns is "
            "actually passed to the loop - a default of None is the classic bug. Check "
            "whether the terminator can ever be satisfied by the agents as prompted; a "
            "goal check that reads the agents' own confidence never fires honestly. Look "
            "for repetition: two agents restating each other means the protocol has no "
            "progress measure. For the code executor, 'sandboxed' must mean more than an "
            "allowlist: a node type that permits attribute access or imports can reach the "
            "real system, so deny by default, run with no network or filesystem, and log "
            "tool results separately - the transcript will not show that a file was deleted."
        ),
        "followups": [
            {
                "q": "How do you stop a multi-agent conversation?",
                "a": "An explicit bound plus a terminator: max_turns always, and a goal check that can actually be verified (a test passes, a marker appears, a validator accepts). A terminator that only reads the agents' own confidence is not a check.",
            },
            {
                "q": "Is the transcript a safe audit log?",
                "a": "No. It records messages, not side effects: files written, requests sent, money spent. Log tool calls and their results separately with ids, and treat the transcript as one part of the record.",
            },
            {
                "q": "Why sandbox code execution?",
                "a": "Because generated code is untrusted input. An allowlist of AST nodes, no network, no filesystem and a timeout limit the blast radius; the demo rejects any Call node before evaluating anything.",
            },
            {
                "q": "What is the group chat manager for?",
                "a": "It decides who speaks next, which keeps the conversation coherent but adds a model call and a failure mode - it can loop or starve an agent. A rule-based manager is cheaper when the order is known.",
            },
            {
                "q": "How do you evaluate a conversational agent system?",
                "a": "End-to-end task success, turns and tokens to completion, and safety violations on a fixed task set. Compare with a single agent: a multi-agent system that chats more but solves fewer tasks is a regression.",
            },
        ],
        "spoken_answer": (
            "AutoGen coordinates agents by conversation: each agent reads the message "
            "history and replies, with a user proxy and a code executor in the loop. It is "
            "flexible because the next step is not hard-coded, and that is exactly why it "
            "needs three guards - a turn bound, a terminator that checks something real, "
            "and a sandbox for generated code. In my demo, two chatty agents hit the "
            "six-turn bound, while a FINAL marker stops a comparable exchange in three. "
            "The sandbox parses first, allowlists AST nodes, and rejects any Call before "
            "evaluating, so neither an import nor a file read runs. And I never treat the "
            "transcript as the audit log: tool side effects are logged separately."
        ),
        "project_drill": [
            {
                "q": "app/coach/interviewer.py submit_answer stops at total_questions and on the time limit. Why are two termination conditions better than one?",
                "a": "One bounds cost (questions), the other bounds wall-clock time. A conversation can hang either way - too many turns or one slow turn - so both need a limit, exactly like max_turns plus a terminator.",
            },
            {
                "q": "app/apply/runner.py attempt_application pauses on a CAPTCHA or login and requests human verification. What is that in AutoGen terms?",
                "a": "A handoff to the user proxy. The agent cannot solve it, so it records the paused state and asks a human; the transcript alone would not capture the paused browser state.",
            },
            {
                "q": "app/apply/policy.py defaults to manual-only and requires explicit approval for risky submissions. How does that constrain an agent conversation?",
                "a": "It is a permission boundary outside the chat. No amount of agent persuasion changes the policy decision; the gate is evaluated in code.",
            },
            {
                "q": "app/coach/judge.py normalise_judgement has to parse a reply that may be prose, a points list or flat lists. Why is that a conversational-agent problem?",
                "a": "Because agent messages are free text. The robust pattern is to parse defensively, keep a canonical schema and treat an unparseable reply as a failure, not as a verdict.",
            },
            {
                "q": "app/domain/llm.py extract_json strips code fences and then searches for the first JSON object. Why keep the fallback?",
                "a": "Models wrap JSON in prose or fences even when asked not to. A bounded repair is cheaper than a retry, but it must never invent: if no object parses it returns None and the caller falls back.",
            },
        ],
        "exercise": (
            "Small step: run the code. Then remove max_turns from the first loop (set it "
            "high) and explain why the conversation still does not converge. Finally add "
            "the Mod operator to ALLOWED but not ast.Mod and see the sandbox reject it."
        ),
        "common_errors": [
            "Running a conversation with no max_turns",
            "A terminator that only asks the agents if they are done",
            "Treating the transcript as a complete audit log",
            "Executing generated code with full builtins",
            "Assuming more conversation rounds improve the answer",
        ],
        "modifications": [
            "Add a token counter per message and stop at a token budget instead of a turn count.",
            "Replace the rule-based group-chat manager with a keyword-based chooser and compare order.",
            "Allow ast.Call but only for a whitelist of math functions, and show why that is harder to keep safe.",
        ],
        "challenge": (
            "Design the termination policy for a planner-coder-critic conversation that "
            "must stop on success, on repeated no-progress, and on budget - and define the "
            "signal for each without trusting the agents' self-report."
        ),
        "interview": [
            {"q": "How do you stop a multi-agent conversation?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you sandbox code execution safely?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What would you log for an agent audit?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
