from __future__ import annotations

import unittest
from dataclasses import replace
from datetime import date

from app.domain.channel_scoring import (
    CRITERIA_ORDER,
    VPBANK_FEE_EFFECTIVE_DATE,
    VPBANK_FEE_SOURCE,
    VPBANK_FEE_TABLE,
    ChannelScore,
    assign_ranks,
    build_channel_score,
    estimated_fee_vnd,
    headline_vnd_delta,
    interpolate_criterion,
    rank_channels,
    recommend_channel,
    score_channel,
    vnd_delta,
    vpbank_fee,
    vpbank_product_for,
)


def _top_values() -> dict[str, float]:
    return {
        "fee_vs_contract": 1.0,
        "effective_fee": 0.003,
        "payout_speed": 0,
        "match_rate": 0.99,
        "money_at_risk": 0.0,
        "debt_age": 0,
        "third_party_dependence": 0.0,
    }


def _score_with_total(code: str, total: float, coverage: int = 100) -> ChannelScore:
    base = score_channel(code, _top_values())
    criteria = base.criteria
    if coverage < 100:
        target = 100 - coverage
        missing = []
        running = 0
        for item in criteria:
            if running < target:
                missing.append(replace(item, status="missing", value=None, score=None, source=None, as_of=None))
                running += item.weight
            else:
                missing.append(item)
        criteria = tuple(missing)
    return replace(
        replace(base, criteria=criteria),
        coverage_weight=coverage,
        partial_score=total,
        total_score=total if coverage == 100 else None,
    )


