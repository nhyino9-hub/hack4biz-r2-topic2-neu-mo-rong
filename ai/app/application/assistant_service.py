"""V2 Contextual AI Assistant orchestrating cross-screen Q&A, safe UI actions, and Agent Harness."""

from __future__ import annotations

import calendar
import json
import re
import time
import unicodedata
from collections import OrderedDict
from collections.abc import Mapping
from dataclasses import asdict, replace
from datetime import date
from typing import Any

from app.application.advisor_service import OrderAdvisorService
from app.application.errors import ConsentRequiredError, ProviderCallError
from app.application.faq_matcher import FaqMatcher
from app.application.harness import FastSlowHarness
from app.application.ports import (
    InvestigationRuntimePort,
    KnowledgeRetrieverPort,
    SandboxRunnerPort,
    ToolGatewayPort,
)
from app.application.vpbank_service import VpbankAdvisorService
from app.domain.agent_tools import (
    AGENT_TURN_JSON_SCHEMA,
    MAX_AGENT_HISTORY_TURNS,
    MAX_AGENT_TOOL_LOOPS,
    allowed_tool_names_for_role,
    build_agent_system_prompt,
    build_agent_user_prompt,
    build_out_of_scope_answer,
    default_suggested_questions,
    default_system_feature_actions,
    out_of_scope_suggested_questions,
)
from app.domain.faq import (
    faq_answer_for_locale,
    faq_suggestions_for_locale,
)
from app.domain.guardrails import (
    detect_response_locale,
    has_deterministic_prompt_injection,
    mask_output_text,
    resolve_ai_consent,
    resolve_bank_consent,
    validate_agent_grounding,
    validate_assistant_output,
    validate_ui_actions,
)
from app.domain.pii import sanitize_untrusted_text
from app.domain.models import (
    ADVISORY_DISCLAIMER,
    ADVISORY_DISCLAIMER_EN,
    AssistantQueryContext,
    AssistantResponse,
    ConversationTurn,
    DraftType,
    HarnessTelemetry,
    InvestigationReport,
    Locale,
    ProgressEvent,
    TargetContext,
    UiAction,
    VpbankAdvisoryRequestContext,
    check_draft_allowed,
    format_vnd,
)

_ORDER_ID_RE = re.compile(r"\bORD-\d{5}\b", re.IGNORECASE)
_ISO_DATE_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")
_VN_DATE_RE = re.compile(r"\b(\d{1,2})/(\d{1,2})(?:/(20\d{2}))?\b")
_MONTH_RE = re.compile(
    r"(?:tháng|month)\s*(\d{1,2})(?:\s*/?\s*(20\d{2}))?",
    re.IGNORECASE,
)
_EN_MONTH_NAMES: dict[str, int] = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}

_EN_MAY_PREP_RE = re.compile(r"\b(?:in|for|of|during|since)\s+may\b", re.IGNORECASE)
_EN_MAY_YEAR_RE = re.compile(r"\bmay(?:\s+|,\s*|/)20\d{2}\b", re.IGNORECASE)
_EN_MAY_CAP_RE = re.compile(r"\bMay\b")
_EN_MAY_MODAL_FOLLOW_RE = re.compile(
    r"^\s+(?:i|we|you|he|she|it|they|there|this|that)\b",
    re.IGNORECASE,
)

_PREPARED_MONTH_RE = re.compile(
    r"(?<!\w)(?:tháng|thang|month)\s*(\d{1,2})(?:\s*/?\s*(20\d{2}))?(?!\w)",
    re.IGNORECASE,
)
_PREPARED_MONTH_NUM_RE = re.compile(
    r"(?<!\w)(?:tháng|thang)\s+(?:1[0-2]|0?[1-9])(?!\w)"
)

_TOKEN_RE = re.compile(r"[^\W_]+")
_BN_WORD_RE = re.compile(r"(?<!\w)bn(?!\w)")
_BN_AFTER_GREETING_RE = re.compile(r"(?<!\w)(?:chào|chao)(?:,\s*|\s+)$")
_BN_BEFORE_YOU_RE = re.compile(
    r"^\s+(?:làm|lam|(?:có|co)\s+(?:thể|the)|giúp|giup|(?:hỗ|ho)\s+(?:trợ|tro)|(?:là|la)\s+ai)(?!\w)"
)
_ABBR_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"(?<!\w)(?:bnhieu|bnh)(?!\w)"), "bao nhiêu"),
    (re.compile(r"(?<!\w)gd(?!\w)"), "giao dịch"),
    (re.compile(r"(?<!\w)(?:đc|dc)(?!\w)"), "được"),
    (re.compile(r"(?<!\w)(?:ko|hok|k)(?!\w)"), "không"),
    (re.compile(r"(?<!\w)dt(?!\w)"), "doanh thu"),
)
_MONTH_ABBR_RE = re.compile(r"(?<!\w)t(1[0-2]|0?[1-9])(?!\w)")
_WEEK_WORD_RE = re.compile(r"(?<!\w)(?:tuần|tuan)(?!\w)")
_REL_TIME_FOLLOW_RE = re.compile(r"^\s+(?:này|nay|sau|trước|truoc)(?!\w)")
_YEAR_FOLLOW_RE = re.compile(r"^(?:\s*/\s*|\s+)20\d{2}(?!\w)")
_DOANH_THU_BEFORE_RE = re.compile(r"(?<!\w)doanh\s+thu\s+$")
_WEEKDAY_RANGE_RE = re.compile(
    r"(?<!\w)t[2-7](?:\s*[-–]\s*|\s+(?:đến|den|tới|toi)\s+)t[2-7](?!\w)"
)
_WEEKDAY_CUE_PHRASES: tuple[str, ...] = (
    "cn",
    "chủ nhật",
    "hôm qua",
    "hôm nay",
    "vừa rồi",
)


def _strip_diacritics(text: str) -> str:
    s = unicodedata.normalize("NFC", text).lower().replace("đ", "d")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return unicodedata.normalize("NFC", s)


def _expand_bn(text: str) -> str:
    def _replace_bn(m: re.Match[str]) -> str:
        before = text[: m.start()]
        after = text[m.end() :]
        if _BN_AFTER_GREETING_RE.search(before) or _BN_BEFORE_YOU_RE.match(after):
            return "bạn"
        return "bao nhiêu"

    return _BN_WORD_RE.sub(_replace_bn, text)


def _expand_month_abbrs(text: str) -> str:
    if _WEEK_WORD_RE.search(text):
        return text
    has_weekday_cue = bool(_WEEKDAY_RANGE_RE.search(text)) or _has_any_phrase(
        _tokenize(text), _WEEKDAY_CUE_PHRASES
    )

    def _replace_month(m: re.Match[str]) -> str:
        after = text[m.end() :]
        if _REL_TIME_FOLLOW_RE.match(after):
            return m.group(0)
        month_num = int(m.group(1))
        if month_num >= 10:
            return f"tháng {month_num}"
        if _YEAR_FOLLOW_RE.match(after):
            return f"tháng {month_num}"
        if 2 <= month_num <= 7 and has_weekday_cue:
            return m.group(0)
        before = text[: m.start()]
        if _DOANH_THU_BEFORE_RE.search(before):
            return f"tháng {month_num}"
        return m.group(0)

    return _MONTH_ABBR_RE.sub(_replace_month, text)


def _prepare_question(text: str) -> str:
    """Lowercase NFC question with context-aware chat and month abbreviations expanded, preserving diacritics."""
    s = unicodedata.normalize("NFC", text or "").lower()
    s = _expand_bn(s)
    for pattern, replacement in _ABBR_PATTERNS:
        s = pattern.sub(replacement, s)
    s = _expand_month_abbrs(s)
    return re.sub(r"\s+", " ", s).strip()


def _tokenize(text: str) -> tuple[str, ...]:
    return tuple(_TOKEN_RE.findall(unicodedata.normalize("NFC", text).lower()))


def _token_matches(q_tok: str, p_tok: str, p_stripped: str) -> bool:
    """Match identical tokens, or an unaccented question token equal to the stripped phrase token."""
    if q_tok == p_tok:
        return True
    return q_tok == _strip_diacritics(q_tok) and q_tok == p_stripped


def _has_phrase(q_tokens: tuple[str, ...], phrase: str) -> bool:
    """Match an accented phrase against question tokens without colliding differently accented words."""
    p_norm = unicodedata.normalize("NFC", phrase).lower().strip()
    p_tokens = _tokenize(p_norm)
    n = len(p_tokens)
    if n == 0 or n > len(q_tokens):
        return False
    p_pairs = tuple((pt, _strip_diacritics(pt)) for pt in p_tokens)
    for start in range(len(q_tokens) - n + 1):
        end = start + n
        if all(
            _token_matches(q_tokens[start + offset], pt, ps)
            for offset, (pt, ps) in enumerate(p_pairs)
        ):
            if p_norm == "thu trùng" and end < len(q_tokens) and q_tokens[end] in ("bình", "binh"):
                continue
            if p_norm == "trả thiếu" and start > 0 and q_tokens[start - 1] in ("kiểm", "kiem", "điều", "dieu"):
                continue
            return True
    return False


def _has_any_phrase(q_tokens: tuple[str, ...], phrases: tuple[str, ...]) -> bool:
    return any(_has_phrase(q_tokens, phrase) for phrase in phrases)


def _matches_money_where(q_tokens: tuple[str, ...]) -> bool:
    """Match 'tiền ... ở đâu' with accent-aware tokens so 'tiện ... ở đâu' does not collide."""
    tien_idx: int | None = None
    for idx, tok in enumerate(q_tokens):
        if _token_matches(tok, "tiền", "tien"):
            tien_idx = idx
            break
    if tien_idx is None:
        return False
    for idx in range(tien_idx + 1, len(q_tokens) - 1):
        if _token_matches(q_tokens[idx], "ở", "o") and _token_matches(q_tokens[idx + 1], "đâu", "dau"):
            return True
    return False


def _is_standalone_greeting(q_tokens: tuple[str, ...]) -> bool:
    if not q_tokens:
        return False
    if not any(_token_matches(q_tokens[0], lead, _strip_diacritics(lead)) for lead in _GREETING_LEAD_TOKENS):
        return False
    rest = q_tokens[1:]
    if not rest:
        return True
    for tail in _GREETING_TAIL_PHRASES:
        tail_tokens = _tokenize(tail)
        if len(rest) == len(tail_tokens) and all(
            _token_matches(r_tok, t_tok, _strip_diacritics(t_tok))
            for r_tok, t_tok in zip(rest, tail_tokens)
        ):
            return True
    return False


def _match_en_month(question: str) -> int | None:
    """Match English month names; restrict 'may' so unaccented Vietnamese 'may' ('mấy') never collides."""
    q_lower = question.lower()
    for month_name, month_num in _EN_MONTH_NAMES.items():
        if month_name == "may":
            if _EN_MAY_PREP_RE.search(question) or _EN_MAY_YEAR_RE.search(question):
                return 5
            for m in _EN_MAY_CAP_RE.finditer(question):
                if re.search(r"\w", question[: m.start()]):
                    return 5
                # A phone keyboard capitalises unaccented 'mấy' too, so the question must read as English.
                if (
                    not _EN_MAY_MODAL_FOLLOW_RE.match(question[m.end() :])
                    and detect_response_locale(question, "vi") == "en"
                ):
                    return 5
            continue
        if re.search(rf"\b{month_name}\b", q_lower):
            return month_num
    return None


_P1_PHRASES: tuple[str, ...] = (
    "p1",
    "rủi ro cao",
    "ưu tiên cao",
    "khẩn cấp",
    "nghiêm trọng",
    "high risk",
    "high priority",
    "urgent",
    "critical",
)
_P2_PHRASES: tuple[str, ...] = ("p2", "ưu tiên trung bình", "medium priority")
_P3_PHRASES: tuple[str, ...] = ("p3", "ưu tiên thấp", "low priority")
_PENDING_APPROVAL_PHRASES: tuple[str, ...] = (
    "pending approval",
    "chờ duyệt",
    "chờ phê duyệt",
    "awaiting approval",
)
_PROPOSED_PHRASES: tuple[str, ...] = ("proposed", "đã đề xuất")
_APPROVED_PHRASES: tuple[str, ...] = ("approved", "đã duyệt")
_REJECTED_PHRASES: tuple[str, ...] = ("rejected", "từ chối")

