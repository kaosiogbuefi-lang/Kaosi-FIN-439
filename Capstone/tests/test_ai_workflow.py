"""Synthetic development fixtures only; no live AI interaction is represented."""

from __future__ import annotations

import csv
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ai.workflow import (  # noqa: E402
    SOURCE_REGISTRY,
    human_review,
    run_authorized_analyst_stress_scenario,
    run_approved_ai_scenario,
    validate_ai_finding,
    validate_human_correction,
)
from investment.portfolio_engine import build_investment_results  # noqa: E402


EXCERPT = "The Company expects 2026 operating margin percent to be in the mid-to-high 40% range."


def valid_fixture() -> dict:
    return {
        "source_id": "SEC-10Q-2026Q2",
        "supporting_excerpt": EXCERPT,
        "financial_period": "full year 2026 outlook",
        "affected_assumption": "operating_margin",
        "current_assumption": 0.45,
        "proposed_value": 0.44,
        "units": "percent_of_revenue",
        "financial_rationale": "Management's stated mid-to-high 40% outlook supports testing a modestly lower-than-conservative margin scenario.",
        "uncertainty_limitations": "Management's range is qualitative and refers to 2026, not all five forecast years.",
        "directly_supported_facts": "The filing states that the company expects 2026 operating margin in the mid-to-high 40% range.",
        "analyst_scenario_assumption": "A 44% year-one operating margin is an analyst downside scenario, not management guidance.",
    }


class AiWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.price_path = ROOT / "data" / "processed" / "monthly-adjusted-prices-2021-09_to_2026-09.csv"
        cls.investment = build_investment_results(cls.price_path)

    def test_valid_output_requires_human_review(self) -> None:
        result = validate_ai_finding(valid_fixture())
        self.assertTrue(result["valid"])
        self.assertEqual(result["status"], "validated_for_human_review")

    def test_malformed_output_is_rejected(self) -> None:
        candidate = valid_fixture()
        del candidate["units"]
        self.assertFalse(validate_ai_finding(candidate)["valid"])

    def test_unsupported_citation_is_rejected(self) -> None:
        candidate = valid_fixture()
        candidate["source_id"] = "NOT-A-SOURCE"
        self.assertFalse(validate_ai_finding(candidate)["valid"])

    def test_incorrect_units_are_rejected(self) -> None:
        candidate = valid_fixture()
        candidate["units"] = "USD_millions"
        self.assertFalse(validate_ai_finding(candidate)["valid"])

    def test_post_cutoff_evidence_is_rejected(self) -> None:
        registry = {**SOURCE_REGISTRY, "POST-CUTOFF": {**SOURCE_REGISTRY["SEC-10Q-2026Q2"], "publication_date": "2026-10-30"}}
        candidate = valid_fixture()
        candidate["source_id"] = "POST-CUTOFF"
        self.assertFalse(validate_ai_finding(candidate, registry)["valid"])

    def test_out_of_bounds_adjustment_is_rejected(self) -> None:
        candidate = valid_fixture()
        candidate["proposed_value"] = 0.80
        self.assertFalse(validate_ai_finding(candidate)["valid"])

    def test_human_rejection_never_applies(self) -> None:
        validated = validate_ai_finding(valid_fixture())
        review = human_review(validated, {"status": "rejected", "reviewer": "Synthetic test reviewer", "rationale": "Requires independent review."})
        result = run_approved_ai_scenario(validated, review, self.investment)
        self.assertFalse(result["applied"])

    def test_accepted_scenario_recalculates_and_preserves_gate(self) -> None:
        validated = validate_ai_finding(valid_fixture())
        review = human_review(validated, {"status": "approved", "reviewer": "Synthetic test reviewer", "rationale": "Exercise approved only for deterministic development coverage."})
        result = run_approved_ai_scenario(validated, review, self.investment)
        self.assertTrue(result["applied"])
        corporate = result["corporate"]
        self.assertEqual(corporate["decision_scenario"], "ai_validated_conservative")
        self.assertIn("conservative", corporate["scenarios"])
        self.assertNotEqual(corporate["conservative_intrinsic_value"], corporate["scenarios"]["conservative"]["per_share"])
        self.assertEqual(result["integration"]["actual_permitted_mcd_weight"], 0.0)

    def test_year_one_margin_adjustment_preserves_later_years(self) -> None:
        candidate = valid_fixture()
        candidate["affected_assumption"] = "operating_margin_year_1"
        candidate["proposed_value"] = 0.44
        validated = validate_ai_finding(candidate)
        review = human_review(validated, {"status": "approved", "reviewer": "Synthetic test reviewer", "rationale": "Test-only year-one pathway."})
        result = run_approved_ai_scenario(validated, review, self.investment)
        margins = [row["operating_margin"] for row in result["corporate"]["scenarios"]["ai_validated_conservative"]["rows"]]
        self.assertEqual(margins, [0.44, 0.45, 0.45, 0.45, 0.45])

    def test_user_authorized_analyst_stress_is_separate_from_filing_supported_proposal(self) -> None:
        correction = {
            "reviewer": "Synthetic user authorization fixture",
            "rationale": "Test operating-profitability downside without representing 44% as management guidance.",
            "directly_supported_fact": EXCERPT,
            "analyst_defined_stress_scenario": True,
            "affected_assumption": "operating_margin_year_1",
            "current_assumption": 0.45,
            "proposed_value": 0.44,
            "units": "percent_of_revenue",
        }
        validated = validate_human_correction(correction)
        authorization = {"status": "user_authorized_analyst_stress", "actor": "user"}
        result = run_authorized_analyst_stress_scenario(validated, authorization, self.investment)
        self.assertTrue(result["applied"])
        self.assertEqual(result["adjustment"]["scenario_classification"], "user_authorized_ai_assisted_analyst_downside_stress")
        margins = [row["operating_margin"] for row in result["corporate"]["scenarios"]["ai_validated_conservative"]["rows"]]
        self.assertEqual(margins, [0.44, 0.45, 0.45, 0.45, 0.45])
        self.assertEqual(result["integration"]["actual_permitted_mcd_weight"], 0.0)

    def test_analyst_stress_requires_user_authorization(self) -> None:
        correction = {
            "reviewer": "Synthetic user authorization fixture",
            "rationale": "Test-only correction.",
            "directly_supported_fact": EXCERPT,
            "analyst_defined_stress_scenario": True,
            "affected_assumption": "operating_margin_year_1",
            "current_assumption": 0.45,
            "proposed_value": 0.44,
            "units": "percent_of_revenue",
        }
        result = run_authorized_analyst_stress_scenario(validate_human_correction(correction), {"status": "approved_by_human", "actor": "reviewer"}, self.investment)
        self.assertFalse(result["applied"])
