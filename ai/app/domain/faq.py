"""Pure static bilingual FAQ catalog (app usage, root cause definitions, consent) — ZERO live numbers."""

from __future__ import annotations

import math
import re
from collections.abc import Sequence
from dataclasses import dataclass

from app.domain.models import Locale

_ORDER_ID_RE = re.compile(r"\bORD-\d{5}\b", re.IGNORECASE)
_ISO_DATE_RE = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")
_VN_DATE_RE = re.compile(r"\b\d{1,2}/\d{1,2}(?:/20\d{2})?\b")
_TOKEN_RE = re.compile(r"[0-9a-zA-ZÀ-ỹ_]+")

# Signals that indicate the user wants live merchant/order data rather than a static FAQ answer.
_DATA_QUERY_SIGNALS: tuple[str, ...] = (
    "bao nhiêu",
    "how many",
    "how much",
    "are there",
    "do i have",
    "có đơn nào",
    "đơn nào",
    "xem đơn",
    "show ",
    "check ",
    "kiểm tra",
    "tình trạng",
    "sai lệch",
    "exposure",
    "tổng quan",
    "doanh thu",
    "revenue",
    "overview",
    "tổng số",
    "thống kê",
    "lọc ",
    "filter ",
    "danh sách",
    "list ",
    "đơn này",
    "this order",
    "kiểm tra lại",
    "điều tra lại",
    "reinvestigate",
    "soạn nháp",
    "điền sẵn",
    "bản nháp",
    "prepare draft",
    "prefill draft",
    "kỳ này",
    "tháng ",
    "quá hạn",
    "danh mục",
    "portfolio",
    "biểu phí",
    "fee schedule",
    "đề xuất kênh",
    "recommend",
)


@dataclass(frozen=True)
class FaqEntry:
    faq_id: str
    category: str
    sample_questions: tuple[str, ...]
    keywords: tuple[str, ...]
    answer_vi: str
    answer_en: str
    suggested_vi: tuple[str, ...]
    suggested_en: tuple[str, ...]
    screen_hint: str | None = None


