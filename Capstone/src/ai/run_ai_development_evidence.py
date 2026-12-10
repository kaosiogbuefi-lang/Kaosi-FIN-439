"""Create reproducible, explicitly synthetic evidence for ordinary AI workflow tests."""

from __future__ import annotations

import json
import sys
from pathlib import Path


CAPSTONE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CAPSTONE / "src"))

from ai.purdue_client import api_access_status  # noqa: E402
from ai.workflow import human_review, run_approved_ai_scenario, validate_ai_finding  # noqa: E402
from investment.portfolio_engine import build_investment_results  # noqa: E402


FIXTURE = {
    "source_id": "SEC-10Q-2026Q2",
    "supporting_excerpt": "The Company expects 2026 operating margin percent to be in the mid-to-high 40% range.",
    "financial_period": "full year 2026 outlook",
    "affected_assumption": "operating_margin",
    "current_assumption": 0.45,
    "proposed_value": 0.44,
    "units": "percent_of_revenue",
    "financial_rationale": "Synthetic fixture for testing only; it is not an actual AI recommendation.",
    "uncertainty_limitations": "Synthetic fixture, not an actual AI interaction or human decision.",
    "directly_supported_facts": "Synthetic fixture cites the supplied operating-margin guidance.",
    "analyst_scenario_assumption": "Synthetic fixture proposed value is not management guidance.",
}


def main() -> None:
    validated = validate_ai_finding(FIXTURE)
    review = human_review(validated, {"status": "approved", "reviewer": "Synthetic development fixture", "rationale": "Test-only approval; not a committee decision."})
    investment = build_investment_results(CAPSTONE / "data" / "processed" / "monthly-adjusted-prices-2021-09_to_2026-09.csv")
    applied = run_approved_ai_scenario(validated, review, investment)
    evidence = {
        "classification": "synthetic_development_fixture_not_actual_ai_interaction",
        "live_api_called": False,
        "api_access_status": api_access_status(),
        "validation": validated,
        "human_review": review,
        "result_summary": {
            "applied": applied["applied"],
            "decision_scenario": applied["corporate"]["decision_scenario"] if applied["applied"] else None,
            "base_conservative_value_preserved": applied["corporate"]["scenarios"]["conservative"]["per_share"] if applied["applied"] else None,
            "ai_scenario_value": applied["corporate"]["conservative_intrinsic_value"] if applied["applied"] else None,
            "actual_permitted_mcd_weight": applied["integration"]["actual_permitted_mcd_weight"] if applied["applied"] else None,
        },
    }
    (CAPSTONE / "output" / "ai-development-evidence.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
