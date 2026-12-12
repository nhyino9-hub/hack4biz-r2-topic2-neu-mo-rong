"""Recalculate the illustrative 3-year VPBank ROI model without dependencies."""
import json
from decimal import Decimal, ROUND_HALF_UP


def calculate(pool, adoption, inputs):
    active = [int((Decimal(pool) * Decimal(str(adoption)) * Decimal(str(r))).quantize(Decimal('1'), rounding=ROUND_HALF_UP)) for r in inputs['annual_ramp']]
    benefit_per_merchant = (
        inputs['incremental_casa_vnd_per_merchant'] * inputs['casa_spread']
        + inputs['credit_conversion'] * inputs['average_incremental_loan_vnd'] * inputs['credit_margin_after_risk']
        + inputs['bank_ops_hours_saved'] * inputs['bank_ops_vnd_per_hour']
    )
    annual = []
    for year, count in enumerate(active, start=1):
        benefit = count * benefit_per_merchant
        opex = inputs['fixed_opex_vnd_per_year'] + count * inputs['variable_opex_vnd_per_merchant_year']
        annual.append(dict(year=year, active_merchants=count, benefit_vnd=round(benefit), opex_vnd=opex,
                           net_cash_flow_vnd=round(benefit - opex),
                           discounted_net_cash_flow_vnd=(benefit - opex) / (1 + inputs['discount_rate']) ** year))
    benefits = sum(y['benefit_vnd'] for y in annual)
    costs = inputs['capex_year_0_vnd'] + sum(y['opex_vnd'] for y in annual)
    return dict(pool=pool, adoption=adoption, annual=annual, total_benefits_vnd=benefits,
                total_costs_vnd=costs, roi=(benefits - costs) / costs,
                npv_vnd=-inputs['capex_year_0_vnd'] + sum(y['discounted_net_cash_flow_vnd'] for y in annual),
                casa_year_3_vnd=active[-1] * inputs['incremental_casa_vnd_per_merchant'],
                merchant_hours_saved=sum(active) * inputs['merchant_weekly_baseline_hours'] * inputs['weeks_per_year'] * inputs['merchant_time_saved_ratio'])


def main():
    # Edit assumptions here, then regenerate roi_results.json and the document tables.
    inputs = dict(main_pool=2500, expansion_pool=10000, adoption_year_3=[0.2, 0.5, 0.8],
                  annual_ramp=[0.4, 0.75, 1.0], discount_rate=0.12, capex_year_0_vnd=7500000000,
                  fixed_opex_vnd_per_year=3000000000, variable_opex_vnd_per_merchant_year=200000,
                  incremental_casa_vnd_per_merchant=35000000, casa_spread=0.035,
                  credit_conversion=0.12, average_incremental_loan_vnd=300000000,
                  credit_margin_after_risk=0.035, bank_ops_hours_saved=3, bank_ops_vnd_per_hour=100000,
                  merchant_weekly_baseline_hours=6, weeks_per_year=52, merchant_time_saved_ratio=0.5,
                  fte_hours_per_year=1760)
    result = dict(
        status='Illustrative assumptions; verify Appendix B before locking submission',
        currency='VND', active_merchants_rounding='half up to integer before cash flows',
        assumptions=inputs,
        main=[calculate(inputs['main_pool'], a, inputs) for a in inputs['adoption_year_3']],
        expansion=[calculate(inputs['expansion_pool'], a, inputs) for a in inputs['adoption_year_3']],
    )
    assert all(row['annual'][-1]['active_merchants'] <= row['pool'] for row in result['main'] + result['expansion'])
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
