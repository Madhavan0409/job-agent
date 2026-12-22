"""Deep-topic batch Y: speech/audio, frontend, mobile and professional skills.

These blueprints are merged into ``DEEP_BLUEPRINTS`` by ``deep_topics`` when
the package imports. This module imports nothing from the app at import time,
so it can be loaded and verified on its own.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "speech-audio-embeddings": {
        "depth": "full",
        "intro": (
            "In one sentence: an audio embedding turns a variable-length waveform into a "
            "fixed-length vector whose geometry encodes content or speaker identity, so a "
            "comparison becomes a dot product instead of a waveform alignment. This topic covers "
            "framing, pooling, normalisation, thresholds and domain shift, plus working code, a "
            "real threshold bug and the follow-ups an interviewer will ask."
        ),
        "what": (
            "An audio embedding is a fixed-length vector produced from a variable-length audio "
            "clip. A frame encoder maps short overlapping windows to per-frame vectors; a pooling "
            "step aggregates them; optional L2 normalisation places the result on the unit sphere. "
            "Two families matter: content embeddings (what was said, which sound event, which "
            "language) and speaker embeddings (who is speaking). The same encode-pool-compare "
            "machinery serves verification, search, clustering and classification, but the "
            "encoder's training objective decides what 'close' means."
        ),
        "why": (
            "Raw waveforms are high-dimensional, variable-length and shifted by gain, noise and "
            "channel effects, so comparing them directly is expensive and brittle. An embedding "
            "compresses a clip into a few hundred numbers where angle encodes the property you "
            "care about, which makes a million comparisons cheap and lets a small classifier or a "
            "nearest-neighbour index sit on top. The catch is that the geometry is only meaningful "
            "inside the encoder's training domain: a threshold that separates speakers on studio "
            "audio can collapse on a phone call, and a content embedding will happily call two "
            "different speakers similar because they said the same words."
        ),
        "where": [
            "Speaker verification and identification in call centres and banking",
            "Audio search and duplicate detection over podcasts or music libraries",
            "Sound-event classification such as alarms, glass breaking or cough detection",
            "Wake-word and command spotting on low-power devices",
            "Clustering calls or recordings by topic or speaker for analytics",
        ],
        "how": [
            "Frame the waveform into short windows (for example 20-30 ms with a hop) and keep the sample rate and channel count fixed at the front door.",
            "Compute per-frame features or run a pretrained encoder: energy, autocorrelation, spectral features, or learned hidden states.",
            "Pool the frames into one vector. Mean pooling is stable; max pooling keeps peaks; attention pooling learns which frames matter.",
            "Normalise to unit length when the comparison is cosine or when the index scores by dot product, so one norm per vector replaces one per pair.",
            "Compare with the metric the encoder was trained for: cosine for most contrastive embeddings, Euclidean if the training used it.",
            "Calibrate a threshold on labelled validation pairs from the deployment domain, and report FAR/FRR or EER rather than accuracy.",
            "Evaluate per task: EER for verification, recall@k for search, accuracy or F1 for classification, silhouette for clustering.",
            "Monitor score distributions in production; a shift in the mean score is an early warning before users complain.",
        ],
        "tradeoffs": [
            "Mean vs max pooling: mean uses every frame and is stable but silence dilutes it; max keeps peaks but is biased toward zero for negative dimensions and sensitive to outliers.",
            "Hand-crafted vs learned features: hand-crafted features are inspectable and cheap; a learned encoder is stronger but its errors are opaque and its domain shift is harder to see.",
            "Cosine vs Euclidean: cosine ignores magnitude, which is good for gain-invariant identity but bad when energy is signal; Euclidean keeps magnitude but needs calibration.",
            "Short vs long clips: short clips are fast but noisy; long clips are stable but can mix speakers or events, so a segment-then-pool design is often better.",
            "Fixed vs calibrated thresholds: one threshold is simple but a per-device or per-condition calibration trades complexity for a usable error rate.",
            "Speaker vs content embeddings: one vector cannot be invariant to both 'which words' and 'which voice'; choose the objective that matches the decision.",
        ],
        "architecture": [
            "offline enrolment: reference clips -> encoder -> pooled, normalised vectors -> index or classifier",
            "online query: clip -> resample/mono -> frame encoder -> pool -> normalise -> compare with enrolled vectors",
            "decision layer: score -> calibrated threshold -> accept/reject or ranked results",
            "evaluation layer: labelled pairs per condition -> EER, FAR/FRR, recall@k; production score monitoring",
        ],
        "worked_example": (
            "With the lesson's 8-sample clips, speaker A averages to [0.25, 0.083, -0.25]. Playing "
            "the same clip at double volume gives [1.0, 0.333, -1.0], exactly four times the vector "
            "because every feature is quadratic in amplitude, so the cosine is 1.0 even though the "
            "energy quadrupled. Speaker B's fast alternating pattern averages [0.25, -0.25, 0.25], "
            "nearly orthogonal at cosine -0.132. Adding deterministic noise leaves the cosine at "
            "0.999. Padding A with 12 silence samples scales the mean-pooled vector by 0.4: cosine "
            "stays 1.0 while Euclidean distance grows to 0.218. Max pooling instead takes zeros from "
            "the silence for negative dimensions and scores only 0.725 - scale invariance hides "
            "padding from cosine but not from a distance threshold."
        ),
        "skeleton": """import math

def frames(samples, size=4):
    # TODO: split into fixed windows
    ...

def frame_features(frame):
    # TODO: energy, lag-1 and lag-2 autocorrelation
    ...

def pool(vectors, mode="mean"):
    # TODO: average (or max) each column
    ...

def embed(samples, mode="mean"):
    # TODO: frames -> features -> pool
    ...

def cosine(a, b):
    # TODO: dot / (norm * norm)
    ...

# TODO: embed two clips, print cosine, then pad one with silence
""",
        "implementation": """import math


def frames(samples, size=4):
    return [samples[i:i + size] for i in range(0, len(samples), size)]


def frame_features(frame):
    energy = sum(x * x for x in frame) / len(frame)
    lag1 = sum(a * b for a, b in zip(frame, frame[1:])) / (len(frame) - 1)
    lag2 = sum(a * b for a, b in zip(frame, frame[2:])) / (len(frame) - 2)
    return [energy, lag1, lag2]


def pool(vectors, mode="mean"):
    columns = list(zip(*vectors))
    if mode == "max":
        return [max(col) for col in columns]
    return [sum(col) / len(col) for col in columns]


def embed(samples, mode="mean"):
    return pool([frame_features(f) for f in frames(samples)], mode)


def norm(vector):
    return math.sqrt(sum(x * x for x in vector))


def unit(vector):
    n = norm(vector)
    return [x / n for x in vector] if n else vector


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cosine(a, b):
    denom = norm(a) * norm(b)
    return dot(a, b) / denom if denom else 0.0


def show(label, vector):
    print(f"{label:22}", [round(x, 3) for x in vector])


speaker_a = [0.5, 0.5, -0.5, -0.5, 0.5, 0.5, -0.5, -0.5]
speaker_a_loud = [x * 2 for x in speaker_a]
speaker_b = [0.5, -0.5, 0.5, -0.5, 0.5, -0.5, 0.5, -0.5]
noisy_a = [0.55, 0.45, -0.45, -0.55, 0.55, 0.45, -0.45, -0.55]

a = embed(speaker_a)
a_loud = embed(speaker_a_loud)
b = embed(speaker_b)
a_noisy = embed(noisy_a)

show("a (speaker A)", a)
show("a x2 (same, louder)", a_loud)
show("b (speaker B)", b)
show("a + noise", a_noisy)

print("cosine a.a_loud:", round(cosine(a, a_loud), 3))
print("cosine a.b     :", round(cosine(a, b), 3))
print("cosine a.noisy :", round(cosine(a, a_noisy), 3))
print("dot    a.a_loud:", round(dot(a, a_loud), 3), "| dot a.b:", round(dot(a, b), 3))
print("unit dot a.b   :", round(dot(unit(a), unit(b)), 3))

threshold = 0.8
for label, vector in (("a_loud", a_loud), ("b", b), ("noisy", a_noisy)):
    score = cosine(a, vector)
    print(f"threshold {threshold}: {label:6} {score:.3f} ->", "same" if score >= threshold else "different")

silence = [0.0] * 12
padded = speaker_a + silence
show("padded mean", embed(padded, "mean"))
show("padded max", embed(padded, "max"))
print("cosine padded.mean vs a:", round(cosine(embed(padded, "mean"), a), 3))
print("cosine padded.max  vs a:", round(cosine(embed(padded, "max"), a), 3))
print("distance padded.mean vs a:", round(math.dist(embed(padded, "mean"), a), 3))
""",
        "line_notes": [
            "Every feature is quadratic in amplitude (energy and autocorrelation), so doubling the clip multiplies the whole vector by four and cosine stays 1.0. A ratio feature such as zero-crossing rate would not scale, and gain invariance would break.",
            "Pooling is permutation-invariant: it deliberately throws away temporal order. That is right for a global speaker or content vector and wrong for anything that depends on sequence.",
            "Mean pooling over silence shrinks the vector toward zero but preserves its direction, so cosine cannot see the padding while Euclidean distance can.",
            "Max pooling keeps peaks but takes zeros from silence for negative dimensions, which is why the padded max embedding drifts away from the speech-only one.",
            "The raw dot product is not comparable across pairs because it mixes angle with magnitude; unit() makes dot and cosine the same number.",
            "The threshold is a decision rule outside the embedding: it must be calibrated on validation data from the same domain, never on the clips used to choose the encoder.",
        ],
        "expected_output": """a (speaker A)          [0.25, 0.083, -0.25]
