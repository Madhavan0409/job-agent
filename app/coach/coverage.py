"""Coverage of the AI Engineer roadmap against authored curriculum topics.

The roadmap is the contract: every item is either matched to a real topic
(evidence: the topic slug is shown) or listed as planned. Matching is
conservative and auditable; it never marks an item covered just because the
topic sounds vaguely related.
"""

from __future__ import annotations

import re
from typing import Any

ROADMAP: dict[str, list[str]] = {
    "1. Python and software engineering": [
        "Python fundamentals", "OOP", "Data structures and algorithms",
        "Exception handling", "File handling", "Async programming", "Type hints",
        "Decorators and generators", "Virtual environments", "Package management",
        "Logging and debugging", "Unit testing", "Integration testing",
        "Git and GitHub", "Clean code", "Design patterns",
    ],
    "2. Mathematics and statistics": [
        "Linear algebra", "Vectors", "Matrices", "Matrix multiplication",
        "Probability", "Conditional probability", "Bayes theorem",
        "Descriptive statistics", "Inferential statistics", "Hypothesis testing",
        "Distributions", "Calculus", "Gradient descent", "Optimization",
    ],
    "3. Data science and data engineering": [
        "NumPy", "Pandas", "Matplotlib", "Seaborn", "Data cleaning",
        "Data preprocessing", "EDA", "Feature engineering", "SQL",
        "Database design", "ETL", "Data validation", "Data visualization",
    ],
    "4. Machine learning": [
        "Supervised learning", "Unsupervised learning", "Classification",
        "Regression", "Clustering", "Decision trees", "Random forests", "XGBoost",
        "SVM", "KNN", "Naive Bayes", "Linear regression", "Logistic regression",
        "Cross-validation", "Hyperparameter tuning", "Feature selection",
        "Model evaluation", "Overfitting", "Bias and variance", "Scikit-learn",
    ],
    "5. Deep learning": [
        "Neural networks", "Perceptron", "Activation functions", "Forward propagation",
        "Backpropagation", "Loss functions", "Optimizers", "CNN", "RNN", "LSTM",
        "GRU", "Transformers", "Attention", "PyTorch", "TensorFlow", "GPU training",
    ],
    "6. NLP": [
        "Text preprocessing", "Tokenization", "Stemming", "Lemmatization",
        "Stop-word removal", "Bag of Words", "TF-IDF", "Word embeddings",
        "Word2Vec", "GloVe", "NER", "Sentiment analysis", "Text classification",
        "Language modelling", "Hugging Face Transformers",
    ],
    "7. Generative AI and LLMs": [
        "Generative AI", "LLM architecture", "Transformer architecture",
        "Encoder and decoder", "Self-attention", "Context windows",
        "Temperature and sampling", "Prompt engineering", "System prompts",
        "Few-shot prompting", "Structured output", "JSON mode", "Function calling",
        "Tool calling", "LLM APIs", "OpenAI-compatible APIs", "Gemini API",
        "Groq API", "Ollama", "Hugging Face", "Open-source LLMs", "Quantization",
        "Model selection", "Model evaluation",
    ],
    "8. Advanced RAG": [
        "RAG", "Document loading", "PDF processing", "Text extraction",
        "Text chunking", "Chunk overlap", "Metadata extraction", "Embeddings",
        "Vector databases", "Semantic search", "Keyword search", "BM25",
        "Hybrid search", "Reranking", "Query rewriting", "Query expansion",
        "Contextual retrieval", "Parent-child retrieval", "Multi-query retrieval",
        "Metadata filtering", "Similarity search", "Reciprocal Rank Fusion",
        "Retrieval evaluation", "RAG evaluation", "Hallucination reduction",
        "Citation generation", "LangChain", "LlamaIndex", "FAISS", "ChromaDB",
        "Qdrant", "pgvector",
    ],
    "9. Model fine-tuning": [
        "Transfer learning", "Fine-tuning", "Dataset preparation",
        "Instruction tuning", "Supervised fine-tuning", "LoRA", "QLoRA", "PEFT",
        "Quantization", "Training evaluation", "Model deployment",
        "Hugging Face Trainer",
    ],
    "10. Agentic AI": [
        "AI agents", "Agent architecture", "Reasoning and planning",
        "Tool calling", "Function execution", "Memory management",
        "Short-term memory", "Long-term memory", "Agent workflows",
        "Multi-agent systems", "Task decomposition", "Reflection",
        "Planning and execution", "Human-in-the-loop", "State management",
        "Workflow orchestration", "LangGraph", "CrewAI", "AutoGen", "MCP",
        "Agent evaluation", "Agent security",
    ],
    "11. Multimodal AI": [
        "Text generation", "Image understanding", "Image generation",
        "Vision-language models", "Audio understanding", "Speech recognition",
        "Text-to-speech", "Video understanding", "OCR", "Document intelligence",
        "Multimodal embeddings", "CLIP", "Whisper", "Vision APIs",
    ],
    "12. Computer vision": [
        "Image processing", "Image classification", "Object detection",
        "Image segmentation", "Face detection", "OCR", "OpenCV", "YOLO",
        "CNN architectures", "Vision Transformers", "Image augmentation",
        "Model evaluation",
    ],
    "13. Speech and audio": [
        "Speech-to-text", "Text-to-speech", "Voice activity detection",
        "Speaker recognition", "Audio classification", "Audio transcription",
        "Speech synthesis", "Whisper", "Real-time voice pipelines",
        "Audio embeddings",
    ],
    "14. Reinforcement learning": [
        "Agent and environment", "States and actions", "Rewards", "Policies",
        "Value functions", "Q-learning", "Deep Q-networks", "Policy gradients",
        "Actor-critic", "PPO", "Reward modelling", "RLHF",
    ],
    "15. AI backend development": [
        "FastAPI", "REST APIs", "HTTP methods", "Pydantic", "Authentication",
        "Authorization", "JWT", "OAuth", "Middleware", "WebSockets",
        "Streaming responses", "Background tasks", "Async endpoints",
        "Rate limiting", "Caching", "API documentation", "Error handling",
        "Database integration",
    ],
    "16. Databases and storage": [
        "SQL", "PostgreSQL", "SQLite", "MongoDB", "Redis", "Normalization",
        "Indexing", "Query optimization", "Transactions", "Database migrations",
        "Vector databases", "Object storage", "Backup and recovery",
    ],
    "17. Frontend development": [
        "HTML", "CSS", "JavaScript", "TypeScript", "React", "Components",
        "Hooks", "State management", "API integration", "Authentication UI",
        "File uploads", "Chat interfaces", "Streaming interfaces",
        "Responsive design",
    ],
    "18. MLOps and LLMOps": [
        "Model deployment", "Model serving", "Experiment tracking", "MLflow",
        "DVC", "Model versioning", "Data versioning", "Docker", "Docker Compose",
        "CI/CD", "GitHub Actions", "Model monitoring", "Logging",
        "Performance monitoring", "Drift detection", "LLM observability",
        "Prompt versioning", "Evaluation pipelines", "Cost monitoring",
        "Latency optimization", "A/B testing",
    ],
    "19. Cloud and infrastructure": [
        "Linux", "Command-line tools", "Networking", "Docker",
        "Kubernetes fundamentals", "AWS", "Azure", "Google Cloud",
        "Cloud storage", "Cloud databases", "Server deployment",
        "Environment variables", "Secrets management", "Reverse proxies",
        "Load balancing", "Serverless", "Cloud monitoring",
    ],
    "20. AI security": [
        "Prompt injection", "Jailbreaking", "Data leakage", "PII protection",
        "Input validation", "Output validation", "Secure API keys",
        "Authentication", "Authorization", "Rate limiting", "SQL injection",
        "XSS", "Access control", "Secure tool execution", "Guardrails",
        "Responsible AI", "Bias and fairness", "Privacy protection",
    ],
    "21. AI evaluation and optimization": [
        "Model accuracy", "Precision", "Recall", "F1", "ROC-AUC", "BLEU",
        "ROUGE", "Semantic similarity", "Retrieval precision", "Retrieval recall",
        "Faithfulness", "Answer relevance", "Hallucination evaluation",
        "Human evaluation", "LLM-as-a-judge", "Latency measurement",
        "Token usage", "Cost optimization", "Benchmarking",
    ],
    "22. Advanced and emerging": [
        "Small language models", "Mixture of Experts", "Graph RAG",
        "Knowledge graphs", "Long-context models", "Reasoning models",
        "AI coding agents", "Computer-use agents", "Autonomous workflows",
        "Federated learning", "Edge AI", "On-device AI",
        "Synthetic data generation", "AI observability", "Model compression",
        "Distributed inference",
    ],
    "23. Practical projects": [
        "Spam email classifier", "House price prediction", "Customer churn prediction",
        "Sentiment analysis application", "Resume parser", "PDF question-answering system",
        "AI chatbot with conversation memory", "RAG document assistant", "SQL AI assistant",
        "Resume screening system", "Customer support chatbot", "AI-powered data analyst",
        "Meeting transcription and summarization", "Semantic search engine",
        "Multi-agent research assistant", "AI coding assistant",
        "Autonomous job application assistant", "Enterprise knowledge management platform",
        "Multimodal document intelligence system", "Real-time voice assistant",
        "Graph RAG knowledge assistant", "Production-ready AI SaaS platform",
    ],
    "24. Professional skills": [
        "Problem-solving", "System design", "AI architecture design", "Debugging",
        "Technical documentation", "Communication", "Team collaboration",
        "Code reviews", "Software testing", "Requirement analysis",
        "Research and experimentation",
    ],
}

