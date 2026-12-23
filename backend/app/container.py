"""Composition root for backend dependency injection.

This is the single place where concrete Infrastructure adapters (SQLite queries,
SQLite store, dataset loader) are wired into Application services.
"""

from __future__ import annotations

import hashlib
import threading
import weakref
from collections import OrderedDict
from dataclasses import dataclass
from typing import Any

from app.application.ai_bridge_service import AiBridgeService
from app.application.auth_service import AuthService
from app.application.ops_service import OperationsService
from app.application.pipeline_service import ReconciliationPipelineService
from app.application.ports import (
    AiAdvisorPort,
    ConsentWriteRepository,
    ContractSource,
    DatasetSource,
    MerchantReadRepository,
    NotificationPort,
    OpsWriteRepository,
    ReconciliationWriter,
    ZaloBotClientPort,
)
from app.application.query_service import MerchantQueryService
from app.application.zalo_bot_service import ZaloBotService
from app.config import Config
from app.infrastructure.ai_client import HttpAiClientAdapter
from app.infrastructure.google_verifier import GoogleTokenInfoVerifier
from app.infrastructure.notifier import (
    MAX_NOTIFIER_TIMEOUT_SECONDS,
    MIN_NOTIFIER_TIMEOUT_SECONDS,
    HttpNotificationAdapter,
)
from app.infrastructure.zalo_bot_client import HttpZaloBotClient
from app.ingest.loader import CsvContractSource, DatasetLoader
from app.persistence.consent_store import SqliteConsentStore
from app.persistence.ops_store import SqliteOpsStore
from app.persistence.queries import ReadQueries
from app.persistence.store import ReconciliationStore

_SHARED_OPS_REGISTRY_LOCK = threading.Lock()
_SHARED_OPS_STATE_BY_DB: dict[str, dict[str, Any]] = {}
_SHARED_ZALO_STATE_BY_DB: dict[str, dict[str, Any]] = {}
_SHARED_ZALO_STATE_BY_CLIENT: weakref.WeakKeyDictionary[Any, dict[str, Any]] = (
    weakref.WeakKeyDictionary()
)


def _new_zalo_state() -> dict[str, Any]:
    return {
        "lock": threading.Lock(),
        "seen_message_ids": OrderedDict(),
        "chat_merchants": OrderedDict(),
        "chat_histories": OrderedDict(),
    }


def _get_shared_ops_state(db_key: str) -> dict[str, Any]:
    with _SHARED_OPS_REGISTRY_LOCK:
        state = _SHARED_OPS_STATE_BY_DB.get(db_key)
        if state is None:
            state = {}
            _SHARED_OPS_STATE_BY_DB[db_key] = state
        return state


def _get_shared_zalo_state(db_key: str) -> dict[str, Any]:
    with _SHARED_OPS_REGISTRY_LOCK:
        state = _SHARED_ZALO_STATE_BY_DB.get(db_key)
        if state is None:
            state = _new_zalo_state()
            _SHARED_ZALO_STATE_BY_DB[db_key] = state
        return state


def _get_shared_zalo_state_for_client(client: Any) -> dict[str, Any]:
    with _SHARED_OPS_REGISTRY_LOCK:
        try:
            state = _SHARED_ZALO_STATE_BY_CLIENT.get(client)
            if state is None:
                state = _new_zalo_state()
                _SHARED_ZALO_STATE_BY_CLIENT[client] = state
            return state
        except TypeError:
            return _new_zalo_state()


def _parse_merchant_chat_map(raw: str) -> dict[str, str]:
    """Invert ZALO_BOT_CHAT_MERCHANT_MAP ('chat:merchant,...') into merchant_id -> chat_id."""
    merchant_to_chat: dict[str, str] = {}
    for item in (raw or "").split(","):
        part = item.strip()
        if not part or ":" not in part:
            continue
        chat_id, merchant_id = part.split(":", 1)
        c_clean = chat_id.strip()
        m_clean = merchant_id.strip()
        if c_clean and m_clean and m_clean not in merchant_to_chat:
            merchant_to_chat[m_clean] = c_clean
    return merchant_to_chat


def compute_dataset_hash(config: Config) -> str:
    if not config.sqlite_path.exists():
        return "in-memory"
    return hashlib.sha256(config.sqlite_path.read_bytes()).hexdigest()


