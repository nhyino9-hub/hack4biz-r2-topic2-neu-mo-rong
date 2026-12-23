"""Deterministic Vietnamese fallbacks and 0-LLM fast paths for all AI flows (ZERO I/O)."""

from __future__ import annotations

from collections.abc import Sequence

from app.domain.models import (
    ADVISORY_DISCLAIMER_EN,
    CASHFLOW_DATA_LIMITATIONS,
    VPBANK_SLA_ASSUMPTION_TEXT,
    CashflowSummaryContext,
    CashflowSummaryResult,
    ChannelEvaluationInput,
    ChannelVpbankRecommendation,
    DraftResult,
    DraftType,
    ExplanationResult,
    HypothesisItem,
    KnowledgeChunk,
    OrderContext,
    PeriodSummaryContext,
    PeriodSummaryResult,
    SummaryPoint,
    VpbankAdvisoryRequestContext,
    VpbankAdvisoryResult,
    VpbankServiceName,
    VpbankSuggestionResult,
    format_vnd,
)
from app.domain.guardrails import is_ambiguous_order


def _explanation_en(order: OrderContext, *, model: str, fallback_used: bool) -> ExplanationResult:
    """English counterpart of the deterministic explanations below (same figures and evidence)."""
    evidence_ids = tuple(item.record_id for item in order.evidence)
    evidence_text = ", ".join(evidence_ids) if evidence_ids else "no evidence attached yet"
    hypotheses: tuple[HypothesisItem, ...] = ()
    if order.root_cause_code == "IN_TRANSIT":
        payout = order.expected_payout_date or "date not set"
        what = (
            f"Order {order.order_id} is still within its settlement window (funds in transit); "
            f"open exposure is {format_vnd(order.open_exposure_vnd)}."
        )
        why = f"Channel {order.channel_code} is inside its normal payout cycle (expected payout: {payout}). This is not a loss."
        next_step = f"Do not raise a claim now. Check again after {payout}. No approval is needed."
    elif order.root_cause_code == "NONE":
        what = f"Order {order.order_id} is fully matched with open exposure {format_vnd(0)}."
        why = f"The amount received on channel {order.channel_code} matches the contract rules (root cause: NONE)."
        next_step = "No proposal or approval is needed for this order."
    else:
        if order.open_exposure_vnd < 0:
            what = f"Order {order.order_id} is holding customer money ({format_vnd(order.open_exposure_vnd)}). Priority #1: review the refund or void."
            if order.customer_payable_vnd is not None and order.customer_payable_vnd != abs(order.open_exposure_vnd):
                what += (
                    f" Gross amount to return to the customer: {format_vnd(order.customer_payable_vnd)}; "
                    f"net excess held by the shop after fees: {format_vnd(abs(order.open_exposure_vnd))}."
                )
        elif order.open_exposure_vnd > 0:
            what = f"Order {order.order_id} on channel {order.channel_code} is still short by {format_vnd(order.open_exposure_vnd)}."
        else:
            what = f"Order {order.order_id} has a reconciliation exception {order.root_cause_code} with open exposure {format_vnd(0)}."
        why = f"Root cause {order.root_cause_code} on channel {order.channel_code}; evidence: {evidence_text}."
        if order.contractual_net_vnd is None:
            why += " Contractual net: not determined by contract"
            why += (
                f" (estimated {format_vnd(order.estimated_net_vnd)} under a rail assumption)."
                if order.rail_assumption and order.estimated_net_vnd is not None
                else "."
            )
        approvers = (
            "no approval needed"
            if order.approval_level == 0
            else "2 independent approvals required" if order.approval_level >= 2 else "1 authorized approver required"
        )
        next_step = (
            f"Ask {order.owner_team or 'the reconciliation team'} to check the evidence ({evidence_text}), "
            f"prepare the proposal and submit it for review ({approvers})."
        )
        if is_ambiguous_order(order):
            hypotheses = (
                HypothesisItem(
                    statement=f"Assumptions or secondary signals for {order.root_cause_code} need further proof beyond the current evidence ({evidence_text}).",
                    evidence_ids=evidence_ids,
                    confidence="medium",
                ),
            )
    return ExplanationResult(
        what_happened=what,
        why=why,
        next_step=next_step,
        confidence="medium" if hypotheses else "high",
        hypotheses=hypotheses,
        disclaimer=ADVISORY_DISCLAIMER_EN,
        model=model,
        fallback_used=fallback_used,
    )


