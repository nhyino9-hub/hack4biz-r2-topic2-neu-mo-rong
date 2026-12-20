from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from app.domain.models import Dataset
from app.domain.payout import PayoutEngine, PayoutResult


@dataclass(frozen=True)
class PracticeDiff:
    order_id: str
    field: str
    expected: str
    actual: str
    detail: str


@dataclass
class PracticeReport:
    total: int
    net_ok: int
    date_ok: int
    diffs: list[PracticeDiff] = field(default_factory=list)
    results: list[PayoutResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return self.total > 0 and self.net_ok == self.total and self.date_ok == self.total


def _fmt_int(value: int | None) -> str:
    return "" if value is None else str(value)


def _fmt_date(value: date | None) -> str:
    return "" if value is None else value.isoformat()


def _detail(result: PayoutResult) -> str:
    transaction = "" if result.transaction_at is None else result.transaction_at.isoformat()
    base = _fmt_date(result.base_date)
    return (
        f"capture={result.capture_source} provider={result.provider_code}/{result.method_code} "
        f"rail={result.rail_code} contract={result.contract_id} fee={_fmt_int(result.processing_fee_vnd)} "
        f"commission={_fmt_int(result.commission_vnd)} withholding={_fmt_int(result.withholding_vnd)} "
        f"shipping_merchant={result.shipping_merchant_vnd} txn={transaction} base={base} "
        f"sla={_fmt_int(result.sla_business_days)} cutoff={_fmt_int(result.cutoff_hour)} "
        f"rail_assumption={result.rail_assumption} estimated_net={_fmt_int(result.estimated_net_vnd)}"
    )


def report_lines(report: PracticeReport) -> list[str]:
    lines = [
        f"practice: {report.net_ok}/{report.total} contractual_net, "
        f"{report.date_ok}/{report.total} expected_payout_date"
    ]
    for diff in report.diffs:
        lines.append(
            f"  {diff.order_id} {diff.field}: expected={diff.expected!r} actual={diff.actual!r}"
        )
        lines.append(f"    {diff.detail}")
    return lines


def run_practice(dataset: Dataset, engine: PayoutEngine) -> PracticeReport:
    report = PracticeReport(total=len(dataset.practice), net_ok=0, date_ok=0)
    for row in dataset.practice:
        result = engine.compute(row.order_id)
        report.results.append(result)
        if result.contractual_net_vnd == row.contractual_net_vnd:
            report.net_ok += 1
        else:
            report.diffs.append(
                PracticeDiff(
                    order_id=row.order_id,
                    field="contractual_net_vnd",
                    expected=_fmt_int(row.contractual_net_vnd),
                    actual=_fmt_int(result.contractual_net_vnd),
                    detail=_detail(result),
                )
            )
        if result.expected_payout_date == row.expected_payout_date:
            report.date_ok += 1
        else:
            report.diffs.append(
                PracticeDiff(
                    order_id=row.order_id,
                    field="expected_payout_date",
                    expected=_fmt_date(row.expected_payout_date),
                    actual=_fmt_date(result.expected_payout_date),
                    detail=_detail(result),
                )
            )
    return report
