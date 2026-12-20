"""Strict TEXT -> typed value parsing for the staging dataset.

Source SQLite stores everything as TEXT. Empty string means null, never zero.
Money and bps are integers; float and thousand separators are rejected.
"""

from __future__ import annotations

import re
from datetime import date, datetime, tzinfo

_INT_RE = re.compile(r"^-?\d+$")


class ParseError(ValueError):
    def __init__(self, reason: str, raw: object):
        self.reason = reason
        self.raw = raw
        super().__init__(f"{reason}: {raw!r}")


def _text(raw: object) -> str:
    if raw is None:
        return ""
    return str(raw).strip()


def parse_optional_int(raw: object) -> int | None:
    text = _text(raw)
    if not text:
        return None
    if not _INT_RE.match(text):
        raise ParseError("expected integer VND/bps", raw)
    return int(text)


def parse_int(raw: object) -> int:
    value = parse_optional_int(raw)
    if value is None:
        raise ParseError("expected integer, got empty", raw)
    return value


def parse_optional_bool(raw: object) -> bool | None:
    text = _text(raw)
    if not text:
        return None
    if text == "0":
        return False
    if text == "1":
        return True
    raise ParseError("expected boolean 0/1", raw)


def parse_date(raw: object) -> date | None:
    text = _text(raw)
    if not text:
        return None
    try:
        return date.fromisoformat(text)
    except ValueError as exc:
        raise ParseError("expected ISO date YYYY-MM-DD", raw) from exc


def parse_datetime(raw: object, tz: tzinfo) -> datetime | None:
    text = _text(raw)
    if not text:
        return None
    if "T" not in text and " " not in text:
        raise ParseError("expected ISO datetime with time component", raw)
    try:
        value = datetime.fromisoformat(text)
    except ValueError as exc:
        raise ParseError("expected ISO datetime", raw) from exc
    if value.tzinfo is None:
        return value.replace(tzinfo=tz)
    return value.astimezone(tz)


def parse_text(raw: object) -> str:
    return "" if raw is None else str(raw)


def parse_value(raw: object, kind: str, tz: tzinfo) -> object:
    if kind == "int":
        return parse_optional_int(raw)
    if kind == "bool":
        return parse_optional_bool(raw)
    if kind == "date":
        return parse_date(raw)
    if kind == "datetime":
        return parse_datetime(raw, tz)
    if kind == "str":
        return parse_text(raw)
    raise ValueError(f"unknown column kind: {kind}")