def _draft_content_en(order: OrderContext, draft_type: DraftType, *, two_approvers: bool) -> str:
    evidence_ids = ", ".join(item.record_id for item in order.evidence) or "no evidence attached yet"
    approval = "2 independent approvers" if two_approvers else "1 authorized approver"
    if draft_type == "refund":
        title = f"[Priority #1] Refund/void proposal for overpaid order {order.order_id}"
        amounts = (
            f"- Gross amount to return to the customer: {format_vnd(order.customer_payable_vnd or abs(order.open_exposure_vnd))}\n"
            f"- Net excess held by the shop after fees: {format_vnd(abs(order.open_exposure_vnd))}"
        )
        if order.fees is not None and order.fees.processing_fee_vnd > 0:
            amounts += f"\n- Gateway fee to reconcile separately: {format_vnd(order.fees.processing_fee_vnd)}"
        limit = "no refund has been made"
    elif draft_type == "journal":
        title = f"Ledger adjustment proposal for order {order.order_id}"
        amounts = f"- Open exposure recorded: {format_vnd(order.open_exposure_vnd)}"
        limit = "nothing has been posted"
    else:
        title = f"Reconciliation claim for the shortfall on order {order.order_id}"
        amounts = f"- Outstanding amount to explain or pay: {format_vnd(abs(order.open_exposure_vnd))}"
        limit = "no claim has been sent"
    return (
        f"Subject: {title}\n"
        f"- Shop: {order.merchant_id} | Channel: {order.channel_code} | Root cause: {order.root_cause_code}\n"
        f"{amounts}\n"
        f"- Evidence attached: {evidence_ids}\n"
        f"- Approval control: {approval} must confirm before any action. (Draft for review: {limit})."
    )


def build_in_transit_or_none_explanation(order: OrderContext) -> ExplanationResult:
    """Branch 0 (0-LLM) deterministic explanation for IN_TRANSIT and NONE orders."""
    if order.locale == "en":
        return _explanation_en(order, model="deterministic-fast-path", fallback_used=False)
    if order.root_cause_code == "IN_TRANSIT":
        payout_text = order.expected_payout_date or "chưa có ngày hẹn cụ thể"
        return ExplanationResult(
            what_happened=(
                f"Đơn {order.order_id} đang trong hạn quyết toán (tiền đang về), "
                f"sai lệch mở hiện tại là {format_vnd(order.open_exposure_vnd)}."
            ),
            why=(
                f"Kênh {order.channel_code} vẫn còn trong chu kỳ chi trả chuẩn "
                f"(ngày dự kiến tiền về: {payout_text}), chưa phải khoản thất thoát."
            ),
            next_step=(
                f"Không khiếu nại ở thời điểm này; theo dõi và đối chiếu lại sau ngày {payout_text}. "
                "Đơn không cần phê duyệt hành động."
            ),
            confidence="high",
            hypotheses=(),
            model="deterministic-fast-path",
            fallback_used=False,
        )

    return ExplanationResult(
        what_happened=(
            f"Đơn {order.order_id} đã đối soát khớp đủ với sai lệch mở {format_vnd(0)}."
        ),
        why=(
            f"Số tiền thực nhận trên kênh {order.channel_code} khớp với quy tắc hợp đồng "
            "(mã nguyên nhân: NONE)."
        ),
        next_step="Không cần lập đề xuất xử lý hay phê duyệt thêm cho đơn này.",
        confidence="high",
        hypotheses=(),
        model="deterministic-fast-path",
        fallback_used=False,
    )


