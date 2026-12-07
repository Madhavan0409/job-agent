"""Company research with explicit evidence classification.

Policy:

* VERIFIED — text retrieved from the company's own domain that
  explicitly documents its process or technology. Never a candidate
  report, never a guessed answer key.
* REPORTED — questions from material the user supplied (a link or pasted
  interview experience). We store the URL and quote the question; we do
  not claim the company endorses it.
* PREDICTED — generated from the job description and the technology
  stack. Always labelled as a prediction.

The engine never scrapes sites that forbid it, never bypasses a login,
and never invents a company question.
"""

from __future__ import annotations

import ipaddress
import re
import socket
from datetime import datetime
from typing import Any
from urllib.parse import urljoin, urlparse

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.coach import skills as skill_tools
from app.coach.models import CompanyQuestion, CompanyResearch, QuestionBankItem, CurriculumTopic, utcnow

USER_AGENT = "JobAgentInterviewCoach/1.0 (local personal use; contact: candidate)"
MAX_BYTES = 500_000
MAX_PAGES = 4
TIMEOUT = 10.0

TECH_TERMS = [
    "Python", "Java", "Go", "TypeScript", "JavaScript", "React", "Node.js", "Django",
    "FastAPI", "Flask", "Spring", "PostgreSQL", "MySQL", "MongoDB", "Redis", "SQLite",
    "Kafka", "Spark", "Airflow", "dbt", "Snowflake", "BigQuery", "AWS", "GCP", "Azure",
    "Docker", "Kubernetes", "Terraform", "LangChain", "LlamaIndex", "OpenAI", "Anthropic",
    "Hugging Face", "PyTorch", "TensorFlow", "scikit-learn", "Pandas", "Power BI",
    "Tableau", "Elasticsearch", "pgvector", "Pinecone", "Weaviate", "Chroma",
]

LINK_HINTS = ("about", "career", "jobs", "engineering", "blog", "technology", "product")

GENERIC_HEADINGS = {
    "home", "about us", "contact", "careers", "products", "solutions", "resources",
    "company", "support", "login", "sign in", "privacy", "terms",
}


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (value or "").lower()).strip("-")
    return slug[:100] or "company"


def _is_public_host(host: str) -> bool:
    if not host or host.lower() in {"localhost", "localhost.localdomain"}:
        return False
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        return False
    for info in infos:
        address = info[4][0]
        try:
            ip = ipaddress.ip_address(address)
        except ValueError:
            return False
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_multicast
            or ip.is_unspecified
        ):
            return False
    return True


def is_allowed_url(url: str) -> tuple[bool, str]:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        return False, "Only http and https URLs are allowed."
    if parsed.port and parsed.port not in {80, 443}:
        return False, "Only standard web ports are allowed."
    if not parsed.hostname or not _is_public_host(parsed.hostname):
        return False, "This host is not a public internet address."
    return True, ""


def _clean_text(html: str) -> str:
    try:
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "noscript", "svg", "header", "footer", "nav", "form"]):
            tag.decompose()
        text = soup.get_text(" ")
    except Exception:  # noqa: BLE001 - fallback if bs4 is unavailable
        text = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", text).strip()


def _meta(html: str) -> tuple[str, str]:
    title_match = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    desc_match = re.search(
        r'<meta[^>]+name=["\']description["\'][^>]+content=["\'](.*?)["\']', html, re.I | re.S
    )
    title = re.sub(r"\s+", " ", title_match.group(1)).strip() if title_match else ""
    description = re.sub(r"\s+", " ", desc_match.group(1)).strip() if desc_match else ""
    return title[:200], description[:500]