class ThresholdInterpolationTests(unittest.TestCase):
    def test_fee_vs_contract_piecewise_linear_and_clamped(self) -> None:
        self.assertEqual(interpolate_criterion("fee_vs_contract", 0.80), 100.0)
        self.assertEqual(interpolate_criterion("fee_vs_contract", 1.00), 100.0)
        self.assertEqual(interpolate_criterion("fee_vs_contract", 1.025), 87.5)
        self.assertEqual(interpolate_criterion("fee_vs_contract", 1.05), 75.0)
        self.assertEqual(interpolate_criterion("fee_vs_contract", 1.10), 50.0)
        self.assertEqual(interpolate_criterion("fee_vs_contract", 1.20), 25.0)
        self.assertEqual(interpolate_criterion("fee_vs_contract", 1.30), 0.0)
        self.assertEqual(interpolate_criterion("fee_vs_contract", 2.00), 0.0)

    def test_effective_fee_piecewise_linear_and_clamped(self) -> None:
        self.assertEqual(interpolate_criterion("effective_fee", 0.001), 100.0)
        self.assertEqual(interpolate_criterion("effective_fee", 0.003), 100.0)
        self.assertEqual(interpolate_criterion("effective_fee", 0.005), 92.5)
        self.assertEqual(interpolate_criterion("effective_fee", 0.007), 85.0)
        self.assertEqual(interpolate_criterion("effective_fee", 0.010), 70.0)
        self.assertEqual(interpolate_criterion("effective_fee", 0.020), 50.0)
        self.assertEqual(interpolate_criterion("effective_fee", 0.030), 30.0)
        self.assertEqual(interpolate_criterion("effective_fee", 0.050), 10.0)
        self.assertEqual(interpolate_criterion("effective_fee", 0.080), 0.0)
        self.assertEqual(interpolate_criterion("effective_fee", 0.200), 0.0)

    def test_payout_speed_piecewise_linear_and_clamped(self) -> None:
        self.assertEqual(interpolate_criterion("payout_speed", -1), 100.0)
        self.assertEqual(interpolate_criterion("payout_speed", 0), 100.0)
        self.assertEqual(interpolate_criterion("payout_speed", 1), 90.0)
        self.assertEqual(interpolate_criterion("payout_speed", 2), 75.0)
        self.assertEqual(interpolate_criterion("payout_speed", 4), 50.0)
        self.assertEqual(interpolate_criterion("payout_speed", 7), 25.0)
        self.assertEqual(interpolate_criterion("payout_speed", 10), 10.0)
        self.assertEqual(interpolate_criterion("payout_speed", 14), 0.0)
        self.assertEqual(interpolate_criterion("payout_speed", 30), 0.0)

    def test_match_rate_piecewise_linear_and_below_floor_is_zero(self) -> None:
        self.assertEqual(interpolate_criterion("match_rate", 0.60), 0.0)
        self.assertEqual(interpolate_criterion("match_rate", 0.69), 0.0)
        self.assertEqual(interpolate_criterion("match_rate", 0.70), 0.0)
        self.assertEqual(interpolate_criterion("match_rate", 0.75), 12.5)
        self.assertEqual(interpolate_criterion("match_rate", 0.80), 25.0)
        self.assertEqual(interpolate_criterion("match_rate", 0.90), 50.0)
        self.assertEqual(interpolate_criterion("match_rate", 0.95), 75.0)
        self.assertEqual(interpolate_criterion("match_rate", 0.98), 90.0)
        self.assertEqual(interpolate_criterion("match_rate", 0.985), 95.0)
        self.assertEqual(interpolate_criterion("match_rate", 0.99), 100.0)
        self.assertEqual(interpolate_criterion("match_rate", 1.00), 100.0)

    def test_money_at_risk_piecewise_linear_and_clamped(self) -> None:
        self.assertEqual(interpolate_criterion("money_at_risk", 0), 100.0)
        self.assertEqual(interpolate_criterion("money_at_risk", 0.01), 85.0)
        self.assertEqual(interpolate_criterion("money_at_risk", 0.02), 75.0)
        self.assertEqual(interpolate_criterion("money_at_risk", 0.03), 65.0)
        self.assertEqual(interpolate_criterion("money_at_risk", 0.05), 50.0)
        self.assertEqual(interpolate_criterion("money_at_risk", 0.10), 30.0)
        self.assertEqual(interpolate_criterion("money_at_risk", 0.20), 10.0)
        self.assertEqual(interpolate_criterion("money_at_risk", 0.25), 5.0)
        self.assertEqual(interpolate_criterion("money_at_risk", 0.30), 0.0)
        self.assertEqual(interpolate_criterion("money_at_risk", 0.50), 0.0)

    def test_debt_age_piecewise_linear_and_clamped(self) -> None:
        self.assertEqual(interpolate_criterion("debt_age", 0), 100.0)
        self.assertEqual(interpolate_criterion("debt_age", 3), 85.0)
        self.assertEqual(interpolate_criterion("debt_age", 5), 75.0)
        self.assertEqual(interpolate_criterion("debt_age", 7), 65.0)
        self.assertEqual(interpolate_criterion("debt_age", 14), 45.0)
        self.assertEqual(interpolate_criterion("debt_age", 30), 25.0)
        self.assertEqual(interpolate_criterion("debt_age", 60), 10.0)
        self.assertEqual(interpolate_criterion("debt_age", 90), 0.0)
        self.assertEqual(interpolate_criterion("debt_age", 120), 0.0)

    def test_third_party_share_piecewise_linear_and_clamped(self) -> None:
        self.assertEqual(interpolate_criterion("third_party_dependence", 0), 100.0)
        self.assertEqual(interpolate_criterion("third_party_dependence", 0.25), 80.0)
        self.assertEqual(interpolate_criterion("third_party_dependence", 0.50), 60.0)
        self.assertEqual(interpolate_criterion("third_party_dependence", 0.75), 40.0)
        self.assertEqual(interpolate_criterion("third_party_dependence", 0.90), 20.0)
        self.assertEqual(interpolate_criterion("third_party_dependence", 1.0), 0.0)
        self.assertEqual(interpolate_criterion("third_party_dependence", 1.5), 0.0)
        self.assertEqual(interpolate_criterion("third_party_share", 0.5), 60.0)