def build_explain_fallback(
    order: OrderContext, *, model: str = "deterministic-fallback", fallback_used: bool = True
) -> ExplanationResult:
    """Deterministic grounded explanation fallback for Flow 1."""
    if order.root_cause_code in ("IN_TRANSIT", "NONE"):
        return build_in_transit_or_none_explanation(order)
    if order.locale == "en":
        return _explanation_en(order, model=model, fallback_used=fallback_used)

    evidence_ids = tuple(item.record_id for item in order.evidence)
    evidence_text = (
        ", ".join(evidence_ids) if evidence_ids else "chưa có chứng từ đính kèm"
    )
    approval_text = (
        "không cần phê duyệt"
        if order.approval_level == 0
        else (
            "cần 2 người duyệt độc lập (vượt ngưỡng 1.000.000 ₫ hoặc có điều chỉnh sổ sách)"
            if order.approval_level >= 2
            else "cần 1 người duyệt có thẩm quyền"
        )
    )

    if order.open_exposure_vnd < 0:
        gross_note = ""
        if (
            order.customer_payable_vnd is not None
            and order.customer_payable_vnd != abs(order.open_exposure_vnd)
        ):
            gross_note = (
                f" Số giao dịch cần hoàn/hủy cho khách là {format_vnd(order.customer_payable_vnd)}; "
                f"chênh lệch ròng cửa hàng đang giữ thừa sau phí là {format_vnd(abs(order.open_exposure_vnd))}."
            )
        what_happened = (
            f"Đơn {order.order_id} đang giữ thừa tiền của khách ({format_vnd(order.open_exposure_vnd)}) "
            f"— Ưu tiên #1 cần rà soát hoàn/hủy giao dịch.{gross_note}"
        )
    elif order.open_exposure_vnd > 0:
        what_happened = (
            f"Đơn {order.order_id} trên kênh {order.channel_code} còn thiếu "
            f"{format_vnd(order.open_exposure_vnd)} chưa về đủ."
        )
    else:
        what_happened = (
            f"Đơn {order.order_id} ghi nhận ngoại lệ đối soát {order.root_cause_code} "
            f"với sai lệch mở {format_vnd(0)}."
        )

    net_note = ""
    if order.contractual_net_vnd is None:
        if order.rail_assumption and order.estimated_net_vnd is not None:
            net_note = (
                f" Thực nhận theo hợp đồng: Chưa xác định theo hợp đồng "
                f"(tạm ước tính {format_vnd(order.estimated_net_vnd)} theo giả định tuyến)."
            )
        else:
            net_note = " Thực nhận theo hợp đồng: Chưa xác định theo hợp đồng."

    why = (
        f"Mã nguyên nhân đối soát là {order.root_cause_code} trên kênh {order.channel_code}; "
        f"chứng từ liên quan: {evidence_text}.{net_note}"
    )

    owner_label = order.owner_team or "đội vận hành đối soát"
    next_step = (
        f"Giao {owner_label} kiểm tra lại chứng từ ({evidence_text}), chuẩn bị đề xuất phù hợp "
        f"và trình duyệt ({approval_text})."
    )

    hypotheses: tuple[HypothesisItem, ...] = ()
    confidence: str = "high"
    if is_ambiguous_order(order):
        confidence = "medium"
        hypotheses = (
            HypothesisItem(
                statement=(
                    f"Cần xác minh bổ sung giả định/tín hiệu phụ cho mã {order.root_cause_code} "
                    f"dựa trên chứng từ hiện có ({evidence_text})."
                ),
                evidence_ids=evidence_ids,
                confidence="medium",
            ),
        )

    return ExplanationResult(
        what_happened=what_happened,
        why=why,
        next_step=next_step,
        confidence=confidence,  # type: ignore[arg-type]
        hypotheses=hypotheses,
        model=model,
        fallback_used=fallback_used,
    )


