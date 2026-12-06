"""Run uvicorn in a background thread (used by the demo + end-to-end tests)."""

from __future__ import annotations

import logging
import threading
import time

import httpx
import uvicorn

log = logging.getLogger(__name__)


class ServerThread:
    def __init__(self, host: str = "127.0.0.1", port: int = 8077, app_path: str = "app.api.main:app") -> None:
        self.host = host
        self.port = port
        self.config = uvicorn.Config(app_path, host=host, port=port, log_level="warning", access_log=False)
        self.server = uvicorn.Server(self.config)
        self.thread = threading.Thread(target=self.server.run, name="job-agent-server", daemon=True)

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}"

    def start(self, timeout: float = 30.0) -> bool:
        self.thread.start()
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.server.started:
                try:
                    response = httpx.get(f"{self.base_url}/health", timeout=10.0)
                    if response.status_code == 200:
                        return True
                except Exception:  # noqa: BLE001 - startup race / slow probe
                    pass
            time.sleep(0.2)
        return False

    def stop(self) -> None:
        self.server.should_exit = True
        self.thread.join(timeout=10)

    def __enter__(self) -> "ServerThread":
        if not self.start():
            raise RuntimeError(f"Server did not start on {self.base_url}")
        return self

    def __exit__(self, *exc: object) -> None:
        self.stop()
