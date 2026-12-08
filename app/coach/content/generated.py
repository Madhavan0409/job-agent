"""Question variants generated from authored curriculum topics.

This module does not invent facts. Every answer is assembled from the
topic's authored summary, explanation, key points, misconceptions,
interviewer expectations and real-world notes, but each question type gets
a genuinely different answer: a definition, a rubric, a correction, an
application, an intent read, failure analysis, a real comparison, a
debugging procedure or a prerequisite link.

Each generated item is labelled with ``source_kind`` so the UI can say where
it came from.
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


def _related(
    topic: dict[str, Any],
    by_slug: dict[str, dict[str, Any]],
    topics: list[dict[str, Any]],
) -> dict[str, Any]:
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


def _questions_for(
    topic: dict[str, Any],
    by_slug: dict[str, dict[str, Any]],
    topics: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    title = topic["title"]
    summary = _sentence(topic["summary"])
    explanation = _sentence(topic["explanation"])
    points = topic["key_points"]
    mistakes = topic["misconceptions"]
    expectations = topic["expectations"]
    real_world = topic["real_world"]
    related = _related(topic, by_slug, topics)
    related_title = related["title"]
    out: list[dict[str, Any]] = []

    def expectation_text() -> str:
        return _sentence(" ".join(expectations)) if expectations else (
            "a precise definition, a trade-off and a concrete example"
        )

    def add(
        kind: str,
        prompt: str,
        *,
        simple: str,
        interview: str,
        advanced: str,
        goal: str,
        must: list[str] | None = None,
        wrong: list[str] | None = None,
        followups: list[str] | None = None,
        example: str = "",
    ) -> None:
        item = _base(topic, kind, prompt)
        item.update(
            simple_answer=simple,
            interview_answer=interview,
            advanced_answer=advanced,
            interviewer_goal=goal,
            keywords=[title, *(must or points)[:3]],
            must_mention=must or points,
            avoid=["Vague definition with no example"],
            common_wrong=wrong or mistakes,
            example=example,
            followups=followups or [f"What would change your answer about {title}?"],
        )
        out.append(item)

    # 1. Definition ---------------------------------------------------------
    add(
        "explain",
        f"How would you explain {title} in an interview?",
        simple=summary,
        interview=f"{explanation} I would name one place it matters: {_sentence(real_world[0]) if real_world else 'a real project'}",
        advanced=(
            f"{explanation} The points I would not skip: {_bullets(points)} "
            f"I would close with the trade-off: {_sentence(mistakes[0])}"
        ),
        goal=f"Can you define {title} precisely and connect it to practice?",
        followups=[
            f"When would you not use {title}?",
            f"What is the most common mistake with {title}?",
        ],
        example=real_world[0] if real_world else "",
    )

    # 2. Rubric -------------------------------------------------------------
    add(
        "checklist",
        f"What should a strong interview answer about {title} include?",
        simple=f"At least: {points[0]}. Then add a trade-off and an example.",
        interview=(
            f"A strong answer covers {_bullets(points)} It should also show judgement, "
            f"not just recall: {expectation_text()}"
        ),
        advanced=(
            f"Rubric: {_bullets(points)} For each point I would say why it matters, then give "
            f"one concrete example ({_sentence(real_world[0]) if real_world else 'from a project'}) "
            f"and one limitation ({_sentence(mistakes[0])})."
        ),
        goal="Can you structure an answer instead of listing buzzwords?",
        followups=["Which of those points matters most in production, and why?"],
    )

    # 3. Misconception ------------------------------------------------------
    mistake = mistakes[0]
    add(
        "misconception",
        f'A candidate says: "{mistake}" Is that correct? How would you correct it?',
        simple=f"No. {summary}",
        interview=(
            f"That is a common misconception. {explanation} The correct picture is: "
            f"{_bullets(points)}"
        ),
        advanced=(
            f"It is not accurate. {explanation} I would correct it politely with the specific "
            f"points {_bullets(points)} and then show the consequence: {expectation_text()}"
        ),
        goal="Can you correct a wrong claim with a reason instead of just disagreeing?",
        wrong=[mistake],
        followups=[
            "Why is that misconception so common?",
            "What small example would settle the disagreement?",
        ],
    )

    # 4. Application --------------------------------------------------------
    add(
        "scenario",
        f"You are on a project that uses {title}. How would you apply it?",
        simple=f"Clarify the requirement, apply {title}, then verify the result.",
        interview=(
            f"Situation: {_sentence(real_world[0]) if real_world else 'a feature needs this concept'}. "
            f"I would clarify the requirement, then use it deliberately: {_bullets(points[:3])} "
            f"Finally I would verify the outcome rather than assume it."
        ),
        advanced=(
            f"Concrete case: {_sentence(' '.join(real_world[:2])) if real_world else 'a production feature'}. "
            f"Steps: (1) state the constraint, (2) apply {title} with {_bullets(points)}, "
            f"(3) measure the outcome, (4) check the failure mode {_sentence(mistakes[0])}."
        ),
        goal="Can you transfer the concept to a concrete situation?",
        followups=[
            "What would you measure to know it worked?",
            "What would you do differently if latency were the only constraint?",
        ],
        example=real_world[0] if real_world else "",
    )

    # 5. Interviewer intent ------------------------------------------------
    add(
        "expectation",
        f"What is the interviewer actually testing when they ask about {title}?",
        simple=_sentence(expectations[0]) if expectations else summary,
        interview=(
            f"They are checking {expectation_text()} You demonstrate it by {_bullets(points)} "
            f"A weak answer sounds like: {_sentence(mistakes[0])}"
        ),
        advanced=(
            f"The signal is {expectation_text()} Strong candidates (1) define it, (2) give the "
            f"trade-off, (3) attach an example. I would use {_bullets(points)} and avoid "
            f"{_sentence(' '.join(mistakes))}"
        ),
        goal="Can you read the intent behind a question?",
        followups=[
            "How would you demonstrate that in a 60-second answer?",
            "What would tell you the candidate is guessing?",
        ],
    )

    # 6. Failure modes ------------------------------------------------------
    add(
        "failure",
        f"What are the common failure modes of {title}, and how do you avoid them?",
        simple=_sentence(mistakes[0]),
        interview=(
            f"Common failures: {_bullets(mistakes)} They are avoided by respecting the actual "
            f"contract: {_bullets(points)} I would also add a check that fails loudly instead of "
            f"producing a plausible wrong result."
        ),
        advanced=(
            f"{_bullets(mistakes)} Each one maps to a safeguard: {_bullets(points)} In production "
            f"I would detect them with a test or metric, not with hope: {expectation_text()}"
        ),
        goal="Do you know how this concept breaks, not only how it works?",
        followups=[
            "What test would catch that failure?",
            "Which metric would reveal it before a user does?",
        ],
    )

    # 7. Real comparison ----------------------------------------------------
    add(
        "compare",
        f"Compare {title} with {related_title}. When would you use each?",
        simple=f"{title}: {summary} {related_title}: {_sentence(related['summary'])}",
        interview=(
            f"They overlap but are not the same. {title}: {explanation} {related_title}: "
            f"{_sentence(related['explanation'])} Use {title} when {points[0].lower()}; use "
            f"{related_title} when {related['key_points'][0].lower()}."
        ),
        advanced=(
            f"Shared ground: both address the same problem space. Difference: {title} "
            f"{_bullets(points)} while {related_title} {_bullets(related['key_points'][:2])}. "
            f"Choosing wrong looks like {_sentence(mistakes[0])}"
        ),
        goal="Can you distinguish nearby concepts instead of conflating them?",
        followups=[
            f"What do {title} and {related_title} share?",
            "Give an example where using the wrong one causes harm.",
        ],
    )

    # 8. Debugging ----------------------------------------------------------
    add(
        "debug",
        f"A teammate's use of {title} gives a wrong or slow result. How do you diagnose it?",
        simple="Reproduce with a minimal case, then compare the actual behaviour with the contract.",
        interview=(
            f"1) Reproduce with the smallest input that shows the problem. 2) State the expected "
            f"contract: {explanation} 3) Instrument the inputs and intermediate values and check "
            f"{_bullets(points)} 4) Compare with a known-good baseline. 5) Fix and add a regression "
            f"test. Traps: {_sentence(' '.join(mistakes))}"
        ),
        advanced=(
            f"Reproduce, isolate, compare, fix, verify. Contract: {explanation} What I would "
            f"inspect: {_bullets(points)} I would measure the symptom before and after, and add "
            f"the failing case to the suite so it cannot silently return."
        ),
        goal="Do you debug from evidence instead of guessing?",
        followups=[
            "Which measurement would prove it is fixed?",
            "What regression test would you add?",
        ],
    )

    # 9. Prerequisite link --------------------------------------------------
    add(
        "prereq",
        f"How does {title} relate to {related_title}?",
        simple=f"{title} builds on {related_title}.",
        interview=(
            f"Learn {related_title} first: {_sentence(related['explanation'])} Then {title} "
            f"adds: {explanation} The connection is {points[0].lower()}."
        ),
        advanced=(
            f"{related_title} is the foundation: {_sentence(related['explanation'])} {title} "
            f"extends it with {_bullets(points)} If you skip the prerequisite, the symptom is "
            f"{_sentence(mistakes[0])}"
        ),
        goal="Do you understand the concept graph rather than isolated trivia?",
        followups=[
            "Which one would you learn first, and why?",
            "What breaks if you skip the prerequisite?",
        ],
    )

    return out[:MAX_PER_TOPIC]


def build_generated_questions(topics: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Nine grounded study questions for every authored topic."""
    by_slug = {topic["slug"]: topic for topic in topics}
    questions: list[dict[str, Any]] = []
    for topic in topics:
        questions.extend(_questions_for(topic, by_slug, topics))
    return questions
