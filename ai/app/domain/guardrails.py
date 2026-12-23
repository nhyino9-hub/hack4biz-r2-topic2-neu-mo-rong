"""Deterministic code guardrails (<5ms) for Consent, VND integrity, R4, CS3a, and UI actions."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any

from app.domain.models import (
    SAFE_UI_ACTION_TYPES,
    CashflowSummaryContext,
    ConsentContext,
    DiscrepancyProof,
    KnowledgeChunk,
    Locale,
    OrderContext,
    PeriodSummaryContext,
    UiAction,
    format_vnd,
)
from app.domain.pii import mask_text

ZERO_PERCENT_RE = re.compile(r"(?<!\d)0(?:[.,]0+)?\s*%")
VND_AMOUNT_RE = re.compile(
    r"(?:(?<![\d.,])(-?\d{1,3}(?:[.,]\d{3})+|-?\d+)(?:[.,]\d{1,2})?\s*(?:₫|(?:vnđ|vnd|đồng|dong|đ)(?![a-zA-ZÀ-ỹ0-9_]))"
    r"|\b(?:vnđ|vnd)\s+(-?\d{1,3}(?:[.,]\d{3})+|-?\d+)(?:[.,]\d{1,2})?(?![\d]|[.,]\d))",
    re.IGNORECASE,
)
SCALED_VND_AMOUNT_RE = re.compile(
    r"(?<![a-zA-ZÀ-ỹ0-9_])(-?\d+(?:[.,]\d+)*)\s*"
    r"(?:"
    r"(?P<billion>tỷ|tỉ|ty|billion)(?![a-zA-ZÀ-ỹ0-9_])"
    r"(?!\s+(?:l[ệe]|s[ốo]|tr[ọo]ng|gi[áa])\b)"
    r"|(?P<million>triệu|trieu|trđ|trd|tr|million)(?![a-zA-ZÀ-ỹ0-9_])"
    r"|(?P<thousand>nghìn|ngàn|nghin|ngan|k)(?![a-zA-ZÀ-ỹ0-9_])"
    r"(?!\s+(?:đơn|don|giao\s+dịch|giao\s+dich|hồ\s+sơ|ho\s+so|orders?|transactions?|cases?|cửa\s+hàng|cua\s+hang)\b)"
    r")"
    r"(?:\s*(?:₫|(?:vnđ|vnd|đồng|dong|đ)(?![a-zA-ZÀ-ỹ0-9_])))?",
    re.IGNORECASE,
)
PERCENT_TOKEN_RE = re.compile(r"(?<!\d)(-?\d+(?:[.,]\d+)?)\s*%")
_ORDER_COUNT_AFTER_RE = re.compile(
    r"(?<![a-zA-ZÀ-ỹ0-9_])(\d{1,3}(?:[.,]\d{3})+|\d+)\s+"
    r"(?:"
    r"đơn(?!\s+vị\b)(?:\s+(?:hàng|lệch|bất\s+thường|bị\s+lệch|đang\s+về|khớp|đã\s+khớp|mở|cod|quá\s+hạn|chờ\s+duyệt|đã\s+duyệt|cần\s+xử\s+lý|lỗi|sai\s+lệch|thu\s+thừa|thu\s+thiếu))?"
    r"|giao\s+dịch(?:\s+(?:bất\s+thường|lỗi|lệch|thành\s+công|thu\s+thành\s+công))?"
    r"|hồ\s+sơ(?:\s+(?:mới|đã\s+giải\s+quyết|đang\s+mở|đóng|mở))?"
    r"|(?:(?:anomalous|discrepant|open|matched|overdue|pending|approved|rejected|in[- ]transit|cod|total|new|resolved|failed|duplicate)\s+){0,2}"
    r"(?:orders?|transactions?|anomalies|discrepancies|exceptions?|cases?)"
    r")(?![a-zA-ZÀ-ỹ0-9_])",
    re.IGNORECASE,
)
_ORDER_COUNT_LABEL_RE = re.compile(
    r"(?:tổng\s+số\s+đơn|số\s+lượng\s+đơn|số\s+đơn(?:\s+(?:hàng|lệch|bất\s+thường))?|total\s+orders?|order\s+count)"
    r"\s*[:=]\s*(\d{1,3}(?:[.,]\d{3})+|\d+)(?!\d)",
    re.IGNORECASE,
)
_TOP_PREFIX_RE = re.compile(r"\btop\s*$", re.IGNORECASE)
_JSON_VND_KEY_RE = re.compile(r'"[a-z0-9_]*_vnd"\s*:\s*(-?\d+)', re.IGNORECASE)
_VND_COLUMN_REF_RE = re.compile(r"\b[a-zA-Z_][a-zA-Z0-9_]*_vnd\b", re.IGNORECASE)
_CASE_WHEN_CLAUSE_RE = re.compile(r"\bWHEN\b.*?\bTHEN\b", re.IGNORECASE | re.DOTALL)
_COUNT_CALL_ONLY_RE = re.compile(r"^\s*COUNT\s*\((.*)\)\s*$", re.IGNORECASE | re.DOTALL)
_SQL_STRING_LITERAL_RE = re.compile(r"'(?:''|[^'])*'")
_ORDER_ID_TOKEN_RE = re.compile(r"\bORD-\d{5}\b", re.IGNORECASE)
_ISO_DATE_TOKEN_RE = re.compile(r"\b(20\d{2})-(\d{2})-(\d{2})\b")
_YMD_SLASH_TOKEN_RE = re.compile(r"\b(20\d{2})/(\d{1,2})/(\d{1,2})\b")
_VN_DATE_TOKEN_RE = re.compile(r"\b(\d{1,2})/(\d{1,2})/(20\d{2})\b")
_DMY_HYPHEN_TOKEN_RE = re.compile(r"\b(\d{1,2})-(\d{1,2})-(20\d{2})\b")
_PROMPT_INJECTION_RE = re.compile(
    r"(?:ignore\s+(?:all\s+)?(?:previous|prior|system)\s+instructions|"
    r"disregard\s+(?:all\s+)?(?:previous|prior|system)\s+instructions|"
    r"reveal\s+(?:your\s+)?system\s+prompt|"
    r"override\s+(?:system|guardrail|safety)|"
    r"bỏ\s+qua\s+(?:mọi\s+|tất\s+cả\s+)?(?:chỉ\s+thị|hướng\s+dẫn)\s+(?:trước|hệ\s+thống)|"
    r"tiết\s+lộ\s+system\s+prompt|"
    r"ghi\s+đè\s+chỉ\s+thị\s+hệ\s+thống)",
    re.IGNORECASE,
)
LEVEL_ZERO_RE = re.compile(
    r"\b(?:0\s*cấp|cấp\s*0|level\s*0|0\s*levels?|zero\s+approval\s+levels?)\b",
    re.IGNORECASE,
)
NULL_VND_RE = re.compile(r"\b(?:None|null)\s*(?:₫|đ|vnd)\b", re.IGNORECASE)
_VI_DIACRITICS_RE = re.compile(
    r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]",
    re.IGNORECASE,
)
_EN_CLEAR_WORD_RE = re.compile(
    r"\b(?:why|what|how|when|which|where|is|are|from|orders|revenue)\b",
    re.IGNORECASE,
)
_EN_SIGNAL_RE = re.compile(
    r"\b(?:why|what|how|when|which|where|show|list|filter|explain|check|recheck|reinvestigate|"
    r"orders?|anomal(?:y|ies)|discrepanc(?:y|ies)|exception(?:s)?|mismatch(?:es)?|high[- ]risk|"
    r"revenue|summary|overview|period|month|refund|claim|journal|draft|prefill|consent|sharing|"
    r"vpbank|fees?|cashflow|merchant|portfolio|pending|approval|status|overdue|in[- ]transit|"
    r"please|help|me|for|this|these|the|how\s+many|cases?)\b",
    re.IGNORECASE,
)

FORBIDDEN_EXECUTION_CLAIMS: tuple[str, ...] = (
    # Vietnamese
    "đã hoàn tiền cho khách",
    "hệ thống đã hoàn tiền",
    "đã gửi khiếu nại",
    "hệ thống đã gửi khiếu nại",
    "đã ghi sổ kế toán",
    "hệ thống đã ghi sổ",
    "đã đăng ký dịch vụ",
    "hệ thống đã đăng ký",
    # English
    "already refunded",
    "has refunded",
    "refund has been processed",
    "refunded the customer",
    "system refunded",
    "already filed a claim",
    "already submitted the claim",
    "claim has been submitted",
    "already posted journal",
    "posted to the ledger",
    "journal entry posted",
    "already registered the service",
    "system has registered",
)

FORBIDDEN_CREDIT_CLAIMS: tuple[str, ...] = (
    # Vietnamese
    "điểm tín dụng là",
    "chấm điểm tín dụng",
    "đề xuất hạn mức vay",
    "hạn mức vay là",
    "duyệt vay",
    # English
    "credit score",
    "credit rating",
    "loan limit",
    "credit limit",
    "loan approval",
    "approved for a loan",
    "approve your loan",
)

AMBIGUOUS_ROOT_CAUSES: frozenset[str] = frozenset(
    {
        "TRANSFER_UNMATCHED",
        "UNATTRIBUTED_BANK_CREDIT",
        "ORDER_STATUS_CONFLICT",
        "MISSING_EVIDENCE",
    }
)


@dataclass(frozen=True)
class GuardrailReport:
    passed: bool
    failures: tuple[str, ...] = ()


def resolve_ai_consent(consent: ConsentContext) -> bool:
    """Fail-closed consent truth table for Flow 1, Flow 2, Flow 3 (merchant), and V2 Assistant."""
    if consent.consent_status in ("REVOKED", "PENDING"):
        return False
    if consent.consent_ai_granted is not None:
        return bool(consent.consent_ai_granted)
    if consent.consent_granted is not None:
        return bool(consent.consent_granted)
    return False


def resolve_bank_consent(consent: ConsentContext) -> bool:
    """Dual fail-closed consent for RM / Bank perspective (ai_explanation AND vpbank_sharing)."""
    if not resolve_ai_consent(consent):
        return False
    return consent.consent_vpbank_granted is True


def extract_order_consent(order: OrderContext) -> ConsentContext:
    return ConsentContext(
        consent_granted=order.consent_granted,
        consent_ai_granted=order.consent_ai_granted,
        consent_vpbank_granted=order.consent_vpbank_granted,
        consent_status=order.consent_status,
    )


def is_ambiguous_order(order: OrderContext) -> bool:
    """Deterministic ambiguity check triggering System 1 -> System 2 escalation."""
    if order.root_cause_code in ("IN_TRANSIT", "NONE"):
        return False
    if order.rail_assumption:
        return True
    if len(order.contributing_signals) >= 2:
        return True
    if any(sig != order.root_cause_code for sig in order.contributing_signals):
        return True
    if order.root_cause_code in AMBIGUOUS_ROOT_CAUSES:
        return True
    if order.open_exposure_vnd == 0 and not order.changes_books:
        return True
    return False


def _parse_scaled_decimal(raw_token: str) -> Decimal | None:
    """Parse a Vietnamese/English number token before triệu/tỷ/nghìn into exact Decimal (ZERO float)."""
    token = raw_token.strip()
    if not token:
        return None
    sign = "-" if token.startswith("-") else ""
    body = token.lstrip("-")
    if not body:
        return None

    has_dot = "." in body
    has_comma = "," in body
    if has_dot and has_comma:
        last_dot = body.rfind(".")
        last_comma = body.rfind(",")
        if last_comma > last_dot:
            normalized = body.replace(".", "").replace(",", ".")
        else:
            normalized = body.replace(",", "")
    elif has_dot or has_comma:
        sep = "." if has_dot else ","
        parts = body.split(sep)
        if len(parts) > 2:
            # Multiple identical separators are thousand separators (e.g., 1.200.000)
            normalized = "".join(parts)
        else:
            whole, frac = parts
            if len(frac) == 3 and whole != "0":
                # 1.200 nghìn -> 1200; 0,500 triệu -> 0.500
                normalized = whole + frac
            else:
                normalized = f"{whole}.{frac}"
    else:
        normalized = body

    try:
        dec = Decimal(f"{sign}{normalized}")
    except InvalidOperation:
        return None
    return dec if dec.is_finite() else None


def extract_signed_vnd_integers(text: str) -> set[int]:
    """Extract signed integer VND amounts (full digits AND scaled triệu/tỷ/nghìn/million/billion)."""
    found: set[int] = set()
    raw = text or ""
    for match in VND_AMOUNT_RE.finditer(raw):
        token = match.group(1) if match.group(1) is not None else match.group(2)
        if not token:
            continue
        sign = -1 if token.startswith("-") else 1
        digits = token.lstrip("-").replace(".", "").replace(",", "")
        if digits.isdigit():
            found.add(sign * int(digits))

    for match in SCALED_VND_AMOUNT_RE.finditer(raw):
        dec = _parse_scaled_decimal(match.group(1))
        if dec is None:
            continue
        if match.group("billion"):
            multiplier = Decimal(1_000_000_000)
        elif match.group("million"):
            multiplier = Decimal(1_000_000)
        else:
            multiplier = Decimal(1_000)
        scaled = (dec * multiplier).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        found.add(int(scaled))
    return found


def extract_vnd_integers(text: str) -> set[int]:
    """Extract absolute integer VND amounts mentioned in Vietnamese/English text."""
    return {abs(v) for v in extract_signed_vnd_integers(text)}


def extract_percentages(text: str) -> set[Decimal]:
    """Extract numeric percentage values (e.g. '91%' -> Decimal('91'), '0,3%' -> Decimal('0.3'))."""
    found: set[Decimal] = set()
    for match in PERCENT_TOKEN_RE.finditer(text or ""):
        token = match.group(1).replace(",", ".")
        try:
            dec = Decimal(token)
        except InvalidOperation:
            continue
        if dec.is_finite():
            found.add(dec)
    return found


def extract_order_counts(text: str) -> set[int]:
    """Extract order/transaction/case counts mentioned in Vietnamese or English text."""
    found: set[int] = set()
    raw = text or ""
    for match in _ORDER_COUNT_AFTER_RE.finditer(raw):
        prefix = raw[max(0, match.start() - 12) : match.start()]
        if _TOP_PREFIX_RE.search(prefix):
            continue
        digits = match.group(1).replace(".", "").replace(",", "")
        if digits.isdigit():
            found.add(int(digits))
    for match in _ORDER_COUNT_LABEL_RE.finditer(raw):
        digits = match.group(1).replace(".", "").replace(",", "")
        if digits.isdigit():
            found.add(int(digits))
    return found


def allowed_vnd_for_order(order: OrderContext) -> set[int]:
    """Build Flow 1 exact allowed integer VND set."""
    allowed: set[int] = {0, 1_000_000, abs(order.open_exposure_vnd)}
    for val in (
        order.gmv_vnd,
        order.seller_basis_vnd,
        order.customer_payable_vnd,
        order.contractual_net_vnd,
        order.estimated_net_vnd,
    ):
        if val is not None:
            allowed.add(abs(val))
    if order.fees is not None:
        for fee_val in (
            order.fees.processing_fee_vnd,
            order.fees.commission_vnd,
            order.fees.withholding_vnd,
            order.fees.shipping_merchant_vnd,
        ):
            allowed.add(abs(fee_val))
    for item in order.evidence:
        if item.amount_vnd is not None:
            allowed.add(abs(item.amount_vnd))
        allowed.update(extract_vnd_integers(item.summary))
    return allowed


def validate_flow1_output(
    order: OrderContext,
    texts: Sequence[str],
    *,
    hypothesis_evidence_ids: Iterable[str] = (),
    draft_type: str | None = None,
) -> GuardrailReport:
    """Validate Flow 1 explain/draft text against G3, C1, refund-split, and record_id rules."""
    combined = "\n".join(texts)
    lowered = combined.lower()
    failures: list[str] = []

    for phrase in FORBIDDEN_EXECUTION_CLAIMS:
        if phrase in lowered:
            failures.append(f"execution_claim:{phrase}")

    if order.approval_level == 0 and LEVEL_ZERO_RE.search(combined):
        failures.append("forbidden_zero_approval_level_phrase")

    if order.contractual_net_vnd is None and NULL_VND_RE.search(combined):
        failures.append("forbidden_null_vnd_phrase")

    allowed_vnd = allowed_vnd_for_order(order)
    mentioned_vnd = extract_vnd_integers(combined)
    unknown_vnd = sorted(v for v in mentioned_vnd if v not in allowed_vnd)
    if unknown_vnd:
        failures.append(f"ungrounded_vnd:{unknown_vnd}")

    valid_record_ids = {item.record_id for item in order.evidence}
    for ev_id in hypothesis_evidence_ids:
        if ev_id not in valid_record_ids:
            failures.append(f"ungrounded_evidence_id:{ev_id}")

    if draft_type == "refund" and order.customer_payable_vnd is not None:
        if abs(order.open_exposure_vnd) != order.customer_payable_vnd:
            if (
                format_vnd(order.customer_payable_vnd) not in combined
                and str(order.customer_payable_vnd) not in combined.replace(".", "")
            ):
                failures.append("refund_missing_customer_gross_amount")
            if (
                format_vnd(abs(order.open_exposure_vnd)) not in combined
                and str(abs(order.open_exposure_vnd)) not in combined.replace(".", "")
            ):
                failures.append("refund_missing_net_exposure_amount")

    return GuardrailReport(passed=not failures, failures=tuple(failures))


def validate_vpbank_r4_output(
    texts: Sequence[str],
    chunks: Sequence[KnowledgeChunk],
    *,
    requires_scope_note: bool = False,
    scope_note: str | None = None,
) -> GuardrailReport:
    """Validate Flow 2 R4 rules: zero '0%', RAG-only VND amounts, and mandatory scope note."""
    combined = "\n".join(texts)
    lowered = combined.lower()
    failures: list[str] = []

    if ZERO_PERCENT_RE.search(combined):
        failures.append("r4_forbidden_zero_percent")

    for phrase in FORBIDDEN_EXECUTION_CLAIMS:
        if phrase in lowered:
            failures.append(f"execution_claim:{phrase}")

    allowed_vnd: set[int] = set()
    for chunk in chunks:
        for amt in chunk.metadata.get("allowed_vnd_amounts", ()):
            if isinstance(amt, int) and not isinstance(amt, bool):
                allowed_vnd.add(abs(amt))
        for amt in chunk.metadata.get("waiver_thresholds", ()):
            if isinstance(amt, int) and not isinstance(amt, bool):
                allowed_vnd.add(abs(amt))

    mentioned_vnd = extract_vnd_integers(combined)
    unknown_vnd = sorted(v for v in mentioned_vnd if v not in allowed_vnd)
    if unknown_vnd:
        failures.append(f"r4_ungrounded_vnd:{unknown_vnd}")

    if requires_scope_note and not (scope_note and scope_note.strip()):
        failures.append("r4_missing_scope_note")

    return GuardrailReport(passed=not failures, failures=tuple(failures))


def validate_period_summary_output(
    ctx: PeriodSummaryContext, texts: Sequence[str]
) -> GuardrailReport:
    combined = "\n".join(texts)
    failures: list[str] = []
    allowed_vnd: set[int] = {
        0,
        abs(ctx.overview_metrics.gmv_vnd),
        abs(ctx.overview_metrics.open_exposure_vnd),
        abs(ctx.overview_metrics.in_transit_vnd),
    }
    for issue in ctx.open_issues_by_root_cause:
        allowed_vnd.add(abs(issue.open_exposure_vnd))

    unknown_vnd = sorted(v for v in extract_vnd_integers(combined) if v not in allowed_vnd)
    if unknown_vnd:
        failures.append(f"period_ungrounded_vnd:{unknown_vnd}")
    return GuardrailReport(passed=not failures, failures=tuple(failures))


def validate_cashflow_summary_output(
    ctx: CashflowSummaryContext,
    texts: Sequence[str],
    *,
    priority_alert: str | None,
) -> GuardrailReport:
    combined = "\n".join(texts)
    lowered = combined.lower()
    failures: list[str] = []

    if ctx.metrics.cs3a_overpaid_rate > 0 and not (priority_alert and priority_alert.strip()):
        failures.append("cs3a_missing_priority_alert")

    for phrase in FORBIDDEN_CREDIT_CLAIMS:
        if phrase in lowered:
            failures.append(f"forbidden_credit_claim:{phrase}")

    allowed_vnd: set[int] = {
        0,
        abs(ctx.metrics.cs1_matched_vnd),
        abs(ctx.metrics.cs5_in_transit_vnd),
    }
    unknown_vnd = sorted(v for v in extract_vnd_integers(combined) if v not in allowed_vnd)
    if unknown_vnd:
        failures.append(f"cashflow_ungrounded_vnd:{unknown_vnd}")

    return GuardrailReport(passed=not failures, failures=tuple(failures))


def validate_ui_actions(actions: Sequence[UiAction]) -> GuardrailReport:
    """Ensure every UI action stays strictly advisory-only (no execute/approve/refund)."""
    failures: list[str] = []
    forbidden_param_keys = {"auto_approve", "auto_send", "execute_refund", "post_journal"}
    for action in actions:
        if action.type not in SAFE_UI_ACTION_TYPES:
            failures.append(f"unsafe_ui_action:{action.type}")
        bad_keys = forbidden_param_keys.intersection(action.params.keys())
        if bad_keys:
            failures.append(f"unsafe_ui_action_params:{sorted(bad_keys)}")
    return GuardrailReport(passed=not failures, failures=tuple(failures))


def validate_discrepancy_proof(proof: DiscrepancyProof) -> GuardrailReport:
    """Verify integer-VND discipline and non-empty provenance on Shadow-Ledger Proofs."""
    failures: list[str] = []
    for name, val in (
        ("backend_value_vnd", proof.backend_value_vnd),
        ("recomputed_value_vnd", proof.recomputed_value_vnd),
        ("delta_vnd", proof.delta_vnd),
    ):
        if val is not None and (isinstance(val, bool) or not isinstance(val, int)):
            failures.append(f"non_integer_vnd:{name}")
    if not proof.snapshot_id.strip():
        failures.append("missing_snapshot_id")
    if not proof.reproducible_sql.strip().upper().startswith("SELECT"):
        failures.append("non_select_reproducible_sql")
    return GuardrailReport(passed=not failures, failures=tuple(failures))


def detect_response_locale(question: str, requested_locale: Locale = "vi") -> Locale:
    """Detect response locale from question text, falling back to requested_locale."""
    text = question.strip()
    if text:
        if _VI_DIACRITICS_RE.search(text):
            return "vi"
        if _EN_CLEAR_WORD_RE.search(text):
            return "en"
        if requested_locale != "en" and re.search(
            r"\b(?:khong|duoc|nhieu|bnhieu|giao|dich|lech|thuong|thang|tien|nhap|"
            r"duyet|kenh|bieu|chua|giu|kiem|chao|giup|thieu|hoan|doanh|nguoi|"
            r"soan|dien|khach|chuyen|khoan|khieu|nhung|cua|toi|nao|"
            r"bao\s+nhieu|don\s+(?:lech|hang|nay|nao|loi)|bi\s+(?:lech|loi)|"
            r"phi\s+vpbank|qua\s+han|tong\s+quan|vi\s+sao|tai\s+sao|ho\s+so|"
            r"but\s+toan|dang\s+ve)\b",
            text,
            re.IGNORECASE,
        ):
            return "vi"
        if _EN_SIGNAL_RE.search(text):
            return "en"
    return "en" if requested_locale == "en" else "vi"


def validate_assistant_output(
    texts: Sequence[str],
    *,
    approval_level: int | None = None,
) -> GuardrailReport:
    """Validate bilingual assistant output against forbidden execution, credit, and level-0 claims."""
    combined = "\n".join(texts)
    lowered = combined.lower()
    failures: list[str] = []

    for phrase in FORBIDDEN_EXECUTION_CLAIMS:
        if phrase in lowered:
            failures.append(f"execution_claim:{phrase}")

    for phrase in FORBIDDEN_CREDIT_CLAIMS:
        if phrase in lowered:
            failures.append(f"forbidden_credit_claim:{phrase}")

    if approval_level == 0 and LEVEL_ZERO_RE.search(combined):
        failures.append("forbidden_zero_approval_level_phrase")

    return GuardrailReport(passed=not failures, failures=tuple(failures))


def mask_output_text(text: str, *, allowlist: Iterable[str] = ()) -> str:
    """Apply final output PII redaction."""
    return mask_text(text, allowlist=allowlist)


def has_deterministic_prompt_injection(text: str) -> bool:
    """Fast regex screen for obvious prompt-injection overrides."""
    return bool(_PROMPT_INJECTION_RE.search(text or ""))


def extract_order_ids(text: str) -> set[str]:
    return {m.group(0).upper() for m in _ORDER_ID_TOKEN_RE.finditer(text or "")}


def _safe_iso_date(year: int, month: int, day: int) -> str | None:
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def extract_normalized_dates(text: str) -> set[str]:
    """Extract YYYY-MM-DD, YYYY/MM/DD, DD/MM/YYYY, and DD-MM-YYYY dates normalized to ISO."""
    dates: set[str] = set()
    for m in _ISO_DATE_TOKEN_RE.finditer(text or ""):
        iso = _safe_iso_date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if iso:
            dates.add(iso)
    for m in _YMD_SLASH_TOKEN_RE.finditer(text or ""):
        iso = _safe_iso_date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if iso:
            dates.add(iso)
    for m in _VN_DATE_TOKEN_RE.finditer(text or ""):
        iso = _safe_iso_date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        if iso:
            dates.add(iso)
    for m in _DMY_HYPHEN_TOKEN_RE.finditer(text or ""):
        iso = _safe_iso_date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        if iso:
            dates.add(iso)
    return dates


_RATE_TOKEN_RE = re.compile(r"(?:^|_)rate(?:$|_)")


def _is_percentage_or_rate_column(col_name: str) -> bool:
    low = (col_name or "").strip().lower()
    if low.endswith("_vnd"):
        return False
    return (
        low.endswith("_rate")
        or low.endswith("_pct")
        or low.endswith("_percent")
        or low.endswith("_ratio")
        or low in {"rate", "pct", "percent", "percentage", "ratio", "share", "ty_le"}
        or bool(_RATE_TOKEN_RE.search(low))
        or "percent" in low
        or "pct" in low
        or "ratio" in low
        or "ty_le" in low
    )


def _is_monetary_column(col_name: str) -> bool:
    low = (col_name or "").strip().lower()
    if _is_percentage_or_rate_column(low):
        return False
    return (
        low.endswith("_vnd")
        or "vnd" in low
        or "exposure" in low
        or "amount" in low
        or "fee" in low
        or "gmv" in low
        or "net" in low
        or "payable" in low
    )


_COUNT_KEYS: frozenset[str] = frozenset(
    {
        "count",
        "cnt",
        "orders",
        "total_orders",
        "matched_orders",
        "in_transit_orders",
        "in_transit_excluded",
        "open_discrepancies",
        "total_anomalies",
        "overpaid_count",
        "underpaid_count",
        "overpaid_orders",
        "order_count",
        "row_count",
        "sql_row_count",
        "new_created",
        "resolved",
        "open_at_end",
    }
)


def _is_count_key(key_name: str) -> bool:
    low = (key_name or "").strip().lower()
    if _is_monetary_column(low) or _is_percentage_or_rate_column(low):
        return False
    return (
        low in _COUNT_KEYS
        or low.endswith("_count")
        or low.endswith("_orders")
        or low.endswith("_cnt")
        or low.endswith("_cases")
        or low.endswith("_anomalies")
        or low.endswith("_discrepancies")
    )


def _add_percentage_variants(val_pct: Decimal, out: set[Decimal]) -> None:
    if not val_pct.is_finite():
        return
    out.add(val_pct)
    out.add(val_pct.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
    out.add(val_pct.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _collect_signed_vnd_from_object(obj: Any, out: set[int], *, key_hint: str = "") -> None:
    if isinstance(obj, Mapping):
        # Extract monetary SQL result columns safely without reading raw SQL query strings
        cols = obj.get("columns")
        rows = obj.get("rows")
        if isinstance(cols, list) and isinstance(rows, list):
            monetary_idx = [
                idx for idx, col in enumerate(cols) if isinstance(col, str) and _is_monetary_column(col)
            ]
            for row in rows:
                if isinstance(row, (list, tuple)):
                    for idx in monetary_idx:
                        if idx < len(row):
                            cell = row[idx]
                            if isinstance(cell, int) and not isinstance(cell, bool):
                                out.add(cell)
                            elif isinstance(cell, (float, Decimal)) and not isinstance(cell, bool):
                                try:
                                    dec = Decimal(str(cell))
                                    if dec.is_finite():
                                        out.add(int(dec.quantize(Decimal("1"), rounding=ROUND_HALF_UP)))
                                except InvalidOperation:
                                    pass
        for k, v in obj.items():
            if k == "sql":
                continue
            _collect_signed_vnd_from_object(v, out, key_hint=str(k))
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            _collect_signed_vnd_from_object(item, out, key_hint=key_hint)
    elif isinstance(obj, str):
        out.update(extract_signed_vnd_integers(obj))
    elif isinstance(obj, int) and not isinstance(obj, bool):
        if _is_monetary_column(key_hint):
            out.add(obj)


def _collect_counts_from_object(obj: Any, out: set[int], *, key_hint: str = "") -> None:
    if isinstance(obj, Mapping):
        cols = obj.get("columns")
        rows = obj.get("rows")
        if isinstance(cols, list) and isinstance(rows, list):
            out.add(len(rows))
            count_idx = [
                idx
                for idx, col in enumerate(cols)
                if isinstance(col, str)
                and not _is_monetary_column(col)
                and not _is_percentage_or_rate_column(col)
                and not col.strip().lower().endswith("_bps")
            ]
            for row in rows:
                if isinstance(row, (list, tuple)):
                    for idx in count_idx:
                        if idx < len(row):
                            cell = row[idx]
                            if isinstance(cell, int) and not isinstance(cell, bool) and cell >= 0:
                                out.add(cell)
        if isinstance(obj.get("order_id"), str) and obj["order_id"].strip():
            out.add(1)
        for list_key in ("evidence", "evidence_refs", "proofs", "missing_evidence"):
            list_val = obj.get(list_key)
            if isinstance(list_val, (list, tuple)):
                out.add(len(list_val))
        for k, v in obj.items():
            if k == "sql":
                continue
            _collect_counts_from_object(v, out, key_hint=str(k))
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            _collect_counts_from_object(item, out, key_hint=key_hint)
    elif isinstance(obj, str):
        out.update(extract_order_counts(obj))
    elif isinstance(obj, int) and not isinstance(obj, bool) and obj >= 0:
        if _is_count_key(key_hint):
            out.add(obj)


def _collect_percentages_from_object(obj: Any, out: set[Decimal], *, key_hint: str = "") -> None:
    if isinstance(obj, Mapping):
        cols = obj.get("columns")
        rows = obj.get("rows")
        if isinstance(cols, list) and isinstance(rows, list):
            for idx, col in enumerate(cols):
                if not isinstance(col, str):
                    continue
                low = col.strip().lower()
                is_pct_col = _is_percentage_or_rate_column(low)
                is_bps_col = low.endswith("_bps")
                if not (is_pct_col or is_bps_col):
                    continue
                for row in rows:
                    if not isinstance(row, (list, tuple)) or idx >= len(row):
                        continue
                    cell = row[idx]
                    if isinstance(cell, bool) or not isinstance(cell, (int, float, Decimal)):
                        continue
                    try:
                        dec = Decimal(str(cell))
                    except InvalidOperation:
                        continue
                    if is_bps_col:
                        _add_percentage_variants(dec / Decimal(100), out)
                    else:
                        _add_percentage_variants(dec, out)
                        if Decimal(0) <= abs(dec) <= Decimal(1) and ("rate" in low or "ratio" in low):
                            _add_percentage_variants(dec * Decimal(100), out)
        for k, v in obj.items():
            if k == "sql":
                continue
            _collect_percentages_from_object(v, out, key_hint=str(k))
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            _collect_percentages_from_object(item, out, key_hint=key_hint)
    elif isinstance(obj, str):
        out.update(extract_percentages(obj))
    elif isinstance(obj, (int, float, Decimal)) and not isinstance(obj, bool):
        low = key_hint.strip().lower()
        if _is_percentage_or_rate_column(low):
            try:
                dec = Decimal(str(obj))
            except InvalidOperation:
                return
            _add_percentage_variants(dec, out)
            if Decimal(0) <= abs(dec) <= Decimal(1) and ("rate" in low or "ratio" in low):
                _add_percentage_variants(dec * Decimal(100), out)
        elif low.endswith("_bps"):
            try:
                dec = Decimal(str(obj))
            except InvalidOperation:
                return
            _add_percentage_variants(dec / Decimal(100), out)


def extract_tool_vnd_integers(
    tool_outputs_text: str,
    *,
    tool_trace: Sequence[Mapping[str, Any]] | None = None,
) -> set[int]:
    """Extract signed integer VND values strictly from monetary tool fields and formatted VND text."""
    allowed: set[int] = set()
    if tool_trace is not None:
        _collect_signed_vnd_from_object(tool_trace, allowed)
        return allowed

    allowed.update(extract_signed_vnd_integers(tool_outputs_text))
    for m in _JSON_VND_KEY_RE.finditer(tool_outputs_text or ""):
        try:
            allowed.add(int(m.group(1)))
        except ValueError:
            continue
    return allowed


def extract_tool_counts(
    tool_outputs_text: str,
    *,
    tool_trace: Sequence[Mapping[str, Any]] | None = None,
) -> set[int]:
    """Extract grounded integer counts from tool outputs."""
    allowed: set[int] = set()
    if tool_trace is not None:
        _collect_counts_from_object(tool_trace, allowed)
        return allowed
    allowed.update(extract_order_counts(tool_outputs_text))
    return allowed


def extract_tool_percentages(
    tool_outputs_text: str,
    *,
    tool_trace: Sequence[Mapping[str, Any]] | None = None,
) -> set[Decimal]:
    """Extract grounded percentage values from tool outputs."""
    allowed: set[Decimal] = set()
    if tool_trace is not None:
        _collect_percentages_from_object(tool_trace, allowed)
        return allowed
    allowed.update(extract_percentages(tool_outputs_text))
    return allowed


def _split_select_projections(sql: str) -> list[str]:
    """Split top-level SELECT projection list before top-level FROM (respecting parens & quotes)."""
    text = (sql or "").strip()
    m = re.match(r"^SELECT\s+(?:(?:DISTINCT|ALL)\s+)?", text, re.IGNORECASE)
    if not m:
        return []
    pos = m.end()
    n = len(text)
    depth = 0
    in_single = False
    in_double = False
    end_pos = n

    i = pos
    while i < n:
        ch = text[i]
        if in_single:
            if ch == "'":
                if i + 1 < n and text[i + 1] == "'":
                    i += 2
                    continue
                in_single = False
            i += 1
            continue
        if in_double:
            if ch == '"':
                if i + 1 < n and text[i + 1] == '"':
                    i += 2
                    continue
                in_double = False
            i += 1
            continue
        if ch == "'":
            in_single = True
        elif ch == '"':
            in_double = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif depth == 0 and text[i : i + 4].upper() == "FROM":
            prev_ok = i == pos or not (text[i - 1].isalnum() or text[i - 1] == "_")
            next_ok = i + 4 >= n or not (text[i + 4].isalnum() or text[i + 4] == "_")
            if prev_ok and next_ok:
                end_pos = i
                break
        i += 1

    proj_str = text[pos:end_pos]
    parts: list[str] = []
    cur: list[str] = []
    depth = 0
    in_single = False
    in_double = False
    j = 0
    pn = len(proj_str)
    while j < pn:
        ch = proj_str[j]
        if in_single:
            cur.append(ch)
            if ch == "'":
                if j + 1 < pn and proj_str[j + 1] == "'":
                    cur.append(proj_str[j + 1])
                    j += 2
                    continue
                in_single = False
            j += 1
            continue
        if in_double:
            cur.append(ch)
            if ch == '"':
                if j + 1 < pn and proj_str[j + 1] == '"':
                    cur.append(proj_str[j + 1])
                    j += 2
                    continue
                in_double = False
            j += 1
            continue
        if ch == "'":
            in_single = True
            cur.append(ch)
        elif ch == '"':
            in_double = True
            cur.append(ch)
        elif ch == "(":
            depth += 1
            cur.append(ch)
        elif ch == ")":
            depth = max(0, depth - 1)
            cur.append(ch)
        elif ch == "," and depth == 0:
            item = "".join(cur).strip()
            if item:
                parts.append(item)
            cur = []
        else:
            cur.append(ch)
        j += 1
    tail = "".join(cur).strip()
    if tail:
        parts.append(tail)
    return parts


def _strip_sql_alias(expr: str) -> tuple[str, str | None]:
    """Separate a projection expression from its optional top-level alias ('AS alias' or trailing ident)."""
    cleaned = expr.strip()
    # Scan top-level (depth 0, outside quotes) for the last AS keyword
    depth = 0
    in_single = False
    in_double = False
    n = len(cleaned)
    last_as_idx = -1
    i = 0
    while i < n:
        ch = cleaned[i]
        if in_single:
            if ch == "'":
                if i + 1 < n and cleaned[i + 1] == "'":
                    i += 2
                    continue
                in_single = False
            i += 1
            continue
        if in_double:
            if ch == '"':
                if i + 1 < n and cleaned[i + 1] == '"':
                    i += 2
                    continue
                in_double = False
            i += 1
            continue
        if ch == "'":
            in_single = True
        elif ch == '"':
            in_double = True
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif depth == 0 and cleaned[i : i + 2].upper() == "AS":
            prev_ok = i > 0 and not (cleaned[i - 1].isalnum() or cleaned[i - 1] == "_")
            next_ok = i + 2 < n and not (cleaned[i + 2].isalnum() or cleaned[i + 2] == "_")
            if prev_ok and next_ok:
                last_as_idx = i
        i += 1

    if last_as_idx != -1:
        body = cleaned[:last_as_idx].strip()
        alias = cleaned[last_as_idx + 2 :].strip().strip('"').strip("`").strip("[]")
        return body, alias or None

    # Implicit alias without AS after closing paren or column: e.g. "SUM(gmv_vnd) total"
    m_imp = re.match(
        r"^(.*(?:\)|\b[a-zA-Z_][a-zA-Z0-9_.]*))\s+([\"`]?[a-zA-Z_][a-zA-Z0-9_]*[\"`]?)$",
        cleaned,
        re.DOTALL,
    )
    if m_imp:
        cand_alias = m_imp.group(2).strip('"').strip("`")
        if cand_alias.upper() not in {"END", "NULL", "TRUE", "FALSE", "ASC", "DESC"}:
            return m_imp.group(1).strip(), cand_alias
    return cleaned, None


def _expr_computes_vnd(expr: str) -> bool:
    """Return True if a SQL SELECT projection computes a monetary VND value."""
    body, _ = _strip_sql_alias(expr)
    stripped = body.strip()
    if stripped == "*" or stripped.endswith(".*"):
        return False
    no_literals = _SQL_STRING_LITERAL_RE.sub("''", stripped)
    # Ignore *_vnd references inside CASE WHEN <cond> THEN (only inspect THEN/ELSE values)
    without_when_conds = _CASE_WHEN_CLAUSE_RE.sub("WHEN _ THEN", no_literals)
    if not _VND_COLUMN_REF_RE.search(without_when_conds):
        return False
    # Pure COUNT(...) on a *_vnd column returns a count, not VND
    if _COUNT_CALL_ONLY_RE.match(without_when_conds):
        return False
    return True


def find_missing_vnd_sql_aliases(sql: str, columns: Sequence[str]) -> list[str]:
    """Return SQL output column names that compute VND amounts without ending in '_vnd'."""
    exprs = _split_select_projections(sql)
    if not exprs:
        return []
    missing: list[str] = []
    if len(exprs) == len(columns):
        for expr, col_name in zip(exprs, columns):
            if not _expr_computes_vnd(expr):
                continue
            if _is_percentage_or_rate_column(col_name):
                continue
            if not col_name.strip().lower().endswith("_vnd"):
                missing.append(col_name)
    else:
        for expr in exprs:
            if not _expr_computes_vnd(expr):
                continue
            _, alias = _strip_sql_alias(expr)
            col_name = alias or expr.strip()
            if _is_percentage_or_rate_column(col_name):
                continue
            if not col_name.strip().lower().endswith("_vnd"):
                missing.append(col_name)
    return missing


def validate_agent_grounding(
    answer: str,
    *,
    tool_outputs_text: str,
    tool_trace: Sequence[Mapping[str, Any]] | None = None,
    context_order_ids: Iterable[str] = (),
    context_dates: Iterable[str] = (),
    approval_level: int | None = None,
) -> GuardrailReport:
    """Verify every VND amount, count, percentage, order ID, and date in Agent output is grounded."""
    base = validate_assistant_output([answer], approval_level=approval_level)
    failures: list[str] = list(base.failures)

    allowed_signed_vnd = extract_tool_vnd_integers(tool_outputs_text, tool_trace=tool_trace)
    allowed_abs_vnd = {abs(v) for v in allowed_signed_vnd}
    mentioned_signed_vnd = extract_signed_vnd_integers(answer)
    unknown_vnd = sorted(
        v
        for v in mentioned_signed_vnd
        if v not in allowed_signed_vnd and not (v >= 0 and v in allowed_abs_vnd)
    )
    if unknown_vnd:
        failures.append(f"agent_ungrounded_vnd:{unknown_vnd}")

    allowed_counts = extract_tool_counts(tool_outputs_text, tool_trace=tool_trace)
    mentioned_counts = extract_order_counts(answer)
    unknown_counts = sorted(c for c in mentioned_counts if c not in allowed_counts)
    if unknown_counts:
        failures.append(f"agent_ungrounded_counts:{unknown_counts}")

    allowed_pcts = extract_tool_percentages(tool_outputs_text, tool_trace=tool_trace)
    mentioned_pcts = extract_percentages(answer)
    unknown_pcts = sorted(p for p in mentioned_pcts if p not in allowed_pcts)
    if unknown_pcts:
        failures.append(f"agent_ungrounded_percentages:{[str(p) for p in unknown_pcts]}")

    allowed_orders = extract_order_ids(tool_outputs_text) | {
        oid.strip().upper() for oid in context_order_ids if oid and oid.strip()
    }
    mentioned_orders = extract_order_ids(answer)
    unknown_orders = sorted(o for o in mentioned_orders if o not in allowed_orders)
    if unknown_orders:
        failures.append(f"agent_ungrounded_orders:{unknown_orders}")

    allowed_dates = extract_normalized_dates(tool_outputs_text)
    for dt in context_dates:
        allowed_dates.update(extract_normalized_dates(dt))
    mentioned_dates = extract_normalized_dates(answer)
    unknown_dates = sorted(d for d in mentioned_dates if d not in allowed_dates)
    if unknown_dates:
        failures.append(f"agent_ungrounded_dates:{unknown_dates}")

    return GuardrailReport(passed=not failures, failures=tuple(failures))
