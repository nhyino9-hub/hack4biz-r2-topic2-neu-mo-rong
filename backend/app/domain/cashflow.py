from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Mapping, Sequence

BASE_AS_OF = date(2026, 12, 2)

PARAMETER_SOURCE = "team_proposed_pending_vpbank_confirmation"
HEALTH_DISCLAIMER = (
    "Ngưỡng xếp hạng là tham số đề xuất đang chờ VPBank xác nhận; "
    "đây không phải điểm tín dụng và chỉ mang tính tư vấn."
)

THRESHOLDS: dict[str, float] = {
    "cs2_stable_min": 0.98,
    "cs2_watch_min": 0.95,
    "cs3a_stable_max": 0.0,
    "cs3b_stable_max": 0.02,
    "cs3b_watch_max": 0.05,
}

HEALTH_LEVEL_LABELS: dict[str, str] = {
    "stable": "Ổn định",
    "watch": "Cần theo dõi",
    "action": "Cần xử lý",
    "insufficient": "Chưa đủ dữ liệu",
}

THRESHOLD_PERCENT_VALUES: tuple[int, ...] = (0, 2, 5, 95, 98)


@dataclass(frozen=True)
class MilestoneSpec:
    as_of: date
    mode: str
    simulation: bool
    label: str


MILESTONES: dict[str, MilestoneSpec] = {
    "T1": MilestoneSpec(
        as_of=date(2026, 11, 30),
        mode="simulation",
        simulation=True,
        label="T1 — Mô phỏng trước kỳ chuẩn",
    ),
    "T2": MilestoneSpec(
        as_of=date(2026, 12, 2),
        mode="standard",
        simulation=False,
        label="T2 — Ảnh chụp chuẩn",
    ),
    "T3": MilestoneSpec(
        as_of=date(2026, 12, 4),
        mode="simulation",
        simulation=True,
        label="T3 — Mô phỏng sau kỳ chuẩn",
    ),
}


@dataclass(frozen=True)
class SummaryGuardResult:
    ok: bool
    reasons: tuple[str, ...]

    @property
    def accepted(self) -> bool:
        return self.ok

    def __bool__(self) -> bool:
        return self.ok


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
        return None


def _require_date(value: object, name: str) -> date:
    parsed = _parse_date(value)
    if parsed is None:
        raise ValueError(f"{name} must be an ISO date")
    return parsed


def _as_int(value: object, default: int = 0) -> int:
    if value is None:
        return default
    if isinstance(value, bool):
        return default
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return default
        try:
            return int(text)
        except ValueError:
            return default
    return default


def _is_flag(value: object) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value != 0
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes"}
    return False


def _row_code(row: Mapping[str, object], key: str) -> str:
    value = row.get(key)
    return value.strip() if isinstance(value, str) else ""


def _expected_net(row: Mapping[str, object]) -> int | None:
    contractual = row.get("contractual_net_vnd")
    if contractual is not None and contractual != "":
        return _as_int(contractual)
    estimated = row.get("estimated_net_vnd")
    if estimated is not None and estimated != "":
        return _as_int(estimated)
    return None


def _evaluate_in_transit_cohort(
    rows: Sequence[Mapping[str, object]], as_of: date
) -> list[tuple[Mapping[str, object], date | None, date | None, str]]:
    evaluations: list[tuple[Mapping[str, object], date | None, date | None, str]] = []
    for row in rows:
        if _row_code(row, "root_cause_code") != "IN_TRANSIT":
            continue
        payout = _parse_date(row.get("expected_payout_date"))
        grace_end = payout + timedelta(days=1) if payout is not None else None
        status = (
            "OVERDUE"
            if grace_end is not None and as_of > grace_end
            else "IN_TRANSIT"
        )
        evaluations.append((row, payout, grace_end, status))
    return evaluations


