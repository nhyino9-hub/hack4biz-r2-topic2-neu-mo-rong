from __future__ import annotations

import hashlib
from dataclasses import dataclass

from app.config import Config
from app.domain.kpi import KpiBundle, compute_kpis
from app.domain.reconciliation import ReconciliationEngine, ReconciledOrder
from app.ingest.loader import DatasetError, DatasetLoader
from app.persistence.store import PersistMeta, PersistStats, ReconciliationStore


@dataclass(frozen=True)
class PipelineOutcome:
    config: Config
    dataset: object
    engine: ReconciliationEngine
    results: list[ReconciledOrder]
    bundle: KpiBundle
    stats: PersistStats | None


def dataset_hash(config: Config) -> str:
    if not config.sqlite_path.exists():
        return "in-memory"
    return hashlib.sha256(config.sqlite_path.read_bytes()).hexdigest()


def run_pipeline(
    config: Config, dataset=None, persist: bool = True
) -> PipelineOutcome:
    dataset = dataset if dataset is not None else DatasetLoader(config).load()
    if dataset.quarantine.is_blocking:
        raise DatasetError("blocking quarantine rows present")
    engine = ReconciliationEngine(dataset, config.as_of_date)
    results = engine.reconcile_all()
    if dataset.quarantine.is_blocking:
        raise DatasetError("blocking quarantine rows present")
    bundle = compute_kpis(results, engine, config.as_of_date)

    stats = None
    if persist:
        store = ReconciliationStore(config.output_db)
        store.initialize()
        stats = store.persist(
            dataset,
            engine,
            results,
            bundle,
            PersistMeta(
                dataset_hash=dataset_hash(config),
                as_of_date=config.as_of_date,
                contract_version=config.contract_version,
                rule_version=config.rule_version,
            ),
        )
    return PipelineOutcome(
        config=config,
        dataset=dataset,
        engine=engine,
        results=results,
        bundle=bundle,
        stats=stats,
    )