def build_draft_fallback(
    order: OrderContext,
    draft_type: DraftType,
    *,
    model: str = "deterministic-fallback",
    fallback_used: bool = True,
) -> DraftResult:
    """Deterministic grounded draft fallback enforcing refund gross/net split & 2-level approval."""
    two_approvers = (
        order.approval_level >= 2 or order.changes_books or abs(order.open_exposure_vnd) > 1_000_000
    )
    if order.locale == "en":
        return DraftResult(
            draft_type=draft_type,
            content=_draft_content_en(order, draft_type, two_approvers=two_approvers),
            disclaimer=ADVISORY_DISCLAIMER_EN,
            model=model,
            fallback_used=fallback_used,
        )
    evidence_ids = ", ".join(item.record_id for item in order.evidence) or "chưa có chứng từ đính kèm"
    approval_note = (
        "Yêu cầu 2 người duyệt độc lập trước khi thực hiện."
        if two_approvers
        else "Yêu cầu 1 người duyệt có thẩm quyền xác nhận trước khi thực hiện."
    )

    if draft_type == "refund":
        customer_gross = order.customer_payable_vnd or abs(order.open_exposure_vnd)
        net_held = abs(order.open_exposure_vnd)
        fee_line = ""
        if order.fees is not None and order.fees.processing_fee_vnd > 0:
            fee_line = (
                f"\n- Phí cổng thanh toán phát sinh cần đối soát riêng: "
                f"{format_vnd(order.fees.processing_fee_vnd)}"
            )
        content = (
            f"Tiêu đề: [Ưu tiên #1] Đề xuất hoàn/hủy giao dịch thu thừa cho đơn {order.order_id}\n"
            f"- Cửa hàng: {order.merchant_id} | Kênh: {order.channel_code} | Mã nguyên nhân: {order.root_cause_code}\n"
            f"- Số tiền cần hoàn/void cho khách hàng (theo giao dịch gốc): {format_vnd(customer_gross)}\n"
            f"- Chênh lệch ròng cửa hàng đang giữ thừa sau phí: {format_vnd(net_held)}{fee_line}\n"
            f"- Chứng từ đính kèm: {evidence_ids}\n"
            f"- Kiểm soát phê duyệt: {approval_note} (Bản nháp tham khảo — chưa tự động hoàn tiền)."
        )
    elif draft_type == "journal":
        content = (
            f"Tiêu đề: Đề xuất bút toán điều chỉnh sổ kế toán cho đơn {order.order_id}\n"
            f"- Cửa hàng: {order.merchant_id} | Kênh: {order.channel_code} | Mã nguyên nhân: {order.root_cause_code}\n"
            f"- Sai lệch mở ghi nhận: {format_vnd(order.open_exposure_vnd)}\n"
            f"- Chứng từ đính kèm: {evidence_ids}\n"
            f"- Kiểm soát phê duyệt: {approval_note} (Bản nháp tham khảo — chưa tự động ghi sổ)."
        )
    else:
        content = (
            f"Tiêu đề: Yêu cầu đối soát và khiếu nại khoản thiếu cho đơn {order.order_id}\n"
            f"- Cửa hàng: {order.merchant_id} | Kênh: {order.channel_code} | Mã nguyên nhân: {order.root_cause_code}\n"
            f"- Khoản tiền còn thiếu đề nghị làm rõ/chi trả: {format_vnd(abs(order.open_exposure_vnd))}\n"
            f"- Chứng từ đính kèm: {evidence_ids}\n"
            f"- Kiểm soát phê duyệt: {approval_note} (Bản nháp tham khảo — chưa tự động gửi khiếu nại)."
        )

    return DraftResult(
        draft_type=draft_type,
        content=content,
        model=model,
        fallback_used=fallback_used,
    )


def select_vpbank_service_for_order(order: OrderContext) -> tuple[VpbankServiceName, str | None]:
    """Deterministic mapping of order channel/method to VPBank service + mandatory scope note."""
    channel = order.channel_code.upper()
    method = (order.method_code or "").upper()
    has_cod_evidence = any(item.source.upper() == "COD" for item in order.evidence)

    if channel in ("SHOPEE", "TIKTOK", "LAZADA", "GRAB", "SFOOD", "GRABFOOD", "SHOPEEFOOD"):
        return (
            "MerchantQR",
            (
                f"Đơn thuộc kênh sàn {channel} nên dịch vụ VPBank không thay thế trực tiếp luồng "
                "quyết toán của sàn; ngân hàng chỉ hỗ trợ gói bằng chứng đối soát và tối ưu cho "
                "doanh thu trực tiếp tại quầy/website."
            ),
        )
    if method == "COD" or has_cod_evidence:
        return (
            "MerchantQR",
            (
                "Đơn thuộc luồng thu hộ COD nên dịch vụ VPBank không thay thế trực tiếp hãng vận chuyển; "
                "ngân hàng chỉ hỗ trợ gói bằng chứng đối soát COD và áp dụng MerchantQR cho doanh thu "
                "chuyển khoản/QR trực tiếp."
            ),
        )
    if channel == "WEB":
        if method in ("CARD", "ECOM", "VNPAY", "ONEPAY"):
            return ("EcomPay", None)
        return ("MerchantQR", None)
    if channel == "POS":
        if method == "CARD":
            return ("POS/SmartPOS", None)
        return ("MerchantQR", None)
    return ("MerchantQR", None)


