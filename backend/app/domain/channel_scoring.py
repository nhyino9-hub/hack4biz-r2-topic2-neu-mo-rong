from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Mapping, Sequence

from app.domain.money import bps_fee

CRITERIA_ORDER: tuple[str, ...] = (
    "fee_vs_contract",
    "effective_fee",
    "payout_speed",
    "match_rate",
    "money_at_risk",
    "debt_age",
    "third_party_dependence",
)

WEIGHTS: dict[str, int] = {
    "fee_vs_contract": 15,
    "effective_fee": 15,
    "payout_speed": 20,
    "match_rate": 20,
    "money_at_risk": 15,
    "debt_age": 5,
    "third_party_dependence": 10,
}
CRITERIA_WEIGHTS = WEIGHTS

UNITS: dict[str, str] = {
    "fee_vs_contract": "ratio",
    "effective_fee": "ratio",
    "payout_speed": "days",
    "match_rate": "ratio",
    "money_at_risk": "ratio",
    "debt_age": "days",
    "third_party_dependence": "ratio",
}
CRITERION_UNITS = UNITS

CRITERION_STATUSES = ("available", "derived", "missing")

THRESHOLDS: dict[str, tuple[tuple[float, float], ...]] = {
    "fee_vs_contract": (
        (1.0, 100.0),
        (1.05, 75.0),
        (1.10, 50.0),
        (1.20, 25.0),
        (1.30, 0.0),
    ),
    "effective_fee": (
        (0.003, 100.0),
        (0.007, 85.0),
        (0.010, 70.0),
        (0.020, 50.0),
        (0.030, 30.0),
        (0.050, 10.0),
        (0.080, 0.0),
    ),
    "payout_speed": (
        (0.0, 100.0),
        (1.0, 90.0),
        (2.0, 75.0),
        (3.0, 60.0),
        (5.0, 40.0),
        (7.0, 25.0),
        (10.0, 10.0),
        (14.0, 0.0),
    ),
    "match_rate": (
        (0.70, 0.0),
        (0.80, 25.0),
        (0.90, 50.0),
        (0.95, 75.0),
        (0.98, 90.0),
        (0.99, 100.0),
    ),
    "money_at_risk": (
        (0.0, 100.0),
        (0.01, 85.0),
        (0.03, 65.0),
        (0.05, 50.0),
        (0.10, 30.0),
        (0.20, 10.0),
        (0.30, 0.0),
    ),
    "debt_age": (
        (0.0, 100.0),
        (3.0, 85.0),
        (7.0, 65.0),
        (14.0, 45.0),
        (30.0, 25.0),
        (60.0, 10.0),
        (90.0, 0.0),
    ),
    "third_party_dependence": (
        (0.0, 100.0),
        (0.25, 80.0),
        (0.50, 60.0),
        (0.75, 40.0),
        (0.90, 20.0),
        (1.0, 0.0),
    ),
}

_CRITERION_ALIASES: dict[str, str] = {
    "effective_fee_rate": "effective_fee",
    "payout_days": "payout_speed",
    "third_party": "third_party_dependence",
    "third_party_share": "third_party_dependence",
}

SWITCH_GAP_THRESHOLD = 10.0

RECOMMENDATION_KEEP = "keep_current"
RECOMMENDATION_SWITCH = "recommend_switch"
RECOMMENDATION_PARTIAL = "consider_switch_partial_evidence"

REASON_KEEP_WITHIN_GAP = "KEEP_CURRENT_WITHIN_GAP"
REASON_SWITCH_GAP = "SWITCH_GAP_AT_LEAST_10"
REASON_PARTIAL_EVIDENCE = "PARTIAL_EVIDENCE"
REASON_MISSING_CRITERIA = "MISSING_CRITERIA"
REASON_NO_ALTERNATIVE = "NO_ALTERNATIVE"

VPBANK_FEE_SOURCE = "vpbank_published_2026-08-01"
VPBANK_FEE_EFFECTIVE_DATE = "2026-08-01"
VPBANK_FEE_DATE = VPBANK_FEE_EFFECTIVE_DATE
VPBANK_PAYOUT_TIMING = "needs_vpbank_confirmation"

VPBANK_PRODUCTS: dict[str, dict[str, object]] = {
    "MerchantQR": {
        "fee_rate": 0.003,
        "fee_fixed_vnd": 0,
        "fee_bps": 30,
        "fixed_basis": "none",
    },
    "EcomPay": {
        "fee_rate": 0.007,
        "fee_fixed_vnd": 1500,
        "fee_bps": 70,
        "fixed_basis": "per_txn",
    },
    "SmartPOS": {
        "fee_rate": 0.0,
        "fee_fixed_vnd": 200000,
        "fee_bps": 0,
        "fixed_basis": "monthly",
    },
    "SoftPOS": {
        "fee_rate": 0.0,
        "fee_fixed_vnd": 50000,
        "fee_bps": 0,
        "fixed_basis": "monthly",
    },
}

