"""Application service for Flow 3: Period Summary & Dual-Perspective Cashflow Summary (no RAG)."""

from __future__ import annotations

import time
from typing import Any

from app.application.errors import ConsentRequiredError, ProviderCallError
from app.application.harness import FastSlowHarness
from app.domain.fallbacks import (
    build_cashflow_summary_fallback,
    build_period_summary_fallback,
)
from app.domain.guardrails import (
    mask_output_text,
    resolve_ai_consent,
    resolve_bank_consent,
    validate_cashflow_summary_output,
    validate_period_summary_output,
)
from app.domain.models import (
    CASHFLOW_DATA_LIMITATIONS,
    CashflowSummaryContext,
    CashflowSummaryResult,
    PeriodSummaryContext,
    PeriodSummaryResult,
    SummaryPoint,
)
from app.domain.prompts import (
    SYSTEM_PROMPT_BASE,
    build_cashflow_summary_prompt,
    build_period_summary_prompt,
)

_PERIOD_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "summary_points": {
            "type": "array",
            "minItems": 3,
            "maxItems": 3,
            "items": {
                "type": "object",
                "properties": {
                    "section": {"type": "string", "enum": ["overview", "open_issues", "resolved_and_next"]},
                    "title": {"type": "string"},
                    "body": {"type": "string"},
                },
                "required": ["section", "title", "body"],
            },
        }
    },
    "required": ["summary_points"],
}

_CASHFLOW_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "priority_alert": {"type": ["string", "null"]},
        "summary_points": {
            "type": "array",
            "minItems": 3,
            "maxItems": 3,
            "items": {
                "type": "object",
                "properties": {
                    "section": {"type": "string"},
                    "title": {"type": "string"},
                    "body": {"type": "string"},
                },
                "required": ["section", "title", "body"],
            },
        },
    },
    "required": ["priority_alert", "summary_points"],
}


