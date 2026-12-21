"""Composition root for backend dependency injection.

This is the single place where concrete Infrastructure adapters (SQLite queries,
SQLite store, dataset loader) are wired into Application services.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime, timezone

from app.application.ai_bridge_service import AiBridgeService
from app.application.ai_service import AiService
from app.application.cashflow_service import CashflowService
from app.application.channel_service import ChannelScoreService
from app.application.pipeline_service import ReconciliationPipelineService
from app.application.ports import (
    AiAdvisorPort,
    DatasetSource,
    MerchantReadRepository,
    ReconciliationWriter,
    WriteRepository,
)
from app.application.query_service import MerchantQueryService
from app.application.write_service import WriteService
from app.config import Config
from app.infrastructure.ai_adapters import HttpAiAdvisorAdapter, MockAiAdvisor
from app.infrastructure.ai_client import HttpAiClientAdapter
from app.ingest.loader import DatasetLoader
from app.persistence.queries import ReadQueries
from app.persistence.store import ReconciliationStore
from app.persistence.write_repository import SqliteWriteRepository
from app.pii import mask_text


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
    write_repository: WriteRepository | None = None
    ai_advisor: AiAdvisorPort | None = None

    def get_read_repository(self) -> MerchantReadRepository:
        if self.read_repository is not None:
            return self.read_repository
        return ReadQueries(self.config.output_db)

    def get_query_service(self) -> MerchantQueryService:
        return MerchantQueryService(repository=self.get_read_repository())

    def get_write_repository(self) -> WriteRepository:
        if self.write_repository is not None:
            return self.write_repository
        return SqliteWriteRepository(self.config.output_db)

    def _clock(self) -> str:
        return datetime.now(self.config.timezone).isoformat(timespec="seconds")

    def _utc_clock(self) -> str:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def get_write_service(self) -> WriteService:
        return WriteService(
            repository=self.get_write_repository(),
            read_repository=self.get_read_repository(),
            mask_text=mask_text,
            clock=self._clock,
        )

    def get_ai_advisor(self) -> AiAdvisorPort:
        if self.ai_advisor is not None:
            return self.ai_advisor
        if self.config.ai_mode == "http":
            return HttpAiAdvisorAdapter(
                self.config.ai_url,
                self.config.ai_timeout_seconds,
            )
        if self.config.ai_mode == "mock":
            return MockAiAdvisor()
        raise ValueError(f"unsupported AI mode: {self.config.ai_mode}")

    def get_ai_bridge_advisor(self) -> AiAdvisorPort:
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
            ai_advisor=self.get_ai_bridge_advisor(),
        )

    def get_ai_service(self) -> AiService:
        return AiService(
            repository=self.get_write_repository(),
            read_repository=self.get_read_repository(),
            advisor=self.get_ai_advisor(),
            mask_text=mask_text,
            clock=self._utc_clock,
        )

    def get_channel_score_service(self) -> ChannelScoreService:
        return ChannelScoreService(
            repository=self.get_read_repository(),
            write_service=self.get_write_service(),
            default_as_of=self.config.as_of_date.isoformat(),
        )

    def get_cashflow_service(self) -> CashflowService:
        return CashflowService(
            repository=self.get_read_repository(),
            write_repository=self.get_write_repository(),
            write_service=self.get_write_service(),
            advisor=self.get_ai_advisor(),
            mask_text=mask_text,
            clock=self._utc_clock,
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
    write_repository: WriteRepository | None = None,
    ai_advisor: AiAdvisorPort | None = None,
) -> AppContainer:
    resolved_config = config if config is not None else Config.from_env()
    return AppContainer(
        config=resolved_config,
        read_repository=read_repository,
        dataset_source=dataset_source,
        writer=writer,
        write_repository=write_repository,
        ai_advisor=ai_advisor,
    )
