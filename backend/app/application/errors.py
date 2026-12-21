"""Application-layer error hierarchy (transport-agnostic)."""

from __future__ import annotations


class ApplicationError(RuntimeError):
    """Base error for application-layer failures."""


class StorageUnavailableError(ApplicationError):
    """Raised when the underlying output store is missing, uninitialized, or unreadable."""


class ResourceNotFoundError(ApplicationError):
    """Raised when a requested merchant, order, or resource does not exist."""


class DatasetError(ApplicationError):
    """Raised when a source dataset cannot be loaded or fails blocking validation."""


class AiConsentDeniedError(ApplicationError):
    """Raised when AI consent gate denies access (HTTP 403)."""


class AiDraftLockedError(ApplicationError):
    """Raised when a draft or action is hard-locked (e.g. IN_TRANSIT / NONE, HTTP 409)."""


class AiServiceUnavailableError(ApplicationError):
    """Raised when the internal AI service is unreachable or returns 5xx (HTTP 503)."""


class AiServiceTimeoutError(ApplicationError):
    """Raised when the internal AI service exceeds the 65s bridge timeout (HTTP 504)."""


class WriteError(ApplicationError):
    """Raised by write use-cases with a stable client-facing code and HTTP status."""

    def __init__(self, code: str, status: int, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.status = status
        self.message = message


class AiUnavailableError(ApplicationError):
    """Raised when the AI advisor cannot produce a valid response."""


AiUnavailable = AiUnavailableError
