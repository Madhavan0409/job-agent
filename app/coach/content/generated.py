"""Question variants generated from authored curriculum topics.

This module does not invent facts. Every answer is assembled from the
topic's authored summary, explanation, key points, misconceptions,
interviewer expectations and real-world notes. Each generated item is
labelled with ``source_kind`` so the UI can say where it came from.

The goal is breadth without filler: nine distinct study angles per concept
(define, checklist, misconception, scenario, expectation, failure modes,
compare, debug, prerequisite link).
"""

from __future__ import annotations

from typing import Any

MAX_PER_TOPIC = 9


def _sentence(value: str) -> str:
    value = (value or "").strip()
    if not value:
        return ""
    return value if value.endswith((".", "!", "?")) else value + "."


def _bullets(items: list[str]) -> str:
    return " ".join(f"- {item}" for item in items)


def _related(topic: dict[str, Any], by_slug: dict[str, dict[str, Any]], topics: list[dict[str, Any]]) -> dict[str, Any]:
    for slug in topic.get("prerequisites") or []:
        if slug in by_slug:
            return by_slug[slug]
    same_track = [t for t in topics if t["track"] == topic["track"] and t["slug"] != topic["slug"]]
    return same_track[0] if same_track else topic


def _base(topic: dict[str, Any], kind: str, prompt: str) -> dict[str, Any]:
    return {
        "slug": f"{topic['slug']}-gen-{kind}",
        "topic": topic["slug"],
        "prompt": prompt,
        "kind": kind,
        "difficulty": topic["level"],
        "source_kind": "generated_from_topic",
    }


