"""Composition root for backend dependency injection.

This is the single place where concrete Infrastructure adapters (SQLite queries,
SQLite store, dataset loader) are wired into Application services.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from app.application.ai_bridge_service import AiBridgeService
from app.application.pipeline_service import ReconciliationPipelineService
from app.application.ports import (
    AiAdvisorPort,
    DatasetSource,
    MerchantReadRepository,
    ReconciliationWriter,
)
from app.application.query_service import MerchantQueryService
from app.config import Config
from app.infrastructure.ai_client import HttpAiClientAdapter
from app.ingest.loader import DatasetLoader
from app.persistence.queries import ReadQueries
from app.persistence.store import ReconciliationStore


def compute_dataset_hash(config: Config) -> str:
    if not config.sqlite_path.exists():
        return "in-memory"
    return hashlib.sha256(config.sqlite_path.read_bytes()).hexdigest()


@dataclass(frozen=True)
class AppContainer:
    config: Config
    read_repository: MerchantReadRepository | None = None
    dataset_source: DatasetSource | None = None
    writer: ReconciliationWriter | None = None
    ai_advisor: AiAdvisorPort | None = None

    def get_read_repository(self) -> MerchantReadRepository:
        if self.read_repository is not None:
            return self.read_repository
        return ReadQueries(self.config.output_db)

    def get_query_service(self) -> MerchantQueryService:
        return MerchantQueryService(repository=self.get_read_repository())

    def get_ai_advisor(self) -> AiAdvisorPort:
        if self.ai_advisor is not None:
            return self.ai_advisor
        return HttpAiClientAdapter(
            base_url=self.config.ai_url,
            internal_api_key=self.config.ai_internal_key,
            timeout_seconds=self.config.ai_http_timeout_seconds,
        )

    def get_ai_bridge_service(self) -> AiBridgeService:
        return AiBridgeService(
            repository=self.get_read_repository(),
            ai_advisor=self.get_ai_advisor(),
        )

    def get_dataset_source(self) -> DatasetSource:
        if self.dataset_source is not None:
            return self.dataset_source
        return DatasetLoader(self.config)

    def get_writer(self) -> ReconciliationWriter:
        if self.writer is not None:
            return self.writer
        return ReconciliationStore(self.config.output_db)

    def get_pipeline_service(self) -> ReconciliationPipelineService:
        return ReconciliationPipelineService(
            config=self.config,
            dataset_source=self.get_dataset_source(),
            writer=self.get_writer(),
            dataset_hash_provider=lambda: compute_dataset_hash(self.config),
        )


def build_container(
    config: Config | None = None,
    *,
    read_repository: MerchantReadRepository | None = None,
    dataset_source: DatasetSource | None = None,
    writer: ReconciliationWriter | None = None,
    ai_advisor: AiAdvisorPort | None = None,
) -> AppContainer:
    resolved_config = config if config is not None else Config.from_env()
    return AppContainer(
        config=resolved_config,
        read_repository=read_repository,
        dataset_source=dataset_source,
        writer=writer,
        ai_advisor=ai_advisor,
    )
