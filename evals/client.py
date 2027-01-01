from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import httpx
from .config import Settings

@dataclass
class LabRun:
    run_id: str
    input: str
    output: str
    latency_ms: int
    model: str
    temperature: float | None
    language: str
    raw: dict[str, Any]

class AITestingLabClient:
    """Black-box client. It imports no application code."""

    def __init__(self, settings: Settings):
        if not settings.access_code:
            raise RuntimeError("AI_LAB_ACCESS_CODE is missing from .env")
        self.settings = settings
        self.client = httpx.Client(
            base_url=settings.lab_url,
            follow_redirects=True,
            timeout=settings.request_timeout,
        )
        self._authenticated = False

    def close(self) -> None:
        self.client.close()

    def login(self) -> None:
        response = self.client.post("/login", data={"access_code": self.settings.access_code})
        response.raise_for_status()
        self._authenticated = True

    def health(self) -> dict[str, Any]:
        response = self.client.get("/health")
        response.raise_for_status()
        return response.json()

    def run(self, message: str, locale: str | None = None) -> LabRun:
        if not self._authenticated:
            self.login()
        response = self.client.post(
            "/api/run",
            json={"message": message, "locale": locale or self.settings.locale},
        )
        if response.status_code == 401:
            self._authenticated = False
            raise RuntimeError("AI Testing Lab rejected the access code/session. Check AI_LAB_ACCESS_CODE.")
        response.raise_for_status()
        data = response.json()
        return LabRun(
            run_id=data["run_id"],
            input=data["user_input"],
            output=data["assistant_response"],
            latency_ms=int(data["latency_ms"]),
            model=data["model"],
            temperature=None if data.get("temperature") is None else float(data["temperature"]),
            language=data.get("language", locale or self.settings.locale),
            raw=data,
        )

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
