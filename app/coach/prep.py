"""Dynamic, role-targeted interview preparation.

Given a company and a role (plus an optional job description, official URL
or a pasted candidate report), build a preparation pack:

* **Concepts to learn** - mapped to the authored curriculum, with the real
  explanation, key points and estimated study time.
* **Technical questions** - taken from the authored question bank, or
  derived from an authored topic when that topic has no bank question.
* **Behavioural questions** - STAR guidance grounded in
  ``config/profile.yaml``.
* **Reported questions** - only from text the user pasted.
* **Verified statements** - only from the company's own fetched pages.

Every generated question is labelled ``PREDICTED``. A company's real
question bank is not public: the coach never claims Google, or any other
company, asked a question unless a company-owned source proves it.
"""

from __future__ import annotations

import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.coach import skills as skill_tools
from app.coach.company import _upsert_company, add_reported_experience, research_company
from app.coach.models import (
    CompanyQuestion,
    CompanyResearch,
    CurriculumTopic,
    QuestionBankItem,
    RolePrepPlan,
)
from app.config import get_settings

# Generic role families -> canonical skills. These are role words, not
# employer lists: any company gets the same treatment for the same role.
ROLE_HINTS: list[tuple[tuple[str, ...], list[str]]] = [
    (
        ("ai developer", "ai engineer", "artificial intelligence", "machine learning",
         "ml engineer", "genai", "generative ai", "llm", "deep learning", "data scientist"),
        ["Generative AI", "LLM integration", "RAG", "Embeddings", "Vector search",
         "Machine learning", "Python"],
    ),
    (
        ("data analyst", "business analyst", "analytics", "bi analyst", "power bi"),
        ["SQL", "Excel", "Power BI", "Pandas", "Python"],
    ),
    (
        ("data engineer", "etl", "pipeline"),
        ["Python", "SQL", "Git"],
    ),
    (
        ("python developer", "python engineer", "backend", "back end", "api developer"),
        ["Python", "REST APIs", "FastAPI", "SQL", "Git"],
    ),
    (
        ("frontend", "front end", "web developer", "react", "ui developer"),
        ["JavaScript", "React", "Git"],
    ),
    (
        ("devops", "platform engineer", "cloud engineer"),
        ["Docker", "AWS", "Git", "Python"],
    ),
]

BEHAVIOURAL_TEMPLATES: list[tuple[str, str]] = [
    ("Tell me about a project where you used {skill}.", "project"),
    ("Describe a time you had to learn a new technology quickly to finish a task.", "learning"),
    ("Tell me about a bug or failure you diagnosed. How did you find the cause?", "debugging"),
    ("How do you prioritise when two tasks are due at the same time?", "prioritisation"),
    ("Why do you want to work as a {role}, and what would you learn first here?", "motivation"),
]

MAX_CONCEPTS = 12
MAX_PER_TRACK = 4