VPBANK_FEE_TABLE: dict[str, dict[str, float | int]] = {
    product: {
        "fee_rate": float(info["fee_rate"]),
        "fee_fixed_vnd": int(info["fee_fixed_vnd"]),  # type: ignore[arg-type]
    }
    for product, info in VPBANK_PRODUCTS.items()
}

VPBANK_PRODUCT_BY_FLOW: dict[str, str | None] = {
    "online_card": "EcomPay",
    "card_online": "EcomPay",
    "wallet": "EcomPay",
    "gateway_qr": "EcomPay",
    "online_gateway": "EcomPay",
    "web": "EcomPay",
    "vietqr": "MerchantQR",
    "transfer": "MerchantQR",
    "bank_transfer": "MerchantQR",
    "counter_card": "SmartPOS",
    "in_store_card": "SmartPOS",
    "pos_card": "SmartPOS",
    "cod": None,
    "marketplace": None,
    "marketplace_payout": None,
}

CHANNEL_CLASSIFICATION: dict[str, str] = {
    "SHOPEE": "marketplace",
    "TIKTOK": "marketplace",
    "TIKTOK_SHOP": "marketplace",
    "LAZADA": "marketplace",
    "GRAB": "marketplace",
    "GRABFOOD": "marketplace",
    "SFOOD": "marketplace",
    "SHOPEEFOOD": "marketplace",
    "COD": "cod",
    "WEB": "gateway",
    "ECOM": "gateway",
    "ECOMMERCE": "gateway",
    "ONLINE": "gateway",
    "GATEWAY": "gateway",
    "PAYMENT_GATEWAY": "gateway",
    "MOMO": "e_wallet",
    "ZALOPAY": "e_wallet",
    "VNPAY": "e_wallet",
    "ONEPAY": "e_wallet",
    "EWALLET": "e_wallet",
    "E_WALLET": "e_wallet",
    "WALLET": "e_wallet",
    "POS": "direct",
    "QR": "direct",
    "VIETQR": "direct",
    "BANK": "direct",
    "BANK_TRANSFER": "direct",
    "TRANSFER": "direct",
    "CASH": "direct",
    "COUNTER": "direct",
    "STORE": "direct",
    "OFFLINE": "direct",
    "SOFTPOS": "direct",
    "MOBILE": "direct",
    "KIOSK": "direct",
}

INTERMEDIARY_CLASSES = frozenset({"marketplace", "cod", "gateway", "e_wallet"})

VPBANK_FLOW_PRODUCT: dict[str, tuple[str, str]] = {
    "qr_bank": ("MerchantQR", "replacement"),
    "web_gateway": ("EcomPay", "replacement"),
    "counter_card": ("SmartPOS", "replacement"),
    "softpos": ("SoftPOS", "replacement"),
}


def _normalize_channel(channel_code: object) -> str:
    if not isinstance(channel_code, str):
        return ""
    return channel_code.strip().upper()


def channel_class(channel_code: object) -> str | None:
    return CHANNEL_CLASSIFICATION.get(_normalize_channel(channel_code))


def channel_is_intermediary(channel_code: object) -> bool | None:
    kind = channel_class(channel_code)
    if kind is None:
        return None
    return kind in INTERMEDIARY_CLASSES


def channel_flow(channel_code: object) -> str | None:
    code = _normalize_channel(channel_code)
    if not code:
        return None
    kind = CHANNEL_CLASSIFICATION.get(code)
    if kind == "marketplace":
        return "marketplace"
    if kind == "cod":
        return "cod"
    if kind in {"gateway", "e_wallet"}:
        return "web_gateway"
    if code in {"QR", "VIETQR", "BANK", "BANK_TRANSFER", "TRANSFER"}:
        return "qr_bank"
    if code in {"SOFTPOS", "MOBILE", "KIOSK"}:
        return "softpos"
    if code in {"POS", "STORE", "COUNTER", "OFFLINE", "CARD"}:
        return "counter_card"
    return None


def vpbank_product_for(channel_code: object) -> tuple[str, str] | None:
    flow = channel_flow(channel_code)
    if flow is None:
        return None
    return VPBANK_FLOW_PRODUCT.get(flow)


def vpbank_alternative_for(channel_code: object) -> tuple[str, str] | None:
    return vpbank_product_for(channel_code)


def _canonical_key(key: str) -> str:
    canonical = _CRITERION_ALIASES.get(key, key)
    if canonical not in WEIGHTS:
        raise ValueError(f"unknown criterion: {key}")
    return canonical


