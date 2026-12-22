"""Deterministic code guardrails (<5ms) for Consent, VND integrity, R4, CS3a, and UI actions."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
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
    r"(?:(?<!\d)(-?\d{1,3}(?:[.,]\d{3})+|-?\d+)\s*(?:₫|(?:vnđ|vnd|đồng|dong|đ)(?![a-zA-ZÀ-ỹ0-9_]))"
    r"|\b(?:vnđ|vnd)\s+(-?\d{1,3}(?:[.,]\d{3})+|-?\d+)(?!\d))",
    re.IGNORECASE,
)
_JSON_VND_KEY_RE = re.compile(r'"[a-z0-9_]*_vnd"\s*:\s*(-?\d+)', re.IGNORECASE)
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


def extract_signed_vnd_integers(text: str) -> set[int]:
    """Extract signed integer VND amounts (supporting ₫, đ, đồng, VND suffix and prefix)."""
    found: set[int] = set()
    for match in VND_AMOUNT_RE.finditer(text or ""):
        token = match.group(1) if match.group(1) is not None else match.group(2)
        if not token:
            continue
        sign = -1 if token.startswith("-") else 1
        digits = token.lstrip("-").replace(".", "").replace(",", "")
        if digits.isdigit():
            found.add(sign * int(digits))
    return found


def extract_vnd_integers(text: str) -> set[int]:
    """Extract absolute integer VND amounts mentioned in Vietnamese/English text."""
    return {abs(v) for v in extract_signed_vnd_integers(text)}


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

    if allowed_vnd:
        unknown_vnd = sorted(v for v in extract_vnd_integers(combined) if v not in allowed_vnd)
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


def _is_monetary_column(col_name: str) -> bool:
    low = (col_name or "").strip().lower()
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


def validate_agent_grounding(
    answer: str,
    *,
    tool_outputs_text: str,
    tool_trace: Sequence[Mapping[str, Any]] | None = None,
    context_order_ids: Iterable[str] = (),
    context_dates: Iterable[str] = (),
    approval_level: int | None = None,
) -> GuardrailReport:
    """Verify every VND amount, order ID, and date in Agent output is grounded in tool outputs."""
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
