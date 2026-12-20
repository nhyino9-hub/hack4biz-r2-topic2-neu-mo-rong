from __future__ import annotations

from datetime import date, datetime, timedelta, tzinfo

HOLIDAYS = frozenset({date(2026, 9, 2)})


def is_business_day(day: date) -> bool:
    return day.weekday() < 5 and day not in HOLIDAYS


def next_business_day(day: date) -> date:
    candidate = day + timedelta(days=1)
    while not is_business_day(candidate):
        candidate += timedelta(days=1)
    return candidate


def add_business_days(day: date, days: int) -> date:
    if days < 0:
        raise ValueError(f"business days must be non-negative, got {days}")
    candidate = day
    remaining = days
    while remaining > 0:
        candidate = next_business_day(candidate)
        remaining -= 1
    return candidate


def base_date(
    timestamp: datetime, cutoff_hour: int, tz: tzinfo | None = None
) -> date:
    local = timestamp.astimezone(tz) if tz is not None and timestamp.tzinfo is not None else timestamp
    day = local.date()
    if not is_business_day(day) or local.hour >= cutoff_hour:
        return next_business_day(day)
    return day


def is_overdue(as_of: date, expected_payout_date: date, grace_business_days: int = 1) -> bool:
    return as_of > add_business_days(expected_payout_date, grace_business_days)
