"""Application service for Flow 2: VPBank Suggestion & 7-Criteria Channel Advisory (R4-hardened)."""

from __future__ import annotations

import time
from typing import Any

from app.application.errors import ConsentRequiredError, ProviderCallError
from app.application.harness import ESCALATION_CONFIDENCE_THRESHOLD, FastSlowHarness
from app.application.ports import KnowledgeRetrieverPort
from app.domain.fallbacks import (
    build_vpbank_advisory_fallback,
    build_vpbank_suggestion_fallback,
    select_vpbank_service_for_order,
)
from app.domain.guardrails import (
    extract_order_consent,
    mask_output_text,
    resolve_ai_consent,
    validate_vpbank_r4_output,
)
from app.domain.models import (
    ChannelVpbankRecommendation,
    OrderContext,
    VpbankAdvisoryRequestContext,
    VpbankAdvisoryResult,
    VpbankServiceName,
    VpbankSuggestionResult,
)
from app.domain.prompts import (
    SYSTEM_PROMPT_BASE,
    build_vpbank_advisory_prompt,
    build_vpbank_suggestion_prompt,
)

_VPBANK_SERVICES: tuple[VpbankServiceName, ...] = (
    "MerchantQR",
    "POS/SmartPOS",
    "SoftPOS",
    "EcomPay",
)

_SUGGESTION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "service": {"type": "string", "enum": list(_VPBANK_SERVICES)},
        "reason": {"type": "string"},
        "scope_note": {"type": ["string", "null"]},
    },
    "required": ["service", "reason", "scope_note"],
}

_ADVISORY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "reasons_by_channel": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "channel_code": {"type": "string"},
                    "reason": {"type": "string"},
                },
                "required": ["channel_code", "reason"],
            },
        }
    },
    "required": ["reasons_by_channel"],
}


