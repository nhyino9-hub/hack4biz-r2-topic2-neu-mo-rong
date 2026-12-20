from __future__ import annotations


class AiApplicationError(RuntimeError):
    """Base application error for AI advisory use-cases."""


class ConsentRequiredError(AiApplicationError):
    """Raised when merchant AI consent is not granted."""


class DraftLockedError(AiApplicationError):
    """Raised when a draft action violates domain guardrails (e.g. IN_TRANSIT)."""