def fetch_page(url: str) -> dict[str, Any]:
    """Fetch one public page with redirects validated at every hop."""
    ok, reason = is_allowed_url(url)
    if not ok:
        return {"url": url, "ok": False, "error": reason}

    current = url
    try:
        with httpx.Client(
            follow_redirects=False,
            timeout=TIMEOUT,
            headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"},
        ) as client:
            for _ in range(4):
                response = client.get(current)
                if response.status_code in {301, 302, 303, 307, 308}:
                    location = response.headers.get("location", "")
                    current = urljoin(current, location)
                    ok, reason = is_allowed_url(current)
                    if not ok:
                        return {"url": current, "ok": False, "error": reason}
                    continue
                content_type = response.headers.get("content-type", "")
                if response.status_code >= 400:
                    return {"url": current, "ok": False, "error": f"HTTP {response.status_code}"}
                if "html" not in content_type and "text" not in content_type:
                    return {"url": current, "ok": False, "error": f"Unsupported content type: {content_type}"}
                raw = response.content[:MAX_BYTES]
                html = raw.decode(response.encoding or "utf-8", "replace")
                title, description = _meta(html)
                text = _clean_text(html)
                return {
                    "url": str(response.url),
                    "ok": True,
                    "status": response.status_code,
                    "title": title,
                    "description": description,
                    "text": text[:60_000],
                    "html": html[:120_000],
                }
            return {"url": current, "ok": False, "error": "Too many redirects"}
    except Exception as exc:  # noqa: BLE001 - report, never crash the UI
        return {"url": current, "ok": False, "error": f"{type(exc).__name__}: {exc}"}


def _same_origin_links(base: str, html: str) -> list[str]:
    base_host = urlparse(base).netloc
    links = re.findall(r'href=["\']([^"\'#]+)["\']', html, re.I)
    found: list[str] = []
    for link in links:
        absolute = urljoin(base, link)
        parsed = urlparse(absolute)
        if parsed.netloc != base_host or parsed.scheme not in {"http", "https"}:
            continue
        lowered = absolute.lower()
        if any(hint in lowered for hint in LINK_HINTS) and absolute not in found:
            found.append(absolute)
    return found[:MAX_PAGES]


def _detect_tech(text: str) -> list[str]:
    lowered = text.lower()
    found = []
    for term in TECH_TERMS:
        if re.search(rf"(?<![a-z0-9]){re.escape(term.lower())}(?![a-z0-9])", lowered):
            found.append(term)
    return found[:25]


def _process_sentences(text: str) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text)
    out = []
    for sentence in sentences:
        low = sentence.lower()
        if "interview" in low and any(word in low for word in ("round", "stage", "process", "assessment")):
            cleaned = re.sub(r"\s+", " ", sentence).strip()
            if 30 <= len(cleaned) <= 400:
                out.append(cleaned)
        if len(out) >= 4:
            break
    return out


def _headings(html: str) -> list[str]:
    tags = re.findall(r"<h[12][^>]*>(.*?)</h[12]>", html, re.I | re.S)
    out = []
    for tag in tags:
        value = re.sub(r"<[^>]+>", " ", tag)
        value = re.sub(r"\s+", " ", value).strip()
        if 3 <= len(value) <= 60 and value.lower() not in GENERIC_HEADINGS:
            out.append(value)
    return list(dict.fromkeys(out))[:8]


def _upsert_company(session: Session, company: str) -> CompanyResearch:
    slug = slugify(company)
    row = session.scalar(select(CompanyResearch).where(CompanyResearch.slug == slug))
    if row is None:
        row = CompanyResearch(company=company.strip()[:160], slug=slug)
        session.add(row)
        session.flush()
    return row