def interpolate_criterion(key: str, value: float | int) -> float:
    canonical = _canonical_key(key)
    points = THRESHOLDS[canonical]
    x = float(value)
    if x <= points[0][0]:
        return float(points[0][1])
    if x >= points[-1][0]:
        return float(points[-1][1])
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x <= x1:
            if x1 == x0:
                return float(y1)
            score = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
            return min(100.0, max(0.0, round(score, 2)))
    return float(points[-1][1])


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    if value < low:
        return low
    if value > high:
        return high
    return value


def _round2(value: float) -> float:
    return round(float(value), 2)


def _criterion(
    key: str,
    status: str,
    *,
    value: int | float | None = None,
    score: float | None = None,
    source: str | None = None,
    as_of: str | None = None,
) -> dict:
    return {
        "key": key,
        "weight": WEIGHTS[key],
        "status": status,
        "value": value,
        "unit": UNITS[key],
        "score": score,
        "source": source,
        "as_of": as_of,
    }


def _missing(key: str) -> dict:
    return _criterion(key, "missing")


def _score_fee_vs_contract(
    effective_rate: float | None, contract_rate: float | None
) -> float | None:
    if effective_rate is None or contract_rate is None:
        return None
    if contract_rate <= 0:
        ratio = 1.0 if effective_rate <= 0 else 2.0
    else:
        ratio = effective_rate / contract_rate
    return _round2(interpolate_criterion("fee_vs_contract", ratio))


def _score_effective_fee(rate: float) -> float:
    return _round2(interpolate_criterion("effective_fee", max(0.0, rate)))


def _score_payout_speed(days: float) -> float:
    return _round2(interpolate_criterion("payout_speed", max(0.0, days)))


def _score_match_rate(rate: float) -> float:
    return _round2(interpolate_criterion("match_rate", rate))


def _money_at_risk_ratio(exposure_vnd: int, gross_vnd: int) -> float:
    positive = max(0, int(exposure_vnd))
    if positive == 0:
        return 0.0
    if gross_vnd <= 0:
        return 1.0
    return min(1.0, positive / gross_vnd)


def _score_money_at_risk(exposure_vnd: int, gross_vnd: int) -> float:
    ratio = _money_at_risk_ratio(exposure_vnd, gross_vnd)
    return _round2(interpolate_criterion("money_at_risk", ratio))


def _score_debt_age(days: float) -> float:
    return _round2(interpolate_criterion("debt_age", max(0.0, days)))


def _score_third_party(share: float) -> float:
    return _round2(interpolate_criterion("third_party_dependence", share))


def build_channel_score(channel_input: dict, default_as_of: str) -> dict:
    as_of = channel_input.get("as_of") or default_as_of
    source = channel_input.get("source") or "merchant_channel_kpis"
    effective_rate = channel_input.get("effective_fee_rate")
    avg_days = channel_input.get("avg_settlement_days")
    match_rate = channel_input.get("match_rate")
    exposure = channel_input.get("open_exposure_vnd")
    gross = channel_input.get("gross_vnd")
    contract_rate = channel_input.get("contract_fee_rate")

    criteria: list[dict] = []

    fee_vs_contract_score = _score_fee_vs_contract(
        effective_rate, contract_rate
    )
    if fee_vs_contract_score is None:
        criteria.append(_missing("fee_vs_contract"))
    else:
        if contract_rate <= 0:
            ratio = 1.0 if effective_rate <= 0 else 2.0
        else:
            ratio = effective_rate / contract_rate
        criteria.append(
            _criterion(
                "fee_vs_contract",
                "available",
                value=round(ratio, 6),
                score=fee_vs_contract_score,
                source=source,
                as_of=as_of,
            )
        )

    if effective_rate is None:
        criteria.append(_missing("effective_fee"))
    else:
        criteria.append(
            _criterion(
                "effective_fee",
                "available",
                value=round(effective_rate, 6),
                score=_score_effective_fee(effective_rate),
                source=source,
                as_of=as_of,
            )
        )

    if avg_days is None:
        criteria.append(_missing("payout_speed"))
    else:
        criteria.append(
            _criterion(
                "payout_speed",
                "available",
                value=round(avg_days, 6),
                score=_score_payout_speed(avg_days),
                source=source,
                as_of=as_of,
            )
        )

    if match_rate is None:
        criteria.append(_missing("match_rate"))
    else:
        criteria.append(
            _criterion(
                "match_rate",
                "available",
                value=round(match_rate, 6),
                score=_score_match_rate(match_rate),
                source=source,
                as_of=as_of,
            )
        )

    if exposure is None:
        criteria.append(_missing("money_at_risk"))
    else:
        ratio = _money_at_risk_ratio(int(exposure), int(gross or 0))
        criteria.append(
            _criterion(
                "money_at_risk",
                "available",
                value=round(ratio, 6),
                score=_score_money_at_risk(int(exposure), int(gross or 0)),
                source=source,
                as_of=as_of,
            )
        )

    debt = channel_input.get("debt_age") or {}
    if debt.get("status") in {"available", "derived"} and debt.get("value") is not None:
        days = float(debt["value"])
        criteria.append(
            _criterion(
                "debt_age",
                debt.get("status", "derived"),
                value=round(days, 6),
                score=_score_debt_age(days),
                source=debt.get("source") or "reconciliation_results",
                as_of=debt.get("as_of") or as_of,
            )
        )
    else:
        criteria.append(_missing("debt_age"))

    third_party_share = channel_input.get("third_party_share")
    if third_party_share is None:
        criteria.append(_missing("third_party_dependence"))
    else:
        share = float(third_party_share)
        criteria.append(
            _criterion(
                "third_party_dependence",
                "derived",
                value=round(share, 6),
                score=_score_third_party(share),
                source=channel_input.get("third_party_source")
                or "merchant_channel_kpis",
                as_of=channel_input.get("third_party_as_of") or as_of,
            )
        )

    coverage = sum(
        item["weight"] for item in criteria if item["status"] != "missing"
    )
    weighted = sum(
        item["score"] * item["weight"]
        for item in criteria
        if item["score"] is not None
    )
    partial = _round2(weighted / 100.0) if coverage > 0 else None
    total = partial if coverage == 100 else None
    return {
        "channel_code": channel_input["channel_code"],
        "criteria": criteria,
        "coverage_weight": coverage,
        "partial_score": partial,
        "total_score": total,
        "rank": None,
    }


