"""V2 Contextual AI Assistant orchestrating cross-screen Q&A, safe UI actions, and Agent Harness."""

from __future__ import annotations

import re
import time
from typing import Any

from app.application.advisor_service import OrderAdvisorService
from app.application.errors import ConsentRequiredError
from app.application.harness import FastSlowHarness
from app.application.ports import (
    InvestigationRuntimePort,
    KnowledgeRetrieverPort,
    ToolGatewayPort,
)
from app.application.vpbank_service import VpbankAdvisorService
from app.domain.guardrails import (
    mask_output_text,
    resolve_ai_consent,
    resolve_bank_consent,
    validate_ui_actions,
)
from app.domain.models import (
    AssistantQueryContext,
    AssistantResponse,
    DraftType,
    HarnessTelemetry,
    InvestigationReport,
    ProgressEvent,
    UiAction,
    VpbankAdvisoryRequestContext,
    check_draft_allowed,
    format_vnd,
)

_ORDER_ID_RE = re.compile(r"\bORD-\d{5}\b", re.IGNORECASE)
_ISO_DATE_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")
_VN_DATE_RE = re.compile(r"\b(\d{1,2})/(\d{1,2})(?:/(20\d{2}))?\b")
_MONTH_RE = re.compile(r"tháng\s*(\d{1,2})(?:\s*/?\s*(20\d{2}))?", re.IGNORECASE)


def _extract_period(query: AssistantQueryContext) -> tuple[str | None, str | None]:
    if query.target_context and query.target_context.period_from and query.target_context.period_to:
        return query.target_context.period_from, query.target_context.period_to

    q = query.question
    iso_dates = _ISO_DATE_RE.findall(q)
    if len(iso_dates) >= 2:
        return iso_dates[0], iso_dates[1]

    vn_dates = _VN_DATE_RE.findall(q)
    if len(vn_dates) >= 2:
        y1 = vn_dates[0][2] or vn_dates[1][2] or "2026"
        y2 = vn_dates[1][2] or y1
        d1 = f"{y1}-{int(vn_dates[0][1]):02d}-{int(vn_dates[0][0]):02d}"
        d2 = f"{y2}-{int(vn_dates[1][1]):02d}-{int(vn_dates[1][0]):02d}"
        return d1, d2

    m = _MONTH_RE.search(q)
    if m:
        month = int(m.group(1))
        year = int(m.group(2) or "2026")
        if 1 <= month <= 12:
            last_day = 30 if month in (4, 6, 9, 11) else (28 if month == 2 else 31)
            return f"{year}-{month:02d}-01", f"{year}-{month:02d}-{last_day:02d}"

    return None, None


def _resolve_target_order_id(query: AssistantQueryContext) -> str | None:
    if query.target_context and query.target_context.order_id:
        return query.target_context.order_id.upper()
    explicit = _ORDER_ID_RE.search(query.question)
    if explicit:
        return explicit.group(0).upper()
    if query.page_context.order_id:
        return query.page_context.order_id.upper()
    # Check most recent turn in same merchant scope only
    for turn in reversed(query.history):
        if turn.merchant_id == query.page_context.merchant_id and turn.order_id:
            return turn.order_id.upper()
    return None


def _classify_intent(query: AssistantQueryContext) -> str:
    q = query.question.lower()
    if query.explicit_reinvestigate or any(
        kw in q
        for kw in (
            "kiểm tra lại",
            "điều tra lại",
            "tính lại",
            "nghi ngờ",
            "ghép nhầm",
            "đã hoàn rồi",
            "chắc đã chọn đúng tuyến",
            "kiểm tra giúp",
        )
    ):
        return "reinvestigate"

    if query.actor_role == "rm_vpbank" or query.page_context.screen_id.upper() == "SC-7":
        return "rm_portfolio"

    if any(kw in q for kw in ("bao nhiêu hồ sơ", "hồ sơ mới", "đã giải quyết", "đã đóng", "còn mở")):
        return "case_stats"

    if any(kw in q for kw in ("cấp duyệt", "hai người", "2 người", "hàng chờ duyệt", "phê duyệt")):
        return "approval_status"

    if any(kw in q for kw in ("soạn nháp", "điền nháp", "bản nháp", "nháp hoàn", "nháp khiếu nại", "nháp bút toán")):
        return "prefill_draft"

    if any(kw in q for kw in ("vpbank", "biểu phí", "kênh này phù hợp", "chấm kênh", "sc-5", "ecompay", "merchantqr")):
        return "vpbank_advisory"

    if any(kw in q for kw in ("tắt chia sẻ", "đồng ý", "consent", "rm sẽ xem được", "sc-6")):
        return "consent_guide"

    if any(kw in q for kw in ("quá hạn", "tổng quan", "doanh thu", "kỳ này", "tháng này", "bên nào đang giữ")):
        return "period_metrics"

    if _resolve_target_order_id(query) is not None or any(
        kw in q for kw in ("đơn này", "vì sao", "tại sao", "thiếu tiền", "hoàn", "phí")
    ):
        return "order_explain"

    return "clarify"


