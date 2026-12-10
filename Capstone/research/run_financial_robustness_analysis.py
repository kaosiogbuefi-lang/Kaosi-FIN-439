"""Generate the reproducible Meridian financial-robustness evidence files."""

from __future__ import annotations

import json
import sys
from pathlib import Path

CAPSTONE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAPSTONE / "src"))

from robustness_analysis import build_robustness_analysis  # noqa: E402


def money(value: float) -> str:
    return f"${value:,.2f}"


def main() -> None:
    result = build_robustness_analysis(
        CAPSTONE / "data" / "processed" / "monthly-adjusted-prices-2021-09_to_2026-09.csv",
        CAPSTONE / "data" / "raw" / "yahoo-MCD-daily-2026-10-29.json",
    )
    output = CAPSTONE / "output"
    (output / "financial-robustness-analysis.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    corporate = result["corporate"]
    threshold = corporate["reversal_thresholds"]
    lines = [
        "# Financial Robustness Analysis", "",
        "I tested analyst-defined stresses around the corrected October 29, 2026 valuation. These are sensitivities, not probability forecasts and not changes to the frozen baseline.", "",
        "## Corporate decision boundary", "",
        f"- Conservative value: {money(corporate['baseline']['conservative_intrinsic_value'])} per share.",
        f"- Current market price: {money(result['market_data_control']['engine_market_price'])} per share.",
        f"- 20% MOS maximum eligible price: {money(threshold['maximum_eligible_market_price'])}, a {threshold['market_price_change_required']:.2%} change from the current price.",
        f"- Required conservative value at the current price: {money(threshold['minimum_eligible_intrinsic_value'])}, a {threshold['intrinsic_value_change_required']:.2%} increase.",
        "",
        "| Sensitivity | Discount rate | Conservative value | MOS | TV contribution | Valuation screen | Evidence gate | Permitted MCD |",
        "|---|---:|---:|---:|---:|---|---|---:|",
        *[f"| {row['scenario']} | {row['wacc']:.4%} | {money(row['conservative_intrinsic_value'])} | {row['margin_of_safety']:.2%} | {row['terminal_value_contribution']:.2%} | {'Pass' if row['valuation_screen_pass'] else 'Fail'} | {row['corporate_evidence_gate']} | {row['permitted_mcd_allocation']:.0%} |" for row in corporate["sensitivities"]],
        "",
        "The WACC cases are direct discount-rate sensitivities. They hold CAPM inputs and capital weights constant, so the displayed 50 bp and 100 bp shocks equal the discount-rate movements used in valuation. The remaining-FY2026 cases vary only the valued stub FCFF estimate; their October 29 valuation date and all discount periods remain unchanged.",
        "",
        "## Sensitivity correction record",
        "",
        "| Case | Earlier indirect CAPM-input result | Corrected direct discount-rate result |",
        "|---|---:|---:|",
        "| WACC +50 bp | $206.81 per share at an approximately 41.31 bp WACC increase | $201.80 per share at an exact 50 bp WACC increase |",
        "| WACC -50 bp | $266.38 per share at an approximately 41.31 bp WACC decrease | $274.26 per share at an exact 50 bp WACC decrease |",
        "",
        "## Portfolio robustness", "",
        "| Window | Return headroom | Reserve headroom | Cost break-even | Volatility |",
        "|---|---:|---:|---:|---:|",
        *[f"| {row['window']} | {row['return_headroom']:.2%} | {row['reserve_headroom']:.2%} | {row['uniform_cost_break_even_basis_points']:.1f} bp | {row['volatility']:.2%} |" for row in result["portfolio"]["allocations"]],
        "",
        f"The base-to-stress allocation movement is {result['portfolio']['baseline_instability']['largest_weight_change']:.0%}; the inclusive 25% model threshold is triggered. The actual MCD allocation remains {result['integration']['actual_permitted_mcd_weight']:.0%}.",
        "",
        "## Current recommendation", "",
        f"- Financial action: {result['integration']['financial_action']['action']}.",
        f"- System recommendation: {result['integration']['system_recommendation']['status']}.",
        "- Research can continue, but no implementation is authorized because the corporate and mandate gates remain blocked.",
    ]
    (output / "financial-robustness-analysis.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(output / "financial-robustness-analysis.json")
    print(output / "financial-robustness-analysis.md")


if __name__ == "__main__":
    main()