ROADMAP_ALIASES: dict[str, str] = {
    # Clearly covered by a named topic, but the words differ.
    "System design": "sd-requirements",
    "Software testing": "test-pyramid",
    "Problem-solving": "prof-research",
    "Debugging": "prof-research",
    "Technical documentation": "prof-communication",
    "Team collaboration": "prof-communication",
    "F1": "ml-evaluation-metrics",
    "ROC-AUC": "ml-evaluation-metrics",
    "BLEU": "nlp-evaluation",
    "ROUGE": "nlp-evaluation",
    "Answer relevance": "genai-rag-evaluation",
    "Retrieval recall": "genai-rag-evaluation",
    "Faithfulness": "genai-rag-evaluation",
    "Token usage": "ag-cost-latency",
    "Cost optimization": "ag-cost-latency",
    "Benchmarking": "dl-evaluation",
    "Linear algebra": "math-matrices",
    "Inferential statistics": "math-hypothesis",
    "Python fundamentals": "python-data-types",
    "Data structures and algorithms": "dsa-arrays",
    "Logging and debugging": "ops-logging",
    "Matplotlib": "ds-eda",
    "Seaborn": "ds-eda",
    "Data visualization": "ds-eda",
    "JSON mode": "genai-structured-outputs",
    "Chat interfaces": "fe-chat-streaming",
    "Streaming interfaces": "fe-chat-streaming",
    "REST APIs": "be-http-rest",
    "FAISS": "genai-vector-databases",
    "pgvector": "genai-vector-databases",
    "ChromaDB": "genai-vector-db-choices",
    "Qdrant": "genai-vector-db-choices",
    "Metadata filtering": "genai-rag-architecture",
    "Text chunking": "genai-rag-architecture",
    "Metadata extraction": "genai-rag-architecture",
    "Hallucination reduction": "genai-hallucination",
    "Citation generation": "genai-rag-architecture",
    "Self-attention": "dl-attention",
    "Few-shot prompting": "genai-prompt-engineering",
    "Agent architecture": "ag-agent-loop",
    "Reasoning and planning": "ag-planning",
    "Planning and execution": "ag-planning",
    "Function execution": "ag-tool-calling",
    "Policies": "rl-policy-gradient",
    "Agent and environment": "rl-mdp",
    "Reward modelling": "rl-rlhf",
    "Speaker recognition": "speech-audio-embeddings",
    "Audio transcription": "speech-asr",
    "Speech synthesis": "speech-tts",
    "Audio understanding": "speech-asr",
    "Multimodal embeddings": "mm-clip",
    "Image segmentation": "cv-segmentation",
    "CNN architectures": "dl-cnn",
    "Model evaluation": "dl-evaluation",
    "Lemmatization": "nlp-stemming-lemma",
    "Stop-word removal": "nlp-tokenization",
    "GloVe": "nlp-word-embeddings",
    "NER": "nlp-ner-practical",
    "Language modelling": "genai-llm-fundamentals",
    "Hugging Face Transformers": "nlp-huggingface-workflow",
    "Forward propagation": "dl-perceptron",
    "Optimizers": "dl-optimizer",
    "CNN": "dl-cnn",
    "RNN": "dl-rnn",
    "Decorators and generators": "python-decorators",
    "XGBoost": "ml-ensembles",
    "Q-learning": "rl-q-learning",
    "Training evaluation": "dl-evaluation",
    "Docker Compose": "ops-docker",
    "CI/CD": "ops-cicd",
    "GitHub Actions": "ops-cicd",
    "Evaluation pipelines": "ag-evaluation",
    "A/B testing": "math-hypothesis",
    "Command-line tools": "ops-shell",
    "Server deployment": "ops-linux",
    "Jailbreaking": "ag-security-prompt-injection",
    "PII protection": "sec-privacy",
    "Secure API keys": "ops-secrets",
    "Secure tool execution": "ag-sandboxing",
    "Responsible AI": "cv-ethical",
    "Bias and fairness": "cv-ethical",
    "Open-source LLMs": "adv-slm",
    "Face detection": "cv-detection",
    "Streaming responses": "fe-chat-streaming",
    "API documentation": "be-fastapi-basics",
    "Background tasks": "be-fastapi-basics",
}