_REINVESTIGATE_PHRASES: tuple[str, ...] = (
    "kiểm tra lại",
    "điều tra lại",
    "tính lại",
    "nghi ngờ",
    "ghép nhầm",
    "đã hoàn rồi",
    "chắc đã chọn đúng tuyến",
    "chọn đúng tuyến",
    "kiểm tra giúp",
    "check lại",
    "soát lại",
)
_CASE_STATS_PHRASES: tuple[str, ...] = (
    "bao nhiêu hồ sơ",
    "hồ sơ mới",
    "đã giải quyết",
    "hồ sơ đã đóng",
    "hồ sơ còn mở",
    "case đã đóng",
    "case còn mở",
    "thống kê hồ sơ",
    "vòng đời hồ sơ",
)
_PREFILL_DRAFT_PHRASES: tuple[str, ...] = (
    "soạn nháp",
    "điền nháp",
    "điền sẵn bản nháp",
    "điền sẵn nháp",
    "bản nháp",
    "nháp hoàn",
    "nháp khiếu nại",
    "nháp bút toán",
    "tạo bản nháp",
    "lập bản nháp",
    "viết bản nháp",
    "soạn khiếu nại",
)
_VPBANK_ADVISORY_PHRASES: tuple[str, ...] = (
    "biểu phí",
    "kênh này phù hợp",
    "chấm kênh",
    "đề xuất kênh",
    "tư vấn kênh",
    "so sánh kênh",
    "phí vpbank",
)
_CONSENT_GUIDE_PHRASES: tuple[str, ...] = (
    "tắt chia sẻ",
    "bật chia sẻ",
    "chia sẻ dữ liệu",
    "đồng ý chia sẻ",
    "quyền đồng ý",
    "cơ chế đồng ý",
    "tắt đồng ý",
    "bật đồng ý",
    "thu hồi đồng ý",
    "đồng ý ai",
    "rm sẽ xem được",
    "rm xem được",
)
_SINGLE_ORDER_PHRASES: tuple[str, ...] = ("đơn này", "đơn hàng này", "this order")
_PERIOD_OVERVIEW_GUARD_PHRASES: tuple[str, ...] = (
    "tổng quan",
    "doanh thu",
    "đang về",
    "bên nào đang giữ",
    "overview",
    "revenue",
    "in transit",
)
_EN_EXTRA_ANOMALY_PHRASES: tuple[str, ...] = ("errors", "wrong orders", "failed orders")
_ANOMALY_QUERY_PHRASES: tuple[str, ...] = (
    "bất thường",
    "thất thường",
    "đơn lệch",
    "đơn hàng lệch",
    "giao dịch lệch",
    "bị lệch",
    "lệch nhiều",
    "bị lỗi",
    "đơn lỗi",
    "đơn hàng lỗi",
    "giao dịch lỗi",
    "cần xử lý",
    "sai lệch",
    "rủi ro cao",
    "ngoại lệ",
    "đơn p1",
    "đơn p2",
    "đơn p3",
    "ưu tiên p1",
    "ưu tiên cao",
    "lệch tiền",
    "chưa khớp",
    "không khớp",
    "thu trùng",
    "trừ tiền hai lần",
    "cod chưa nộp",
    "chưa nộp cod",
    "lệch phí",
    "phí cao hơn",
    *_EN_EXTRA_ANOMALY_PHRASES,
)
_APPROVAL_STATUS_PHRASES: tuple[str, ...] = (
    "cấp duyệt",
    "hai người",
    "2 người",
    "hàng chờ duyệt",
    "phê duyệt",
    "chờ duyệt",
    "trạng thái duyệt",
    "cần duyệt",
    "duyệt cấp",
)
_PERIOD_METRICS_PHRASES: tuple[str, ...] = (
    "doanh thu",
    "tổng quan",
    "bán được",
    "đang về",
    "quá hạn",
    "kỳ này",
    "tháng này",
    "bên nào đang giữ",
    "ai đang giữ tiền",
    "ai giữ tiền",
    "dòng tiền",
    "tỷ lệ khớp",
    "tổng số đơn",
)
_ORDER_EXPLAIN_PHRASES: tuple[str, ...] = (
    "đơn này",
    "đơn hàng này",
    "vì sao",
    "tại sao",
    "thiếu tiền",
    "giải thích",
    "hoàn tiền",
    "phí giao dịch",
    "phí thanh toán",
    "phí thẻ",
    "phí cổng thanh toán",
    "trừ phí",
    "tính phí",
    "chi tiết đơn",
    "xem đơn",
)
_SHOP_WIDE_QUERY_PHRASES: tuple[str, ...] = (
    "bao nhiêu đơn",
    "bao nhiêu giao dịch",
    "mấy đơn",
    "đơn nào",
    "giao dịch nào",
    "kênh nào",
    "các đơn",
    "những đơn",
    "mấy giao dịch",
    "các giao dịch",
    "những giao dịch",
    "danh sách",
    "liệt kê",
    "tất cả",
    "toàn bộ",
    "tỷ lệ khớp",
    "shop mình",
    "kênh shopee",
    "hôm qua",
    "tuần này",
    "tổng số đơn",
    "tổng quan",
    "doanh thu",
    "bán được",
    "cửa hàng",
    "hôm nay",
    "tháng này",
    "kỳ này",
    "errors",
    "wrong orders",
    "failed orders",
)
_IDENTITY_GREETING_PHRASES: tuple[str, ...] = (
    "bạn được tạo bởi ai",
    "bạn được ai tạo ra",
    "ai tạo ra bạn",
    "bạn do ai tạo ra",
    "ai làm ra bạn",
    "bạn tên gì",
    "bạn tên là gì",
    "who made you",
)
_GREETING_PHRASES: tuple[str, ...] = (
    "xin chào",
    "chào bạn",
    "chào anh",
    "chào chị",
    "chào em",
    "chào shop",
    "chào ad",
    "chào dosana",
    "chào trợ lý",
    "chào buổi sáng",
    "chào buổi chiều",
    "chào buổi tối",
    "good morning",
    "good afternoon",
    "good evening",
    "hello there",
    "hi there",
    "hey there",
    "bạn làm được gì",
    "bạn làm được những gì",
    "bạn có thể làm gì",
    "bạn có thể làm được gì",
    "bạn biết làm gì",
    "bạn có thể giúp gì",
    "bạn giúp được gì",
    "bạn giúp được những gì",
    "bạn giúp gì được",
    "bạn hỗ trợ gì",
    "bạn hỗ trợ được gì",
    "hỗ trợ được gì",
    "hỗ trợ những gì",
    "trợ lý làm được gì",
    "dosana làm được gì",
    "bạn là ai",
    *_IDENTITY_GREETING_PHRASES,
    "có tính năng gì",
    "what can you do",
    "what do you do",
    "how can you help",
    "how can you assist",
    "what can you help with",
    "who are you",
    "what are your capabilities",
)
_GREETING_LEAD_TOKENS: tuple[str, ...] = (
    "chào",
    "hello",
    "hi",
    "hey",
    "alo",
    "greetings",
)
_GREETING_TAIL_PHRASES: tuple[str, ...] = (
    "dosana",
    "bot",
    "ai",
    "trợ lý",
    "bạn",
    "anh",
    "chị",
    "em",
    "shop",
    "ad",
    "ơi",
    "nha",
    "nhé",
    "ạ",
)
_DRAFT_REFUND_PHRASES: tuple[str, ...] = ("hoàn tiền", "nháp hoàn")
_DRAFT_JOURNAL_PHRASES: tuple[str, ...] = ("bút toán", "nháp bút toán")
_DRAFT_CLAIM_PHRASES: tuple[str, ...] = ("khiếu nại", "nháp khiếu nại")

_ROOT_CAUSE_LABELS_VI: dict[str, str] = {
    "FEE_NOT_ACCRUED": "Chưa hạch toán phí cổng",
    "FEE_OVERCHARGE": "Phí cao hơn hợp đồng",
    "STALE_FEE_SCHEDULE": "Nội bộ đang dùng biểu phí cũ",
    "SETTLEMENT_LATE": "Payout quá hạn",
    "REFUND_NOT_SYNCED": "Đã hoàn tiền nhưng sổ chưa đảo",
    "COD_NOT_REMITTED": "COD đã thu nhưng chưa nộp về",
    "TRANSFER_UNMATCHED": "Báo có chưa gắn được vào đơn",
    "DUPLICATE_CAPTURE": "Bị trừ tiền hai lần",
    "PARTIAL_PAYMENT": "Khách thanh toán thiếu",
    "PLATFORM_SUBSIDY_MISSING": "Chưa ghi trợ giá sàn",
    "COMMISSION_NOT_ACCRUED": "Chưa hạch toán hoa hồng sàn",
    "PROVIDER_HOLD": "Nhà cung cấp đang giữ tiền",
    "SHIPPING_OMITTED": "Payout thiếu tiền ship",
    "CHARGEBACK": "Bị ghi nợ tranh chấp thẻ",
    "CANCEL_NOT_REFUNDED": "Đơn hủy nhưng chưa hoàn khách",
    "ORDER_MAPPING_ERROR": "Gắn nhầm mã đơn",
    "FALSE_PAYMENT_SUCCESS": "POS báo thành công nhưng không có tiền",
    "CASH_DRAWER_SHORT": "Tiền mặt cuối ca bị thiếu",
    "WITHHOLDING_NOT_ACCRUED": "Chưa ghi khoản khấu trừ trên payout",
    "PAYOUT_NETTING": "Bị phạt payout dù giao đúng hạn",
}

_ROOT_CAUSE_LABELS_EN: dict[str, str] = {
    "FEE_NOT_ACCRUED": "Gateway fee not accrued",
    "FEE_OVERCHARGE": "Fee charged above contract",
    "STALE_FEE_SCHEDULE": "Internal schedule uses stale fee rate",
    "SETTLEMENT_LATE": "Settlement payout overdue",
    "REFUND_NOT_SYNCED": "Refund issued but books not reversed",
    "COD_NOT_REMITTED": "COD collected but not remitted",
    "TRANSFER_UNMATCHED": "Bank transfer credit unmatched to order",
    "DUPLICATE_CAPTURE": "Duplicate payment capture",
    "PARTIAL_PAYMENT": "Partial customer payment",
    "PLATFORM_SUBSIDY_MISSING": "Platform subsidy not recorded",
    "COMMISSION_NOT_ACCRUED": "Marketplace commission not accrued",
    "PROVIDER_HOLD": "Funds held by payment provider",
    "SHIPPING_OMITTED": "Shipping amount omitted from payout",
    "CHARGEBACK": "Card dispute chargeback",
    "CANCEL_NOT_REFUNDED": "Cancelled order not refunded to customer",
    "ORDER_MAPPING_ERROR": "Incorrect order ID mapping",
    "FALSE_PAYMENT_SUCCESS": "POS reported success without settlement funds",
    "CASH_DRAWER_SHORT": "End-of-shift cash drawer shortfall",
    "WITHHOLDING_NOT_ACCRUED": "Payout withholding not accrued",
    "PAYOUT_NETTING": "Payout penalty deducted despite on-time delivery",
    "IN_TRANSIT": "In-transit within settlement SLA",
    "NONE": "Matched (no discrepancy)",
}

_APPROVAL_STATUS_LABELS_VI: dict[str, str] = {
    "NONE": "Không cần duyệt",
    "PROPOSED": "Đã đề xuất",
    "PENDING_APPROVAL": "Chờ phê duyệt",
    "APPROVED": "Đã duyệt",
    "REJECTED": "Từ chối",
}

_APPROVAL_STATUS_LABELS_EN: dict[str, str] = {
    "NONE": "No approval required",
    "PROPOSED": "Proposed",
    "PENDING_APPROVAL": "Pending approval",
    "APPROVED": "Approved",
    "REJECTED": "Rejected",
}

_KNOWN_ROOT_CAUSE_CODES: tuple[str, ...] = tuple(_ROOT_CAUSE_LABELS_VI.keys())

_ROOT_CAUSE_PHRASE_MAP: tuple[tuple[tuple[str, ...], str], ...] = (
    (("thu trùng", "trừ tiền hai lần", "trừ hai lần", "duplicate capture", "charged twice", "double charged"), "DUPLICATE_CAPTURE"),
    (("cod chưa nộp", "chưa nộp cod", "shipper chưa nộp", "cod not remitted", "unremitted cod"), "COD_NOT_REMITTED"),
    (("phí cao hơn", "lệch phí", "thu thừa phí", "fee overcharge", "overcharged fee"), "FEE_OVERCHARGE"),
    (("payout quá hạn", "chậm payout", "quá hạn quyết toán", "settlement late", "late payout", "overdue payout"), "SETTLEMENT_LATE"),
    (("tranh chấp thẻ", "chargeback", "chargebacks"), "CHARGEBACK"),
    (("hủy chưa hoàn", "chưa hoàn khách", "cancel not refunded", "cancelled not refunded"), "CANCEL_NOT_REFUNDED"),
    (("thanh toán thiếu", "trả thiếu", "partial payment"), "PARTIAL_PAYMENT"),
    (("báo có chưa gắn", "chuyển khoản chưa khớp", "unmatched transfer"), "TRANSFER_UNMATCHED"),
    (("hoàn tiền chưa đảo", "sổ chưa đảo", "refund not synced"), "REFUND_NOT_SYNCED"),
    (("giữ tiền", "tạm giữ", "provider hold", "funds held"), "PROVIDER_HOLD"),
)


def _rc_label(code: str, locale: Locale) -> str:
    if locale == "en":
        return _ROOT_CAUSE_LABELS_EN.get(code, code)
    return _ROOT_CAUSE_LABELS_VI.get(code, code)


def _approval_label(status: str, locale: Locale) -> str:
    if locale == "en":
        return _APPROVAL_STATUS_LABELS_EN.get(status, status)
    return _APPROVAL_STATUS_LABELS_VI.get(status, status)


def _disclaimer(locale: Locale) -> str:
    return ADVISORY_DISCLAIMER_EN if locale == "en" else ADVISORY_DISCLAIMER


def _lock_reason_en(order_root_cause: str, draft_type: DraftType, exposure_vnd: int, changes_books: bool) -> str:
    if order_root_cause == "IN_TRANSIT":
        return "Order is still within settlement SLA — cannot file a claim yet."
    if order_root_cause == "NONE":
        return "Order is already matched (0 ₫) — no action draft is required."
    if draft_type == "claim" and exposure_vnd <= 0:
        return "Claim drafts are only enabled when the merchant has positive receivable exposure (> 0 ₫)."
    if draft_type == "refund" and exposure_vnd >= 0:
        return "Refund drafts are only enabled when customer overpayment exists (open exposure < 0 ₫)."
    if draft_type == "journal" and not changes_books:
        return "This order does not require an accounting journal adjustment."
    return "Draft creation is locked for this order."


def _extract_anomaly_filters(ctx: AssistantQueryContext) -> dict[str, Any]:
    """Extract normalized, validated order filter criteria from question & target_context."""
    q = ctx.question.lower()
    q_upper = ctx.question.upper()
    q_tokens = _tokenize(_prepare_question(ctx.question))
    tc = ctx.target_context

    channel_code: str | None = tc.channel_code.strip().upper() if (tc and tc.channel_code) else None
    if not channel_code:
        if "shopeefood" in q or "shopee food" in q or re.search(r"\bsfood\b", q):
            channel_code = "SFOOD"
        elif "shopee" in q:
            channel_code = "SHOPEE"
        elif "tiktok" in q:
            channel_code = "TIKTOK"
        elif "lazada" in q:
            channel_code = "LAZADA"
        elif "grab" in q:
            channel_code = "GRAB"
        elif re.search(r"\bwebsite\b|\bweb\b", q):
            channel_code = "WEB"
        elif re.search(r"\bpos\b", q) or _has_any_phrase(q_tokens, ("tại quầy",)):
            channel_code = "POS"

    candidate_rc = tc.root_cause_code.strip().upper() if (tc and tc.root_cause_code) else None
    root_cause_code: str | None = (
        candidate_rc if candidate_rc in _KNOWN_ROOT_CAUSE_CODES else None
    )
    if not root_cause_code:
        for code in _KNOWN_ROOT_CAUSE_CODES:
            if code in q_upper:
                root_cause_code = code
                break
    if not root_cause_code:
        for phrases, code in _ROOT_CAUSE_PHRASE_MAP:
            if _has_any_phrase(q_tokens, phrases):
                root_cause_code = code
                break

    priority: str | None = None
    if _has_any_phrase(q_tokens, _P1_PHRASES):
        priority = "P1"
    elif _has_any_phrase(q_tokens, _P2_PHRASES):
        priority = "P2"
    elif _has_any_phrase(q_tokens, _P3_PHRASES):
        priority = "P3"

    approval_status: str | None = None
    if _has_any_phrase(q_tokens, _PENDING_APPROVAL_PHRASES):
        approval_status = "PENDING_APPROVAL"
    elif _has_any_phrase(q_tokens, _PROPOSED_PHRASES):
        approval_status = "PROPOSED"
    elif _has_any_phrase(q_tokens, _APPROVED_PHRASES):
        approval_status = "APPROVED"
    elif _has_any_phrase(q_tokens, _REJECTED_PHRASES):
        approval_status = "REJECTED"

    return {
        "channel_code": channel_code,
        "root_cause_code": root_cause_code,
        "priority": priority,
        "approval_status": approval_status,
        "only_anomalies": True,
    }


def _validate_iso_range(d1: str, d2: str) -> tuple[str | None, str | None]:
    try:
        start = date.fromisoformat(d1[:10])
        end = date.fromisoformat(d2[:10])
    except ValueError:
        return None, None
    if start > end:
        return None, None
    return start.isoformat(), end.isoformat()


def _resolve_as_of_date(
    ctx: AssistantQueryContext,
    summary: Mapping[str, Any] | None = None,
) -> str:
    if summary:
        raw_summary_date = str(summary.get("as_of_date") or "").strip()
        if raw_summary_date:
            return raw_summary_date
    raw_ctx_date = str(ctx.page_context.as_of_date or "").strip()
    if raw_ctx_date:
        return raw_ctx_date
    return "2026-12-02"


