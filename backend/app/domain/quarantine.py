"""Explicit quarantine for invalid source rows.

Invalid rows are never dropped silently. Rows from money-truth tables block a
full run when quarantined unless a rule explicitly classifies them.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

CRITICAL_TABLES = frozenset(
    {
        "sales_orders",
        "payments",
        "settlements",
        "settlement_lines",
        "bank_statement",
        "merchant_provider_contracts",
        "cod_shipments",
        "refunds",
    }
)


@dataclass(frozen=True)
class QuarantineEntry:
    table: str
    record_id: str
    field: str
    reason: str
    raw: str


@dataclass
class QuarantineReport:
    entries: list[QuarantineEntry] = field(default_factory=list)

    def add(self, table: str, record_id: str, field: str, reason: str, raw: object) -> None:
        self.entries.append(
            QuarantineEntry(
                table=table,
                record_id=record_id,
                field=field,
                reason=reason,
                raw="" if raw is None else str(raw),
            )
        )

    def extend(self, other: "QuarantineReport") -> None:
        self.entries.extend(other.entries)

    @property
    def critical_count(self) -> int:
        return sum(1 for entry in self.entries if entry.table in CRITICAL_TABLES)

    @property
    def is_blocking(self) -> bool:
        return self.critical_count > 0

    def by_table(self) -> dict[str, int]:
        return dict(Counter(entry.table for entry in self.entries))

    def summary_lines(self) -> list[str]:
        if not self.entries:
            return ["quarantine: 0 rows"]
        lines = [f"quarantine: {len(self.entries)} rows"]
        for table, count in sorted(self.by_table().items()):
            flag = " critical" if table in CRITICAL_TABLES else ""
            lines.append(f"  {table}: {count}{flag}")
        return lines