STOPWORDS = {
    "a", "an", "and", "the", "of", "for", "with", "to", "in", "on", "or",
    "models", "model", "systems", "system", "applications", "application",
    "development", "developer", "fundamentals", "basics",
}

# Words too broad to prove a match on their own.
GENERIC = {
    "learning", "data", "analysis", "training", "evaluation", "engineering",
    "design", "management", "processing", "generation", "security", "testing",
    "python", "networks", "network", "llm", "ai", "pipelines", "service",
}


def _tokens(text: str) -> list[str]:
    cleaned = re.sub(r"[^a-z0-9+#. ]", " ", (text or "").lower())
    return [t for t in cleaned.split() if len(t) > 2 and t not in STOPWORDS]


def _token_match(a: str, b: str) -> bool:
    if a == b:
        return True
    return len(a) >= 4 and len(b) >= 4 and (a.startswith(b) or b.startswith(a))


def _match(item: str, topics: list[dict[str, Any]]) -> dict[str, Any] | None:
    wanted = _tokens(item)
    meaningful = [word for word in wanted if word not in GENERIC]
    if not meaningful:
        return None
    best: dict[str, Any] | None = None
    best_score = 0.0
    for topic in topics:
        title_tokens = _tokens(topic["title"])
        haystack = _tokens(
            f"{topic['title']} {topic['summary']} {' '.join(topic['key_points'])} "
            f"{topic['track'].replace('_', ' ')}"
        )
        if len(meaningful) == 1 and not any(
            _token_match(meaningful[0], other) for other in haystack
        ):
            continue
        hits = sum(
            1 for word in meaningful if any(_token_match(word, other) for other in haystack)
        )
        score = hits / len(meaningful)
        if score > best_score:
            best_score, best = score, topic
    return best if best and best_score >= 0.7 else None


def coverage_report(topics: list[dict[str, Any]]) -> dict[str, Any]:
    sections = []
    by_slug = {topic["slug"]: topic for topic in topics}
    for name, items in ROADMAP.items():
        rows = []
        for item in items:
            alias = ROADMAP_ALIASES.get(item, "")
            topic = by_slug.get(alias) if alias else None
            if topic is None:
                topic = _match(item, topics)
            rows.append(
                {
                    "item": item,
                    "status": "AUTHORED" if topic else "PLANNED",
                    "topic_slug": topic["slug"] if topic else "",
                    "topic_title": topic["title"] if topic else "",
                    "track": topic["track"] if topic else "",
                }
            )
        authored = sum(1 for row in rows if row["status"] == "AUTHORED")
        sections.append(
            {"name": name, "items": rows, "authored": authored, "total": len(rows)}
        )
    authored_total = sum(section["authored"] for section in sections)
    total = sum(section["total"] for section in sections)
    return {
        "sections": sections,
        "authored": authored_total,
        "total": total,
        "planned": total - authored_total,
        "percent": round(100 * authored_total / total, 1) if total else 0.0,
    }
