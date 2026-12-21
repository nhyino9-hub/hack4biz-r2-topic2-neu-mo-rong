from __future__ import annotations

import re

_PHONE = re.compile(r"(?<!\d)(?:\+?84|0)(?:[\s.-]?\d){9}(?!\d)")
_ACCOUNT = re.compile(r"(?<!\d)\d{10,}(?!\d)")
_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def _mask(value: str) -> str:
    if len(value) <= 4:
        return "*" * len(value)
    return value[:2] + "*" * (len(value) - 4) + value[-2:]


def mask_phone(value: str) -> str:
    return _PHONE.sub(lambda match: _mask(match.group(0)), value)


def mask_account(value: str) -> str:
    return _ACCOUNT.sub(lambda match: _mask(match.group(0)), value)


def mask_email(value: str) -> str:
    return _EMAIL.sub("***@***", value)


def mask_text(value: str) -> str:
    return mask_email(mask_account(mask_phone(value)))
