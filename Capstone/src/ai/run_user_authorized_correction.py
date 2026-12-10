"""Record and run the user-authorized, AI-assisted analyst downside stress.

This is not the locked changed-input record.  It documents an ordinary,
traceable analyst scenario that leaves the original valuation untouched.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sys


CAPSTONE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CAPSTONE / "src"))

from ai.workflow import run_authorized_analyst_stress_scenario, validate_human_correction  # noqa: E402
from corporate.fcff_engine import run_corporate_valuation  # noqa: E402
from investment.portfolio_engine import build_investment_results  # noqa: E402
from integration.eligibility import integrate_corporate_and_investment  # noqa: E402


def scenario_summary(corporate: dict, integration: dict) -> dict:
    scenario = corporate["scenarios"][corporate["decision_scenario"]]
    return {
        "decision_scenario": corporate["decision_scenario"],
        "year_one_operating_margin": scenario["rows"][0]["operating_margin"],
        "years_two_to_five_operating_margins": [row["operating_margin"] for row in scenario["rows"][1:]],
        "fcff_by_year_usd_millions": [{"year": row["year"], "fcff": row["fcff"]} for row in scenario["rows"]],
        "intrinsic_value_per_share": corporate["conservative_intrinsic_value"],
        "margin_of_safety": corporate["margin_of_safety"],
        "corporate_eligibility": corporate["eligibility_status"],
        "permitted_mcd_allocation": integration["actual_permitted_mcd_weight"],
        "financial_action": integration["financial_action_recommendation"],
        "system_recommendation": integration["system_approval_recommendation"],
    }


def main() -> None:
    output = CAPSTONE / "output"
    original_record = output / "ai-actual-interaction-2026-12-08.json"
    corrective_record = output / "ai-corrective-interaction-2026-12-08.json"
    price_path = CAPSTONE / "data" / "processed" / "monthly-adjusted-prices-2021-09_to_2026-09.csv"
    correction = {
        "reviewer": "user-authorized correction instruction",
        "rationale": "A one-percentage-point reduction from the 45% conservative operating margin tests operating-profitability risk and its effect on intrinsic value and portfolio eligibility. It is not management guidance or a filing-supported exact forecast.",
        "directly_supported_fact": "The Company expects 2026 operating margin percent to be in the mid-to-high 40% range.",
        "analyst_defined_stress_scenario": True,
        "affected_assumption": "operating_margin_year_1",
        "current_assumption": 0.45,
        "proposed_value": 0.44,
        "units": "percent_of_revenue",
        "source_id": "SEC-10Q-2026Q2",
        "years_two_to_five": "unchanged",
    }
    correction_validation = validate_human_correction(correction)
    authorization = {
        "status": "user_authorized_analyst_stress",
        "actor": "user",
        "authorization_basis": "User instruction authorizing an AI-assisted analyst-defined downside stress scenario; not an independent human review or filing-supported forecast.",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
    investment = build_investment_results(price_path)
    original_corporate = run_corporate_valuation()
    original_integration = integrate_corporate_and_investment(original_corporate, investment)
    corrected = run_authorized_analyst_stress_scenario(correction_validation, authorization, investment)
    if not corrected["applied"]:
        raise RuntimeError(corrected["reason"])
    record = {
        "classification": "user_authorized_ai_assisted_analyst_downside_stress_not_locked_changed_input_test",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "preserved_actual_ai_records": [str(original_record.relative_to(CAPSTONE)), str(corrective_record.relative_to(CAPSTONE))],
        "original_ai_proposal_disposition": {
            "status": "rejected_as_filing_supported_assumption",
            "proposal_value": 0.44,
            "reason": "Qualitative mid-to-high-40% guidance does not substantiate an exact 44% management-supported forecast. The original raw response and deterministic technical validation are preserved unchanged in the referenced record.",
        },
        "correction": correction,
        "correction_validation": correction_validation,
        "authorization": authorization,
        "baseline": scenario_summary(original_corporate, original_integration),
        "authorized_analyst_stress": scenario_summary(corrected["corporate"], corrected["integration"]),
        "recalculation": corrected,
    }
    json_path = output / "ai-proposal-review-and-correction-2026-12-09.json"
    json_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    baseline, stress = record["baseline"], record["authorized_analyst_stress"]
    lines = [
        "# AI-Assisted Analyst Stress: Before-and-After Evidence", "",
        "**Classification:** User-authorized analyst-defined downside stress; ordinary development evidence, not the official Locked Changed-Input Record.", "",
        "## Disposition", "",
        "The original AI-proposed 44% margin is rejected as a filing-supported forecast. The filing's qualitative mid-to-high-40% guidance does not support an exact 44% value. The same numeric value is retained only as a separately disclosed analyst downside stress scenario.", "",
        "## Comparison", "",
        "| Measure | Original conservative case | Authorized analyst stress |",
        "|---|---:|---:|",
        f"| Year-one operating margin | {baseline['year_one_operating_margin']:.2%} | {stress['year_one_operating_margin']:.2%} |",
        f"| Years 2–5 operating margin | {', '.join(f'{x:.2%}' for x in baseline['years_two_to_five_operating_margins'])} | {', '.join(f'{x:.2%}' for x in stress['years_two_to_five_operating_margins'])} |",
        f"| Intrinsic value per share | ${baseline['intrinsic_value_per_share']:.2f} | ${stress['intrinsic_value_per_share']:.2f} |",
        f"| Margin of safety | {baseline['margin_of_safety']:.2%} | {stress['margin_of_safety']:.2%} |",
        f"| Corporate eligibility | {baseline['corporate_eligibility']} | {stress['corporate_eligibility']} |",
        f"| Permitted MCD allocation | {baseline['permitted_mcd_allocation']:.2%} | {stress['permitted_mcd_allocation']:.2%} |",
        f"| Financial action | {baseline['financial_action']['action']} | {stress['financial_action']['action']} |",
        f"| System recommendation | {baseline['system_recommendation']['status']} | {stress['system_recommendation']['status']} |",
        "", "## FCFF by forecast year (USD millions)", "",
        "| Year | Original conservative FCFF | Authorized analyst-stress FCFF |",
        "|---:|---:|---:|",
    ]
    for base_row, stress_row in zip(baseline["fcff_by_year_usd_millions"], stress["fcff_by_year_usd_millions"]):
        lines.append(f"| {base_row['year']} | ${base_row['fcff']:,.1f} | ${stress_row['fcff']:,.1f} |")
    lines.extend(["", "The authorized scenario changes only year-one operating margin. It retains years two through five unchanged and cannot clear corporate evidence blockers, mandate restrictions, or the exact-zero MCD gate."])
    markdown_path = output / "ai-proposal-review-and-correction-2026-12-09.md"
    markdown_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json_path)
    print(markdown_path)


if __name__ == "__main__":
    main()