def _attach_ranks(channels: list[dict]) -> None:
    ranked = [channel for channel in channels if channel["total_score"] is not None]
    ranked.sort(key=lambda channel: (-channel["total_score"], channel["channel_code"]))
    for index, channel in enumerate(ranked, start=1):
        channel["rank"] = index


def _compare_score(channel: dict) -> float:
    if channel["total_score"] is not None:
        return float(channel["total_score"])
    if channel["partial_score"] is not None:
        return float(channel["partial_score"])
    return -1.0


def _pick_current(pairs: list[tuple[dict, dict]]) -> str | None:
    if not pairs:
        return None
    channel_input, _ = min(
        pairs,
        key=lambda pair: (
            -int(pair[0].get("gross_vnd") or 0),
            pair[1]["channel_code"],
        ),
    )
    return channel_input["channel_code"]


def _pick_best_alternative(
    pairs: list[tuple[dict, dict]], exclude_code: str | None
) -> dict | None:
    candidates = [
        (channel_input, score)
        for channel_input, score in pairs
        if score["channel_code"] != exclude_code
    ]
    if not candidates:
        return None
    _, score = min(
        candidates,
        key=lambda pair: (
            -_compare_score(pair[1]),
            -int(pair[0].get("gross_vnd") or 0),
            pair[1]["channel_code"],
        ),
    )
    return score


def _missing_keys(channels: list[dict]) -> list[str]:
    keys: set[str] = set()
    for channel in channels:
        for item in channel["criteria"]:
            if item["status"] == "missing":
                keys.add(item["key"])
    return sorted(keys)


def _recommend(
    pairs: list[tuple[dict, dict]]
) -> tuple[dict, dict | None]:
    if not pairs:
        return (
            {
                "status": "consider_switch_partial_evidence",
                "headline_vnd_delta": None,
                "missing": [],
                "reason_codes": ["NO_ALTERNATIVE"],
            },
            None,
        )

    current_code = _pick_current(pairs)
    current_score = next(
        score
        for _, score in pairs
        if score["channel_code"] == current_code
    )
    alternative = _pick_best_alternative(pairs, current_code)
    considered = [current_score]
    if alternative is not None:
        considered.append(alternative)

    missing = _missing_keys(considered)
    reasons: list[str] = []

    if alternative is None:
        reasons.append("NO_ALTERNATIVE")
        if current_score["coverage_weight"] < 100:
            status = "consider_switch_partial_evidence"
            reasons.append("PARTIAL_EVIDENCE")
        else:
            status = "keep_current"
        if missing:
            reasons.append("MISSING_CRITERIA")
    elif (
        current_score["coverage_weight"] < 100
        or alternative["coverage_weight"] < 100
    ):
        status = "consider_switch_partial_evidence"
        reasons.append("PARTIAL_EVIDENCE")
        if missing:
            reasons.append("MISSING_CRITERIA")
    else:
        gap = float(alternative["total_score"]) - float(
            current_score["total_score"]
        )
        if gap >= 10:
            status = "recommend_switch"
            reasons.append("SWITCH_GAP_AT_LEAST_10")
        else:
            status = "keep_current"
            reasons.append("KEEP_CURRENT_WITHIN_GAP")

    return (
        {
            "status": status,
            "headline_vnd_delta": None,
            "missing": missing,
            "reason_codes": reasons,
        },
        current_score,
    )


