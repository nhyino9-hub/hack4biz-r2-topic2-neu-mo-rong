"""Application-layer error types for AI advisory use-cases (AD-1, AD-2)."""

from __future__ import annotations


class AiApplicationError(RuntimeError):
    """Base application error for AI advisory use-cases."""


class ConsentRequiredError(AiApplicationError):
    """Raised when merchant AI consent is not granted."""


class DraftLockedError(AiApplicationError):
    """Raised when a draft action violates domain guardrails (e.g. IN_TRANSIT)."""


class ProviderCallError(AiApplicationError):
    """Raised when an upstream LLM provider call fails, times out, or returns invalid output."""

    def __init__(
        self,
        message: str,
        *,
        provider: str = "",
        reason: str = "provider_error",
        status_code: int | None = None,
    ) -> None:
        super().__init__(message)
        self.provider = provider
        self.reason = reason
        self.status_code = status_code