@dataclass(frozen=True)
class AppContainer:
    config: Config
    read_repository: MerchantReadRepository | None = None
    consent_writer: ConsentWriteRepository | None = None
    contract_source: ContractSource | None = None
    dataset_source: DatasetSource | None = None
    writer: ReconciliationWriter | None = None
    ai_advisor: AiAdvisorPort | None = None
    auth_service: AuthService | None = None
    ops_store: OpsWriteRepository | None = None
    notifier: NotificationPort | None = None
    ops_service: OperationsService | None = None
    zalo_bot_client: ZaloBotClientPort | None = None
    zalo_bot_service: ZaloBotService | None = None

    def get_read_repository(self) -> MerchantReadRepository:
        if self.read_repository is not None:
            return self.read_repository
        return ReadQueries(self.config.output_db)

    def get_consent_writer(self) -> ConsentWriteRepository:
        if self.consent_writer is not None:
            return self.consent_writer
        return SqliteConsentStore(self.config.output_db)

    def get_auth_service(self) -> AuthService:
        if self.auth_service is not None:
            return self.auth_service
        verifier = (
            GoogleTokenInfoVerifier(expected_client_id=self.config.google_client_id)
            if (self.config.google_client_id and self.config.google_verify_online)
            else None
        )
        return AuthService(
            secret=self.config.auth_secret,
            demo_enabled=self.config.auth_demo_enabled,
            google_client_id=self.config.google_client_id,
            repository=self.get_read_repository(),
            google_verifier=verifier,
        )

    def get_contract_source(self) -> ContractSource:
        if self.contract_source is not None:
            return self.contract_source
        return CsvContractSource(self.config)

    def get_query_service(self) -> MerchantQueryService:
        return MerchantQueryService(
            repository=self.get_read_repository(),
            contract_source=self.get_contract_source(),
            default_as_of_date=self.config.as_of_date,
        )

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
            consent_writer=self.get_consent_writer(),
        )

    def get_ops_store(self) -> OpsWriteRepository:
        if self.ops_store is not None:
            return self.ops_store
        return SqliteOpsStore(self.config.output_db)

    def get_zalo_bot_client(self) -> ZaloBotClientPort:
        if self.zalo_bot_client is not None:
            return self.zalo_bot_client
        return HttpZaloBotClient(
            bot_token=self.config.zalo_bot_token,
            api_base_url=self.config.zalo_bot_api_base_url,
            timeout_seconds=max(self.config.alert_webhook_timeout_seconds, 5.0),
        )

    def _get_notifier_zalo_bot_client(self) -> ZaloBotClientPort:
        if self.zalo_bot_client is not None:
            return self.zalo_bot_client
        bounded_timeout = max(
            MIN_NOTIFIER_TIMEOUT_SECONDS,
            min(float(self.config.alert_webhook_timeout_seconds), MAX_NOTIFIER_TIMEOUT_SECONDS),
        )
        return HttpZaloBotClient(
            bot_token=self.config.zalo_bot_token,
            api_base_url=self.config.zalo_bot_api_base_url,
            timeout_seconds=bounded_timeout,
        )

    def get_notifier(self) -> NotificationPort:
        if self.notifier is not None:
            return self.notifier
        return HttpNotificationAdapter(
            zalo_webhook_url=self.config.zalo_webhook_url,
            email_webhook_url=self.config.email_webhook_url,
            timeout_seconds=self.config.alert_webhook_timeout_seconds,
            zalo_bot_client=self._get_notifier_zalo_bot_client(),
            zalo_default_chat_id=self.config.zalo_bot_default_chat_id,
            zalo_default_merchant_id=self.config.zalo_bot_default_merchant_id,
            merchant_chat_map=_parse_merchant_chat_map(
                self.config.zalo_bot_chat_merchant_map
            ),
            allowlist_enabled=bool(self.config.zalo_bot_chat_merchant_map.strip()),
        )

    def get_zalo_bot_service(self) -> ZaloBotService:
        if self.zalo_bot_service is not None:
            return self.zalo_bot_service
        if self.zalo_bot_client is not None:
            shared_state = _get_shared_zalo_state_for_client(self.zalo_bot_client)
        else:
            shared_state = _get_shared_zalo_state(str(self.config.output_db.resolve()))
        return ZaloBotService(
            repository=self.get_read_repository(),
            ai_bridge=self.get_ai_bridge_service(),
            ops_service=self.get_ops_service(),
            zalo_client=self.get_zalo_bot_client(),
            consent_writer=self.get_consent_writer(),
            webhook_secret=self.config.zalo_bot_webhook_secret,
            default_merchant_id=self.config.zalo_bot_default_merchant_id,
            default_chat_id=self.config.zalo_bot_default_chat_id,
            chat_merchant_map=self.config.zalo_bot_chat_merchant_map,
            bot_display_name=self.config.zalo_bot_display_name,
            as_of_date=self.config.as_of_date.isoformat(),
            api_base_url=self.config.zalo_bot_api_base_url,
            shared_state=shared_state,
        )

    def get_ops_service(self) -> OperationsService:
        if self.ops_service is not None:
            return self.ops_service
        db_key = (
            f"custom:{id(self.ops_store)}"
            if self.ops_store is not None
            else str(self.config.output_db.resolve())
        )
        return OperationsService(
            ops_store=self.get_ops_store(),
            notifier=self.get_notifier(),
            tz=self.config.timezone,
            shared_state=_get_shared_ops_state(db_key),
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
    consent_writer: ConsentWriteRepository | None = None,
    contract_source: ContractSource | None = None,
    dataset_source: DatasetSource | None = None,
    writer: ReconciliationWriter | None = None,
    ai_advisor: AiAdvisorPort | None = None,
    auth_service: AuthService | None = None,
    ops_store: OpsWriteRepository | None = None,
    notifier: NotificationPort | None = None,
    ops_service: OperationsService | None = None,
    zalo_bot_client: ZaloBotClientPort | None = None,
    zalo_bot_service: ZaloBotService | None = None,
) -> AppContainer:
    resolved_config = config if config is not None else Config.from_env()
    return AppContainer(
        config=resolved_config,
        read_repository=read_repository,
        consent_writer=consent_writer,
        contract_source=contract_source,
        dataset_source=dataset_source,
        writer=writer,
        ai_advisor=ai_advisor,
        auth_service=auth_service,
        ops_store=ops_store,
        notifier=notifier,
        ops_service=ops_service,
        zalo_bot_client=zalo_bot_client,
        zalo_bot_service=zalo_bot_service,
    )
