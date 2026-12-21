from __future__ import annotations

import unittest
from datetime import date, datetime, timezone

from app.config import load_timezone
from app.domain.calendar import (
    add_business_days,
    base_date,
    is_business_day,
    is_overdue,
    next_business_day,
)

TZ = load_timezone("Asia/Ho_Chi_Minh")


class BusinessCalendarTests(unittest.TestCase):
    def test_holiday_2026_09_02(self) -> None:
        self.assertFalse(is_business_day(date(2026, 9, 2)))
        self.assertEqual(next_business_day(date(2026, 9, 1)), date(2026, 9, 3))

    def test_weekend(self) -> None:
        self.assertFalse(is_business_day(date(2026, 9, 5)))
        self.assertFalse(is_business_day(date(2026, 9, 6)))
        self.assertEqual(next_business_day(date(2026, 9, 4)), date(2026, 9, 7))

    def test_add_business_days_skips_holiday(self) -> None:
        self.assertEqual(add_business_days(date(2026, 9, 1), 0), date(2026, 9, 1))
        self.assertEqual(add_business_days(date(2026, 9, 1), 1), date(2026, 9, 3))
        self.assertEqual(add_business_days(date(2026, 9, 1), 2), date(2026, 9, 4))

    def test_add_business_days_rejects_negative(self) -> None:
        with self.assertRaises(ValueError):
            add_business_days(date(2026, 9, 1), -1)

    def test_base_date_cutoff_is_strict(self) -> None:
        self.assertEqual(base_date(datetime(2026, 9, 3, 16, 59, tzinfo=TZ), 17), date(2026, 9, 3))
        self.assertEqual(base_date(datetime(2026, 9, 3, 17, 0, tzinfo=TZ), 17), date(2026, 9, 4))

    def test_base_date_non_business_day(self) -> None:
        self.assertEqual(base_date(datetime(2026, 9, 5, 10, 0, tzinfo=TZ), 17), date(2026, 9, 7))
        self.assertEqual(base_date(datetime(2026, 9, 2, 10, 0, tzinfo=TZ), 17), date(2026, 9, 3))

    def test_cutoff_24_always_same_business_day(self) -> None:
        self.assertEqual(base_date(datetime(2026, 9, 3, 23, 59, tzinfo=TZ), 24), date(2026, 9, 3))

    def test_overdue_after_grace(self) -> None:
        as_of = date(2026, 12, 2)
        self.assertFalse(is_overdue(as_of, date(2026, 12, 1), 1))
        self.assertTrue(is_overdue(as_of, date(2026, 11, 30), 1))

    def test_base_date_converts_utc_to_local_tz(self) -> None:
        # 2026-09-03 10:00 UTC == 17:00 Asia/Ho_Chi_Minh (>= cutoff 17 -> next business day)
        utc_ts = datetime(2026, 9, 3, 10, 0, tzinfo=timezone.utc)
        self.assertEqual(base_date(utc_ts, 17, tz=TZ), date(2026, 9, 4))


if __name__ == "__main__":
    unittest.main()
