"""Application settings: .env, YAML config and runtime paths."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = PROJECT_ROOT / "config"


def _default_data_dir() -> Path:
    """Keep the database and generated documents out of Git and OneDrive."""
    local = os.environ.get("LOCALAPPDATA")
    if local:
        return Path(local) / "job-agent"
    return Path.home() / ".local" / "share" / "job-agent"


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}


def _bool(value: str | None, default: bool = False) -> bool:
    if value is None or value == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass
class Settings:
    project_root: Path = PROJECT_ROOT
    data_dir: Path = field(default_factory=_default_data_dir)
    db_url: str = ""
    host: str = "127.0.0.1"
    port: int = 8077
    log_level: str = "INFO"
    secret_key: str = "change-me-in-your-own-env"

    ollama_host: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:3b"
    ollama_timeout: int = 90
    ollama_min_free_ram_mb: int = 1200

    live_submit_env: bool = False
    daily_target: int = 25
    min_autosubmit_score: int = 85

    smtp_enabled: bool = False
    smtp: dict[str, Any] = field(default_factory=dict)

    profile: dict[str, Any] = field(default_factory=dict)
    preferences: dict[str, Any] = field(default_factory=dict)
    sources: dict[str, Any] = field(default_factory=dict)

    # ---------------------------------------------------------------- paths
    @property
    def db_path(self) -> Path:
        return self.data_dir / "job-agent.db"

    @property
    def documents_dir(self) -> Path:
        return self.data_dir / "documents"

    @property
    def logs_dir(self) -> Path:
        return self.data_dir / "logs"

    @property
    def screenshots_dir(self) -> Path:
        return self.data_dir / "screenshots"

    @property
    def browser_dir(self) -> Path:
        return self.data_dir / "browser"

    @property
    def cookie_dir(self) -> Path:
        return self.data_dir / "cookies"

    def ensure_dirs(self) -> None:
        for path in (
            self.data_dir,
            self.documents_dir,
            self.logs_dir,
            self.screenshots_dir,
            self.browser_dir,
            self.cookie_dir,
        ):
            path.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------- lookups
    def preference(self, *keys: str, default: Any = None) -> Any:
        node: Any = self.preferences
        for key in keys:
            if not isinstance(node, dict) or key not in node:
                return default
            node = node[key]
        return node

    def source_config(self, key: str) -> dict[str, Any]:
        return (self.sources.get("sources") or {}).get(key, {})

    @property
    def platform_policy(self) -> dict[str, Any]:
        return self.sources.get("platform_policy") or {}

    @property
    def live_submit(self) -> dict[str, Any]:
        return self.sources.get("live_submit") or {}

    @property
    def fetch_config(self) -> dict[str, Any]:
        return self.sources.get("fetch") or {}

    def live_submit_effective(self) -> bool:
        """Live submission needs both the env flag and the YAML switch."""
        return bool(self.live_submit_env and self.live_submit.get("enabled"))


def load_settings(env_file: Path | None = None) -> Settings:
    env_path = env_file or (PROJECT_ROOT / ".env")
    if env_path.exists():
        load_dotenv(env_path, override=False)

    data_dir = Path(os.environ.get("JOB_AGENT_DATA_DIR") or _default_data_dir())

    db_url = os.environ.get("DATABASE_URL", "").strip()
    if not db_url:
        db_url = f"sqlite:///{(data_dir / 'job-agent.db').as_posix()}"
    elif db_url.startswith("sqlite:///") and not os.path.isabs(db_url[10:]):
        # Relative SQLite path -> keep it inside the data directory.
        db_url = f"sqlite:///{(data_dir / db_url[10:]).as_posix()}"

    prefs = _load_yaml(CONFIG_DIR / "preferences.yaml")
    settings = Settings(
        data_dir=data_dir,
        db_url=db_url,
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "8077")),
        log_level=os.environ.get("LOG_LEVEL", "INFO").upper(),
        secret_key=os.environ.get("APP_SECRET_KEY", "change-me-in-your-own-env"),
        ollama_host=os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/"),
        ollama_model=os.environ.get("OLLAMA_MODEL", "qwen2.5:3b"),
        ollama_timeout=int(os.environ.get("OLLAMA_TIMEOUT_SECONDS", "90")),
        ollama_min_free_ram_mb=int(os.environ.get("OLLAMA_MIN_FREE_RAM_MB", "1200")),
        live_submit_env=_bool(os.environ.get("AGENT_LIVE_SUBMIT"), False),
        daily_target=int(os.environ.get("AGENT_DAILY_TARGET", prefs.get("daily", {}).get("target_applications", 25))),
        min_autosubmit_score=int(os.environ.get("AGENT_MIN_AUTOSUBMIT_SCORE", "85")),
        smtp_enabled=_bool(os.environ.get("SMTP_ENABLED"), False),
        smtp={
            "host": os.environ.get("SMTP_HOST", ""),
            "port": int(os.environ.get("SMTP_PORT", "587") or 587),
            "user": os.environ.get("SMTP_USER", ""),
            "password": os.environ.get("SMTP_PASSWORD", ""),
            "from": os.environ.get("SMTP_FROM", "") or os.environ.get("SMTP_USER", ""),
            "to": os.environ.get("SMTP_TO", ""),
        },
        profile=_load_yaml(CONFIG_DIR / "profile.yaml"),
        preferences=prefs,
        sources=_load_yaml(CONFIG_DIR / "sources.yaml"),
    )
    settings.ensure_dirs()
    return settings


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return load_settings()
