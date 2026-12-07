"""Generative AI curriculum and interview questions.

This is the track most likely to be probed in the candidate's target
roles, so the answers are written to survive follow-up questions.
"""

from __future__ import annotations

from typing import Any

from app.coach.content.python import Q, T


def topic(**kw: Any) -> dict[str, Any]:
    return T(**kw) | {"track": "generative_ai"}


TOPICS: list[dict[str, Any]] = [
    topic(
        slug="genai-llm-fundamentals",
        title="LLM fundamentals",
        level="beginner",
        summary="A large language model predicts the next token, and that simple objective produces useful language behaviour at scale.",
        explanation="An LLM is a neural network trained on large text corpora to predict the next token "
        "given previous tokens. Training happens in stages: pre-training on raw text, then instruction "
        "tuning and preference optimisation to make it follow requests. The model has no database and no "
        "memory beyond the context you send. It produces plausible continuations, which is why it can be "
        "fluent and wrong at the same time.",
        key_points=[
            "Next-token prediction is the core training objective.",
            "Pre-training, instruction tuning and alignment are separate stages.",
            "The model only knows what is in its weights plus the current context.",
            "Fluency is not evidence of factual correctness.",
        ],
        misconceptions=[
            "Thinking the model looks things up on the internet by default.",
            "Believing a larger model is always more factual.",
            "Assuming the model remembers previous chats unless the app sends history.",
        ],
        expectations=[
            "Explain next-token prediction without anthropomorphising.",
            "Separate model capability from retrieval and tooling.",
        ],
        real_world=[
            "A chatbot that answers from a knowledge base uses retrieval plus an LLM, not the LLM's memory.",
            "Support assistants ground answers in policy documents.",
        ],
    ),
    topic(
        slug="genai-transformers",
        title="Transformer architecture",
        level="intermediate",
        summary="Transformers process a sequence with attention, enabling parallel training and long-range dependencies.",
        explanation="A transformer block contains multi-head self-attention, a feed-forward network, "
        "residual connections and layer normalisation. Self-attention lets every token attend to every "
        "other token, so dependencies do not have to travel step by step as in an RNN. Positional "
        "encodings supply order information. Encoder-only models suit classification and embeddings; "
        "decoder-only models suit generation; encoder-decoder models suit translation and summarisation.",
        key_points=[
            "Attention mixes information across positions.",
            "Multiple heads learn different relationships.",
            "Residuals and normalisation stabilise deep stacks.",
            "Decoder-only models generate one token at a time with causal masking.",
        ],
        misconceptions=[
            "Saying attention is the same as understanding.",
            "Believing transformers have infinite context.",
            "Confusing parameters with training data size.",
        ],
        expectations=[
            "Describe a block and the role of attention.",
            "Know why decoder-only models dominate chat.",
        ],
        real_world=[
            "BGE or nomic embeddings come from encoder-style models.",
            "Llama and Qwen are decoder-only generative models.",
        ],
    ),
    topic(
        slug="genai-attention",
        title="Attention mechanism",
        level="advanced",
        summary="Attention computes a weighted sum of values, where weights come from query-key similarity.",
        explanation="Each token produces a query, key and value vector. The query is compared with all "
        "keys by dot product, scaled by the square root of the key dimension, softmaxed into weights, "
        "and used to combine the values. Multi-head attention runs several of these in parallel. Causal "
        "masking prevents a decoder from attending to future tokens during training. The cost grows "
        "quadratically with sequence length, which motivates efficient attention variants.",
        key_points=[
            "Q, K, V projections; softmax(QKᵀ/√d)V.",
            "Scaling keeps gradients stable.",
            "Causal masks preserve autoregressive training.",
            "Quadratic cost drives chunking and context limits.",
        ],
        misconceptions=[
            "Thinking attention weights are a faithful explanation of model reasoning.",
            "Forgetting the causal mask in decoder training.",
            "Assuming longer context is free.",
        ],
        expectations=[
            "Write the attention formula and explain each term.",
            "Connect quadratic cost to chunk size decisions.",
        ],
        real_world=[
            "Long-document QA needs chunking because attention cost grows quadratically.",
            "KV caching speeds up generation by reusing past keys and values.",
        ],
    ),
    topic(
        slug="genai-tokenization",
        title="Tokenization",
        level="beginner",
        summary="Tokenizers split text into subword units that the model can index.",
        explanation="Models do not see characters or words; they see token IDs. Byte-pair encoding and "
        "similar algorithms build a vocabulary of frequent subwords. Common words are one token; rare "
        "words and code identifiers split into several. Token counts determine cost, latency and context "
        "usage. Different models use different tokenizers, so the same text can have different token "
        "counts.",
        key_points=[
            "Tokens are subword units, not words.",
            "Token count drives context limits and cost.",
            "Non-English text and code often use more tokens.",
            "Always measure with the tokenizer of the target model.",
        ],
        misconceptions=[
            "Equating tokens with words.",
            "Assuming a character count is a safe context estimate.",
            "Thinking tokenization is model-independent.",
        ],
        expectations=[
            "Estimate token usage and explain why it matters.",
            "Know how truncation can silently drop content.",
        ],
        real_world=[
            "A 4,000-token context may be only ~2,500 English words.",
            "Chunk sizes are set in tokens, not characters.",
        ],
    ),
    topic(
        slug="genai-embeddings",
        title="Embeddings and similarity",
        level="beginner",
        summary="Embeddings map text to vectors so semantic similarity becomes geometric distance.",
        explanation="An embedding model converts text into a fixed-length vector. Texts with similar "
        "meaning land close together. Cosine similarity measures the angle between vectors and is common "
        "for normalized embeddings; dot product and Euclidean distance are alternatives. Embedding models "
        "have a maximum input length and are trained for specific domains and languages. The same model "
        "must be used for documents and queries.",
        key_points=[
            "Embeddings capture semantic similarity, not exact keywords.",
            "Cosine similarity = dot product of normalized vectors.",
            "Use the same model for indexing and querying.",
            "Embedding dimension affects storage and search cost.",
        ],
        misconceptions=[
            "Mixing embeddings from two different models.",
            "Assuming cosine similarity is a probability.",
            "Embedding a 10-page document as one vector and expecting precise retrieval.",
        ],
        expectations=[
            "Explain the geometry and the retrieval use case.",
            "Know the operational constraints.",
        ],
        real_world=[
            "Storing chunk embeddings in a vector index for semantic search.",
            "Deduplicating near-identical documents.",
        ],
    ),
    topic(
        slug="genai-prompt-engineering",
        title="Prompt engineering",
        level="beginner",
        summary="A good prompt specifies the role, task, context, constraints and output format.",
        explanation="Prompts are instructions plus data. Clear task definition, explicit constraints, "
        "few-shot examples, delimiters and an output schema improve reliability. Put stable instructions "
        "first and untrusted retrieved text clearly delimited. Ask for citations or abstention when "
        "evidence is missing. Prompt engineering is not a substitute for retrieval, validation or "
        "evaluation.",
        key_points=[
            "Role, task, context, constraints, format.",
            "Delimit untrusted input to reduce prompt injection.",
            "Few-shot examples demonstrate format and reasoning style.",
            "Ask for 'I don't know' when context is insufficient.",
        ],
        misconceptions=[
            "Believing a magic phrase guarantees correctness.",
            "Putting retrieved text before the instructions.",
            "Relying on the prompt to enforce a JSON schema without validation.",
        ],
        expectations=[
            "Write a structured prompt for a stated task.",
            "Explain how to defend against prompt injection.",
        ],
        real_world=[
            "A RAG prompt that requires citing chunk IDs.",
            "A JSON extraction prompt validated by Pydantic afterwards.",
        ],
    ),
    topic(
        slug="genai-context-window",
        title="Context windows",
        level="intermediate",
        summary="The context window is the maximum number of tokens the model can condition on at once.",
        explanation="Everything the model can use — system prompt, conversation history, retrieved "
        "documents and the answer — must fit in the context window. Larger windows help but increase "
        "latency and cost, and models can lose information in the middle ('lost in the middle'). "
        "Strategies include summarising history, selecting top-k chunks, and iterative retrieval.",
        key_points=[
            "Context includes input and output tokens.",
            "Bigger context is not always better; position matters.",
            "Summarise or trim conversation history.",
            "Reserve tokens for the answer.",
        ],
        misconceptions=[
            "Assuming a 128k window means the model uses all of it equally well.",
            "Forgetting that output tokens consume the same budget.",
            "Stuffing every document into the prompt.",
        ],
        expectations=[
            "Budget tokens across prompt, context and answer.",
            "Explain why retrieval selection matters even with long contexts.",
        ],
        real_world=[
            "Top-5 reranked chunks instead of the whole PDF.",
            "Rolling summaries for long chat sessions.",
        ],
    ),
    topic(
        slug="genai-hallucination",
        title="Hallucinations",
        level="intermediate",
        summary="A hallucination is a fluent but unsupported or false statement.",
        explanation="LLMs optimise plausibility, not truth. Hallucinations arise from missing knowledge, "
        "ambiguous prompts, distribution shift and pressure to answer. Mitigations: retrieve grounding "
        "context, instruct the model to abstain, require citations, validate structured outputs, and "
        "evaluate against a labelled set. No mitigation removes the risk entirely, so high-stakes "
        "outputs need human review.",
        key_points=[
            "Grounding in retrieved evidence reduces but does not eliminate hallucination.",
            "Citations make claims checkable.",
            "Abstention must be an allowed outcome.",
            "Evaluate factuality separately from fluency.",
        ],
        misconceptions=[
            "Thinking a temperature of 0 removes hallucinations.",
            "Believing a confident tone indicates correctness.",
            "Assuming RAG guarantees truth.",
        ],
        expectations=[
            "Name causes and layered mitigations.",
            "Propose a concrete evaluation for factuality.",
        ],
        real_world=[
            "A policy assistant that says 'not found in the provided documents'.",
            "Citation checks that reject answers with unsupported claims.",
        ],
    ),
    topic(
        slug="genai-temperature-sampling",
        title="Temperature and sampling",
        level="beginner",
        summary="Sampling parameters control how random the next-token choice is.",
        explanation="Temperature scales logits before softmax: low temperature sharpens the distribution "
        "(more deterministic), high temperature flattens it (more diverse). Top-p (nucleus) sampling "
        "restricts choices to the smallest set with cumulative probability p. Top-k restricts to the k "
        "most likely tokens. Temperature 0 is greedy and still not fully reproducible across hardware. "
        "Use low randomness for extraction and code, higher for brainstorming.",
        key_points=[
            "Temperature controls randomness, not correctness.",
            "Top-p and top-k truncate the candidate set.",
            "Low temperature for structured extraction; higher for ideation.",
            "Determinism is not guaranteed even at temperature 0.",
        ],
        misconceptions=[
            "Saying temperature 0 makes the model truthful.",
            "Changing temperature to fix a retrieval problem.",
            "Assuming top-p and temperature are the same control.",
        ],
        expectations=[
            "Choose settings from the task.",
            "Explain the difference between temperature and top-p.",
        ],
        real_world=[
            "Temperature 0 for JSON extraction; 0.7 for marketing copy.",
            "Multiple samples for self-consistency.",
        ],
    ),
    topic(
        slug="genai-fine-tuning-vs-rag",
        title="Fine-tuning vs RAG",
        level="intermediate",
        summary="RAG adds knowledge at inference time; fine-tuning changes model behaviour or style.",
        explanation="RAG retrieves external documents and puts them in the context, so knowledge can be "
        "updated without retraining and answers can cite sources. Fine-tuning adjusts weights on "
        "examples, which is good for format, tone and task-specific behaviour, but it is a poor way to "
        "store frequently changing facts. They are complementary: fine-tune the behaviour, retrieve the "
        "knowledge. Fine-tuning also needs quality data, compute and evaluation.",
        key_points=[
            "RAG for fresh, source-grounded knowledge.",
            "Fine-tuning for style, format and narrow task behaviour.",
            "RAG is cheaper to update and easier to audit.",
            "Fine-tuning does not guarantee factual recall.",
        ],
        misconceptions=[
            "Fine-tuning to memorise a document corpus.",
            "Thinking RAG and fine-tuning are mutually exclusive.",
            "Underestimating the data work for fine-tuning.",
        ],
        expectations=[
            "Choose the right tool from the requirement.",
            "Explain cost, freshness and auditability trade-offs.",
        ],
        real_world=[
            "A company policy bot uses RAG because policies change monthly.",
            "A support bot is fine-tuned for a strict house style.",
        ],
    ),
    topic(
        slug="genai-rag-architecture",
        title="RAG architecture",
        level="intermediate",
        summary="RAG retrieves relevant context, then conditions an LLM on it to answer.",
        explanation="The ingestion path loads documents, splits them into chunks, embeds the chunks and "
        "stores vectors plus metadata. The query path embeds the question, retrieves candidates, "
        "optionally reranks them, builds a prompt with the selected context, calls the LLM, and returns "
        "an answer with sources. Evaluation and monitoring close the loop. Failures can come from "
        "ingestion, chunking, retrieval, ranking, prompting or generation, so each stage needs its own "
        "check.",
        key_points=[
            "Two paths: offline ingestion and online query.",
            "Retrieval quality bounds answer quality.",
            "Metadata enables filtering and citations.",
            "Evaluate stages separately, not only end-to-end.",
        ],
        misconceptions=[
            "Thinking RAG is just 'put a PDF in a prompt'.",
            "Blaming the LLM when retrieval returned the wrong chunks.",
            "Skipping reranking and evaluation.",
        ],
        expectations=[
            "Draw the pipeline and name each component.",
            "Diagnose which stage caused a bad answer.",
        ],
        real_world=[
            "Jolly Mady Knowledge AI: ingestion, chunking, embeddings, retrieval, grounded answering.",
            "Document Q&A over PDFs with source citations.",
        ],
    ),
    topic(
        slug="genai-chunking",
        title="Chunking strategies",
        level="intermediate",
        summary="Chunking decides the retrieval unit, balancing context completeness against precision.",
        explanation="Fixed-size chunking is simple but can cut sentences. Recursive character splitting "
        "respects paragraph and sentence boundaries. Semantic chunking groups by embedding similarity. "
        "Structure-aware chunking uses headings, tables and code blocks. Overlap preserves cross-boundary "
        "context at the cost of duplication. Chunk size should match the question granularity: small "
        "chunks retrieve precisely but may lack context; large chunks carry context but dilute relevance.",
        key_points=[
            "Chunk size and overlap are tunable parameters.",
            "Respect document structure where possible.",
            "Store source and position metadata for citations.",
            "Evaluate retrieval, not just answer fluency.",
        ],
        misconceptions=[
            "Using one global chunk size for every document type.",
            "Assuming more overlap is always better.",
            "Ignoring tables and headings, which lose meaning when split blindly.",
        ],
        expectations=[
            "Justify a chunking strategy for a document type.",
            "Explain the precision-context trade-off.",
        ],
        real_world=[
            "Code documentation chunked by heading with parent-child context.",
            "PDFs with tables extracted separately from prose.",
        ],
    ),
    topic(
        slug="genai-vector-databases",
        title="Vector databases and indexes",
        level="intermediate",
        summary="A vector index finds nearest neighbours without comparing every vector.",
        explanation="Vector stores persist embeddings and metadata and support similarity search. Exact "
        "search is a full scan; approximate nearest neighbour indexes such as HNSW or IVF trade a little "
        "recall for large speed gains. Metadata filters narrow the search space. Choices include FAISS "
        "(library), Chroma (embedded), pgvector (PostgreSQL extension) and managed services. The index "
        "must be rebuilt or updated as documents change.",
        key_points=[
            "ANN indexes trade recall for speed.",
            "Metadata filtering is often as important as vector similarity.",
            "Normalisation must match the distance metric.",
            "Plan for incremental updates and deletions.",
        ],
        misconceptions=[
            "Thinking a vector DB understands meaning better than the embedding model.",
            "Ignoring recall when using ANN.",
            "Forgetting to update embeddings when documents change.",
        ],
        expectations=[
            "Choose a store for the scale and deployment context.",
            "Explain ANN trade-offs and filtering.",
        ],
        real_world=[
            "Chroma for a local prototype; pgvector when Postgres is already in use.",
            "FAISS for an offline experiment.",
        ],
    ),
    topic(
        slug="genai-semantic-search",
        title="Semantic search and hybrid retrieval",
        level="intermediate",
        summary="Semantic search matches meaning; keyword search matches exact terms; hybrid combines both.",
        explanation="Dense retrieval embeds queries and documents, so it finds paraphrases but can miss "
        "rare identifiers. BM25 keyword search excels at exact names, codes and acronyms. Hybrid "
        "retrieval merges both result lists, often with reciprocal rank fusion, and then reranks. This "
        "is usually stronger than either method alone, especially for technical documents with product "
        "codes and natural-language questions.",
        key_points=[
            "Dense retrieval: meaning; sparse retrieval: exact terms.",
            "RRF merges rankings without score calibration.",
            "Hybrid helps with codes, names and acronyms.",
            "Reranking improves the top of the list.",
        ],
        misconceptions=[
            "Assuming embeddings replace keyword search entirely.",
            "Merging raw scores from different retrievers without normalisation.",
            "Skipping evaluation when adding a retriever.",
        ],
        expectations=[
            "Explain when keyword search beats embeddings.",
            "Describe a fusion strategy.",
        ],
        real_world=[
            "A knowledge base with error codes and natural-language questions.",
            "Product search combining brand names with intent.",
        ],
    ),
    topic(
        slug="genai-reranking",
        title="Reranking",
        level="advanced",
        summary="A reranker rescores a shortlist with a more expensive, more accurate model.",
        explanation="First-stage retrieval optimises speed over a large corpus. A cross-encoder reranker "
        "reads the query and each candidate together, producing a relevance score that is much more "
        "accurate than independent embeddings. Rerank the top 20–50 and keep the top 3–8 for the prompt. "
        "Latency and cost rise, so reranking is a precision tool, not a first-stage replacement.",
        key_points=[
            "Two-stage retrieval: recall first, precision second.",
            "Cross-encoders score query-document pairs jointly.",
            "Rerank a shortlist, not the whole corpus.",
            "Measure latency impact.",
        ],
        misconceptions=[
            "Reranking everything and expecting low latency.",
            "Using a reranker to fix a corpus that lacks the answer.",
            "Assuming a better reranker compensates for bad chunking.",
        ],
        expectations=[
            "Explain the recall-precision division of labour.",
            "Choose shortlist and final-k sizes.",
        ],
        real_world=[
            "Retrieve 30 chunks by embedding, rerank to 5 for the answer.",
            "Cross-encoder models such as bge-reranker.",
        ],
    ),
    topic(
        slug="genai-rag-evaluation",
        title="RAG evaluation",
        level="advanced",
        summary="Evaluate retrieval and generation separately, with both automated metrics and human review.",
        explanation="Retrieval metrics: recall@k, precision@k, mean reciprocal rank and nDCG against "
        "labelled relevant chunks. Generation metrics: faithfulness (is the answer supported by the "
        "context?), answer relevance and completeness. Frameworks such as RAGAS formalise some of these "
        "with an LLM as judge, but judges need calibration against human labels. Build a small golden "
        "set of questions, contexts and expected answers, and track regressions.",
        key_points=[
            "Retrieval and generation need separate metrics.",
            "Faithfulness checks grounding, not just plausibility.",
            "A golden set is more valuable than a large unlabelled set.",
            "LLM judges must be validated against humans.",
        ],
        misconceptions=[
            "Evaluating only the final answer's fluency.",
            "Trusting an LLM judge without calibration.",
            "Changing chunking and prompting at once, then guessing what helped.",
        ],
        expectations=[
            "Define retrieval and generation metrics.",
            "Describe a minimal, honest evaluation plan.",
        ],
        real_world=[
            "A 50-question golden set with expected source chunks.",
            "Regression testing after changing the embedding model.",
        ],
    ),
    topic(
        slug="genai-langchain",
        title="LangChain",
        level="intermediate",
        summary="LangChain provides composable abstractions for models, prompts, retrievers and chains.",
        explanation="LangChain wraps providers behind common interfaces (chat models, embeddings, vector "
        "stores), offers prompt templates, output parsers and runnables that compose with pipes. It "
        "speeds up prototyping and provider switching. The trade-off is abstraction depth: debugging can "
        "require understanding what a chain does under the hood, and version changes can break "
        "integrations. For small, stable pipelines, direct SDK calls are often simpler.",
        key_points=[
            "Common interfaces for models, embeddings and stores.",
            "Runnables compose with `|` and support streaming and async.",
            "Prompt templates and output parsers reduce boilerplate.",
            "Know what happens underneath; do not treat it as magic.",
        ],
        misconceptions=[
            "Thinking LangChain is required to build RAG.",
            "Assuming abstractions remove the need to understand prompts and retrieval.",
            "Using an agent when a deterministic chain is enough.",
        ],
        expectations=[
            "Explain what problem it solves and its cost.",
            "Describe a chain you actually built.",
        ],
        real_world=[
            "A retrieval chain with a prompt template and a citation parser.",
            "Switching from one LLM provider to another behind one interface.",
        ],
    ),
    topic(
        slug="genai-agents-tools",
        title="Agents and tool calling",
        level="advanced",
        summary="An agent lets a model choose tools and iterate toward a goal, rather than following one fixed chain.",
        explanation="Tool calling gives the model a schema of available functions. The model returns a "
        "structured tool request, the application executes it, and the result is fed back into the "
        "conversation. An agent loop repeats until the task is done or a budget is hit. Agents add "
        "flexibility but also latency, cost and failure modes such as loops and unsafe actions. Bound "
        "the loop, validate arguments and require approval for side effects.",
        key_points=[
            "The model chooses; the application executes.",
            "Tool schemas must be narrow and validated.",
            "Set iteration and cost budgets.",
            "Human approval for irreversible actions.",
        ],
        misconceptions=[
            "Thinking the model runs code by itself.",
            "Giving an agent broad filesystem or shell access without guardrails.",
            "Assuming agents are more reliable than a deterministic workflow.",
        ],
        expectations=[
            "Explain the loop and its risks.",
            "Know when a fixed chain is better.",
        ],
        real_world=[
            "A research agent that calls search and summarise tools.",
            "An application agent that drafts but requires human approval to submit.",
        ],
    ),
    topic(
        slug="genai-structured-outputs",
        title="Structured outputs and validation",
        level="intermediate",
        summary="Ask for a schema and validate it; never trust free text to be well-formed JSON.",
        explanation="Structured output can be requested through prompt instructions, JSON mode, or "
        "schema-constrained decoding. Even then, validate with Pydantic, handle missing fields, and "
        "retry with the validation error. Keep schemas small and explicit. For extraction tasks, include "
        "an 'unknown' option so the model is not forced to invent values.",
        key_points=[
            "Schema-first prompts, then runtime validation.",
            "Retry with the validation error, with a retry cap.",
            "Allow null or unknown for missing facts.",
            "Log invalid outputs to improve prompts.",
        ],
        misconceptions=[
            "Parsing model output with `json.loads` and no error handling.",
            "Assuming JSON mode guarantees semantic correctness.",
            "Making the schema so large the model ignores parts of it.",
        ],
        expectations=[
            "Design a schema and validation flow.",
            "Explain retry and failure behaviour.",
        ],
        real_world=[
            "Extracting job requirements into a typed object.",
            "Generating quiz questions with a validated schema.",
        ],
    ),
    topic(
        slug="genai-function-calling",
        title="Function calling",
        level="intermediate",
        summary="Function calling lets the model request a typed function with arguments instead of free text.",
        explanation="You describe functions with names, descriptions and JSON schemas. The model decides "
        "whether to call one and returns the arguments. Your code validates and executes the function, "
        "then returns the result. This is the foundation of tool use. Security boundaries matter: the "
        "model must not be able to invoke arbitrary code, and arguments must be checked against allowed "
        "values.",
        key_points=[
            "Schema describes the tool; application executes it.",
            "Validate arguments before execution.",
            "Return compact, structured results.",
            "Limit which tools are available per task.",
        ],
        misconceptions=[
            "Thinking the model executes the function.",
            "Trusting model-supplied arguments as safe.",
            "Exposing a generic 'run_sql' tool with no restrictions.",
        ],
        expectations=[
            "Describe the request-response loop.",
            "Name the security checks.",
        ],
        real_world=[
            "A weather tool, a database lookup tool, a calendar tool.",
            "A SQL tool restricted to a read-only view.",
        ],
    ),
    topic(
        slug="genai-deployment",
        title="Deploying AI applications",
        level="advanced",
        summary="Production AI needs latency budgets, cost controls, fallbacks, caching and monitoring.",
        explanation="Serving an LLM app means managing tokens, timeouts, retries, rate limits and "
        "provider failures. Stream responses for perceived speed. Cache embeddings and repeated answers. "
        "Log prompts and responses with privacy controls. Evaluate quality continuously and pin model "
        "versions. Have a degraded path when the model is unavailable, and never let an LLM failure take "
        "down the whole application.",
        key_points=[
            "Set timeouts, retries with backoff, and fallbacks.",
            "Stream output and cache where safe.",
            "Monitor latency, cost, errors and quality.",
            "Pin model versions and re-evaluate on upgrades.",
        ],
        misconceptions=[
            "Assuming the provider is always available.",
            "Logging full prompts with personal data.",
            "Upgrading models silently without regression tests.",
        ],
        expectations=[
            "Describe a production request path.",
            "Name the main operational risks.",
        ],
        real_world=[
            "A FastAPI service with a timeout and a deterministic fallback answer.",
            "Embedding cache keyed by content hash.",
        ],
    ),
]


