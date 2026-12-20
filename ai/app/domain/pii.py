"""Two-layer PII masking and prompt tag escaping utilities (pure domain, ZERO I/O)."""

from __future__ import annotations

import re
from collections.abc import Iterable

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_VN_MOBILE_RE = re.compile(r"(?<!\d)(?:\+?84|0)(?:3|5|7|8|9)\d{8}(?!\d)")
_VN_LANDLINE_RE = re.compile(r"(?<!\d)(?:\+?84|0)2\d{8,9}(?!\d)")
_LABELLED_ACCOUNT_RE = re.compile(
    r"(?i)(\b(?:stk|số\s*tk|tài\s*khoản|tk|account(?:\s*no)?)\s*[:#-]?\s*)"
    r"([0-9][0-9\s-]{6,18}[0-9])"
)
_LONG_DIGITS_RE = re.compile(r"(?<!\d)(\d{10,19})(?!\d)")
_CLOSE_TAG_RE = re.compile(r"</\s*reconciliation_data\s*>", re.IGNORECASE)
_OPEN_TAG_RE = re.compile(r"<\s*reconciliation_data\s*>", re.IGNORECASE)


def _mask_digits(raw: str) -> str:
    digits = re.sub(r"\D", "", raw)
    if len(digits) <= 4:
        return "*" * len(digits)
    return f"{digits[:2]}{'*' * (len(digits) - 4)}{digits[-2:]}"


def _mask_email(match: re.Match[str]) -> str:
    email = match.group(0)
    local, _, domain = email.partition("@")
    prefix = local[:2] if len(local) >= 2 else local[:1]
    return f"{prefix}***@{domain}"


def mask_text(text: str, *, allowlist: Iterable[str] = ()) -> str:
    """Mask phones, bank account numbers, and emails while preserving allowlisted IDs."""
    if not text:
        return text

    allowed = {token.strip() for token in allowlist if token and token.strip()}
    placeholders: dict[str, str] = {}
    working = text

    for idx, token in enumerate(sorted(allowed, key=len, reverse=True)):
        if token in working:
            sentinel = f"__DOSANA_ALLOW_{idx}__"
            placeholders[sentinel] = token
            working = working.replace(token, sentinel)

    working = _EMAIL_RE.sub(_mask_email, working)

    def _replace_labelled_acct(match: re.Match[str]) -> str:
        prefix, raw_num = match.group(1), match.group(2)
        compact = re.sub(r"[\s-]", "", raw_num)
        if len(compact) < 8:
            return match.group(0)
        return f"{prefix}{_mask_digits(compact)}"

    working = _LABELLED_ACCOUNT_RE.sub(_replace_labelled_acct, working)
    working = _VN_MOBILE_RE.sub(lambda m: _mask_digits(m.group(0)), working)
    working = _VN_LANDLINE_RE.sub(lambda m: _mask_digits(m.group(0)), working)
    working = _LONG_DIGITS_RE.sub(lambda m: _mask_digits(m.group(1)), working)

    for sentinel, token in placeholders.items():
        working = working.replace(sentinel, token)
    return working


def escape_reconciliation_tags(text: str) -> str:
    """Neutralize embedded `<reconciliation_data>` tags to prevent prompt injection breakout."""
    if not text:
        return text
    escaped = _CLOSE_TAG_RE.sub("[/reconciliation_data]", text)
    return _OPEN_TAG_RE.sub("[reconciliation_data]", escaped)


def sanitize_untrusted_text(text: str, *, allowlist: Iterable[str] = ()) -> str:
    """Apply PII masking and XML-like delimiter escaping before embedding text in prompts."""
    return escape_reconciliation_tags(mask_text(text, allowlist=allowlist))