class ScoreAggregationTests(unittest.TestCase):
    def test_full_coverage_scores_all_criteria_and_total_equals_partial(self) -> None:
        score = score_channel("WEB", _top_values(), as_of=date(2026, 12, 2))
        self.assertEqual(score.channel_code, "WEB")
        self.assertEqual([item.key for item in score.criteria], list(CRITERIA_ORDER))
        self.assertEqual(score.coverage_weight, 100)
        self.assertEqual(score.partial_score, 100.0)
        self.assertEqual(score.total_score, 100.0)
        self.assertTrue(all(item.status == "available" for item in score.criteria))
        self.assertTrue(all(item.score == 100.0 for item in score.criteria))
        self.assertTrue(all(item.as_of == "2026-12-02" for item in score.criteria))

    def test_missing_criterion_makes_total_null_and_partial_uses_100_denominator(self) -> None:
        values = _top_values()
        values["match_rate"] = None
        score = score_channel("WEB", values)
        self.assertEqual(score.coverage_weight, 80)
        self.assertIsNone(score.total_score)
        self.assertEqual(score.partial_score, 80.0)
        missing = next(item for item in score.criteria if item.key == "match_rate")
        self.assertEqual(missing.status, "missing")
        self.assertIsNone(missing.value)
        self.assertIsNone(missing.score)
        self.assertIsNone(missing.source)
        self.assertIsNone(missing.as_of)
        self.assertEqual(score.missing, ("match_rate",))

    def test_partial_score_does_not_renormalize_and_rounds_to_two_decimals(self) -> None:
        values = _top_values()
        values["fee_vs_contract"] = 1.05
        values["match_rate"] = None
        score = score_channel("WEB", values)
        self.assertEqual(score.coverage_weight, 80)
        self.assertIsNone(score.total_score)
        self.assertEqual(score.partial_score, 76.25)

    def test_all_missing_has_zero_coverage_and_null_scores(self) -> None:
        score = score_channel("WEB", {})
        self.assertEqual(score.coverage_weight, 0)
        self.assertIsNone(score.partial_score)
        self.assertIsNone(score.total_score)
        self.assertEqual(len(score.missing), len(CRITERIA_ORDER))

    def test_missing_status_ignores_value_and_derived_status_counts_coverage(self) -> None:
        values = _top_values()
        status = {key: "derived" for key in CRITERIA_ORDER}
        status["debt_age"] = "missing"
        score = score_channel("WEB", values, status=status, source="kpi", as_of="2026-12-02")
        self.assertEqual(score.coverage_weight, 95)
        self.assertIsNone(score.total_score)
        self.assertEqual(score.partial_score, 95.0)
        debt = next(item for item in score.criteria if item.key == "debt_age")
        self.assertEqual(debt.status, "missing")
        self.assertIsNone(debt.value)
        self.assertIsNone(debt.score)
        self.assertIsNone(debt.source)
        self.assertIsNone(debt.as_of)

    def test_criteria_input_objects_and_aliases_are_supported(self) -> None:
        from app.domain.channel_scoring import CriterionInput

        values = {
            "fee_vs_contract": CriterionInput(1.0, status="derived", source="contract", as_of="2026-12-01"),
            "effective_fee_rate": 0.003,
            "payout_days": 0,
            "match_rate": 0.99,
            "money_at_risk": 0.0,
            "debt_age": 0,
            "third_party_share": 0.0,
        }
        score = score_channel("WEB", values, as_of="2026-12-02")
        self.assertEqual(score.total_score, 100.0)
        fee = next(item for item in score.criteria if item.key == "fee_vs_contract")
        self.assertEqual(fee.status, "derived")
        self.assertEqual(fee.source, "contract")
        self.assertEqual(fee.as_of, "2026-12-01")

    def test_unknown_criterion_key_raises(self) -> None:
        with self.assertRaises(ValueError):
            interpolate_criterion("not_a_criterion", 1)


class RankingTests(unittest.TestCase):
    def test_rank_orders_full_coverage_desc_and_ties_by_channel_code(self) -> None:
        high = score_channel("WEB", _top_values())
        values = _top_values()
        values["match_rate"] = 0.98
        lower = score_channel("POS", values)
        partial_values = _top_values()
        partial_values["match_rate"] = None
        partial = score_channel("COD", partial_values)

        assigned = assign_ranks([lower, partial, high])
        ranks = {score.channel_code: score.rank for score in assigned}
        self.assertEqual(ranks, {"WEB": 1, "POS": 2, "COD": None})

        ranked = rank_channels([lower, partial, high])
        self.assertEqual([score.channel_code for score in ranked[:2]], ["WEB", "POS"])
        self.assertEqual(ranked[0].rank, 1)
        self.assertEqual(ranked[1].rank, 2)
        self.assertIsNone(ranked[2].rank)

    def test_equal_totals_break_tie_by_channel_code_ascending(self) -> None:
        a = score_channel("A", _top_values())
        b = score_channel("B", _top_values())
        assigned = assign_ranks([b, a])
        self.assertEqual([(s.channel_code, s.rank) for s in assigned], [("B", 2), ("A", 1)])
        ranked = rank_channels([b, a])
        self.assertEqual([(s.channel_code, s.rank) for s in ranked], [("A", 1), ("B", 2)])