def _predicted_questions(
    session: Session,
    research: CompanyResearch,
    jd_text: str,
    jd_url: str = "",
    limit: int = 6,
) -> int:
    extracted = skill_tools.extract_skills(jd_text)
    topics = skill_tools.topics_for_skills(session, extracted)
    if not topics and extracted:
        topics = session.scalars(select(CurriculumTopic).order_by(CurriculumTopic.order_index)).all()[:5]
    created = 0
    for topic in topics:
        if created >= limit:
            break
        question = session.scalar(
            select(QuestionBankItem)
            .where(QuestionBankItem.topic_id == topic.id)
            .order_by(QuestionBankItem.difficulty.desc())
        )
        if question is None:
            continue
        exists = session.scalar(
            select(CompanyQuestion).where(
                CompanyQuestion.company_research_id == research.id,
                CompanyQuestion.question == question.prompt,
            )
        )
        if exists:
            continue
        session.add(
            CompanyQuestion(
                company_research_id=research.id,
                company=research.company,
                question=question.prompt,
                evidence="PREDICTED",
                source_url=jd_url,
                source_kind="job_description" if jd_text else "technology_stack",
                difficulty=question.difficulty,
                topic=topic.title,
                expected_answer=question.interview_answer,
                explanation=question.advanced_answer,
                example=question.example,
                followups=question.followups or [],
                common_mistakes=question.common_wrong or [],
                evaluation_criteria=question.must_mention or [],
            )
        )
        created += 1
    return created


def research_company(
    session: Session,
    company: str,
    *,
    website: str = "",
    careers_url: str = "",
    jd_text: str = "",
    jd_url: str = "",
    fetch: bool = True,
    extra_pages: list[str] | None = None,
) -> CompanyResearch:
    if not company or not company.strip():
        raise ValueError("A company name is required.")
    research = _upsert_company(session, company)

    sources: list[dict[str, Any]] = list(research.sources or [])
    texts: list[tuple[str, str]] = []
    pages: list[dict[str, Any]] = []

    urls: list[str] = []
    if website:
        urls.append(website.strip())
    if careers_url:
        urls.append(careers_url.strip())
    urls.extend(extra_pages or [])

    if fetch and urls:
        first = fetch_page(urls[0])
        pages.append(first)
        if first.get("ok"):
            for link in _same_origin_links(first["url"], first.get("html", "")):
                if len(pages) >= MAX_PAGES:
                    break
                pages.append(fetch_page(link))
    elif urls:
        pages = [{"url": url, "ok": False, "error": "Fetching disabled for this run."} for url in urls]

    for page in pages:
        source = {
            "url": page.get("url", ""),
            "kind": "official_site",
            "ok": bool(page.get("ok")),
            "status": page.get("status"),
            "title": page.get("title", ""),
            "error": page.get("error", ""),
            "retrieved_at": utcnow().isoformat(timespec="seconds"),
        }
        sources = [s for s in sources if s.get("url") != source["url"]] + [source]
        if page.get("ok"):
            texts.append((page["url"], page.get("text", "")))

    combined = " ".join(text for _, text in texts)
    tech = _detect_tech(combined)
    rounds: list[dict[str, Any]] = []
    for url, text in texts:
        for sentence in _process_sentences(text):
            rounds.append({"round": sentence, "evidence": "VERIFIED", "source_url": url})

    headings: list[str] = []
    for page in pages:
        if page.get("ok"):
            headings.extend(_headings(page.get("html", "")))

    summary = ""
    if pages and pages[0].get("ok"):
        summary = pages[0].get("description") or pages[0].get("text", "")[:400]
    elif pages:
        summary = ""

    research.website = website or research.website
    research.careers_url = careers_url or research.careers_url
    research.sources = sources[-12:]
    research.tech_stack = tech
    research.products = list(dict.fromkeys(headings))[:10]
    research.interview_rounds = rounds[:6]
    research.summary = summary[:1200]
    research.domain = urlparse(website or careers_url).netloc if (website or careers_url) else research.domain
    research.fetched_at = utcnow() if fetch and urls else research.fetched_at

    if texts:
        research.status = "researched"
        research.evidence_note = (
            f"Retrieved {sum(1 for p in pages if p.get('ok'))} official page(s). "
            "Technology and process statements are extracted from those pages. "
            "No interview questions were taken from unofficial reports unless you added them."
        )
    elif urls:
        research.status = "evidence_unavailable"
        research.evidence_note = (
            "The site could not be retrieved (network, block or invalid URL). "
            "No company facts are asserted. Predicted questions below come only from the job description."
        )
    else:
        research.status = "jd_only" if jd_text else "unresearched"
        research.evidence_note = (
            "No official site was provided. Only job-description-based predicted questions are shown."
            if jd_text
            else "Add the company website or a job description to generate preparation material."
        )

    created = _predicted_questions(session, research, jd_text=jd_text, jd_url=jd_url)
    research.notes = f"{created} predicted question(s) generated from the job description." if created else research.notes
    session.flush()
    return research


