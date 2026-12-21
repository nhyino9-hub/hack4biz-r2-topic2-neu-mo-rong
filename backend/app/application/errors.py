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


class AuthenticationError(ApplicationError):
    """Raised when a session token or Google ID token is missing, forged, or expired (HTTP 401)."""


class AuthorizationError(ApplicationError):
    """Raised when an authenticated actor lacks permission for a role, action, or merchant (HTTP 403)."""


class AiConsentDeniedError(ApplicationError):
    """Raised when AI consent gate denies access (HTTP 403)."""


class AiDraftLockedError(ApplicationError):
    """Raised when a draft or action is hard-locked (e.g. IN_TRANSIT / NONE, HTTP 409)."""


class AiServiceUnavailableError(ApplicationError):
    """Raised when the internal AI service is unreachable or returns 5xx (HTTP 503)."""


class AiServiceTimeoutError(ApplicationError):
    """Raised when the internal AI service exceeds the 65s bridge timeout (HTTP 504)."""


class ValidationError(ApplicationError):
    """Raised when request parameters fail business validation rules (HTTP 400)."""


class ConflictError(ApplicationError):
    """Raised when an operation conflicts with current state, drift, or policy guards (HTTP 409)."""