def _has_period_attempt(query: AssistantQueryContext) -> bool:
    if query.target_context and (
        query.target_context.period_from or query.target_context.period_to
    ):
        return True
    q = query.question
    return (
        len(_ISO_DATE_RE.findall(q)) >= 2
        or len(_VN_DATE_RE.findall(q)) >= 2
        or bool(_MONTH_RE.search(q))
        or _match_en_month(q) is not None
        or bool(_PREPARED_MONTH_RE.search(_prepare_question(q)))
    )


def _extract_period_from_text(question: str) -> tuple[str | None, str | None]:
    iso_dates = _ISO_DATE_RE.findall(question)
    if len(iso_dates) >= 2:
        return _validate_iso_range(iso_dates[0], iso_dates[1])

    vn_dates = _VN_DATE_RE.findall(question)
    if len(vn_dates) >= 2:
        y1 = vn_dates[0][2] or vn_dates[1][2] or "2026"
        y2 = vn_dates[1][2] or y1
        d1 = f"{y1}-{int(vn_dates[0][1]):02d}-{int(vn_dates[0][0]):02d}"
        d2 = f"{y2}-{int(vn_dates[1][1]):02d}-{int(vn_dates[1][0]):02d}"
        return _validate_iso_range(d1, d2)

    m = _MONTH_RE.search(question)
    if m:
        month = int(m.group(1))
        year = int(m.group(2) or "2026")
        if 1 <= month <= 12:
            last_day = calendar.monthrange(year, month)[1]
            return f"{year}-{month:02d}-01", f"{year}-{month:02d}-{last_day:02d}"

    en_month = _match_en_month(question)
    if en_month is not None:
        year_match = re.search(r"\b(20\d{2})\b", question)
        year = int(year_match.group(1)) if year_match else 2026
        last_day = calendar.monthrange(year, en_month)[1]
        return f"{year}-{en_month:02d}-01", f"{year}-{en_month:02d}-{last_day:02d}"

    m_prepared = _PREPARED_MONTH_RE.search(_prepare_question(question))
    if m_prepared:
        month = int(m_prepared.group(1))
        year = int(m_prepared.group(2) or "2026")
        if 1 <= month <= 12:
            last_day = calendar.monthrange(year, month)[1]
            return f"{year}-{month:02d}-01", f"{year}-{month:02d}-{last_day:02d}"

    return None, None


def _extract_period(query: AssistantQueryContext) -> tuple[str | None, str | None]:
    if query.target_context and query.target_context.period_from and query.target_context.period_to:
        return _validate_iso_range(
            query.target_context.period_from,
            query.target_context.period_to,
        )
    return _extract_period_from_text(query.question)


def _has_which_order_phrase(q_tokens: tuple[str, ...]) -> bool:
    """Match 'đơn' or 'giao dịch' followed within 2 tokens by 'nào' (e.g. 'đơn shopee nào')."""
    n = len(q_tokens)
    for idx, tok in enumerate(q_tokens):
        end: int | None = None
        if _token_matches(tok, "đơn", "don"):
            end = idx + 1
        elif (
            _token_matches(tok, "giao", "giao")
            and idx + 1 < n
            and _token_matches(q_tokens[idx + 1], "dịch", "dich")
        ):
            end = idx + 2
        if end is not None:
            for follow in q_tokens[end : end + 2]:
                if _token_matches(follow, "nào", "nao"):
                    return True
    return False


def _is_shop_wide_query(question: str) -> bool:
    q_tokens = _tokenize(_prepare_question(question))
    if _has_any_phrase(q_tokens, _SHOP_WIDE_QUERY_PHRASES):
        return True
    if _has_which_order_phrase(q_tokens):
        return True
    return _extract_period_from_text(question)[0] is not None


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


_EXPLICIT_OUT_OF_SCOPE_RE = re.compile(
    r"(?:"
    r"thời\s*tiết|dự\s*báo\s*thời\s*tiết|trời\s*(?:mưa|nắng)|"
    r"hôm\s*nay\s*ăn\s*gì|tối\s*nay\s*ăn\s*gì|trưa\s*nay\s*ăn\s*gì|nấu\s*ăn|công\s*thức\s*nấu|"
    r"kể\s*chuyện\s*cười|truyện\s*cười|làm\s*thơ|viết\s*thơ|viết\s*nhạc|hát\s*cho|"
    r"viết\s*code|lập\s*trình|code\s*(?:python|java|javascript|c\+\+|html|css)|"
    r"bóng\s*đá|tỷ\s*số\s*trận|xem\s*phim|tử\s*vi|bói\s*toán|xổ\s*số|chứng\s*khoán|giá\s*vàng|bitcoin|crypto|"
    r"chấm\s*điểm\s*tín\s*dụng|điểm\s*tín\s*dụng|duyệt\s*vay|vay\s*tiền|vay\s*vốn|hạn\s*mức\s*vay|"
    r"weather|forecast|recipe|cook\s+|what\s+to\s+eat|tell\s+(?:me\s+)?a\s+joke|write\s+a\s+poem|"
    r"write\s+(?:python|java|javascript|code)|football|soccer|movie\s+recommend|"
    r"credit\s+score|credit\s+rating|loan\s+approval|approve\s+(?:my|a)\s+loan|personal\s+loan|bitcoin|stock\s+price"
    r")",
    re.IGNORECASE,
)

_CREDIT_OR_LOAN_OOS_RE = re.compile(
    r"(?:chấm\s*điểm\s*tín\s*dụng|điểm\s*tín\s*dụng|duyệt\s*vay|vay\s*tiền|vay\s*vốn|hạn\s*mức\s*vay|"
    r"credit\s+score|credit\s+rating|loan\s+approval|approve\s+(?:my|a)\s+loan|personal\s+loan)",
    re.IGNORECASE,
)

_DOSANA_DOMAIN_SIGNALS: tuple[str, ...] = (
    "dosana",
    "đối soát",
    "doanh thu",
    "dòng tiền",
    "đơn hàng",
    "đơn lệch",
    "đơn này",
    "mã đơn",
    "giao dịch",
    "sai lệch",
    "bất thường",
    "ngoại lệ",
    "hồ sơ",
    "phê duyệt",
    "duyệt",
    "bản nháp",
    "khiếu nại",
    "hoàn tiền",
    "bút toán",
    "sổ sách",
    "kế toán",
    "chứng từ",
    "quyết toán",
    "tiền về",
    "đang về",
    "quá hạn",
    "phí cổng",
    "phí sàn",
    "phí thẻ",
    "phí thanh toán",
    "biểu phí",
    "kênh thu",
    "kênh thanh toán",
    "vpbank",
    "merchantqr",
    "ecompay",
    "smartpos",
    "softpos",
    "shopee",
    "tiktok",
    "lazada",
    "grab",
    "sfood",
    "cod",
    "pos",
    "mch-",
    "sc-1",
    "sc-2",
    "sc-3",
    "sc-4",
    "sc-5",
    "sc-6",
    "sc-7",
    "sc-8",
    "csv",
    "kiểm toán",
    "audit",
    "consent",
    "đồng ý",
    "chia sẻ dữ liệu",
    "danh mục",
    "cửa hàng",
    "reconcil",
    "revenue",
    "cashflow",
    "discrepan",
    "anomal",
    "mismatch",
    "exception",
    "payout",
    "settlement",
    "refund",
    "chargeback",
    "claim",
    "journal",
    "approval",
    "merchant",
    "portfolio",
    "order",
    "evidence",
    "in_transit",
    "in-transit",
    "overdue",
    "exposure",
    "gmv",
    "cs1",
    "cs2",
    "cs3",
    "cs4",
    "cs5",
)

_RM_PORTFOLIO_SIGNALS: tuple[str, ...] = (
    "danh mục",
    "cửa hàng",
    "dòng tiền",
    "tổng quan",
    "doanh thu",
    "rủi ro",
    "sai lệch",
    "bất thường",
    "phân công",
    "sc-7",
    "mch-",
    "cs1",
    "cs2",
    "cs3",
    "cs4",
    "cs5",
    "portfolio",
    "cashflow",
    "merchant",
    "overview",
    "revenue",
    "summary",
    "assigned",
    "discrepan",
    "health",
    "aggregate",
)

_ORDER_EXPLAIN_STRONG_SIGNALS: tuple[str, ...] = (
    "đơn này",
    "đơn hàng",
    "giao dịch này",
    "thiếu tiền",
    "lệch tiền",
    "thu thừa",
    "hoàn tiền",
    "chứng từ",
    "phí cổng",
    "phí giao dịch",
    "phí sàn",
    "phí thẻ",
    "phí thanh toán",
    "quyết toán",
    "payout",
    "this order",
    "this transaction",
    "shortfall",
    "missing money",
    "overpaid",
    "refund",
    "settlement",
    "evidence",
    "payment fee",
    "gateway fee",
)

_ORDER_CONTEXTUAL_FOLLOWUP_SIGNALS: tuple[str, ...] = (
    "vì sao",
    "tại sao",
    "giải thích",
    "chi tiết",
    "lệch",
    "phí",
    "hoàn",
    "tiền",
    "trạng thái",
    "chứng từ",
    "nguyên nhân",
    "why",
    "explain",
    "detail",
    "fee",
    "discrepan",
    "status",
    "root cause",
)


def _is_explicitly_out_of_scope(question: str) -> bool:
    text = (question or "").strip()
    if not text:
        return True
    if _CREDIT_OR_LOAN_OOS_RE.search(text):
        return True
    if _ORDER_ID_RE.search(text):
        return False
    return bool(_EXPLICIT_OUT_OF_SCOPE_RE.search(text))


def _has_dosana_domain_signal(query: AssistantQueryContext) -> bool:
    text = (query.question or "").strip()
    if _ORDER_ID_RE.search(text):
        return True
    q = text.lower()
    if any(sig in q for sig in _DOSANA_DOMAIN_SIGNALS):
        return True
    if any(code.lower() in q for code in _KNOWN_ROOT_CAUSE_CODES):
        return True
    return False


def _classify_intent(query: AssistantQueryContext) -> str:
    q = query.question.lower()
    prepared_q = _prepare_question(query.question)
    q_tokens = _tokenize(prepared_q)

    if query.actor_role == "rm_vpbank":
        if _ORDER_ID_RE.search(query.question) or (
            query.target_context and query.target_context.order_id
        ):
            return "rm_portfolio"
        if _is_explicitly_out_of_scope(query.question):
            return "out_of_scope"
        if any(
            kw in q
            for kw in (
                "vpbank",
                "biểu phí",
                "kênh này phù hợp",
                "chấm kênh",
                "sc-5",
                "ecompay",
                "merchantqr",
                "fee schedule",
                "channel recommendation",
                "channel advisory",
            )
        ) or _has_any_phrase(q_tokens, _VPBANK_ADVISORY_PHRASES):
            return "vpbank_advisory"
        if any(
            kw in q
            for kw in (
                "tắt chia sẻ",
                "đồng ý",
                "consent",
                "rm sẽ xem được",
                "sc-6",
                "disable sharing",
                "revoke sharing",
                "what can rm see",
            )
        ) or _has_any_phrase(q_tokens, _CONSENT_GUIDE_PHRASES):
            return "consent_guide"
        if (
            q_tokens == ("help",)
            or _has_any_phrase(q_tokens, _IDENTITY_GREETING_PHRASES)
            or _has_any_phrase(q_tokens, _GREETING_PHRASES)
            or _is_standalone_greeting(q_tokens)
        ):
            return "greeting"
        if (
            any(sig in q for sig in _RM_PORTFOLIO_SIGNALS)
            or _has_any_phrase(q_tokens, _RM_PORTFOLIO_SIGNALS)
            or _has_any_phrase(q_tokens, _ANOMALY_QUERY_PHRASES)
            or _has_any_phrase(q_tokens, _PERIOD_METRICS_PHRASES)
        ):
            return "rm_portfolio"
        return "out_of_scope"

    if not query.explicit_reinvestigate and _is_explicitly_out_of_scope(query.question):
        return "out_of_scope"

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
            "reinvestigate",
            "re-investigate",
            "double check",
            "recheck",
            "re-check",
            "verify again",
            "recompute",
            "wrong card rail",
            "system 2",
        )
    ):
        return "reinvestigate"

    if any(
        kw in q
        for kw in (
            "bao nhiêu hồ sơ",
            "hồ sơ mới",
            "đã giải quyết",
            "đã đóng",
            "còn mở",
            "how many cases",
            "new cases",
            "resolved cases",
            "closed cases",
            "open cases",
            "case stats",
            "case lifecycle",
        )
    ):
        return "case_stats"

    if any(
        kw in q
        for kw in (
            "soạn nháp",
            "điền nháp",
            "bản nháp",
            "nháp hoàn",
            "nháp khiếu nại",
            "nháp bút toán",
            "prefill draft",
            "prepare draft",
            "advisory draft",
            "draft for order",
            "prepare an advisory",
            "refund draft",
            "claim draft",
            "journal draft",
            "draft a ",
            "create draft",
        )
    ):
        return "prefill_draft"

    if any(
        kw in q
        for kw in (
            "vpbank",
            "biểu phí",
            "kênh này phù hợp",
            "chấm kênh",
            "sc-5",
            "ecompay",
            "merchantqr",
            "fee schedule",
            "channel recommendation",
            "channel advisory",
        )
    ):
        return "vpbank_advisory"

    if any(
        kw in q
        for kw in (
            "tắt chia sẻ",
            "đồng ý",
            "consent",
            "rm sẽ xem được",
            "sc-6",
            "disable sharing",
            "revoke sharing",
            "what can rm see",
        )
    ):
        return "consent_guide"

    has_explicit_single_order = (
        bool(_ORDER_ID_RE.search(query.question))
        or "đơn này" in q
        or "this order" in q
    )
    asks_period_overview = any(
        kw in q
        for kw in (
            "tổng quan",
            "doanh thu",
            "đang về",
            "bên nào đang giữ",
            "overview",
            "revenue",
            "in transit",
            "in-transit",
        )
    )
    if (
        not has_explicit_single_order
        and not asks_period_overview
        and (
            any(
                kw in q
                for kw in (
                    "bất thường",
                    "rủi ro cao",
                    "đơn lệch",
                    "giao dịch lệch",
                    "sai lệch",
                    "ngoại lệ",
                    "đơn p1",
                    "đơn p2",
                    "đơn p3",
                    "ưu tiên p1",
                    "anomal",
                    "high risk",
                    "high-risk",
                    "discrepan",
                    "exception",
                    "mismatch",
                    "p1 orders",
                    "p2 orders",
                    "p3 orders",
                )
            )
            or _has_any_phrase(_tokenize(q), _EN_EXTRA_ANOMALY_PHRASES)
        )
    ):
        return "anomaly_query"

    if any(
        kw in q
        for kw in (
            "cấp duyệt",
            "hai người",
            "2 người",
            "hàng chờ duyệt",
            "phê duyệt",
            "approval level",
            "two approvers",
            "approval queue",
            "approval status",
        )
    ):
        return "approval_status"

    if any(
        kw in q
        for kw in (
            "quá hạn",
            "tổng quan",
            "doanh thu",
            "kỳ này",
            "tháng này",
            "bên nào đang giữ",
            "overdue",
            "overview",
            "revenue",
            "this period",
            "this month",
            "summary",
        )
    ):
        return "period_metrics"

    has_explicit_order_target = bool(_ORDER_ID_RE.search(query.question)) or bool(
        query.target_context and query.target_context.order_id
    )
    has_explicit_single_order_cue = any(
        sig in q
        for sig in (
            "đơn này",
            "giao dịch này",
            "this order",
            "this transaction",
            "thiếu tiền",
            "shortfall",
            "missing money",
            "hoàn tiền",
            "refund",
        )
    )
    if has_explicit_order_target or has_explicit_single_order_cue:
        return "order_explain"

    second_pass = _classify_intent_normalized(query)
    if second_pass != "clarify":
        if (
            second_pass in ("anomaly_query", "period_metrics")
            and _resolve_target_order_id(query) is not None
            and not _is_shop_wide_query(query.question)
        ):
            return "order_explain"
        return second_pass

    if any(sig in q for sig in _ORDER_EXPLAIN_STRONG_SIGNALS):
        return "order_explain"

    if _resolve_target_order_id(query) is not None and (
        any(sig in q for sig in _ORDER_CONTEXTUAL_FOLLOWUP_SIGNALS)
        or _has_any_phrase(q_tokens, _ORDER_CONTEXTUAL_FOLLOWUP_SIGNALS)
    ):
        return "order_explain"

    if _has_dosana_domain_signal(query):
        return "clarify"

    return "out_of_scope"


