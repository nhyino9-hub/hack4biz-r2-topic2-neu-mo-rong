from __future__ import annotations

import unittest
from datetime import date, datetime

from app.config import load_timezone
from app.ingest.parse import (
    ParseError,
    parse_date,
    parse_datetime,
    parse_int,
    parse_optional_bool,
    parse_optional_int,
    parse_value,
)

TZ = load_timezone("Asia/Ho_Chi_Minh")


class IntParsingTests(unittest.TestCase):
    def test_empty_is_none(self) -> None:
        self.assertIsNone(parse_optional_int(""))
        self.assertIsNone(parse_optional_int("   "))
        self.assertIsNone(parse_optional_int(None))

    def test_integer_values(self) -> None:
        self.assertEqual(parse_optional_int("0"), 0)
        self.assertEqual(parse_optional_int(" 123 "), 123)
        self.assertEqual(parse_optional_int("-5"), -5)

    def test_reject_decimal(self) -> None:
        with self.assertRaises(ParseError):
            parse_optional_int("12.5")

    def test_reject_thousand_separator(self) -> None:
        with self.assertRaises(ParseError):
            parse_optional_int("1,000")

    def test_required_int_rejects_empty(self) -> None:
        with self.assertRaises(ParseError):
            parse_int("")

    def test_value_dispatch(self) -> None:
        self.assertEqual(parse_value("42", "int", TZ), 42)
        self.assertEqual(parse_value("x", "str", TZ), "x")


class BoolParsingTests(unittest.TestCase):
    def test_documented_values(self) -> None:
        self.assertIs(parse_optional_bool("1"), True)
        self.assertIs(parse_optional_bool("0"), False)
        self.assertIsNone(parse_optional_bool(""))

    def test_reject_other_values(self) -> None:
        with self.assertRaises(ParseError):
            parse_optional_bool("true")
        with self.assertRaises(ParseError):
            parse_optional_bool("2")


class DateTimeParsingTests(unittest.TestCase):
    def test_date(self) -> None:
        self.assertEqual(parse_date("2026-09-02"), date(2026, 9, 2))
        self.assertIsNone(parse_date(""))

    def test_date_rejects_datetime(self) -> None:
        with self.assertRaises(ParseError):
            parse_date("2026-09-02T10:00:00+07:00")

    def test_timezone_aware_datetime(self) -> None:
        parsed = parse_datetime("2026-09-03T10:00:05+07:00", TZ)
        self.assertEqual(parsed.hour, 10)
        self.assertEqual(parsed.utcoffset().total_seconds(), 7 * 3600)

    def test_naive_datetime_gets_local_timezone(self) -> None:
        parsed = parse_datetime("2026-09-03T10:00:05", TZ)
        self.assertEqual(parsed.tzinfo, TZ)

    def test_datetime_rejects_garbage(self) -> None:
        with self.assertRaises(ParseError):
            parse_datetime("not-a-date", TZ)

    def test_aware_value_is_converted_to_local(self) -> None:
        parsed = parse_datetime("2026-09-03T03:00:00+00:00", TZ)
        self.assertEqual(parsed.hour, 10)
        self.assertIsInstance(parsed, datetime)

    def test_datetime_rejects_bare_date_without_time(self) -> None:
        with self.assertRaises(ParseError):
            parse_datetime("2026-09-02", TZ)


if __name__ == "__main__":
    unittest.main()
