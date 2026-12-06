"""Local LLM helpers (Ollama) with strict timeouts and graceful fallback.

The agent must work fully without an LLM. Everything here is optional
enrichment: if Ollama is missing, slow, or RAM is low, callers fall back
to the deterministic path.
"""

from __future__ import annotations

import ctypes
import json
import logging
import re
from dataclasses import dataclass
from typing import Any

import httpx

from app.config import Settings, get_settings

log = logging.getLogger(__name__)


def free_ram_mb() -> int | None:
    """Free physical RAM in MB (Windows ctypes, Linux /proc, else None)."""
    try:
        if hasattr(ctypes, "windll"):
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            status = MEMORYSTATUSEX()
            status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
                return int(status.ullAvailPhys / (1024 * 1024))
    except Exception:  # pragma: no cover - platform specific
        pass
    try:
        with open("/proc/meminfo", "r", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) // 1024
    except Exception:  # pragma: no cover
        pass
    return None


def extract_json(text: str) -> dict[str, Any] | None:
    """Pull the first JSON object out of a model response."""
    if not text:
        return None
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.S)
    try:
        value = json.loads(text)
        return value if isinstance(value, dict) else None
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, flags=re.S)
    if not match:
        return None
    try:
        value = json.loads(match.group(0))
        return value if isinstance(value, dict) else None
    except json.JSONDecodeError:
        return None


@dataclass
class LLMStatus:
    available: bool
    reason: str
    models: list[str]
    free_ram_mb: int | None


class OllamaClient:
    """Minimal Ollama client: no SDK, no cloud, no spend."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._checked: LLMStatus | None = None
        self.calls = 0
        self.failures = 0

    # ------------------------------------------------------------------
    def status(self, refresh: bool = False) -> LLMStatus:
        if self._checked is not None and not refresh:
            return self._checked

        ram = free_ram_mb()
        try:
            response = httpx.get(f"{self.settings.ollama_host}/api/tags", timeout=5.0)
            response.raise_for_status()
            models = [m.get("name", "") for m in response.json().get("models", [])]
            installed = any(m.split(":")[0] == self.settings.ollama_model.split(":")[0] for m in models)
            if not installed:
                status = LLMStatus(False, f"model {self.settings.ollama_model} not installed", models, ram)
            elif ram is not None and ram < self.settings.ollama_min_free_ram_mb:
                status = LLMStatus(
                    False,
                    f"free RAM {ram} MB below guard {self.settings.ollama_min_free_ram_mb} MB",
                    models,
                    ram,
                )
            else:
                status = LLMStatus(True, "ok", models, ram)
        except Exception as exc:  # noqa: BLE001 - any network error means "no LLM"
            status = LLMStatus(False, f"ollama unreachable: {type(exc).__name__}", [], ram)

        self._checked = status
        return status

    @property
    def available(self) -> bool:
        return self.status().available

    # ------------------------------------------------------------------
    def generate_json(self, prompt: str, num_predict: int = 320) -> dict[str, Any] | None:
        if not self.available:
            log.info("LLM skipped: %s", self.status().reason)
            return None
        payload = {
            "model": self.settings.ollama_model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0,
                "num_ctx": 4096,
                "num_predict": num_predict,
                "top_p": 0.9,
            },
        }
        try:
            response = httpx.post(
                f"{self.settings.ollama_host}/api/generate",
                json=payload,
                timeout=self.settings.ollama_timeout,
            )
            response.raise_for_status()
            self.calls += 1
            data = response.json()
            return extract_json(data.get("response", ""))
        except Exception as exc:  # noqa: BLE001 - never break the pipeline
            self.failures += 1
            log.warning("LLM call failed (%s): %s", type(exc).__name__, exc)
            return None

    # ------------------------------------------------------------------
    def enrich_job(self, title: str, description: str) -> dict[str, Any] | None:
        """Extract structured facts from a job description.

        Returns required_skills, min_years, fresher_friendly, role_family,
        and a one-line summary. The caller only uses this to enrich text
        matching; it cannot add skills the candidate does not have.
        """
        snippet = re.sub(r"\s+", " ", description or "")[:3500]
        prompt = (
            "You are a strict job-description parser. Read the listing and return JSON only.\n"
            "Do not invent facts. If a field is unknown, use null.\n"
            "Schema:\n"
            '{"required_skills": ["..."], "min_years": 0 or null, '
            '"fresher_friendly": true/false, "role_family": "ai|data|python|other", '
            '"summary": "one sentence"}\n\n'
            f"JOB TITLE: {title}\n"
            f"JOB DESCRIPTION:\n{snippet}\n\nJSON:"
        )
        data = self.generate_json(prompt)
        if not data:
            return None
        skills = data.get("required_skills")
        if not isinstance(skills, list):
            skills = []
        skills = [str(s).strip() for s in skills if str(s).strip()][:25]
        min_years = data.get("min_years")
        try:
            min_years = float(min_years) if min_years is not None else None
        except (TypeError, ValueError):
            min_years = None
        return {
            "required_skills": skills,
            "min_years": min_years,
            "fresher_friendly": bool(data.get("fresher_friendly")),
            "role_family": str(data.get("role_family") or "")[:30],
            "summary": str(data.get("summary") or "")[:400],
        }
