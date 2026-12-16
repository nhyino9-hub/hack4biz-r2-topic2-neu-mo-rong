"""Compatibility re-export of domain quarantine types for ingest callers."""

from __future__ import annotations

from app.domain.quarantine import CRITICAL_TABLES, QuarantineEntry, QuarantineReport

__all__ = ["CRITICAL_TABLES", "QuarantineEntry", "QuarantineReport"]
