"""Convenience facade over ReconciliationPipelineService via the DI container."""

from __future__ import annotations

from app.application.pipeline_service import PipelineOutcome
from app.config import Config
from app.container import build_container, compute_dataset_hash
from app.domain.models import Dataset


def dataset_hash(config: Config) -> str:
    return compute_dataset_hash(config)


def run_pipeline(
    config: Config,
    dataset: Dataset | None = None,
    persist: bool = True,
) -> PipelineOutcome:
    service = build_container(config).get_pipeline_service()
    return service.run(dataset=dataset, persist=persist)


__all__ = ["PipelineOutcome", "dataset_hash", "run_pipeline"]