def build_vpbank_suggestion_fallback(
    order: OrderContext,
    chunk: KnowledgeChunk | None,
    *,
    service_override: VpbankServiceName | None = None,
    model: str = "deterministic-fallback",
    fallback_used: bool = True,
) -> VpbankSuggestionResult:
    default_service, scope_note = select_vpbank_service_for_order(order)
    service = service_override or default_service
    meta = chunk.metadata if chunk is not None else {}
    fee_text = str(
        meta.get(
            "fee_text",
            "Biểu phí VPBank hiệu lực 01/08/2026 (chưa VAT): VietQR Pay 0,3%; VietQR Global 0,6%.",
        )
    )
    settlement_text = str(meta.get("settlement_time_text", VPBANK_SLA_ASSUMPTION_TEXT))
    source_text = str(
        meta.get(
            "source_text",
            "Biểu phí dịch vụ chấp nhận thanh toán VPBank, hiệu lực 01/08/2026 (chưa VAT).",
        )
    )
    reason = (
        f"Gợi ý {service} cho cửa hàng {order.merchant_id} (kênh {order.channel_code}) "
        f"để tăng tỷ lệ tự đối soát theo mã đơn và minh bạch phí theo biểu niêm yết 01/08/2026."
    )
    return VpbankSuggestionResult(
        service=service,
        reason=reason,
        scope_note=scope_note,
        fee_text=fee_text,
        settlement_time_text=settlement_text,
        source_text=source_text,
        effective_date=chunk.effective_date if chunk is not None else "2026-08-01",
        model=model,
        fallback_used=fallback_used,
    )


def build_channel_advisory_item(
    channel: ChannelEvaluationInput,
    chunks_by_service: dict[str, KnowledgeChunk],
) -> ChannelVpbankRecommendation:
    """Honest, R4-compliant channel recommendation aligned with BRD v1.1 7 criteria."""
    ch = channel.channel_code.upper()
    methods = {m.upper() for m in channel.method_codes}
    missing = channel.criteria_scores.missing_criteria()
    missing_note = (
        f" Tiêu chí chưa đủ bằng chứng để so sánh: {', '.join(missing)}."
        if missing
        else ""
    )

    # E-commerce marketplaces or COD-only flows -> evidence_only
    if ch in ("SHOPEE", "TIKTOK", "LAZADA", "GRABFOOD", "SHOPEEFOOD") or methods == {"COD"}:
        return ChannelVpbankRecommendation(
            channel_code=channel.channel_code,
            eligible=False,
            recommendation_mode="evidence_only",
            recommended_service=None,
            reason=(
                f"Kênh {ch} có kết luận '{channel.verdict}' theo 7 tiêu chí đối soát; "
                "vì luồng tiền đi qua sàn/đơn vị thu hộ nên ngân hàng chỉ hỗ trợ gói bằng chứng đối soát."
                f"{missing_note}"
            ),
            scope_note=(
                f"Không áp dụng thay thế trực tiếp luồng sàn/COD trên kênh {ch}; "
                "chỉ hỗ trợ gói bằng chứng và tập trung dòng tiền về tài khoản."
            ),
            fee_text="Không áp dụng dịch vụ acquiring trực tiếp cho luồng sàn/COD.",
            settlement_time_text=VPBANK_SLA_ASSUMPTION_TEXT,
            source_text="Biểu phí dịch vụ chấp nhận thanh toán VPBank hiệu lực 01/08/2026 (chưa VAT).",
            unpublished_notes=("Thời gian quyết toán SLA chưa công bố trong biểu phí 01/08/2026.",),
            missing_criteria=missing,
        )

    if ch == "POS":
        # Honest advice for low card volume (< 60M VND/month POS waiver threshold)
        if "CARD" in methods and channel.monthly_noncash_vnd >= 60_000_000:
            svc: VpbankServiceName = "POS/SmartPOS"
            chunk = chunks_by_service.get(svc)
            reason = (
                f"Doanh số không tiền mặt tại quầy đạt ngưỡng miễn phí thuê máy POS "
                f"(>= 60.000.000 ₫/tháng), phù hợp cân nhắc {svc}.{missing_note}"
            )
            scope_note = "Áp dụng cho giao dịch thẻ tại quầy POS."
        else:
            svc = "MerchantQR"
            chunk = chunks_by_service.get(svc)
            reason = (
                "Doanh số thẻ tại quầy hiện dưới ngưỡng 60.000.000 ₫/tháng (miễn thuê POS) và "
                "100.000.000 ₫/tháng (miễn thuê SoftPOS), nên chưa khuyến nghị lắp máy POS trả phí cố định; "
                "chỉ cân nhắc MerchantQR (VietQR Pay 0,3%) khi cần QR động gắn mã đơn hoặc thay cổng QR phí cao hơn."
                f"{missing_note}"
            )
            scope_note = "Áp dụng cho giao dịch QR tại quầy; nếu có luồng COD chỉ hỗ trợ gói bằng chứng."
    else:
        # WEB or other direct channel
        if "CARD" in methods or "ECOM" in methods or "ONEPAY" in methods:
            svc = "EcomPay"
            chunk = chunks_by_service.get(svc)
            reason = (
                f"Kênh {ch} (kết luận '{channel.verdict}') chấp nhận thanh toán trực tuyến; "
                "có thể cân nhắc EcomPay (thẻ nội địa 0,7% + 1.500 ₫/GD), lưu ý phí duy trì "
                "700.000 ₫/MID/tháng nếu bật cổng thẻ quốc tế."
                f"{missing_note}"
            )
            scope_note = "Áp dụng cho doanh thu trực tuyến qua website; luồng COD chỉ hỗ trợ gói bằng chứng."
        else:
            svc = "MerchantQR"
            chunk = chunks_by_service.get(svc)
            reason = (
                f"Kênh {ch} phù hợp cân nhắc MerchantQR (VietQR Pay 0,3%) để gắn mã đơn tự đối soát."
                f"{missing_note}"
            )
            scope_note = "Áp dụng cho giao dịch QR trực tiếp; luồng COD/sàn chỉ hỗ trợ gói bằng chứng."

    meta = chunk.metadata if chunk is not None else {}
    return ChannelVpbankRecommendation(
        channel_code=channel.channel_code,
        eligible=True,
        recommendation_mode="service",
        recommended_service=svc,
        reason=reason,
        scope_note=scope_note,
        fee_text=str(meta.get("fee_text", "Biểu phí VPBank hiệu lực 01/08/2026 (chưa VAT).")),
        settlement_time_text=str(meta.get("settlement_time_text", VPBANK_SLA_ASSUMPTION_TEXT)),
        source_text=str(
            meta.get(
                "source_text",
                "Biểu phí dịch vụ chấp nhận thanh toán VPBank, hiệu lực 01/08/2026 (chưa VAT).",
            )
        ),
        effective_date=chunk.effective_date if chunk is not None else "2026-08-01",
        unpublished_notes=tuple(chunk.unpublished_notes) if chunk is not None else (),
        missing_criteria=missing,
    )


