from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AiConfig:
    provider: str = "mock"
    model: str = "gemini-2.5-flash"
    api_key: str = ""
    timeout_seconds: int = 60

    @classmethod
    def from_env(cls) -> "AiConfig":
        raw_timeout = os.environ.get("AI_TIMEOUT_SECONDS", "60").strip()
        timeout = int(raw_timeout) if raw_timeout.isdigit() else 60
        return cls(
            provider=os.environ.get("AI_PROVIDER", "mock").strip() or "mock",
            model=os.environ.get("AI_MODEL", "gemini-2.5-flash").strip() or "gemini-2.5-flash",
            api_key=os.environ.get("AI_API_KEY", "").strip(),
            timeout_seconds=timeout,
        )
