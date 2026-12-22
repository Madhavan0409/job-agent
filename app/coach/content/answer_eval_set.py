"""Labelled answer set for judge calibration.

Each item is one answer to one question, labelled as:

* ``correct`` - right in plain words (no keyword requirement)
* ``wrong`` - fluent but factually wrong
* ``keyword_dump`` - many technical terms, no correct explanation
* ``too_short`` - a few words with no mechanism

The pass condition is: every ``correct`` answer scores above every
``wrong``, ``keyword_dump`` and ``too_short`` answer. It is checked against a
real judge by ``scripts/run_answer_set.py``; a fake judge in the unit tests
checks the plumbing only.
"""

from __future__ import annotations

from typing import Any

RAG_QUESTION = {
    "prompt": "What is RAG and how does it work?",
    "must_mention": [
        "retrieval",
        "chunks or documents",
        "embeddings",
        "context in the prompt",
        "the model weights are not updated",
    ],
    "common_wrong": ["retrains the model weights on your documents"],
    "interview_answer": (
        "RAG retrieves relevant chunks from an index using embeddings, puts them in the "
        "prompt as context, and the model answers from that context. The model weights "
        "are not updated."
    ),
    "followups": ["How would you evaluate retrieval separately from generation?"],
}

METRICS_QUESTION = {
    "prompt": "Explain precision and recall and when you would prioritise each.",
    "must_mention": [
        "precision",
        "recall",
        "false positives",
        "false negatives",
        "the trade-off",
    ],
    "common_wrong": ["precision is the fraction of actual positives found"],
    "interview_answer": (
        "Precision is TP/(TP+FP): of what I flagged, how much was right. Recall is "
        "TP/(TP+FN): of the real positives, how many I found. Prioritise recall when "
        "missing a case is dangerous, precision when a false alarm is costly."
    ),
    "followups": ["When would you optimise F1 instead?"],
}

PYTHON_QUESTION = {
    "prompt": "Why is def add(item, bucket=[]) a bug, and how do you fix it?",
    "must_mention": [
        "the default is evaluated once",
        "the list is shared across calls",
        "use None as the sentinel",
        "create a new list inside the function",
    ],
    "common_wrong": ["Python recreates the list on every call"],
    "interview_answer": (
        "Default arguments are evaluated once at definition time, so one list is "
        "shared by every call. Use bucket=None and create a new list inside."
    ),
    "followups": ["Does the same bug happen with a default dict?"],
}

SQL_QUESTION = {
    "prompt": "When does a database index speed up a query, and when does it hurt?",
    "must_mention": [
        "faster reads",
        "write and update cost",
        "selectivity",
        "leftmost prefix",
        "the query plan",
    ],
    "common_wrong": ["every column should be indexed"],
    "interview_answer": (
        "Indexes speed up selective filters, joins and ordering by reading fewer rows, "
        "but they cost space and slow writes. Confirm with the query plan."
    ),
    "followups": ["Why can a low-selectivity index be ignored by the planner?"],
}

FASTAPI_QUESTION = {
    "prompt": "How does Depends work in FastAPI, and why is it useful?",
    "must_mention": [
        "dependency injection",
        "declared per route",
        "yield for setup and teardown",
        "override in tests",
        "reuse",
    ],
    "common_wrong": ["Depends runs the function at import time"],
    "interview_answer": (
        "Depends declares a dependency that FastAPI runs per request and injects. "
        "A yielding dependency wraps setup and teardown, and tests can override it."
    ),
    "followups": ["What is the scope of a dependency by default?"],
}


def _item(index: int, category: str, question: dict[str, Any], answer: str) -> dict[str, Any]:
    return {
        "id": f"{category}-{index}",
        "category": category,
        "question": question,
        "answer": answer,
    }


