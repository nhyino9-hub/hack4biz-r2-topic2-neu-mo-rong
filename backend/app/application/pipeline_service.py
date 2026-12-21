"""Application pipeline use-case: ingest -> reconcile -> KPI -> persist."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from app.application.errors import DatasetError
from app.application.ports import (
    DatasetSource,
    PersistMeta,
    PersistStats,
    ReconciliationWriter,
)
from app.config import Config
from app.domain.kpi import KpiBundle, compute_kpis
from app.domain.models import Dataset
from app.domain.reconciliation import ReconciledOrder, ReconciliationEngine


@dataclass(frozen=True)
class PipelineOutcome:
    config: Config
    dataset: Dataset
    engine: ReconciliationEngine
    results: list[ReconciledOrder]
    bundle: KpiBundle
    stats: PersistStats | None


class ReconciliationPipelineService:
    """Runs the end-to-end reconciliation pipeline using injected I/O ports."""

    def __init__(
        self,
        config: Config,
        dataset_source: DatasetSource,
        writer: ReconciliationWriter,
        dataset_hash_provider: Callable[[], str],
    ) -> None:
        self._config = config
        self._dataset_source = dataset_source
        self._writer = writer
        self._dataset_hash_provider = dataset_hash_provider

    def run(
        self,
        dataset: Dataset | None = None,
        persist: bool = True,
    ) -> PipelineOutcome:
        loaded = dataset if dataset is not None else self._dataset_source.load()
        if loaded.quarantine.is_blocking:
            raise DatasetError("blocking quarantine rows present")

        engine = ReconciliationEngine(loaded, self._config.as_of_date)
        results = engine.reconcile_all()
        if loaded.quarantine.is_blocking:
            raise DatasetError("blocking quarantine rows present")

        bundle = compute_kpis(results, engine, self._config.as_of_date)

        stats: PersistStats | None = None
        if persist:
            self._writer.initialize()
            stats = self._writer.persist(
                loaded,
                engine,
                results,
                bundle,
                PersistMeta(
                    dataset_hash=self._dataset_hash_provider(),
                    as_of_date=self._config.as_of_date,
                    contract_version=self._config.contract_version,
                    rule_version=self._config.rule_version,
                ),
            )

        return PipelineOutcome(
            config=self._config,
            dataset=loaded,
            engine=engine,
            results=results,
            bundle=bundle,
            stats=stats,
        )