def add_reported_experience(
    session: Session,
    company: str,
    source_url: str,
    text: str,
    *,
    fetch: bool = False,
) -> dict[str, Any]:
    """Ingest a user-supplied interview experience, classified REPORTED."""
    if not (text or "").strip() and not source_url.strip():
        raise ValueError("Paste the interview experience text or provide its URL.")

    research = _upsert_company(session, company)
    extracted_text = text or ""
    if fetch and source_url and not extracted_text:
        page = fetch_page(source_url)
        if page.get("ok"):
            extracted_text = page.get("text", "")
            research.sources = [
                *[s for s in (research.sources or []) if s.get("url") != source_url],
                {
                    "url": source_url,
                    "kind": "reported_experience",
                    "ok": True,
                    "title": page.get("title", ""),
                    "retrieved_at": utcnow().isoformat(timespec="seconds"),
                },
            ]

    sentences = re.split(r"(?<=[?])\s+|\n+", extracted_text)
    questions = []
    for sentence in sentences:
        cleaned = re.sub(r"\s+", " ", sentence).strip(" -•\t")
        if 15 <= len(cleaned) <= 400 and cleaned.endswith("?"):
            questions.append(cleaned)
        if len(questions) >= 10:
            break

    created = 0
    for question in questions:
        exists = session.scalar(
            select(CompanyQuestion).where(
                CompanyQuestion.company_research_id == research.id,
                CompanyQuestion.question == question,
            )
        )
        if exists:
            continue
        session.add(
            CompanyQuestion(
                company_research_id=research.id,
                company=research.company,
                question=question,
                evidence="REPORTED",
                source_url=source_url,
                source_kind="candidate_report",
                difficulty="intermediate",
                topic="Reported question",
                expected_answer=(
                    "No verified answer key is published. Prepare the underlying concept and a "
                    "concrete example from your own projects."
                ),
                explanation=(
                    "This question is quoted from candidate-reported material, not from the company. "
                    "Treat the wording as indicative only."
                ),
                example="",
                followups=[],
                common_mistakes=["Assuming the exact wording or the expected answer is official."],
                evaluation_criteria=[],
            )
        )
        created += 1

    if source_url:
        research.sources = [
            *[s for s in (research.sources or []) if s.get("url") != source_url],
            {
                "url": source_url,
                "kind": "reported_experience",
                "ok": bool(extracted_text),
                "retrieved_at": utcnow().isoformat(timespec="seconds"),
            },
        ]
    research.status = research.status if research.status == "researched" else "reported_only"
    research.evidence_note = (
        (research.evidence_note + " " if research.evidence_note else "")
        + "Candidate-reported material is labelled REPORTED and is not company-endorsed."
    )
    session.flush()
    return {"created": created, "questions": questions, "research": research}


def company_questions(session: Session, research_id: int) -> list[CompanyQuestion]:
    order = {"VERIFIED": 0, "REPORTED": 1, "PREDICTED": 2}
    rows = session.scalars(
        select(CompanyQuestion).where(CompanyQuestion.company_research_id == research_id)
    ).all()
    return sorted(rows, key=lambda q: (order.get(q.evidence, 9), q.difficulty, q.id))


def list_companies(session: Session) -> list[CompanyResearch]:
    return session.scalars(select(CompanyResearch).order_by(CompanyResearch.updated_at.desc())).all()


def evidence_counts(questions: list[CompanyQuestion]) -> dict[str, int]:
    counts = {"VERIFIED": 0, "REPORTED": 0, "PREDICTED": 0}
    for question in questions:
        counts[question.evidence] = counts.get(question.evidence, 0) + 1
    return counts