a x2 (same, louder)    [1.0, 0.333, -1.0]
b (speaker B)          [0.25, -0.25, 0.25]
a + noise              [0.253, 0.098, -0.248]
cosine a.a_loud: 1.0
cosine a.b     : -0.132
cosine a.noisy : 0.999
dot    a.a_loud: 0.528 | dot a.b: -0.021
unit dot a.b   : -0.132
threshold 0.8: a_loud 1.000 -> same
threshold 0.8: b      -0.132 -> different
threshold 0.8: noisy  0.999 -> same
padded mean            [0.1, 0.033, -0.1]
padded max             [0.25, 0.083, 0.0]
cosine padded.mean vs a: 1.0
cosine padded.max  vs a: 0.725
distance padded.mean vs a: 0.218""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a speaker-verification demo accepts almost everyone in the call-centre pilot, "
            "while the offline evaluation looked fine. Do not start by lowering the threshold. First "
            "log the score distribution for same-speaker and different-speaker pairs on the pilot "
            "audio: if both distributions moved toward 1, it is a domain shift, not a threshold "
            "choice. Check the front door in order: sample rate and channel conversion, codec and "
            "loudness normalisation, VAD trimming (silence changes mean pooling), and whether the "
            "pilot uses a different microphone. Then compare EER on the clean set and on the pilot "
            "slice. Cheap fixes are resampling and preprocessing to match training, score "
            "normalisation (subtract the cohort mean), and a per-condition threshold. Only after "
            "those should you consider fine-tuning the encoder. Re-evaluate with FAR and FRR at "
            "the chosen operating point, not with accuracy."
        ),
        "followups": [
            {
                "q": "Why use cosine instead of Euclidean distance?",
                "a": "Cosine compares direction and ignores magnitude, which is what you want when loudness, microphone gain or channel volume change the scale but not the identity. Euclidean distance mixes direction with scale: in the lesson the padded clip has cosine 1.0 with the original but distance 0.218. If the encoder was trained with a metric-learning loss on Euclidean space, or energy itself is signal, use that metric instead - but then calibrate the threshold in the same space.",
            },
            {
                "q": "Mean pooling or max pooling?",
                "a": "Mean is stable and uses every frame, but silence and noise dilute it; under cosine the dilution is a scale change, but under a distance threshold it matters. Max keeps the strongest evidence per dimension, but silence zeros can dominate negative dimensions and one outlier frame can take over. Attention pooling or a learned pooling layer is the usual upgrade. Decide with the task metric: EER for verification, recall@k for search.",
            },
            {
                "q": "Why can a speaker embedding and a content embedding not be swapped?",
                "a": "They are trained with different invariances. A speaker encoder is pushed to map the same voice together across words and channels; a content encoder is pushed to map the same words together across voices. Using the wrong one gives a similarity that is high for the wrong reason - two speakers saying the same phrase look close in a content space. Match the embedding to the decision you are making, and say in an interview which one you chose and why.",
            },
            {
                "q": "How do you choose a verification threshold?",
                "a": "Collect labelled pairs from the deployment domain, compute same and different score distributions, and pick a point from the EER curve or from the target false-accept/false-reject trade-off. Report FAR and FRR at that point, not just accuracy, because the classes are usually imbalanced. Recalibrate per device or per noise condition if scores drift; a threshold copied from a paper or a clean demo is a guess.",
            },
            {
                "q": "What is domain shift here and how do you detect it?",
                "a": "The embedding space changes when microphone, sample rate, codec, language, accent mix or background noise differ from training. Nothing crashes: scores simply move. Detect it by monitoring score distributions, tracking EER on a small labelled production slice, and comparing average embedding norm or nearest-neighbour distance with a reference set. Fix the front door first (resampling, preprocessing), then validate on domain-matched data, apply score normalisation, and only then fine-tune.",
            },
        ],
        "spoken_answer": (
            "An audio embedding is a fixed-length vector for a variable-length clip. I frame the "
            "waveform, compute or learn per-frame features, pool them, and optionally normalise to "
            "unit length; then verification, search or classification becomes a distance problem. "
            "The two families are content and speaker embeddings, and the encoder's objective "
            "decides what closeness means. Cosine ignores gain, which is usually what I want, but "
            "it also hides padding and magnitude, so I calibrate thresholds on validation pairs and "
            "report EER or FAR/FRR. The failure mode I watch for is domain shift: the model looks "
            "fine on studio audio and drifts on phone calls, so I monitor score distributions and "
            "re-evaluate on the deployment domain before blaming the threshold."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ui.py's speech-audio-embeddings lesson builds a frame embedding from [mean, max, first, last] and pools by averaging columns. What does that representation keep, and what does it throw away?",
                "a": "It keeps coarse energy and shape per frame and throws away temporal order: pooling averages across frames, and the per-frame statistics are insensitive to reordering frames. Two clips made of the same frames in a different order get the same embedding. That is acceptable for a global speaker or content vector and wrong for an order-dependent task such as detecting a rising tone. The lesson is deliberately a toy; a real encoder learns the frame representation instead of hand-writing four numbers.",
            },
            {
                "q": "app/coach/coverage.py maps 'Speaker recognition' to speech-audio-embeddings and also lists 'Audio embeddings' under Speech and audio. What does one curriculum topic hide about those two uses?",
                "a": "Speaker recognition needs a speaker-discriminative embedding, while general audio embeddings may encode content, events or music. They share encode-pool-compare but not evaluation: speaker verification is judged by EER and FAR/FRR, audio search by recall@k, classification by accuracy or F1. One topic is reasonable for a curriculum; an interview answer should still name the task and the metric that follows from it.",
            },
            {
                "q": "The extended entry for speech-audio-embeddings says 'normalise before cosine similarity'. The lesson's cosine() divides by both norms on every call. When does pre-normalising actually pay off?",
                "a": "Cosine already normalises, so the number is identical. Pre-normalising pays off when you compare many pairs or use an index that scores by dot product: storing unit vectors makes dot equal cosine, so you compute one norm per vector instead of one per comparison. It also makes thresholds comparable across vectors. The cost is losing magnitude, so keep energy separately if a downstream task needs it.",
            },
            {
                "q": "speech-audio-embeddings lists speech-asr as a prerequisite in app/coach/content/extended.py. Why does the curriculum put speech-to-text before audio embeddings?",
                "a": "Because the learning order is not the runtime order: ASR introduces framing, acoustic features and encoder states, and ASR encoders are a common source of audio representations. Pooling and similarity make little sense before that vocabulary. It is a curriculum choice, not a claim that VAD or embeddings cannot run earlier - deep_part_q's speech-vad lesson explicitly asks why the prerequisite graph lists ASR before VAD even though VAD runs first in a voice pipeline.",
            },
            {
                "q": "app/coach/evaluation.py has 'embedding' in its PRACTICAL_MARKERS list. Does that mean the coach already evaluates audio embeddings?",
                "a": "No. PRACTICAL_MARKERS rewards concrete vocabulary in a written answer, so 'embedding' there is a text marker like 'chunk' or 'latency' - it is text matching, not an audio encoder or a vector index. The only audio-embedding material in this repo is the Python analogue in mentor_code_ui.py plus the authored curriculum text, which is exactly why this lesson's project drill cites content rather than a production audio pipeline.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then set threshold = 0.5 and explain every decision "
            "that flips. Then delete the silence padding and compare the mean-pooled distance with "
            "the cosine - which one changed, and why?"
        ),
        "common_errors": [
            "Comparing raw embeddings with a dot product and treating the score as a cosine",
            "Using a content embedding for a speaker decision (or the reverse)",
            "Choosing a threshold on the same clips used to evaluate it",
            "Forgetting that mean pooling over silence changes magnitude even when it keeps direction",
            "Reporting accuracy on imbalanced verification pairs instead of FAR/FRR or EER",
            "Assuming a model that worked on clean audio will work on phone audio without checking",
        ],
        "modifications": [
            "Add a third speaker whose frames have the same energy but a different autocorrelation, and see which pair is closest.",
            "Switch the pool to max and re-run the threshold decisions; explain every change.",
            "Scale one clip by 10 and confirm cosine is unchanged while the dot product grows.",
            "Implement a tiny labelled pair set and compute EER by sweeping thresholds.",
        ],
        "challenge": (
            "Build a verification evaluation over labelled pairs: compute FAR, FRR and EER, pick "
            "an operating threshold from the curve, and write one sentence explaining the trade-off "
            "you chose. Then add a second condition (noisy clips) and report whether one threshold "
            "still works."
        ),
        "interview": [
            {"q": "How would you build a speaker-verification system end to end?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why can cosine similarity be misleading, and when would you use Euclidean distance?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you evaluate an audio embedding model when you have few labelled pairs?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "What causes domain shift in audio, and how do you detect it in production?", "company": "Qualcomm", "evidence": "COMMON PATTERN"},
            {"q": "Mean, max or attention pooling - how do you choose?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "fe-css-flexbox": {
        "depth": "full",
        "intro": (
            "In one sentence: Flexbox lays out items along one axis and distributes the free space "
            "with a precise algorithm - basis, then grow or shrink, then min/max clamping, then "
            "alignment. This topic covers that algorithm, the axis vocabulary, the min-width trap, "
            "working code, a real overflowing-toolbar bug and the follow-ups."
        ),
        "what": (
            "Flexbox is a one-dimensional layout model. A flex container chooses a main axis with "
            "flex-direction and a cross axis perpendicular to it. Each item has a flex base size "
            "(flex-basis), a grow factor and a shrink factor; the container resolves positive free "
            "space by growing and negative free space by shrinking, clamps each item to its min and "
            "max sizes, then justify-content aligns the line on the main axis and align-items aligns "
            "items on the cross axis. gap spaces items without margin hacks, and flex-wrap turns one "
            "line into many."
        ),
        "why": (
            "Most component layouts are one-dimensional: a toolbar, a card header, a form row, a "
            "navigation bar. Flexbox expresses them directly, without floats or clearfixes, and it "
            "answers the questions that actually come up - who absorbs the leftover width, what "
            "happens at 320 px, how do I centre this - with declarative properties. But it is also "
            "easy to use by trial and error: swapping justify-content and align-items, assuming "
            "flex: 1 means 'take the rest', or blaming flexbox when the real culprit is the "
            "automatic minimum size of a flex item."
        ),
        "where": [
            "Toolbars and navigation bars with a growing search field",
            "Card headers where a title takes the space and actions stay fixed",
            "Form rows that wrap on narrow screens",
            "Centering a single element horizontally and vertically",
            "Chip lists and tag clouds that wrap",
            "Sticky footers and sidebars that fill remaining height",
        ],
        "how": [
            "Set display: flex on the container and choose flex-direction - that decision names the main and cross axes for everything else.",
            "Give each item a basis, grow and shrink. Think in terms of free space: sum of bases plus gaps versus the container.",
            "If free space is positive, distribute it by grow factors; if negative, shrink proportionally to basis times shrink factor.",
            "Clamp to min and max sizes. A flex item's automatic minimum is its min-content size, which is why long text or an input can refuse to shrink.",
            "Use gap for spacing between items instead of margins; margins still matter for pushing a group with margin-left: auto.",
            "Align the line with justify-content (main) and align-items (cross); with wrapping, align-content distributes the lines.",
            "Set flex-wrap: wrap when the content should reflow instead of shrinking forever, and test at 320 px and 200% zoom.",
            "Prefer flex for one axis and grid for two; do not force flexbox into a page shell that needs rows and columns aligned together.",
        ],
        "tradeoffs": [
            "Flexbox vs Grid: flex is content-driven along one axis; grid is layout-driven across two. A page shell is usually grid, a toolbar usually flex.",
            "Grow vs fixed: letting items grow adapts to space but can make widths unpredictable; fixed widths are stable but overflow sooner.",
            "Wrap vs shrink: wrapping preserves legibility at the cost of height; shrinking keeps one line but can squash content to nothing.",
            "gap vs margins: gap is cleaner and only applies between items, but margins are still needed for auto-margin tricks and older layouts.",
            "flex-basis: 0 vs auto: 0 makes equal grow items ignore content width; auto starts from content, which is what flex: auto does.",
            "order property vs DOM order: order changes the visual sequence without changing the tab sequence - an accessibility trap if abused.",
        ],
        "architecture": [
            "container: display, flex-direction, flex-wrap, justify-content, align-items, align-content, gap",
            "main axis: basis + grow/shrink -> free-space resolution",
            "cross axis: line height from the tallest item -> align-items within a line, align-content across lines",
            "item constraints: min-width/min-height (auto by default), max-width, margin auto",
            "layout result: positions and sizes per line, then overflow if constraints could not be met",
        ],
        "worked_example": (
            "A toolbar has brand (basis 80, grow 0), search (basis 120, grow 2) and a button "
            "(basis 60, grow 0), with 10 px gaps. At 600 px the inner width is 580, the bases sum to "
            "260, so 320 px is free: search takes all of it because it is the only grower, ending at "
            "440 px, and the total is exactly 600. At 400 px search becomes 240. At 200 px the free "
            "space is -80 and shrink is weighted by basis, so the raw widths would be about 55, 83 "
            "and 42 - but the minimum sizes are 70, 100 and 50, so all three clamp and the row uses "
            "240 px: 40 px of overflow. With grow disabled in a 400 px row, 120 px is left over: "
            "flex-start puts it at the end, center splits it 60/60, and space-between adds 60 px to "
            "each gap. Finally, flex: 1 (basis 0) makes two items 205 px each in a 420 px row, while "
            "flex: auto keeps their content proportions at 105 and 305."
        ),
        "skeleton": """def resolve(items, container, gap=10, justify="flex-start"):
    # TODO: free = container - gaps - sum(basis)
    # TODO: if free >= 0 distribute by grow, else shrink weighted by basis
    # TODO: clamp each width to its min
    # TODO: place items according to justify
    ...

toolbar = [
    {"name": "brand", "basis": 80, "grow": 0, "min": 70.0},
    {"name": "search", "basis": 120, "grow": 2, "min": 100.0},
    {"name": "button", "basis": 60, "grow": 0, "min": 50.0},
]
# TODO: print 600, 400 and 200
""",
        "implementation": """def resolve(items, container, gap=10, justify="flex-start"):
    inner = container - gap * (len(items) - 1)
    basis = sum(item["basis"] for item in items)
    free = inner - basis
    widths = []
    if free >= 0:
        grow = sum(item["grow"] for item in items)
        widths = [item["basis"] + (free * item["grow"] / grow if grow else 0) for item in items]
    else:
        weight = sum(item["basis"] * item.get("shrink", 1) for item in items)
        widths = [
            item["basis"] + free * (item["basis"] * item.get("shrink", 1) / weight)
            for item in items
        ]
    widths = [max(item.get("min", 0), width) for item, width in zip(items, widths)]
    leftover = container - (sum(widths) + gap * (len(items) - 1))
    if justify == "center":
        start = leftover / 2
    elif justify == "space-between" and len(items) > 1:
        start = 0
        gap = gap + leftover / (len(items) - 1)
    else:
        start = 0
    positions = []
    x = start
    for item, width in zip(items, widths):
        positions.append((item["name"], round(float(x), 1), round(float(width), 1)))
        x += width + gap
    return positions, round(leftover, 1)


toolbar = [
    {"name": "brand", "basis": 80, "grow": 0, "min": 70.0},
    {"name": "search", "basis": 120, "grow": 2, "min": 100.0},
    {"name": "button", "basis": 60, "grow": 0, "min": 50.0},
]

for container in (600, 400, 200):
    rows, leftover = resolve(toolbar, container)
    used = sum(row[2] for row in rows) + 10 * (len(rows) - 1)
    print(f"{container}px ->", rows, "used", round(used, 1), "leftover", leftover)

fixed = [dict(item, grow=0) for item in toolbar]
for mode in ("flex-start", "center", "space-between"):
    rows, leftover = resolve(fixed, 400, justify=mode)
    print(f"{mode:13} ->", rows, "leftover", leftover)

print("--- flex: 1 vs flex: auto ---")
two = [
    {"name": "short", "basis": 100, "grow": 1},
    {"name": "long", "basis": 300, "grow": 1},
]
rows, _ = resolve(two, 420)
print("flex: auto ->", rows)
rows, _ = resolve([dict(item, basis=0) for item in two], 420)
print("flex: 1    ->", rows)
""",
        "line_notes": [
            "The gap count is len(items) - 1: gaps sit between items, not around them. Subtracting them first makes the rest of the algorithm plain free-space arithmetic.",
            "Positive free space is split by grow factors only; a grow factor of 0 means the item keeps its basis no matter how much room is left.",
            "Negative free space is split by basis times shrink, so a wider item gives up more pixels - this is why a long input shrinks faster than a small icon.",
            "Clamping happens after distribution. Once an item hits its minimum it stops contributing, and the leftover can become negative: that is overflow, not a bug in the formula.",
            "justify-content only has work to do when there is leftover space; when grow consumes everything, start, center and space-between produce identical positions.",
            "flex: 1 expands to grow 1, shrink 1, basis 0%, which is why equal grow items become equal widths; flex: auto keeps basis auto and respects content width.",
        ],
        "expected_output": """600px -> [('brand', 0.0, 80.0), ('search', 90.0, 440.0), ('button', 540.0, 60.0)] used 600.0 leftover 0.0
400px -> [('brand', 0.0, 80.0), ('search', 90.0, 240.0), ('button', 340.0, 60.0)] used 400.0 leftover 0.0
200px -> [('brand', 0.0, 70.0), ('search', 80.0, 100.0), ('button', 190.0, 50.0)] used 240.0 leftover -40.0
flex-start    -> [('brand', 0.0, 80.0), ('search', 90.0, 120.0), ('button', 220.0, 60.0)] leftover 120
center        -> [('brand', 60.0, 80.0), ('search', 150.0, 120.0), ('button', 280.0, 60.0)] leftover 120
space-between -> [('brand', 0.0, 80.0), ('search', 150.0, 120.0), ('button', 340.0, 60.0)] leftover 120
--- flex: 1 vs flex: auto ---
flex: auto -> [('short', 0.0, 105.0), ('long', 115.0, 305.0)]
flex: 1    -> [('short', 0.0, 205.0), ('long', 215.0, 205.0)]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a toolbar with an input and two buttons overflows its card on a 320 px phone, "
            "even though every item has flex-shrink: 1. Diagnose before touching: print or inspect "
            "each item's used width and its flex base size. You will usually find the input sitting at "
            "a width far above its share because a flex item's automatic minimum size is min-content "
            "- the input's intrinsic size plus its border and padding - so shrink is clamped almost "
            "immediately. The fix is not 'set overflow: hidden on the toolbar': it is min-width: 0 "
            "(or a smaller explicit min-width) on the shrinking item, and often box-sizing: border-box "
            "so padding is inside the basis. After that, re-test at 320 px and at 200% zoom, and check "
            "that the buttons still keep their labels. A second classic: items are reordered with the "
            "order property, which fixes the visual row but leaves the keyboard tab order unchanged."
        ),
        "followups": [
            {
                "q": "What is the difference between justify-content and align-items?",
                "a": "justify-content distributes items along the main axis, which is horizontal for flex-direction: row and vertical for column. align-items aligns items on the cross axis, perpendicular to it. Swapping them is the most common flexbox mistake: in a row, align-items: center centres vertically while justify-content: center centres horizontally.",
            },
            {
                "q": "What does flex: 1 actually mean?",
                "a": "It is the shorthand grow 1, shrink 1, basis 0%. The basis of 0 is the part people miss: each item starts from zero and shares the free space equally, so two flex: 1 items become equal width regardless of their content. flex: auto is 1 1 auto, which starts from content size and only distributes what is left over - that is why the lesson's short and long items stay 105 and 305 with auto but become 205 each with 1.",
            },
            {
                "q": "Why does min-width: 0 fix so many flex overflow bugs?",
                "a": "A flex item's minimum main size defaults to auto, which resolves to its min-content size. Text, inputs and long unbreakable words therefore refuse to shrink below their intrinsic width, no matter what flex-shrink says. Setting min-width: 0 (or overflow: hidden, which also changes the automatic minimum) lets the item go below min-content, and then the shrink algorithm can actually run.",
            },
            {
                "q": "When would you use Grid instead of Flexbox?",
                "a": "When the layout is two-dimensional: rows and columns that must align with each other, a page shell, a dashboard, or a card gallery with a fixed column rhythm. Flexbox is content-driven along one axis; Grid is layout-driven across two. In the repo, .split is Grid because it is a page-level two-column split with a media query, while the toolbar and navigation are Flexbox. Mixing them deliberately is normal: a Grid page containing Flex components.",
            },
            {
                "q": "What does flex-wrap change about alignment?",
                "a": "With wrapping, the container has multiple lines. align-items aligns items within each line, while align-content distributes the lines themselves across the cross axis - without enough cross size, lines can overlap or be squashed. gap applies on both axes. Wrapping is also a layout decision: it trades horizontal compression for vertical growth, which is usually the right trade on narrow screens but changes page height and can push content below the fold.",
            },
        ],
        "spoken_answer": (
            "Flexbox is one-dimensional layout. I choose a direction, which defines the main and "
            "cross axes, then think in free space: the container distributes positive space by grow "
            "factors and negative space by shrink weighted by basis, then clamps each item to its "
            "minimum. That clamp is behind most overflow bugs - a flex item's automatic minimum is "
            "min-content, so min-width: 0 is often the real fix. justify-content aligns on the main "
            "axis, align-items on the cross axis, and gap replaces margin hacks. flex: 1 means "
            "1 1 0%, not 'take the rest', which is why equal items become equal widths. I use flex "
            "for toolbars and component rows, and grid for two-dimensional page layout, then test "
            "at 320 pixels and 200 percent zoom."
        ),
        "project_drill": [
            {
                "q": "app/coach/static/coach.css gives .progress-line .bar { flex: 1; }. Why does the bar absorb the remaining width while the label stays its natural size?",
                "a": "Because flex: 1 is basis 0, grow 1, shrink 1: the bar starts from zero and takes all the free space, while the text label has no grow factor and keeps its content width. If the bar were flex: auto it would start from its content width and the leftover split would differ. This is the same 'who gets the leftover' reasoning as the lesson's toolbar.",
            },
            {
                "q": ".coach-hero .hero-actions uses margin-left: auto (line 17) inside a flex container. How does an auto margin differ from justify-content?",
                "a": "An auto margin absorbs free space on that side before alignment runs, so it pushes the actions to the far end while leaving the title and paragraph at the start - a two-group layout without a wrapper. justify-content would move all items together instead. If the container has no free space, the auto margin resolves to zero and the effect disappears, which is why it composes well with flex-wrap.",
            },
            {
                "q": "Compare .coach-nav { display: flex; gap: 6px; flex-wrap: wrap; } with .topic-list { display: flex; flex-direction: column; gap: 2px; } in coach.css. What changes besides the axis?",
                "a": "The nav is a row that wraps, so its height grows as links move to new lines; the topic list is a column that never needs horizontal wrapping because each row is a block. The column direction also swaps the meaning of justify-content and align-items, and align-items now controls horizontal alignment of rows. Keeping the axis explicit is what makes the rest of the properties predictable.",
            },
            {
                "q": ".split is defined as display: grid; grid-template-columns: minmax(0, 2fr) minmax(0, 1fr) (line 41). Why is this Grid rather than Flexbox, and why minmax(0, ...)?",
                "a": "It is a page-level two-dimensional split: two columns that must align as a layout, with a media query collapsing them at 900 px - Grid expresses that directly, while Flexbox would need two column wrappers. The minmax(0, ...) is the same lesson as min-width: 0: a grid item's automatic minimum is min-content, so a wide table or pre block could force the column past its share. Setting the minimum to 0 lets the fr distribution win.",
            },
            {
                "q": ".chips { display: flex; flex-wrap: wrap; gap: 6px; } (line 82). With two lines of chips, which property controls the spacing between the lines?",
                "a": "align-content controls the distribution of the lines on the cross axis; align-items only aligns chips within each line. gap applies both between items and between lines (row-gap and column-gap), so the 6 px is doing double duty. If the container had a fixed height and align-content stayed stretch, the lines would spread apart - a common surprise when a chip list is placed in a card with a set height.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change search's grow from 2 to 1 and predict "
            "every width before running. Then set the container to 200 and explain why the row "
            "overflows even though shrink is enabled."
        ),
        "common_errors": [
            "Swapping justify-content and align-items",
            "Assuming flex: 1 means 'take the remaining space' without knowing it sets basis 0",
            "Forgetting min-width: 0 on a shrinking item with long content",
            "Using margins for spacing instead of gap, then fighting collapsing or double margins",
            "Using Flexbox for a two-dimensional page layout that needs Grid",
            "Reordering with the order property and breaking keyboard order",
        ],
        "modifications": [
            "Add a fourth toolbar item with grow 1 and a small min-width, and re-run every container size.",
            "Set flex-wrap behaviour: what would the row look like at 200 px if items wrapped instead of shrinking?",
            "Change the shrink factor of the button to 0 and see who pays for the negative space.",
            "Implement justify-content: space-around and compare its offsets with space-between.",
        ],
        "challenge": (
            "Rebuild a responsive toolbar at 320, 768 and 1440 px using one flex container and at "
            "most one breakpoint. Write down which item grows, which wraps and which keeps a fixed "
            "size, then verify the used widths add up at each size."
        ),
        "interview": [
            {"q": "Explain the flexbox algorithm for distributing free space.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does a flex item overflow even with flex-shrink: 1?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Flexbox or Grid for a dashboard layout - and why?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "What does flex: 1 mean, exactly?", "company": "Zoho", "evidence": "COMMON PATTERN"},
            {"q": "How do you debug a layout that breaks only at 320 px?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
        ],
    },
    "fe-accessibility": {
        "depth": "full",
        "intro": (
            "In one sentence: accessibility is whether someone using a keyboard, a screen reader, "
            "zoom or a different input method can perceive, operate and understand the interface - "
            "and automated tools check only a slice of that. This topic covers the accessibility "
            "tree, focus management, contrast and markup checks, a real modal focus bug and the "
            "follow-ups."
        ),
        "what": (
            "Accessibility is the practice of making an interface usable across disabilities and "
            "input methods: visual, motor, auditory and cognitive. On the web it means semantic "
            "markup that produces a correct accessibility tree - role, name, state, value - plus "
            "keyboard operability, visible focus, sufficient contrast, captions and transcripts, "
            "error identification and a structure that survives zoom and reflow. WCAG organises "
            "the goals as Perceivable, Operable, Understandable and Robust (POUR). It is not a "
            "layer added at the end: most of it is decided by the elements you choose before any "
            "CSS is written."
        ),
        "why": (
            "People with disabilities are not an edge case - they are a large part of every user "
            "base, and everyone moves through temporary states (a broken wrist, a noisy train, "
            "bright sunlight, an aging eye). Keyboard access also helps power users and automated "
            "tests; semantics help search engines and test selectors; captions help anyone in a "
            "quiet room. Retrofitting is expensive: a div with a click handler needs a role, a "
            "name, tabindex and key handling to become operable, while a button gets all of it for "
            "free. The accessibility tree is the contract between your UI and every assistive "
            "technology, so getting it right is ordinary correctness work."
        ),
        "where": [
            "Forms with labels, hints and error messages",
            "Modals, menus and any overlay that traps focus",
            "Navigation landmarks and repeated link lists",
            "Data tables with headers and sortable columns",
            "Charts, images and icons that carry meaning",
            "Video and audio that need captions or transcripts",
        ],
        "how": [
            "Choose the native element that already has the semantics: button, a[href], label, input, dialog, details, table.",
            "Give every interactive element an accessible name: label with for/id for inputs, aria-label or visually hidden text for icon buttons.",
            "Make everything operable by keyboard: tab order follows visual order, Enter/Space activate, Escape closes overlays.",
            "Manage focus when the UI changes: move focus into a dialog, trap it, restore it on close, and announce status with live regions.",
            "Keep focus visible; never remove the outline without an equally visible replacement.",
            "Check contrast: 4.5:1 for normal text, 3:1 for large text and UI components, and never use colour alone to carry meaning.",
            "Provide alt text for meaningful images, an empty alt for decorative ones, captions for video and transcripts for audio.",
            "Identify errors in text, associate them with the field and announce them; keep the user's input when validation fails.",
            "Test with keyboard only, then a screen reader, then 200% zoom, then an automated scan - in that order of value.",
        ],
        "tradeoffs": [
            "Native vs ARIA: native semantics are robust and free; ARIA can describe anything but you must also implement its behaviour, and wrong ARIA is worse than none.",
            "Automated vs manual testing: scanners are cheap and catch missing names and contrast, but cannot judge whether alt text is meaningful or whether the focus order makes sense.",
            "Contrast vs brand: raising contrast may change the palette; fix the design token once instead of patching individual screens.",
            "Modal vs page: a modal concentrates attention but needs focus trapping, Escape and restore; a page transition is easier to get right.",
            "Custom vs native widget: custom looks exact and costs you role, state, keyboard and focus; native looks different and works.",
            "Alt text detail: too short is useless, too long is noise - describe the purpose, not every pixel.",
        ],
        "architecture": [
            "markup -> DOM -> accessibility tree (role, name, state, value) -> assistive technology",
            "focus layer: activeElement, tab sequence, focus trap, restore target",
            "announcement layer: live regions (polite for status, assertive for errors)",
            "visual layer: contrast, focus ring, zoom and reflow, reduced motion",
            "test layer: automated scan + keyboard script + screen reader + real users",
        ],
        "worked_example": (
            "The lesson checks three colour pairs: #1f2937 on white scores 14.68 and passes AA, "
            "#9ca3af on white scores 2.54 and fails for body text, and white on #2563eb scores 5.17 "
            "and passes. Then it audits a small page: an image with alt text is fine, an image "
            "without alt is flagged for manual review (a machine cannot know whether it is "
            "decorative), an unnamed button and an unlabeled email input are automatic failures, a "
            "positive tabindex reorders the tab sequence, and h1 followed by h3 skips a heading "
            "level. The last line lists what no scanner can judge: keyboard order, visible focus, "
            "meaningful alt text and announced errors."
        ),
        "skeleton": """def contrast(fg, bg):
    # TODO: relative luminance, then (lighter + 0.05) / (darker + 0.05)
    ...

def audit(elements):
    # TODO: img without alt, control without a name, input without a label,
    #       positive tabindex, skipped heading level
    ...

page = [
    {"tag": "img", "alt": "Monthly sales bar chart"},
    {"tag": "button", "text": ""},
    {"tag": "input", "id": "email"},
    {"tag": "h1"}, {"tag": "h3"},
]
# TODO: print contrast pairs and audit findings
""",
        "implementation": """def luminance(hex_color):
    rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(fg, bg):
    high, low = sorted((luminance(fg), luminance(bg)), reverse=True)
    return round((high + 0.05) / (low + 0.05), 2)


def accessible_name(element):
    if element.get("text"):
        return element["text"]
    if element.get("alt"):
        return element["alt"]
    if element.get("label"):
        return element["label"]
    return ""


def audit(elements):
    findings = []
    headings = []
    for element in elements:
        tag = element["tag"]
        if tag == "img" and not element.get("alt"):
            findings.append(("img", "missing alt text", "manual"))
        if tag in {"button", "a"} and not accessible_name(element):
            findings.append((tag, "no accessible name", "auto"))
        if tag == "input" and not element.get("label"):
            findings.append(("input", f"no label for #{element.get('id')}", "auto"))
        if element.get("tabindex", 0) > 0:
            findings.append((tag, f"positive tabindex {element['tabindex']}", "auto"))
        if tag in {"h1", "h2", "h3"}:
            headings.append(int(tag[1]))
    for previous, current in zip(headings, headings[1:]):
        if current - previous > 1:
            findings.append(("heading", f"h{previous} then h{current} skips a level", "auto"))
    return findings


print("--- contrast (WCAG AA body text needs 4.5) ---")
for fg, bg in (("#1f2937", "#ffffff"), ("#9ca3af", "#ffffff"), ("#ffffff", "#2563eb")):
    ratio = contrast(fg, bg)
    print(fg, "on", bg, "->", ratio, "AA" if ratio >= 4.5 else "fail")

print("--- markup audit ---")
page = [
    {"tag": "img", "alt": "Monthly sales bar chart"},
    {"tag": "img"},
    {"tag": "button", "text": ""},
    {"tag": "input", "id": "email"},
    {"tag": "input", "id": "name", "label": "Full name"},
    {"tag": "div", "role": "button", "tabindex": 0, "text": "Close"},
    {"tag": "span", "tabindex": 3, "text": "Edit"},
    {"tag": "h1"},
    {"tag": "h3"},
]
for tag, message, kind in audit(page):
    print(f"{kind:6} {tag:7} {message}")

print("--- not automatable ---")
print("keyboard order, visible focus, meaningful alt, announced errors")
""",
        "line_notes": [
            "Luminance linearises each channel and weights it by human sensitivity; the 0.05 offsets keep the ratio finite for black and make it symmetric.",
            "Sorting the two luminances is why contrast(fg, bg) equals contrast(bg, fg): contrast is a property of the pair, not the order.",
            "The audit separates 'auto' from 'manual': a missing alt attribute is detectable, whether the alt text is meaningful is not.",
            "Positive tabindex is flagged because it pulls an element ahead of the DOM order and makes the tab sequence depend on numbers scattered across the page.",
            "Heading skips are checked in document order - the same order a screen reader user navigates - not in visual order after CSS.",
            "The final print is the honest boundary of tooling: keyboard order, focus visibility, alt meaning and error announcements need a human or a screen reader.",
        ],
        "expected_output": """--- contrast (WCAG AA body text needs 4.5) ---
#1f2937 on #ffffff -> 14.68 AA
#9ca3af on #ffffff -> 2.54 fail
#ffffff on #2563eb -> 5.17 AA
--- markup audit ---
manual img     missing alt text
auto   button  no accessible name
auto   input   no label for #email
auto   span    positive tabindex 3
auto   heading h1 then h3 skips a level
--- not automatable ---
keyboard order, visible focus, meaningful alt, announced errors""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a modal looks fine with a mouse, but keyboard users can tab into the page "
            "behind it, Escape does nothing, and after closing, focus jumps back to the top of the "
            "document. Diagnose with the keyboard only before touching ARIA: open the modal, press "
            "Tab repeatedly, note where focus goes, press Escape, and check document.activeElement "
            "at each step. The usual causes are that the dialog is just a styled div, that nothing "
            "moved focus into it, that the background is still focusable, and that the close handler "
            "never restored the trigger. Fix in order: use the native dialog element or a proper "
            "dialog pattern with role='dialog' and aria-modal, move focus to the first meaningful "
            "element, trap Tab inside, handle Escape, set the background inert or aria-hidden only "
            "after focus has moved, and restore focus to the trigger on close. Announce validation "
            "errors with a live region. Then repeat the keyboard script as a regression test."
        ),
        "followups": [
            {
                "q": "Does ARIA fix bad HTML?",
                "a": "No. The first rule of ARIA is not to use ARIA if a native element already does the job: a button is focusable, clickable by keyboard, and announced with the right role, while role='button' on a div gives you only the announcement - you still owe tabindex, Enter, Space and disabled state. ARIA changes the accessibility tree, not behaviour. Bad ARIA is worse than none because it can promise a widget that does not work.",
            },
            {
                "q": "How do you make a custom dropdown accessible?",
                "a": "Start from the pattern: a button with aria-haspopup and aria-expanded controlling a listbox, options with role='option' and aria-selected, and a roving tabindex or aria-activedescendant. Implement the keyboard contract - Enter/Space to open, arrows to move, Home/End, type-ahead, Escape to close and return focus, Tab to leave. Click outside closes it. Test with a screen reader, because the announcements depend on the roles and on where focus lives. If a native select fits the design, use it.",
            },
            {
                "q": "What does a screen reader announce for an unlabeled input?",
                "a": "Typically just 'edit text' or 'text field' with no name, so the user knows something is there but not what to type. Placeholder text is not a reliable label: it disappears on input, often has low contrast, and some screen readers ignore it. Associate a real label with for/id, or use aria-label when the design truly cannot show a visible label - and keep a visible hint for sighted users.",
            },
            {
                "q": "Why is the WCAG contrast threshold 4.5:1?",
                "a": "It is an agreed floor for normal-size text that approximates readability for low-vision users across typical displays; 3:1 applies to large text and UI components, and 7:1 is AAA. It is a minimum, not a guarantee: font weight, size, antialiasing and ambient light still matter. Passing by rounding a ratio of 4.49 up to 4.5 is not the point - leave margin, and never encode meaning in colour alone.",
            },
            {
                "q": "How do you test accessibility in a normal sprint?",
                "a": "A three-layer routine: an automated scan in CI for regressions (missing names, contrast, landmarks), a short keyboard-only script for every new interactive flow, and one screen-reader pass for a new widget. Add axe or similar to the test suite, keep a manual checklist in the PR template, and involve a real user with a disability for high-stakes flows. The scanner catches the cheap failures; the keyboard and screen-reader passes catch the ones that matter.",
            },
        ],
        "spoken_answer": (
            "Accessibility means the interface works for people using keyboards, screen readers, "
            "zoom or different input methods. The foundation is semantic HTML, because it produces "
            "the accessibility tree - role, name, state - that assistive technology consumes. Then "
            "I make everything operable by keyboard, keep focus visible, manage focus for dialogs "
            "and dynamic content, check contrast, and provide alt text, captions and announced "
            "errors. I test with the keyboard first, then a screen reader, then zoom, then an "
            "automated scan, because scanners catch missing names and contrast but cannot judge "
            "whether alt text is meaningful or whether the focus order makes sense. Most "
            "accessibility bugs I have seen are not exotic: a div pretending to be a button, a "
            "removed focus outline, or a modal that never moved focus."
        ),
        "project_drill": [
            {
                "q": "app/coach/templates/company.html pairs <label for='company'> with <input id='company'> (lines 24-25). What does that association give a user that a nearby text label does not?",
                "a": "A programmatic name: the accessibility tree exposes 'Company name' as the input's name, the screen reader announces it on focus, and clicking the label focuses the input. A plain text label next to the field is only visual. The same pattern repeats for website, careers_url and jd_text in that template, which is why the form is usable without extra ARIA.",
            },
            {
                "q": "coach.css gives .answer-box:focus and .code-input:focus an outline (line 105). Why does that matter more than the border colour change?",
                "a": "Focus is the keyboard user's only cursor: if the visible indicator disappears, they cannot tell where typing will go. The CSS keeps a 2 px outline with an offset instead of relying on a subtle border, which is the right default. Removing outlines - or setting them to none - is a classic regression when designers find them ugly; the fix is a better focus style, not no focus style.",
            },
            {
                "q": "app/coach/templates/partials/coach_nav.html is a <nav> with 16 links and no aria-label, and there is no skip link. What is good and what is missing?",
                "a": "The nav element gives a navigation landmark, so screen-reader users can jump straight to it - that is the good part. With only one nav, an aria-label is optional, but it becomes necessary as soon as a second navigation landmark exists (for example a breadcrumb). The skip link is a separate gap: keyboard users must tab through 16 links on every page before reaching the content. A 'skip to content' link as the first focusable element is a cheap fix.",
            },
            {
                "q": "app/coach/templates/mentor_lesson.html uses h1, then h2 for numbered sections, then h3 for subsections. Why is that better than styled divs?",
                "a": "Because heading semantics create a navigable outline: screen-reader users jump by heading level, and the document structure survives without CSS. Styling a div to look like a heading gives sighted users the same look and assistive technology nothing. The template also keeps sections in a logical order, so the outline matches the reading order - which is the part a visual check cannot verify.",
            },
            {
                "q": "A grep over app/coach/templates finds no aria-* attributes at all. Is that a problem?",
                "a": "Not automatically: native elements plus label/for cover most of what those templates do, and no ARIA is better than wrong ARIA. The honest gaps are dynamic updates - the character counters in session.html and topic.html update text without a live region, so a screen-reader user may not hear them - and any custom widget would need explicit roles and states. I would add ARIA only where a native element cannot express the behaviour, and the missing live region is the first candidate.",
            },
        ],
        "exercise": (
            "Small step: run the audit unchanged. Then remove alt from the first image and add "
            "tabindex='2' to the button; predict the new findings first. Finally fix one automatic "
            "finding in the page list and re-run - which finding can you not fix without a human "
            "decision?"
        ),
        "common_errors": [
            "Using a placeholder as the only label",
            "Putting a click handler on a div instead of using a button",
            "Removing the focus outline without a replacement",
            "Writing alt='image' or alt='chart.png' instead of describing purpose",
            "Signalling errors or status with colour alone",
            "Adding aria-hidden to something that still contains focusable elements",
            "Using positive tabindex values instead of DOM order",
            "Choosing heading levels by font size",
        ],
        "modifications": [
            "Add a check that a button with an icon but no text has an aria-label, and see how the audit changes.",
            "Model a live-region requirement: flag inputs whose error message is not associated by aria-describedby.",
            "Add a focus-visibility check that fails when a stylesheet contains 'outline: none' without a :focus-visible replacement.",
            "Extend the contrast check to a table of the repo's palette tokens once you read their real values from the stylesheet.",
        ],
        "challenge": (
            "Run one coach template through a keyboard-only pass: tab through every control, open "
            "and close any overlay, submit an invalid form. Write a prioritised report with the "
            "user impact and a concrete fix for each finding, separating what an automated scan "
            "caught from what only the keyboard pass revealed."
        ),
        "interview": [
            {"q": "How would you make a custom dropdown accessible?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is the difference between automated and manual accessibility testing?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you manage focus in a modal?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "When does ARIA make things worse?", "company": "Zoho", "evidence": "COMMON PATTERN"},
            {"q": "How do you check contrast, and what do the thresholds mean?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "mob-kotlin-coroutines": {
        "depth": "full",
        "intro": (
            "In one sentence: a coroutine is a suspendable unit of work owned by a scope, so "
            "cancellation and failure propagate through a tree instead of leaking into a global "
            "pool. This topic covers suspension vs blocking, dispatchers, structured concurrency, "
            "cooperative cancellation, working code, a real leaked-request bug and the follow-ups."
        ),
        "what": (
            "Kotlin coroutines are a concurrency abstraction built on suspend functions. A suspend "
            "function can pause at a suspension point and resume later, freeing the thread it was "
            "running on instead of blocking it. A CoroutineScope owns a Job tree; launch and async "
            "create children; Dispatchers decide which thread pool executes the resumed work (Main, "
            "IO, Default); cancellation is cooperative and flows down the tree; failures flow up "
            "unless a SupervisorJob contains them. Structured concurrency is the rule that a parent "
            "does not finish until its children do, so a screen cannot leave work behind."
        ),
        "why": (
            "On Android the main thread draws frames, so blocking it for a network call freezes the "
            "UI. Launching work in a global scope fixes the freeze but creates a worse bug: the work "
            "outlives the screen, updates a dead view, and holds resources until it finishes or the "
            "process dies. Coroutines make the lifetime explicit: a scope tied to the ViewModel or "
            "the lifecycle cancels its children when the screen goes away, and finally blocks close "
            "sockets and cursors. Dispatchers keep blocking calls off Main, and cooperative "
            "cancellation means the code must check in - which is exactly where the subtle bugs live."
        ),
        "where": [
            "Network and database calls in a ViewModel or repository",
            "lifecycleScope and repeatOnLifecycle for collecting flows",
            "Parallel requests with async/await, fan-out then join",
            "Debounced search and type-ahead",
            "Compose LaunchedEffect and rememberCoroutineScope",
            "Background sync and WorkManager workers",
            "Tests with runTest and a test dispatcher",
        ],
        "how": [
            "Mark the work suspend and never block inside it: use the async HTTP or database client, or switch dispatcher around a blocking call.",
            "Pick the dispatcher for the work: Main for UI, IO for blocking IO and disk, Default for CPU-bound computation.",
            "Launch from a scope tied to the owner (viewModelScope, lifecycleScope, rememberCoroutineScope), never GlobalScope for screen work.",
            "Use withContext to switch only around the blocking section, then return to Main to update state.",
            "Keep cancellation cooperative: check isActive or call ensureActive in loops, and never catch CancellationException without rethrowing.",
            "Release resources in finally or use { } so cancellation still closes sockets, cursors and files.",
            "Handle failures deliberately: try/catch around specific calls, SupervisorJob when siblings must survive, a CoroutineExceptionHandler for fire-and-forget work.",
            "Use Flow for streams of values and collect it in a lifecycle-aware way.",
            "Bound concurrency with a Semaphore when you fan out over hundreds of items; coroutines are cheap but the backend is not.",
        ],
        "tradeoffs": [
            "launch vs async: launch returns a Job for side effects; async returns a Deferred for a value, and its exception surfaces on await.",
            "IO vs Default: IO is for blocking calls and can park many threads; Default is CPU-bound and sized to cores. Putting CPU work on IO just hides it.",
            "Structured scope vs GlobalScope: structure gives cancellation and no leaks but ties work to a lifetime; global is easy to write and impossible to reason about.",
            "Job vs SupervisorJob: a Job cancels siblings when one child fails; a supervisor contains the failure so the rest can finish.",
            "Cooperative cancellation vs thread interruption: cooperative is predictable and runs cleanup, but a coroutine that never suspends cannot be stopped.",
            "Flow vs suspend function: a suspend call returns one value; a Flow models many values over time and needs a collector with its own lifetime.",
            "Unbounded fan-out vs a semaphore: unbounded is fastest to write and can exhaust connections or memory; a semaphore trades latency for stability.",
        ],
        "architecture": [
            "scope -> Job tree: every coroutine is a child of a parent",
            "coroutine: suspend function + continuation; a suspension point saves the continuation and releases the thread",
            "dispatchers: Main (UI), IO (blocking), Default (CPU) queues resume the continuation",
            "cancellation: scope.cancel() -> children get CancellationException at the next suspension point -> finally cleanup",
            "failure: child exception cancels the parent unless supervised; the parent aggregates and rethrows",
        ],
        "worked_example": (
            "In the lesson's scheduler, audio and model downloads interleave on the IO queue while "
            "render occupies the single Main slot, so the UI makes progress between IO steps. At "
            "tick 3 the scope cancels: Cancelled is thrown into four children, render and the "
            "downloads run their finally blocks, and stubborn catches the exception, prints that it "
            "swallowed it, and yields again - it keeps running until it finishes, which is exactly "
            "the swallowed-CancellationException bug. After the cancel, Main is idle for three "
            "ticks, which is the frame budget the UI gets back. Finally, a detached generator is "
            "started outside the scope: after the screen closes it is still suspended, and only an "
            "explicit close runs its finally."
        ),
        "skeleton": """class Cancelled(Exception):
    ...

def download(name, chunks):
    try:
        for i in range(chunks):
            yield "IO"          # suspension point
    finally:
        ...                     # cleanup on cancel

def run(children, ticks, cancel_at=None):
    # TODO: dispatcher queues, one Main slot per tick
    # TODO: on cancel, throw Cancelled into every child
    # TODO: close anything left at the end
    ...

run([download("audio", 3), ...], ticks=6, cancel_at=3)
""",
        "implementation": """from collections import deque


class Cancelled(Exception):
    pass


def download(name, chunks):
    try:
        for i in range(chunks):
            print(f"{name}: chunk {i + 1}/{chunks} on IO")
            yield "IO"
    finally:
        print(f"{name}: finally, connection closed")


def render(frames):
    try:
        for i in range(frames):
            print(f"render: frame {i + 1}/{frames} on Main")
            yield "Main"
    finally:
        print("render: finally, animation cancelled")


def stubborn():
    try:
        for i in range(2):
            print(f"stubborn: step {i + 1} on IO")
            yield "IO"
    except Cancelled:
        print("stubborn: swallowed cancellation, one more step")
        yield "IO"
        print("stubborn: extra step finished")
    finally:
        print("stubborn: finally")


def run(children, ticks, cancel_at=None):
    queues = {"Main": deque(), "IO": deque(), "Default": deque()}
    for child in children:
        queues[next(child)].append(child)
    main_steps = 0
    idle_frames = 0
    for tick in range(1, ticks + 1):
        if not queues["Main"]:
            idle_frames += 1
            print(f"t{tick}: Main idle -> UI frame")
        if tick == cancel_at:
            count = sum(len(queue) for queue in queues.values())
            print(f"t{tick}: scope.cancel() -> throw Cancelled into {count} children")
            for name, queue in queues.items():
                for child in list(queue):
                    try:
                        child.throw(Cancelled)
                    except (StopIteration, Cancelled):
                        queue.remove(child)
                    else:
                        print(f"t{tick}: a child ignored cancellation and yielded again")
        for name, slots in (("Main", 1), ("IO", 2), ("Default", 1)):
            for _ in range(slots):
                if not queues[name]:
                    break
                child = queues[name].popleft()
                try:
                    dispatcher = next(child)
                except StopIteration:
                    continue
                except Cancelled:
                    continue
                if name == "Main":
                    main_steps += 1
                queues[dispatcher].append(child)
    left = sum(len(queue) for queue in queues.values())
    if left:
        print(f"timeout: closing {left} children")
        for queue in queues.values():
            for child in queue:
                child.close()
    else:
        print("scope complete: every child finished")
    print(f"Main steps: {main_steps} | idle frames: {idle_frames} of {ticks}")


print("=== structured scope with cancellation ===")
scope = [download("audio", 3), download("model", 2), render(3), stubborn()]
run(scope, ticks=6, cancel_at=3)

print("=== detached work outlives its caller ===")
detached = download("analytics", 3)
next(detached)
next(detached)
print("screen closed, but the detached job is still suspended")
detached.close()
""",
        "line_notes": [
            "Yielding a dispatcher name is the suspension point: the scheduler resumes the generator later, just as a dispatcher resumes a continuation.",
            "The generator's finally block is the cleanup path - it runs on normal completion and on cancellation, which is where sockets, cursors and files are closed.",
            "The scope keeps its children in the queues; cancel() throws into each one, so cancellation flows down the tree instead of being a flag nobody checks.",
            "A child that catches Cancelled and yields again keeps running: this is the swallowed-CancellationException bug, and the lesson prints it instead of hiding it.",
            "Main has one slot per tick, so every Main step is a frame that was not drawn; the idle counter shows the budget the UI gets back after cancellation.",
            "The detached generator is not in the scope, so closing the screen does nothing to it - only an explicit close runs its finally. That is the leak GlobalScope creates.",
        ],
        "expected_output": """=== structured scope with cancellation ===
audio: chunk 1/3 on IO
model: chunk 1/2 on IO
render: frame 1/3 on Main
stubborn: step 1 on IO
render: frame 2/3 on Main
audio: chunk 2/3 on IO
model: chunk 2/2 on IO
render: frame 3/3 on Main
stubborn: step 2 on IO
audio: chunk 3/3 on IO
t3: scope.cancel() -> throw Cancelled into 4 children
render: finally, animation cancelled
model: finally, connection closed
stubborn: swallowed cancellation, one more step
t3: a child ignored cancellation and yielded again
audio: finally, connection closed
stubborn: extra step finished
stubborn: finally
t4: Main idle -> UI frame
t5: Main idle -> UI frame
t6: Main idle -> UI frame
scope complete: every child finished
Main steps: 2 | idle frames: 3 of 6
=== detached work outlives its caller ===
analytics: chunk 1/3 on IO
analytics: chunk 2/3 on IO
screen closed, but the detached job is still suspended
analytics: finally, connection closed""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: after navigating away from a screen, its network call keeps running, updates "
            "a view that no longer exists, and the connection is not closed. Diagnose in this "
            "order: which scope launched it (GlobalScope or a scope tied to the screen?), does the "
            "job report isActive after the screen closes, is the call actually suspendable or a "
            "blocking call on Main, and is CancellationException being caught by a broad catch "
            "(Exception) and ignored? Log the coroutine context and the job state at entry and on "
            "every resume. Fix by launching from viewModelScope or lifecycleScope, wrapping only "
            "the blocking call in withContext(Dispatchers.IO), rethrowing CancellationException, "
            "and closing resources in finally or use. Add a test with runTest that cancels the "
            "scope and asserts the cleanup ran and no further state update happened."
        ),
        "followups": [
            {
                "q": "What is the difference between a coroutine and a thread?",
                "a": "A thread is an OS-scheduled stack; a coroutine is a suspendable computation with a continuation, so thousands can share a few threads and none of them blocks a thread while waiting. Coroutines are not automatically parallel: two coroutines on the same dispatcher interleave at suspension points, while true parallelism needs multiple threads or the Default dispatcher. The mental model is 'cheap tasks with explicit suspension', not 'green threads with magic'.",
            },
            {
                "q": "launch or async?",
                "a": "launch returns a Job for fire-and-forget side effects; async returns a Deferred for a result you await. The difference that bites is exceptions: a failing launch propagates immediately to the parent (and cancels it), while async holds the exception until await, so an async you never await can fail silently. Use async only when you actually need the value or want parallel fan-out with awaitAll.",
            },
            {
                "q": "Why is cancellation cooperative?",
                "a": "Cancellation sets a flag and throws CancellationException at the next suspension point; it does not interrupt a running thread. That is why a tight CPU loop that never checks isActive keeps running, and why blocking IO must be interruptible or dispatched to IO. The benefit is predictable cleanup: finally blocks run and resources close. The cost is that code must cooperate - check in loops, avoid swallowing the exception, and never treat cancellation as a normal error.",
            },
            {
                "q": "When do you use Dispatchers.IO versus Dispatchers.Default?",
                "a": "IO for blocking calls that wait - network, disk, database - because IO can park many threads and the work is mostly waiting. Default for CPU-bound work - parsing, image processing, scoring - because it is sized to the number of cores and extra threads would only contend. Putting CPU work on IO oversubscribes the CPU; doing blocking work on Default starves the CPU pool. withContext around the exact call keeps the rest on Main.",
            },
            {
                "q": "What does structured concurrency actually buy you?",
                "a": "Three things: the parent waits for its children, cancellation propagates down, and failures propagate up (unless supervised). That means no orphan work when a screen closes, no silent exceptions, and a natural place to clean up. It also makes tests deterministic: runTest knows when the tree is complete. The discipline is to keep every coroutine inside a scope that matches its lifetime - the moment work escapes to GlobalScope, the guarantees are gone.",
            },
        ],
        "spoken_answer": (
            "Coroutines are suspendable tasks owned by a scope. A suspend function can pause "
            "without blocking a thread; dispatchers decide where it resumes - Main for UI, IO for "
            "blocking calls, Default for CPU. Structured concurrency ties every child to a parent, "
            "so when a screen's scope is cancelled the work is cancelled and its finally blocks "
            "run. Cancellation is cooperative: it throws at suspension points, so loops check "
            "isActive and code must rethrow CancellationException instead of swallowing it. I "
            "choose launch for side effects and async only when I need a value, bound fan-out with "
            "a semaphore, and test cancellation with runTest. The bug I watch for is work launched "
            "in GlobalScope that outlives the screen and closes nothing."
        ),
        "project_drill": [
            {
                "q": "app/api/main.py defines access_guard as an async middleware that awaits call_next(request). Why is async the right shape there, and what would a blocking call do?",
                "a": "The middleware runs on the server's event loop for every request, so it must yield while the downstream app runs; awaiting call_next is the suspension point. A blocking call - a synchronous database query, time.sleep, a file read - would hold the loop and stall every other request, which is the Python analogue of blocking Dispatchers.Main. In Kotlin you would keep the middleware suspend and wrap only genuinely blocking work in withContext(Dispatchers.IO).",
            },
            {
                "q": "app/api/routes.py has dozens of sync endpoints and one async endpoint, harness_submit. What is the coroutine risk in that one, and how do the repo's backend lessons frame it?",
                "a": "An async endpoint runs on the event loop; if it uses the synchronous SQLAlchemy Session or any blocking client directly, it blocks the loop for everyone. app/coach/content/backend.py explains exactly this: an async def endpoint must await async work, or offload with run_in_executor/asyncio.to_thread, or be a normal def endpoint that FastAPI runs in a thread pool. In Kotlin terms: don't do blocking JDBC on Dispatchers.Main - switch to IO around it.",
            },
            {
                "q": "app/coach/content/mentor_code_ui.py models mob-kotlin-coroutines with Python generators. Which parts of structured concurrency does it capture, and which does it miss?",
                "a": "It captures suspension (yield), cleanup on cancellation (finally), a scope that owns children, and cooperative cancellation (a child can swallow the exception and keep going). It does not model real dispatchers or threads, exception aggregation from children to parent, SupervisorJob semantics, or the fact that coroutines can resume on a different thread. It is a scheduler toy, useful for reasoning about lifetimes, not a runtime.",
            },
            {
                "q": "The extended entry for mob-kotlin-coroutines says Dispatchers.IO for blocking I/O, Default for CPU work and Main for UI. Map those onto how this FastAPI repo actually runs work.",
                "a": "Sync endpoints are executed by FastAPI in a thread pool, which is the IO-like arrangement: blocking database and file work does not hold the event loop. The async middleware and the async endpoint are the Main-like case: they must not block. A CPU-heavy scoring loop - the kind in app/domain/scoring.py - should not run on the event loop at all; in Kotlin it would be Dispatchers.Default, here it is a sync endpoint or an explicit executor offload.",
            },
            {
                "q": "app/coach/content/deep_part_a.py teaches Python async/await. What transfers to Kotlin coroutines, and what genuinely differs?",
                "a": "The core transfers: cooperative concurrency, suspension instead of blocking, cancellation at await points, and the rule that blocking inside async is a bug. What differs is the runtime: Python's asyncio runs on one event loop in one thread, while Kotlin coroutines can be dispatched across thread pools and resume on a different thread, and Kotlin's structured concurrency is enforced by scopes and Job trees rather than by asyncio.gather/TaskGroup conventions. Kotlin also has supervisor semantics and Flow; Python has asyncio.TaskGroup and async generators.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then set cancel_at=2 and predict which finally "
            "blocks run. Then make stubborn cooperative (remove the except block) and compare. "
            "Finally add a third download and raise IO slots to three - which line changes first?"
        ),
        "common_errors": [
            "Launching screen work in GlobalScope",
            "Doing blocking IO or database work on Dispatchers.Main",
            "Catching CancellationException (or Exception) and not rethrowing it",
            "Forgetting finally cleanup, so sockets and cursors leak",
            "Using launch when the result is needed, then reading a side-channel variable",
            "Creating an async and never awaiting it",
            "Unbounded fan-out over hundreds of items without a semaphore",
            "Assuming a coroutine runs in parallel with another on the same dispatcher",
        ],
        "modifications": [
            "Cancel at tick 2 instead of 3 and explain the different cleanup order.",
            "Make stubborn cooperative and confirm it stops at the cancellation point.",
            "Add a supervisor-style scope where one child's failure does not cancel its siblings.",
            "Add a semaphore that limits two downloads at a time and see how the IO queue drains.",
        ],
        "challenge": (
            "Implement a scope that cancels all siblings when one child fails, aggregates every "
            "exception, waits for all cleanup blocks, and then rethrows the aggregate. Write a "
            "test that proves cleanup ran for every child."
        ),
        "interview": [
            {"q": "Coroutine vs thread - what is the difference?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "launch or async, and where do exceptions surface?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why is coroutine cancellation cooperative?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "Dispatchers.IO vs Default - give an example of each.", "company": "Swiggy", "evidence": "COMMON PATTERN"},
            {"q": "How do you test a ViewModel coroutine that cancels on screen exit?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "mob-react-native": {
        "depth": "full",
        "intro": (
            "In one sentence: React Native runs your React components on a JavaScript thread, "
            "reconciles them into native views laid out by Yoga, and hands frames to the UI thread - "
            "so the performance model is 'keep the JS thread light', not 'the browser will optimise it'. "
            "This topic covers the render pipeline, style flattening, keys, list virtualisation, "
            "working code, a real index-key bug and the follow-ups."
        ),
        "what": (
            "React Native is a framework for building native mobile UIs with React. Your component "
            "tree is evaluated in JavaScript (usually Hermes), the React reconciler produces a "
            "shadow tree, Yoga computes flexbox layout, and native views are mounted on the UI "
            "thread. JavaScript and native code communicate either through the asynchronous, "
            "batched bridge or through JSI, which exposes C++ host objects synchronously. Styles are "
            "plain objects flattened left to right; long lists are virtualised by FlatList; and the "
            "same JS thread that renders your UI also runs your business logic, which is why a heavy "
            "synchronous filter can drop frames even when the native side is idle."
        ),
        "why": (
            "One React codebase for iOS and Android with real native widgets is a strong trade: "
            "shared product logic, fast iteration, and platform look-and-feel where it matters. The "
            "cost is a performance model that differs from the web in ways that surprise people: "
            "there is no DOM to inspect, the JS thread is shared, list rows are recycled, and a "
            "layout property may be handled by Yoga rather than the platform. Most RN bugs are "
            "identity bugs (bad keys), thread bugs (JS work in a frame) or list bugs (rendering "
            "everything). Understanding the pipeline turns 'it feels janky' into a measurable "
            "question about which thread and which rows."
        ),
        "where": [
            "Cross-platform consumer apps and internal tools",
            "Long feeds, chat threads and search results that need FlatList",
            "Forms and onboarding flows with platform-specific inputs",
            "Apps that need a native module for a device API",
            "Design systems shared between mobile and web React",
        ],
        "how": [
            "Model the screen as state -> render: keep the source state minimal and derive rows, counts and errors during render.",
            "Flatten styles the way the framework does: later styles win and null/undefined values are ignored, not treated as 'unset'.",
            "Give every list item a stable key from the data (a server id), never its index when the list can reorder or delete.",
            "Use FlatList with keyExtractor, getItemLayout when rows have a fixed height, and a memoised row component so one item's change does not re-render all.",
            "Treat the JS thread as a frame budget: measure long tasks, move parsing/filtering to a native module or worklet, paginate, or show incremental results.",
            "Profile on a low-end Android device with the Perf Monitor: JS FPS and UI FPS tell you which thread is the bottleneck.",
            "Handle platform differences explicitly (shadow vs elevation, keyboard behaviour, permissions) instead of hoping one style works everywhere.",
            "Test list mutations - reorder, delete, insert - because that is where key and state bugs appear.",
        ],
        "tradeoffs": [
            "Bridge vs JSI: the bridge is simple and async but serialises and batches; JSI is synchronous and fast but native modules must be memory-safe.",
            "JS vs native implementation: JS is portable and fast to write; native is faster for heavy work but costs two platforms and a module boundary.",
            "FlatList vs ScrollView: FlatList virtualises and saves memory for long lists; ScrollView is simpler for short, heterogeneous pages and renders everything.",
            "Stable keys vs index keys: stable keys preserve identity across reorder and delete; index keys are free but attach state to position.",
            "Inline styles vs StyleSheet: inline objects are recreated every render and harder to memoise; StyleSheet registers once and is inspectable.",
            "Cross-platform reuse vs platform polish: one component is cheaper; platform-specific behaviour often needs an explicit branch.",
        ],
        "architecture": [
            "JS thread: React components, state, business logic, event handlers",
            "reconciler: element tree -> shadow tree of host components",
            "Yoga: flexbox layout over the shadow tree -> frames",
            "UI thread: mount and update native views, run native animations",
            "transport: bridge (async, batched) or JSI (synchronous C++ calls) to native modules",
        ],
        "worked_example": (
            "The lesson flattens [base, override, {gap}] where override sets padding to None: the "
            "result keeps padding 12, because null is ignored rather than removing the earlier "
            "value. Reordering three rows [a, b, c] to [c, a, b] with keyed reconciliation moves each "
            "row with its draft text - [c gamma, a alpha, b beta] - while index keys keep the "
            "instances by position and show [a alpha shows c, b beta shows a, c gamma shows b]: the "
            "drafts stay with the position, not the item. A 20-row list in a 120 px viewport with "
            "40 px rows renders only 6 rows, not 20. Finally, a 40 ms filter in a 16 ms frame budget "
            "drops two frames - memoising the row does not make the filter cheaper."
        ),
        "skeleton": """def flatten(*styles):
    # TODO: later wins, ignore None
    ...

def reconcile(previous, order, keyed=True):
    # TODO: compare keyed vs index identity
    ...

def window(items, offset, viewport, row_height, overscan=1):
    # TODO: return only the rows a FlatList would render
    ...

# TODO: print flattened styles, both reconciliations and the window
""",
        "implementation": """def flatten(*styles):
    merged = {}
    for style in styles:
        for key, value in style.items():
            if value is not None:
                merged[key] = value
    return merged


base = {"padding": 12, "flexDirection": "row", "backgroundColor": "#fff"}
override = {"padding": None, "backgroundColor": "#eee"}
print("styles:", flatten(base, override, {"gap": 8}))


def reconcile(previous, order, keyed=True):
    by_key = {row["key"]: row for row in previous}
    result = []
    for index, key in enumerate(order):
        if keyed:
            result.append(dict(by_key[key]))
        else:
            row = dict(previous[index])
            row["shows"] = key
            result.append(row)
    return result


rows = [
    {"key": "a", "draft": "alpha"},
    {"key": "b", "draft": "beta"},
    {"key": "c", "draft": "gamma"},
]
order = ["c", "a", "b"]
print("keyed   :", [(row["key"], row["draft"]) for row in reconcile(rows, order)])
print("indexed :", [(row["key"], row["draft"], row["shows"]) for row in reconcile(rows, order, keyed=False)])


def window(items, offset, viewport, row_height, overscan=1):
    first = max(0, offset // row_height - overscan)
    visible = viewport // row_height + 1
    return items[first:first + visible + 2 * overscan]


jobs = [f"job-{i:02d}" for i in range(20)]
rendered = window(jobs, offset=5 * 40, viewport=120, row_height=40)
print("FlatList window:", rendered, "| rendered", len(rendered), "of", len(jobs))


def frame_budget(tasks, budget=16):
    report = []
    for name, cost in tasks:
        slots = -(-cost // budget)
        report.append((name, cost, max(0, slots - 1)))
    return report


for name, cost, dropped in frame_budget(
    [("flatten styles", 2), ("parse 1 response", 6), ("filter 10k rows", 40), ("render 3 cards", 9)]
):
    print(f"{name:20} {cost:2} ms -> {dropped} dropped frame(s)")
""",
        "line_notes": [
            "flatten ignores None instead of deleting the key: the framework treats null and undefined as absent, so a conditional style cannot accidentally erase an earlier value.",
            "Keyed reconciliation looks up the previous row by key, so the instance - and its local state - moves with the item.",
            "Index reconciliation reuses instances by position, which is why the draft text stays at row 0 while the item shown there changes.",
            "The window calculation is what virtualisation does: visible rows plus overscan, with the offset divided by a fixed row height.",
            "getItemLayout is the production version of that division: telling the list the row height lets it skip measuring every row.",
            "The frame budget counts synchronous milliseconds per 16 ms frame: 40 ms is three slots, so two frames are dropped, and memoising the caller does not change that.",
        ],
        "expected_output": """styles: {'padding': 12, 'flexDirection': 'row', 'backgroundColor': '#eee', 'gap': 8}
keyed   : [('c', 'gamma'), ('a', 'alpha'), ('b', 'beta')]
indexed : [('a', 'alpha', 'c'), ('b', 'beta', 'a'), ('c', 'gamma', 'b')]
FlatList window: ['job-04', 'job-05', 'job-06', 'job-07', 'job-08', 'job-09'] | rendered 6 of 20
flatten styles        2 ms -> 0 dropped frame(s)
parse 1 response      6 ms -> 0 dropped frame(s)
filter 10k rows      40 ms -> 2 dropped frame(s)
render 3 cards        9 ms -> 0 dropped frame(s)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: a reorderable list shows the draft text typed in row 0 on a different item "
            "after a drag, and deleting an item clears the wrong draft. Diagnose by logging the key "
            "of each row and the instance state next to it: if the keys are indices, the reconciler "
            "keeps instances by position and the state never moves with the item. Fix by using a "
            "stable server id as keyExtractor - never the index for a list that can reorder or "
            "delete. The second classic is jank: a 10,000-row filter runs synchronously on the JS "
            "thread and drops frames. Use the Perf Monitor to see whether JS FPS or UI FPS is low; "
            "if JS, profile the long task, then paginate, debounce, memoise rows or move the work to "
            "a native module or worklet. Adding useMemo around the filter does not reduce the cost "
            "of the one run that blocks the frame."
        ),
        "followups": [
            {
                "q": "How does React Native actually render to native views?",
                "a": "React evaluates your components on the JS thread, the reconciler diffs the element tree into a shadow tree of host components, Yoga computes flexbox layout for that tree, and the UI thread mounts or updates the corresponding native views. Your component is not a DOM node and there is no HTML: <View> becomes a platform view, <Text> a native text view. That is why web CSS knowledge transfers only partly - flexbox does, selectors and the cascade do not.",
            },
            {
                "q": "What is the difference between the bridge and JSI?",
                "a": "The bridge is asynchronous and batched: calls are serialised, queued and processed on the other side, which is safe but adds latency and cannot return a value synchronously. JSI exposes C++ host objects directly to JavaScript, so a native module can be called synchronously and share memory. JSI enables faster libraries and new architectures, but native code must then be memory-safe and thread-aware. The practical rule: most app code never touches either, but performance-sensitive libraries do.",
            },
            {
                "q": "Why use FlatList instead of ScrollView for a long list?",
                "a": "ScrollView renders every child immediately: 1,000 rows means 1,000 mounted views, memory and a slow first render. FlatList virtualises - it keeps a window of visible rows plus overscan, recycles off-screen ones, and re-renders only what changed. The price is that you must provide stable keys, row height hints for fast scrolling, and rows that are cheap to render. For a short heterogeneous page, ScrollView is simpler and fine.",
            },
            {
                "q": "Why are index keys dangerous?",
                "a": "Because a key is the identity the reconciler uses to decide 'same instance or new one'. With index keys, deleting row 0 makes row 1 become index 0: its state - text input, scroll position, animation - is reused for a different item. With stable keys, the instance moves with the item and the state follows. Reorder and delete are the operations that reveal it; a list that never changes can get away with indices, but that assumption tends to expire.",
            },
            {
                "q": "How do you debug dropped frames in React Native?",
                "a": "First measure: the Perf Monitor shows JS FPS and UI FPS separately, so you know which thread is the bottleneck. If JS is low, profile the long tasks - parsing, filtering, big renders, console logs in production - and fix the biggest one; memoise rows, paginate, debounce, or move work to native. If UI is low, look at complex animations, shadows and huge images, and prefer native-driver animations. Then re-measure on a low-end device, because a flagship hides everything.",
            },
        ],
        "spoken_answer": (
            "React Native runs my React code on the JS thread, reconciles it into a shadow tree, "
            "uses Yoga for flexbox layout, and mounts native views on the UI thread. So the mental "
            "model is not 'the browser will optimise it' - it is 'keep the JS thread inside a frame "
            "budget'. I keep state minimal, flatten styles the way the framework does, give list "
            "rows stable keys, and use FlatList with getItemLayout and memoised rows for long "
            "lists. When something is janky I check JS FPS versus UI FPS before changing code: a "
            "40 ms synchronous filter drops frames no matter how many useMemo calls surround it. "
            "The bugs I have actually seen are index keys on reorderable lists and a heavy filter "
            "on the JS thread - both identity or thread problems, not styling problems."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ui.py's mob-react-native lesson resolves styles by updating a dict with every non-None value. How does that match the framework's style arrays, and why does None not unset?",
                "a": "Style arrays are flattened left to right with later values winning, and null/undefined entries are skipped - they mean 'no style here', not 'remove the earlier one'. The lesson mirrors that exactly. It matters in real code because `padding: pressed ? 8 : null` leaves the original padding untouched when not pressed; if you actually want to remove it you must supply a new value (0), not null.",
            },
            {
                "q": "app/coach/static/coach.js is imperative DOM code: querySelectorAll, addEventListener, direct node updates. What changes if the coach UI is ported to React Native?",
                "a": "The direct node manipulation has no equivalent: there is no DOM to query. Event listeners become props such as onPress, and every visual update must come from state changing and the component re-rendering. The countdown and counter code would become state plus an effect, and the beforeprint/beforeunload behaviour would need a platform-specific lifecycle hook. The mental shift is the point - RN is declarative, so imperative DOM habits are the main source of porting bugs.",
            },
            {
                "q": "The coach has 566 topics assembled in app/coach/content/__init__.py, and coach.css styles .topic-list as a simple flex column (line 60). Why does that list need FlatList on a phone but works as plain markup here?",
                "a": "The web page renders 566 rows once, and the browser handles a long document well enough on a desktop. A phone mounts native views: 566 rows at once costs memory, slows the first render, and makes scrolling janky. FlatList keeps a window of visible rows plus overscan and recycles the rest, which is exactly the window arithmetic in the lesson. The CSS stays useful as the row design; the list container is what changes.",
            },
            {
                "q": "The mob-react-native entry in app/coach/content/extended.py lists 'React Native renders HTML in a web view' as a misconception. Why does that misconception persist, and what is the accurate model?",
                "a": "It persists because RN uses React, JavaScript and CSS-like flexbox, so people assume the web stack is underneath. The accurate model is that JS describes native components: View becomes a platform view group, Text a native text view, and the styling is a subset interpreted by Yoga and the platform. There is no WebView in the render path (apps may embed one, but that is not how RN renders). The distinction explains both the native feel and the missing CSS features.",
            },
            {
                "q": "coach.css uses CSS Grid for .split (line 41). What would a React Native port need to change?",
                "a": "Yoga implements flexbox, not CSS Grid, so the two-column page split would become nested flex containers: a row with two children, the first with flex: 2 and the second with flex: 1, and a wrap or column direction under the breakpoint. The minmax(0, ...) lesson still applies as minWidth: 0 on the children. This is a good example of why 'the CSS is almost the same' is only half true in RN.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then change the list order to [b, c, a] and predict "
            "both reconciliation outputs before running. Then make the filter cost 16 ms and "
            "explain why it drops zero frames but still consumes the whole budget."
        ),
        "common_errors": [
            "Using array indices as keys on a list that reorders or deletes",
            "Rendering a long list inside ScrollView",
            "Doing heavy parsing or filtering synchronously on the JS thread",
            "Recreating style objects and row callbacks on every render, defeating memo",
            "Assuming CSS properties work exactly as on the web",
            "Testing performance only on a flagship device",
            "Forgetting that null in a style array does not remove an earlier value",
        ],
        "modifications": [
            "Add a delete action to the reconcile demo and show which row's draft survives under each key strategy.",
            "Change the FlatList viewport to 200 px and recompute the rendered window.",
            "Move the 40 ms filter into a mocked 'native module' that returns immediately and show the frame budget difference.",
            "Add a platform-specific shadow style for iOS and Android using the same flatten helper.",
        ],
        "challenge": (
            "Implement a tiny virtualised list with windowing, stable keys and row memoisation, then "
            "prove with counters that scrolling one row mounts at most two new rows instead of "
            "re-rendering the whole list."
        ),
        "interview": [
            {"q": "Walk me through what happens between setState and a native pixel changing.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does a FlatList stutter, and how do you find out which thread is slow?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Bridge or JSI - when does it matter for an app team?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "How do you share code between web React and React Native without sharing bugs?", "company": "Zoho", "evidence": "COMMON PATTERN"},
            {"q": "What would you check first when a list shows the wrong input text after reordering?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
        ],
    },
    "prof-requirement-analysis": {
        "depth": "full",
        "intro": (
            "In one sentence: requirement analysis turns a vague request into a small set of "
            "testable statements, with the unknowns written down instead of guessed. This topic "
            "covers elicitation questions, classifying requirements versus preferences and scope, "
            "acceptance criteria, working code that audits a request, a real 'done but wrong' bug "
            "and the follow-ups."
        ),
        "what": (
            "Requirement analysis is the work of making a request precise enough to build and test: "
            "who the user is, what problem is solved, what the inputs and outputs are, what happens "
            "on failure, what is out of scope, and how success is measured. Its output is not a "
            "feature name but a set of classified statements - requirement, preference, constraint, "
            "out-of-scope, open question - each with a status (disclosed, ambiguous, missing) and "
            "evidence. Testable requirements become acceptance criteria and a definition of done; "
            "preferences stay in the backlog; unknowns become questions, not silent assumptions."
        ),
        "why": (
            "Most rework comes from misunderstood scope, not from hard code. Ambiguity found before "
            "implementation costs a conversation; found after release it costs a rewrite, a "
            "disappointed stakeholder and sometimes data loss. Writing requirements as observable "
            "behaviour also improves design: if you cannot say how you would test it, you do not yet "
            "know what you are building. Recording preferences separately prevents 'nice to have' "
            "from silently becoming a hard rejection - the same discipline the repo's eligibility "
            "engine applies to job descriptions."
        ),
        "where": [
            "Feature planning and ticket writing",
            "Bug triage: expected vs actual is a requirement question",
            "API contracts and error semantics",
            "Client emails and stakeholder meetings",
            "Data extraction from job descriptions or contracts",
            "Interview scenario questions where the interviewer watches how you clarify",
        ],
        "how": [
            "Restate the request in one sentence and read it back: 'so you want X for Y, not Z'.",
            "Ask who the user is, what problem it solves, what the input and output are, and what happens when it fails.",
            "Split the text into statements and classify each as requirement, preference, constraint, out-of-scope or context.",
            "Mark each statement disclosed, ambiguous or missing, and quote the evidence - do not fill a gap with a plausible default.",
            "Turn each requirement into an acceptance criterion with a concrete example: given this input, when this happens, then this observable result.",
            "Extract numbers and flag vague words even when a number is present ('fast, ideally under 300 ms' is still two different claims).",
            "Confirm what is out of scope in writing; scope creep starts with an unrecorded 'while we are here'.",
            "Write the definition of done from the testable rows, revisit it when facts change, and keep a change log of decisions.",
        ],
        "tradeoffs": [
            "Ask now vs assume and ship: asking costs a conversation; assuming costs rework and trust.",
            "Written vs verbal: writing forces precision and creates a record; a conversation is faster and catches nuance.",
            "Detailed spec vs agile iteration: detail reduces rework but can freeze decisions too early; iteration accepts change but needs a clear current truth.",
            "Measurable vs flexible criteria: a number is testable but may be arbitrary; a qualitative goal is honest but invites disagreement.",
            "Requirement vs preference: treating a preference as mandatory blocks users; treating a requirement as optional ships the wrong thing.",
            "Prototype vs clarification: a prototype answers 'what does it look like' cheaply; it does not answer 'what happens on failure'.",
        ],
        "architecture": [
            "request (email, ticket, job description) -> restatement",
            "statement rows: text, kind (requirement/preference/scope/context), status (testable/ambiguous/needs example/excluded), evidence (numbers, vague words)",
            "acceptance criteria: Given/When/Then per testable requirement",
            "definition of done: only testable requirements; preferences and exclusions kept visible separately",
            "change log: every decision or assumption with a date and owner",
        ],
        "worked_example": (
            "The lesson parses a six-sentence request. 'Add a company filter' is a requirement but "
            "has no example, so it becomes a question. 'Must show only jobs from the selected "
            "company' is testable because 'only' is observable. 'Should update fast, ideally under "
            "300 ms for 10,000 jobs' is a preference with both a vague word and a number: the number "
            "is evidence, not a resolution of 'fast'. Pagination at 25 per page is testable. The URL "
            "remember is an optional preference, and saved searches are explicitly excluded. The "
            "result: 2 of 6 statements are testable as written, with 2 open questions - which is a "
            "much more honest starting point than 'search feature, done'."
        ),
        "skeleton": """def classify(sentence):
    # TODO: out_of_scope / preference / requirement / context
    ...

def vague_words(sentence):
    # TODO: flag words like fast, soon, better even next to a number
    ...

def analyze(request):
    # TODO: one row per sentence with kind and status
    ...

def open_questions(rows):
    # TODO: one question per ambiguous or needs-example row
    ...

def definition_of_done(rows):
    # TODO: only testable requirements
    ...
""",
        "implementation": """import re

REQUIRED = ("must", "shall", "required", "has to", "needs to")
PREFERRED = ("should", "ideally", "nice to have", "preferred", "if possible")
OUT_OF_SCOPE = ("out of scope", "not included", "won't", "will not")
VAGUE = ("fast", "soon", "user-friendly", "intuitive", "robust", "scalable", "etc", "as needed", "some", "better", "many")
OBSERVABLE = ("only", "never", "always", "within", "per page", "returns", "shows")


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\\s+|\\n+", text) if s.strip()]


def classify(sentence):
    low = sentence.lower()
    if any(hint in low for hint in OUT_OF_SCOPE):
        return "out_of_scope"
    if any(hint in low for hint in PREFERRED):
        return "preference"
    if any(hint in low for hint in REQUIRED) or low.split(" ")[0] in {"add", "show", "support", "remember"}:
        return "requirement"
    return "context"


def numbers(sentence):
    return re.findall(r"\\d[\\d,]*\\s*(?:ms|seconds?|minutes?|jobs?|items?|rows?|per page|%)", sentence.lower())


def vague_words(sentence):
    low = sentence.lower()
    return sorted({word for word in VAGUE if re.search(r"\\b" + re.escape(word) + r"\\b", low)})


def analyze(request):
    rows = []
    for sentence in sentences(request):
        kind = classify(sentence)
        found = numbers(sentence)
        vague = vague_words(sentence)
        low = sentence.lower()
        if kind == "out_of_scope":
            status = "excluded"
        elif vague:
            status = "ambiguous"
        elif kind == "requirement" and (found or any(word in low for word in OBSERVABLE)):
            status = "testable"
        elif kind == "requirement":
            status = "needs example"
        elif kind == "preference":
            status = "optional"
        else:
            status = kind
        rows.append({"text": sentence, "kind": kind, "status": status, "numbers": found, "vague": vague})
    return rows


def open_questions(rows):
    questions = []
    for row in rows:
        if row["status"] == "ambiguous":
            questions.append(f"What exactly does {', '.join(row['vague'])} mean in {row['text']!r}? Give a number.")
        elif row["status"] == "needs example":
            questions.append(f"What is one concrete example that proves {row['text']!r}?")
    return questions


def definition_of_done(rows):
    return [row["text"] for row in rows if row["status"] == "testable"]


request = \"\"\"Add a company filter to the jobs page.
It must show only jobs from the selected company.
The list should update fast, ideally under 300 ms for 10,000 jobs.
Results must be paginated, 25 per page.
Nice to have: remember the filter in the URL.
Out of scope: saved searches.
\"\"\"

rows = analyze(request)
print("--- classified ---")
for index, row in enumerate(rows, 1):
    extra = ""
    if row["numbers"]:
        extra += " numbers=" + ",".join(row["numbers"])
    if row["vague"]:
        extra += " vague=" + ",".join(row["vague"])
    print(f"[{index}] {row['kind']:12} {row['status']:12} {row['text']}{extra}")

print("--- open questions ---")
for question in open_questions(rows):
    print("-", question)

print("--- definition of done ---")
for criterion in definition_of_done(rows):
    print("+", criterion)
print(f"{len(definition_of_done(rows))} of {len(rows)} statements are testable as written")
""",
        "line_notes": [
            "Classification is keyword-based, so it is a first pass, not an oracle: a human confirms the kind and owns the decision.",
            "Vague words are flagged even when a number is present: 'fast, ideally under 300 ms' is a wish and a measurable target in one sentence, and they may disagree.",
            "Numbers are extracted as evidence, not as a decision: a number without a unit or a condition is still ambiguous.",
            "'needs example' is the honest middle state: the sentence may be perfectly clear to its author and untestable to everyone else.",
            "Out-of-scope rows are excluded from the definition of done but must stay visible - deleting them is how scope silently expands later.",
            "The definition of done counts only testable requirements; preferences remain backlog items and are not allowed to block release.",
        ],
        "expected_output": """--- classified ---
[1] requirement  needs example Add a company filter to the jobs page.
[2] requirement  testable     It must show only jobs from the selected company.
[3] preference   ambiguous    The list should update fast, ideally under 300 ms for 10,000 jobs. numbers=300 ms,10,000 jobs vague=fast
[4] requirement  testable     Results must be paginated, 25 per page. numbers=25 per page
[5] preference   optional     Nice to have: remember the filter in the URL.
[6] out_of_scope excluded     Out of scope: saved searches.
--- open questions ---
- What is one concrete example that proves 'Add a company filter to the jobs page.'?
- What exactly does fast mean in 'The list should update fast, ideally under 300 ms for 10,000 jobs.'? Give a number.
--- definition of done ---
+ It must show only jobs from the selected company.
+ Results must be paginated, 25 per page.
2 of 6 statements are testable as written""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Symptom: the team marks the feature done, the demo passes, and the stakeholder says "
            "'that is not what I asked for'. Diagnose by diffing the built behaviour against the "
            "original words, sentence by sentence: which statement was ambiguous, which assumption "
            "was made silently, and was a preference treated as a requirement (or the reverse)? "
            "Check whether acceptance criteria existed at all and whether anyone confirmed what was "
            "out of scope. The fix is process, not blame: write the restatement, add one concrete "
            "example per requirement, mark unknowns as questions, and get written sign-off on the "
            "definition of done. The repo's requirements.py applies the same principle to job "
            "descriptions - a missing CGPA is recorded as not_disclosed, never invented."
        ),
        "followups": [
            {
                "q": "How do you handle conflicting requirements?",
                "a": "Make the conflict explicit and hand it to the person who owns the trade-off: 'requirement A says always show the filter, requirement B says never show it on mobile - which wins, or is it conditional?'. Record the decision, the reason and the date. If no owner is available, choose the reversible option and write the assumption down. Never resolve a conflict silently inside the code, because then the decision is invisible and will be re-litigated.",
            },
            {
                "q": "What makes a requirement testable?",
                "a": "An observable outcome with a concrete input: given a specific state, when an action happens, then a result that can be seen or measured. 'Search must be fast' is not testable; 'for 10,000 jobs, filtering by company returns the first page within 300 ms on the reference device' is. Testability also forces you to name the boundary and the failure case: empty query, no matches, invalid company, network error. If you cannot write the check, you do not yet know the requirement.",
            },
            {
                "q": "How do you distinguish a must from a should from a nice-to-have?",
                "a": "By consequence and commitment. A must is a condition of correctness or a contractual promise: without it the feature is wrong or the user is blocked. A should is a strong preference that can be traded against cost or a conflicting requirement. Nice-to-have is upside with no commitment. The classification matters because it decides what blocks release: treating a preference as a must delays delivery, treating a must as optional ships a broken feature. When in doubt, ask what happens if it is missing.",
            },
            {
                "q": "What do you do when the user cannot answer a question?",
                "a": "Do not fill the gap with a guess presented as fact. Options: build the smallest reversible version and show it, use existing data to propose a default and label it an assumption, or write the question into the definition of done with an owner and an expiry date. Re-confirm before the assumption hardens into behaviour. The repo's Field status is the model: disclosed, ambiguous or not_disclosed - never invented.",
            },
            {
                "q": "How do requirements change during implementation?",
                "a": "They always do; the question is whether the change is visible. Keep a change log: what changed, why, who decided, and what it invalidates (tests, estimates, docs). Re-run the classification when new facts arrive, and re-confirm the definition of done. If the change is a preference, it goes to the backlog; if it is a requirement, the acceptance criteria and tests change together. Silent scope creep is the expensive version of the same thing.",
            },
        ],
        "spoken_answer": (
            "Requirement analysis is turning a request into something buildable and testable. I "
            "restate it first, then ask who the user is, what problem it solves, what the inputs and "
            "outputs are, what happens on failure, what is out of scope and how we will know it is "
            "done. I split the text into statements and classify them as requirement, preference, "
            "constraint or excluded, and mark each one disclosed, ambiguous or missing with evidence. "
            "Vague words get flagged even next to a number - 'fast, ideally under 300 ms' is two "
            "claims. Testable requirements become given-when-then criteria; unknowns become open "
            "questions, not assumptions. Most rework comes from misunderstood scope, so I would "
            "rather spend a conversation now than a rewrite later."
        ),
        "project_drill": [
            {
                "q": "app/domain/requirements.py models every extracted fact as a Field with value, status (disclosed/not_disclosed/ambiguous) and evidence (lines 103-117). Why is that better than a default value?",
                "a": "Because a default is indistinguishable from a real fact once it is stored. A missing CGPA recorded as not_disclosed can be surfaced as an open question and will not silently reject a candidate; a guessed 7.0 would. Evidence keeps the decision auditable: a reviewer can see which sentence produced the value. It is the same discipline as the lesson's statement rows - status and evidence, not a plausible fill.",
            },
            {
                "q": "split_required_preferred puts '3+ years preferred' in the preferred bucket (lines 85-100), and eligibility.py reports preference mismatches as soft notes. What would go wrong if preferred text were treated as required?",
                "a": "The candidate would be rejected for something the employer did not demand - a hard filter where the listing only expressed a wish. The repo's eligibility docstring is explicit: a missing fact is never a pass, and an employer restriction is never silently relaxed, but preference mismatches are notes, not legal ineligibility. The same distinction in a product spec decides whether a release is blocked by a nice-to-have.",
            },
            {
                "q": "The module docstring of requirements.py says the extractor is deterministic regex and phrase rules, and an LLM may add to it but never override it. Why that constraint?",
                "a": "Deterministic rules are testable, inspectable and reproducible: the same description gives the same fields, and a failing case can be debugged to a pattern. An LLM is useful for coverage but nondeterministic and prone to inventing a value; letting it override would make the disclosed/ambiguous contract untrustworthy. The constraint is a requirement decision - 'never invent' - enforced by architecture, which is exactly what good requirement analysis produces.",
            },
            {
                "q": "tests/test_requirements.py has test_preferred_experience_does_not_become_required: '3+ years preferred' must leave min_experience_years at 0 for a fresher-friendly role. What does that test protect?",
                "a": "It protects the classification boundary between preference and requirement - the exact boundary the lesson audits. Without it, a later regex change could promote a preference into a filter and reject freshers, and nothing would fail until users complained. A test is the acceptance criterion made executable: the requirement 'preferred must not become required' is only real when it is checked on every change.",
            },
            {
                "q": "eligibility.py returns ELIGIBLE, POTENTIALLY ELIGIBLE - VERIFY, NOT ELIGIBLE or INSUFFICIENT INFORMATION (lines 3-10). How does that mirror the lesson's open questions?",
                "a": "It refuses to collapse unknown into pass or fail. An ambiguous criterion produces VERIFY, and no usable description produces INSUFFICIENT INFORMATION - the code equivalent of writing an open question instead of guessing. That is the professional-skill point: a status that admits uncertainty is more useful than a confident wrong answer, in an eligibility engine and in a requirements review alike.",
            },
        ],
        "exercise": (
            "Small step: run the code unchanged. Then rewrite sentence 3 as one measurable "
            "requirement and re-run - does the vague flag disappear? Add a sentence that conflicts "
            "with sentence 2 and decide how the classifier should represent the conflict."
        ),
        "common_errors": [
            "Treating a feature name as a requirement ('add search')",
            "Never writing the failure cases: empty, invalid, too large, offline",
            "Forgetting to confirm what is out of scope",
            "Guessing a missing value instead of marking it unknown",
            "Acceptance criteria that cannot be observed ('works well')",
            "Treating a preference as a hard requirement (or the reverse)",
            "Not recording decisions, so the same debate returns next sprint",
        ],
        "modifications": [
            "Generate Given/When/Then lines for testable rows and print them.",
            "Add conflict detection when a must and a should mention the same object.",
            "Add an 'assumption' kind with an owner and an expiry date.",
            "Run the analyzer on a real job description and compare its rows with requirements.py's Fields.",
        ],
        "challenge": (
            "Take one real job description paragraph and produce five testable requirements, "
            "three open questions, a must/should split and an explicit out-of-scope list. Then "
            "write the first acceptance test for two of the requirements."
        ),
        "interview": [
            {"q": "A stakeholder gives you one vague sentence - what do you ask first?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you decide whether something is a must or a nice-to-have?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle a missing requirement during implementation?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "What does 'done' mean for a feature with ambiguous acceptance criteria?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Tell me about a time requirements changed mid-project.", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
}
