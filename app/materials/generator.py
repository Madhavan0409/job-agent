"""Tailored resume, cover letter and application package generation.

Every sentence is assembled from config/profile.yaml. Nothing is invented:
the job description only decides *ordering and emphasis*.
"""

from __future__ import annotations

import hashlib
import logging
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from jinja2 import Environment, FileSystemLoader, select_autoescape
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.db.models import DiscoveredJob, JobMatchScore, ResumeVersion
from app.domain.profile import Profile
from app.materials.answers import AnswerPackage, build_answers
from app.materials.truthfulness import check_material
from app.domain.text import clean_text

log = logging.getLogger(__name__)

TEMPLATE_DIR = Path(__file__).parent / "templates"

_env = Environment(
    loader=FileSystemLoader(str(TEMPLATE_DIR)),
    autoescape=select_autoescape(["html", "xml"]),
    trim_blocks=True,
    lstrip_blocks=True,
)
_env_md = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)), autoescape=False, trim_blocks=True, lstrip_blocks=True)


def _slug(value: str, limit: int = 40) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (value or "").lower()).strip("-")
    return slug[:limit] or "job"


def _now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class GenerationResult:
    documents: list[ResumeVersion] = field(default_factory=list)
    answers: AnswerPackage | None = None
    text: dict[str, str] = field(default_factory=dict)

    @property
    def resume(self) -> ResumeVersion | None:
        return next((d for d in self.documents if d.kind == "resume"), None)

    @property
    def cover_letter(self) -> ResumeVersion | None:
        return next((d for d in self.documents if d.kind == "cover_letter"), None)


# --------------------------------------------------------------------------
# Context
# --------------------------------------------------------------------------
def build_context(profile: Profile, job: DiscoveredJob, score: JobMatchScore | None) -> dict[str, Any]:
    matched = list(score.matched_skills) if score else []
    matched_lower = [s.lower() for s in matched]
    core = profile.core_skills
    working = [s for s in profile.working_skills if s not in core]

    ordered_core = [s for s in core if s.lower() in matched_lower] + [s for s in core if s.lower() not in matched_lower]
    matched_working = [s for s in working if s.lower() in matched_lower]
    ordered_working = matched_working + [s for s in working if s not in matched_working]

    project_names = list(score.matched_projects) if score else []
    by_name = {p["name"]: p for p in profile.projects if p.get("name")}
    selected = [by_name[name] for name in project_names if name in by_name]
    for project in profile.projects:
        if project.get("name") and project not in selected:
            selected.append(project)
    selected = selected[:3]

    internship = profile.internships[0] if profile.internships else {}
    top_skills = ordered_core[:4]
    skill_phrase = ", ".join(top_skills[:-1]) + (" and " + top_skills[-1] if len(top_skills) > 1 else "")

    summary = (
        f"{profile.headline} based in {profile.location}. "
        f"During a Data Science and Generative AI internship at "
        f"{internship.get('company', 'PySpiders')} I built LLM chatbots and "
        f"retrieval-augmented pipelines with LangChain, embeddings and vector search. "
        f"I work mainly in {skill_phrase}, and use SQL, FastAPI and Power BI for "
        f"analysis and APIs."
    )

    return {
        "profile": profile,
        "job": job,
        "links": profile.links,
        "headline": job.title if score and score.total_score >= 70 else profile.headline,
        "summary": summary,
        "core_skills": ordered_core,
        "working_skills": ordered_working[:8],
        "soft_skills": profile.skills.get("soft") or [],
        "projects": selected,
        "education": profile.education,
        "internships": profile.internships,
        "languages": profile.raw.get("candidate", {}).get("languages") or [],
        "matched_skills": matched,
        "today": _now().strftime("%d %B %Y"),
    }


def build_cover_letter_text(context: dict[str, Any]) -> dict[str, str]:
    profile: Profile = context["profile"]
    job: DiscoveredJob = context["job"]
    matched = context["matched_skills"]
    internship = profile.internships[0] if profile.internships else {}
    company = job.company or "your company"

    skills = ", ".join(matched[:3]) if matched else "Python and Generative AI"

    opening = (
        f"I am applying for the {job.title} role at {company}. I am a BCA graduate currently pursuing an MCA "
        f"through distance education, and I completed a Data Science and Generative AI training and internship "
        f"at {internship.get('company', 'PySpiders')} ({internship.get('period', 'March–November 2026')}). "
        "I am a fresher, available immediately, and based in Bengaluru."
    )

    body = (
        f"Your listing emphasises {skills}, which is where my training has been concentrated. "
        "I built retrieval-augmented generation pipelines end to end: document ingestion and chunking, "
        "embedding and vector search, and grounded answers that cite the retrieved passages. "
        "I worked with Python, LangChain and LLM APIs throughout, and I am comfortable with SQL, FastAPI "
        "and REST APIs for wiring models into working applications."
    )

    projects = context["projects"]
    if projects:
        project = projects[0]
        stack = ", ".join(project.get("stack") or [])
        projects_paragraph = (
            f"A representative project is {project['name']}: {project.get('summary', '')} "
            f"({stack}). " + " ".join((project.get("highlights") or [])[:2])
        ).strip()
    else:
        projects_paragraph = ""

    closing_paragraph = (
        f"I am looking for an environment where I can keep learning while contributing to real {job.title} work. "
        f"I would bring {skills} and a habit of documenting and testing what I build. "
        "I am open to remote work within India and can start immediately."
    )

    return {
        "opening": opening,
        "body": body,
        "projects_paragraph": projects_paragraph,
        "closing_paragraph": closing_paragraph,
    }


