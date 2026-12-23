"""Application service orchestrating Flow 1 AI explanation and draft generation."""

from __future__ import annotations

import time
from typing import Any

from app.application.errors import ConsentRequiredError, DraftLockedError, ProviderCallError
from app.application.harness import ESCALATION_CONFIDENCE_THRESHOLD, FastSlowHarness
from app.application.ports import KnowledgeRetrieverPort, LlmProviderPort
from app.domain.fallbacks import (
    build_draft_fallback,
    build_explain_fallback,
    build_in_transit_or_none_explanation,
)
from app.domain.guardrails import (
    extract_order_consent,
    has_deterministic_prompt_injection,
    is_ambiguous_order,
    mask_output_text,
    resolve_ai_consent,
    validate_flow1_output,
)
from app.domain.models import (
    DraftResult,
    DraftType,
    ExplanationResult,
    HypothesisItem,
    OrderContext,
    check_draft_allowed,
)
from app.domain.prompts import (
    SYSTEM_PROMPT_BASE,
    build_draft_prompt,
    build_explain_prompt,
)

_EXPLAIN_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "what_happened": {"type": "string"},
        "why": {"type": "string"},
        "next_step": {"type": "string"},
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
        "hypotheses": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "statement": {"type": "string"},
                    "evidence_ids": {"type": "array", "items": {"type": "string"}},
                    "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
                },
                "required": ["statement", "evidence_ids", "confidence"],
            },
        },
    },
    "required": ["what_happened", "why", "next_step", "confidence", "hypotheses"],
}

_DRAFT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "draft_type": {"type": "string", "enum": ["claim", "refund", "journal"]},
        "content": {"type": "string"},
    },
    "required": ["draft_type", "content"],
}