class RecommendationTests(unittest.TestCase):
    def test_gap_at_least_10_recommends_switch(self) -> None:
        current = _score_with_total("WEB", 85.0)
        alternative = _score_with_total("MOMO", 95.0)
        rec = recommend_channel(current, [alternative])
        self.assertEqual(rec.status, "recommend_switch")
        self.assertEqual(rec.reason_codes, ("SWITCH_GAP_AT_LEAST_10",))
        self.assertEqual(rec.missing, ())

    def test_gap_below_10_keeps_current(self) -> None:
        current = _score_with_total("WEB", 85.0)
        alternative = _score_with_total("MOMO", 94.99)
        rec = recommend_channel(current, [alternative])
        self.assertEqual(rec.status, "keep_current")
        self.assertEqual(rec.reason_codes, ("KEEP_CURRENT_WITHIN_GAP",))

    def test_partial_coverage_never_keeps_or_switches(self) -> None:
        values = _top_values()
        values["match_rate"] = None
        current = score_channel("WEB", values)
        alternative = _score_with_total("MOMO", 95.0)
        rec = recommend_channel(current, [alternative])
        self.assertEqual(rec.status, "consider_switch_partial_evidence")
        self.assertEqual(rec.missing, ("match_rate",))
        self.assertIn("PARTIAL_EVIDENCE", rec.reason_codes)
        self.assertIn("MISSING_CRITERIA", rec.reason_codes)

    def test_missing_criteria_are_union_sorted_and_deduplicated(self) -> None:
        current_values = _top_values()
        current_values["match_rate"] = None
        current = score_channel("WEB", current_values)
        alt_values = _top_values()
        alt_values["debt_age"] = None
        alt_values["match_rate"] = None
        alternative = score_channel("MOMO", alt_values)
        rec = recommend_channel(current, [alternative])
        self.assertEqual(rec.status, "consider_switch_partial_evidence")
        self.assertEqual(rec.missing, ("debt_age", "match_rate"))
        self.assertEqual(list(rec.missing), sorted(set(rec.missing)))

    def test_no_alternative_rules(self) -> None:
        full = score_channel("WEB", _top_values())
        self.assertEqual(
            recommend_channel(full, []).status,
            "keep_current",
        )
        self.assertEqual(
            recommend_channel(full, []).reason_codes,
            ("NO_ALTERNATIVE",),
        )

        values = _top_values()
        values["debt_age"] = None
        partial = score_channel("WEB", values)
        rec = recommend_channel(partial, [])
        self.assertEqual(rec.status, "consider_switch_partial_evidence")
        self.assertEqual(rec.missing, ("debt_age",))
        self.assertEqual(
            rec.reason_codes,
            ("NO_ALTERNATIVE", "PARTIAL_EVIDENCE", "MISSING_CRITERIA"),
        )

    def test_headline_vnd_delta_is_alternative_minus_current_signed(self) -> None:
        current = _score_with_total("WEB", 85.0)
        alternative = _score_with_total("MOMO", 95.0)
        rec = recommend_channel(
            current,
            [alternative],
            current_fee_vnd=17_600,
            alternative_fee_vnd=8_500,
        )
        self.assertEqual(rec.headline_vnd_delta, -9_100)

        via_gross_values = _top_values()
        via_gross_values["effective_fee"] = 0.0176
        current_by_rate = score_channel("WEB", via_gross_values)
        alt_values = _top_values()
        alt_values["effective_fee"] = 0.0085
        alternative_by_rate = score_channel("MOMO", alt_values)
        rec_by_rate = recommend_channel(
            current_by_rate,
            [alternative_by_rate],
            gross_vnd=1_000_000,
        )
        self.assertEqual(rec_by_rate.headline_vnd_delta, -9_100)

        missing_fee = recommend_channel(current, [alternative], current_fee_vnd=17_600)
        self.assertIsNone(missing_fee.headline_vnd_delta)


