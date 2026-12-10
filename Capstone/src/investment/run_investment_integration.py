"""Execute completed-month investment analytics and gated corporate integration."""

from __future__ import annotations

import json
import sys
from pathlib import Path


CAPSTONE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CAPSTONE / "src"))

from integration.eligibility import integrate_corporate_and_investment  # noqa: E402
from investment.portfolio_engine import build_investment_results  # noqa: E402


def main() -> None:
    price_path = CAPSTONE / "data" / "processed" / "monthly-adjusted-prices-2021-09_to_2026-09.csv"
    corporate_path = CAPSTONE / "output" / "corporate-valuation-2026-10-29.json"
    investment = build_investment_results(price_path)
    corporate = json.loads(corporate_path.read_text(encoding="utf-8"))
    integration = integrate_corporate_and_investment(corporate, investment)
    output = CAPSTONE / "output"
    (output / "investment-analysis-2026-10-29.json").write_text(json.dumps(investment, indent=2) + "\n", encoding="utf-8")
    (output / "integration-analysis-2026-10-29.json").write_text(json.dumps(integration, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Meridian Investment and Integration Output", "",
        "**Status:** completed-month historical research; not an executable recommendation.", "",
        "## Core allocations", "",
    ]
    for label in ("base", "stress"):
        result = investment[label]["allocation"]
        weights = ", ".join(f"{name} {weight:.1%}" for name, weight in result["weights"].items())
        lines.append(f"- {label.title()}: {weights}; expected return {result['expected_return']:.2%}; volatility {result['volatility']:.2%}.")
    benchmark = investment["base"]["benchmark"]
    lines.extend([
        f"- Benchmark (60% VT / 40% LQD, base window): expected return {benchmark['expected_return']:.2%}; volatility {benchmark['volatility']:.2%}; reserve weight {benchmark['reserve_eligible_weight']:.1%}.",
        f"- Largest base-to-stress weight movement: {investment['largest_base_stress_weight_change']:.1%}; instability flag: {investment['allocation_instability_flag']}.",
        f"- Jointly feasible base-to-stress blend range: {investment['jointly_feasible_range']['lower']['stress_blend']:.0%} to {investment['jointly_feasible_range']['upper']['stress_blend']:.0%} stress blend.",
        "",
        "## Transaction-cost treatment",
        "",
        "- Base results use a 0 bp overlay. Costs are unverified and adjusted-price returns may already embed fund expenses.",
        *[f"- {row['cost_basis_points']} bp overlay: base {'feasible' if row['base_allocation'] else 'infeasible'}; stress {'feasible' if row['stress_allocation'] else 'infeasible'}." for row in investment['transaction_cost_sensitivity']],
    ])
    lines.extend(["", "## Hypothetical MCD research scenarios", "", "Each candidate uses identical weights in both the full 60-month and trailing-36-month MCD-inclusive estimates. `Jointly feasible` means it passes the simplified return and reserve screen in both windows at the 0 bp base overlay; it is still not executable.", "", "| Starting core weights | MCD | 60-month return | 36-month return | Jointly feasible | Direct issuer check |", "|---|---:|---:|---:|---:|---:|"])
    for item in integration["conditional_satellite_research"]:
        case = "Base 60-month" if item.get("allocation_case") == "base_core_weights" else "Stress 36-month"
        lines.append(f"| {case} | {item['mcd_weight']:.0%} | {item.get('full_60_month_return', 0):.2%} | {item.get('trailing_36_month_return', 0):.2%} | {item.get('financially_feasible', False)} | {item['issuer_constraint_pass']} |")
    lines.extend([
        "", "## Actual gate", "",
        f"- Actual permitted MCD weight: {integration['actual_permitted_mcd_weight']:.1%}",
        f"- Financial action: {integration['financial_action_recommendation']['action']} — {integration['financial_action_recommendation']['reason']}",
        f"- System approval: {integration['system_approval_recommendation']['status']} — {integration['system_approval_recommendation']['reason']}",
    ])
    lines.append("- Look-through MCD exposure, NAV, current holdings, liquidity, turnover, and other mandate evidence are missing; a direct issuer pass is not implementation approval.")
    (output / "investment-integration-2026-10-29.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