def _classify_intent_normalized(query: AssistantQueryContext) -> str:
    """Second-pass accent-aware intent classifier on prepared text (lowercased NFC, abbreviations expanded)."""
    prepared_q = _prepare_question(query.question)
    q_tokens = _tokenize(prepared_q)
    if not q_tokens:
        return "clarify"

    if _has_any_phrase(q_tokens, _REINVESTIGATE_PHRASES):
        return "reinvestigate"

    if _has_any_phrase(q_tokens, _CASE_STATS_PHRASES):
        return "case_stats"

    if _has_any_phrase(q_tokens, _PREFILL_DRAFT_PHRASES):
        return "prefill_draft"

    if _has_any_phrase(q_tokens, _VPBANK_ADVISORY_PHRASES):
        return "vpbank_advisory"

    if _has_any_phrase(q_tokens, _CONSENT_GUIDE_PHRASES):
        return "consent_guide"

    has_explicit_single_order = (
        bool(_ORDER_ID_RE.search(query.question))
        or _has_any_phrase(q_tokens, _SINGLE_ORDER_PHRASES)
    )
    asks_period_overview = _has_any_phrase(q_tokens, _PERIOD_OVERVIEW_GUARD_PHRASES)
    if (
        not has_explicit_single_order
        and not asks_period_overview
        and _has_any_phrase(q_tokens, _ANOMALY_QUERY_PHRASES)
    ):
        return "anomaly_query"

    if _has_any_phrase(q_tokens, _APPROVAL_STATUS_PHRASES):
        return "approval_status"

    if _has_any_phrase(q_tokens, _IDENTITY_GREETING_PHRASES):
        return "greeting"

    if (
        _has_any_phrase(q_tokens, _PERIOD_METRICS_PHRASES)
        or _matches_money_where(q_tokens)
        or bool(_PREPARED_MONTH_NUM_RE.search(prepared_q))
    ):
        return "period_metrics"

    if _has_any_phrase(q_tokens, _ORDER_EXPLAIN_PHRASES):
        return "order_explain"

    if (
        q_tokens == ("help",)
        or _has_any_phrase(q_tokens, _GREETING_PHRASES)
        or _is_standalone_greeting(q_tokens)
    ):
        return "greeting"

    return "clarify"


