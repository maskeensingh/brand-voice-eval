"""Editable-assumptions ROI calculator (zero fabricated customer data).

Plug in real numbers from a discovery call to test whether a pilot or recurring
VoiceQA plan makes economic sense for a specific B2B SaaS team.
"""

from __future__ import annotations

import argparse
import json


def calculate_roi(
    docs_per_month: float,
    minutes_saved_per_doc: float,
    reviewer_hourly_cost_usd: float,
    factual_incidents_per_year: float,
    estimated_cost_per_incident_usd: float,
    incident_reduction_fraction: float,
    monthly_subscription_usd: float,
    pilot_fee_usd: float,
) -> dict[str, float]:
    hours_saved_month = (docs_per_month * minutes_saved_per_doc) / 60.0
    labor_savings_month = hours_saved_month * reviewer_hourly_cost_usd
    labor_savings_year = labor_savings_month * 12.0
    incident_savings_year = (
        factual_incidents_per_year
        * estimated_cost_per_incident_usd
        * incident_reduction_fraction
    )
    total_annual_benefit = labor_savings_year + incident_savings_year
    annual_tool_cost = monthly_subscription_usd * 12.0
    net_year1 = total_annual_benefit - annual_tool_cost - pilot_fee_usd
    monthly_net_steady = (total_annual_benefit / 12.0) - monthly_subscription_usd
    payback_months = (
        pilot_fee_usd / monthly_net_steady if monthly_net_steady > 0 else float("inf")
    )
    return {
        "hours_saved_per_month": round(hours_saved_month, 2),
        "labor_savings_per_year_usd": round(labor_savings_year, 2),
        "incident_savings_per_year_usd": round(incident_savings_year, 2),
        "total_annual_benefit_usd": round(total_annual_benefit, 2),
        "annual_subscription_cost_usd": round(annual_tool_cost, 2),
        "pilot_fee_usd": round(pilot_fee_usd, 2),
        "net_year1_value_usd": round(net_year1, 2),
        "steady_state_payback_months": round(payback_months, 2) if payback_months != float("inf") else -1.0,
    }


def main() -> None:
    p = argparse.ArgumentParser(description="Editable ROI calculator for VoiceQA hypotheses.")
    p.add_argument("--docs-per-month", type=float, required=True, help="PRs/docs/changelogs reviewed monthly")
    p.add_argument("--minutes-saved", type=float, required=True, help="Editor/engineer minutes saved per doc")
    p.add_argument("--hourly-cost", type=float, required=True, help="Loaded hourly cost of reviewer ($)")
    p.add_argument("--incidents-per-year", type=float, default=0.0, help="Factual/compliance doc errors per year")
    p.add_argument("--cost-per-incident", type=float, default=0.0, help="Avg cost of one bad claim ($)")
    p.add_argument("--incident-reduction", type=float, default=0.5, help="Fraction of incidents caught (0..1)")
    p.add_argument("--monthly-price", type=float, default=499.0, help="Hypothetical monthly SaaS fee ($)")
    p.add_argument("--pilot-fee", type=float, default=3000.0, help="Hypothetical 2-week pilot fee ($)")
    args = p.parse_args()

    out = calculate_roi(
        docs_per_month=args.docs_per_month,
        minutes_saved_per_doc=args.minutes_saved,
        reviewer_hourly_cost_usd=args.hourly_cost,
        factual_incidents_per_year=args.incidents_per_year,
        estimated_cost_per_incident_usd=args.cost_per_incident,
        incident_reduction_fraction=args.incident_reduction,
        monthly_subscription_usd=args.monthly_price,
        pilot_fee_usd=args.pilot_fee,
    )
    print(json.dumps({"inputs": vars(args), "outputs": out, "disclaimer": "Illustrative model from user-supplied assumptions only."}, indent=2))


if __name__ == "__main__":
    main()
