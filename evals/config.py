from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    lab_url: str
    access_code: str
    locale: str
    request_timeout: float
    judge_model: str
    default_runs: int

def get_settings() -> Settings:
    return Settings(
        lab_url=os.getenv("AI_LAB_URL", "https://ailab.paulocoliveira.com").rstrip("/"),
        access_code=os.getenv("AI_LAB_ACCESS_CODE", "").strip(),
        locale=os.getenv("AI_LAB_LOCALE", "pt").strip(),
        request_timeout=float(os.getenv("AI_LAB_REQUEST_TIMEOUT", "30")),
        judge_model=os.getenv("JUDGE_MODEL", "gpt-4.1-mini").strip(),
        default_runs=int(os.getenv("DEFAULT_RUNS", "3")),
    )
