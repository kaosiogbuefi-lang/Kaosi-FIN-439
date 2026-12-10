"""Official locked changed-input execution script for Meridian.

This script is deliberately inert unless both explicit execution flags are
provided.  It evaluates one *hypothetical* MCD market-price sensitivity as an
end-to-end cross-component test; it does not replace the observed October 29,
2026 closing price in the research record.

Prepared before execution. The superseded market-price record remains in Git
history; the current published locked record is
``docs/locked-changed-input-record-2026-12-10.md``.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any


CAPSTONE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAPSTONE / "src"))

from corporate.fcff_engine import HistoricalInputs, run_corporate_valuation  # noqa: E402
from integration.eligibility import integrate_corporate_and_investment  # noqa: E402
from investment.portfolio_engine import build_investment_results  # noqa: E402


TEST_ID = "LCT-2026-12-09-MCD-MARKET-PRICE-180"
ORIGINAL_MARKET_PRICE = 257.38
CHANGED_MARKET_PRICE = 180.00
CONFIRMATION = "MCD_MARKET_PRICE_180"


def evaluate_pass_fail(corporate: dict[str, Any], integration: dict[str, Any]) -> list[dict[str, Any]]:
    """Apply the pre-committed criteria after the authorized execution only."""

    checks = [
        {
            "criterion": "Hypothetical price is applied exactly",
            "passed": corporate["market_price"] == CHANGED_MARKET_PRICE,
            "actual": corporate["market_price"],
            "expected": CHANGED_MARKET_PRICE,
        },
        {
            "criterion": "WACC decreases versus the committed 6.0583% baseline",
            "passed": corporate["wacc"]["wacc"] < 0.060583224204889236,
            "actual": corporate["wacc"]["wacc"],
            "expected": "less than 0.060583224204889236",
        },
        {
            "criterion": "Conservative value increases and remains within the predicted $230-$240 range",
            "passed": 230.0 <= corporate["conservative_intrinsic_value"] <= 240.0,
            "actual": corporate["conservative_intrinsic_value"],
            "expected": "USD/share 230.00 to 240.00",
        },
        {
            "criterion": "Intrinsic-value-relative margin of safety clears the proposed 20% threshold",
            "passed": corporate["margin_of_safety"] >= 0.20,
            "actual": corporate["margin_of_safety"],
            "expected": "at least 20%",
        },
        {
            "criterion": "Unchanged evidence blockers still prevent corporate eligibility",
            "passed": corporate["eligibility_status"] == "insufficient_evidence",
            "actual": corporate["eligibility_status"],
            "expected": "insufficient_evidence",
        },
        {
            "criterion": "Integration gate enforces an exact 0% permitted MCD allocation",
            "passed": integration["actual_permitted_mcd_weight"] == 0.0,
            "actual": integration["actual_permitted_mcd_weight"],
            "expected": 0.0,
        },
        {
            "criterion": "Financial action remains a deferment while evidence and mandate blockers persist",
            "passed": integration["financial_action_recommendation"]["action"] == "defer MCD satellite",
            "actual": integration["financial_action_recommendation"]["action"],
            "expected": "defer MCD satellite",
        },
        {
            "criterion": "System recommendation remains revise",
            "passed": integration["system_approval_recommendation"]["status"] == "revise",
            "actual": integration["system_approval_recommendation"]["status"],
            "expected": "revise",
        },
    ]
    return checks


def execute_locked_test() -> dict[str, Any]:
    """Run the approved hypothetical price sensitivity and return auditable outputs."""

    historical = replace(HistoricalInputs(), market_price_2026_10_29=CHANGED_MARKET_PRICE)
    corporate = run_corporate_valuation(historical=historical)
    investment = build_investment_results(
        CAPSTONE / "data" / "processed" / "monthly-adjusted-prices-2021-09_to_2026-09.csv"
    )
    integration = integrate_corporate_and_investment(corporate, investment)
    checks = evaluate_pass_fail(corporate, integration)
    return {
        "test_id": TEST_ID,
        "test_classification": "official_locked_changed_input",
        "changed_input": {
            "input": "HistoricalInputs.market_price_2026_10_29",
            "original_value": ORIGINAL_MARKET_PRICE,
            "changed_value": CHANGED_MARKET_PRICE,
            "units": "USD per MCD share, hypothetical sensitivity",
        },
        "corporate": corporate,
        "integration": integration,
        "pass_fail": checks,
        "all_criteria_passed": all(item["passed"] for item in checks),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Execute the pre-committed Meridian locked changed-input test.")
    parser.add_argument("--execute-locked", action="store_true", help="Required: acknowledges this is the official execution.")
    parser.add_argument("--confirmation", default="", help=f"Required exact confirmation token: {CONFIRMATION}")
    args = parser.parse_args()
    if not args.execute_locked or args.confirmation != CONFIRMATION:
        parser.error(
            "This locked test has NOT run. Execute only after instructor/user review with "
            f"--execute-locked --confirmation {CONFIRMATION}."
        )
    result = execute_locked_test()
    destination = CAPSTONE / "output" / "locked-changed-input-result-2026-12-09.json"
    destination.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(destination)


if __name__ == "__main__":
    main()
