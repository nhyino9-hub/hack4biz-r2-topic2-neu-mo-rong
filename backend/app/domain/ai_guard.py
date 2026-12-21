from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Mapping, Sequence

from app.domain.root_causes import ROOT_CAUSE_META

WHITELIST_FIELDS: tuple[str, ...] = (
    "order_id",
    "merchant_id",
    "channel_code",
    "root_cause_code",
    "open_exposure_vnd",
    "changes_books",
    "approval_level",
    "consent_granted",
)
ALLOWED_PAYLOAD_FIELDS = WHITELIST_FIELDS

BAN_PII_FIELDS = frozenset(
    {
        "customer_name",
        "customer_phone",
        "payer_name",
        "phone",
        "phone_number",
        "email",
        "address",
        "bank_account",
        "bank_account_number",
        "account_number",
        "note",
        "notes",
        "reason",
        "evidence",
        "raw_row",
    }
)

DRAFT_TYPES = frozenset({"claim", "refund", "journal"})

_ORDER_CODE_RE = re.compile(
    r"(?<![A-Za-z0-9])ORD-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*(?![A-Za-z0-9])"
)
_MERCHANT_CODE_RE = re.compile(
    r"(?<![A-Za-z0-9])MCH-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*(?![A-Za-z0-9])"
)
_ROOT_CAUSE_RE = re.compile(
    r"(?<![A-Za-z0-9_])[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+(?![A-Za-z0-9_])"
)
_NUMERIC_DATE_RES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("ymd", re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)")),
    ("ymd", re.compile(r"(?<!\d)(\d{4})/(\d{1,2})/(\d{1,2})(?!\d)")),
    ("dmy", re.compile(r"(?<!\d)(\d{1,2})/(\d{1,2})/(\d{4})(?!\d)")),
    ("dmy", re.compile(r"(?<!\d)(\d{1,2})-(\d{1,2})-(\d{4})(?!\d)")),
    ("dmy", re.compile(r"(?<!\d)(\d{1,2})\.(\d{1,2})\.(\d{4})(?!\d)")),
)
_NUMBER_RE = re.compile(
    r"(?<![A-Za-z0-9_])([+\-−]?)(\d{1,3}(?:[.,]\d{3})+|\d+(?:[.,]\d+)?)(?![A-Za-z0-9_])"
)
_THOUSANDS_RE = re.compile(r"\d{1,3}(?:[.,]\d{3})+")


def build_ai_payload(
    order: Mapping[str, object],
    draft_type: str | None = None,
) -> dict[str, object]:
    missing = [key for key in WHITELIST_FIELDS if key not in order]
    if missing:
        raise ValueError(f"missing whitelist fields: {', '.join(missing)}")
    payload: dict[str, object] = {key: order[key] for key in WHITELIST_FIELDS}
    for key in ("order_id", "merchant_id", "channel_code", "root_cause_code"):
        if not isinstance(payload[key], str):
            raise ValueError(f"{key} must be a string")
    exposure = payload["open_exposure_vnd"]
    if isinstance(exposure, bool) or not isinstance(exposure, int):
        raise ValueError("open_exposure_vnd must be an int")
    if not isinstance(payload["changes_books"], bool):
        raise ValueError("changes_books must be a bool")
    approval = payload["approval_level"]
    if isinstance(approval, bool) or not isinstance(approval, int) or approval not in (0, 1, 2):
        raise ValueError("approval_level must be 0, 1 or 2")
    if not isinstance(payload["consent_granted"], bool):
        raise ValueError("consent_granted must be a bool")

    selected_draft_type = draft_type
    if selected_draft_type is None and order.get("draft_type") is not None:
        candidate = order.get("draft_type")
        if isinstance(candidate, str):
            selected_draft_type = candidate
    if selected_draft_type is not None:
        if selected_draft_type not in DRAFT_TYPES:
            raise ValueError(f"invalid draft_type: {selected_draft_type}")
        payload["draft_type"] = selected_draft_type
    return payload


build_whitelist_payload = build_ai_payload


def _parse_date(value: object) -> date | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()
    if not text:
        return None
    try:
        return date.fromisoformat(text[:10])
    except ValueError:
        pass
    for order in ("dmy", "ymd"):
        parts = re.split(r"[/.-]", text)
        if len(parts) != 3:
            continue
        try:
            if order == "ymd":
                return date(int(parts[0]), int(parts[1]), int(parts[2]))
            return date(int(parts[2]), int(parts[1]), int(parts[0]))
        except ValueError:
            continue
    return None


def _collect_vnd(node: object, out: set[int]) -> None:
    if isinstance(node, Mapping):
        for key, value in node.items():
            if (
                isinstance(key, str)
                and key.endswith("_vnd")
                and isinstance(value, int)
                and not isinstance(value, bool)
            ):
                out.add(abs(value))
            elif isinstance(value, (Mapping, list, tuple)):
                _collect_vnd(value, out)
    elif isinstance(node, (list, tuple)):
        for value in node:
            _collect_vnd(value, out)


@dataclass(frozen=True)
class AiGuardContext:
    order_id: str
    merchant_id: str
    channel_code: str
    root_cause_code: str
    open_exposure_vnd: int
    approval_level: int
    changes_books: bool = False
    consent_granted: bool = True
    expected_payout_date: date | None = None
    allowed_amounts_vnd: tuple[int, ...] = ()
    allowed_dates: tuple[date, ...] = ()