def _pick_top_channel(pairs: list[tuple[dict, dict]]) -> dict | None:
    if not pairs:
        return None
    _, score = min(
        pairs,
        key=lambda pair: (
            -_compare_score(pair[1]),
            -int(pair[0].get("gross_vnd") or 0),
            pair[1]["channel_code"],
        ),
    )
    return score


def build_vpbank_alternative(
    channel_input: dict, as_of: str
) -> dict | None:
    mapping = vpbank_alternative_for(channel_input.get("channel_code"))
    if mapping is None:
        return None
    product, kind = mapping
    info = VPBANK_PRODUCTS[product]
    gross_raw = channel_input.get("gross_vnd")
    orders_raw = channel_input.get("orders")
    estimated_fee: int | None = None
    delta: int | None = None
    effective_value: float | None = None

    if (
        gross_raw is not None
        and orders_raw is not None
        and int(orders_raw) > 0
    ):
        gross = max(0, int(gross_raw))
        orders = int(orders_raw)
        bps = int(info["fee_bps"])  # type: ignore[arg-type]
        variable = bps_fee(gross, bps) if bps > 0 else 0
        basis = info["fixed_basis"]
        if basis == "per_txn":
            fixed = int(info["fee_fixed_vnd"]) * orders  # type: ignore[arg-type]
        elif basis == "monthly":
            fixed = int(info["fee_fixed_vnd"])  # type: ignore[arg-type]
        else:
            fixed = 0
        estimated_fee = int(variable + fixed)
        deductions = channel_input.get("deductions_vnd")
        if deductions is not None:
            delta = estimated_fee - int(deductions)
        if gross > 0:
            effective_value = round(estimated_fee / gross, 6)

    criteria: list[dict] = []
    for key in CRITERIA_ORDER:
        if key == "effective_fee" and effective_value is not None:
            criteria.append(
                _criterion(
                    "effective_fee",
                    "derived",
                    value=effective_value,
                    score=_score_effective_fee(effective_value),
                    source=VPBANK_FEE_SOURCE,
                    as_of=VPBANK_FEE_DATE,
                )
            )
        else:
            criteria.append(_missing(key))

    coverage = sum(
        item["weight"] for item in criteria if item["status"] != "missing"
    )
    missing = [
        item["key"] for item in criteria if item["status"] == "missing"
    ]
    return {
        "product": product,
        "kind": kind,
        "fee_rate": info["fee_rate"],
        "fee_fixed_vnd": int(info["fee_fixed_vnd"]),  # type: ignore[arg-type]
        "fee_source": VPBANK_FEE_SOURCE,
        "payout_timing": VPBANK_PAYOUT_TIMING,
        "estimated_fee_vnd": estimated_fee,
        "vnd_delta_headline": delta,
        "coverage": {
            "coverage_weight": coverage,
            "missing": missing,
        },
        "criteria": criteria,
    }


def build_channel_scores_response(
    merchant_id: str, as_of: str, channel_inputs: dict
) -> dict:
    raw_channels = list(channel_inputs.get("channels") or [])
    pairs = [
        (channel, build_channel_score(channel, as_of))
        for channel in sorted(
            raw_channels, key=lambda item: str(item.get("channel_code") or "")
        )
    ]
    scores = [score for _, score in pairs]
    _attach_ranks(scores)

    recommendation, _ = _recommend(pairs)
    top = _pick_top_channel(pairs)
    vpbank_alternative = None
    if top is not None:
        top_input = next(
            channel
            for channel, score in pairs
            if score["channel_code"] == top["channel_code"]
        )
        vpbank_alternative = build_vpbank_alternative(top_input, as_of)
    if vpbank_alternative is not None:
        recommendation["headline_vnd_delta"] = vpbank_alternative[
            "vnd_delta_headline"
        ]

    return {
        "merchant_id": merchant_id,
        "as_of": as_of,
        "weights": {key: WEIGHTS[key] for key in CRITERIA_ORDER},
        "channels": scores,
        "recommendation": recommendation,
        "vpbank_alternative": vpbank_alternative,
    }


@dataclass(frozen=True)
class CriterionInput:
    value: float | int | None = None
    status: str | None = None
    source: str | None = None
    as_of: date | str | None = None