class SummaryAdvisorService:
    """Implements Flow 3 (/v1/period-summary and /v1/cashflow-summary)."""

    def __init__(self, *, harness: FastSlowHarness) -> None:
        self._harness = harness

    def summarize_period(self, ctx: PeriodSummaryContext) -> PeriodSummaryResult:
        t0 = time.monotonic()
        if not resolve_ai_consent(ctx.consent):
            raise ConsentRequiredError("Cần bật đồng ý AI trước khi tóm tắt báo cáo kỳ.")

        if self._harness.is_mock:
            res = build_period_summary_fallback(ctx, model="mock", fallback_used=False)
            self._harness.emit_trace(
                endpoint="/v1/period-summary",
                merchant_id=ctx.merchant_id,
                route_taken="mock_system2_period",
                total_latency_ms=int((time.monotonic() - t0) * 1000),
            )
            return res

        deadline = self._harness.start_deadline()
        try:
            data = self._harness.run_slow_json(
                system_prompt=SYSTEM_PROMPT_BASE,
                user_prompt=build_period_summary_prompt(ctx),
                json_schema=_PERIOD_SCHEMA,
                schema_name="period_summary",
                remaining_seconds=self._harness.remaining(deadline),
            )
            raw_points = data.get("summary_points") or []
            if len(raw_points) != 3:
                return build_period_summary_fallback(ctx)
            points = tuple(
                SummaryPoint(
                    section=str(p["section"]),
                    title=mask_output_text(str(p["title"]).strip(), allowlist=[ctx.merchant_id]),
                    body=mask_output_text(str(p["body"]).strip(), allowlist=[ctx.merchant_id]),
                )
                for p in raw_points
            )
            if tuple(p.section for p in points) != ("overview", "open_issues", "resolved_and_next"):
                return build_period_summary_fallback(ctx)

            guard = validate_period_summary_output(ctx, [*(p.body for p in points), *(p.title for p in points)])
            if not guard.passed:
                self._harness.emit_trace(
                    endpoint="/v1/period-summary",
                    merchant_id=ctx.merchant_id,
                    route_taken="system2_period",
                    guardrail_failures=guard.failures,
                    fallback_used=True,
                    fallback_reason="guardrail_failed",
                    total_latency_ms=int((time.monotonic() - t0) * 1000),
                )
                return build_period_summary_fallback(ctx)

            return PeriodSummaryResult(
                period_label=ctx.period_label,
                summary_points=points,
                model=self._harness.effective_slow_model(),
                fallback_used=False,
            )
        except (ProviderCallError, KeyError, TypeError):
            return build_period_summary_fallback(ctx)

    def summarize_cashflow(self, ctx: CashflowSummaryContext) -> CashflowSummaryResult:
        t0 = time.monotonic()
        if ctx.perspective == "bank":
            if not resolve_bank_consent(ctx.consent):
                raise ConsentRequiredError(
                    "Góc nhìn RM ngân hàng yêu cầu đồng ý kép: ai_explanation=true và vpbank_sharing=true."
                )
        else:
            if not resolve_ai_consent(ctx.consent):
                raise ConsentRequiredError("Cần bật đồng ý AI trước khi tóm tắt sức khỏe dòng tiền.")

        if self._harness.is_mock:
            res = build_cashflow_summary_fallback(ctx, model="mock", fallback_used=False)
            self._harness.emit_trace(
                endpoint="/v1/cashflow-summary",
                merchant_id=ctx.merchant_id,
                route_taken=f"mock_system2_cashflow_{ctx.perspective}",
                total_latency_ms=int((time.monotonic() - t0) * 1000),
            )
            return res

        deadline = self._harness.start_deadline()
        try:
            data = self._harness.run_slow_json(
                system_prompt=SYSTEM_PROMPT_BASE,
                user_prompt=build_cashflow_summary_prompt(ctx),
                json_schema=_CASHFLOW_SCHEMA,
                schema_name="cashflow_summary",
                remaining_seconds=self._harness.remaining(deadline),
            )
            raw_points = data.get("summary_points") or []
            if len(raw_points) != 3:
                return build_cashflow_summary_fallback(ctx)
            points = tuple(
                SummaryPoint(
                    section=str(p["section"]),
                    title=mask_output_text(str(p["title"]).strip(), allowlist=[ctx.merchant_id]),
                    body=mask_output_text(str(p["body"]).strip(), allowlist=[ctx.merchant_id]),
                )
                for p in raw_points
            )
            alert_raw = data.get("priority_alert")
            alert = (
                mask_output_text(str(alert_raw).strip(), allowlist=[ctx.merchant_id])
                if alert_raw
                else None
            )
            if ctx.metrics.cs3a_overpaid_rate > 0 and not alert:
                alert = build_cashflow_summary_fallback(ctx).priority_alert

            guard = validate_cashflow_summary_output(
                ctx,
                [alert or "", *(p.body for p in points), *(p.title for p in points)],
                priority_alert=alert,
            )
            if not guard.passed:
                self._harness.emit_trace(
                    endpoint="/v1/cashflow-summary",
                    merchant_id=ctx.merchant_id,
                    route_taken=f"system2_cashflow_{ctx.perspective}",
                    guardrail_failures=guard.failures,
                    fallback_used=True,
                    fallback_reason="guardrail_failed",
                    total_latency_ms=int((time.monotonic() - t0) * 1000),
                )
                return build_cashflow_summary_fallback(ctx)

            return CashflowSummaryResult(
                perspective=ctx.perspective,
                overall_level=ctx.overall_level,
                priority_alert=alert,
                summary_points=points,
                data_limitations=CASHFLOW_DATA_LIMITATIONS,
                model=self._harness.effective_slow_model(),
                fallback_used=False,
            )
        except (ProviderCallError, KeyError, TypeError):
            return build_cashflow_summary_fallback(ctx)