def context_from_order(
    order: Mapping[str, object],
    *,
    expected_payout_date: date | str | None = None,
    allowed_amounts_vnd: Sequence[int] = (),
    allowed_dates: Sequence[date] = (),
) -> AiGuardContext:
    exposure_raw = order.get("open_exposure_vnd")
    exposure = int(exposure_raw) if isinstance(exposure_raw, int) and not isinstance(exposure_raw, bool) else 0
    approval_raw = order.get("approval_level")
    approval = int(approval_raw) if isinstance(approval_raw, int) and not isinstance(approval_raw, bool) else 0
    amounts: set[int] = {abs(exposure)}
    _collect_vnd(order, amounts)
    for value in allowed_amounts_vnd:
        amounts.add(abs(int(value)))
    date_value = expected_payout_date
    if date_value is None:
        date_value = order.get("expected_payout_date") or order.get("payout_date")  # type: ignore[assignment]
    parsed_date = _parse_date(date_value)
    return AiGuardContext(
        order_id=str(order.get("order_id") or ""),
        merchant_id=str(order.get("merchant_id") or ""),
        channel_code=str(order.get("channel_code") or ""),
        root_cause_code=str(order.get("root_cause_code") or ""),
        open_exposure_vnd=exposure,
        approval_level=approval,
        changes_books=bool(order.get("changes_books", False)),
        consent_granted=bool(order.get("consent_granted", False)),
        expected_payout_date=parsed_date,
        allowed_amounts_vnd=tuple(sorted(amounts)),
        allowed_dates=tuple(allowed_dates),
    )


@dataclass(frozen=True)
class AiGuardResult:
    ok: bool
    reasons: tuple[str, ...]

    @property
    def accepted(self) -> bool:
        return self.ok

    def __bool__(self) -> bool:
        return self.ok


def _blank(text: str, start: int, end: int) -> str:
    return text[:start] + " " * (end - start) + text[end:]


def _add_reason(reasons: list[str], reason: str) -> None:
    if reason not in reasons:
        reasons.append(reason)


def _code_is_expected(token: str, expected: str) -> bool:
    return bool(expected) and token.upper() == expected.strip().upper()


def _parse_number_body(body: str) -> Decimal | None:
    if _THOUSANDS_RE.fullmatch(body):
        try:
            return Decimal(body.replace(".", "").replace(",", ""))
        except InvalidOperation:
            return None
    try:
        return Decimal(body.replace(",", "."))
    except InvalidOperation:
        return None


def _parse_numeric_date(kind: str, match: re.Match[str]) -> date | None:
    try:
        if kind == "ymd":
            return date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
        return date(int(match.group(3)), int(match.group(2)), int(match.group(1)))
    except ValueError:
        return None


def validate_ai_text(
    text: str,
    context: Mapping[str, object] | AiGuardContext,
    *,
    expected_payout_date: date | str | None = None,
) -> AiGuardResult:
    if not isinstance(context, AiGuardContext):
        context = context_from_order(context, expected_payout_date=expected_payout_date)
    reasons: list[str] = []
    working = text

    for regex, expected, label in (
        (_ORDER_CODE_RE, context.order_id, "order"),
        (_MERCHANT_CODE_RE, context.merchant_id, "merchant"),
    ):
        matches = list(regex.finditer(working))
        for match in reversed(matches):
            token = match.group(0)
            if not _code_is_expected(token, expected):
                _add_reason(reasons, f"unexpected_{label}_code:{token}")
            working = _blank(working, match.start(), match.end())

    root_matches = list(_ROOT_CAUSE_RE.finditer(working))
    for match in reversed(root_matches):
        token = match.group(0)
        if not (
            _code_is_expected(token, context.root_cause_code)
            or _code_is_expected(token, context.channel_code)
        ):
            _add_reason(reasons, f"unexpected_root_cause_code:{token}")
        working = _blank(working, match.start(), match.end())
    for code in ROOT_CAUSE_META:
        if "_" in code or not code:
            continue
        for match in reversed(list(re.finditer(rf"(?<![A-Za-z0-9_]){re.escape(code)}(?![A-Za-z0-9_])", working))):
            if not _code_is_expected(code, context.root_cause_code):
                _add_reason(reasons, f"unexpected_root_cause_code:{code}")
            working = _blank(working, match.start(), match.end())

    allowed_dates: set[date] = set(context.allowed_dates)
    if context.expected_payout_date is not None:
        allowed_dates.add(context.expected_payout_date)
    date_hits: list[tuple[int, int, str, re.Match[str]]] = []
    for kind, regex in _NUMERIC_DATE_RES:
        for match in regex.finditer(working):
            date_hits.append((match.start(), match.end(), kind, match))
    date_hits.sort(key=lambda item: (item[0], -(item[1] - item[0])))
    last_end = -1
    for start, end, kind, match in date_hits:
        if start < last_end:
            continue
        last_end = end
        raw = match.group(0)
        parsed = _parse_numeric_date(kind, match)
        if parsed is None or parsed not in allowed_dates:
            _add_reason(reasons, f"unexpected_date:{raw}")
        working = _blank(working, start, end)

    allowed_numbers: set[Decimal] = set()
    for amount in (*context.allowed_amounts_vnd, context.open_exposure_vnd, context.approval_level):
        allowed_numbers.add(Decimal(abs(int(amount))))

    for match in _NUMBER_RE.finditer(working):
        raw = match.group(0)
        body = match.group(2)
        parsed = _parse_number_body(body)
        if parsed is None or abs(parsed) not in allowed_numbers:
            _add_reason(reasons, f"unexpected_number:{raw}")

    return AiGuardResult(ok=not reasons, reasons=tuple(reasons))


def validate_ai_text_reasons(
    text: str,
    context: Mapping[str, object] | AiGuardContext,
    *,
    expected_payout_date: date | str | None = None,
) -> list[str]:
    return list(validate_ai_text(text, context, expected_payout_date=expected_payout_date).reasons)


validate_ai_output = validate_ai_text