FAQ_ENTRIES: tuple[FaqEntry, ...] = (
    FaqEntry(
        faq_id="faq-app-usage",
        category="app_guide",
        sample_questions=(
            "Cách sử dụng DOSANA như thế nào?",
            "Hướng dẫn sử dụng ứng dụng DOSANA",
            "DOSANA làm được những gì?",
            "How do I use DOSANA?",
            "What can DOSANA do?",
        ),
        keywords=(
            "cách sử dụng dosana",
            "cách dùng dosana",
            "hướng dẫn cách dùng",
            "hướng dẫn sử dụng",
            "dosana làm được gì",
            "how to use dosana",
            "how do i use dosana",
            "what can dosana do",
        ),
        answer_vi=(
            "DOSANA là trợ lý đối soát doanh thu và dòng tiền đa kênh (advisory-only). "
            "Bạn có thể: (1) xem Tổng quan dòng tiền và tỷ lệ khớp, (2) kiểm tra chi tiết từng đơn lệch tại Đối soát giao dịch, "
            "(3) trình duyệt 2 cấp hoặc đóng thủ công tại Yêu cầu xử lý, (4) nạp file CSV tại Nạp dữ liệu, "
            "và (5) quản lý quyền đồng ý và xem Nhật ký kiểm toán. Hệ thống chỉ đề xuất và tạo bản nháp, không tự động hoàn tiền hay ghi sổ."
        ),
        answer_en=(
            "DOSANA is an advisory-only multi-channel revenue reconciliation and cashflow assistant. "
            "You can: (1) review Cashflow Overview and match rate, (2) inspect individual discrepancies under Reconciliation, "
            "(3) manage 2-level approvals under Action Queue, (4) validate CSV files under Import Data, "
            "and (5) manage Consent and inspect the Audit Log. DOSANA only recommends and drafts actions — it never executes refunds or ledger postings automatically."
        ),
        suggested_vi=(
            "Có bao nhiêu giao dịch bất thường hiện tại?",
            "Tóm tắt tổng quan doanh thu cửa hàng này",
            "Mã IN_TRANSIT nghĩa là gì?",
        ),
        suggested_en=(
            "How many anomalous transactions are there?",
            "Show the revenue overview for this merchant",
            "What does IN_TRANSIT mean?",
        ),
        screen_hint="SC-1",
    ),
    FaqEntry(
        faq_id="faq-consent-rules",
        category="consent",
        sample_questions=(
            "Cơ chế đồng ý consent hoạt động như thế nào?",
            "Nếu tắt chia sẻ dữ liệu vpbank_sharing thì sao?",
            "Có mấy loại quyền đồng ý trong DOSANA?",
            "How does consent work in DOSANA?",
            "What happens if I revoke vpbank_sharing consent?",
        ),
        keywords=(
            "cơ chế đồng ý",
            "quyền đồng ý",
            "tắt chia sẻ",
            "vpbank_sharing là gì",
            "ai_explanation là gì",
            "data_processing là gì",
            "how does consent work",
            "how does vpbank_sharing",
            "revoke sharing",
            "disable sharing",
        ),
        answer_vi=(
            "DOSANA tách bạch 3 mục đích đồng ý độc lập: (1) data_processing — xử lý & kiểm tra file CSV đối soát nội bộ, "
            "(2) ai_explanation — cho phép Trợ lý AI đọc số liệu đã ẩn PII để giải thích và soạn bản nháp, "
            "(3) vpbank_sharing — chia sẻ chỉ số dòng tiền tổng hợp (SC-7) cho RM VPBank (không chia sẻ chi tiết từng đơn hay PII người mua). "
            "Mọi quyền mặc định tắt và có thể thu hồi bất kỳ lúc nào tại mục Hồ sơ & đồng ý."
        ),
        answer_en=(
            "DOSANA separates three independent consent purposes: (1) data_processing for internal CSV reconciliation checks, "
            "(2) ai_explanation so the AI Assistant can read PII-masked metrics to explain discrepancies and draft actions, and "
            "(3) vpbank_sharing to share aggregate cashflow health summaries (SC-7) with VPBank RMs without exposing order details or buyer PII. "
            "All consents default to off and can be revoked anytime under Consent & Privacy."
        ),
        suggested_vi=(
            "Tổng quan doanh thu cửa hàng hiện tại ra sao?",
            "DOSANA có tự động hoàn tiền hay ghi sổ không?",
            "Mã DUPLICATE_CAPTURE nghĩa là gì?",
        ),
        suggested_en=(
            "What is the current revenue overview?",
            "Does DOSANA execute refunds automatically?",
            "What does DUPLICATE_CAPTURE mean?",
        ),
        screen_hint="SC-6",
    ),
    FaqEntry(
        faq_id="faq-advisory-policy",
        category="app_guide",
        sample_questions=(
            "DOSANA có tự động hoàn tiền hay ghi sổ không?",
            "AI có tự duyệt đơn hoặc gửi khiếu nại không?",
            "Does DOSANA automatically refund or post journal entries?",
            "Can the AI auto-approve orders?",
        ),
        keywords=(
            "tự động hoàn tiền",
            "tự ghi sổ",
            "tự duyệt",
            "tự gửi khiếu nại",
            "automatically refund",
            "auto-approve",
            "post journal automatically",
        ),
        answer_vi=(
            "Không. DOSANA hoạt động theo nguyên tắc advisory-only: hệ thống chỉ phân tích đối soát, giải thích nguyên nhân "
            "và tạo bản nháp tham khảo. Mọi quyết định hoàn tiền, khiếu nại, ghi sổ kế toán hoặc đóng hồ sơ đều cần con người kiểm tra và phê duyệt."
        ),
        answer_en=(
            "No. DOSANA is strictly advisory-only: it analyzes reconciliation data, explains discrepancies, and prepares draft actions. "
            "Every refund, dispute claim, accounting journal entry, or manual closure requires human review and approval."
        ),
        suggested_vi=(
            "Quy trình duyệt 2 cấp hoạt động ra sao?",
            "Có bao nhiêu giao dịch bất thường cần xử lý?",
        ),
        suggested_en=(
            "How does 2-level approval work?",
            "How many anomalous orders need attention?",
        ),
        screen_hint="SC-4",
    ),
    FaqEntry(
        faq_id="faq-approval-policy",
        category="app_guide",
        sample_questions=(
            "Quy trình phê duyệt 2 cấp hoạt động như thế nào?",
            "Maker-Checker khác gì Chủ hộ xác nhận 2 bước?",
            "How does 2-level approval work?",
            "What is the difference between Maker-Checker and Sole-Owner 2-Step?",
        ),
        keywords=(
            "quy trình phê duyệt",
            "duyệt 2 cấp",
            "maker-checker",
            "chủ hộ xác nhận 2 bước",
            "sole_owner_2step",
            "dual_control",
            "2-level approval",
            "two-level approval",
        ),
        answer_vi=(
            "DOSANA hỗ trợ 2 chế độ phê duyệt cho các hồ sơ có sai lệch lớn hoặc có điều chỉnh sổ sách: "
            "(1) Maker–Checker (DUAL_CONTROL, bắt buộc với doanh nghiệp SME): cần 2 người duyệt khác nhau trong cùng cửa hàng xác nhận; "
            "(2) Chủ hộ xác nhận 2 bước (SOLE_OWNER_2STEP, cho hộ kinh doanh): chủ cửa hàng xác nhận Bước 1 rồi kiểm tra lại và xác nhận Bước 2. "
            "Mọi thao tác phê duyệt đều ghi vào Nhật ký kiểm toán."
        ),
        answer_en=(
            "DOSANA supports two approval policies for high-impact discrepancies or accounting adjustments: "
            "(1) Dual Control Maker–Checker (mandatory for SMEs): requires two distinct approvers within the same merchant tenant; "
            "(2) Sole-Owner 2-Step (available for household businesses): the owner initiates Step 1 and verifies again in Step 2. "
            "All approval steps are logged in the Audit Log."
        ),
        suggested_vi=(
            "Lọc các đơn đang chờ phê duyệt",
            "Có bao nhiêu giao dịch bất thường hiện tại?",
        ),
        suggested_en=(
            "Filter orders pending approval",
            "How many anomalous transactions are there?",
        ),
        screen_hint="SC-4",
    ),
    FaqEntry(
        faq_id="faq-rc-in-transit",
        category="root_cause_definition",
        sample_questions=(
            "Mã IN_TRANSIT nghĩa là gì?",
            "Tiền đang về trong hạn SLA có phải thất thoát không?",
            "What does IN_TRANSIT mean?",
            "Is IN_TRANSIT considered a revenue loss?",
        ),
        keywords=(
            "in_transit là gì",
            "in_transit nghĩa là gì",
            "what does in_transit mean",
            "what is in_transit",
            "is in_transit",
            "tiền đang về là gì",
            "trong hạn quyết toán là gì",
        ),
        answer_vi=(
            "IN_TRANSIT (Đang về trong hạn quyết toán) nghĩa là giao dịch vẫn đang nằm trong chu kỳ thanh toán bình thường (SLA) "
            "của sàn, cổng thanh toán hoặc đơn vị vận chuyển — KHÔNG phải thất thoát và chưa được lập khiếu nại cho đến khi quá hạn."
        ),
        answer_en=(
            "IN_TRANSIT means the order payout is still within the normal settlement SLA of the marketplace, payment gateway, or carrier. "
            "It is NOT a revenue loss, and claim drafts remain locked until the settlement deadline has passed."
        ),
        suggested_vi=(
            "Tổng quan tiền đang về của cửa hàng này",
            "Mã SETTLEMENT_LATE nghĩa là gì?",
        ),
        suggested_en=(
            "Show overview metrics for this merchant",
            "What does SETTLEMENT_LATE mean?",
        ),
    ),
    FaqEntry(
        faq_id="faq-rc-duplicate-capture",
        category="root_cause_definition",
        sample_questions=(
            "Mã DUPLICATE_CAPTURE là gì?",
            "Thu trùng khách hàng nghĩa là gì?",
            "What does DUPLICATE_CAPTURE mean?",
        ),
        keywords=(
            "duplicate_capture là gì",
            "duplicate_capture nghĩa là gì",
            "what does duplicate_capture mean",
            "what is duplicate_capture",
            "duplicate capture là gì",
            "thu trùng là gì",
            "trừ tiền hai lần là gì",
        ),
        answer_vi=(
            "DUPLICATE_CAPTURE (Bị trừ tiền hai lần) là trạng thái một đơn hàng ghi nhận nhiều hơn một giao dịch thu tiền thành công "
            "mà chưa có hoàn tiền tương ứng. Đây là nhóm ưu tiên cao nhất (P1) vì cửa hàng đang giữ thừa tiền của khách hàng và cần soát xét hoàn trả."
        ),
        answer_en=(
            "DUPLICATE_CAPTURE means a single order recorded multiple successful payment captures without a matching refund. "
            "It is classified as P1 highest priority because the merchant is holding excess customer funds that require review for refund."
        ),
        suggested_vi=(
            "Lọc các đơn rủi ro cao P1",
            "Có đơn nào bị trừ tiền hai lần không?",
        ),
        suggested_en=(
            "Filter high-risk P1 anomalies",
            "Are there any duplicate capture orders?",
        ),
    ),
    FaqEntry(
        faq_id="faq-rc-cod-not-remitted",
        category="root_cause_definition",
        sample_questions=(
            "Mã COD_NOT_REMITTED là gì?",
            "COD chưa nộp nghĩa là gì?",
            "What does COD_NOT_REMITTED mean?",
        ),
        keywords=(
            "cod_not_remitted là gì",
            "cod_not_remitted nghĩa là gì",
            "what does cod_not_remitted mean",
            "what is cod_not_remitted",
            "cod chưa nộp là gì",
        ),
        answer_vi=(
            "COD_NOT_REMITTED (COD đã thu nhưng chưa nộp về) xảy ra khi đơn vị vận chuyển đã thu tiền mặt từ khách hàng "
            "nhưng quá hạn đối soát vẫn chưa chuyển tiền về tài khoản cửa hàng. Bạn nên kiểm tra chứng từ COD và lập nháp khiếu nại đối soát với ĐVVC."
        ),
        answer_en=(
            "COD_NOT_REMITTED occurs when the shipping carrier collected cash on delivery from the buyer "
            "but has not remitted the funds past the settlement SLA. Inspect the COD evidence and prepare a carrier dispute draft."
        ),
        suggested_vi=(
            "Lọc các đơn COD chưa nộp",
            "Có bao nhiêu giao dịch bất thường?",
        ),
        suggested_en=(
            "Filter COD_NOT_REMITTED anomalies",
            "How many anomalous transactions are there?",
        ),
    ),
    FaqEntry(
        faq_id="faq-rc-fee-overcharge",
        category="root_cause_definition",
        sample_questions=(
            "Mã FEE_OVERCHARGE là gì?",
            "Phí cao hơn hợp đồng nghĩa là gì?",
            "What does FEE_OVERCHARGE mean?",
        ),
        keywords=(
            "fee_overcharge là gì",
            "fee_overcharge nghĩa là gì",
            "what does fee_overcharge mean",
            "what is fee_overcharge",
            "phí cao hơn hợp đồng là gì",
        ),
        answer_vi=(
            "FEE_OVERCHARGE (Phí cao hơn hợp đồng) xảy ra khi mức phí cổng thanh toán hoặc sàn thực thu cao hơn biểu phí hợp đồng hiệu lực. "
            "Bạn nên đối chiếu tuyến thanh toán/hợp đồng (có thể dùng Kiểm tra lại System 2) trước khi lập nháp khiếu nại phí."
        ),
        answer_en=(
            "FEE_OVERCHARGE indicates that the observed gateway or marketplace fee exceeds the contracted fee schedule. "
            "Verify the payment rail and active contract (optionally via System 2 reinvestigation) before drafting a fee dispute."
        ),
        suggested_vi=(
            "Lọc các đơn lệch phí FEE_OVERCHARGE",
            "Đề xuất kênh thu và biểu phí VPBank",
        ),
        suggested_en=(
            "Filter FEE_OVERCHARGE anomalies",
            "Recommend VPBank channels and fee schedule",
        ),
    ),
    FaqEntry(
        faq_id="faq-rc-settlement-late",
        category="root_cause_definition",
        sample_questions=(
            "Mã SETTLEMENT_LATE là gì?",
            "Payout quá hạn nghĩa là gì?",
            "What does SETTLEMENT_LATE mean?",
        ),
        keywords=(
            "settlement_late là gì",
            "settlement_late nghĩa là gì",
            "what does settlement_late mean",
            "what is settlement_late",
            "payout quá hạn là gì",
            "payout quá hạn nghĩa là gì",
        ),
        answer_vi=(
            "SETTLEMENT_LATE (Payout quá hạn) là đơn hàng đã vượt qua ngày dự kiến chi trả theo hợp đồng nhưng chưa nhận đủ báo có về tài khoản ngân hàng. "
            "Khác với IN_TRANSIT, đơn SETTLEMENT_LATE được xếp vào sai lệch mở cần theo dõi và đối chiếu với đối tác thanh toán."
        ),
        answer_en=(
            "SETTLEMENT_LATE means an order has passed its expected contractual payout date without full bank settlement credit. "
            "Unlike IN_TRANSIT, it is counted as an open discrepancy requiring follow-up with the payment provider."
        ),
        suggested_vi=(
            "Lọc các đơn payout quá hạn",
            "Tổng quan doanh thu cửa hàng này",
        ),
        suggested_en=(
            "Filter SETTLEMENT_LATE anomalies",
            "Show revenue overview for this merchant",
        ),
    ),
    FaqEntry(
        faq_id="faq-rc-other-codes",
        category="root_cause_definition",
        sample_questions=(
            "Các mã nguyên nhân lệch trong DOSANA gồm những gì?",
            "Giải thích các mã nguyên nhân gốc trong hệ thống",
            "What are the root cause codes in DOSANA?",
            "Explain TRANSFER_UNMATCHED and CHARGEBACK",
        ),
        keywords=(
            "các mã nguyên nhân",
            "mã nguyên nhân gồm",
            "root cause codes",
            "transfer_unmatched là gì",
            "chargeback là gì",
            "cancel_not_refunded là gì",
            "partial_payment là gì",
            "refund_not_synced là gì",
        ),
        answer_vi=(
            "DOSANA phân loại giao dịch theo các nhóm nguyên nhân gốc: "
            "nhóm thu thừa P1 (DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED), "
            "nhóm chậm/thiếu tiền về (SETTLEMENT_LATE, COD_NOT_REMITTED, PROVIDER_HOLD, SHIPPING_OMITTED, PARTIAL_PAYMENT), "
            "nhóm lệch phí & hạch toán (FEE_OVERCHARGE, FEE_NOT_ACCRUED, STALE_FEE_SCHEDULE, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED, REFUND_NOT_SYNCED, PAYOUT_NETTING), "
            "nhóm tranh chấp/khớp mã (CHARGEBACK, TRANSFER_UNMATCHED, ORDER_MAPPING_ERROR, FALSE_PAYMENT_SUCCESS, CASH_DRAWER_SHORT), "
            "và 2 trạng thái bình thường là NONE (đã khớp) và IN_TRANSIT (đang về trong hạn)."
        ),
        answer_en=(
            "DOSANA categorizes transactions into clear root cause groups: "
            "P1 customer overpayments (DUPLICATE_CAPTURE, CANCEL_NOT_REFUNDED), "
            "missing/late payouts (SETTLEMENT_LATE, COD_NOT_REMITTED, PROVIDER_HOLD, SHIPPING_OMITTED, PARTIAL_PAYMENT), "
            "fee & ledger variances (FEE_OVERCHARGE, FEE_NOT_ACCRUED, STALE_FEE_SCHEDULE, COMMISSION_NOT_ACCRUED, WITHHOLDING_NOT_ACCRUED, REFUND_NOT_SYNCED, PAYOUT_NETTING), "
            "disputes & mapping issues (CHARGEBACK, TRANSFER_UNMATCHED, ORDER_MAPPING_ERROR, FALSE_PAYMENT_SUCCESS, CASH_DRAWER_SHORT), "
            "plus normal states NONE (matched) and IN_TRANSIT (within SLA)."
        ),
        suggested_vi=(
            "Có bao nhiêu giao dịch bất thường của cửa hàng?",
            "Mã IN_TRANSIT nghĩa là gì?",
        ),
        suggested_en=(
            "How many anomalous transactions does this merchant have?",
            "What does IN_TRANSIT mean?",
        ),
    ),
)