def build_timeline(
    merchant_id: str,
    rows: Sequence[Mapping[str, object]],
    milestone: str,
    base_as_of: date | datetime | str = BASE_AS_OF,
) -> dict[str, object]:
    spec = MILESTONES.get(milestone)
    if spec is None:
        raise ValueError(f"unknown milestone: {milestone}")
    base_day = _require_date(base_as_of, "base_as_of")

    evaluations = _evaluate_in_transit_cohort(rows, spec.as_of)
    in_transit_rows = [item for item in evaluations if item[3] == "IN_TRANSIT"]
    overdue_rows = [item for item in evaluations if item[3] == "OVERDUE"]

    changed_orders = [
        {
            "order_id": str(row.get("order_id") or ""),
            "channel_code": str(row.get("channel_code") or ""),
            "from_status": "IN_TRANSIT",
            "to_status": status,
            "expected_payout_date": payout.isoformat() if payout else "",
            "grace_end_date": grace_end.isoformat() if grace_end else "",
            "open_exposure_vnd": _as_int(row.get("open_exposure_vnd")),
        }
        for row, payout, grace_end, status in overdue_rows
    ]
    changed_orders.sort(key=lambda item: (item["order_id"], item["channel_code"]))

    matched = sum(1 for row in rows if _row_code(row, "root_cause_code") == "NONE")
    in_transit_base = sum(
        1 for row in rows if _row_code(row, "root_cause_code") == "IN_TRANSIT"
    )
    exception_other = sum(
        1
        for row in rows
        if _is_flag(row.get("is_exception"))
        and _row_code(row, "root_cause_code") != "IN_TRANSIT"
    )

    if milestone == "T3":
        supplementary = {
            "status": "simulated_no_new_evidence",
            "simulated": True,
            "note": (
                "Đây là kiểm tra mô phỏng, không có bằng chứng tiền mới; "
                "không bao giờ được trình bày như sao kê thật."
            ),
        }
    else:
        supplementary = {
            "status": "not_applicable",
            "simulated": False,
            "note": "Không áp dụng cho mốc này.",
        }

    return {
        "merchant_id": merchant_id,
        "milestone": milestone,
        "as_of": spec.as_of.isoformat(),
        "base_as_of": base_day.isoformat(),
        "mode": spec.mode,
        "simulation": spec.simulation,
        "label": spec.label,
        "counts": {
            "cohort_total": len(evaluations),
            "in_transit": len(in_transit_rows),
            "overdue": len(overdue_rows),
        },
        "base_snapshot": {
            "total_orders": len(rows),
            "matched": matched,
            "exception_other": exception_other,
            "in_transit": in_transit_base,
        },
        "in_transit_vnd": sum(
            _as_int(row.get("open_exposure_vnd")) for row, *_ in in_transit_rows
        ),
        "overdue_vnd": sum(
            _as_int(row.get("open_exposure_vnd")) for row, *_ in overdue_rows
        ),
        "changed_orders": changed_orders,
        "supplementary_statement": supplementary,
    }


def _rate_cs2(ratio: float | None) -> str:
    if ratio is None:
        return "insufficient"
    if ratio >= THRESHOLDS["cs2_stable_min"]:
        return "stable"
    if ratio >= THRESHOLDS["cs2_watch_min"]:
        return "watch"
    return "action"


def _rate_cs3a(ratio: float | None) -> str:
    if ratio is None:
        return "insufficient"
    if ratio <= THRESHOLDS["cs3a_stable_max"]:
        return "stable"
    return "action"


def _rate_cs3b(ratio: float | None) -> str:
    if ratio is None:
        return "insufficient"
    if ratio <= THRESHOLDS["cs3b_stable_max"]:
        return "stable"
    if ratio <= THRESHOLDS["cs3b_watch_max"]:
        return "watch"
    return "action"


def _overall_level(levels: Sequence[str]) -> str:
    for level in ("action", "watch", "insufficient"):
        if level in levels:
            return level
    return "stable"


