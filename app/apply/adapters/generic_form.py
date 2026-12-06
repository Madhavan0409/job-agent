"""Playwright form filler.

It understands ordinary ATS forms (label / name / placeholder heuristics),
pauses on CAPTCHA or login walls, and only clicks submit when explicitly
told to. It never solves, bypasses or retries a verification challenge.
"""

from __future__ import annotations

import logging
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from app.domain.text import clean_text, normalize

log = logging.getLogger(__name__)

CAPTCHA_SELECTORS = [
    "iframe[src*='recaptcha']",
    "iframe[src*='hcaptcha']",
    "iframe[src*='turnstile']",
    ".g-recaptcha",
    ".h-captcha",
    "#cf-challenge-running",
]

CAPTCHA_TEXT = ["verify you are human", "i'm not a robot", "i am not a robot", "complete the captcha"]
LOGIN_TEXT = ["sign in to continue", "log in to apply", "login to apply", "sign in to apply"]
CLOSED_TEXT = [
    "no longer accepting applications",
    "position has been filled",
    "applications are closed",
    "job has expired",
]
CONFIRMATION_TEXT = [
    "thank you for applying",
    "application received",
    "application submitted",
    "successfully submitted",
    "we have received your application",
    "your application has been submitted",
    "thanks for applying",
]

FIELD_HINTS: dict[str, list[str]] = {
    "full_name": ["full name", "your name", "candidate name", "name"],
    "email": ["email", "e-mail", "e mail"],
    "phone": ["phone", "mobile", "contact number"],
    "location": ["current location", "location", "city", "place"],
    "linkedin": ["linkedin"],
    "github": ["github"],
    "portfolio": ["portfolio", "website", "personal site"],
    "total_experience": ["years of experience", "total experience", "experience in years", "experience"],
    "current_company": ["current company", "current employer", "present company"],
    "notice_period": ["notice period", "joining time"],
    "expected_ctc": ["expected ctc", "expected salary", "salary expectation", "expected compensation", "expected"],
    "current_ctc": ["current ctc", "current salary"],
    "why_this_company": ["why do you", "why this", "motivation", "cover letter", "message to", "tell us", "additional information"],
    "relocate": ["relocate", "relocation"],
}


@dataclass
class FillResult:
    status: str                      # dry_run|filled|submitted|blocked_captcha|blocked_login|closed|unknown_fields|error
    message: str = ""
    filled: dict[str, str] = field(default_factory=dict)
    unknown: list[str] = field(default_factory=list)
    screenshot: str = ""
    confirmation_ref: str = ""
    confirmation_text: str = ""
    url: str = ""


def _field_label(element) -> str:
    """Best-effort human label for an input element."""
    parts: list[str] = []
    try:
        for attribute in ("aria-label", "placeholder", "name", "id"):
            value = element.get_attribute(attribute)
            if value:
                parts.append(value.replace("_", " "))
        element_id = element.get_attribute("id")
        if element_id:
            label = element.page.locator(f"label[for='{element_id}']")
            if label.count():
                parts.append(label.first.inner_text(timeout=1000))
        label = element.locator("xpath=ancestor::label[1]")
        if label.count():
            parts.append(label.first.inner_text(timeout=1000))
        previous = element.locator("xpath=preceding::label[1]")
        if previous.count():
            parts.append(previous.first.inner_text(timeout=1000))
    except Exception:  # noqa: BLE001 - labels are best-effort
        pass
    return normalize(" ".join(parts))


def classify(label: str) -> str | None:
    if not label:
        return None
    for field_name, hints in FIELD_HINTS.items():
        for hint in hints:
            if hint in label:
                return field_name
    return None


def _is_visible(element) -> bool:
    try:
        return element.is_visible()
    except Exception:  # noqa: BLE001
        return False