class VpbankAndVndHelperTests(unittest.TestCase):
    def test_vpbank_fee_table_constants_with_source_and_date(self) -> None:
        self.assertEqual(VPBANK_FEE_SOURCE, "vpbank_published_2026-08-01")
        self.assertEqual(VPBANK_FEE_EFFECTIVE_DATE, "2026-08-01")
        self.assertEqual(
            VPBANK_FEE_TABLE,
            {
                "MerchantQR": {"fee_rate": 0.003, "fee_fixed_vnd": 0},
                "EcomPay": {"fee_rate": 0.007, "fee_fixed_vnd": 1500},
                "SmartPOS": {"fee_rate": 0.0, "fee_fixed_vnd": 200000},
                "SoftPOS": {"fee_rate": 0.0, "fee_fixed_vnd": 50000},
            },
        )
        self.assertEqual(vpbank_fee("MerchantQR")["fee_rate"], 0.003)
        with self.assertRaises(ValueError):
            vpbank_fee("Unknown")

    def test_estimated_fee_vnd_is_integer_vnd(self) -> None:
        self.assertEqual(estimated_fee_vnd(1_000_000, 0.007, 1500), 8_500)
        self.assertEqual(estimated_fee_vnd(1_000_000, 0.003, 1500), 4_500)
        self.assertIsNone(estimated_fee_vnd(None, 0.007, 1500))
        self.assertEqual(estimated_fee_vnd(1_000_000, 0.007, 1500, transaction_count=2), 10_000)

    def test_vnd_delta_helpers_sign_and_none(self) -> None:
        self.assertEqual(vnd_delta(8_500, 17_600), -9_100)
        self.assertEqual(headline_vnd_delta(17_600, 8_500), -9_100)
        self.assertEqual(headline_vnd_delta(8_500, 17_600), 9_100)
        self.assertIsNone(vnd_delta(None, 17_600))
        self.assertIsNone(headline_vnd_delta(17_600, None))

    def test_vpbank_product_mapping_for_flows(self) -> None:
        self.assertEqual(vpbank_product_for("WEB"), ("EcomPay", "replacement"))
        self.assertEqual(vpbank_product_for("QR"), ("MerchantQR", "replacement"))
        self.assertEqual(vpbank_product_for("POS"), ("SmartPOS", "replacement"))
        self.assertEqual(vpbank_product_for("SOFTPOS"), ("SoftPOS", "replacement"))
        self.assertIsNone(vpbank_product_for("COD"))
        self.assertIsNone(vpbank_product_for("SHOPEE"))
        self.assertIsNone(vpbank_product_for("UNKNOWN_CHANNEL"))

    def test_build_channel_score_uses_threshold_table(self) -> None:
        channel_input = {
            "channel_code": "WEB",
            "effective_fee_rate": 0.007,
            "contract_fee_rate": 0.007,
            "avg_settlement_days": 4,
            "match_rate": 0.95,
            "open_exposure_vnd": 50_000,
            "gross_vnd": 1_000_000,
            "debt_age": {"status": "derived", "value": 7, "source": "reconciliation_results"},
            "third_party_share": 0.5,
            "orders": 10,
        }
        score = build_channel_score(channel_input, "2026-12-02")
        criteria = {item["key"]: item for item in score["criteria"]}
        self.assertEqual(criteria["fee_vs_contract"]["score"], 100.0)
        self.assertEqual(criteria["effective_fee"]["score"], 85.0)
        self.assertEqual(criteria["payout_speed"]["score"], 50.0)
        self.assertEqual(criteria["match_rate"]["score"], 75.0)
        self.assertEqual(criteria["money_at_risk"]["score"], 50.0)
        self.assertEqual(criteria["debt_age"]["score"], 65.0)
        self.assertEqual(criteria["third_party_dependence"]["score"], 60.0)
        self.assertEqual(score["coverage_weight"], 100)
        self.assertEqual(score["total_score"], round(
            (100 * 15 + 85 * 15 + 50 * 20 + 75 * 20 + 50 * 15 + 65 * 5 + 60 * 10) / 100,
            2,
        ))

        missing_input = {**channel_input, "contract_fee_rate": None}
        missing_score = build_channel_score(missing_input, "2026-12-02")
        self.assertEqual(missing_score["coverage_weight"], 85)
        self.assertIsNone(missing_score["total_score"])
        self.assertIsNotNone(missing_score["partial_score"])


if __name__ == "__main__":
    unittest.main()
