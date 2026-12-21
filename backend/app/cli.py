from __future__ import annotations

import argparse
import sys
from collections import Counter

from app.config import Config
from app.container import build_container
from app.domain.payout import PayoutEngine
from app.domain.practice import report_lines, run_practice
from app.domain.reconciliation import ReconciliationEngine
from app.ingest.loader import TABLES
from app.pii import mask_text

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
            f"reason={entry.reason} raw={mask_text(str(entry.raw))!r}"
        )


def _print_reconcile(engine: ReconciliationEngine, results=None) -> None:
    results = results if results is not None else engine.reconcile_all()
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
    period_adj_ids = set(index.stats.period_adjustment_lines)
    adjustments = [
        line for line in engine.dataset.settlement_lines if line.line_id in period_adj_ids
    ]
    non_revenue = Counter()
    for line in index.non_revenue_bank_lines:
        desc = line.description.strip()
        non_revenue[NON_REVENUE_KINDS.get(desc, desc)] += line.amount_vnd or 0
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


def _print_demo(engine: ReconciliationEngine, results=None) -> None:
    by_order = {result.order_id: result for result in results} if results is not None else None
    for order_id in DEMO_ORDERS:
        if by_order is not None:
            if order_id not in by_order:
                continue
            result = by_order[order_id]
        else:
            if order_id not in engine.dataset.orders:
                continue
            result = engine.reconcile(order_id)
        print(
            f"{order_id} {result.merchant_id} {result.provider_code}/{result.method_code} "
            f"code={result.root_cause_code} expected={result.expected_net_vnd} "
            f"actual={result.actual_net_vnd} exposure={result.open_exposure_vnd} "
            f"approval={result.approval_level} changes_books={result.changes_books} "
            f"priority={result.priority} owner={result.owner_team}"
        )


def _print_persist(outcome) -> None:
    stats = outcome.stats
    print(f"output db: {outcome.config.output_db}")
    if stats is None:
        print("persist: skipped")
        return
    print(f"batch: {stats.batch_id}")
    print(f"computed_at: {stats.computed_at}")
    print(
        f"persisted: results={stats.results} evidence_links={stats.evidence_links} "
        f"proposals={stats.proposals} kpi_rows={stats.kpi_rows} "
        f"ageing_rows={stats.ageing_rows} non_revenue_rows={stats.non_revenue_rows}"
    )
    print(
        f"kpi_totals: orders={sum(row.orders for row in outcome.bundle.channels)} "
        f"gross={sum(row.gross_vnd for row in outcome.bundle.channels)} "
        f"exposure={sum(row.open_exposure_vnd for row in outcome.bundle.channels)} "
        f"ageing={sum(row.exposure_vnd for row in outcome.bundle.ageing)}"
    )


def _serve(host: str, port: int) -> int:
    import uvicorn

    uvicorn.run("app.main:app", host=host, port=port)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    parser.add_argument(
        "command",
        nargs="?",
        choices=("practice", "check-dataset", "reconcile", "demo", "run", "serve"),
        default="practice",
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)

    if args.command == "serve":
        return _serve(args.host, args.port)

    config = Config.from_env()
    container = build_container(config)
    dataset = container.get_dataset_source().load()
    _print_dataset(dataset)

    if dataset.quarantine.entries:
        _print_quarantine(dataset)
    if dataset.quarantine.is_blocking:
        print("FAIL: critical quarantine rows present", file=sys.stderr)
        return 2

    if args.command == "check-dataset":
        return 0

    if args.command == "run":
        outcome = container.get_pipeline_service().run(dataset=dataset)
        _print_reconcile(outcome.engine, outcome.results)
        _print_persist(outcome)
        _print_demo(outcome.engine, outcome.results)
        print("OK: full run persisted")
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
    print(f"OK: practice {report.net_ok}/{report.total} net and {report.date_ok}/{report.total} date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