def is_faq_eligible_question(question: str) -> bool:
    """Return False if the question asks for live numbers, specific orders, or period/filter queries."""
    text = (question or "").strip()
    if not text:
        return False
    if _ORDER_ID_RE.search(text) or _ISO_DATE_RE.search(text) or _VN_DATE_RE.search(text):
        return False
    lower = text.lower()
    # Explicit definitional FAQ trigger phrases take priority over broad data keywords (e.g. 'payout quá hạn nghĩa là gì?')
    if any(kw in lower for entry in FAQ_ENTRIES for kw in entry.keywords):
        return True
    if any(sig in lower for sig in _DATA_QUERY_SIGNALS):
        return False
    return True


def cosine_similarity(vec_a: Sequence[float], vec_b: Sequence[float]) -> float:
    """Compute cosine similarity between two equal-length vectors (returns 0.0 on empty/zero)."""
    if not vec_a or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a <= 0.0 or norm_b <= 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def _tokenize(text: str) -> set[str]:
    return {tok.lower() for tok in _TOKEN_RE.findall(text) if len(tok) >= 2}


def lexical_faq_match(
    question: str,
    entries: Sequence[FaqEntry] = FAQ_ENTRIES,
) -> FaqEntry | None:
    """Deterministic zero-network FAQ matcher used when no embedding provider is active."""
    if not is_faq_eligible_question(question):
        return None
    lower = question.strip().lower()
    # 1. Exact phrase / keyword trigger
    for entry in entries:
        if any(kw in lower for kw in entry.keywords):
            return entry

    # 2. High Jaccard/overlap against sample questions
    q_tokens = _tokenize(lower)
    if len(q_tokens) < 2:
        return None
    best_entry: FaqEntry | None = None
    best_score = 0.0
    for entry in entries:
        for sample in entry.sample_questions:
            s_tokens = _tokenize(sample)
            if not s_tokens:
                continue
            overlap = len(q_tokens & s_tokens)
            union = len(q_tokens | s_tokens)
            score = overlap / union if union else 0.0
            if score > best_score:
                best_score = score
                best_entry = entry
    if best_score >= 0.55:
        return best_entry
    return None


def faq_answer_for_locale(entry: FaqEntry, locale: Locale) -> str:
    return entry.answer_en if locale == "en" else entry.answer_vi


def faq_suggestions_for_locale(entry: FaqEntry, locale: Locale) -> tuple[str, ...]:
    return entry.suggested_en if locale == "en" else entry.suggested_vi
