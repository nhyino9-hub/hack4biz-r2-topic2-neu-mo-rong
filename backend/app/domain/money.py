from __future__ import annotations


def require_non_negative(value: int, name: str) -> int:
    if value < 0:
        raise ValueError(f"{name} must be non-negative, got {value}")
    return value


def bps_fee(base: int, bps: int) -> int:
    require_non_negative(base, "base")
    require_non_negative(bps, "bps")
    return (base * bps + 5000) // 10000


def vat_from_gross(gross: int, vat_rate_bps: int) -> int:
    require_non_negative(gross, "gross")
    require_non_negative(vat_rate_bps, "vat_rate_bps")
    if vat_rate_bps == 0:
        return 0
    return (gross * vat_rate_bps) // (10000 + vat_rate_bps)