class OrderAdvisorService:
    """Dual-Track Fast/Slow + RAG Flow 1 service (backward-compatible with legacy LlmProviderPort)."""

    def __init__(
        self,
        *,
        llm_provider: LlmProviderPort | None = None,
        harness: FastSlowHarness | None = None,
        knowledge_retriever: KnowledgeRetrieverPort | None = None,
    ) -> None:
        self._llm = llm_provider
        self._harness = harness
        self._rag = knowledge_retriever

    def _allowlist(self, order: OrderContext) -> list[str]:
        return [order.order_id, order.merchant_id, *(ev.record_id for ev in order.evidence)]

    def _ensure_consent(self, order: OrderContext, action_label: str) -> None:
        if not resolve_ai_consent(extract_order_consent(order)):
            raise ConsentRequiredError(f"Cần bật đồng ý AI trước khi {action_label}.")

    def explain_order(self, order: OrderContext) -> ExplanationResult:
        t0 = time.monotonic()
        self._ensure_consent(order, "tạo giải thích")

        # Legacy injected LlmProviderPort path (preserves test_ai_architecture.py DI contract)
        if self._llm is not None and self._harness is None:
            summary = self._llm.generate_text(build_explain_prompt(order))
            return ExplanationResult(
                what_happened=summary,
                why=f"Nguyên nhân đối soát: {order.root_cause_code}.",
                next_step=(
                    "Chờ hết hạn quyết toán, không khiếu nại."
                    if order.root_cause_code == "IN_TRANSIT"
                    else f"Kiểm tra bằng chứng và trình duyệt cấp {order.approval_level}."
                ),
                model="custom-llm",
                fallback_used=False,
            )

        # Branch 0: Deterministic 0-LLM fast path for IN_TRANSIT / NONE
        if order.root_cause_code in ("IN_TRANSIT", "NONE"):
            result = build_in_transit_or_none_explanation(order)
            if self._harness is not None:
                self._harness.emit_trace(
                    endpoint="/v1/explain",
                    merchant_id=order.merchant_id,
                    order_id=order.order_id,
                    root_cause_code=order.root_cause_code,
                    route_taken="deterministic_fast_path",
                    total_latency_ms=int((time.monotonic() - t0) * 1000),
                )
            return result

        if self._harness is None:
            return build_explain_fallback(order, model="deterministic-fallback", fallback_used=True)

        # In mock mode, return richly grounded Vietnamese explanation with model="mock"
        if self._harness.is_mock:
            res = build_explain_fallback(order, model="mock", fallback_used=False)
            self._harness.emit_trace(
                endpoint="/v1/explain",
                merchant_id=order.merchant_id,
                order_id=order.order_id,
                root_cause_code=order.root_cause_code,
                route_taken="mock_fast_slow",
                escalated_to_slow=is_ambiguous_order(order),
                total_latency_ms=int((time.monotonic() - t0) * 1000),
            )
            return res

        deadline = self._harness.start_deadline()
        allowlist = self._allowlist(order)
        ambiguous = is_ambiguous_order(order)
        escalated = ambiguous
        rag_chunks = []
        route = "system1_fast"

        try:
            # Prompt injection screen via System 1 Noul
            raw_ctx = build_explain_prompt(order)
            if self._harness.screen_injection(raw_ctx, remaining_seconds=self._harness.remaining(deadline)):
                self._harness.emit_trace(
                    endpoint="/v1/explain",
                    merchant_id=order.merchant_id,
                    order_id=order.order_id,
                    root_cause_code=order.root_cause_code,
                    route_taken="injection_blocked",
                    fallback_used=True,
                    fallback_reason="prompt_injection",
                    total_latency_ms=int((time.monotonic() - t0) * 1000),
                )
                return build_explain_fallback(order)

            if not ambiguous:
                data = self._harness.run_fast_json(
                    system_prompt=SYSTEM_PROMPT_BASE,
                    user_prompt=raw_ctx,
                    json_schema=_EXPLAIN_SCHEMA,
                    schema_name="explain_order",
                    remaining_seconds=self._harness.remaining(deadline),
                )
                conf_label = str(data.get("confidence", "high")).lower()
                if conf_label == "low":
                    escalated = True
            else:
                choice_res = self._harness.run_choice(
                    raw_ctx,
                    [order.root_cause_code, "FEE_VARIANCE", "MISSING_EVIDENCE", "SETTLEMENT_MISSING"],
                    "Xếp hạng giả thuyết nguyên nhân đối soát khả dĩ nhất",
                    remaining_seconds=self._harness.remaining(deadline),
                )
                if choice_res.confidence < ESCALATION_CONFIDENCE_THRESHOLD:
                    escalated = True
                data = {}

            if escalated:
                route = "escalated_s1_to_s2"
                if self._rag is not None:
                    rag_chunks = self._rag.retrieve(
                        "reconciliation_playbook",
                        keys={"root_cause_code": order.root_cause_code},
                        query=order.root_cause_code,
                        top_k=3,
                    )
                user_prompt = build_explain_prompt(order, rag_chunks=rag_chunks)
                data = self._harness.run_slow_json(
                    system_prompt=SYSTEM_PROMPT_BASE,
                    user_prompt=user_prompt,
                    json_schema=_EXPLAIN_SCHEMA,
                    schema_name="explain_order_deep",
                    remaining_seconds=self._harness.remaining(deadline),
                    escalated=True,
                )

            what = mask_output_text(str(data.get("what_happened", "")).strip(), allowlist=allowlist)
            why = mask_output_text(str(data.get("why", "")).strip(), allowlist=allowlist)
            nxt = mask_output_text(str(data.get("next_step", "")).strip(), allowlist=allowlist)
            conf = str(data.get("confidence", "medium" if escalated else "high"))
            if conf not in ("high", "medium", "low"):
                conf = "medium"

            raw_hyps = data.get("hypotheses")
            if not isinstance(raw_hyps, list):
                raw_hyps = []
            hyps: list[HypothesisItem] = []
            hyp_eids: list[str] = []
            for h in raw_hyps:
                if not isinstance(h, dict):
                    continue
                eids = tuple(str(e) for e in (h.get("evidence_ids") or ()) if e)
                hyp_eids.extend(eids)
                h_conf = str(h.get("confidence", "medium"))
                if h_conf not in ("high", "medium", "low"):
                    h_conf = "medium"
                hyps.append(
                    HypothesisItem(
                        statement=mask_output_text(str(h.get("statement", "")).strip(), allowlist=allowlist),
                        evidence_ids=eids,
                        confidence=h_conf,  # type: ignore[arg-type]
                    )
                )

            guard = validate_flow1_output(
                order,
                [what, why, nxt, *(h.statement for h in hyps)],
                hypothesis_evidence_ids=hyp_eids,
            )
            if not guard.passed or not what or not why or not nxt:
                self._harness.emit_trace(
                    endpoint="/v1/explain",
                    merchant_id=order.merchant_id,
                    order_id=order.order_id,
                    root_cause_code=order.root_cause_code,
                    route_taken=route,
                    escalated_to_slow=escalated,
                    rag_doc_ids=[c.doc_id for c in rag_chunks],
                    guardrail_failures=guard.failures,
                    fallback_used=True,
                    fallback_reason="guardrail_failed",
                    total_latency_ms=int((time.monotonic() - t0) * 1000),
                )
                return build_explain_fallback(order)

            chosen_model = (
                self._harness.effective_slow_model()
                if escalated
                else self._harness.effective_fast_model()
            )
            self._harness.emit_trace(
                endpoint="/v1/explain",
                merchant_id=order.merchant_id,
                order_id=order.order_id,
                root_cause_code=order.root_cause_code,
                route_taken=route,
                escalated_to_slow=escalated,
                rag_doc_ids=[c.doc_id for c in rag_chunks],
                total_latency_ms=int((time.monotonic() - t0) * 1000),
            )
            return ExplanationResult(
                what_happened=what,
                why=why,
                next_step=nxt,
                confidence=conf,  # type: ignore[arg-type]
                hypotheses=tuple(hyps),
                model=chosen_model,
                fallback_used=False,
            )
        except (ProviderCallError, KeyError, TypeError, ValueError, AttributeError) as exc:
            reason = exc.reason if isinstance(exc, ProviderCallError) else type(exc).__name__
            self._harness.emit_trace(
                endpoint="/v1/explain",
                merchant_id=order.merchant_id,
                order_id=order.order_id,
                root_cause_code=order.root_cause_code,
                route_taken=route,
                escalated_to_slow=escalated,
                fallback_used=True,
                fallback_reason=reason,
                total_latency_ms=int((time.monotonic() - t0) * 1000),
            )
            return build_explain_fallback(order)

    def generate_draft(self, order: OrderContext, draft_type: DraftType) -> DraftResult:
        t0 = time.monotonic()
        self._ensure_consent(order, "soạn bản nháp")
        lock_reason = check_draft_allowed(order, draft_type)
        if lock_reason is not None:
            raise DraftLockedError(lock_reason)

        if self._llm is not None and self._harness is None:
            content = self._llm.generate_text(build_draft_prompt(order, draft_type))
            return DraftResult(
                draft_type=draft_type,
                content=content,
                model="custom-llm",
                fallback_used=False,
            )

        if self._harness is None:
            return build_draft_fallback(order, draft_type)

        if self._harness.is_mock:
            res = build_draft_fallback(order, draft_type, model="mock", fallback_used=False)
            self._harness.emit_trace(
                endpoint="/v1/draft",
                merchant_id=order.merchant_id,
                order_id=order.order_id,
                root_cause_code=order.root_cause_code,
                route_taken="mock_system2",
                total_latency_ms=int((time.monotonic() - t0) * 1000),
            )
            return res

        deadline = self._harness.start_deadline()
        allowlist = self._allowlist(order)
        rag_chunks = (
            self._rag.retrieve(
                "reconciliation_playbook",
                keys={"root_cause_code": order.root_cause_code, "draft_type": draft_type},
                query=f"{order.root_cause_code} {draft_type}",
                top_k=3,
            )
            if self._rag is not None
            else []
        )
        try:
            prompt = build_draft_prompt(order, draft_type, rag_chunks=rag_chunks)
            raw_evidence_text = "\n".join(item.summary for item in order.evidence)
            if has_deterministic_prompt_injection(raw_evidence_text) or self._harness.screen_injection(
                prompt, remaining_seconds=self._harness.remaining(deadline)
            ):
                self._harness.emit_trace(
                    endpoint="/v1/draft",
                    merchant_id=order.merchant_id,
                    order_id=order.order_id,
                    root_cause_code=order.root_cause_code,
                    route_taken="injection_blocked",
                    fallback_used=True,
                    fallback_reason="prompt_injection",
                    total_latency_ms=int((time.monotonic() - t0) * 1000),
                )
                return build_draft_fallback(order, draft_type)
            data = self._harness.run_slow_json(
                system_prompt=SYSTEM_PROMPT_BASE,
                user_prompt=prompt,
                json_schema=_DRAFT_SCHEMA,
                schema_name="draft_document",
                remaining_seconds=self._harness.remaining(deadline),
            )
            content = mask_output_text(str(data.get("content", "")).strip(), allowlist=allowlist)
            guard = validate_flow1_output(order, [content], draft_type=draft_type)
            if not guard.passed or not content:
                self._harness.emit_trace(
                    endpoint="/v1/draft",
                    merchant_id=order.merchant_id,
                    order_id=order.order_id,
                    root_cause_code=order.root_cause_code,
                    route_taken="system2_draft",
                    rag_doc_ids=[c.doc_id for c in rag_chunks],
                    guardrail_failures=guard.failures,
                    fallback_used=True,
                    fallback_reason="guardrail_failed",
                    total_latency_ms=int((time.monotonic() - t0) * 1000),
                )
                return build_draft_fallback(order, draft_type)

            self._harness.emit_trace(
                endpoint="/v1/draft",
                merchant_id=order.merchant_id,
                order_id=order.order_id,
                root_cause_code=order.root_cause_code,
                route_taken="system2_draft",
                rag_doc_ids=[c.doc_id for c in rag_chunks],
                total_latency_ms=int((time.monotonic() - t0) * 1000),
            )
            return DraftResult(
                draft_type=draft_type,
                content=content,
                model=self._harness.effective_slow_model(),
                fallback_used=False,
            )
        except (ProviderCallError, KeyError, TypeError, ValueError, AttributeError) as exc:
            reason = exc.reason if isinstance(exc, ProviderCallError) else type(exc).__name__
            self._harness.emit_trace(
                endpoint="/v1/draft",
                merchant_id=order.merchant_id,
                order_id=order.order_id,
                root_cause_code=order.root_cause_code,
                route_taken="system2_draft",
                fallback_used=True,
                fallback_reason=reason,
                total_latency_ms=int((time.monotonic() - t0) * 1000),
            )
            return build_draft_fallback(order, draft_type)


# Backward-compatible alias for Story 1.1 callers
AdvisorService = OrderAdvisorService