class VpbankAdvisorService:
    """Implements Flow 2 (/v1/vpbank-suggestion & /v1/vpbank-advisory with 7 criteria BRD v1.1)."""

    def __init__(
        self,
        *,
        harness: FastSlowHarness,
        knowledge_retriever: KnowledgeRetrieverPort,
    ) -> None:
        self._harness = harness
        self._rag = knowledge_retriever

    def suggest_for_order(self, order: OrderContext) -> VpbankSuggestionResult:
        t0 = time.monotonic()
        if not resolve_ai_consent(extract_order_consent(order)):
            raise ConsentRequiredError("Cần bật đồng ý AI trước khi gợi ý dịch vụ VPBank.")

        default_service, mandatory_scope_note = select_vpbank_service_for_order(order)
        chunks = self._rag.retrieve(
            "vpbank_official",
            keys={"service": default_service, "channel": order.channel_code},
            query=f"{order.channel_code} {order.method_code or ''} {default_service}",
            top_k=4,
        )
        primary_chunk = next(
            (c for c in chunks if c.metadata.get("service_name") == default_service),
            chunks[0] if chunks else None,
        )

        if self._harness.is_mock:
            res = build_vpbank_suggestion_fallback(
                order, primary_chunk, model="mock", fallback_used=False
            )
            self._harness.emit_trace(
                endpoint="/v1/vpbank-suggestion",
                merchant_id=order.merchant_id,
                order_id=order.order_id,
                route_taken="mock_system1_vpbank",
                rag_doc_ids=[c.doc_id for c in chunks],
                total_latency_ms=int((time.monotonic() - t0) * 1000),
            )
            return res

        deadline = self._harness.start_deadline()
        allowlist = [order.order_id, order.merchant_id]
        escalated = False
        try:
            choice_res = self._harness.run_choice(
                f"channel={order.channel_code}, method={order.method_code}, root_cause={order.root_cause_code}",
                list(_VPBANK_SERVICES),
                "Chọn dịch vụ VPBank phù hợp nhất cho cửa hàng",
                remaining_seconds=self._harness.remaining(deadline),
            )
            chosen_service: VpbankServiceName = (
                choice_res.choice  # type: ignore[assignment]
                if choice_res.choice in _VPBANK_SERVICES
                else default_service
            )
            chosen_chunk = next(
                (c for c in chunks if c.metadata.get("service_name") == chosen_service),
                primary_chunk,
            )
            prompt = build_vpbank_suggestion_prompt(order, chunks)
            if choice_res.confidence < ESCALATION_CONFIDENCE_THRESHOLD:
                escalated = True
                data = self._harness.run_slow_json(
                    system_prompt=SYSTEM_PROMPT_BASE,
                    user_prompt=prompt,
                    json_schema=_SUGGESTION_SCHEMA,
                    schema_name="vpbank_suggestion",
                    remaining_seconds=self._harness.remaining(deadline),
                    escalated=True,
                )
            else:
                data = self._harness.run_fast_json(
                    system_prompt=SYSTEM_PROMPT_BASE,
                    user_prompt=prompt,
                    json_schema=_SUGGESTION_SCHEMA,
                    schema_name="vpbank_suggestion",
                    remaining_seconds=self._harness.remaining(deadline),
                )

            base = build_vpbank_suggestion_fallback(
                order,
                chosen_chunk,
                service_override=chosen_service,
                model=(
                    self._harness.effective_slow_model()
                    if escalated
                    else self._harness.effective_fast_model()
                ),
                fallback_used=False,
            )
            reason = mask_output_text(str(data.get("reason", "")).strip(), allowlist=allowlist) or base.reason
            scope_note = mandatory_scope_note or (
                mask_output_text(str(data.get("scope_note")).strip(), allowlist=allowlist)
                if data.get("scope_note")
                else None
            )

            # Force verbatim RAG fee_text, settlement_time_text, source_text & verify R4
            guard = validate_vpbank_r4_output(
                [reason, scope_note or "", base.fee_text, base.settlement_time_text, base.source_text],
                chunks,
                requires_scope_note=mandatory_scope_note is not None,
                scope_note=scope_note,
            )
            if not guard.passed:
                self._harness.emit_trace(
                    endpoint="/v1/vpbank-suggestion",
                    merchant_id=order.merchant_id,
                    order_id=order.order_id,
                    route_taken="system1_vpbank",
                    guardrail_failures=guard.failures,
                    fallback_used=True,
                    fallback_reason="r4_guardrail_failed",
                    total_latency_ms=int((time.monotonic() - t0) * 1000),
                )
                return build_vpbank_suggestion_fallback(order, primary_chunk)

            return VpbankSuggestionResult(
                service=base.service,
                reason=reason,
                scope_note=scope_note,
                fee_text=base.fee_text,
                settlement_time_text=base.settlement_time_text,
                source_text=base.source_text,
                effective_date=base.effective_date,
                model=base.model,
                fallback_used=False,
            )
        except ProviderCallError as exc:
            self._harness.emit_trace(
                endpoint="/v1/vpbank-suggestion",
                merchant_id=order.merchant_id,
                order_id=order.order_id,
                route_taken="system1_vpbank",
                fallback_used=True,
                fallback_reason=exc.reason,
                total_latency_ms=int((time.monotonic() - t0) * 1000),
            )
            return build_vpbank_suggestion_fallback(order, primary_chunk)

    def advise_merchant_channels(
        self, ctx: VpbankAdvisoryRequestContext
    ) -> VpbankAdvisoryResult:
        t0 = time.monotonic()
        if not resolve_ai_consent(ctx.consent):
            raise ConsentRequiredError("Cần bật đồng ý AI trước khi tư vấn dịch vụ VPBank theo kênh.")

        chunks = self._rag.retrieve("vpbank_official", top_k=4)
        deterministic = build_vpbank_advisory_fallback(
            ctx, chunks, model="mock" if self._harness.is_mock else self._harness.effective_slow_model(), fallback_used=False
        )

        if self._harness.is_mock:
            self._harness.emit_trace(
                endpoint="/v1/vpbank-advisory",
                merchant_id=ctx.merchant_id,
                route_taken="mock_system2_vpbank_7criteria",
                rag_doc_ids=[c.doc_id for c in chunks],
                total_latency_ms=int((time.monotonic() - t0) * 1000),
            )
            return deterministic

        deadline = self._harness.start_deadline()
        try:
            prompt = build_vpbank_advisory_prompt(ctx, chunks)
            data = self._harness.run_slow_json(
                system_prompt=SYSTEM_PROMPT_BASE,
                user_prompt=prompt,
                json_schema=_ADVISORY_SCHEMA,
                schema_name="vpbank_channel_advisory",
                remaining_seconds=self._harness.remaining(deadline),
            )
            llm_reasons = {
                str(item.get("channel_code", "")).upper(): mask_output_text(
                    str(item.get("reason", "")).strip(), allowlist=[ctx.merchant_id]
                )
                for item in (data.get("reasons_by_channel") or ())
                if isinstance(item, dict)
            }
            merged: list[ChannelVpbankRecommendation] = []
            all_texts: list[str] = []
            for rec in deterministic.recommendations:
                candidate_reason = llm_reasons.get(rec.channel_code.upper()) or rec.reason
                all_texts.extend([candidate_reason, rec.scope_note, rec.fee_text, rec.settlement_time_text, rec.source_text])
                merged.append(
                    ChannelVpbankRecommendation(
                        channel_code=rec.channel_code,
                        eligible=rec.eligible,
                        recommendation_mode=rec.recommendation_mode,
                        recommended_service=rec.recommended_service,
                        reason=candidate_reason,
                        scope_note=rec.scope_note,
                        fee_text=rec.fee_text,
                        settlement_time_text=rec.settlement_time_text,
                        source_text=rec.source_text,
                        effective_date=rec.effective_date,
                        unpublished_notes=rec.unpublished_notes,
                        missing_criteria=rec.missing_criteria,
                    )
                )

            guard = validate_vpbank_r4_output(all_texts, chunks)
            if not guard.passed:
                self._harness.emit_trace(
                    endpoint="/v1/vpbank-advisory",
                    merchant_id=ctx.merchant_id,
                    route_taken="system2_vpbank_7criteria",
                    guardrail_failures=guard.failures,
                    fallback_used=True,
                    fallback_reason="r4_guardrail_failed",
                    total_latency_ms=int((time.monotonic() - t0) * 1000),
                )
                return build_vpbank_advisory_fallback(ctx, chunks)

            return VpbankAdvisoryResult(
                merchant_id=ctx.merchant_id,
                recommendations=tuple(merged),
                criteria_count=7,
                model=self._harness.effective_slow_model(),
                fallback_used=False,
            )
        except ProviderCallError as exc:
            self._harness.emit_trace(
                endpoint="/v1/vpbank-advisory",
                merchant_id=ctx.merchant_id,
                route_taken="system2_vpbank_7criteria",
                fallback_used=True,
                fallback_reason=exc.reason,
                total_latency_ms=int((time.monotonic() - t0) * 1000),
            )
            return build_vpbank_advisory_fallback(ctx, chunks)
