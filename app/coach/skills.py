"""Skill extraction and mapping to curriculum topics.

Uses the job agent's own synonym table so both agents agree on what a
job description is asking for.
"""

from __future__ import annotations

import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.coach.models import CurriculumTopic
from app.config import get_settings

DEFAULT_SYNONYMS: dict[str, list[str]] = {
    "Python": ["python"],
    "SQL": ["sql", "postgres", "mysql", "sqlite"],
    "FastAPI": ["fastapi"],
    "REST APIs": ["rest api", "rest apis", "restful", "api development", "rest design", "http methods"],
    "Generative AI": ["generative ai", "genai", "gen ai"],
    "LLM integration": ["llm", "large language model", "llm api"],
    "LangChain": ["langchain"],
    "RAG": ["rag", "retrieval augmented", "retrieval-augmented"],
    "Embeddings": ["embedding", "embeddings"],
    "Vector search": ["vector search", "vector database", "vector store", "faiss", "chromadb", "pgvector"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "scikit-learn": ["scikit-learn", "sklearn"],
    "Machine learning": ["machine learning", "supervised learning", "classification", "regression"],
    "Power BI": ["power bi", "powerbi"],
    "Excel": ["excel"],
    "Git": ["git", "github", "version control"],
    "SQLite": ["sqlite"],
    "Supabase": ["supabase"],
    "JavaScript": ["javascript", "js", "typescript"],
    "React": ["react", "react.js", "next.js"],
    "Statistics": ["statistics", "statistical"],
    "Deep learning": ["deep learning", "neural network", "neural networks", "cnn", "rnn", "transformer"],
    "NLP": ["nlp", "natural language processing"],
    "Prompt engineering": ["prompt engineering", "prompting"],
    "Docker": ["docker", "containerisation", "containerization"],
    "AWS": ["aws", "amazon web services"],
    "GCP": ["gcp", "google cloud"],
    "Azure": ["azure"],
    "Airflow": ["airflow"],
}

# Curriculum topic tags used for matching. Deliberately explicit: a
# keyword match is evidence that a topic is relevant, not proof.
TOPIC_KEYWORDS: dict[str, list[str]] = {
    "python": ["python", "list", "tuple", "dict", "loop", "function", "class", "decorator", "generator", "async"],
    "sql": ["sql", "join", "group by", "window", "index", "normalization", "transaction", "query"],
    "data_science": ["statistics", "hypothesis", "correlation", "regression", "eda", "pandas", "numpy", "visualisation", "cleaning"],
    "machine_learning": ["machine learning", "model", "random forest", "logistic", "overfitting", "bias", "cross-validation", "precision", "recall"],
    "generative_ai": ["llm", "rag", "embedding", "vector", "prompt", "langchain", "agent", "hallucination", "chunk", "rerank", "token"],
    "backend": ["fastapi", "api", "rest", "http", "jwt", "pydantic", "deployment", "security"],
    "projects": ["project", "resume", "behavioural", "hr", "salary", "communication"],
    "java": ["jvm", "java", "spring", "jdbc", "maven", "junit", "generics", "thread"],
    "javascript": ["javascript", "typescript", "node", "react", "promise", "closure", "event loop", "npm"],
    "go": ["go", "golang", "goroutine", "channel", "context", "defer"],
    "systems": ["c++", "c#", "rust", "pointer", "ownership", "borrow", "template", "linq"],
    "cs_fundamentals": ["complexity", "array", "tree", "graph", "sort", "hash", "recursion", "operating system", "network", "database"],
    "frontend": ["html", "css", "react", "accessibility", "responsive", "browser", "cors", "xss"],
    "mobile": ["android", "ios", "kotlin", "swift", "flutter", "react native", "mobile"],
    "deep_learning": ["neural", "gradient", "backprop", "cnn", "transformer", "attention", "diffusion", "lstm", "gpu"],
    "nlp": ["nlp", "token", "embedding", "tf-idf", "ner", "translation", "summarisation", "sequence"],
    "computer_vision": ["image", "convolution", "detection", "segmentation", "ocr", "pose", "video"],
    "ai_agents": ["agent", "tool", "mcp", "prompt injection", "guardrail", "orchestration", "memory"],
    "data_engineering": ["etl", "warehouse", "spark", "kafka", "airflow", "dbt", "pipeline", "lineage"],
    "cloud_devops": ["docker", "kubernetes", "aws", "gcp", "azure", "terraform", "ci/cd", "observability", "linux"],
    "security": ["owasp", "authentication", "authorisation", "jwt", "oauth", "xss", "csrf", "tls", "crypto"],
    "system_design": ["design", "scalability", "sharding", "replication", "cap", "queue", "load balancing", "consistency"],
    "testing": ["test", "mock", "fixture", "coverage", "tdd", "e2e", "property"],
    "behavioural": ["team", "conflict", "failure", "salary", "strength", "project", "company"],
}


def synonyms() -> dict[str, list[str]]:
    settings = get_settings()
    configured = (settings.preferences or {}).get("skill_synonyms") or {}
    merged = dict(DEFAULT_SYNONYMS)
    for key, values in configured.items():
        if isinstance(values, list):
            merged.setdefault(key, [])
            merged[key] = sorted({*merged[key], *(str(v).lower() for v in values)})
    return merged


def extract_skills(text: str, limit: int = 30) -> list[str]:
    """Return canonical skills mentioned in the text, preserving table order."""
    lowered = re.sub(r"\s+", " ", (text or "").lower())
    if not lowered:
        return []
    found: list[tuple[str, int]] = []
    for canonical, aliases in synonyms().items():
        positions = []
        for alias in aliases:
            match = re.search(rf"(?<![a-z0-9]){re.escape(alias.lower())}(?![a-z0-9])", lowered)
            if match:
                positions.append(match.start())
        if positions:
            found.append((canonical, min(positions)))
    found.sort(key=lambda item: item[1])
    return [name for name, _ in found][:limit]


def topics_for_skills(
    session: Session,
    skills: list[str],
    topics: list[CurriculumTopic] | None = None,
) -> list[CurriculumTopic]:
    if topics is None:
        topics = session.scalars(
            select(CurriculumTopic).order_by(CurriculumTopic.order_index)
        ).all()
    scored: list[tuple[int, CurriculumTopic]] = []
    lowered_skills = [s.lower() for s in skills]
    for topic in topics:
        haystack = (
            f"{topic.title} {topic.summary} {' '.join(topic.key_points or [])} "
            f"{topic.track.replace('_', ' ')}"
        ).lower()
        score = 0
        for skill in lowered_skills:
            if skill in haystack:
                score += 2
            for keyword in TOPIC_KEYWORDS.get(topic.track, []):
                if keyword in haystack and keyword in " ".join(lowered_skills):
                    score += 1
        if score:
            scored.append((score, topic))
    scored.sort(key=lambda pair: (-pair[0], pair[1].order_index))
    return [topic for _, topic in scored]


def skill_fit(session: Session, skills: list[str], profile_skills: set[str]) -> dict[str, Any]:
    """Split skills into matched and missing using the candidate profile."""
    lowered_profile = {s.lower() for s in profile_skills}
    matched, missing = [], []
    for skill in skills:
        if skill.lower() in lowered_profile:
            matched.append(skill)
        else:
            missing.append(skill)
    return {
        "matched": matched,
        "missing": missing,
        "coverage_pct": round(100 * len(matched) / len(skills), 1) if skills else 0.0,
        "topics": [t.slug for t in topics_for_skills(session, missing or skills)][:12],
    }
