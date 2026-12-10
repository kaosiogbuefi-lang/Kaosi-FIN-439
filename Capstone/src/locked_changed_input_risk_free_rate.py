"""Execute the locked risk-free-rate counterfactual without changing the baseline."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from dataclasses import replace
from pathlib import Path

CAPSTONE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAPSTONE / "src"))

from corporate.fcff_engine import ValuationInputs, run_corporate_valuation  # noqa: E402
from integration.eligibility import integrate_corporate_and_investment  # noqa: E402


PREDICTION_COMMIT = "41e3a21a2b4e9a31ce3ed0163335d67ec8adb5e5"
ORIGINAL_RISK_FREE_RATE = 0.0505
CHANGED_RISK_FREE_RATE = 0.0450
RESULT_PATH = CAPSTONE / "output" / "locked-changed-input-result-2026-12-10.json"
RECORD_PATH = CAPSTONE / "docs" / "locked-changed-input-record-2026-12-10.md"
PREDICTION_PATH = CAPSTONE / "docs" / "locked-changed-input-prediction-2026-12-10.md"
INVESTMENT_PATH = CAPSTONE / "output" / "investment-analysis-2026-10-29.json"


def _summary(corporate: dict, integration: dict) -> dict:
    return {
        "cost_of_equity": corporate["wacc"]["cost_of_equity"],
        "wacc": corporate["wacc"]["wacc"],
        "conservative_intrinsic_value": corporate["conservative_intrinsic_value"],
        "margin_of_safety": corporate["margin_of_safety"],
        "mcd_eligibility": corporate["eligibility_status"],
        "mcd_portfolio_allocation": integration["actual_permitted_mcd_weight"],
        "financial_action": integration["financial_action_recommendation"]["action"],
        "system_recommendation": integration["system_approval_recommendation"]["status"],
    }


def execute() -> dict:
    # The risk-free rate is the only changed input. Investment returns and
    # covariance are independent of this corporate CAPM sensitivity, so the
    # published completed-month investment output is held constant while the
    # integration gate is recalculated through its actual function.
    investment = json.loads(INVESTMENT_PATH.read_text(encoding="utf-8"))
    baseline_corporate = run_corporate_valuation()
    baseline_integration = integrate_corporate_and_investment(baseline_corporate, investment)
    changed_inputs = replace(ValuationInputs(), risk_free_rate=CHANGED_RISK_FREE_RATE)
    changed_corporate = run_corporate_valuation(inputs=changed_inputs)
    changed_integration = integrate_corporate_and_investment(changed_corporate, investment)
    return {
        "record_type": "official locked changed-input execution",
        "test_id": "LCT-2026-12-10-RISK-FREE-RATE-450",
        "executed_at_utc": datetime.now(timezone.utc).isoformat(),
        "prediction_commit": PREDICTION_COMMIT,
        "prediction_path": str(PREDICTION_PATH.relative_to(CAPSTONE)).replace("\\", "/"),
        "historical_decision_cutoff": "2026-10-29",
        "changed_input": {
            "name": "ValuationInputs.risk_free_rate",
            "original_value": ORIGINAL_RISK_FREE_RATE,
            "changed_value": CHANGED_RISK_FREE_RATE,
            "units": "decimal annual rate",
            "all_other_inputs_held_constant": True,
        },
        "investment_input": {
            "path": str(INVESTMENT_PATH.relative_to(CAPSTONE)).replace("\\", "/"),
            "recalculated": False,
            "reason": "Portfolio returns and covariance do not consume the corporate risk-free-rate input; integration was recalculated using this unchanged completed-month result.",
        },
        "baseline": {"corporate": baseline_corporate, "integration": baseline_integration, "summary": _summary(baseline_corporate, baseline_integration)},
        "changed": {"corporate": changed_corporate, "integration": changed_integration, "summary": _summary(changed_corporate, changed_integration)},
        "execution_environment": {"python": sys.version, "executable": sys.executable},
    }


if __name__ == "__main__":
    result = execute()
    RESULT_PATH.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(RESULT_PATH)