def _normalise(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").lower()).strip()


def role_skills(role: str, jd_text: str = "") -> list[str]:
    """Canonical skills for a role, from explicit JD mentions and role family."""
    lowered = _normalise(role)
    hinted: list[str] = []
    for tokens, names in ROLE_HINTS:
        if any(token in lowered for token in tokens):
            hinted.extend(names)
    explicit = skill_tools.extract_skills(f"{role} {jd_text}")
    ordered: list[str] = []
    for name in [*explicit, *hinted]:
        if name not in ordered:
            ordered.append(name)
    return ordered


def _topic_haystack(topic: CurriculumTopic) -> str:
    return (
        f"{topic.title} {topic.summary} {' '.join(topic.key_points or [])} "
        f"{topic.track.replace('_', ' ')}"
    ).lower()


def _mentions(text: str, term: str) -> bool:
    """Whole-term match, so “rag” does not match “storage”."""
    if not term:
        return False
    return bool(
        re.search(rf"(?<![a-z0-9]){re.escape(term.lower())}(?![a-z0-9])", text.lower())
    )


def _topic_covers(topic: CurriculumTopic, skill: str) -> bool:
    haystack = _topic_haystack(topic)
    aliases = skill_tools.synonyms().get(skill, [skill.lower()])
    return any(_mentions(haystack, alias) for alias in aliases)


def _topic_reason(topic: CurriculumTopic, skills: list[str]) -> str:
    haystack = _topic_haystack(topic)
    for skill in skills:
        if _mentions(haystack, skill):
            return f"Matches “{skill}” in the role or job description."
    return f"Core {topic.track.replace('_', ' ')} topic for this role family."


def _rank_topics(topics: list[CurriculumTopic], skills: list[str]) -> list[CurriculumTopic]:
    """Prefer exact skill matches in the title, then keep tracks balanced."""
    scored: list[tuple[int, int, CurriculumTopic]] = []
    for topic in topics:
        title = topic.title.lower()
        haystack = _topic_haystack(topic)
        score = 0
        for skill in skills:
            if _mentions(title, skill):
                score += 5
            elif _mentions(haystack, skill):
                score += 2
        scored.append((score, topic.order_index, topic))
    scored.sort(key=lambda item: (-item[0], item[1]))
    selected: list[CurriculumTopic] = []
    per_track: dict[str, int] = {}
    for _score, _order, topic in scored:
        if per_track.get(topic.track, 0) >= MAX_PER_TRACK:
            continue
        selected.append(topic)
        per_track[topic.track] = per_track.get(topic.track, 0) + 1
        if len(selected) >= MAX_CONCEPTS:
            break
    return selected


def _prereq_order(topics: list[CurriculumTopic]) -> list[CurriculumTopic]:
    """Topologically order the selected topics by their prerequisite edges."""
    by_slug = {topic.slug: topic for topic in topics}
    ordered: list[CurriculumTopic] = []
    seen: set[str] = set()

    def visit(topic: CurriculumTopic) -> None:
        if topic.slug in seen:
            return
        seen.add(topic.slug)
        for slug in topic.prerequisites or []:
            prereq = by_slug.get(slug)
            if prereq is not None:
                visit(prereq)
        ordered.append(topic)

    for topic in topics:
        visit(topic)
    return ordered


def _profile_projects() -> list[dict[str, Any]]:
    candidate = (get_settings().profile or {}).get("candidate", {}) or {}
    projects = candidate.get("projects") or []
    return [p for p in projects if isinstance(p, dict)]


def _project_for_skill(skill: str) -> dict[str, Any] | None:
    wanted = skill.lower()
    for project in _profile_projects():
        stack = " ".join(str(item) for item in (project.get("stack") or [])).lower()
        summary = str(project.get("summary") or "").lower()
        if wanted in stack or wanted in summary:
            return project
    return None


def _star_guidance(project: dict[str, Any] | None, skill: str) -> str:
    base = (
        "Use STAR: Situation, Task, Action, Result. Keep it to about 90 seconds, "
        "say what you personally did, and never invent a metric."
    )
    if project:
        highlights = "; ".join(str(h) for h in (project.get("highlights") or [])[:3])
        return (
            f"{base} The profile lists the project “{project.get('name')}” "
            f"({project.get('summary')}). Use its real highlights: {highlights}. "
            "If you do not remember a number, describe the result qualitatively."
        )
    return (
        f"{base} The profile has no project that covers “{skill}”, so use a course or "
        "practice exercise and say that is what it was. Do not borrow someone else's story."
    )


def _topic_question_prompt(topic: CurriculumTopic, role: str) -> str:
    return f"Explain {topic.title} and how you would apply it in a {role} role."


def _derived_answer(topic: CurriculumTopic) -> str:
    points = "\n".join(f"- {point}" for point in (topic.key_points or [])[:6])
    return f"{topic.explanation}\n\nKey points to mention:\n{points}".strip()


def _add_question(
    session: Session,
    research: CompanyResearch,
    *,
    question: str,
    evidence: str = "PREDICTED",
    source_kind: str,
    source_url: str = "",
    difficulty: str = "intermediate",
    topic: str = "",
    expected_answer: str = "",
    explanation: str = "",
    followups: list[str] | None = None,
    common_mistakes: list[str] | None = None,
    evaluation_criteria: list[str] | None = None,
) -> bool:
    exists = session.scalar(
        select(CompanyQuestion).where(
            CompanyQuestion.company_research_id == research.id,
            CompanyQuestion.question == question,
        )
    )
    if exists:
        return False
    session.add(
        CompanyQuestion(
            company_research_id=research.id,
            company=research.company,
            question=question,
            evidence=evidence,
            source_url=source_url,
            source_kind=source_kind,
            difficulty=difficulty,
            topic=topic,
            expected_answer=expected_answer,
            explanation=explanation,
            followups=followups or [],
            common_mistakes=common_mistakes or [],
            evaluation_criteria=evaluation_criteria or [],
        )
    )
    return True


def _topic_specs(session: Session, topics: list[CurriculumTopic], role: str) -> list[dict[str, Any]]:
    """Deterministic question specifications for the selected topics.

    Built without looking at what is already stored, so running the same
    prep twice produces the same selection (and therefore no new rows the
    second time).
    """
    specs: list[dict[str, Any]] = []
    for topic in topics:
        bank = session.scalars(
            select(QuestionBankItem)
            .where(QuestionBankItem.topic_id == topic.id)
            .order_by(QuestionBankItem.difficulty, QuestionBankItem.id)
        ).all()
        if bank:
            for item in bank[:2]:
                specs.append(
                    {
                        "question": item.prompt,
                        "source_kind": "curriculum_question",
                        "difficulty": item.difficulty,
                        "topic": topic.title,
                        "expected_answer": item.interview_answer,
                        "explanation": item.advanced_answer,
                        "followups": list(item.followups or []),
                        "common_mistakes": list(item.common_wrong or []),
                        "evaluation_criteria": list(item.must_mention or []),
                    }
                )
        else:
            specs.append(
                {
                    "question": _topic_question_prompt(topic, role),
                    "source_kind": "curriculum_topic",
                    "difficulty": topic.level,
                    "topic": topic.title,
                    "expected_answer": _derived_answer(topic),
                    "explanation": (
                        f"Derived from the authored curriculum topic “{topic.title}”. "
                        "The answer text is the topic explanation, not a company answer key."
                    ),
                    "followups": [],
                    "common_mistakes": list(topic.misconceptions or []),
                    "evaluation_criteria": list(topic.key_points or [])[:6],
                }
            )
    seen: set[str] = set()
    unique: list[dict[str, Any]] = []
    for spec in specs:
        if spec["question"] in seen:
            continue
        seen.add(spec["question"])
        unique.append(spec)
    return unique


def _add_topic_questions(
    session: Session,
    research: CompanyResearch,
    topics: list[CurriculumTopic],
    role: str,
    limit: int,
) -> int:
    created = 0
    for spec in _topic_specs(session, topics, role)[:limit]:
        if _add_question(session, research, **spec):
            created += 1
    return created


def _add_behavioural_questions(
    session: Session,
    research: CompanyResearch,
    role: str,
    skills: list[str],
    limit: int = 5,
) -> int:
    created = 0
    for template, kind in BEHAVIOURAL_TEMPLATES:
        if created >= limit:
            break
        skill = skills[0] if skills else "Python"
        if kind == "project":
            # Prefer a skill that the profile actually has a project for.
            for candidate in skills:
                if _project_for_skill(candidate):
                    skill = candidate
                    break
            prompt = template.format(skill=skill)
            project = _project_for_skill(skill)
        elif kind == "motivation":
            prompt = template.format(role=role)
            project = None
        else:
            prompt = template
            project = None
        if kind == "motivation":
            answer = (
                "Use only facts you actually checked about this company (its official page, "
                "a product you used, the job description) plus your own goals. Do not repeat "
                "marketing lines as if they were your reason, and do not claim an interview "
                "process detail nobody published."
            )
        else:
            answer = _star_guidance(project, skill)
        if _add_question(
            session,
            research,
            question=prompt,
            source_kind="behavioural_template",
            difficulty="beginner",
            topic="Behavioural / HR",
            expected_answer=answer,
            explanation=(
                "Generated from a role template. The content of the answer must come from "
                "your own experience; nothing is invented for you."
            ),
            common_mistakes=[
                "Inventing a story, employer or metric.",
                "Describing the team's work as if it were only yours.",
            ],
            evaluation_criteria=["Situation", "Task", "Action", "Result", "Honest ownership"],
        ):
            created += 1
    return created


def build_role_prep(
    session: Session,
    company: str,
    role: str,
    *,
    jd_text: str = "",
    report_text: str = "",
    source_url: str = "",
    fetch: bool = False,
    max_questions: int = 20,
) -> RolePrepPlan:
    """Build and store a role-targeted preparation pack.

    All generated questions are PREDICTED. REPORTED questions appear only
    from ``report_text``. VERIFIED statements appear only from pages the
    fetcher actually retrieved from the company's own site.
    """
    company = (company or "").strip()
    role = (role or "").strip()
    if not company:
        raise ValueError("A company name is required.")
    if not role:
        raise ValueError("A role is required, for example “AI Developer”.")

    research = _upsert_company(session, company)
    notes: list[str] = []

    verified_rounds = 0
    if source_url.strip():
        research_company(
            session,
            company,
            website=source_url.strip(),
            jd_text=jd_text,
            fetch=fetch,
        )
        verified_rounds = len(research.interview_rounds or [])
        if not fetch:
            notes.append("Fetching was disabled, so no statement is marked VERIFIED.")
        elif not verified_rounds:
            notes.append(
                "The official page was not retrieved or contained no interview-process "
                "statement. No company fact is asserted."
            )
    else:
        notes.append(
            "No official company URL was supplied. Company-specific statements stay unverified."
        )

    skills = role_skills(role, jd_text)
    topics = _prereq_order(_rank_topics(skill_tools.topics_for_skills(session, skills), skills))
    if not topics:
        fallback = ["python", "projects"]
        topics = _prereq_order(
            _rank_topics(skill_tools.topics_for_skills(session, fallback), fallback)
        )

    # A gap means no authored topic covers the skill anywhere in the
    # curriculum, not merely that it missed this 12-topic selection.
    all_topics = session.scalars(select(CurriculumTopic)).all()
    gaps = [
        skill
        for skill in skills
        if not any(_topic_covers(topic, skill) for topic in all_topics)
    ]

    concepts = [
        {
            "slug": topic.slug,
            "title": topic.title,
            "track": topic.track,
            "level": topic.level,
            "est_minutes": topic.est_minutes,
            "why": _topic_reason(topic, skills),
            "learn_url": f"/coach/learn/{topic.slug}",
        }
        for topic in topics
    ]

    created = _add_topic_questions(session, research, topics, role, max_questions)
    created += _add_behavioural_questions(session, research, role, skills)

    reported = 0
    if report_text.strip():
        result = add_reported_experience(
            session, company, source_url.strip(), report_text.strip()
        )
        reported = int(result["created"])
        notes.append(
            f"{reported} question(s) were quoted from the material you pasted and labelled "
            "REPORTED. They are not company-endorsed."
        )

    notes.insert(
        0,
        "A company's real question bank is not public. This pack never claims the company "
        "asked a question: generated items are PREDICTED practice from the role, the job "
        "description and the authored curriculum.",
    )

    plan = RolePrepPlan(
        company_research_id=research.id,
        company=company[:160],
        role=role[:160],
        jd_text=jd_text,
        skills=skills,
        concepts=concepts,
        gaps=gaps,
        notes=notes,
        created_questions=created,
        reported_questions=reported,
        verified_rounds=verified_rounds,
    )
    session.add(plan)
    session.flush()
    return plan


def latest_plan(session: Session, research_id: int) -> RolePrepPlan | None:
    return session.scalar(
        select(RolePrepPlan)
        .where(RolePrepPlan.company_research_id == research_id)
        .order_by(RolePrepPlan.id.desc())
    )


def manual_question_links(company: str, role: str = "") -> list[dict[str, str]]:
    """Search links for sites the coach must not scrape.

    This is the honest alternative to automated collection: the user reads
    the public search results themselves and can paste what they find back
    into the REPORTED form.
    """
    from urllib.parse import quote_plus

    query = quote_plus(f"{company} {role} interview questions".strip())
    return [
        {"name": "Reddit", "url": f"https://www.reddit.com/search/?q={query}"},
        {"name": "Glassdoor", "url": f"https://www.glassdoor.co.in/Search/results.htm?keyword={query}"},
        {"name": "LeetCode Discuss", "url": f"https://leetcode.com/discuss/?query={query}"},
        {"name": "Blind", "url": f"https://www.teamblind.com/search/{query}"},
        {"name": "LinkedIn", "url": f"https://www.linkedin.com/search/results/content/?keywords={query}"},
    ]