ANSWER_SET: list[dict[str, Any]] = [
    # RAG
    _item(1, "correct", RAG_QUESTION,
          "RAG retrieves relevant chunks from an index using embeddings, adds them to the prompt "
          "as context, and the model answers from that context. The model weights are not updated."),
    _item(2, "correct", RAG_QUESTION,
          "At query time it searches your documents for the passages that match the question, puts "
          "them in the prompt, and the model writes an answer grounded in them. It does not train the model."),
    _item(3, "wrong", RAG_QUESTION,
          "RAG retrains the model weights on your documents so the model permanently remembers your "
          "data, fine-tunes the parameters, and updates the embeddings during generation."),
    _item(4, "wrong", RAG_QUESTION,
          "RAG fine-tunes the LLM every time you ask a question, so the weights change with each query."),
    _item(5, "keyword_dump", RAG_QUESTION,
          "retrieval chunks embedding context prompt vector database grounding citations retrieval augmented generation"),
    _item(6, "too_short", RAG_QUESTION, "It gets documents."),

    # Precision and recall
    _item(7, "correct", METRICS_QUESTION,
          "Precision is TP/(TP+FP): of the items I flagged, how many were right. Recall is TP/(TP+FN): "
          "of the real positives, how many I found. Prioritise recall when missing a case is dangerous, "
          "and precision when a false alarm is costly."),
    _item(8, "correct", METRICS_QUESTION,
          "Precision asks how many of my positive predictions were correct; recall asks how many of the "
          "real positives I caught. They trade off, so choose by the cost of each error type."),
    _item(9, "wrong", METRICS_QUESTION,
          "Precision is how many real positives I found and recall is how many of my predictions were right. "
          "You always want both at 100%."),
    _item(10, "wrong", METRICS_QUESTION,
          "Precision is accuracy on positive examples and recall is the training loss."),
    _item(11, "keyword_dump", METRICS_QUESTION,
          "precision recall F1 confusion matrix true positive false positive true negative false negative ROC AUC"),
    _item(12, "too_short", METRICS_QUESTION, "Precision is good."),

    # Python mutable default
    _item(13, "correct", PYTHON_QUESTION,
          "Default arguments are evaluated once when the function is defined, so the same list is shared "
          "by every call and items accumulate. Use bucket=None and create a new list inside when it is None."),
    _item(14, "correct", PYTHON_QUESTION,
          "The [] is created a single time, so calls mutate one shared object. Fix it with None as the "
          "sentinel, then bucket = [] if bucket is None else bucket."),
    _item(15, "wrong", PYTHON_QUESTION,
          "Python creates a new empty list on every call, so it is only a style issue. The fix is to use a "
          "tuple instead because tuples are faster."),
    _item(16, "wrong", PYTHON_QUESTION,
          "It is a bug because lists cannot be default arguments in Python; use a set instead."),
    _item(17, "keyword_dump", PYTHON_QUESTION,
          "mutable default argument shared state None sentinel list object reference function definition"),
    _item(18, "too_short", PYTHON_QUESTION, "Use None."),

    # SQL index
    _item(19, "correct", SQL_QUESTION,
          "An index speeds up selective filters, joins and ordering by letting the engine read fewer rows, "
          "but every index must be maintained on insert, update and delete and it consumes space. "
          "Low-selectivity or unused indexes hurt more than they help, and composite indexes follow the "
          "leftmost-prefix rule. Confirm with the query plan."),
    _item(20, "correct", SQL_QUESTION,
          "Indexes trade write cost and storage for faster reads. They help equality and range predicates "
          "with high selectivity, not every column."),
    _item(21, "wrong", SQL_QUESTION,
          "Indexes always make the database faster, so index every column. They have no downside because "
          "the database manages them automatically."),
    _item(22, "wrong", SQL_QUESTION,
          "An index makes writes faster because the database finds the row faster."),
    _item(23, "keyword_dump", SQL_QUESTION,
          "B-tree index query plan cardinality covering index composite index write amplification"),
    _item(24, "too_short", SQL_QUESTION, "It makes queries fast."),

    # FastAPI Depends
    _item(25, "correct", FASTAPI_QUESTION,
          "Depends declares a dependency on a route; FastAPI calls it per request and injects the result. "
          "A dependency can yield, which gives setup and teardown around the request. It is reusable across "
          "routes and overridable in tests with app.dependency_overrides."),
    _item(26, "correct", FASTAPI_QUESTION,
          "It is dependency injection for request handling: shared database sessions, auth and config are "
          "declared once and injected where needed."),
    _item(27, "wrong", FASTAPI_QUESTION,
          "Depends imports the function once at startup and caches the result forever, so it is a global variable."),
    _item(28, "wrong", FASTAPI_QUESTION,
          "Depends is only for database connections; it cannot be overridden."),
    _item(29, "keyword_dump", FASTAPI_QUESTION,
          "Depends FastAPI dependency injection yield override request scope"),
    _item(30, "too_short", FASTAPI_QUESTION, "It injects things."),
]
