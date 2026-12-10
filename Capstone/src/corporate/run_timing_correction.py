"""Recalculate Meridian outputs after the October 29, 2026 DCF timing correction."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


CAPSTONE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CAPSTONE / "src"))

from ai.workflow import run_authorized_analyst_stress_scenario  # noqa: E402
from corporate.fcff_engine import run_corporate_valuation  # noqa: E402
from integration.eligibility import integrate_corporate_and_investment  # noqa: E402
from investment.portfolio_engine import build_investment_results  # noqa: E402


def summary(corporate: dict[str, Any], integration: dict[str, Any]) -> dict[str, Any]:
    scenarios = corporate["scenarios"]
    return {
        "valuation_timing": corporate.get("valuation_timing"),
        "scenario_values_per_share": {name: value["per_share"] for name, value in scenarios.items()},
        "conservative": {
            "pv_explicit": scenarios["conservative"]["pv_explicit"],
            "pv_terminal": scenarios["conservative"]["pv_terminal"],
            "terminal_value_contribution": scenarios["conservative"]["terminal_value_contribution"],
            "enterprise_value": scenarios["conservative"]["enterprise_value"],
            "equity_value": scenarios["conservative"]["bridge"]["equity_value"],
            "intrinsic_value_per_share": corporate["conservative_intrinsic_value"],
        },
        "reverse_dcf_uniform_growth_shift": corporate["reverse_dcf_uniform_growth_shift"],
        "margin_of_safety": corporate["margin_of_safety"],
        "corporate_eligibility": corporate["eligibility_status"],
        "permitted_mcd_allocation": integration["actual_permitted_mcd_weight"],
        "financial_action": integration["financial_action_recommendation"]["action"],
        "system_recommendation": integration["system_approval_recommendation"]["status"],
    }


def money(value: float) -> str:
    return f"${value:,.1f}M"


def per_share(value: float) -> str:
    return f"${value:,.2f}"


def pct(value: float | None) -> str:
    return "Not bracketed" if value is None else f"{value:.2%}"


def write_markdown(record: dict[str, Any], destination: Path) -> None:
    before, after = record["before"], record["after"]
    before_c, after_c = before["conservative"], after["conservative"]
    before_ai, after_ai = record["ai_downside_stress"]["before"], record["ai_downside_stress"]["after"]
    lines = [
        "# Valuation Timing Correction", "",
        "I corrected the FCFF valuation date from an implicit December 31, 2025-style annual convention to an October 29, 2026 convention. This change does not add new information or alter the operating, WACC, bridge, portfolio, evidence, or mandate assumptions.", "",
        "## Convention", "",
        f"The first cash flow is the remaining {after['valuation_timing']['stub_days']}-day FY2026 stub, from October 30 through December 31, 2026. It is {after['valuation_timing']['stub_year_fraction']:.6f} of the full-year FY2026 analyst FCFF estimate and is discounted for the same {after['valuation_timing']['stub_year_fraction']:.6f} years. FY2027 through FY2030 are full fiscal-year FCFF forecasts discounted at 1.172603, 2.172603, 3.172603, and 4.172603 years, respectively. Terminal value is measured at December 31, 2030 and discounted for 4.172603 years.", "",
        "The June 30 cash, debt fair-value, and common-share figures remain the latest filed pre-cutoff proxies. I have not represented them as October 29 facts. The latest filing provides H1 results but not a reported October 29 operating position or a disclosed Q4 FCFF forecast, so the FY2026 stub is a disclosed analyst time apportionment rather than an observed interim cash flow.", "",
        "## Before and after", "",
        "| Measure | Previous annual-timing baseline | Corrected October 29 convention | Why it changed or remained unchanged |",
        "|---|---:|---:|---|",
        "| Forecast periods | FY2026-FY2030 full-year FCFF | FY2026 remaining stub plus FY2027-FY2030 full years | Cash flows before October 29 are excluded from value. |",
        "| Discounting exponents | 1.000000 to 5.000000 | 0.172603 to 4.172603 | Each payment is discounted from October 29 to its fiscal year-end. |",
        f"| Conservative explicit PV | {money(before_c['pv_explicit'])} | {money(after_c['pv_explicit'])} | The first row includes only the remaining FY2026 cash flow, while later rows have shorter discount periods. |",
        f"| Conservative terminal PV | {money(before_c['pv_terminal'])} | {money(after_c['pv_terminal'])} | Terminal cash flow is still based on full FY2030 FCFF, but is discounted from December 31, 2030 to October 29, 2026. |",
        f"| Terminal value / enterprise value | {pct(before_c['terminal_value_contribution'])} | {pct(after_c['terminal_value_contribution'])} | Timing changes the relative present values, not terminal-growth or WACC assumptions. |",
        f"| Conservative enterprise value | {money(before_c['enterprise_value'])} | {money(after_c['enterprise_value'])} | Result of the revised explicit and terminal present values. |",
        f"| Conservative equity value | {money(before_c['equity_value'])} | {money(after_c['equity_value'])} | The debt, cash, lease, and non-operating-asset bridge is unchanged. |",
        f"| Conservative value per share | {per_share(before_c['intrinsic_value_per_share'])} | {per_share(after_c['intrinsic_value_per_share'])} | Enterprise value changes; the June 30 common-share proxy is unchanged. |",
        f"| Base value per share | {per_share(before['scenario_values_per_share']['base'])} | {per_share(after['scenario_values_per_share']['base'])} | Same timing convention applied consistently. |",
        f"| Optimistic value per share | {per_share(before['scenario_values_per_share']['optimistic'])} | {per_share(after['scenario_values_per_share']['optimistic'])} | Same timing convention applied consistently. |",
        f"| Reverse DCF uniform growth shift | {pct(before['reverse_dcf_uniform_growth_shift'])} | {pct(after['reverse_dcf_uniform_growth_shift'])} | The target is unchanged, but the valuation function now discounts from October 29. |",
        f"| Margin of safety | {pct(before['margin_of_safety'])} | {pct(after['margin_of_safety'])} | The market price remains $257.38; intrinsic value changes under the corrected timing. |",
        f"| Corporate eligibility | {before['corporate_eligibility']} | {after['corporate_eligibility']} | Evidence blockers remain unresolved. |",
        f"| Permitted MCD allocation | {pct(before['permitted_mcd_allocation'])} | {pct(after['permitted_mcd_allocation'])} | The deterministic evidence gate remains binding. |",
        f"| Financial action | {before['financial_action']} | {after['financial_action']} | No change while the corporate gate blocks MCD. |",
        f"| System recommendation | {before['system_recommendation']} | {after['system_recommendation']} | No change while corporate and mandate evidence are incomplete. |",
        "",
        "## AI-assisted analyst downside stress", "",
        "The original Purdue interactions, raw responses, rejection record, and timestamps are preserved without change. The 45% to 44% first-year operating-margin case remains an analyst-defined downside stress, not management guidance or a filing-supported forecast. Under the corrected timing convention, only the remaining FY2026 portion of its full-year FCFF effect is valued as a stub; FY2027-FY2030 are unchanged by the year-one margin change.", "",
        "| Measure | Previous stress output | Corrected stress output |",
        "|---|---:|---:|",
        f"| FY2026 full-year FCFF | {money(before_ai['full_year_fcff'])} | {money(after_ai['full_year_fcff'])} |",
        f"| FY2026 remaining-stub FCFF | Not separately reported | {money(after_ai['fcff'])} |",
        f"| Intrinsic value per share | {per_share(before_ai['intrinsic_value_per_share'])} | {per_share(after_ai['intrinsic_value_per_share'])} |",
        f"| Margin of safety | {pct(before_ai['margin_of_safety'])} | {pct(after_ai['margin_of_safety'])} |",
        f"| Corporate eligibility | {before_ai['corporate_eligibility']} | {after_ai['corporate_eligibility']} |",
        f"| Permitted MCD allocation | {pct(before_ai['permitted_mcd_allocation'])} | {pct(after_ai['permitted_mcd_allocation'])} |",
        "",
        "## Preserved locked-test history", "",
        "The existing Locked Changed-Input Record and its pre-run prediction remain unchanged. They reference the previous annual-timing financial baseline and must not be treated as a replacement prediction for this corrected baseline. No locked changed-input execution occurred in this correction.",
    ]
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    output = CAPSTONE / "output"
    previous_corporate = json.loads((output / "corporate-valuation-2026-10-29.json").read_text(encoding="utf-8"))
    previous_integration = json.loads((output / "integration-analysis-2026-10-29.json").read_text(encoding="utf-8"))
    previous_ai = json.loads((output / "ai-proposal-review-and-correction-2026-12-09.json").read_text(encoding="utf-8"))

    price_path = CAPSTONE / "data" / "processed" / "monthly-adjusted-prices-2021-09_to_2026-09.csv"
    investment = build_investment_results(price_path)
    corporate = run_corporate_valuation()
    integration = integrate_corporate_and_investment(corporate, investment)
    corrected_ai = run_authorized_analyst_stress_scenario(
        previous_ai["correction_validation"], previous_ai["authorization"], investment
    )
    if not corrected_ai["applied"]:
        raise RuntimeError(corrected_ai["reason"])

    before_ai_scenario = previous_ai["authorized_analyst_stress"]
    after_ai_scenario = corrected_ai["corporate"]["scenarios"][corrected_ai["corporate"]["decision_scenario"]]
    record = {
        "component": "valuation_timing_correction",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "decision_cutoff": "2026-10-29",
        "classification": "ordinary valuation correction; not the official locked changed-input test",
        "preserved_records": [
            "output/ai-actual-interaction-2026-12-08.json",
            "output/ai-corrective-interaction-2026-12-08.json",
            "output/ai-proposal-review-and-correction-2026-12-09.json",
            "docs/locked-changed-input-record-2026-12-10.md",
        ],
        "before": summary(previous_corporate, previous_integration),
        "after": summary(corporate, integration),
        "ai_downside_stress": {
            "classification": "analyst_defined_first_year_operating_margin_stress_not_management_guidance",
            "input": {"original": 0.45, "stress": 0.44, "units": "percent_of_revenue", "years_two_to_five": "unchanged"},
            "before": {
                "full_year_fcff": before_ai_scenario["fcff_by_year_usd_millions"][0]["fcff"],
                "intrinsic_value_per_share": before_ai_scenario["intrinsic_value_per_share"],
                "margin_of_safety": before_ai_scenario["margin_of_safety"],
                "corporate_eligibility": before_ai_scenario["corporate_eligibility"],
                "permitted_mcd_allocation": before_ai_scenario["permitted_mcd_allocation"],
            },
            "after": {
                "full_year_fcff": after_ai_scenario["rows"][0]["full_year_fcff"],
                "fcff": after_ai_scenario["rows"][0]["fcff"],
                "intrinsic_value_per_share": corrected_ai["corporate"]["conservative_intrinsic_value"],
                "margin_of_safety": corrected_ai["corporate"]["margin_of_safety"],
                "corporate_eligibility": corrected_ai["corporate"]["eligibility_status"],
                "permitted_mcd_allocation": corrected_ai["integration"]["actual_permitted_mcd_weight"],
            },
        },
        "portfolio_results_preserved": investment == json.loads((output / "investment-analysis-2026-10-29.json").read_text(encoding="utf-8")),
    }
    (output / "corporate-valuation-2026-10-29.json").write_text(json.dumps(corporate, indent=2) + "\n", encoding="utf-8")
    (output / "investment-analysis-2026-10-29.json").write_text(json.dumps(investment, indent=2) + "\n", encoding="utf-8")
    (output / "integration-analysis-2026-10-29.json").write_text(json.dumps(integration, indent=2) + "\n", encoding="utf-8")
    json_path = output / "valuation-timing-correction.json"
    markdown_path = output / "valuation-timing-correction.md"
    json_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    write_markdown(record, markdown_path)
    print(json_path)
    print(markdown_path)


if __name__ == "__main__":
    main()