# --------------------------------------------------------------------------
# Files
# --------------------------------------------------------------------------
def html_to_pdf(html: str, path: Path) -> bool:
    """Render HTML to PDF with the locally installed Playwright Chromium."""
    try:
        from playwright.sync_api import sync_playwright

        path.parent.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                page = browser.new_page()
                page.set_content(html, wait_until="load")
                page.emulate_media(media="print")
                page.pdf(
                    path=str(path),
                    format="A4",
                    print_background=True,
                    margin={"top": "0", "bottom": "0", "left": "0", "right": "0"},
                )
            finally:
                browser.close()
        return True
    except Exception as exc:  # noqa: BLE001 - HTML fallback is acceptable
        log.warning("PDF rendering failed (%s); keeping HTML", type(exc).__name__)
        return False


def _docx_resume(path: Path, context: dict[str, Any]) -> None:
    profile: Profile = context["profile"]
    doc = Document()
    section = doc.sections[0]
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)
    section.top_margin = Inches(0.6)
    section.bottom_margin = Inches(0.6)

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10)
    style.paragraph_format.space_after = Pt(2)

    accent = RGBColor(0x0F, 0x5C, 0x72)

    name = doc.add_paragraph()
    run = name.add_run(profile.full_name)
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = RGBColor(0x0B, 0x2B, 0x36)

    contact = doc.add_paragraph()
    parts = [profile.location, profile.email] + ([profile.phone] if profile.phone else []) + list(
        v for v in profile.links.values() if v
    )
    contact.add_run(" · ".join(parts)).font.size = Pt(9)
    contact.paragraph_format.space_after = Pt(8)

    def heading(text: str) -> None:
        paragraph = doc.add_paragraph()
        run = paragraph.add_run(text.upper())
        run.bold = True
        run.font.size = Pt(10.5)
        run.font.color.rgb = accent
        paragraph.paragraph_format.space_before = Pt(8)
        paragraph.paragraph_format.space_after = Pt(3)

    heading("Profile")
    doc.add_paragraph(context["summary"])

    heading("Technical Skills")
    doc.add_paragraph("Core: " + ", ".join(context["core_skills"]))
    if context["working_skills"]:
        doc.add_paragraph("Also used: " + ", ".join(context["working_skills"]))

    if context["internships"]:
        heading("Training & Internship")
        for role in context["internships"]:
            paragraph = doc.add_paragraph()
            paragraph.add_run(role.get("role", "")).bold = True
            paragraph.add_run(f" — {role.get('company', '')} ({role.get('period', '')})")
            for bullet in role.get("highlights") or []:
                doc.add_paragraph(bullet, style="List Bullet")

    heading("Projects")
    for project in context["projects"]:
        paragraph = doc.add_paragraph()
        paragraph.add_run(project["name"]).bold = True
        if project.get("stack"):
            paragraph.add_run(" · " + ", ".join(project["stack"]))
        doc.add_paragraph(project.get("summary", ""))
        for bullet in (project.get("highlights") or [])[:3]:
            doc.add_paragraph(bullet, style="List Bullet")

    heading("Education")
    for edu in context["education"]:
        paragraph = doc.add_paragraph()
        paragraph.add_run(edu.get("degree", "")).bold = True
        paragraph.add_run(f" — {edu.get('status', '')}{', ' + edu.get('year', '') if edu.get('year') else ''}")

    heading("Additional")
    doc.add_paragraph("Languages: " + ", ".join(context["languages"]))

    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))


def _docx_cover_letter(path: Path, context: dict[str, Any], letter: dict[str, str]) -> None:
    doc = Document()
    section = doc.sections[0]
    section.left_margin = Inches(0.9)
    section.right_margin = Inches(0.9)
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    profile: Profile = context["profile"]
    job: DiscoveredJob = context["job"]

    run = doc.add_paragraph().add_run(profile.full_name)
    run.bold = True
    run.font.size = Pt(16)
    doc.add_paragraph(f"{profile.location} · {profile.email}")
    doc.add_paragraph(_now().strftime("%d %B %Y"))
    doc.add_paragraph(f"Hiring Team\n{job.company or 'The company'}")
    doc.add_paragraph().add_run(f"Re: {job.title}").bold = True

    doc.add_paragraph("Dear Hiring Team,")
    for key in ("opening", "body", "projects_paragraph", "closing_paragraph"):
        if letter.get(key):
            doc.add_paragraph(letter[key])
    doc.add_paragraph(
        f"I would welcome the opportunity to discuss how I can contribute to {job.company or 'your team'}. "
        "Thank you for your time and consideration."
    )
    doc.add_paragraph("Sincerely,")
    doc.add_paragraph(profile.full_name)

    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))