@dataclass(frozen=True)
class CriterionItem:
    key: str
    weight: int
    status: str
    value: float | int | None
    unit: str
    score: float | None
    source: str | None
    as_of: str | None


@dataclass(frozen=True)
class ChannelScore:
    channel_code: str
    criteria: tuple[CriterionItem, ...]
    coverage_weight: int
    partial_score: float | None
    total_score: float | None
    rank: int | None = None

    @property
    def missing(self) -> tuple[str, ...]:
        return tuple(
            sorted(item.key for item in self.criteria if item.status == "missing")
        )


@dataclass(frozen=True)
class ChannelRecommendation:
    status: str
    headline_vnd_delta: int | None
    missing: tuple[str, ...]
    reason_codes: tuple[str, ...]


@dataclass(frozen=True)
class VpbankAlternativeCoverage:
    coverage_weight: int
    missing: tuple[str, ...]


@dataclass(frozen=True)
class VpbankAlternative:
    product: str
    kind: str
    fee_rate: float
    fee_fixed_vnd: int
    fee_source: str
    payout_timing: str
    estimated_fee_vnd: int | None
    vnd_delta_headline: int | None
    coverage: VpbankAlternativeCoverage
    criteria: tuple[CriterionItem, ...]


def _format_as_of(value: date | datetime | str | None) -> str | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    text = str(value).strip()
    return text or None


def _as_key_map(value: Mapping[str, str] | str | None) -> dict[str, str]:
    if value is None:
        return {}
    if isinstance(value, str):
        return {key: value for key in CRITERIA_ORDER}
    result: dict[str, str] = {}
    for key, entry in value.items():
        if key in _CRITERION_ALIASES or key in WEIGHTS:
            result[_canonical_key(key)] = entry
    return result


def _build_criterion(
    key: str,
    value: object,
    status: str | None,
    source: str | None,
    item_as_of: date | datetime | str | None,
) -> CriterionItem:
    if value is not None and (isinstance(value, bool) or not isinstance(value, (int, float))):
        raise ValueError(f"{key} value must be a number or None")
    if status is None:
        status = "available" if value is not None else "missing"
    if status not in CRITERION_STATUSES:
        raise ValueError(f"{key} has invalid status: {status}")
    if status == "missing" or value is None:
        return CriterionItem(
            key=key,
            weight=WEIGHTS[key],
            status="missing",
            value=None,
            unit=UNITS[key],
            score=None,
            source=None,
            as_of=None,
        )
    score = round(interpolate_criterion(key, value), 2)
    return CriterionItem(
        key=key,
        weight=WEIGHTS[key],
        status=status,
        value=value,
        unit=UNITS[key],
        score=score,
        source=str(source) if source is not None else None,
        as_of=_format_as_of(item_as_of),
    )


def score_channel(
    channel_code: str | Mapping[str, object] = "",
    values: Mapping[str, object] | None = None,
    *,
    status: Mapping[str, str] | str | None = None,
    source: Mapping[str, str] | str | None = None,
    as_of: date | datetime | str | None = None,
    criteria: Mapping[str, object] | None = None,
) -> ChannelScore:
    if isinstance(channel_code, Mapping):
        if values is not None:
            raise ValueError("pass criteria either positionally or via values")
        values = channel_code
        channel_code = ""
    raw = criteria if criteria is not None else values
    if raw is None:
        raw = {}
    canonical_raw: dict[str, object] = {}
    for key, entry in raw.items():
        if key in _CRITERION_ALIASES or key in WEIGHTS:
            canonical_raw[_canonical_key(key)] = entry
    status_map = _as_key_map(status)
    source_map = _as_key_map(source)

    items: list[CriterionItem] = []
    coverage_weight = 0
    weighted_sum = 0.0
    has_score = False

    for key in CRITERIA_ORDER:
        entry = canonical_raw.get(key)
        item_status: str | None = None
        item_source: str | None = None
        item_as_of: date | datetime | str | None = None
        if isinstance(entry, CriterionInput):
            value = entry.value
            item_status = entry.status
            item_source = entry.source
            item_as_of = entry.as_of
        elif isinstance(entry, Mapping):
            value = entry.get("value")
            item_status = entry.get("status")  # type: ignore[assignment]
            item_source = entry.get("source")  # type: ignore[assignment]
            item_as_of = entry.get("as_of")  # type: ignore[assignment]
        else:
            value = entry
        if item_status is None:
            item_status = status_map.get(key)
        if item_source is None:
            item_source = source_map.get(key)
        if item_as_of is None:
            item_as_of = as_of

        item = _build_criterion(key, value, item_status, item_source, item_as_of)
        items.append(item)
        if item.status != "missing" and item.score is not None:
            coverage_weight += item.weight
            weighted_sum += item.score * item.weight
            has_score = True

    partial_score = round(weighted_sum / 100.0, 2) if has_score else None
    total_score = partial_score if coverage_weight == 100 else None
    return ChannelScore(
        channel_code=channel_code,
        criteria=tuple(items),
        coverage_weight=coverage_weight,
        partial_score=partial_score,
        total_score=total_score,
        rank=None,
    )