def _rating_reasons(
    level: str, cs2_level: str, cs3a_level: str, cs3b_level: str
) -> list[dict[str, str]]:
    reasons: list[dict[str, str]] = []
    if level == "action":
        if cs3a_level == "action":
            reasons.append(
                {
                    "code": "CS3A_OVERPAID",
                    "text": "CS3a: có đơn thu thừa của khách; mức Cần xử lý.",
                }
            )
        if cs2_level == "action":
            reasons.append(
                {
                    "code": "CS2_BELOW_WATCH",
                    "text": "CS2: tỷ lệ thực thu/kỳ vọng dưới 95%; mức Cần xử lý.",
                }
            )
        if cs3b_level == "action":
            reasons.append(
                {
                    "code": "CS3B_ABOVE_WATCH",
                    "text": "CS3b: tỷ lệ sai lệch khác trên 5%; mức Cần xử lý.",
                }
            )
    elif level == "watch":
        if cs2_level == "watch":
            reasons.append(
                {
                    "code": "CS2_WATCH",
                    "text": "CS2: tỷ lệ thực thu/kỳ vọng trong vùng 95% đến dưới 98%; mức Cần theo dõi.",
                }
            )
        if cs3b_level == "watch":
            reasons.append(
                {
                    "code": "CS3B_WATCH",
                    "text": "CS3b: tỷ lệ sai lệch khác trên 2% đến 5%; mức Cần theo dõi.",
                }
            )
    elif level == "insufficient":
        if cs2_level == "insufficient":
            reasons.append(
                {
                    "code": "CS2_INSUFFICIENT",
                    "text": "CS2: chưa đủ dữ liệu để xếp hạng.",
                }
            )
        if cs3a_level == "insufficient":
            reasons.append(
                {
                    "code": "CS3A_INSUFFICIENT",
                    "text": "CS3a: chưa đủ dữ liệu để xếp hạng.",
                }
            )
        if cs3b_level == "insufficient":
            reasons.append(
                {
                    "code": "CS3B_INSUFFICIENT",
                    "text": "CS3b: chưa đủ dữ liệu để xếp hạng.",
                }
            )
    else:
        reasons.append(
            {
                "code": "ALL_STABLE",
                "text": "Cả CS2, CS3a và CS3b đều đạt mức Ổn định.",
            }
        )
    return reasons


def _default_ai_summary() -> dict[str, object]:
    return {
        "status": "not_requested",
        "bullets": None,
        "source": None,
        "model": None,
        "generated_at": None,
        "advisory_only": True,
        "disclaimer": HEALTH_DISCLAIMER,
        "notice": None,
    }