def build_vpbank_advisory_fallback(
    ctx: VpbankAdvisoryRequestContext,
    chunks: Sequence[KnowledgeChunk],
    *,
    model: str = "deterministic-fallback",
    fallback_used: bool = True,
) -> VpbankAdvisoryResult:
    chunks_by_service: dict[str, KnowledgeChunk] = {}
    for ch in chunks:
        svc_name = str(ch.metadata.get("service_name", "")).strip()
        if svc_name:
            chunks_by_service[svc_name] = ch

    items = tuple(
        build_channel_advisory_item(channel, chunks_by_service) for channel in ctx.channels
    )
    return VpbankAdvisoryResult(
        merchant_id=ctx.merchant_id,
        recommendations=items,
        criteria_count=7,
        model=model,
        fallback_used=fallback_used,
    )


def build_period_summary_fallback(
    ctx: PeriodSummaryContext,
    *,
    model: str = "deterministic-fallback",
    fallback_used: bool = True,
) -> PeriodSummaryResult:
    m = ctx.overview_metrics
    top_issues = ", ".join(
        f"{item.root_cause_code} ({item.order_count} đơn, {format_vnd(item.open_exposure_vnd)})"
        for item in ctx.open_issues_by_root_cause[:3]
    ) or "chưa ghi nhận nhóm sai lệch mở nổi bật"

    resolved_body = (
        ctx.resolved_actions_summary.strip()
        if ctx.resolved_actions_summary.strip()
        else "Tiếp tục rà soát chứng từ, ưu tiên hoàn tiền thu thừa cho khách và trình duyệt đúng cấp."
    )

    points = (
        SummaryPoint(
            section="overview",
            title="Tổng quan đối soát trong kỳ",
            body=(
                f"Kỳ {ctx.period_label} ghi nhận {m.total_orders} đơn, GMV {format_vnd(m.gmv_vnd)}, "
                f"tỷ lệ khớp {m.match_rate * 100:.1f}%, tiền đang về {format_vnd(m.in_transit_vnd)} "
                f"và sai lệch mở {format_vnd(m.open_exposure_vnd)}."
            ),
        ),
        SummaryPoint(
            section="open_issues",
            title="Sai lệch mở cần xử lý",
            body=f"Các nhóm sai lệch mở chính: {top_issues}.",
        ),
        SummaryPoint(
            section="resolved_and_next",
            title="Tiến độ xử lý & bước tiếp theo",
            body=resolved_body,
        ),
    )
    return PeriodSummaryResult(
        period_label=ctx.period_label,
        summary_points=points,
        model=model,
        fallback_used=fallback_used,
    )