QUESTIONS: list[dict[str, Any]] = [
    Q(
        "genai-what-is-rag",
        "genai-rag-architecture",
        "What is RAG, and when would you not use it?",
        "beginner",
        "RAG retrieves relevant documents and gives them to the LLM as context, so answers are grounded "
        "in your data. I would not use it when the task needs no external knowledge, or when retrieval "
        "cannot find reliable evidence.",
        "RAG stands for Retrieval-Augmented Generation. At ingestion I load documents, split them into "
        "chunks, embed them and store the vectors with metadata. At query time I embed the question, "
        "retrieve the most similar chunks, optionally rerank them, and put them in the prompt so the "
        "model answers from that context and can cite sources. It is useful when knowledge changes "
        "often, must be access-controlled, or must be traceable. I would not use it for tasks that are "
        "purely generative or structural, such as rewriting or classification with no external facts. "
        "It is also a poor fit when the corpus is tiny enough to fit in the prompt, or when no reliable "
        "source exists, because retrieval would just add noise and false confidence.",
        "RAG separates parametric knowledge (weights) from non-parametric knowledge (an index), which "
        "improves freshness and auditability without retraining. The architecture is a retrieval system "
        "with an LLM as the reader. Quality is bounded by retrieval recall: if the right chunk is not "
        "retrieved, the generator cannot be faithful. That is why I evaluate recall@k and reranking "
        "separately from answer quality. RAG is not a hallucination cure; it reduces unsupported claims "
        "when the prompt requires abstention and citations. Alternatives include fine-tuning for "
        "behaviour, long-context prompting for small stable corpora, and tool calls for live structured "
        "data.",
        "Whether you understand the pipeline and its limits, not just the acronym.",
        ["retrieval", "chunks", "embeddings", "grounding", "citations", "freshness", "limits"],
        ["retrieval", "grounding", "chunks"],
        ["RAG eliminates hallucinations", "RAG is fine-tuning"],
        [
            "Describing RAG as training the model on documents.",
            "Claiming RAG always improves accuracy.",
        ],
        "Policy documents change monthly: RAG lets me update the index without retraining. A fixed style rewrite does not need retrieval.",
        ["Where does RAG most often fail?", "How would you evaluate it?"],
    ),
    Q(
        "genai-embeddings-similarity",
        "genai-embeddings",
        "What is an embedding, and how does cosine similarity work?",
        "beginner",
        "An embedding is a vector representation of text. Cosine similarity measures the angle between "
        "two vectors, so similar directions mean similar meaning.",
        "An embedding model maps text to a fixed-length numeric vector, such as 384 or 768 dimensions. "
        "It is trained so that semantically similar texts are close in that space. Cosine similarity is "
        "the dot product divided by the product of the magnitudes, which equals the cosine of the angle "
        "between them. It ranges from -1 to 1 and ignores magnitude, so it works well for normalized "
        "vectors. In a vector store I embed the query with the same model used for the documents and "
        "retrieve the top-k nearest neighbours. I must not mix embeddings from different models, because "
        "their spaces are unrelated.",
        "Cosine similarity is equivalent to the dot product when vectors are L2-normalised, which is why "
        "many stores normalise on write. Euclidean distance relates monotonically to cosine for unit "
        "vectors, so the choice is mostly about the index configuration. The embedding model has a "
        "maximum token length; anything longer is truncated, which is one reason chunking matters. "
        "Retrieval quality depends on domain and language match: a general model may underperform on "
        "code or legal text. Dimensionality affects storage and ANN speed. Similarity is not relevance: "
        "a chunk can be close in embedding space and still not answer the question, which is why "
        "reranking and evaluation are necessary.",
        "Whether you understand the geometry and the operational constraints.",
        ["vector", "semantic", "cosine", "angle", "normalise", "same model"],
        ["vector", "cosine", "same model"],
        ["cosine is a probability", "embedding captures exact keywords"],
        [
            "Mixing models or forgetting normalisation.",
            "Saying cosine similarity gives a percentage confidence.",
        ],
        "embed('reset my password') is close to embed('how do I change my password'), even with different words.",
        ["Why not embed a whole PDF as one vector?", "What is the difference between dot product and cosine?"],
    ),
    Q(
        "genai-chunking-strategy",
        "genai-chunking",
        "How would you choose a chunk size and overlap for a document Q&A system?",
        "intermediate",
        "Match the chunk to the question granularity, respect document structure, and tune with retrieval "
        "evaluation. Start around a few hundred tokens with modest overlap, then measure.",
        "I start from the documents and the questions, not a fixed number. If users ask about specific "
        "facts, smaller chunks retrieve more precisely; if they ask for explanations that span sections, "
        "larger chunks or parent-child retrieval work better. I respect structure: split on headings, "
        "paragraphs and sentence boundaries rather than cutting mid-sentence. A typical starting point "
        "is 300–600 tokens with 10–20% overlap, but I treat that as a hypothesis. I store source, page "
        "and heading metadata for citations and filtering. Then I build a small golden set and compare "
        "recall@k and answer faithfulness across chunking configurations.",
        "Chunking defines the retrieval unit and therefore the ceiling on answer quality. Fixed-size "
        "splitting is cheap but destroys semantic boundaries; recursive splitting preserves them; "
        "semantic chunking uses embedding shifts but is expensive and less predictable. Overlap reduces "
        "boundary loss but duplicates content, inflating the index and creating near-duplicate results "
        "that waste context. Parent-child retrieval decouples the retrieval unit from the generation "
        "unit: retrieve a small child chunk, then expand to its parent section. For tables and code, "
        "structure-aware extraction is essential, because a table split into rows loses its header "
        "context. The honest answer is that chunk size is an empirical parameter evaluated against real "
        "questions.",
        "Whether you treat chunking as a measurable design decision rather than a guessed constant.",
        ["granularity", "structure", "overlap", "metadata", "recall", "parent-child"],
        ["granularity", "structure", "measure"],
        ["one size fits all", "bigger is always better"],
        [
            "Giving a single magic number with no evaluation.",
            "Ignoring tables and headings.",
        ],
        "FAQ: 200-token chunks. Policy manual: 500 tokens with heading metadata and parent expansion.",
        ["What is parent-child retrieval?", "How does overlap affect cost?"],
    ),
    Q(
        "genai-hallucination-mitigation",
        "genai-hallucination",
        "How do you reduce hallucinations in a RAG system?",
        "intermediate",
        "Ground the answer in retrieved context, instruct the model to abstain when evidence is missing, "
        "require citations, validate outputs, and evaluate faithfulness with a golden set.",
        "I use layers rather than one trick. Retrieval must actually find the evidence, so I measure "
        "recall and add reranking. The prompt explicitly says to answer only from the provided context, "
        "cite chunk IDs, and say 'not found in the documents' when the context is insufficient. I keep "
        "retrieved text clearly delimited and treat it as untrusted to reduce prompt injection. After "
        "generation, I check that citations point to real chunks and, for structured outputs, validate "
        "with Pydantic. Finally I evaluate faithfulness on a labelled set and review failures. For "
        "high-stakes answers, a human approves before the answer is used.",
        "Hallucination is a property of the generation process, so no prompt eliminates it. The strongest "
        "lever is evidence coverage: if the correct chunk is absent, abstention is the only honest "
        "behaviour. Citation verification can be automated by checking that each claim's cited chunk "
        "contains supporting text, often with an entailment model or a second LLM judge calibrated "
        "against humans. Temperature reduction makes output more repeatable but not more true. "
        "Fine-tuning on 'I don't know' examples can help behaviour, but it does not add knowledge. The "
        "system design should make unsupported answers cheap to detect and expensive to ship.",
        "Whether you propose layered mitigations and measure them instead of promising zero errors.",
        ["grounding", "abstain", "citation", "validation", "faithfulness", "human review"],
        ["grounding", "citation", "abstain"],
        ["temperature 0 fixes it", "RAG guarantees truth"],
        [
            "Claiming a prompt can eliminate hallucinations.",
            "Ignoring retrieval failure as a cause.",
        ],
        "Prompt: 'Use only the context. If absent, reply NOT_FOUND. Cite [chunk_id].' Then verify citations.",
        ["How would you automatically check a citation?", "What if the corpus itself is wrong?"],
    ),
    Q(
        "genai-temperature",
        "genai-temperature-sampling",
        "What does temperature do, and what setting would you use for JSON extraction?",
        "beginner",
        "Temperature controls randomness. Low temperature makes the model more deterministic, so I would "
        "use a low value for JSON extraction.",
        "Temperature scales the logits before the softmax. A low value sharpens the distribution toward "
        "the most likely token, which gives more consistent output; a high value flattens it and "
        "increases diversity. For extraction I want consistency, so I use temperature 0 or close to it, "
        "along with a strict schema and runtime validation. Temperature 0 is greedy decoding, but it is "
        "still not guaranteed to be identical across hardware or model versions. For brainstorming I "
        "would raise it, and for factual answering I keep it low and rely on retrieval rather than "
        "randomness.",
        "Temperature is one of several sampling controls. Top-p restricts the candidate set to the "
        "smallest cumulative probability mass p; top-k keeps the k most likely tokens. Temperature "
        "changes the shape of the distribution, while top-p and top-k truncate it. Very low temperature "
        "can make a model repeat itself or become brittle, and very high temperature increases "
        "incoherence. Determinism also depends on batching and floating-point non-determinism. For "
        "structured extraction, constrained decoding or JSON mode plus Pydantic validation is more "
        "reliable than temperature alone.",
        "Whether you connect sampling settings to task requirements.",
        ["randomness", "logits", "softmax", "low temperature", "deterministic", "validation"],
        ["randomness", "low", "validation"],
        ["temperature controls truthfulness", "temperature 0 is always reproducible"],
        [
            "Saying temperature affects factual accuracy directly.",
            "Using high temperature for structured extraction.",
        ],
        "Extraction: temperature 0, JSON schema, Pydantic validate, retry on error. Ideation: temperature 0.8.",
        ["What is top-p?", "Why is temperature 0 not fully deterministic?"],
    ),
    Q(
        "genai-hybrid-retrieval",
        "genai-semantic-search",
        "Why would you combine keyword search with vector search?",
        "intermediate",
        "Vector search finds paraphrases but can miss exact identifiers. Keyword search finds exact terms "
        "but misses synonyms. Combining them covers both and usually improves recall.",
        "Dense retrieval embeds the query and documents, so it handles paraphrases and natural-language "
        "questions well. But it can miss rare product codes, error numbers, names and acronyms, because "
        "those tokens are weakly represented or split by the tokenizer. BM25 keyword search is strong on "
        "exact matches and rare terms. Hybrid retrieval runs both, merges the ranked lists, often with "
        "reciprocal rank fusion, and then reranks the shortlist. For technical documentation and "
        "support content, this is usually more robust than either alone. I would verify with retrieval "
        "evaluation on queries that contain both natural language and exact identifiers.",
        "The two retrievers have different failure modes, which is why fusion helps. RRF combines ranks "
        "rather than raw scores, avoiding the calibration problem between incomparable score scales: "
        "score = Σ 1/(k + rank). Weighted score fusion is possible but needs normalisation and tuning. "
        "A cross-encoder reranker then reads query and chunk jointly and fixes many first-stage errors. "
        "The cost is latency: two retrievals plus reranking. I would measure recall@k for each component "
        "and for the fusion, and check that the added latency is justified by the quality gain.",
        "Whether you know each retriever's blind spots and can justify the extra complexity.",
        ["dense", "bm25", "exact terms", "synonyms", "fusion", "rrf", "rerank"],
        ["keyword", "vector", "exact", "fusion"],
        ["vectors replace keywords", "hybrid is always better"],
        [
            "Claiming embeddings handle every query well.",
            "Merging raw scores without normalisation.",
        ],
        "Query: 'HTTP 429 rate limit handling'. BM25 catches 429; embeddings catch 'too many requests'.",
        ["What is reciprocal rank fusion?", "How would you measure the gain?"],
    ),
    Q(
        "genai-reranking",
        "genai-reranking",
        "What is reranking and why not just retrieve more chunks?",
        "advanced",
        "Reranking rescores a shortlist with a stronger model that reads query and document together. "
        "Retrieving more chunks adds noise and context cost; reranking improves precision.",
        "First-stage retrieval has to be fast over the whole corpus, so it uses approximate nearest "
        "neighbours or BM25 and optimises recall. A reranker is a cross-encoder: it takes the query and "
        "a candidate chunk as a single input and outputs a relevance score, so it can model interactions "
        "that independent embeddings cannot. I retrieve 20–50 candidates, rerank them, and pass the top "
        "3–8 to the LLM. Retrieving more chunks without reranking just fills the context with "
        "near-misses, which increases cost and can distract the model. The trade-off is latency, so I "
        "measure the quality gain against the added milliseconds.",
        "Bi-encoders embed query and document separately, which allows precomputation and fast ANN "
        "search but loses token-level interaction. Cross-encoders attend over both inputs jointly and are "
        "much more accurate but cannot precompute, so they only work on a shortlist. This is the classic "
        "recall-then-precision architecture. Reranker quality depends on domain and language, and a "
        "general reranker may not help on code. I would evaluate nDCG@k or MRR with and without "
        "reranking, and watch the end-to-end answer faithfulness, not just the retrieval score.",
        "Whether you understand the two-stage retrieval trade-off and can measure it.",
        ["cross-encoder", "shortlist", "precision", "latency", "recall", "two-stage"],
        ["rerank", "shortlist", "precision"],
        ["retrieve everything", "reranking is the same as embeddings"],
        [
            "Reranking the entire corpus.",
            "Assuming a reranker fixes missing evidence.",
        ],
        "Retrieve top 30 by embedding, rerank with a cross-encoder, pass top 5 to the LLM.",
        ["What metric would you use?", "When is reranking not worth it?"],
    ),
    Q(
        "genai-rag-evaluation",
        "genai-rag-evaluation",
        "How do you evaluate a RAG system?",
        "advanced",
        "Evaluate retrieval and generation separately. Use recall@k and MRR for retrieval, and "
        "faithfulness, relevance and completeness for answers, against a golden set.",
        "I build a small golden set of real questions with the relevant source chunks and a reference "
        "answer. For retrieval I measure recall@k, precision@k, MRR and nDCG, because if the right chunk "
        "is not retrieved the generator cannot be faithful. For generation I check faithfulness — is "
        "every claim supported by the retrieved context — plus answer relevance and completeness. I also "
        "track citation validity. I run these as regression tests whenever I change chunking, the "
        "embedding model, the reranker or the prompt. LLM-as-judge can scale the evaluation, but I "
        "calibrate it against a human-labelled subset and report agreement. End-to-end user feedback is "
        "useful but too sparse to be the only signal.",
        "The separation matters because a bad answer has multiple possible causes. Retrieval failure "
        "means the index, chunking or query encoding is wrong. Generation failure with good context "
        "means the prompt, model or decoding is wrong. Evaluating only the final answer conflates them. "
        "Faithfulness can be measured with entailment or a judge, but both have error rates; a small "
        "human-labelled set anchors them. I would also test adversarial cases: unanswerable questions, "
        "ambiguous queries, and questions whose answer spans chunks. Metrics should be reported with "
        "the dataset size and the judge version, because otherwise they are not comparable over time.",
        "Whether you can separate failure modes and build a regression harness.",
        ["golden set", "recall@k", "faithfulness", "relevance", "judge", "regression"],
        ["retrieval", "faithfulness", "golden"],
        ["just eyeball answers", "one overall score is enough"],
        [
            "Evaluating only fluency.",
            "Using an uncalibrated LLM judge as ground truth.",
        ],
        "50 questions, expected chunk IDs, reference answers; report recall@5 and faithfulness with judge agreement.",
        ["How would you test unanswerable questions?", "What causes retrieval failure?"],
    ),
    Q(
        "genai-langchain-role",
        "genai-langchain",
        "What does LangChain do, and what is the downside of using it?",
        "intermediate",
        "LangChain provides common interfaces and composable building blocks for LLM apps, which speeds up "
        "prototyping. The downside is abstraction and debugging complexity.",
        "LangChain gives me provider-agnostic interfaces for chat models, embeddings and vector stores, "
        "plus prompt templates, output parsers, retrievers and runnables that compose with a pipe. That "
        "means I can prototype a RAG chain quickly and swap a provider without rewriting everything. The "
        "cost is that the abstraction can hide what is actually sent to the model, which makes debugging "
        "harder, and APIs change between versions. For a small, stable pipeline I might use the provider "
        "SDK directly and keep full control. I decide based on how much provider switching and "
        "composition I actually need, not on popularity.",
        "The value is standardisation, not intelligence. A chain is still just prompts, retrieval and "
        "parsing; LangChain does not make retrieval better or answers more truthful. Runnables support "
        "streaming, async and batching, which is genuinely useful. But every abstraction adds a layer "
        "between the code and the model call, so I want tracing (for example LangSmith or my own logs) "
        "and the ability to inspect the final prompt. Version pinning matters because integrations move "
        "quickly. My rule is to use the smallest abstraction that removes real duplication.",
        "Whether you can use a framework critically rather than treating it as a requirement.",
        ["interfaces", "composition", "provider", "abstraction", "debugging", "versioning"],
        ["interfaces", "composition", "debugging"],
        ["LangChain is required for RAG", "it makes answers accurate"],
        [
            "Saying LangChain is necessary for RAG.",
            "Being unable to explain what a chain does underneath.",
        ],
        "A retrieval chain: retriever | prompt | llm | output parser, with the final prompt logged for debugging.",
        ["When would you skip LangChain?", "How do you inspect the final prompt?"],
    ),
    Q(
        "genai-agent-vs-chain",
        "genai-agents-tools",
        "When would you use an agent instead of a fixed chain?",
        "advanced",
        "Use an agent when the steps cannot be known in advance and the model must choose tools. Use a "
        "fixed chain when the workflow is predictable, because it is cheaper and easier to test.",
        "A fixed chain is a known sequence: retrieve, prompt, parse. It is deterministic, cheap and "
        "easy to test. An agent is a loop where the model chooses which tool to call next based on the "
        "result, which helps for open-ended tasks like research or multi-step troubleshooting. The cost "
        "is latency, token spend and unpredictable failure modes: loops, wrong tool selection and unsafe "
        "actions. I would use an agent only when the path genuinely varies, and then bound the loop, "
        "validate tool arguments, restrict the tool set and require approval for side effects. Many "
        "'agent' use cases are better served by a workflow with one or two branching points.",
        "The distinction is control flow ownership. In a chain, the developer owns the graph; in an "
        "agent, the model chooses edges at runtime. Reliability engineering changes accordingly: chains "
        "need unit tests per step, agents need trajectory evaluation, step budgets and guardrails. Tool "
        "schemas should be narrow and typed; a generic shell or SQL tool is a security boundary, not a "
        "convenience. Observability must record each tool call and observation. For a job application "
        "agent, drafting can be autonomous but submission should require human approval, because the "
        "action is irreversible and externally visible.",
        "Whether you can resist agent hype and choose the simpler reliable design.",
        ["fixed chain", "tool choice", "loop", "latency", "guardrails", "approval"],
        ["fixed", "agent", "guardrails"],
        ["agents are always better", "agents are autonomous and safe"],
        [
            "Using an agent for a deterministic three-step pipeline.",
            "Giving an agent unrestricted tool access.",
        ],
        "RAG Q&A: fixed chain. 'Find, compare and book' with changing steps: bounded agent with approval.",
        ["How do you evaluate an agent?", "What would you log?"],
    ),
]