def compute_cashflow_health(
    merchant_id: str,
    rows: Sequence[Mapping[str, object]],
    base_as_of: date | datetime | str = BASE_AS_OF,
) -> dict[str, object]:
    base_day = _require_date(base_as_of, "base_as_of")
    total_orders = len(rows)

    matched_rows = [
        row for row in rows if _row_code(row, "root_cause_code") == "NONE"
    ]
    cs1 = {
        "verified_received_vnd": sum(
            _as_int(row.get("actual_net_vnd")) for row in matched_rows
        ),
        "matched_orders": len(matched_rows),
    }

    cs2_numerator = 0
    cs2_denominator = 0
    for row in rows:
        if _row_code(row, "root_cause_code") == "IN_TRANSIT":
            continue
        payout = _parse_date(row.get("expected_payout_date"))
        if payout is None or payout > base_day:
            continue
        expected = _expected_net(row)
        if expected is None:
            continue
        actual = _as_int(row.get("actual_net_vnd"))
        cs2_numerator += min(max(actual, 0), max(expected, 0))
        cs2_denominator += expected
    cs2_ratio: float | None = (
        cs2_numerator / cs2_denominator if cs2_denominator != 0 else None
    )
    cs2 = {
        "numerator_vnd": cs2_numerator,
        "denominator_vnd": cs2_denominator,
        "ratio": cs2_ratio,
    }

    overpaid_count = 0
    overpaid_amount = 0
    other_count = 0
    other_exposure = 0
    for row in rows:
        root = _row_code(row, "root_cause_code")
        if root == "IN_TRANSIT":
            continue
        exposure = _as_int(row.get("open_exposure_vnd"))
        if exposure < 0:
            overpaid_count += 1
            overpaid_amount += abs(exposure)
        elif _is_flag(row.get("is_exception")):
            other_count += 1
            other_exposure += max(exposure, 0)
    cs3a_ratio: float | None = (
        overpaid_count / total_orders if total_orders > 0 else None
    )
    cs3a = {
        "count": overpaid_count,
        "amount_vnd": overpaid_amount,
        "ratio": cs3a_ratio,
    }
    cs3b_ratio: float | None = (
        other_count / total_orders if total_orders > 0 else None
    )
    cs3b = {
        "count": other_count,
        "exposure_vnd": other_exposure,
        "ratio": cs3b_ratio,
    }

    channel_gross: dict[str, int] = {}
    for row in rows:
        code = str(row.get("channel_code") or "")
        channel_gross[code] = channel_gross.get(code, 0) + _as_int(
            row.get("customer_payable_vnd")
        )
    total_gross = sum(channel_gross.values())
    channels = [
        {
            "channel_code": code,
            "gross_vnd": gross,
            "share": (gross / total_gross if total_gross != 0 else 0.0),
        }
        for code, gross in sorted(channel_gross.items())
    ]
    if channels:
        top_channel = min(
            channels, key=lambda item: (-item["gross_vnd"], item["channel_code"])
        )
        top_channel_code: str | None = top_channel["channel_code"]
        top_channel_share: float | None = top_channel["share"]
    else:
        top_channel_code = None
        top_channel_share = None
    cod_channels = [
        item for item in channels if "cod" in item["channel_code"].lower()
    ]
    cod_share: float | None = None
    if cod_channels:
        cod_gross = sum(item["gross_vnd"] for item in cod_channels)
        cod_share = cod_gross / total_gross if total_gross != 0 else 0.0
    cs4 = {
        "channels": channels,
        "top_channel_code": top_channel_code,
        "top_channel_share": top_channel_share,
        "cod_share": cod_share,
    }

    in_transit_rows = [
        row
        for row in rows
        if _row_code(row, "root_cause_code") == "IN_TRANSIT"
    ]
    cs5 = {
        "in_transit": len(in_transit_rows),
        "expected_net_vnd": sum(
            _expected_net(row)
            if _expected_net(row) is not None
            else _as_int(row.get("customer_payable_vnd"))
            for row in in_transit_rows
        ),
        "payable_vnd": sum(
            _as_int(row.get("customer_payable_vnd")) for row in in_transit_rows
        ),
    }

    cs2_level = _rate_cs2(cs2_ratio)
    cs3a_level = _rate_cs3a(cs3a_ratio)
    cs3b_level = _rate_cs3b(cs3b_ratio)
    overall = _overall_level((cs2_level, cs3a_level, cs3b_level))

    return {
        "merchant_id": merchant_id,
        "as_of": base_day.isoformat(),
        "total_orders": total_orders,
        "cs1": cs1,
        "cs2": cs2,
        "cs3a": cs3a,
        "cs3b": cs3b,
        "cs4": cs4,
        "cs5": cs5,
        "rating": {
            "level": overall,
            "label_vi": HEALTH_LEVEL_LABELS[overall],
            "reasons": _rating_reasons(
                overall, cs2_level, cs3a_level, cs3b_level
            ),
        },
        "thresholds": dict(THRESHOLDS),
        "parameter_source": PARAMETER_SOURCE,
        "not_credit_score": True,
        "disclaimer": HEALTH_DISCLAIMER,
        "ai_summary": _default_ai_summary(),
    }


