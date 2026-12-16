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
