"""Read-write SQLite adapter persisting purpose-separated consents and audit logs."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from app.application.errors import (
    AuthorizationError,
    ResourceNotFoundError,
    StorageUnavailableError,
)
from app.pii import mask_text

VALID_CONSENT_PURPOSES: tuple[str, ...] = (
    "data_processing",
    "ai_explanation",
    "vpbank_sharing",
)


def _infer_legacy_purposes(purpose_text: str) -> dict[str, bool]:
    raw = purpose_text or ""
    lower = raw.lower()
    return {
        "data_processing": (
            "data_processing" in lower
            or "nạp dữ liệu" in lower
            or "xử lý dữ liệu" in lower
            or "csv" in lower
        ),
        "ai_explanation": (
            "ai_explanation" in lower
            or "giải thích" in lower
            or "trí tuệ nhân tạo" in lower
            or any(token == "AI" for token in raw.replace(",", " ").split())
        ),
        "vpbank_sharing": (
            "vpbank_sharing" in lower
            or "vpbank" in lower
            or "dòng tiền" in lower
            or "hạn mức" in lower
            or "ngân hàng" in lower
        ),
    }


def summarize_consent_rows(rows: list[sqlite3.Row] | list[dict[str, Any]]) -> dict[str, Any]:
    """Fold chronological merchant_consents rows into purpose-scoped & system-revoked state."""
    purposes: dict[str, bool] = {p: False for p in VALID_CONSENT_PURPOSES}
    revoked_purposes: dict[str, bool] = {p: False for p in VALID_CONSENT_PURPOSES}
    system_revoked = False
    has_records = False
    latest_row: dict[str, Any] | None = None

    for row in rows:
        has_records = True
        purpose = str(row["purpose"] or "").strip()
        status = str(row["status"] or "").strip().upper()
        latest_row = {
            "representative_name": str(row["representative_name"] or ""),
            "purpose": purpose,
            "status": status,
            "at": str(row["at"] or ""),
        }
        if purpose in VALID_CONSENT_PURPOSES:
            if not system_revoked:
                purposes[purpose] = status == "GRANTED"
                if status == "REVOKED":
                    revoked_purposes[purpose] = True
                elif status == "GRANTED":
                    revoked_purposes[purpose] = False
        else:
            if status == "REVOKED":
                system_revoked = True
                for key in VALID_CONSENT_PURPOSES:
                    purposes[key] = False
                    revoked_purposes[key] = True
            elif status == "GRANTED":
                system_revoked = False
                inferred = _infer_legacy_purposes(purpose)
                for key, val in inferred.items():
                    if val:
                        purposes[key] = True
                        revoked_purposes[key] = False

    return {
        "has_records": has_records,
        "system_revoked": system_revoked,
        "purposes": purposes,
        "revoked_purposes": revoked_purposes,
        "latest": latest_row,
    }


class SqliteConsentStore:
    """Persists purpose-separated consent grants/revocations into merchant_consents + audit_logs."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)

    def _connect_rw(self) -> sqlite3.Connection:
        if not self.db_path.is_file():
            raise StorageUnavailableError(
                "output database not initialized; run `python -m app.cli run`"
            )
        try:
            connection = sqlite3.connect(str(self.db_path), timeout=5.0)
            connection.row_factory = sqlite3.Row
            return connection
        except sqlite3.Error as exc:
            raise StorageUnavailableError(
                "output database unavailable for consent write"
            ) from exc

    @staticmethod
    def _merchant_exists(connection: sqlite3.Connection, merchant_id: str) -> bool:
        row = connection.execute(
            "SELECT 1 FROM merchants WHERE merchant_id = ?", (merchant_id,)
        ).fetchone()
        return row is not None

    def get_purpose_consents(self, merchant_id: str) -> dict[str, Any] | None:
        try:
            with closing(self._connect_rw()) as connection:
                if not self._merchant_exists(connection, merchant_id):
                    return None
                rows = connection.execute(
                    "SELECT representative_name, purpose, status, at "
                    "FROM merchant_consents WHERE merchant_id = ? "
                    "ORDER BY rowid ASC",
                    (merchant_id,),
                ).fetchall()
        except sqlite3.Error as exc:
            raise StorageUnavailableError(
                "output database unreadable while reading consent records"
            ) from exc
        return summarize_consent_rows(rows)

    def record_consent(
        self,
        *,
        merchant_id: str,
        purpose: str,
        granted: bool,
        actor_label: str,
        representative_name: str,
    ) -> dict[str, Any]:
        normalized_purpose = (purpose or "").strip().lower()
        if normalized_purpose not in VALID_CONSENT_PURPOSES:
            raise ValueError(
                f"Invalid consent purpose '{purpose}'. Expected one of: {', '.join(VALID_CONSENT_PURPOSES)}."
            )

        vn_tz = timezone(timedelta(hours=7), "Asia/Ho_Chi_Minh")
        now_iso = datetime.now(vn_tz).isoformat(timespec="microseconds")
        consent_id = f"CNS-{uuid4().hex[:12].upper()}"
        audit_id = f"AUD-{uuid4().hex[:12].upper()}"
        status = "GRANTED" if granted else "REVOKED"
        safe_rep = mask_text((representative_name or actor_label or "Merchant Representative").strip())[:100]
        safe_actor = mask_text((actor_label or safe_rep or "merchant_owner").strip())[:100]
        action_text = mask_text(
            f"Bật đồng ý ({normalized_purpose})"
            if granted
            else f"Thu hồi đồng ý ({normalized_purpose})"
        )

        try:
            with closing(self._connect_rw()) as connection:
                if not self._merchant_exists(connection, merchant_id):
                    raise ResourceNotFoundError(f"Merchant not found: {merchant_id}")

                existing_rows = connection.execute(
                    "SELECT representative_name, purpose, status, at "
                    "FROM merchant_consents WHERE merchant_id = ? "
                    "ORDER BY rowid ASC",
                    (merchant_id,),
                ).fetchall()
                current_summary = summarize_consent_rows(existing_rows)
                if current_summary["system_revoked"] and granted:
                    raise AuthorizationError(
                        "System-level REVOKED consent cannot be self-re-enabled."
                    )

                existing_dts: list[datetime] = []
                for row in existing_rows:
                    raw_at = str(row["at"] or "").strip()
                    if not raw_at:
                        continue
                    try:
                        parsed = datetime.fromisoformat(raw_at.replace("Z", "+00:00"))
                        if parsed.tzinfo is None:
                            parsed = parsed.replace(tzinfo=timezone.utc)
                        existing_dts.append(parsed.astimezone(timezone.utc))
                    except ValueError:
                        continue
                now_dt = datetime.now(vn_tz)
                if existing_dts:
                    max_dt = max(existing_dts).astimezone(vn_tz)
                    if now_dt <= max_dt:
                        now_dt = max_dt + timedelta(microseconds=1)
                now_iso = now_dt.isoformat(timespec="microseconds")

                with connection:
                    connection.execute(
                        "INSERT INTO merchant_consents "
                        "(consent_id, merchant_id, representative_name, purpose, status, at) "
                        "VALUES (?, ?, ?, ?, ?, ?)",
                        (consent_id, merchant_id, safe_rep, normalized_purpose, status, now_iso),
                    )
                    connection.execute(
                        "INSERT INTO audit_logs "
                        "(audit_id, at, actor, action, order_id, merchant_id, source_record_ids_json) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (
                            audit_id,
                            now_iso,
                            safe_actor,
                            action_text,
                            "CONSENT",
                            merchant_id,
                            json.dumps([consent_id]),
                        ),
                    )

                updated_rows = connection.execute(
                    "SELECT representative_name, purpose, status, at "
                    "FROM merchant_consents WHERE merchant_id = ? "
                    "ORDER BY rowid ASC",
                    (merchant_id,),
                ).fetchall()
                updated_summary = summarize_consent_rows(updated_rows)
        except (ResourceNotFoundError, AuthorizationError, StorageUnavailableError):
            raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError(
                "failed to persist consent record into SQLite store"
            ) from exc

        return {
            "merchant_id": merchant_id,
            "consent_id": consent_id,
            "audit_id": audit_id,
            "purpose": normalized_purpose,
            "status": status,
            "representative_name": safe_rep,
            "at": now_iso,
            "purposes": updated_summary["purposes"],
        }
