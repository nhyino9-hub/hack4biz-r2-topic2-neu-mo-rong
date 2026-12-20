"""Deterministic code guardrails (<5ms) for Consent, VND integrity, R4, CS3a, and UI actions."""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass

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
VND_AMOUNT_RE = re.compile(r"(?<!\d)(\d{1,3}(?:[.,]\d{3})+|\d+)\s*(?:₫|đ|vnđ|vnd)\b", re.IGNORECASE)
LEVEL_ZERO_RE = re.compile(
    r"\b(?:0\s*cấp|cấp\s*0|level\s*0|0\s*levels?|zero\s+approval\s+levels?)\b",
    re.IGNORECASE,
)
NULL_VND_RE = re.compile(r"\b(?:None|null)\s*(?:₫|đ|vnd)\b", re.IGNORECASE)
_VI_DIACRITICS_RE = re.compile(
    r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]",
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


def extract_vnd_integers(text: str) -> set[int]:
    """Extract integer VND amounts mentioned in Vietnamese text."""
    found: set[int] = set()
    for match in VND_AMOUNT_RE.finditer(text):
        raw = match.group(1).replace(".", "").replace(",", "")
        if raw.isdigit():
            found.add(int(raw))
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
