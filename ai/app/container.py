"""Composition root for the DOSANA AI Service (wires all 4 layers & 3 pluggable V2 ports)."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

import httpx

from app.application.advisor_service import OrderAdvisorService
from app.application.assistant_service import AssistantService
from app.application.faq_matcher import FaqMatcher
from app.application.harness import FastSlowHarness
from app.application.ports import (
    EmbeddingPort,
    FastDecisionPort,
    InvestigationRuntimePort,
    KnowledgeRetrieverPort,
    LlmProviderPort,
    SandboxRunnerPort,
    SlowReasonerPort,
    ToolGatewayPort,
)
from app.application.summary_service import SummaryAdvisorService
from app.application.vpbank_service import VpbankAdvisorService
from app.config import AiConfig
from app.infrastructure.gemini_adapter import GeminiFastAdapter, GeminiSlowAdapter
from app.infrastructure.knowledge.retriever import LocalKnowledgeRetriever
from app.infrastructure.local_dataset_tools import LocalDatasetToolAdapter
from app.infrastructure.mock_adapters import (
    MockFastDecisionAdapter,
    MockSlowReasonerAdapter,
)
from app.infrastructure.mock_llm import MockLlmAdapter
from app.infrastructure.openai_embedding import OpenAiEmbeddingAdapter
from app.infrastructure.openrouter_adapter import (
    OpenRouterFastAdapter,
    OpenRouterSlowAdapter,
)
from app.infrastructure.python_harness_runtime import PythonAgentHarnessRuntime
from app.infrastructure.sqlite_sandbox import SqliteMemorySandboxAdapter

logger = logging.getLogger(__name__)


@dataclass
class AiContainer:
    config: AiConfig
    llm_provider: LlmProviderPort | None = None
    fast_port: FastDecisionPort | None = None
    slow_port: SlowReasonerPort | None = None
    knowledge_retriever: KnowledgeRetrieverPort | None = None
    embedding_port: EmbeddingPort | None = None
    tool_gateway: ToolGatewayPort | None = None
    sandbox_runner: SandboxRunnerPort | None = None
    investigation_runtime: InvestigationRuntimePort | None = None
    _http_client: httpx.Client | None = field(default=None, init=False, repr=False)
    _harness: FastSlowHarness | None = field(default=None, init=False, repr=False)
    _advisor_service: OrderAdvisorService | None = field(default=None, init=False, repr=False)
    _vpbank_service: VpbankAdvisorService | None = field(default=None, init=False, repr=False)
    _summary_service: SummaryAdvisorService | None = field(default=None, init=False, repr=False)
    _faq_matcher: FaqMatcher | None = field(default=None, init=False, repr=False)
    _assistant_service: AssistantService | None = field(default=None, init=False, repr=False)

    def _get_http_client(self) -> httpx.Client:
        if self._http_client is None:
            self._http_client = httpx.Client(
                transport=httpx.HTTPTransport(retries=0),
                timeout=float(self.config.timeout_seconds),
            )
        return self._http_client

    def close(self) -> None:
        if self._http_client is not None:
            self._http_client.close()
            self._http_client = None

    def get_llm_provider(self) -> LlmProviderPort:
        if self.llm_provider is not None:
            return self.llm_provider
        return MockLlmAdapter()

    def get_fast_port(self) -> FastDecisionPort:
        if self.fast_port is not None:
            return self.fast_port
        api_key = self.config.resolve_api_key()
        if self.config.provider == "gemini" and api_key:
            self.fast_port = GeminiFastAdapter(
                client=self._get_http_client(),
                api_key=api_key,
                model_name=self.config.fast_model,
                temperature=self.config.temperature,
                max_tokens=min(self.config.max_tokens, 800),
            )
        elif self.config.provider == "openrouter" and api_key:
            self.fast_port = OpenRouterFastAdapter(
                client=self._get_http_client(),
                base_url=self.config.openrouter_base_url,
                api_key=api_key,
                model_name=self.config.fast_model,
                app_name=self.config.openrouter_app_name,
                site_url=self.config.openrouter_site_url,
                temperature=self.config.temperature,
                max_tokens=min(self.config.max_tokens, 800),
            )
        else:
            self.fast_port = MockFastDecisionAdapter()
        return self.fast_port

    def get_slow_port(self) -> SlowReasonerPort:
        if self.slow_port is not None:
            return self.slow_port
        api_key = self.config.resolve_api_key()
        if self.config.provider == "gemini" and api_key:
            self.slow_port = GeminiSlowAdapter(
                client=self._get_http_client(),
                api_key=api_key,
                model_name=self.config.slow_model,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
            )
        elif self.config.provider == "openrouter" and api_key:
            self.slow_port = OpenRouterSlowAdapter(
                client=self._get_http_client(),
                base_url=self.config.openrouter_base_url,
                api_key=api_key,
                model_name=self.config.slow_model,
                app_name=self.config.openrouter_app_name,
                site_url=self.config.openrouter_site_url,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
            )
        else:
            self.slow_port = MockSlowReasonerAdapter()
        return self.slow_port

    def get_knowledge_retriever(self) -> KnowledgeRetrieverPort:
        if self.knowledge_retriever is None:
            self.knowledge_retriever = LocalKnowledgeRetriever()
        return self.knowledge_retriever

    def get_embedding_port(self) -> EmbeddingPort | None:
        if self.embedding_port is not None:
            return self.embedding_port
        if self.config.provider == "mock":
            return None
        if self.config.openai_api_key:
            self.embedding_port = OpenAiEmbeddingAdapter(
                client=self._get_http_client(),
                api_key=self.config.openai_api_key,
                base_url=self.config.openai_base_url,
                model_name=self.config.embedding_model,
            )
            return self.embedding_port
        if self.config.provider == "openrouter" and self.config.openrouter_api_key:
            model = self.config.embedding_model
            if "/" not in model:
                model = f"openai/{model}"
            self.embedding_port = OpenAiEmbeddingAdapter(
                client=self._get_http_client(),
                api_key=self.config.openrouter_api_key,
                base_url=self.config.openrouter_base_url,
                model_name=model,
                extra_headers={"X-Title": self.config.openrouter_app_name},
            )
            return self.embedding_port
        return None

    def get_faq_matcher(self) -> FaqMatcher:
        if self._faq_matcher is None:
            self._faq_matcher = FaqMatcher(embedding_port=self.get_embedding_port())
        return self._faq_matcher

    def get_tool_gateway(self) -> ToolGatewayPort:
        if self.tool_gateway is None:
            self.tool_gateway = LocalDatasetToolAdapter()
        return self.tool_gateway

    def get_sandbox_runner(self) -> SandboxRunnerPort:
        if self.sandbox_runner is None:
            self.sandbox_runner = SqliteMemorySandboxAdapter()
        return self.sandbox_runner

    def get_investigation_runtime(self) -> InvestigationRuntimePort:
        if self.investigation_runtime is None:
            self.investigation_runtime = PythonAgentHarnessRuntime(
                tool_gateway=self.get_tool_gateway(),
                sandbox=self.get_sandbox_runner(),
                knowledge_retriever=self.get_knowledge_retriever(),
                slow_reasoner=self.get_slow_port(),
                use_llm_enrichment=(self.config.provider != "mock" and bool(self.config.resolve_api_key())),
            )
        return self.investigation_runtime

    def get_harness(self) -> FastSlowHarness:
        if self._harness is None:
            effective_cfg = self.config
            if self.config.provider != "mock" and not self.config.resolve_api_key():
                # Safe fallback to mock mode when API key is missing
                env_var = (
                    "OPENROUTER_API_KEY"
                    if self.config.provider == "openrouter"
                    else "GEMINI_API_KEY"
                )
                logger.warning(
                    "AI_PROVIDER=%s is set but %s is missing; falling back to mock mode.",
                    self.config.provider,
                    env_var,
                )
                effective_cfg = AiConfig(
                    provider="mock",
                    model=self.config.model,
                    timeout_seconds=self.config.timeout_seconds,
                    internal_api_key=self.config.internal_api_key,
                    fast_model=self.config.fast_model,
                    slow_model=self.config.slow_model,
                    temperature=self.config.temperature,
                    max_tokens=self.config.max_tokens,
                )
            self._harness = FastSlowHarness(
                config=effective_cfg,
                fast_port=self.get_fast_port(),
                slow_port=self.get_slow_port(),
            )
        return self._harness

    def get_advisor_service(self) -> OrderAdvisorService:
        if self._advisor_service is None:
            # Preserve Story 1.1 legacy injection behavior when llm_provider is explicitly passed
            if self.llm_provider is not None and self.fast_port is None and self.slow_port is None:
                self._advisor_service = OrderAdvisorService(llm_provider=self.llm_provider)
            else:
                self._advisor_service = OrderAdvisorService(
                    harness=self.get_harness(),
                    knowledge_retriever=self.get_knowledge_retriever(),
                )
        return self._advisor_service

    def get_vpbank_service(self) -> VpbankAdvisorService:
        if self._vpbank_service is None:
            self._vpbank_service = VpbankAdvisorService(
                harness=self.get_harness(),
                knowledge_retriever=self.get_knowledge_retriever(),
            )
        return self._vpbank_service

    def get_summary_service(self) -> SummaryAdvisorService:
        if self._summary_service is None:
            self._summary_service = SummaryAdvisorService(harness=self.get_harness())
        return self._summary_service

    def get_assistant_service(self) -> AssistantService:
        if self._assistant_service is None:
            self._assistant_service = AssistantService(
                harness=self.get_harness(),
                tool_gateway=self.get_tool_gateway(),
                investigation_runtime=self.get_investigation_runtime(),
                order_advisor=self.get_advisor_service(),
                vpbank_advisor=self.get_vpbank_service(),
                knowledge_retriever=self.get_knowledge_retriever(),
                sandbox_runner=self.get_sandbox_runner(),
                faq_matcher=self.get_faq_matcher(),
            )
        return self._assistant_service


def build_ai_container(
    config: AiConfig | None = None,
    *,
    llm_provider: LlmProviderPort | None = None,
    fast_port: FastDecisionPort | None = None,
    slow_port: SlowReasonerPort | None = None,
    knowledge_retriever: KnowledgeRetrieverPort | None = None,
    embedding_port: EmbeddingPort | None = None,
    tool_gateway: ToolGatewayPort | None = None,
    sandbox_runner: SandboxRunnerPort | None = None,
    investigation_runtime: InvestigationRuntimePort | None = None,
) -> AiContainer:
    resolved = config if config is not None else AiConfig.from_env()
    return AiContainer(
        config=resolved,
        llm_provider=llm_provider,
        fast_port=fast_port,
        slow_port=slow_port,
        knowledge_retriever=knowledge_retriever,
        embedding_port=embedding_port,
        tool_gateway=tool_gateway,
        sandbox_runner=sandbox_runner,
        investigation_runtime=investigation_runtime,
    )