def _check_page_state(page, html: str) -> str | None:
    lowered = normalize(clean_text(html))
    for selector in CAPTCHA_SELECTORS:
        try:
            if page.locator(selector).count():
                return "captcha"
        except Exception:  # noqa: BLE001
            continue
    if any(text in lowered for text in CAPTCHA_TEXT):
        return "captcha"
    if any(text in lowered for text in LOGIN_TEXT) and page.locator("input[type='password']").count():
        return "login"
    if any(text in lowered for text in CLOSED_TEXT):
        return "closed"
    return None


def fill_application_form(
    url: str,
    values: dict[str, Any],
    resume_path: str | Path | None,
    screenshot_dir: str | Path,
    live: bool = False,
    label: str = "application",
    timeout_ms: int = 20000,
    require_resume: bool = False,
) -> FillResult:
    """Fill (and optionally submit) a public application form."""
    try:
        from playwright.sync_api import TimeoutError as PlaywrightTimeout
        from playwright.sync_api import sync_playwright
    except Exception as exc:  # noqa: BLE001
        return FillResult("error", f"Playwright is not available: {exc}")

    shot_dir = Path(screenshot_dir)
    shot_dir.mkdir(parents=True, exist_ok=True)
    shot_path = shot_dir / f"{label}-{re.sub(r'[^a-z0-9]+', '-', url)[-40:]}.png"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1280, "height": 900},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/124.0 Safari/537.36 JobAgent/1.0",
        )
        page = context.new_page()
        try:
            response = page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
            page.wait_for_timeout(600)
            html = page.content()
            log.debug(
                "Opened %s -> HTTP %s, title=%r, url=%s, html=%s bytes",
                url,
                response.status if response else "?",
                page.title(),
                page.url,
                len(html),
            )
            state = _check_page_state(page, html)
            if state in {"captcha", "login", "closed"}:
                page.screenshot(path=str(shot_path), full_page=True)
                messages = {
                    "captcha": "CAPTCHA / human verification detected. Automation paused; complete it manually, then resume.",
                    "login": "Login wall detected. The agent will not use or store your credentials; sign in manually.",
                    "closed": "The application page says this role is closed.",
                }
                return FillResult(
                    {"captcha": "blocked_captcha", "login": "blocked_login", "closed": "closed"}[state],
                    messages[state],
                    screenshot=str(shot_path),
                    url=page.url,
                )

            filled: dict[str, str] = {}
            unknown: list[str] = []
            inputs = page.locator("input, textarea, select")
            count = min(inputs.count(), 60)
            log.debug("Form at %s has %s candidate field(s)", url, count)
            for index in range(count):
                element = inputs.nth(index)
                if not _is_visible(element):
                    continue
                input_type = (element.get_attribute("type") or "text").lower()
                if input_type in {"submit", "button", "hidden", "reset", "image"}:
                    continue

                label_text = _field_label(element)
                field_name = classify(label_text)
                log.debug("Field %s label=%r -> %s", index, label_text, field_name)
                required = element.get_attribute("required") is not None or "required" in label_text

                if input_type == "file":
                    if resume_path and any(token in label_text for token in ("resume", "cv", "file", "upload")):
                        element.set_input_files(str(resume_path))
                        filled["resume"] = Path(resume_path).name
                    elif required:
                        unknown.append(label_text or "file upload")
                    continue

                if input_type in {"checkbox", "radio"}:
                    # Consent/legal boxes are never checked automatically.
                    continue

                if input_type == "password":
                    page.screenshot(path=str(shot_path), full_page=True)
                    return FillResult(
                        "blocked_login",
                        "Password field detected; the agent never handles credentials.",
                        screenshot=str(shot_path),
                        url=page.url,
                    )

                if field_name is None:
                    if required:
                        unknown.append(label_text or f"field #{index}")
                    continue

                value = values.get(field_name)
                if value in (None, ""):
                    if required:
                        unknown.append(f"{field_name}: {label_text}")
                    continue

                try:
                    if element.evaluate("el => el.tagName.toLowerCase()") == "select":
                        try:
                            element.select_option(label=str(value))
                        except Exception:  # noqa: BLE001
                            element.select_option(value=str(value))
                    else:
                        element.fill(str(value))
                    filled[field_name] = str(value)[:80]
                except Exception as exc:  # noqa: BLE001
                    log.info("Could not fill %s: %s", field_name, exc)
                    if required:
                        unknown.append(f"{field_name}: {label_text}")

            page.screenshot(path=str(shot_path), full_page=True)

            if require_resume and not any(k == "resume" for k in filled):
                return FillResult(
                    "unknown_fields",
                    "The form requires a resume upload but no file input was filled.",
                    filled=filled,
                    unknown=unknown or ["resume"],
                    screenshot=str(shot_path),
                    url=page.url,
                )

            if not live:
                return FillResult(
                    "dry_run",
                    f"Form filled in dry-run mode ({len(filled)} field(s)). Nothing was submitted.",
                    filled=filled,
                    unknown=unknown,
                    screenshot=str(shot_path),
                    url=page.url,
                )

            if unknown:
                return FillResult(
                    "unknown_fields",
                    "Required fields could not be answered truthfully; approval needed.",
                    filled=filled,
                    unknown=unknown,
                    screenshot=str(shot_path),
                    url=page.url,
                )

            submit = page.locator(
                "button[type='submit'], input[type='submit'], button:has-text('Submit'), button:has-text('Apply')"
            )
            if not submit.count():
                return FillResult(
                    "unknown_fields",
                    "No submit button found; manual submission required.",
                    filled=filled,
                    unknown=unknown,
                    screenshot=str(shot_path),
                    url=page.url,
                )

            submit.first.click()

            confirmed = False
            validation_error = ""
            confirmation_html = ""
            deadline = time.time() + 15
            while time.time() < deadline:
                try:
                    page.wait_for_load_state("networkidle", timeout=1500)
                except PlaywrightTimeout:
                    pass
                page.wait_for_timeout(250)
                try:
                    confirmation_html = page.content()
                except Exception:  # noqa: BLE001 - navigation in flight
                    continue
                lowered = normalize(clean_text(confirmation_html))
                if any(marker in lowered for marker in CONFIRMATION_TEXT) or any(
                    marker in page.url.lower() for marker in ("thank", "success", "confirm")
                ):
                    confirmed = True
                    break
                if "missing required" in lowered or "required field" in lowered:
                    validation_error = clean_text(confirmation_html)[:500]
                    break

            page.screenshot(path=str(shot_path), full_page=True)

            if validation_error:
                return FillResult(
                    "unknown_fields",
                    f"The form rejected the submission: {validation_error[:200]}",
                    filled=filled,
                    unknown=unknown,
                    screenshot=str(shot_path),
                    url=page.url,
                )

            if not confirmed:
                snippet = normalize(clean_text(confirmation_html))[:300]
                return FillResult(
                    "unknown_fields",
                    "Submit was clicked but no confirmation was detected. Verify manually; not marked as submitted. "
                    f"Final URL: {page.url}. Page text: {snippet}",
                    filled=filled,
                    unknown=unknown,
                    screenshot=str(shot_path),
                    url=page.url,
                )

            plain = clean_text(confirmation_html)
            ref_match = re.search(
                r"(?:reference|application)\s*(?:number|id|no\.?)?\s*[:\-]?\s*([A-Z0-9][A-Z0-9\-]{3,})",
                plain,
                re.I,
            )
            return FillResult(
                "submitted",
                "Confirmation page detected after submission.",
                filled=filled,
                unknown=unknown,
                screenshot=str(shot_path),
                confirmation_ref=ref_match.group(1) if ref_match else "",
                confirmation_text=plain[:800],
                url=page.url,
            )
        except Exception as exc:  # noqa: BLE001
            try:
                page.screenshot(path=str(shot_path), full_page=True)
            except Exception:  # noqa: BLE001
                pass
            return FillResult("error", f"{type(exc).__name__}: {exc}", screenshot=str(shot_path))
        finally:
            context.close()
            browser.close()