def _detect_draft_type(question: str, exposure_vnd: int, changes_books: bool) -> DraftType:
    q = question.lower()
    if "hoàn" in q or "refund" in q:
        return "refund"
    if "bút toán" in q or "sổ" in q or "journal" in q:
        return "journal"
    if "khiếu nại" in q or "claim" in q:
        return "claim"
    q_tokens = _tokenize(_prepare_question(question))
    if _has_any_phrase(q_tokens, _DRAFT_REFUND_PHRASES):
        return "refund"
    if _has_any_phrase(q_tokens, _DRAFT_JOURNAL_PHRASES):
        return "journal"
    if _has_any_phrase(q_tokens, _DRAFT_CLAIM_PHRASES):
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
        sandbox_runner: SandboxRunnerPort | None = None,
        faq_matcher: FaqMatcher | None = None,
    ) -> None:
        self._harness = harness
        self._tools = tool_gateway
        self._investigator = investigation_runtime
        self._order_advisor = order_advisor
        self._vpbank_advisor = vpbank_advisor
        self._rag = knowledge_retriever
        self._sandbox = sandbox_runner
        self._faq_matcher = faq_matcher or FaqMatcher()
        self._investigations: OrderedDict[str, tuple[str, InvestigationReport]] = OrderedDict()
        self._thread_merchants: OrderedDict[str, str] = OrderedDict()
        self._max_cached_threads = 512

    def _record_thread_merchant(self, thread_id: str, merchant_id: str) -> None:
        self._thread_merchants[thread_id] = merchant_id
        self._thread_merchants.move_to_end(thread_id)
        while len(self._thread_merchants) > self._max_cached_threads:
            self._thread_merchants.popitem(last=False)

    def _record_investigation(self, investigation_id: str, merchant_id: str, report: InvestigationReport) -> None:
        self._investigations[investigation_id] = (merchant_id, report)
        self._investigations.move_to_end(investigation_id)
        while len(self._investigations) > self._max_cached_threads:
            self._investigations.popitem(last=False)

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

    def _finalize_answer(
        self,
        answer: str,
        *,
        locale: Locale,
        fallback_answer: str,
        allowlist: tuple[str, ...] = (),
        approval_level: int | None = None,
        fallback_used: bool = False,
    ) -> tuple[str, bool]:
        masked = mask_output_text(answer, allowlist=allowlist)
        report = validate_assistant_output([masked], approval_level=approval_level)
        if not report.passed:
            return mask_output_text(fallback_answer, allowlist=allowlist), True
        return masked, fallback_used

    def query(self, ctx: AssistantQueryContext) -> AssistantResponse:
        t0 = time.monotonic()
        merchant_id = ctx.page_context.merchant_id
        loc = detect_response_locale(ctx.question, ctx.locale)
        disclaimer = _disclaimer(loc)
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
                    "RM requires dual consent (ai_explanation=true and vpbank_sharing=true) before querying."
                    if loc == "en"
                    else "RM cần đồng ý kép (ai_explanation=true và vpbank_sharing=true) để truy vấn."
                )
        else:
            if not resolve_ai_consent(ctx.consent):
                raise ConsentRequiredError(
                    "AI explanation consent is required before using the DOSANA Assistant."
                    if loc == "en"
                    else "Cần bật đồng ý AI trước khi sử dụng Trợ lý DOSANA."
                )

        if ctx.authorized_merchant_ids and merchant_id not in ctx.authorized_merchant_ids:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="denied",
                answer=(
                    f"The current session is not authorized to access data for merchant {merchant_id}."
                    if loc == "en"
                    else f"Phiên hiện tại không có quyền truy cập dữ liệu của cửa hàng {merchant_id}."
                ),
                filters_used={"merchant_id": merchant_id},
                disclaimer=disclaimer,
                model="deterministic-fast-path",
                fallback_used=False,
            )

        # Reset thread memory scope if merchant changed mid-conversation
        prev_merchant = self._thread_merchants.get(ctx.thread_id)
        scope_reset_note = ""
        merchant_switched = prev_merchant is not None and prev_merchant != merchant_id
        if merchant_switched:
            prev_visible = (
                not ctx.authorized_merchant_ids
                or prev_merchant in ctx.authorized_merchant_ids
            )
            if prev_visible:
                scope_reset_note = (
                    f"(Conversation context reset after switching from {prev_merchant} to {merchant_id}.) "
                    if loc == "en"
                    else f"(Đã làm mới ngữ cảnh hội thoại khi chuyển từ {prev_merchant} sang {merchant_id}.) "
                )
            else:
                scope_reset_note = (
                    f"(Conversation context started fresh for {merchant_id}.) "
                    if loc == "en"
                    else f"(Đã khởi tạo ngữ cảnh hội thoại mới cho {merchant_id}.) "
                )
        self._record_thread_merchant(ctx.thread_id, merchant_id)

        # Sanitize history fail-closed: keep at most 20 recent turns with explicit matching merchant_id, PII-masked
        is_rm = ctx.actor_role == "rm_vpbank"
        sanitized_history: tuple[ConversationTurn, ...] = ()
        if not merchant_switched:
            same_merchant_turns = [
                ConversationTurn(
                    role=turn.role,
                    content=mask_output_text(turn.content, allowlist=(merchant_id,)),
                    merchant_id=merchant_id,
                    order_id=None if is_rm else turn.order_id,
                )
                for turn in ctx.history
                if turn.merchant_id is not None and turn.merchant_id.strip() == merchant_id
            ]
            sanitized_history = tuple(same_merchant_turns[-MAX_AGENT_HISTORY_TURNS:])
        scoped_ctx = replace(ctx, history=sanitized_history)

        # Fail-closed RM order-level block before FAQ or Agent
        if is_rm and (
            _ORDER_ID_RE.search(scoped_ctx.question)
            or scoped_ctx.page_context.order_id
            or (scoped_ctx.target_context and scoped_ctx.target_context.order_id)
        ):
            return self._handle_rm_portfolio(scoped_ctx, events, scope_reset_note, t0, loc)

        # Prompt injection gate (screens both question and sanitized history; tag-escaped)
        deadline = self._harness.start_deadline()
        combined_untrusted = "\n".join(
            [scoped_ctx.question, *(turn.content for turn in sanitized_history)]
        )
        if has_deterministic_prompt_injection(combined_untrusted):
            return AssistantResponse(
                thread_id=scoped_ctx.thread_id,
                status="denied",
                answer=(
                    "Your request appears to contain system instruction override attempts and cannot be processed. "
                    "Please ask a standard revenue reconciliation question."
                    if loc == "en"
                    else "Yêu cầu có dấu hiệu can thiệp chỉ thị hệ thống nên không thể xử lý. "
                    "Vui lòng đặt câu hỏi đối soát doanh thu thông thường."
                ),
                filters_used={"merchant_id": merchant_id, "guard": "prompt_injection"},
                progress_events=tuple(events),
                telemetry=HarnessTelemetry(elapsed_ms=int((time.monotonic() - t0) * 1000)),
                disclaimer=disclaimer,
                model="guardrail-fast-path",
                fallback_used=False,
                suggested_questions=default_suggested_questions(
                    actor_role=scoped_ctx.actor_role,
                    locale=loc,
                ),
            )
        if not self._harness.is_mock and self._harness.remaining(deadline) > 0.5:
            try:
                safe_screen_body = sanitize_untrusted_text(
                    combined_untrusted, allowlist=(merchant_id,)
                )
                is_injection = self._harness.screen_injection(
                    f"<reconciliation_data>\n{safe_screen_body}\n</reconciliation_data>",
                    remaining_seconds=min(3.0, self._harness.remaining(deadline)),
                )
            except (ProviderCallError, KeyError, TypeError, ValueError):
                is_injection = False
            if is_injection:
                return AssistantResponse(
                    thread_id=scoped_ctx.thread_id,
                    status="denied",
                    answer=(
                        "Your request was flagged by the prompt safety screen and cannot be processed."
                        if loc == "en"
                        else "Yêu cầu bị chặn bởi bộ lọc an toàn prompt và không thể xử lý."
                    ),
                    filters_used={"merchant_id": merchant_id, "guard": "prompt_injection_noul"},
                    progress_events=tuple(events),
                    telemetry=HarnessTelemetry(elapsed_ms=int((time.monotonic() - t0) * 1000)),
                    disclaimer=disclaimer,
                    model=self._harness.effective_fast_model(),
                    fallback_used=False,
                    suggested_questions=default_suggested_questions(
                        actor_role=scoped_ctx.actor_role,
                        locale=loc,
                    ),
                )

        # Step 1: Static bilingual FAQ check (PII-masked before embedding; no LLM call; zero live numbers)
        if not scoped_ctx.explicit_reinvestigate:
            masked_faq_question = mask_output_text(
                scoped_ctx.question, allowlist=(merchant_id,)
            )
            faq_hit = self._faq_matcher.match(
                masked_faq_question,
                remaining_seconds=min(3.0, self._harness.remaining(deadline)),
            )
            if faq_hit is not None:
                _push(
                    "step-1",
                    "faq",
                    f"Matched static FAQ '{faq_hit.faq_id}' without calling LLM."
                    if loc == "en"
                    else f"Khớp FAQ cố định '{faq_hit.faq_id}', trả lời trực tiếp không gọi LLM.",
                )
                faq_actions: list[UiAction] = []
                if faq_hit.screen_hint and (
                    not is_rm or faq_hit.screen_hint in ("SC-5", "SC-6", "SC-7")
                ):
                    faq_actions.append(
                        UiAction(
                            type="navigate",
                            label=(
                                f"Open screen {faq_hit.screen_hint}"
                                if loc == "en"
                                else f"Mở màn hình {faq_hit.screen_hint}"
                            ),
                            params={"screen_id": faq_hit.screen_hint, "merchant_id": merchant_id},
                        )
                    )
                faq_suggestions = (
                    default_suggested_questions(actor_role="rm_vpbank", locale=loc)
                    if is_rm
                    else faq_suggestions_for_locale(faq_hit, loc)
                )
                return AssistantResponse(
                    thread_id=scoped_ctx.thread_id,
                    status="answered",
                    answer=mask_output_text(
                        f"{scope_reset_note}{faq_answer_for_locale(faq_hit, loc)}",
                        allowlist=(merchant_id,),
                    ),
                    facts={"faq_id": faq_hit.faq_id, "category": faq_hit.category},
                    filters_used={"merchant_id": merchant_id, "route": "faq"},
                    ui_actions=self._safe_actions(faq_actions),
                    data_version={"as_of_date": _resolve_as_of_date(scoped_ctx), "rule_version": "b1-v1"},
                    progress_events=tuple(events),
                    telemetry=HarnessTelemetry(elapsed_ms=int((time.monotonic() - t0) * 1000)),
                    disclaimer=disclaimer,
                    model="faq-fast-path",
                    fallback_used=False,
                    suggested_questions=faq_suggestions,
                )

        # Step 2: General Tool-Calling Agent in live mode (mock mode uses deterministic fallback directly)
        if not self._harness.is_mock:
            return self._run_agent_loop(
                scoped_ctx,
                events=events,
                prefix=scope_reset_note,
                t0=t0,
                deadline=deadline,
                loc=loc,
            )

        return self._run_deterministic_fallback(
            scoped_ctx,
            events=events,
            prefix=scope_reset_note,
            t0=t0,
            deadline=deadline,
            loc=loc,
            fallback_used=False,
        )

    def _run_deterministic_fallback(
        self,
        ctx: AssistantQueryContext,
        *,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        deadline: float | None = None,
        loc: Locale,
        fallback_used: bool,
        prior_model_turns: int = 0,
        prior_tool_calls: int = 0,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        intent = _classify_intent(ctx)
        events.append(
            ProgressEvent(
                step="step-0",
                stage="route",
                detail=(
                    f"Detected screen {ctx.page_context.screen_id} and intent '{intent}'."
                    if loc == "en"
                    else f"Đã nhận diện ngữ cảnh {ctx.page_context.screen_id} và ý định '{intent}'."
                ),
                elapsed_ms=int((time.monotonic() - t0) * 1000),
            )
        )

        # Dispatch across structured internal tools / V1 services / V2 Harness
        response: AssistantResponse
        if intent == "out_of_scope":
            response = self._handle_out_of_scope(
                ctx,
                events=events,
                prefix=prefix,
                t0=t0,
                loc=loc,
                route="deterministic_out_of_scope",
                model="deterministic-fast-path",
                fallback_used=fallback_used,
            )
        elif intent == "rm_portfolio":
            response = self._handle_rm_portfolio(ctx, events, prefix, t0, loc)
        elif intent == "reinvestigate":
            response = self._handle_reinvestigate(ctx, events, prefix, t0, loc, deadline=deadline)
        elif intent == "case_stats":
            response = self._handle_case_stats(ctx, events, prefix, t0, loc)
        elif intent == "approval_status":
            response = self._handle_approval_status(ctx, events, prefix, t0, loc)
        elif intent == "prefill_draft":
            response = self._handle_prefill_draft(ctx, events, prefix, t0, loc)
        elif intent == "vpbank_advisory":
            response = self._handle_vpbank_advisory(ctx, events, prefix, t0, loc)
        elif intent == "consent_guide":
            response = self._handle_consent_guide(ctx, events, prefix, t0, loc)
        elif intent == "anomaly_query":
            response = self._handle_anomaly_query(ctx, events, prefix, t0, loc)
        elif intent == "period_metrics":
            response = self._handle_period_metrics(ctx, events, prefix, t0, loc)
        elif intent == "order_explain":
            response = self._handle_order_explain(ctx, events, prefix, t0, loc)
        elif intent == "greeting":
            response = self._handle_greeting(ctx, events, prefix, t0, loc)
        else:
            response = AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    f"{prefix}Sorry, I didn't understand your request for merchant {merchant_id}. "
                    "You can try asking one of these examples:\n"
                    '- "How many anomalous transactions are there?"\n'
                    '- "Show revenue overview for this merchant"\n'
                    '- "Recommend VPBank channels and fee schedule"'
                    if loc == "en"
                    else (
                        f"{prefix}Xin lỗi, mình chưa hiểu rõ yêu cầu của bạn cho cửa hàng {merchant_id}. "
                        "Bạn có thể thử hỏi theo các ví dụ sau:\n"
                        '- "Có bao nhiêu giao dịch bất thường?"\n'
                        '- "Tổng quan doanh thu kỳ này ra sao?"\n'
                        '- "Đề xuất kênh thu và biểu phí VPBank"'
                    )
                ),
                filters_used={"merchant_id": merchant_id, "screen_id": ctx.page_context.screen_id},
                ui_actions=self._safe_actions(
                    list(
                        default_system_feature_actions(
                            actor_role=ctx.actor_role,
                            merchant_id=merchant_id,
                            locale=loc,
                        )
                    )
                ),
                data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
                fallback_used=fallback_used,
            )

        suggestions = response.suggested_questions or default_suggested_questions(
            actor_role=ctx.actor_role,
            locale=loc,
            order_id=None if ctx.actor_role == "rm_vpbank" else _resolve_target_order_id(ctx),
        )
        merged_telemetry = replace(
            response.telemetry,
            model_turns=response.telemetry.model_turns + prior_model_turns,
            tool_calls=response.telemetry.tool_calls + prior_tool_calls,
            elapsed_ms=int((time.monotonic() - t0) * 1000),
        )
        return replace(
            response,
            telemetry=merged_telemetry,
            fallback_used=(response.fallback_used or fallback_used),
            suggested_questions=suggestions,
        )

    @staticmethod
    def _sanitize_suggested_questions(
        raw_items: Any,
        *,
        merchant_id: str,
        actor_role: Any,
        max_items: int = 4,
    ) -> list[str]:
        cleaned: list[str] = []
        seen: set[str] = set()
        for item in raw_items or ():
            if not isinstance(item, str):
                continue
            masked = mask_output_text(item.strip(), allowlist=(merchant_id,))
            if not masked or masked in seen:
                continue
            if actor_role == "rm_vpbank" and _ORDER_ID_RE.search(masked):
                continue
            if not validate_assistant_output([masked]).passed:
                continue
            seen.add(masked)
            cleaned.append(masked)
            if len(cleaned) >= max_items:
                break
        return cleaned

    def _handle_out_of_scope(
        self,
        ctx: AssistantQueryContext,
        *,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
        route: str,
        model: str,
        fallback_used: bool,
        custom_refusal: str | None = None,
        llm_suggestions: list[str] | None = None,
        model_turns: int = 0,
        tool_calls: int = 0,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        active_order = (
            None
            if ctx.actor_role == "rm_vpbank"
            else (ctx.page_context.order_id.upper() if ctx.page_context.order_id else None)
        )
        default_ai_suggestions = out_of_scope_suggested_questions(
            actor_role=ctx.actor_role,
            locale=loc,
            order_id=active_order,
        )
        merged_suggestions: list[str] = []
        seen: set[str] = set()
        for candidate in (*(llm_suggestions or ()), *default_ai_suggestions):
            if candidate not in seen:
                seen.add(candidate)
                merged_suggestions.append(candidate)
            if len(merged_suggestions) >= 4:
                break

        raw_answer = build_out_of_scope_answer(
            actor_role=ctx.actor_role,
            locale=loc,
            custom_refusal=custom_refusal,
        )
        fallback_refusal = build_out_of_scope_answer(
            actor_role=ctx.actor_role,
            locale=loc,
            custom_refusal=None,
        )
        final_answer, guard_fb = self._finalize_answer(
            f"{prefix}{raw_answer}",
            locale=loc,
            fallback_answer=f"{prefix}{fallback_refusal}",
            allowlist=(merchant_id,),
            fallback_used=fallback_used,
        )
        system_actions = self._safe_actions(
            list(
                default_system_feature_actions(
                    actor_role=ctx.actor_role,
                    merchant_id=merchant_id,
                    locale=loc,
                )
            )
        )
        events.append(
            ProgressEvent(
                step="step-out-of-scope",
                stage="out_of_scope",
                detail=(
                    "Declined out-of-scope request and suggested DOSANA AI & system features."
                    if loc == "en"
                    else "Từ chối yêu cầu ngoài luồng và gợi ý các chức năng AI cùng màn hình hệ thống DOSANA."
                ),
                elapsed_ms=int((time.monotonic() - t0) * 1000),
            )
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=final_answer,
            facts={"merchant_id": merchant_id, "out_of_scope": True},
            filters_used={"merchant_id": merchant_id, "route": route},
            ui_actions=system_actions,
            data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(
                model_turns=model_turns,
                tool_calls=tool_calls,
                elapsed_ms=int((time.monotonic() - t0) * 1000),
            ),
            disclaimer=disclaimer,
            model=model,
            fallback_used=guard_fb,
            suggested_questions=tuple(merged_suggestions),
        )

    def _run_agent_loop(
        self,
        ctx: AssistantQueryContext,
        *,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        deadline: float,
        loc: Locale,
    ) -> AssistantResponse:
        """Step 2: General JSON Agent with 3 modes (answer / tool_call max 3 loops / out_of_scope)."""
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        allowed_tools = allowed_tool_names_for_role(ctx.actor_role)

        tool_trace: list[dict[str, Any]] = []
        collected_ui_actions: list[UiAction] = []
        collected_evidence: list[str] = []
        collected_facts: dict[str, Any] = {"merchant_id": merchant_id}
        latest_investigation_id: str | None = None
        latest_investigation_report: InvestigationReport | None = None
        latest_handler_answer: str | None = None
        observed_approval_level: int | None = None
        observed_needs_review = False
        observed_denied = False
        tool_calls_made = 0
        model_turns = 0
        fallback_reason: str | None = None

        try:
            for turn_idx in range(MAX_AGENT_TOOL_LOOPS + 1):
                remaining = self._harness.remaining(deadline)
                if remaining <= 0.25:
                    raise ProviderCallError("Agent budget exhausted (>25s).", reason="timeout")

                remaining_tool_calls = MAX_AGENT_TOOL_LOOPS - tool_calls_made
                system_prompt = build_agent_system_prompt(
                    actor_role=ctx.actor_role,
                    locale=loc,
                    remaining_tool_calls=remaining_tool_calls,
                )
                user_prompt = build_agent_user_prompt(
                    ctx,
                    sanitized_history=ctx.history,
                    tool_trace=tool_trace,
                )
                llm_out = self._harness.run_slow_json(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    json_schema=AGENT_TURN_JSON_SCHEMA,
                    schema_name="dosana_agent_turn",
                    remaining_seconds=remaining,
                )
                model_turns += 1
                resp_type = str(llm_out.get("response_type") or "").strip()
                raw_suggestions = self._sanitize_suggested_questions(
                    llm_out.get("suggested_questions"),
                    merchant_id=merchant_id,
                    actor_role=ctx.actor_role,
                )

                if resp_type == "out_of_scope":
                    raw_answer = str(llm_out.get("answer") or "").strip()
                    return self._handle_out_of_scope(
                        ctx,
                        events=events,
                        prefix=prefix,
                        t0=t0,
                        loc=loc,
                        route="agent_out_of_scope",
                        model=self._harness.effective_slow_model(),
                        fallback_used=False,
                        custom_refusal=raw_answer or None,
                        llm_suggestions=raw_suggestions,
                        model_turns=model_turns,
                        tool_calls=tool_calls_made,
                    )

                if resp_type == "tool_call":
                    tool_name = str(llm_out.get("tool_name") or "").strip()
                    if tool_calls_made >= MAX_AGENT_TOOL_LOOPS:
                        # Hard cap reached; do not execute a 4th tool
                        break

                    tool_calls_made += 1
                    raw_args_val = llm_out.get("tool_args_json")
                    if isinstance(raw_args_val, dict):
                        parsed_args: dict[str, Any] = dict(raw_args_val)
                    else:
                        raw_args_str = str(raw_args_val or "{}").strip()
                        try:
                            loaded = json.loads(raw_args_str) if raw_args_str else {}
                            parsed_args = loaded if isinstance(loaded, dict) else {}
                        except ValueError:
                            parsed_args = {}

                    # Never allow LLM to override tenant scope
                    parsed_args.pop("merchant_id", None)
                    parsed_args.pop("authorized_merchant_ids", None)

                    if tool_name not in allowed_tools:
                        events.append(
                            ProgressEvent(
                                step=f"step-tool-{tool_calls_made}",
                                stage="tool_denied",
                                detail=f"Blocked tool '{tool_name}' for role '{ctx.actor_role}'.",
                                elapsed_ms=int((time.monotonic() - t0) * 1000),
                            )
                        )
                        tool_trace.append(
                            {
                                "tool": tool_name,
                                "error": f"Tool '{tool_name}' is not permitted for role '{ctx.actor_role}'.",
                            }
                        )
                        continue

                    events.append(
                        ProgressEvent(
                            step=f"step-tool-{tool_calls_made}",
                            stage="tool_call",
                            detail=f"Executed tool '{tool_name}' in merchant scope {merchant_id}.",
                            elapsed_ms=int((time.monotonic() - t0) * 1000),
                        )
                    )
                    tool_out = self._execute_agent_tool(
                        tool_name,
                        parsed_args,
                        ctx=ctx,
                        events=events,
                        t0=t0,
                        deadline=deadline,
                        loc=loc,
                    )
                    tool_trace.append({"tool": tool_name, "result": tool_out["observation"]})
                    collected_ui_actions.extend(tool_out.get("ui_actions", ()))
                    collected_evidence.extend(tool_out.get("evidence_refs", ()))
                    collected_facts.update(tool_out.get("facts", {}))
                    if tool_out.get("investigation_id"):
                        latest_investigation_id = tool_out["investigation_id"]
                    if tool_out.get("investigation_report"):
                        latest_investigation_report = tool_out["investigation_report"]
                    if tool_out.get("handler_answer"):
                        latest_handler_answer = tool_out["handler_answer"]
                    if tool_out.get("approval_level") is not None:
                        observed_approval_level = int(tool_out["approval_level"])
                    if tool_out.get("needs_review"):
                        observed_needs_review = True
                    if tool_out.get("denied"):
                        observed_denied = True
                    continue

                if resp_type == "answer":
                    raw_answer = str(llm_out.get("answer") or "").strip()
                    if not raw_answer:
                        raise ProviderCallError("Agent returned empty answer.", reason="invalid_json")

                    tool_outputs_blob = json.dumps(tool_trace, ensure_ascii=False, default=str)
                    ctx_orders = (
                        ()
                        if ctx.actor_role == "rm_vpbank"
                        else tuple(
                            o
                            for o in (
                                ctx.page_context.order_id,
                                ctx.target_context.order_id if ctx.target_context else None,
                            )
                            if o
                        )
                    )
                    ctx_dates = (
                        (ctx.page_context.as_of_date,)
                        if ctx.page_context.as_of_date
                        else ()
                    )
                    grounding = validate_agent_grounding(
                        raw_answer,
                        tool_outputs_text=tool_outputs_blob,
                        tool_trace=tool_trace,
                        context_order_ids=ctx_orders,
                        context_dates=ctx_dates,
                        approval_level=observed_approval_level,
                    )
                    allowlist = (
                        merchant_id,
                        *collected_evidence,
                        *(
                            [str(collected_facts["order_id"])]
                            if collected_facts.get("order_id")
                            else []
                        ),
                    )
                    suggestions = (
                        tuple(raw_suggestions)
                        if raw_suggestions
                        else default_suggested_questions(
                            actor_role=ctx.actor_role,
                            locale=loc,
                            order_id=(
                                None
                                if ctx.actor_role == "rm_vpbank"
                                else (
                                    str(collected_facts["order_id"])
                                    if collected_facts.get("order_id")
                                    else _resolve_target_order_id(ctx)
                                )
                            ),
                        )
                    )
                    resolved_status: Any = (
                        "denied"
                        if observed_denied
                        else ("needs_review" if observed_needs_review else "answered")
                    )

                    if not grounding.passed:
                        self._harness.emit_trace(
                            endpoint="/v1/assistant/query",
                            merchant_id=merchant_id,
                            route_taken="agent_grounding_fallback",
                            total_latency_ms=int((time.monotonic() - t0) * 1000),
                            guardrail_failures=grounding.failures,
                            fallback_used=True,
                            fallback_reason="grounding_failed",
                        )
                        if latest_handler_answer:
                            safe_text = mask_output_text(
                                f"{prefix}{latest_handler_answer}",
                                allowlist=allowlist,
                            )
                        else:
                            safe_text = (
                                f"{prefix}Unable to verify all figures against tool outputs for merchant {merchant_id}. "
                                "Please inspect the reconciliation screen directly before taking action."
                                if loc == "en"
                                else f"{prefix}Không thể đối khớp đầy đủ số liệu từ kết quả tra cứu của cửa hàng {merchant_id}. "
                                "Vui lòng kiểm tra trực tiếp trên màn hình đối soát trước khi thao tác."
                            )
                        return AssistantResponse(
                            thread_id=ctx.thread_id,
                            status=resolved_status,
                            answer=safe_text,
                            facts=collected_facts,
                            filters_used={"merchant_id": merchant_id, "route": "agent_grounding_fallback"},
                            evidence_refs=tuple(dict.fromkeys(collected_evidence)),
                            ui_actions=self._safe_actions(collected_ui_actions),
                            data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
                            investigation_id=latest_investigation_id,
                            investigation_report=latest_investigation_report,
                            progress_events=tuple(events),
                            telemetry=HarnessTelemetry(
                                model_turns=model_turns,
                                tool_calls=tool_calls_made,
                                elapsed_ms=int((time.monotonic() - t0) * 1000),
                            ),
                            disclaimer=disclaimer,
                            model=self._harness.effective_slow_model(),
                            fallback_used=True,
                            suggested_questions=suggestions,
                        )

                    final_text = mask_output_text(f"{prefix}{raw_answer}", allowlist=allowlist)
                    return AssistantResponse(
                        thread_id=ctx.thread_id,
                        status=resolved_status,
                        answer=final_text,
                        facts=collected_facts,
                        filters_used={"merchant_id": merchant_id, "route": "agent"},
                        evidence_refs=tuple(dict.fromkeys(collected_evidence)),
                        ui_actions=self._safe_actions(collected_ui_actions),
                        data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
                        investigation_id=latest_investigation_id,
                        investigation_report=latest_investigation_report,
                        progress_events=tuple(events),
                        telemetry=HarnessTelemetry(
                            model_turns=model_turns,
                            tool_calls=tool_calls_made,
                            elapsed_ms=int((time.monotonic() - t0) * 1000),
                        ),
                        disclaimer=disclaimer,
                        model=self._harness.effective_slow_model(),
                        fallback_used=False,
                        suggested_questions=suggestions,
                    )

                raise ProviderCallError(
                    f"Unsupported agent response_type: {resp_type!r}",
                    reason="invalid_json",
                )

            # Loop ended after reaching MAX_AGENT_TOOL_LOOPS without a final answer -> return grounded handler summary
            if latest_handler_answer:
                allowlist = (merchant_id, *collected_evidence)
                resolved_status = (
                    "denied"
                    if observed_denied
                    else ("needs_review" if observed_needs_review else "answered")
                )
                return AssistantResponse(
                    thread_id=ctx.thread_id,
                    status=resolved_status,
                    answer=mask_output_text(f"{prefix}{latest_handler_answer}", allowlist=allowlist),
                    facts=collected_facts,
                    filters_used={"merchant_id": merchant_id, "route": "agent_loop_cap_fallback"},
                    evidence_refs=tuple(dict.fromkeys(collected_evidence)),
                    ui_actions=self._safe_actions(collected_ui_actions),
                    data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
                    investigation_id=latest_investigation_id,
                    investigation_report=latest_investigation_report,
                    progress_events=tuple(events),
                    telemetry=HarnessTelemetry(
                        model_turns=model_turns,
                        tool_calls=tool_calls_made,
                        elapsed_ms=int((time.monotonic() - t0) * 1000),
                    ),
                    disclaimer=disclaimer,
                    model=self._harness.effective_slow_model(),
                    fallback_used=True,
                    suggested_questions=default_suggested_questions(
                        actor_role=ctx.actor_role,
                        locale=loc,
                        order_id=None if ctx.actor_role == "rm_vpbank" else _resolve_target_order_id(ctx),
                    ),
                )

        except ConsentRequiredError:
            raise
        except ProviderCallError as exc:
            fallback_reason = exc.reason
        except Exception as exc:
            fallback_reason = type(exc).__name__

        events.append(
            ProgressEvent(
                step="step-fallback",
                stage="fallback",
                detail=(
                    f"Agent fell back to deterministic route ({fallback_reason or 'loop_cap'})."
                    if loc == "en"
                    else f"Chuyển về luồng dự phòng xác định ({fallback_reason or 'loop_cap'})."
                ),
                elapsed_ms=int((time.monotonic() - t0) * 1000),
            )
        )
        self._harness.emit_trace(
            endpoint="/v1/assistant/query",
            merchant_id=merchant_id,
            route_taken="agent_fallback",
            total_latency_ms=int((time.monotonic() - t0) * 1000),
            fallback_used=True,
            fallback_reason=fallback_reason or "loop_cap",
        )
        return self._run_deterministic_fallback(
            ctx,
            events=events,
            prefix=prefix,
            t0=t0,
            deadline=deadline,
            loc=loc,
            fallback_used=True,
            prior_model_turns=model_turns,
            prior_tool_calls=tool_calls_made,
        )

    def _execute_agent_tool(
        self,
        tool_name: str,
        args: Mapping[str, Any],
        *,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        t0: float,
        deadline: float,
        loc: Locale,
    ) -> dict[str, Any]:
        """Execute an authorized read-only tool with session-bound merchant_id."""
        merchant_id = ctx.page_context.merchant_id

        def _opt_str(val: Any, fallback: str | None) -> str | None:
            if isinstance(val, str) and val.strip():
                return val.strip()
            return fallback

        def _ctx_with_target(**overrides: Any) -> AssistantQueryContext:
            base_tc = ctx.target_context
            tc = TargetContext(
                screen_id=_opt_str(overrides.get("screen_id"), base_tc.screen_id if base_tc else None),
                order_id=_opt_str(overrides.get("order_id"), base_tc.order_id if base_tc else None),
                case_id=_opt_str(overrides.get("case_id"), base_tc.case_id if base_tc else None),
                period_from=_opt_str(overrides.get("period_from"), base_tc.period_from if base_tc else None),
                period_to=_opt_str(overrides.get("period_to"), base_tc.period_to if base_tc else None),
                channel_code=_opt_str(overrides.get("channel_code"), base_tc.channel_code if base_tc else None),
                root_cause_code=_opt_str(overrides.get("root_cause_code"), base_tc.root_cause_code if base_tc else None),
                owner_team=_opt_str(overrides.get("owner_team"), base_tc.owner_team if base_tc else None),
            )
            return replace(ctx, target_context=tc)

        def _wrap_handler(res: AssistantResponse) -> dict[str, Any]:
            return {
                "observation": {
                    "status": res.status,
                    "summary": res.answer,
                    "facts": res.facts,
                    "evidence_refs": list(res.evidence_refs),
                    "data_version": res.data_version,
                },
                "ui_actions": list(res.ui_actions),
                "evidence_refs": list(res.evidence_refs),
                "facts": dict(res.facts),
                "investigation_id": res.investigation_id,
                "investigation_report": res.investigation_report,
                "handler_answer": res.answer,
                "approval_level": res.facts.get("approval_level"),
                "needs_review": res.status == "needs_review",
                "denied": res.status == "denied",
            }

        if tool_name == "get_rm_portfolio_summary":
            return _wrap_handler(self._handle_rm_portfolio(ctx, events, "", t0, loc))

        if tool_name == "get_period_metrics":
            sub_ctx = _ctx_with_target(
                period_from=args.get("period_from"),
                period_to=args.get("period_to"),
                channel_code=args.get("channel_code"),
            )
            return _wrap_handler(self._handle_period_metrics(sub_ctx, events, "", t0, loc))

        if tool_name == "get_anomaly_summary":
            sub_ctx = _ctx_with_target(
                channel_code=args.get("channel_code"),
                root_cause_code=args.get("root_cause_code"),
                period_from=args.get("period_from"),
                period_to=args.get("period_to"),
            )
            return _wrap_handler(
                self._handle_anomaly_query(
                    sub_ctx,
                    events,
                    "",
                    t0,
                    loc,
                    priority_override=_opt_str(args.get("priority"), None),
                    approval_status_override=_opt_str(args.get("approval_status"), None),
                )
            )

        if tool_name == "get_case_stats":
            sub_ctx = _ctx_with_target(
                period_from=args.get("period_from"),
                period_to=args.get("period_to"),
                channel_code=args.get("channel_code"),
                root_cause_code=args.get("root_cause_code"),
                owner_team=args.get("owner_team"),
            )
            return _wrap_handler(self._handle_case_stats(sub_ctx, events, "", t0, loc))

        if tool_name == "explain_order":
            sub_ctx = _ctx_with_target(order_id=args.get("order_id"))
            return _wrap_handler(self._handle_order_explain(sub_ctx, events, "", t0, loc))

        if tool_name == "get_order_details":
            order_id = _opt_str(args.get("order_id"), _resolve_target_order_id(ctx))
            order_id = order_id.upper() if order_id else ""
            if not order_id:
                return {"observation": {"error": "Missing order_id"}, "facts": {}}
            order = self._tools.get_order_context(merchant_id, order_id)
            if order is None:
                return {
                    "observation": {"error": f"Order {order_id} not found in merchant {merchant_id}"},
                    "facts": {},
                    "needs_review": True,
                }
            ev_ids = [ev.record_id for ev in order.evidence]
            return {
                "observation": asdict(order),
                "ui_actions": [
                    UiAction(
                        type="open_order",
                        label=f"Open order {order_id}" if loc == "en" else f"Mở chi tiết đơn {order_id}",
                        params={"screen_id": "SC-3", "merchant_id": merchant_id, "order_id": order_id},
                    )
                ],
                "evidence_refs": ev_ids,
                "facts": {
                    "order_id": order.order_id,
                    "root_cause_code": order.root_cause_code,
                    "open_exposure_vnd": order.open_exposure_vnd,
                    "approval_level": order.approval_level,
                },
                "approval_level": order.approval_level,
                "handler_answer": (
                    f"Order {order.order_id} ({order.channel_code}): {_rc_label(order.root_cause_code, 'en')}, "
                    f"open exposure {format_vnd(order.open_exposure_vnd)}."
                    if loc == "en"
                    else f"Đơn {order.order_id} ({order.channel_code}): {_rc_label(order.root_cause_code, 'vi')}, "
                    f"sai lệch mở {format_vnd(order.open_exposure_vnd)}."
                ),
            }

        if tool_name == "get_approval_status":
            sub_ctx = _ctx_with_target(order_id=args.get("order_id"))
            return _wrap_handler(self._handle_approval_status(sub_ctx, events, "", t0, loc))

        if tool_name == "prefill_draft":
            sub_ctx = _ctx_with_target(order_id=args.get("order_id"))
            raw_dt = _opt_str(args.get("draft_type"), None)
            dt_override: DraftType | None = (
                raw_dt.lower()  # type: ignore[assignment]
                if raw_dt and raw_dt.lower() in ("claim", "refund", "journal")
                else None
            )
            return _wrap_handler(
                self._handle_prefill_draft(
                    sub_ctx, events, "", t0, loc, draft_type_override=dt_override
                )
            )

        if tool_name == "reinvestigate_order":
            sub_ctx = _ctx_with_target(order_id=args.get("order_id"))
            q_override = _opt_str(args.get("question"), None)
            if q_override:
                sub_ctx = replace(sub_ctx, question=q_override)
            return _wrap_handler(
                self._handle_reinvestigate(sub_ctx, events, "", t0, loc, deadline=deadline)
            )

        if tool_name == "get_vpbank_advisory":
            return _wrap_handler(self._handle_vpbank_advisory(ctx, events, "", t0, loc))

        if tool_name == "get_consent_guide":
            return _wrap_handler(self._handle_consent_guide(ctx, events, "", t0, loc))

        if tool_name == "run_readonly_sql":
            if self._sandbox is None:
                return {"observation": {"error": "Read-only SQL sandbox is not configured."}, "facts": {}}
            sql = str(args.get("sql") or "").strip()
            order_id = _opt_str(args.get("order_id"), None)
            order_id = order_id.upper() if order_id else None
            snapshot = self._tools.create_snapshot(
                merchant_id,
                order_id=order_id,
                as_of_date=ctx.page_context.as_of_date,
            )
            if snapshot is None:
                return {"observation": {"error": f"No snapshot available for merchant {merchant_id}."}, "facts": {}}
            try:
                sql_timeout = min(2.0, max(0.1, self._harness.remaining(deadline)))
                qres = self._sandbox.execute_readonly_sql(
                    snapshot,
                    sql,
                    max_rows=50,
                    timeout_seconds=sql_timeout,
                )
            except Exception as exc:
                return {"observation": {"error": f"SQL rejected: {exc}"}, "facts": {}}
            orders_snapshot_count = len(snapshot.tables.get("orders", ()))
            obs: dict[str, Any] = {
                "snapshot_id": qres.snapshot_id,
                "sql": qres.sql,
                "columns": list(qres.columns),
                "rows": [list(r) for r in qres.rows],
                "row_count": qres.row_count,
                "snapshot_orders_capped": (order_id is None and orders_snapshot_count >= 100),
            }
            return {
                "observation": obs,
                "evidence_refs": list(snapshot.evidence_ids[:8]),
                "facts": {"snapshot_id": qres.snapshot_id, "sql_row_count": qres.row_count},
            }

        if tool_name == "search_knowledge":
            shelf_raw = str(args.get("shelf") or "reconciliation_playbook").strip()
            shelf: Any = (
                "vpbank_official"
                if shelf_raw == "vpbank_official"
                else "reconciliation_playbook"
            )
            keys: dict[str, str] = {}
            if isinstance(args.get("root_cause_code"), str) and args["root_cause_code"].strip():
                keys["root_cause_code"] = args["root_cause_code"].strip()
            if isinstance(args.get("service_name"), str) and args["service_name"].strip():
                keys["service_name"] = args["service_name"].strip()
            chunks = self._rag.retrieve(
                shelf,
                keys=keys or None,
                query=_opt_str(args.get("query"), ctx.question) or ctx.question,
                top_k=3,
            )
            return {
                "observation": [
                    {
                        "doc_id": c.doc_id,
                        "shelf": c.shelf,
                        "effective_date": c.effective_date,
                        "content": c.content,
                        "scope_constraints": c.scope_constraints,
                    }
                    for c in chunks
                ],
                "evidence_refs": [c.doc_id for c in chunks],
                "facts": {"rag_doc_ids": [c.doc_id for c in chunks]},
            }

        return {"observation": {"error": f"Unknown tool: {tool_name}"}, "facts": {}}

    def _safe_actions(self, actions: list[UiAction]) -> tuple[UiAction, ...]:
        report = validate_ui_actions(actions)
        if not report.passed:
            return ()
        return tuple(actions)

    def _handle_greeting(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        if loc == "en":
            answer = (
                f"{prefix}Hello! I am the DOSANA Assistant for revenue reconciliation and cashflow assurance. "
                "I can help you check anomalous or discrepant transactions, review period revenue and "
                "in-transit cashflow, explain order discrepancies with evidence, prefill advisory action drafts "
                "for human review, and provide VPBank payment channel and fee schedule guidance."
            )
        else:
            answer = (
                f"{prefix}Xin chào! Mình là Trợ lý DOSANA hỗ trợ đối soát doanh thu và dòng tiền. "
                "Mình có thể giúp bạn: kiểm tra giao dịch bất thường và đơn lệch, xem tổng quan doanh thu "
                "và tiền đang về theo kỳ, giải thích nguyên nhân sai lệch kèm chứng từ, "
                "điền sẵn bản nháp xử lý để bạn duyệt, và tư vấn kênh thanh toán cùng biểu phí VPBank."
            )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=answer,
            facts={"intent": "greeting"},
            filters_used={"merchant_id": merchant_id, "screen_id": ctx.page_context.screen_id},
            data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model="deterministic-fast-path",
            fallback_used=False,
            suggested_questions=default_suggested_questions(
                actor_role=ctx.actor_role,
                locale=loc,
            ),
        )

    def _handle_rm_portfolio(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        # Strict aggregate-only RM guard: reject requests targeting an individual order detail
        if _ORDER_ID_RE.search(ctx.question) or (ctx.target_context and ctx.target_context.order_id):
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="denied",
                answer=(
                    "The RM perspective (SC-7) only allows aggregate metrics for assigned merchants "
                    "with vpbank_sharing enabled and does not expose order-level details."
                    if loc == "en"
                    else (
                        "Góc nhìn RM (SC-7) chỉ được xem chỉ số tổng hợp của các cửa hàng được phân công "
                        "và đã bật chia sẻ vpbank_sharing, không truy xuất chi tiết từng đơn hàng."
                    )
                ),
                filters_used={"actor_role": "rm_vpbank", "screen_id": "SC-7"},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
                fallback_used=False,
            )

        scope_ids = ctx.authorized_merchant_ids or (ctx.page_context.merchant_id,)
        portfolio = self._tools.get_rm_portfolio_summary(scope_ids)
        if loc == "en":
            summary_lines = [
                f"{m['merchant_id']}: {m['open_discrepancies']} open discrepancies, open exposure {format_vnd(m['open_exposure_vnd'])}"
                for m in portfolio[:5]
            ]
            answer = (
                f"{prefix}Authorized RM portfolio summary across {len(portfolio)} merchants: "
                + ("; ".join(summary_lines) if summary_lines else "no aggregate metrics available yet.")
            )
            nav_label = "Open RM Cashflow View (SC-7)"
        else:
            summary_lines = [
                f"{m['merchant_id']}: {m['open_discrepancies']} đơn lệch, sai lệch mở {format_vnd(m['open_exposure_vnd'])}"
                for m in portfolio[:5]
            ]
            answer = (
                f"{prefix}Tổng hợp danh mục {len(portfolio)} cửa hàng trong phạm vi RM được cấp quyền: "
                + ("; ".join(summary_lines) if summary_lines else "chưa có dữ liệu tổng hợp.")
            )
            nav_label = "Mở góc nhìn RM (SC-7)"

        ui_actions = self._safe_actions(
            [UiAction(type="navigate", label=nav_label, params={"screen_id": "SC-7"})]
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=mask_output_text(answer, allowlist=scope_ids),
            facts={"portfolio": portfolio, "merchant_count": len(portfolio)},
            filters_used={"actor_role": "rm_vpbank", "authorized_merchants": list(scope_ids)},
            ui_actions=ui_actions,
            data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model="deterministic-fast-path",
            fallback_used=False,
        )

    def _handle_reinvestigate(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
        *,
        deadline: float | None = None,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        order_id = _resolve_target_order_id(ctx)
        if not order_id:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    "Which order ID should System 2 Multi-Agent reinvestigate?"
                    if loc == "en"
                    else "Bạn muốn chạy phiên điều tra lại (System 2 Multi-Agent) cho mã đơn hàng nào?"
                ),
                filters_used={"merchant_id": merchant_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        effective_deadline = deadline if deadline is not None else self._harness.start_deadline()
        remaining = min(max(self._harness.remaining(effective_deadline), 0.5), 25.0)
        report = self._investigator.investigate(
            merchant_id=merchant_id,
            order_id=order_id,
            question=ctx.question,
            as_of_date=ctx.page_context.as_of_date,
            timeout_seconds=remaining,
        )
        self._record_investigation(report.investigation_id, merchant_id, report)

        status: Any = "needs_review" if report.status in ("needs_review", "discrepancy_found") else "answered"
        all_events = tuple([*events, *report.progress_events])
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="open_order",
                    label=f"Open order {order_id}" if loc == "en" else f"Mở chi tiết đơn {order_id}",
                    params={"screen_id": "SC-3", "merchant_id": merchant_id, "order_id": order_id},
                ),
                UiAction(
                    type="highlight_evidence",
                    label="Highlight investigation evidence" if loc == "en" else "Đánh dấu chứng từ điều tra",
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

        if loc == "en":
            raw_answer = (
                f"{prefix}System 2 reinvestigation result for {order_id} (consensus {report.consensus_ratio}, "
                f"status: {report.status}): verified across {len(report.evidence_refs)} evidence records "
                f"on read-only snapshot {report.snapshot_id}. "
                + (
                    f"Missing evidence ({len(report.missing_evidence)}): please attach provider confirmation before human approval."
                    if report.missing_evidence
                    else "Next step: review the Shadow-Ledger proofs and submit for human approval."
                )
            )
            fallback_answer = (
                f"{prefix}System 2 reinvestigation for {order_id} completed ({report.consensus_ratio}). "
                "Please review evidence records manually before any approval."
            )
        else:
            raw_answer = (
                f"{prefix}Kết quả điều tra System 2 cho {order_id} ({report.consensus_ratio}): "
                f"{report.summary} Bước tiếp theo: {report.recommended_next_step}"
            )
            fallback_answer = (
                f"{prefix}Phiên điều tra System 2 cho {order_id} đã hoàn tất ({report.consensus_ratio}). "
                "Vui lòng kiểm tra chứng từ đối soát trước khi trình người phụ trách phê duyệt."
            )

        final_answer, fb_used = self._finalize_answer(
            raw_answer,
            locale=loc,
            fallback_answer=fallback_answer,
            allowlist=(merchant_id, order_id, *report.evidence_refs),
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status=status,
            answer=final_answer,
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
            disclaimer=disclaimer,
            model=self._harness.effective_slow_model(),
            fallback_used=fb_used,
        )

    def _handle_case_stats(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        p_from, p_to = _extract_period(ctx)
        if (not p_from or not p_to) and _has_period_attempt(ctx):
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    f"{prefix}Invalid date range provided. Please specify valid calendar dates with start date <= end date."
                    if loc == "en"
                    else f"{prefix}Khoảng thời gian không hợp lệ (ngày không tồn tại hoặc ngày bắt đầu lớn hơn ngày kết thúc). Vui lòng nhập lại."
                ),
                filters_used={"merchant_id": merchant_id},
                data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )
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
                    label="Open Discrepancy Orders (SC-2)" if loc == "en" else "Mở Danh sách đơn lệch (SC-2)",
                    params={"screen_id": "SC-2", "merchant_id": merchant_id},
                ),
                UiAction(
                    type="apply_filter",
                    label=f"Filter period {p_from} → {p_to}" if loc == "en" else f"Lọc kỳ {p_from} → {p_to}",
                    params={"screen_id": "SC-2", "period_from": p_from, "period_to": p_to},
                ),
            ]
        )

        if not stats.coverage_sufficient:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=(
                    f"{prefix}Insufficient case lifecycle history for merchant {merchant_id} "
                    f"(period {p_from} to {p_to}, timezone +07:00)."
                    if loc == "en"
                    else f"{prefix}{stats.coverage_note} (Kỳ {p_from} đến {p_to}, múi giờ +07:00)."
                ),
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
                data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
                progress_events=tuple(events),
                telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        if loc == "en":
            answer = (
                f"{prefix}Case lifecycle stats for merchant {merchant_id} from {p_from} to {p_to} (+07:00): "
                f"{stats.new_created} newly created, {stats.resolved} resolved (Closed), "
                f"and {stats.open_at_end} still open at period end."
            )
        else:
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
            data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model="deterministic-fast-path",
        )

    def _handle_approval_status(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        order_id = _resolve_target_order_id(ctx)
        if not order_id:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    "Which order ID would you like to check approval status for?"
                    if loc == "en"
                    else "Bạn muốn kiểm tra trạng thái phê duyệt cho mã đơn hàng nào?"
                ),
                filters_used={"merchant_id": merchant_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )
        info = self._tools.get_approval_status(merchant_id, order_id)
        if info is None:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=(
                    f"Order {order_id} was not found in merchant {merchant_id}."
                    if loc == "en"
                    else f"Không tìm thấy đơn {order_id} trong phạm vi cửa hàng {merchant_id}."
                ),
                filters_used={"merchant_id": merchant_id, "order_id": order_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )
        level = info["approval_level"]
        reasons_str = "; ".join(info["reasons"])
        if loc == "en":
            answer = (
                f"{prefix}Order {order_id} requires approval level {level} "
                f"(status: {_approval_label(str(info.get('approval_status', 'NONE')), 'en')})."
                if level > 0
                else f"{prefix}Order {order_id} does not require approval."
            )
            nav_label = "Open Approval Queue (SC-4)"
        else:
            answer = (
                f"{prefix}Đơn {order_id} yêu cầu duyệt cấp {level} ({reasons_str})."
                if level > 0
                else f"{prefix}Đơn {order_id} không cần phê duyệt ({reasons_str})."
            )
            nav_label = "Mở Hàng chờ duyệt (SC-4)"
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="navigate",
                    label=nav_label,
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
            disclaimer=disclaimer,
            model="deterministic-fast-path",
        )

    def _handle_prefill_draft(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
        *,
        draft_type_override: DraftType | None = None,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        order_id = _resolve_target_order_id(ctx)
        if not order_id:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    "Which order ID would you like to prefill an advisory draft for?"
                    if loc == "en"
                    else "Bạn muốn điền sẵn bản nháp xử lý cho mã đơn hàng nào?"
                ),
                filters_used={"merchant_id": merchant_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )
        order = self._tools.get_order_context(merchant_id, order_id)
        if order is None:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=(
                    f"Order {order_id} was not found under merchant {merchant_id}."
                    if loc == "en"
                    else f"Không tìm thấy đơn {order_id} thuộc cửa hàng {merchant_id}."
                ),
                filters_used={"merchant_id": merchant_id, "order_id": order_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        draft_type = (
            draft_type_override
            if draft_type_override is not None
            else _detect_draft_type(ctx.question, order.open_exposure_vnd, order.changes_books)
        )
        lock_reason = check_draft_allowed(order, draft_type)
        if lock_reason is not None:
            loc_reason = (
                _lock_reason_en(
                    order.root_cause_code,
                    draft_type,
                    order.open_exposure_vnd,
                    order.changes_books,
                )
                if loc == "en"
                else lock_reason
            )
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="denied",
                answer=(
                    f"{prefix}Cannot create '{draft_type}' draft for {order_id}: {loc_reason}"
                    if loc == "en"
                    else f"{prefix}Không thể tạo bản nháp '{draft_type}' cho {order_id}: {lock_reason}"
                ),
                facts={"order_id": order_id, "draft_type": draft_type, "lock_reason": loc_reason},
                filters_used={"merchant_id": merchant_id, "order_id": order_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        draft = self._order_advisor.generate_draft(order, draft_type)
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="open_order",
                    label=f"Open order {order_id}" if loc == "en" else f"Mở đơn {order_id}",
                    params={"screen_id": "SC-3", "merchant_id": merchant_id, "order_id": order_id},
                ),
                UiAction(
                    type="prefill_draft",
                    label=(
                        f"Prefill {draft_type} draft (for human review)"
                        if loc == "en"
                        else f"Điền sẵn bản nháp {draft_type} (chờ duyệt)"
                    ),
                    params={
                        "order_id": order_id,
                        "draft_type": draft_type,
                        "content": draft.content,
                    },
                    requires_confirm=True,
                ),
            ]
        )
        answer = (
            f"{prefix}Prepared an advisory '{draft_type}' draft for {order_id} ready for your review "
            "before manual submission (DOSANA never executes refunds, claims, or ledger entries automatically)."
            if loc == "en"
            else (
                f"{prefix}Đã chuẩn bị bản nháp '{draft_type}' cho {order_id} và sẵn sàng điền vào biểu mẫu "
                "để bạn kiểm tra trước khi trình duyệt (hệ thống không tự gửi/hoàn tiền)."
            )
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=answer,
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
            disclaimer=disclaimer,
            model=draft.model,
            fallback_used=draft.fallback_used,
        )

    def _handle_vpbank_advisory(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        evals = self._tools.get_channel_evaluations(merchant_id)
        if not evals:
            chunks = self._rag.retrieve("vpbank_official", query=ctx.question, top_k=2)
            answer = (
                f"{prefix}VPBank official fee schedule effective 01/08/2026 (excl. VAT) — see SC-5 for channel breakdown and published fee notes."
                if loc == "en"
                else (
                    f"{prefix}Thông tin biểu phí VPBank hiệu lực 01/08/2026 (chưa VAT): "
                    + " | ".join(c.content for c in chunks)
                )
            )
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="answered",
                answer=answer,
                facts={"effective_date": "2026-08-01", "criteria_count": 7},
                filters_used={"merchant_id": merchant_id, "screen_id": "SC-5"},
                evidence_refs=tuple(c.doc_id for c in chunks),
                ui_actions=self._safe_actions(
                    [
                        UiAction(
                            type="navigate",
                            label=(
                                "Open Channel & VPBank Advisory (SC-5)"
                                if loc == "en"
                                else "Mở Đề xuất kênh & VPBank (SC-5)"
                            ),
                            params={"screen_id": "SC-5", "merchant_id": merchant_id},
                        )
                    ]
                ),
                progress_events=tuple(events),
                disclaimer=disclaimer,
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
        if loc == "en":
            lines = [
                f"{r.channel_code}: {r.recommended_service or 'Evidence-only support'}"
                for r in adv.recommendations
            ]
            raw_answer = (
                f"{prefix}7-criteria BRD v1.1 channel assessment (VPBank fee schedule effective 01/08/2026, excl. VAT): "
                + "; ".join(lines)
                + ". Open SC-5 to inspect detailed fee terms and scope notes."
            )
            fallback_answer = (
                f"{prefix}Channel advisory for {merchant_id} is ready in SC-5 based on the VPBank fee schedule effective 01/08/2026 (excl. VAT)."
            )
            nav_label = "Open Channel & VPBank Advisory (SC-5)"
        else:
            lines = [
                f"{r.channel_code}: {r.recommended_service or 'Chỉ hỗ trợ gói bằng chứng'} — {r.reason}"
                for r in adv.recommendations
            ]
            raw_answer = (
                f"{prefix}Đánh giá theo 7 tiêu chí BRD v1.1 (biểu phí VPBank hiệu lực 01/08/2026, chưa VAT): "
                + " ".join(lines)
            )
            fallback_answer = (
                f"{prefix}Đánh giá kênh thanh toán cho {merchant_id} đã sẵn sàng tại màn hình SC-5 theo biểu phí VPBank hiệu lực 01/08/2026 (chưa VAT)."
            )
            nav_label = "Mở màn hình Đề xuất kênh & VPBank (SC-5)"

        final_answer, fb_used = self._finalize_answer(
            raw_answer,
            locale=loc,
            fallback_answer=fallback_answer,
            allowlist=(merchant_id,),
            fallback_used=adv.fallback_used,
        )
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="navigate",
                    label=nav_label,
                    params={"screen_id": "SC-5", "merchant_id": merchant_id},
                )
            ]
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=final_answer,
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
            disclaimer=disclaimer,
            model=adv.model,
            fallback_used=fb_used,
        )

    def _handle_consent_guide(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        if loc == "en":
            answer = (
                f"{prefix}If VPBank data sharing (vpbank_sharing=false) is disabled, VPBank RMs cannot view "
                "your cashflow health summary or aggregate metrics (the backend enforces HTTP 403 fail-closed). "
                "You can still enable ai_explanation separately for internal reconciliation assistance."
            )
            nav_label = "Open Consent & Audit Management (SC-6)"
        else:
            answer = (
                f"{prefix}Nếu tắt chia sẻ dữ liệu (vpbank_sharing=false), RM VPBank sẽ không xem được "
                "báo cáo sức khỏe dòng tiền hay chỉ số tổng hợp của cửa hàng (hệ thống chặn 403 fail-closed). "
                "Bạn vẫn có thể bật riêng ai_explanation để dùng trợ lý đối soát nội bộ."
            )
            nav_label = "Mở quản lý Đồng ý chia sẻ (SC-6)"
        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="navigate",
                    label=nav_label,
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
            disclaimer=disclaimer,
            model="deterministic-fast-path",
        )

    def _handle_anomaly_query(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
        *,
        priority_override: str | None = None,
        approval_status_override: str | None = None,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        p_from, p_to = _extract_period(ctx)
        if (not p_from or not p_to) and _has_period_attempt(ctx):
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    f"{prefix}Invalid date range provided. Please specify valid calendar dates with start date <= end date."
                    if loc == "en"
                    else f"{prefix}Khoảng thời gian không hợp lệ (ngày không tồn tại hoặc ngày bắt đầu lớn hơn ngày kết thúc). Vui lòng nhập lại."
                ),
                filters_used={"merchant_id": merchant_id, "only_anomalies": True},
                data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )
        extracted = _extract_anomaly_filters(ctx)
        channel_code = extracted["channel_code"]
        root_cause_code = extracted["root_cause_code"]
        norm_prio = priority_override.strip().upper() if priority_override else None
        priority = norm_prio if norm_prio in ("P1", "P2", "P3") else extracted["priority"]
        norm_ap = approval_status_override.strip().upper() if approval_status_override else None
        approval_status = (
            norm_ap
            if norm_ap in ("PROPOSED", "PENDING_APPROVAL", "APPROVED", "REJECTED")
            else extracted["approval_status"]
        )

        summary = self._tools.get_anomaly_summary(
            merchant_id,
            channel_code=channel_code,
            root_cause_code=root_cause_code,
            priority=priority,
            approval_status=approval_status,
            period_from=p_from,
            period_to=p_to,
        )
        if summary is None:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=(
                    f"{prefix}No reconciliation data is available to summarize anomalies for merchant {merchant_id}."
                    if loc == "en"
                    else (
                        f"{prefix}Chưa có dữ liệu đối soát để thống kê giao dịch bất thường "
                        f"cho cửa hàng {merchant_id}."
                    )
                ),
                filters_used={"merchant_id": merchant_id, "only_anomalies": True},
                progress_events=tuple(events),
                telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        total_anomalies = int(summary["total_anomalies"])
        total_orders = int(summary["total_orders"])
        in_transit_excluded = int(summary["in_transit_excluded"])
        total_exposure = int(summary["total_open_exposure_vnd"])
        by_priority: dict[str, dict[str, int]] = summary["by_priority"]
        by_root_cause: list[dict[str, Any]] = summary["by_root_cause"]

        filter_desc_parts: list[str] = []
        if priority:
            filter_desc_parts.append(f"priority {priority}" if loc == "en" else f"mức ưu tiên {priority}")
        if channel_code:
            filter_desc_parts.append(f"channel {channel_code}" if loc == "en" else f"kênh {channel_code}")
        if root_cause_code:
            rc_label = _rc_label(root_cause_code, loc)
            filter_desc_parts.append(f"root cause {rc_label}" if loc == "en" else f"nguyên nhân {rc_label}")
        if approval_status:
            ap_label = _approval_label(approval_status, loc)
            filter_desc_parts.append(
                f"approval status {ap_label}" if loc == "en" else f"trạng thái duyệt {ap_label}"
            )
        if p_from and p_to:
            filter_desc_parts.append(f"period {p_from} → {p_to}" if loc == "en" else f"kỳ {p_from} → {p_to}")
        scope_desc = f" ({', '.join(filter_desc_parts)})" if filter_desc_parts else ""

        if loc == "en":
            if total_anomalies == 0:
                answer = (
                    f"{prefix}Merchant {merchant_id} currently has 0 anomalous transactions{scope_desc} "
                    f"out of {total_orders} orders (excluding matched orders and "
                    f"{in_transit_excluded} in-transit orders within SLA)."
                )
            else:
                priority_bits = [
                    f"{prio}: {info['count']} orders ({format_vnd(int(info['open_exposure_vnd']))})"
                    for prio, info in by_priority.items()
                ]
                top_rc_bits = [
                    f"{_rc_label(str(item['root_cause_code']), 'en')} "
                    f"({item['count']} orders, {format_vnd(int(item['open_exposure_vnd']))})"
                    for item in by_root_cause[:3]
                ]
                answer = (
                    f"{prefix}Merchant {merchant_id} has {total_anomalies} anomalous transactions{scope_desc} "
                    f"out of {total_orders} orders (excluding matched orders and {in_transit_excluded} in-transit orders), "
                    f"with net open exposure of {format_vnd(total_exposure)}."
                )
                if priority_bits:
                    answer += f" By priority: {'; '.join(priority_bits)}."
                if top_rc_bits:
                    answer += f" Top root causes: {', '.join(top_rc_bits)}."
        else:
            if total_anomalies == 0:
                answer = (
                    f"{prefix}Cửa hàng {merchant_id} hiện ghi nhận 0 giao dịch bất thường{scope_desc} "
                    f"trong tổng số {total_orders} đơn (đã loại trừ đơn khớp và "
                    f"{in_transit_excluded} đơn đang trong hạn quyết toán)."
                )
            else:
                priority_bits = [
                    f"{prio}: {info['count']} đơn ({format_vnd(int(info['open_exposure_vnd']))})"
                    for prio, info in by_priority.items()
                ]
                top_rc_bits = [
                    f"{_rc_label(str(item['root_cause_code']), 'vi')} "
                    f"({item['count']} đơn, {format_vnd(int(item['open_exposure_vnd']))})"
                    for item in by_root_cause[:3]
                ]
                answer = (
                    f"{prefix}Cửa hàng {merchant_id} có {total_anomalies} giao dịch bất thường{scope_desc} "
                    f"trên tổng {total_orders} đơn (không tính đơn khớp và {in_transit_excluded} đơn đang trong hạn quyết toán), "
                    f"tổng sai lệch mở ròng {format_vnd(total_exposure)}."
                )
                if priority_bits:
                    answer += f" Phân theo ưu tiên: {'; '.join(priority_bits)}."
                if top_rc_bits:
                    answer += f" Nguyên nhân nổi bật: {', '.join(top_rc_bits)}."

        filter_params: dict[str, Any] = {
            "screen_id": "SC-2",
            "merchant_id": merchant_id,
            "only_anomalies": True,
        }
        if channel_code:
            filter_params["channel_code"] = channel_code
        if root_cause_code:
            filter_params["root_cause_code"] = root_cause_code
        if priority:
            filter_params["priority"] = priority
        if approval_status:
            filter_params["approval_status"] = approval_status

        filter_label_parts = ["Anomalies only" if loc == "en" else "Chỉ đơn bất thường"]
        if priority:
            filter_label_parts.append(priority)
        if channel_code:
            filter_label_parts.append(channel_code)
        if root_cause_code:
            filter_label_parts.append(_rc_label(root_cause_code, loc))
        if approval_status:
            filter_label_parts.append(_approval_label(approval_status, loc))

        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="apply_filter",
                    label=(
                        f"Filter orders: {' · '.join(filter_label_parts)}"
                        if loc == "en"
                        else f"Lọc đơn: {' · '.join(filter_label_parts)}"
                    ),
                    params=filter_params,
                ),
            ]
        )

        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=mask_output_text(answer, allowlist=[merchant_id]),
            facts={
                "merchant_id": merchant_id,
                "total_orders": total_orders,
                "total_anomalies": total_anomalies,
                "in_transit_excluded": in_transit_excluded,
                "total_open_exposure_vnd": total_exposure,
                "total_abs_exposure_vnd": int(summary["total_abs_exposure_vnd"]),
                "overpaid_count": int(summary["overpaid_count"]),
                "underpaid_count": int(summary["underpaid_count"]),
                "by_priority": by_priority,
                "by_root_cause": by_root_cause,
                "by_channel": summary["by_channel"],
            },
            filters_used={
                k: v
                for k, v in {
                    "merchant_id": merchant_id,
                    "channel_code": channel_code,
                    "root_cause_code": root_cause_code,
                    "priority": priority,
                    "approval_status": approval_status,
                    "only_anomalies": True,
                    "period_from": p_from,
                    "period_to": p_to,
                }.items()
                if v is not None
            },
            ui_actions=ui_actions,
            data_version={
                "as_of_date": _resolve_as_of_date(ctx, summary),
                "rule_version": str(summary.get("rule_version") or "b1-v1"),
            },
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model="deterministic-fast-path",
            fallback_used=False,
        )

    def _handle_period_metrics(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        p_from, p_to = _extract_period(ctx)
        if (not p_from or not p_to) and _has_period_attempt(ctx):
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    f"{prefix}Invalid date range provided. Please specify valid calendar dates with start date <= end date."
                    if loc == "en"
                    else f"{prefix}Khoảng thời gian không hợp lệ (ngày không tồn tại hoặc ngày bắt đầu lớn hơn ngày kết thúc). Vui lòng nhập lại."
                ),
                filters_used={"merchant_id": merchant_id},
                data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )
        channel = ctx.target_context.channel_code if ctx.target_context else None
        metrics = self._tools.get_period_metrics(
            merchant_id, period_from=p_from, period_to=p_to, channel_code=channel
        )
        if metrics is None:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=(
                    f"{prefix}No aggregate metrics are available for merchant {merchant_id} in the requested scope."
                    if loc == "en"
                    else f"{prefix}Chưa có số liệu tổng hợp cho cửa hàng {merchant_id} trong phạm vi truy vấn."
                ),
                filters_used={"merchant_id": merchant_id, "period_from": p_from, "period_to": p_to},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )
        target_screen = "SC-7" if ctx.actor_role == "rm_vpbank" else "SC-1"
        if loc == "en":
            answer = (
                f"{prefix}Overview for merchant {merchant_id}: {metrics.total_orders} orders, "
                f"GMV {format_vnd(metrics.gmv_vnd)}, match rate {metrics.match_rate * 100:.1f}%, "
                f"in-transit {format_vnd(metrics.in_transit_vnd)}, "
                f"open exposure {format_vnd(metrics.open_exposure_vnd)} ({metrics.open_discrepancies} discrepant orders)."
            )
            nav_label = (
                "Open RM Cashflow View (SC-7)"
                if target_screen == "SC-7"
                else "Open Cashflow Overview (SC-1)"
            )
        else:
            answer = (
                f"{prefix}Tổng quan cửa hàng {merchant_id}: {metrics.total_orders} đơn, "
                f"GMV {format_vnd(metrics.gmv_vnd)}, tỷ lệ khớp {metrics.match_rate * 100:.1f}%, "
                f"tiền đang về {format_vnd(metrics.in_transit_vnd)}, "
                f"sai lệch mở {format_vnd(metrics.open_exposure_vnd)} ({metrics.open_discrepancies} đơn lệch)."
            )
            nav_label = (
                "Mở góc nhìn dòng tiền RM (SC-7)"
                if target_screen == "SC-7"
                else "Mở Tổng quan dòng tiền (SC-1)"
            )

        ui_actions = self._safe_actions(
            [
                UiAction(
                    type="navigate",
                    label=nav_label,
                    params={"screen_id": target_screen, "merchant_id": merchant_id},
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
            data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=1, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model="deterministic-fast-path",
        )

    def _handle_order_explain(
        self,
        ctx: AssistantQueryContext,
        events: list[ProgressEvent],
        prefix: str,
        t0: float,
        loc: Locale,
    ) -> AssistantResponse:
        disclaimer = _disclaimer(loc)
        merchant_id = ctx.page_context.merchant_id
        order_id = _resolve_target_order_id(ctx)
        if not order_id:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_clarification",
                answer=(
                    "Which order ID are you asking about? Please provide an order ID (e.g. ORD-00373) or open Order Detail."
                    if loc == "en"
                    else "Bạn đang hỏi về mã đơn hàng nào? Hãy nêu mã đơn (vd. ORD-00373) hoặc mở trang Chi tiết đơn."
                ),
                filters_used={"merchant_id": merchant_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        order = self._tools.get_order_context(merchant_id, order_id)
        if order is None:
            return AssistantResponse(
                thread_id=ctx.thread_id,
                status="needs_review",
                answer=(
                    f"Order {order_id} was not found in merchant {merchant_id}."
                    if loc == "en"
                    else f"Không tìm thấy đơn {order_id} trong phạm vi cửa hàng {merchant_id}."
                ),
                filters_used={"merchant_id": merchant_id, "order_id": order_id},
                progress_events=tuple(events),
                disclaimer=disclaimer,
                model="deterministic-fast-path",
            )

        exp = self._order_advisor.explain_order(order)
        ev_ids = tuple(ev.record_id for ev in order.evidence)
        actions = [
            UiAction(
                type="open_order",
                label=f"Open order detail {order_id}" if loc == "en" else f"Mở chi tiết đơn {order_id}",
                params={"screen_id": "SC-3", "merchant_id": merchant_id, "order_id": order_id},
            )
        ]
        if ev_ids:
            actions.append(
                UiAction(
                    type="highlight_evidence",
                    label="Inspect reconciliation evidence" if loc == "en" else "Xem chứng từ đối soát",
                    params={"order_id": order_id, "evidence_ids": list(ev_ids[:6])},
                )
            )

        rc_en = _rc_label(order.root_cause_code, "en")
        approval_note_en = (
            f"Approval level {order.approval_level} is required before execution."
            if order.approval_level > 0
            else "No approval action is required."
        )
        fallback_en = (
            f"{prefix}Order {order.order_id} ({order.channel_code}) is classified as '{rc_en}' "
            f"with open exposure {format_vnd(order.open_exposure_vnd)}. "
            f"Next step: inspect linked evidence records and submit for human review. {approval_note_en}"
        )
        fallback_vi = (
            f"{prefix}Đơn {order.order_id} ({order.channel_code}) có nguyên nhân '{_rc_label(order.root_cause_code, 'vi')}' "
            f"với sai lệch mở {format_vnd(order.open_exposure_vnd)}. "
            "Bước tiếp theo: kiểm tra chứng từ đối soát và trình người phụ trách phê duyệt."
        )

        raw_answer = (
            fallback_en
            if loc == "en"
            else f"{prefix}{exp.what_happened} {exp.why} Bước tiếp theo: {exp.next_step}"
        )
        final_answer, fb_used = self._finalize_answer(
            raw_answer,
            locale=loc,
            fallback_answer=fallback_en if loc == "en" else fallback_vi,
            allowlist=(merchant_id, order_id, *ev_ids),
            approval_level=order.approval_level,
            fallback_used=exp.fallback_used,
        )
        return AssistantResponse(
            thread_id=ctx.thread_id,
            status="answered",
            answer=final_answer,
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
            data_version={"as_of_date": _resolve_as_of_date(ctx), "rule_version": "b1-v1"},
            progress_events=tuple(events),
            telemetry=HarnessTelemetry(tool_calls=2, elapsed_ms=int((time.monotonic() - t0) * 1000)),
            disclaimer=disclaimer,
            model=exp.model,
            fallback_used=fb_used,
        )