def score_criteria(
    values: Mapping[str, object] | None = None,
    *,
    status: Mapping[str, str] | str | None = None,
    source: Mapping[str, str] | str | None = None,
    as_of: date | datetime | str | None = None,
    channel_code: str = "",
) -> ChannelScore:
    return score_channel(
        channel_code, values, status=status, source=source, as_of=as_of
    )


def assign_ranks(scores: Sequence[ChannelScore]) -> tuple[ChannelScore, ...]:
    ranked = sorted(
        (score for score in scores if score.total_score is not None),
        key=lambda score: (-float(score.total_score or 0.0), score.channel_code),
    )
    ranks = {id(score): index for index, score in enumerate(ranked, start=1)}
    return tuple(replace(score, rank=ranks.get(id(score))) for score in scores)


def rank_channels(
    scores: Sequence[ChannelScore] | Mapping[str, ChannelScore],
) -> tuple[ChannelScore, ...]:
    entries = list(scores.values()) if isinstance(scores, Mapping) else list(scores)
    assigned = assign_ranks(entries)
    ranked = sorted(
        (score for score in assigned if score.rank is not None),
        key=lambda score: (score.rank or 0, score.channel_code),
    )
    unranked = sorted(
        (score for score in assigned if score.rank is None),
        key=lambda score: score.channel_code,
    )
    return tuple(ranked + unranked)


def _effective_fee_rate(score: ChannelScore) -> float | None:
    for item in score.criteria:
        if (
            item.key == "effective_fee"
            and item.status in ("available", "derived")
            and item.value is not None
        ):
            return float(item.value)
    return None