def _detect_draft_type(question: str, exposure_vnd: int, changes_books: bool) -> DraftType:
    q = question.lower()
    if "hoàn" in q or "refund" in q:
        return "refund"
    if "bút toán" in q or "sổ" in q or "journal" in q:
        return "journal"
    if "khiếu nại" in q or "claim" in q:
        return "claim"
    if exposure_vnd < 0:
        return "refund"
    if changes_books:
        return "journal"
    return "claim"


class AssistantService:
    """V2 Contextual AI Assistant with safe UI actions, RBAC/Consent scope checks & Agent Harness."""

    def __init__(
        self,
        *,
        harness: FastSlowHarness,
        tool_gateway: ToolGatewayPort,
        investigation_runtime: InvestigationRuntimePort,
        order_advisor: OrderAdvisorService,
        vpbank_advisor: VpbankAdvisorService,
        knowledge_retriever: KnowledgeRetrieverPort,
    ) -> None:
        self._harness = harness
        self._tools = tool_gateway
        self._investigator = investigation_runtime
        self._order_advisor = order_advisor
        self._vpbank_advisor = vpbank_advisor
        self._rag = knowledge_retriever
        self._investigations: dict[str, tuple[str, InvestigationReport]] = {}
        self._thread_merchants: dict[str, str] = {}

    def get_investigation(
        self, investigation_id: str, *, merchant_id: str
    ) -> InvestigationReport | None:
        record = self._investigations.get(investigation_id)
        if record is None:
            return None
        owner_merchant_id, report = record
        if owner_merchant_id != merchant_id:
            return None
        return report

    def query(self, ctx: AssistantQueryContext) -> AssistantResponse:
        t0 = time.monotonic()
        merchant_id = ctx.page_context.merchant_id
        events: list[ProgressEvent] = []

        def _push(step: str, stage: str, detail: str) -> None:
            events.append(
                ProgressEvent(
                    step=step,
                    stage=stage,
                    detail=detail,
                    elapsed_ms=int((time.monotonic() - t0) * 1000),
                )
            )

        # 1. Fail-closed Consent & RBAC scope checks (V2 §4.1 & §7.1)
        if ctx.actor_role == "rm_vpbank":
            if not resolve_bank_consent(ctx.consent):
                raise ConsentRequiredError(
                    "RM cần đồng ý kép (ai_explanation=true và vpbank_sharing=true) để truy vấn."
                )
        else:
            if not resolve_ai_consent(ctx.consent):
                raise ConsentRequiredError("Cần bật đồng ý AI trước khi sử dụng Trợ lý DOSANA.")

        if ctx.authorized_merchant_ids and merchant_id not in ctx.authorized_merchant_ids:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="denied",
                answer=(
                    f"Phiên hiện tại không có quyền truy cập dữ liệu của cửa hàng {merchant_id}."
                ),
                filters_used={"merchant_id": merchant_id},
                model="deterministic-fast-path",
                fallback_used=False,
            )

        # Reset thread memory scope if merchant changed mid-conversation
        prev_merchant = self._thread_merchants.get(ctx.thread_id)
        scope_reset_note = ""
        if prev_merchant is not None and prev_merchant != merchant_id:
            scope_reset_note = (
                f"(Đã làm mới ngữ cảnh hội thoại khi chuyển từ {prev_merchant} sang {merchant_id}.) "
            )
        self._thread_merchants[ctx.thread_id] = merchant_id

        intent = _classify_intent(ctx)
        _push("step-0", "route", f"Đã nhận diện ngữ cảnh {ctx.page_context.screen_id} và ý định '{intent}'.")

        # 2. Dispatch across structured internal tools / V1 services / V2 Harness
        if intent == "rm_portfolio":
            return self._handle_rm_portfolio(ctx, events, scope_reset_note, t0)

        if intent == "reinvestigate":
            return self._handle_reinvestigate(ctx, events, scope_reset_note, t0)

        if intent == "case_stats":
            return self._handle_case_stats(ctx, events, scope_reset_note, t0)

        if intent == "approval_status":
            return self._handle_approval_status(ctx, events, scope_reset_note, t0)

        if intent == "prefill_draft":
            return self._handle_prefill_draft(ctx, events, scope_reset_note, t0)

        if intent == "vpbank_advisory":
            return self._handle_vpbank_advisory(ctx, events, scope_reset_note, t0)

        if intent == "consent_guide":
            return self._handle_consent_guide(ctx, events, scope_reset_note, t0)

        if intent == "period_metrics":
            return self._handle_period_metrics(ctx, events, scope_reset_note, t0)

        if intent == "order_explain":
            return self._handle_order_explain(ctx, events, scope_reset_note, t0)

        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="needs_clarification",
            answer=(
                f"{scope_reset_note}Bạn muốn tra cứu mã đơn hàng cụ thể nào, hay xem thống kê "
                f"hồ sơ/doanh thu trong khoảng thời gian nào của cửa hàng {merchant_id}?"
            ),
            filters_used={"merchant_id": merchant_id, "screen_id": ctx.page_context.screen_id},
            progress_events=tuple(events),
            model="deterministic-fast-path",
            fallback_used=False,
        )

    def _safe_actions(self, actions: list[UiAction]) -> tuple[UiAction, ...]:
        report = validate_ui_actions(actions)
        if not report.passed:
            return ()
        return tuple(actions)

    def _handle_rm_portfolio(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
    ) -> AssistantResponse:
        # Strict aggregate-only RM guard: reject requests targeting an individual order detail
        if _ORDER_ID_RE.search(ctx.question) or (ctx.target_context and ctx.target_context.order_id):
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="denied",
                answer=(
                    "Góc nhìn RM (SC-7) chỉ được xem chỉ số tổng hợp của các cửa hàng được phân công "
                    "và đã bật chia sẻ vpbank_sharing, không truy xuất chi tiết từng đơn hàng."
                ),
                filters_used={"actor_role": "rm_vpbank", "screen_id": "SC-7"},
                progress_events=tuple(events),
                model="deterministic-fast-path",
                fallback_used=False,
            )

        scope_ids = ctx.authorized_merchant_ids or (ctx.page_context.merchant_id,)
        portfolio = self._tools.get_rm_portfolio_summary(scope_ids)
        summary_lines = [
            f"{m['merchant_id']}: {m['open_discrepancies']} đơn lệch, sai lệch mở {format_vnd(m['open_exposure_vnd'])}"
            for m in portfolio[:5]
        ]
        answer = (
            f"{prefix}Tổng hợp danh mục {len(portfolio)} cửa hàng trong phạm vi RM được cấp quyền: "
            + ("; ".join(summary_lines) if summary_lines else "chưa có dữ liệu tổng hợp.")
        )
        ui_actions = self._safe_actions(
            [UiAction(type="navigate", label="Mở góc nhìn RM (SC-7)", params={"screen_id": "SC-7"})]
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=mask_output_text(answer, allowlist=scope_ids),
            facts={"portfolio": portfolio, "merchant_count": len(portfolio)},
            filters_used={"actor_role": "rm_vpbank", "authorized_merchants": list(scope_ids)},
            ui_actions=ui_actions,
            data_version={"as_of_date": ctx.page_context.as_of_date or "2026-12-02", "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            model="deterministic-fast-path",
            fallback_used=False,
        )

    def _handle_reinvestigate(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
    ) -> AssistantResponse:
        merchant_id = ctx.page_context.merchant_id
        order_id = _resolve_target_order_id(ctx)
        if not order_id:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer="Bạn muốn chạy phiên điều tra lại (System 2 Multi-Agent) cho mã đơn hàng nào?",
                filters_used={"merchant_id": merchant_id},
                progress_events=tuple(events),
                model="deterministic-fast-path",
            )

        report = self._investigator.investigate(
            merchant_id=merchant_id,
            order_id=order_id,
            question=ctx.question,
            as_of_date=ctx.page_context.as_of_date,
        )
        self._investigations[report.investigation_id] = (merchant_id, report)

        status: Any = "needs_review" if report.status in ("needs_review", "discrepancy_found") else "answered"
        all_events = tuple([*events, *report.progress_events])
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="open_order",
                    label=f"Mở chi tiết đơn {order_id}",
                    params={"screen_id": "SC-3", "merchant_id": merchant_id, "order_id": order_id},
                ),
                UiAction(
                    type="highlight_evidence",
                    label="Đánh dấu chứng từ điều tra",
                    params={"order_id": order_id, "evidence_ids": list(report.evidence_refs[:8])},
                ),
            ]
        )

        proof_facts = [
            {
                "metric_name": p.metric_name,
                "backend_value_vnd": p.backend_value_vnd,
                "recomputed_value_vnd": p.recomputed_value_vnd,
                "delta_vnd": p.delta_vnd,
                "snapshot_id": p.snapshot_id,
                "evidence_ids": list(p.evidence_ids),
                "verified_by_code": p.verified_by_code,
                "note": p.note,
            }
            for p in report.proofs
        ]

        answer = (
            f"{prefix}Kết quả điều tra System 2 cho {order_id} ({report.consensus_ratio}): "
            f"{report.summary} Bước tiếp theo: {report.recommended_next_step}"
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status=status,
            answer=mask_output_text(answer, allowlist=[merchant_id, order_id, *report.evidence_refs]),
            facts={
                "order_id": order_id,
                "investigation_status": report.status,
                "consensus_ratio": report.consensus_ratio,
                "proofs": proof_facts,
                "missing_evidence": list(report.missing_evidence),
            },
            filters_used={"merchant_id": merchant_id, "order_id": order_id, "mode": ctx.page_context.mode},
            evidence_refs=report.evidence_refs,
            ui_actions=ui_actions,
            data_version={
                "snapshot_id": report.snapshot_id,
                "as_of_date": report.as_of_date,
                "rule_version": report.rule_version,
            },
            investigation_id=report.investigation_id,
            investigation_report=report,
            progress_events=all_events,
            telemetry=report.telemetry,
            model=self._harness.effective_slow_model(),
            fallback_used=False,
        )

    def _handle_case_stats(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
    ) -> AssistantResponse:
        merchant_id = ctx.page_context.merchant_id
        p_from, p_to = _extract_period(ctx)
        if not p_from or not p_to:
            p_from, p_to = "2026-11-01", "2026-11-30"

        tc = ctx.target_context
        stats = self._tools.get_case_stats(
            merchant_id,
            period_from=p_from,
            period_to=p_to,
            channel_code=tc.channel_code if tc else None,
            root_cause_code=tc.root_cause_code if tc else None,
            owner_team=tc.owner_team if tc else None,
            mode=ctx.page_context.mode,
        )

        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="navigate",
                    label="Mở Danh sách đơn lệch (SC-2)",
                    params={"screen_id": "SC-2", "merchant_id": merchant_id},
                ),
                UiAction(
                    type="apply_filter",
                    label=f"Lọc kỳ {p_from} → {p_to}",
                    params={"screen_id": "SC-2", "period_from": p_from, "period_to": p_to},
                ),
            ]
        )

        if not stats.coverage_sufficient:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=f"{prefix}{stats.coverage_note} (Kỳ {p_from} đến {p_to}, múi giờ +07:00).",
                facts={
                    "period_from": p_from,
                    "period_to": p_to,
                    "timezone": stats.timezone,
                    "coverage_sufficient": False,
                    "new_created": None,
                    "resolved": None,
                    "open_at_end": None,
                },
                filters_used=stats.filters_applied,
                ui_actions=ui_actions,
                data_version={"as_of_date": ctx.page_context.as_of_date or "2026-12-02", "rule_version": "b1-v1"},
                progress_events=tuple(events),
                telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
                model="deterministic-fast-path",
            )

        answer = (
            f"{prefix}Thống kê vòng đời hồ sơ cửa hàng {merchant_id} từ {p_from} đến {p_to} (+07:00): "
            f"{stats.new_created} hồ sơ mới tạo, {stats.resolved} hồ sơ đã giải quyết (Đã đóng), "
            f"và {stats.open_at_end} hồ sơ còn mở cuối kỳ."
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=answer,
            facts={
                "period_from": p_from,
                "period_to": p_to,
                "timezone": stats.timezone,
                "coverage_sufficient": True,
                "new_created": stats.new_created,
                "resolved": stats.resolved,
                "open_at_end": stats.open_at_end,
            },
            filters_used=stats.filters_applied,
            ui_actions=ui_actions,
            data_version={"as_of_date": ctx.page_context.as_of_date or "2026-12-02", "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            model="deterministic-fast-path",
        )

    def _handle_approval_status(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
    ) -> AssistantResponse:
        merchant_id = ctx.page_context.merchant_id
        order_id = _resolve_target_order_id(ctx)
        if not order_id:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer="Bạn muốn kiểm tra trạng thái phê duyệt cho mã đơn hàng nào?",
                filters_used={"merchant_id": merchant_id},
                progress_events=tuple(events),
                model="deterministic-fast-path",
            )
        info = self._tools.get_approval_status(merchant_id, order_id)
        if info is None:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=f"Không tìm thấy đơn {order_id} trong phạm vi cửa hàng {merchant_id}.",
                filters_used={"merchant_id": merchant_id, "order_id": order_id},
                progress_events=tuple(events),
                model="deterministic-fast-path",
            )
        level = info["approval_level"]
        reasons_str = "; ".join(info["reasons"])
        answer = (
            f"{prefix}Đơn {order_id} yêu cầu duyệt cấp {level} ({reasons_str})."
            if level > 0
            else f"{prefix}Đơn {order_id} không cần phê duyệt ({reasons_str})."
        )
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="navigate",
                    label="Mở Hàng chờ duyệt (SC-4)",
                    params={"screen_id": "SC-4", "merchant_id": merchant_id, "order_id": order_id},
                )
            ]
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=answer,
            facts=info,
            filters_used={"merchant_id": merchant_id, "order_id": order_id},
            ui_actions=ui_actions,
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            model="deterministic-fast-path",
        )

    def _handle_prefill_draft(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
    ) -> AssistantResponse:
        merchant_id = ctx.page_context.merchant_id
        order_id = _resolve_target_order_id(ctx)
        if not order_id:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer="Bạn muốn điền sẵn bản nháp xử lý cho mã đơn hàng nào?",
                filters_used={"merchant_id": merchant_id},
                progress_events=tuple(events),
                model="deterministic-fast-path",
            )
        order = self._tools.get_order_context(merchant_id, order_id)
        if order is None:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=f"Không tìm thấy đơn {order_id} thuộc cửa hàng {merchant_id}.",
                filters_used={"merchant_id": merchant_id, "order_id": order_id},
                progress_events=tuple(events),
                model="deterministic-fast-path",
            )

        draft_type = _detect_draft_type(ctx.question, order.open_exposure_vnd, order.changes_books)
        lock_reason = check_draft_allowed(order, draft_type)
        if lock_reason is not None:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="denied",
                answer=f"{prefix}Không thể tạo bản nháp '{draft_type}' cho {order_id}: {lock_reason}",
                facts={"order_id": order_id, "draft_type": draft_type, "lock_reason": lock_reason},
                filters_used={"merchant_id": merchant_id, "order_id": order_id},
                progress_events=tuple(events),
                model="deterministic-fast-path",
            )

        draft = self._order_advisor.generate_draft(order, draft_type)
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="open_order",
                    label=f"Mở đơn {order_id}",
                    params={"screen_id": "SC-3", "merchant_id": merchant_id, "order_id": order_id},
                ),
                UiAction(
                    type="prefill_draft",
                    label=f"Điền sẵn bản nháp {draft_type} (chờ duyệt)",
                    params={
                        "order_id": order_id,
                        "draft_type": draft_type,
                        "content": draft.content,
                    },
                    requires_confirm=True,
                ),
            ]
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=(
                f"{prefix}Đã chuẩn bị bản nháp '{draft_type}' cho {order_id} và sẵn sàng điền vào biểu mẫu "
                "để bạn kiểm tra trước khi trình duyệt (hệ thống không tự gửi/hoàn tiền)."
            ),
            facts={
                "order_id": order_id,
                "draft_type": draft_type,
                "draft_content": draft.content,
                "approval_level": order.approval_level,
            },
            filters_used={"merchant_id": merchant_id, "order_id": order_id},
            evidence_refs=tuple(ev.record_id for ev in order.evidence),
            ui_actions=ui_actions,
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=2, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            model=draft.model,
            fallback_used=draft.fallback_used,
        )

    def _handle_vpbank_advisory(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
    ) -> AssistantResponse:
        merchant_id = ctx.page_context.merchant_id
        evals = self._tools.get_channel_evaluations(merchant_id)
        if not evals:
            chunks = self._rag.retrieve("vpbank_official", query=ctx.question, top_k=2)
            answer = (
                f"{prefix}Thông tin biểu phí VPBank hiệu lực 01/08/2026 (chưa VAT): "
                + " | ".join(c.content for c in chunks)
            )
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="answered",
                answer=answer,
                facts={"effective_date": "2026-08-01", "criteria_count": 7},
                filters_used={"merchant_id": merchant_id, "screen_id": "SC-5"},
                evidence_refs=tuple(c.doc_id for c in chunks),
                ui_actions=self._safe_actions(
                    [UiAction(type="navigate", label="Mở Đề xuất kênh & VPBank (SC-5)", params={"screen_id": "SC-5", "merchant_id": merchant_id})]
                ),
                progress_events=tuple(events),
                model="deterministic-fast-path",
            )

        adv = self._vpbank_advisor.advise_merchant_channels(
            VpbankAdvisoryRequestContext(
                merchant_id=merchant_id,
                business_type="sme",
                channels=tuple(evals),
                consent=ctx.consent,
            )
        )
        lines = [
            f"{r.channel_code}: {r.recommended_service or 'Chỉ hỗ trợ gói bằng chứng'} — {r.reason}"
            for r in adv.recommendations
        ]
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="navigate",
                    label="Mở màn hình Đề xuất kênh & VPBank (SC-5)",
                    params={"screen_id": "SC-5", "merchant_id": merchant_id},
                )
            ]
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=f"{prefix}Đánh giá theo 7 tiêu chí BRD v1.1 (biểu phí VPBank hiệu lực 01/08/2026, chưa VAT): " + " ".join(lines),
            facts={
                "merchant_id": merchant_id,
                "criteria_count": 7,
                "effective_date": "2026-08-01",
                "recommendations": [
                    {
                        "channel_code": r.channel_code,
                        "recommendation_mode": r.recommendation_mode,
                        "recommended_service": r.recommended_service,
                        "fee_text": r.fee_text,
                        "settlement_time_text": r.settlement_time_text,
                    }
                    for r in adv.recommendations
                ],
            },
            filters_used={"merchant_id": merchant_id, "screen_id": "SC-5"},
            ui_actions=ui_actions,
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=2, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            model=adv.model,
            fallback_used=adv.fallback_used,
        )

    def _handle_consent_guide(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
    ) -> AssistantResponse:
        merchant_id = ctx.page_context.merchant_id
        answer = (
            f"{prefix}Nếu tắt chia sẻ dữ liệu (vpbank_sharing=false), RM VPBank sẽ không xem được "
            "báo cáo sức khỏe dòng tiền hay chỉ số tổng hợp của cửa hàng (hệ thống chặn 403 fail-closed). "
            "Bạn vẫn có thể bật riêng ai_explanation để dùng trợ lý đối soát nội bộ."
        )
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="navigate",
                    label="Mở quản lý Đồng ý chia sẻ (SC-6)",
                    params={"screen_id": "SC-6", "merchant_id": merchant_id},
                )
            ]
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=answer,
            facts={
                "consent_ai_granted": resolve_ai_consent(ctx.consent),
                "consent_vpbank_granted": resolve_bank_consent(ctx.consent),
            },
            filters_used={"merchant_id": merchant_id, "screen_id": "SC-6"},
            ui_actions=ui_actions,
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(elapsed_ms=int((time.monotonic() - t0) * 1000)),
            model="deterministic-fast-path",
        )

    def _handle_period_metrics(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
    ) -> AssistantResponse:
        merchant_id = ctx.page_context.merchant_id
        p_from, p_to = _extract_period(ctx)
        channel = ctx.target_context.channel_code if ctx.target_context else None
        metrics = self._tools.get_period_metrics(
            merchant_id, period_from=p_from, period_to=p_to, channel_code=channel
        )
        if metrics is None:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=f"{prefix}Chưa có số liệu tổng hợp cho cửa hàng {merchant_id} trong phạm vi truy vấn.",
                filters_used={"merchant_id": merchant_id, "period_from": p_from, "period_to": p_to},
                progress_events=tuple(events),
                model="deterministic-fast-path",
            )
        answer = (
            f"{prefix}Tổng quan cửa hàng {merchant_id}: {metrics.total_orders} đơn, "
            f"GMV {format_vnd(metrics.gmv_vnd)}, tỷ lệ khớp {metrics.match_rate * 100:.1f}%, "
            f"tiền đang về {format_vnd(metrics.in_transit_vnd)}, "
            f"sai lệch mở {format_vnd(metrics.open_exposure_vnd)} ({metrics.open_discrepancies} đơn lệch)."
        )
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="navigate",
                    label="Mở Tổng quan dòng tiền (SC-1)",
                    params={"screen_id": "SC-1", "merchant_id": merchant_id},
                )
            ]
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=answer,
            facts={
                "total_orders": metrics.total_orders,
                "gmv_vnd": metrics.gmv_vnd,
                "match_rate": metrics.match_rate,
                "open_exposure_vnd": metrics.open_exposure_vnd,
                "in_transit_vnd": metrics.in_transit_vnd,
                "open_discrepancies": metrics.open_discrepancies,
            },
            filters_used={"merchant_id": merchant_id, "period_from": p_from, "period_to": p_to, "channel_code": channel},
            ui_actions=ui_actions,
            data_version={"as_of_date": ctx.page_context.as_of_date or "2026-12-02", "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            model="deterministic-fast-path",
        )

    def _handle_order_explain(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
    ) -> AssistantResponse:
        merchant_id = ctx.page_context.merchant_id
        order_id = _resolve_target_order_id(ctx)
        if not order_id:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer="Bạn đang hỏi về mã đơn hàng nào? Hãy nêu mã đơn (vd. ORD-00373) hoặc mở trang Chi tiết đơn.",
                filters_used={"merchant_id": merchant_id},
                progress_events=tuple(events),
                model="deterministic-fast-path",
            )

        order = self._tools.get_order_context(merchant_id, order_id)
        if order is None:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=f"Không tìm thấy đơn {order_id} trong phạm vi cửa hàng {merchant_id}.",
                filters_used={"merchant_id": merchant_id, "order_id": order_id},
                progress_events=tuple(events),
                model="deterministic-fast-path",
            )

        exp = self._order_advisor.explain_order(order)
        ev_ids = tuple(ev.record_id for ev in order.evidence)
        actions = [
            UiAction(
                type="open_order",
                label=f"Mở chi tiết đơn {order_id}",
                params={"screen_id": "SC-3", "merchant_id": merchant_id, "order_id": order_id},
            )
        ]
        if ev_ids:
            actions.append(
                UiAction(
                    type="highlight_evidence",
                    label="Xem chứng từ đối soát",
                    params={"order_id": order_id, "evidence_ids": list(ev_ids[:6])},
                )
            )
        answer = f"{prefix}{exp.what_happened} {exp.why} Bước tiếp theo: {exp.next_step}"
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=mask_output_text(answer, allowlist=[merchant_id, order_id, *ev_ids]),
            facts={
                "order_id": order.order_id,
                "root_cause_code": order.root_cause_code,
                "open_exposure_vnd": order.open_exposure_vnd,
                "customer_payable_vnd": order.customer_payable_vnd,
                "approval_level": order.approval_level,
                "confidence": exp.confidence,
            },
            filters_used={"merchant_id": merchant_id, "order_id": order_id, "screen_id": ctx.page_context.screen_id},
            evidence_refs=ev_ids,
            ui_actions=self._safe_actions(actions),
            data_version={"as_of_date": ctx.page_context.as_of_date or "2026-12-02", "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=2, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            model=exp.model,
            fallback_used=exp.fallback_used,
        )