def build_cashflow_summary_fallback(
    ctx: CashflowSummaryContext,
    *,
    model: str = "deterministic-fallback",
    fallback_used: bool = True,
) -> CashflowSummaryResult:
    m = ctx.metrics
    priority_alert: str | None = None
    if m.cs3a_overpaid_rate > 0:
        priority_alert = (
            f"Ưu tiên #1: Phát hiện tỷ lệ giữ thừa tiền khách CS3a = {m.cs3a_overpaid_rate * 100:.2f}% "
            "— cần rà soát hoàn/hủy giao dịch cho khách hàng trước mọi khoản khác."
        )

    if ctx.perspective == "bank":
        points = (
            SummaryPoint(
                section="cashflow_quality",
                title="Chất lượng dòng tiền đã đối soát",
                body=(
                    f"Tính đến {ctx.as_of_date}, doanh thu khớp đạt {format_vnd(m.cs1_matched_vnd)}, "
                    f"tỷ lệ về đúng hạn CS2 = {m.cs2_on_time_rate * 100:.1f}%, "
                    f"tiền đang về CS5 = {format_vnd(m.cs5_in_transit_vnd)}."
                ),
            ),
            SummaryPoint(
                section="concentration_and_risk",
                title="Mức tập trung kênh & sai lệch mở",
                body=(
                    f"Kênh chiếm tỷ trọng lớn nhất là {m.cs4_top_channel_code} "
                    f"({m.cs4_top_channel_share * 100:.1f}%), tỷ trọng COD {m.cs4_cod_share * 100:.1f}%, "
                    f"sai lệch mở khác CS3b = {m.cs3b_other_open_rate * 100:.2f}%."
                ),
            ),
            SummaryPoint(
                section="rm_advisory_next",
                title="Gợi ý trao đổi cho RM",
                body=(
                    "Trao đổi với cửa hàng về xử lý các khoản sai lệch mở, tối ưu kênh thanh toán "
                    "phù hợp và luôn lưu ý dữ liệu chưa đủ để đánh giá tín dụng."
                ),
            ),
        )
    else:
        points = (
            SummaryPoint(
                section="cashflow_health",
                title="Sức khỏe tiền về của cửa hàng",
                body=(
                    f"Tính đến {ctx.as_of_date}, tiền đã khớp {format_vnd(m.cs1_matched_vnd)}, "
                    f"về đúng hạn {m.cs2_on_time_rate * 100:.1f}%, tiền đang về trong hạn "
                    f"{format_vnd(m.cs5_in_transit_vnd)}."
                ),
            ),
            SummaryPoint(
                section="open_risks",
                title="Rủi ro tồn đọng & phụ thuộc kênh",
                body=(
                    f"Kênh chính {m.cs4_top_channel_code} chiếm {m.cs4_top_channel_share * 100:.1f}% "
                    f"(COD {m.cs4_cod_share * 100:.1f}%); tỷ lệ sai lệch mở khác CS3b là "
                    f"{m.cs3b_other_open_rate * 100:.2f}%."
                ),
            ),
            SummaryPoint(
                section="merchant_next_step",
                title="Việc nên làm ngay",
                body=(
                    "Ưu tiên xử lý hoàn tiền thu thừa (nếu có), theo dõi nhóm quá hạn và kiểm tra "
                    "đề xuất tối ưu kênh thu tại màn hình SC-5."
                ),
            ),
        )

    return CashflowSummaryResult(
        perspective=ctx.perspective,
        overall_level=ctx.overall_level,
        priority_alert=priority_alert,
        summary_points=points,
        data_limitations=CASHFLOW_DATA_LIMITATIONS,
        model=model,
        fallback_used=fallback_used,
    )