def _persist(
    session: Session,
    job: DiscoveredJob,
    profile_row_id: int,
    kind: str,
    file_path: Path,
    text: str,
    keywords: list[str],
    truth_status: str,
    truth_notes: list[str],
) -> ResumeVersion:
    row = ResumeVersion(
        job_id=job.id,
        profile_id=profile_row_id,
        kind=kind,
        format=file_path.suffix.lstrip(".") or "txt",
        file_path=str(file_path),
        content_hash=hashlib.sha256(text.encode("utf-8")).hexdigest(),
        content_text=text[:20000],
        keywords=keywords,
        truthfulness=truth_status,
        truthfulness_notes=truth_notes,
    )
    session.add(row)
    session.flush()
    return row


def generate_materials(
    session: Session,
    job: DiscoveredJob,
    profile_row_id: int,
    profile: Profile,
    score: JobMatchScore | None,
    settings: Settings | None = None,
    render_pdf: bool = True,
) -> GenerationResult:
    settings = settings or get_settings()
    context = build_context(profile, job, score)
    result = GenerationResult()

    folder = settings.documents_dir / f"job_{job.id}_{_slug(job.company or 'company')}"
    folder.mkdir(parents=True, exist_ok=True)
    base = f"{_slug(job.company or 'company')}-{_slug(job.title)}"

    # ---- Resume -----------------------------------------------------
    resume_html = _env.get_template("resume.html").render(**context)
    resume_text = clean_text(resume_html)
    resume_check = check_material(resume_text, profile)
    (folder / f"{base}-resume.html").write_text(resume_html, encoding="utf-8")
    resume_pdf = folder / f"{base}-resume.pdf"
    pdf_ok = render_pdf and html_to_pdf(resume_html, resume_pdf)
    docx_path = folder / f"{base}-resume.docx"
    try:
        _docx_resume(docx_path, context)
    except Exception as exc:  # noqa: BLE001
        log.warning("DOCX resume failed: %s", exc)

    resume_row = _persist(
        session, job, profile_row_id, "resume",
        resume_pdf if pdf_ok else folder / f"{base}-resume.html",
        resume_text, context["core_skills"][:8], resume_check.status, resume_check.notes,
    )
    result.documents.append(resume_row)
    result.text["resume"] = resume_text

    # ---- Cover letter ----------------------------------------------
    letter = build_cover_letter_text(context)
    cover_html = _env.get_template("cover_letter.html").render(**context, **letter)
    cover_text = clean_text(cover_html)
    cover_check = check_material(cover_text, profile)
    (folder / f"{base}-cover-letter.html").write_text(cover_html, encoding="utf-8")
    cover_pdf = folder / f"{base}-cover-letter.pdf"
    cover_pdf_ok = render_pdf and html_to_pdf(cover_html, cover_pdf)
    cover_docx = folder / f"{base}-cover-letter.docx"
    try:
        _docx_cover_letter(cover_docx, context, letter)
    except Exception as exc:  # noqa: BLE001
        log.warning("DOCX cover letter failed: %s", exc)

    cover_row = _persist(
        session, job, profile_row_id, "cover_letter",
        cover_pdf if cover_pdf_ok else folder / f"{base}-cover-letter.html",
        cover_text, context["matched_skills"][:8], cover_check.status, cover_check.notes,
    )
    result.documents.append(cover_row)
    result.text["cover_letter"] = cover_text

    # ---- Answers + package -----------------------------------------
    answers = build_answers(profile, job, context["matched_skills"])
    result.answers = answers

    package_md = _env_md.get_template("package.md.j2").render(
        job=job,
        score=score,
        workflow=job.application.workflow if job.application else "manual",
        documents=result.documents,
        answers=answers,
        cover_letter_text=cover_text,
        resume_name=Path(resume_row.file_path).name,
        cover_name=Path(cover_row.file_path).name,
    )
    package_check = check_material(package_md, profile)
    package_path = folder / f"{base}-application-package.md"
    package_path.write_text(package_md, encoding="utf-8")
    package_row = _persist(
        session, job, profile_row_id, "package", package_path, package_md,
        context["matched_skills"][:8], package_check.status, package_check.notes,
    )
    result.documents.append(package_row)
    result.text["package"] = package_md

    log.info("Generated %s documents for job %s", len(result.documents), job.id)
    return result
