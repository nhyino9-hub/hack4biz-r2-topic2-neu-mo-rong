from __future__ import annotations

import argparse
import sys
from collections import Counter

from app.config import Config
from app.domain.payout import PayoutEngine
from app.domain.practice import report_lines, run_practice
from app.domain.reconciliation import ReconciliationEngine
from app.ingest.loader import TABLES, DatasetLoader

DEMO_ORDERS = ("ORD-00047", "ORD-00373", "ORD-02186", "ORD-01646")
NON_REVENUE_KINDS = {
    "TRA LAI TIEN GUI": "interest",
    "PHI DICH VU TAI KHOAN": "account_fee",
    "BO SUNG VON LUU DONG": "owner_capital",
}


def _print_dataset(dataset) -> None:
    print(f"dataset: 18 tables, {sum(dataset.counts.values())} rows")
    for table in TABLES:
        print(f"  {table}: {dataset.counts[table]}")
    print(
        f"merchants={len(dataset.merchants)} sales_orders={len(dataset.orders)} "
        f"practice={len(dataset.practice)}"
    )
    for note in dataset.manifest_notes:
        print(note)
    for line in dataset.quarantine.summary_lines():
        print(line)


def _print_quarantine(dataset) -> None:
    for entry in dataset.quarantine.entries:
        print(
            f"  {entry.table} {entry.record_id} field={entry.field} "
            f"reason={entry.reason} raw={entry.raw!r}"
        )


def _print_reconcile(engine: ReconciliationEngine) -> None:
    results = engine.reconcile_all()
    distribution = Counter(result.root_cause_code for result in results)
    print(f"reconcile: {len(results)} orders, {len({r.merchant_id for r in results})} merchants")
    print("root causes:")
    for code, count in sorted(distribution.items(), key=lambda item: (-item[1], item[0])):
        print(f"  {code}: {count}")
    signed = sum(result.open_exposure_vnd for result in results)
    positive = sum(result.open_exposure_vnd for result in results if result.open_exposure_vnd > 0)
    negative = sum(result.open_exposure_vnd for result in results if result.open_exposure_vnd < 0)
    print(
        f"exposure: signed={signed} positive={positive} negative={negative} "
        f"exceptions={sum(1 for r in results if r.is_exception)}"
    )

    index = engine.index
    stats = index.stats.summary()
    adjustments = [
        line for line in engine.dataset.settlement_lines if line.line_type == "adjustment"
    ]
    non_revenue = Counter()
    for line in index.non_revenue_bank_lines:
        non_revenue[NON_REVENUE_KINDS.get(line.description, line.description)] += line.amount_vnd or 0
    print("unmatched queues:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    print(
        f"  period_adjustment_amount: {sum(line.amount_vnd or 0 for line in adjustments)}"
    )
    for kind, amount in sorted(non_revenue.items()):
        print(f"  non_revenue:{kind}: {amount}")
    print(f"  settlement_bank_joined: {len(index.confirmed_settlement_ids)}")
    print(
        f"  unapplied_transfer_credits: {sum(index.unapplied_transfer_count.values())}"
    )
    print(f"  chargeback_links: {len(index.chargebacks_by_order)}")


def _print_demo(engine: ReconciliationEngine) -> None:
    for order_id in DEMO_ORDERS:
        result = engine.reconcile(order_id)
        print(
            f"{order_id} {result.merchant_id} {result.provider_code}/{result.method_code} "
            f"code={result.root_cause_code} expected={result.expected_net_vnd} "
            f"actual={result.actual_net_vnd} exposure={result.open_exposure_vnd} "
            f"approval={result.approval_level} changes_books={result.changes_books} "
            f"priority={result.priority} owner={result.owner_team}"
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    parser.add_argument(
        "command",
        nargs="?",
        choices=("practice", "check-dataset", "reconcile", "demo"),
        default="practice",
    )
    args = parser.parse_args(argv)

    config = Config.from_env()
    dataset = DatasetLoader(config).load()
    _print_dataset(dataset)

    if dataset.quarantine.entries:
        _print_quarantine(dataset)
    if dataset.quarantine.is_blocking:
        print("FAIL: critical quarantine rows present", file=sys.stderr)
        return 2

    if args.command == "check-dataset":
        return 0

    if args.command in {"reconcile", "demo"}:
        engine = ReconciliationEngine(dataset, config.as_of_date)
        if args.command == "reconcile":
            _print_reconcile(engine)
        else:
            _print_demo(engine)
        return 0

    engine = PayoutEngine(dataset, config.as_of_date)
    report = run_practice(dataset, engine)
    for line in report_lines(report):
        print(line)
    if not report.passed:
        print("FAIL: practice set mismatch", file=sys.stderr)
        return 1
    print("OK: practice 50/50 net and 50/50 date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