def estimated_fee_vnd(
    gross_vnd: int | None,
    fee_rate: float,
    fee_fixed_vnd: int = 0,
    *,
    transaction_count: int = 1,
) -> int | None:
    if gross_vnd is None:
        return None
    if gross_vnd < 0 or fee_fixed_vnd < 0 or transaction_count < 0:
        raise ValueError("gross_vnd, fee_fixed_vnd and transaction_count must be non-negative")
    amount = (
        Decimal(gross_vnd) * Decimal(str(fee_rate))
        + Decimal(fee_fixed_vnd) * Decimal(transaction_count)
    )
    return int(amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def vnd_delta(
    alternative_vnd: int | None,
    current_vnd: int | None,
) -> int | None:
    if alternative_vnd is None or current_vnd is None:
        return None
    return alternative_vnd - current_vnd


def headline_vnd_delta(
    current_vnd: int | None,
    alternative_vnd: int | None,
) -> int | None:
    return vnd_delta(alternative_vnd, current_vnd)


def _best_alternative_score(
    alternatives: Mapping[str, ChannelScore] | Sequence[ChannelScore] | None,
) -> ChannelScore | None:
    if not alternatives:
        return None
    entries = (
        list(alternatives.values())
        if isinstance(alternatives, Mapping)
        else list(alternatives)
    )
    if not entries:
        return None
    full = [
        score
        for score in entries
        if score.coverage_weight == 100 and score.total_score is not None
    ]
    if full:
        return sorted(
            full,
            key=lambda score: (-float(score.total_score or 0.0), score.channel_code),
        )[0]
    return sorted(
        entries,
        key=lambda score: (
            score.partial_score is None,
            -(float(score.partial_score or 0.0)),
            score.channel_code,
        ),
    )[0]


def recommend_channel(
    current: ChannelScore,
    alternatives: Mapping[str, ChannelScore] | Sequence[ChannelScore] | None = None,
    *,
    current_fee_vnd: int | None = None,
    alternative_fee_vnd: int | None = None,
    gross_vnd: int | None = None,
    gap_threshold: float = SWITCH_GAP_THRESHOLD,
) -> ChannelRecommendation:
    alternative = _best_alternative_score(alternatives)
    missing: tuple[str, ...] = ()
    if alternative is None:
        missing = current.missing
        if current.coverage_weight == 100 and current.total_score is not None:
            status = RECOMMENDATION_KEEP
            reasons = (REASON_NO_ALTERNATIVE,)
        else:
            status = RECOMMENDATION_PARTIAL
            reasons_list = [REASON_NO_ALTERNATIVE, REASON_PARTIAL_EVIDENCE]
            if missing:
                reasons_list.append(REASON_MISSING_CRITERIA)
            reasons = tuple(reasons_list)
        delta = None
    else:
        missing = tuple(sorted(set(current.missing) | set(alternative.missing)))
        both_full = (
            current.coverage_weight == 100
            and alternative.coverage_weight == 100
            and current.total_score is not None
            and alternative.total_score is not None
        )
        if not both_full:
            status = RECOMMENDATION_PARTIAL
            reasons_list = [REASON_PARTIAL_EVIDENCE]
            if missing:
                reasons_list.append(REASON_MISSING_CRITERIA)
            reasons = tuple(reasons_list)
        else:
            gap = float(alternative.total_score or 0.0) - float(
                current.total_score or 0.0
            )
            if gap >= gap_threshold:
                status = RECOMMENDATION_SWITCH
                reasons = (REASON_SWITCH_GAP,)
            else:
                status = RECOMMENDATION_KEEP
                reasons = (REASON_KEEP_WITHIN_GAP,)

        if current_fee_vnd is None and alternative_fee_vnd is None and gross_vnd is not None:
            current_rate = _effective_fee_rate(current)
            alternative_rate = _effective_fee_rate(alternative)
            if current_rate is not None and alternative_rate is not None:
                current_fee_vnd = estimated_fee_vnd(gross_vnd, current_rate)
                alternative_fee_vnd = estimated_fee_vnd(gross_vnd, alternative_rate)
        if current_fee_vnd is None or alternative_fee_vnd is None:
            delta = None
        else:
            delta = headline_vnd_delta(current_fee_vnd, alternative_fee_vnd)

    return ChannelRecommendation(
        status=status,
        headline_vnd_delta=delta,
        missing=missing,
        reason_codes=reasons,
    )


def vpbank_fee(product: str) -> dict[str, float | int]:
    if product not in VPBANK_FEE_TABLE:
        raise ValueError(f"unknown VPBank product: {product}")
    return dict(VPBANK_FEE_TABLE[product])


def vpbank_product_for_flow(
    flow: str,
    *,
    counter_card_product: str = "SmartPOS",
) -> str | None:
    key = flow.strip().lower().replace(" ", "_").replace("-", "_")
    if key in ("counter_card", "in_store_card", "pos_card"):
        if counter_card_product not in ("SmartPOS", "SoftPOS"):
            raise ValueError("counter_card_product must be SmartPOS or SoftPOS")
        return counter_card_product
    if key not in VPBANK_PRODUCT_BY_FLOW:
        raise ValueError(f"unknown payment flow: {flow}")
    return VPBANK_PRODUCT_BY_FLOW[key]


def estimate_vpbank_fee_vnd(
    product: str,
    gross_vnd: int | None,
    *,
    transaction_count: int = 1,
) -> int | None:
    info = VPBANK_PRODUCTS.get(product)
    if info is None:
        raise ValueError(f"unknown VPBank product: {product}")
    if gross_vnd is None:
        return None
    gross = max(0, int(gross_vnd))
    bps = int(info["fee_bps"])  # type: ignore[arg-type]
    variable = bps_fee(gross, bps) if bps > 0 else 0
    basis = info["fixed_basis"]
    fixed_value = int(info["fee_fixed_vnd"])  # type: ignore[arg-type]
    if basis == "per_txn":
        fixed = fixed_value * max(0, int(transaction_count))
    elif basis == "monthly":
        fixed = fixed_value if transaction_count > 0 else 0
    else:
        fixed = 0
    return int(variable + fixed)


def build_vpbank_alternative_dataclass(
    product: str,
    kind: str,
    score: ChannelScore,
    *,
    gross_vnd: int | None = None,
    transaction_count: int = 1,
    current_fee_vnd: int | None = None,
) -> VpbankAlternative:
    if kind not in ("replacement", "channel_shift"):
        raise ValueError(f"invalid VPBank alternative kind: {kind}")
    fee = vpbank_fee(product)
    fee_rate = float(fee["fee_rate"])
    fee_fixed_vnd = int(fee["fee_fixed_vnd"])
    estimated = estimate_vpbank_fee_vnd(
        product, gross_vnd, transaction_count=transaction_count
    )
    return VpbankAlternative(
        product=product,
        kind=kind,
        fee_rate=fee_rate,
        fee_fixed_vnd=fee_fixed_vnd,
        fee_source=VPBANK_FEE_SOURCE,
        payout_timing=VPBANK_PAYOUT_TIMING,
        estimated_fee_vnd=estimated,
        vnd_delta_headline=headline_vnd_delta(current_fee_vnd, estimated),
        coverage=VpbankAlternativeCoverage(
            coverage_weight=score.coverage_weight,
            missing=score.missing,
        ),
        criteria=score.criteria,
    )
