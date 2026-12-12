from __future__ import annotations

import argparse
import sys

from app.config import Config
from app.domain.payout import PayoutEngine
from app.domain.practice import report_lines, run_practice
from app.ingest.loader import TABLES, DatasetLoader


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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    parser.add_argument(
        "command",
        nargs="?",
        choices=("practice", "check-dataset"),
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