def _questions_for(topic: dict[str, Any], by_slug: dict[str, dict[str, Any]], topics: list[dict[str, Any]]) -> list[dict[str, Any]]:
    title = topic["title"]
    summary = _sentence(topic["summary"])
    explanation = _sentence(topic["explanation"])
    points = topic["key_points"]
    mistakes = topic["misconceptions"]
    expectations = topic["expectations"]
    real_world = topic["real_world"]
    related = _related(topic, by_slug, topics)
    out: list[dict[str, Any]] = []

    def add(kind: str, prompt: str, *, simple: str, interview: str, advanced: str,
            goal: str, must: list[str], wrong: list[str], followups: list[str],
            example: str = "") -> None:
        item = _base(topic, kind, prompt)
        item.update(
            simple_answer=simple,
            interview_answer=interview,
            advanced_answer=advanced,
            interviewer_goal=goal,
            keywords=[title, *must[:3]],
            must_mention=must,
            avoid=["Vague definition with no example"],
            common_wrong=wrong,
            example=example,
            followups=followups,
        )
        out.append(item)

    add(
        "explain",
        f"How would you explain {title} in an interview?",
        simple=summary,
        interview=explanation,
        advanced=f"{explanation} Key points: {_bullets(points)}",
        goal=f"Checks whether you can define {title} precisely and connect it to practice.",
        must=points,
        wrong=mistakes,
        followups=[
            f"When would you not use {title}?",
            f"What is the most common mistake with {title}?",
        ],
        example=real_world[0] if real_world else "",
    )

    add(
        "checklist",
        f"What should a strong interview answer about {title} include?",
        simple=summary,
        interview=f"{_bullets(points)} {explanation}",
        advanced=f"{_bullets(points)} {explanation} The interviewer is also checking: {_sentence(' '.join(expectations))}",
        goal="Tests whether you can structure an answer instead of listing buzzwords.",
        must=points,
        wrong=mistakes,
        followups=[f"Which of those points matters most in production, and why?"],
    )

    mistake = mistakes[0]
    add(
        "misconception",
        f'A candidate says: "{mistake}" Is that correct? How would you correct it?',
        simple=f"No. {summary}",
        interview=f"Not quite. {explanation} In particular, {_sentence(points[0])}",
        advanced=(
            f"Not quite. {explanation} The correct points are: {_bullets(points)} "
            f"A strong answer would also address: {_sentence(' '.join(expectations))}"
        ),
        goal="Tests whether you can correct a wrong claim with a reason, not just say 'no'.",
        must=points,
        wrong=[mistake],
        followups=["Why is that misconception common?", f"How would you prove your version with a small example?"],
    )

    add(
        "scenario",
        f"You are on a project that uses {title}. How would you apply it?",
        simple=summary,
        interview=f"{_sentence(real_world[0]) if real_world else ''} {explanation}".strip(),
        advanced=(
            f"{_sentence(' '.join(real_world[:2])) + ' ' if real_world else ''}{explanation} "
            f"Watch out for: {_sentence(mistakes[0])}"
        ),
        goal="Tests transfer from definition to a concrete situation.",
        must=points,
        wrong=mistakes,
        followups=["What would you measure to know it worked?"],
        example=real_world[0] if real_world else "",
    )

    add(
        "expectation",
        f"What is the interviewer actually testing when they ask about {title}?",
        simple=_sentence(expectations[0]) if expectations else summary,
        interview=(
            f"{_sentence(' '.join(expectations)) + ' ' if expectations else ''}{explanation}"
        ).strip(),
        advanced=(
            f"{_sentence(' '.join(expectations)) + ' ' if expectations else ''}{_bullets(points)}"
        ).strip(),
        goal="Tests whether you can read the intent behind a question.",
        must=points,
        wrong=mistakes,
        followups=["How would you demonstrate that in a 60-second answer?"],
    )

    add(
        "failure",
        f"What are the common failure modes of {title}, and how do you avoid them?",
        simple=f"{_sentence(mistakes[0])}",
        interview=f"{_sentence(' '.join(mistakes))} Avoid them by checking: {_bullets(points)}",
        advanced=(
            f"{_sentence(' '.join(mistakes))} In practice, verify with: {_bullets(points)} "
            f"The interviewer expects: {_sentence(' '.join(expectations))}"
        ),
        goal="Tests practical judgement and awareness of edge cases.",
        must=points,
        wrong=mistakes,
        followups=["What test would catch that failure?"],
    )

    add(
        "compare",
        f"Compare {title} with {related['title']}. When would you use each?",
        simple=f"{summary} Related: {_sentence(related['summary'])}",
        interview=f"{explanation} Related concept: {_sentence(related['explanation'])}",
        advanced=(
            f"{explanation} {_sentence(related['explanation'])} "
            f"Choose {title} when: {_bullets(points)}"
        ),
        goal="Tests whether you can distinguish nearby concepts instead of conflating them.",
        must=points,
        wrong=mistakes,
        followups=[f"What do {title} and {related['title']} share?"],
    )

    add(
        "debug",
        f"A teammate's use of {title} gives a wrong or slow result. How do you diagnose it?",
        simple="Check the inputs, the expected output and one small reproducible case first.",
        interview=(
            f"Start from the contract: {explanation} Then reproduce with a minimal case, "
            f"inspect the intermediate values, and check: {_bullets(points)}"
        ),
        advanced=(
            f"Start from the contract: {explanation} Reproduce minimally, compare against a "
            f"baseline, and instrument: {_bullets(points)} Common traps: {_sentence(' '.join(mistakes))}"
        ),
        goal="Tests debugging method: reproduce, isolate, compare, verify.",
        must=points,
        wrong=mistakes,
        followups=["Which measurement would tell you it is fixed?"],
    )

    add(
        "prereq",
        f"How does {title} relate to {related['title']}?",
        simple=f"{summary} It is related to {related['title']}.",
        interview=(
            f"{explanation} It connects to {related['title']}: "
            f"{_sentence(related['explanation'])}"
        ),
        advanced=(
            f"{explanation} {_sentence(related['explanation'])} "
            f"Learn them together: {_bullets(points)}"
        ),
        goal="Tests whether you understand the concept graph, not isolated trivia.",
        must=points,
        wrong=mistakes,
        followups=[f"Which one would you learn first, and why?"],
    )

    return out[:MAX_PER_TOPIC]


def build_generated_questions(topics: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Nine grounded study questions for every authored topic."""
    by_slug = {topic["slug"]: topic for topic in topics}
    questions: list[dict[str, Any]] = []
    for topic in topics:
        questions.extend(_questions_for(topic, by_slug, topics))
    return questions