_SUMMARY_CODE_RES: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"(?<![A-Za-z0-9])(?:ORD|MCH)-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*(?![A-Za-z0-9])"
    ),
)
_SUMMARY_DATE_RES: tuple[re.Pattern[str], ...] = (
    re.compile(r"(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)"),
    re.compile(r"(?<!\d)\d{4}/\d{1,2}/\d{1,2}(?!\d)"),
    re.compile(r"(?<!\d)\d{1,2}/\d{1,2}/\d{4}(?!\d)"),
    re.compile(r"(?<!\d)\d{1,2}-\d{1,2}-\d{4}(?!\d)"),
    re.compile(r"(?<!\d)\d{1,2}\.\d{1,2}\.\d{4}(?!\d)"),
)
_SUMMARY_NUMBER_RE = re.compile(
    r"(?<![A-Za-z0-9_])([+\-−]?)"
    r"(\d{1,3}(?:[.,]\d{3})+|\d+(?:[.,]\d+)?)"
    r"(\s*%)?(?![A-Za-z0-9_])"
)
_SUMMARY_THOUSANDS_RE = re.compile(r"\d{1,3}(?:[.,]\d{3})+")


def _blank_matches(text: str, patterns: Sequence[re.Pattern[str]]) -> str:
    working = text
    for pattern in patterns:
        working = pattern.sub(
            lambda match: " " * len(match.group(0)), working
        )
    return working


def _number_candidates(body: str) -> set[Decimal]:
    candidates: set[Decimal] = set()
    if _SUMMARY_THOUSANDS_RE.fullmatch(body):
        try:
            candidates.add(Decimal(body.replace(".", "").replace(",", "")))
        except InvalidOperation:
            pass
    try:
        candidates.add(Decimal(body.replace(",", ".")))
    except InvalidOperation:
        pass
    return candidates


def _collect_allowed_values(
    node: object, amounts: set[int], fractions: set[Decimal]
) -> None:
    if isinstance(node, Mapping):
        for value in node.values():
            _collect_allowed_values(value, amounts, fractions)
    elif isinstance(node, (list, tuple)):
        for value in node:
            _collect_allowed_values(value, amounts, fractions)
    elif isinstance(node, bool):
        return
    elif isinstance(node, int):
        amounts.add(abs(node))
    elif isinstance(node, (float, Decimal)):
        fractions.add(abs(Decimal(str(node))))


def validate_summary_bullets(
    bullets: object, health: Mapping[str, object]
) -> SummaryGuardResult:
    if not isinstance(bullets, (list, tuple)):
        return SummaryGuardResult(False, ("bullets_not_list",))
    reasons: list[str] = []
    if len(bullets) != 3:
        reasons.append(f"bullet_count:{len(bullets)}")
    for index, bullet in enumerate(bullets):
        if not isinstance(bullet, str) or not bullet.strip():
            reasons.append(f"empty_bullet:{index}")
    if reasons:
        return SummaryGuardResult(False, tuple(reasons))

    amounts: set[int] = set()
    fractions: set[Decimal] = set()
    _collect_allowed_values(health, amounts, fractions)

    plain_allowed: set[Decimal] = {Decimal(value) for value in amounts}
    plain_allowed.update(fractions)
    plain_allowed.update(
        Decimal(value) for value in THRESHOLD_PERCENT_VALUES
    )
    percent_allowed: set[Decimal] = {
        (ratio * Decimal(100)).quantize(
            Decimal("0.1"), rounding=ROUND_HALF_UP
        )
        for ratio in fractions
    }
    percent_allowed.update(
        Decimal(value) for value in THRESHOLD_PERCENT_VALUES
    )

    for bullet in bullets:
        working = _blank_matches(
            bullet, (*_SUMMARY_CODE_RES, *_SUMMARY_DATE_RES)
        )
        for match in _SUMMARY_NUMBER_RE.finditer(working):
            body = match.group(2)
            has_percent = bool(match.group(3))
            candidates = _number_candidates(body)
            allowed = percent_allowed if has_percent else plain_allowed
            if not candidates or not any(
                abs(candidate) in allowed for candidate in candidates
            ):
                reasons.append(f"unexpected_number:{match.group(0).strip()}")

    return SummaryGuardResult(ok=not reasons, reasons=tuple(reasons))
