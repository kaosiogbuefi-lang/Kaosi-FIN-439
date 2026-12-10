"""Ordinary development tests for Capstone investment and integration logic."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from integration.eligibility import integrate_corporate_and_investment  # noqa: E402
from investment.portfolio_engine import (  # noqa: E402
    CORE,
    apply_annual_cost,
    allocation_instability_flag,
    build_investment_results,
    estimate_statistics,
    portfolio_metrics,
    search_lowest_risk_mix,
)


PRICE_PATH = ROOT / "data" / "processed" / "monthly-adjusted-prices-2021-09_to_2026-09.csv"


class InvestmentIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.results = build_investment_results(PRICE_PATH)

    def test_return_and_volatility_known_answers(self) -> None:
        sleeves = self.results["base"]["sleeves"]
        self.assertAlmostEqual(sleeves["BIL"]["expected_return"], 0.03594271264390392, places=12)
        self.assertAlmostEqual(sleeves["VT"]["volatility"], 0.14917161193362874, places=12)

    def test_covariance_is_symmetric_and_valid(self) -> None:
        covariance = self.results["base"]["covariance"]
        for i in range(len(CORE)):
            self.assertGreaterEqual(covariance[i][i], 0.0)
            for j in range(len(CORE)):
                self.assertAlmostEqual(covariance[i][j], covariance[j][i], places=12)

    def test_portfolio_weight_and_constraint_reconciliation(self) -> None:
        for label in ("base", "stress"):
            allocation = self.results[label]["allocation"]
            self.assertAlmostEqual(sum(allocation["weights"].values()), 1.0, places=12)
            self.assertTrue(all(value >= 0 for value in allocation["weights"].values()))
            self.assertGreaterEqual(allocation["expected_return"], 0.065)
            self.assertGreaterEqual(allocation["reserve_eligible_weight"], 0.03)

    def test_transaction_cost_overlay_deducts_once(self) -> None:
        sleeves = self.results["base"]["sleeves"]
        adjusted = apply_annual_cost(sleeves, 0.0025)
        self.assertAlmostEqual(adjusted["BIL"]["expected_return"], sleeves["BIL"]["expected_return"] - 0.0025, places=12)
        self.assertEqual(len(self.results["transaction_cost_sensitivity"]), 4)

    def test_satellite_zero_weight_reconciles_with_matching_core_window(self) -> None:
        reconciliations = self.results["satellite_research_by_window"]["zero_weight_reconciliation"]
        self.assertEqual(len(reconciliations), 2)
        for row in reconciliations:
            self.assertTrue(row["reconciles"])
            self.assertAlmostEqual(row["return_difference"], 0.0, places=12)
            self.assertAlmostEqual(row["volatility_difference"], 0.0, places=12)

    def test_satellite_windows_use_distinct_estimation_samples(self) -> None:
        cases = self.results["satellite_research_by_window"]["allocation_cases"]
        for case in cases.values():
            self.assertEqual(len(case["full_60_month"]), 6)
            self.assertEqual(len(case["trailing_36_month"]), 6)
            self.assertNotAlmostEqual(
                case["full_60_month"][0]["expected_return"],
                case["trailing_36_month"][0]["expected_return"],
                places=8,
            )

    def test_joint_satellite_feasibility_requires_both_windows(self) -> None:
        joint_rows = self.results["satellite_research"]
        self.assertEqual(len(joint_rows), 12)
        for row in joint_rows:
            self.assertEqual(row["financially_feasible"], row["full_60_month_feasible"] and row["trailing_36_month_feasible"])

    def test_satellite_transaction_cost_is_applied_once_in_both_windows(self) -> None:
        cases = self.results["satellite_research_by_window"]["allocation_cases"]
        for case in cases.values():
            gross = case["joint_cost_overlays"]["0"]
            net = case["joint_cost_overlays"]["25"]
            for gross_row, net_row in zip(gross, net):
                self.assertAlmostEqual(gross_row["full_60_month_return"] - net_row["full_60_month_return"], 0.0025, places=12)
                self.assertAlmostEqual(gross_row["trailing_36_month_return"] - net_row["trailing_36_month_return"], 0.0025, places=12)

    def test_exactly_25_percentage_points_triggers_instability(self) -> None:
        self.assertTrue(allocation_instability_flag(0.25))
        self.assertFalse(allocation_instability_flag(0.249999))

    def test_infeasible_allocation_returns_none(self) -> None:
        base = self.results["base"]
        self.assertIsNone(search_lowest_risk_mix(base["sleeves"], base["covariance"], CORE, objective=0.99))

    def test_corporate_failure_enforces_exact_zero_mcd(self) -> None:
        corporate = {"eligibility_status": "insufficient_evidence", "evidence_status": "provisional_with_blockers"}
        integrated = integrate_corporate_and_investment(corporate, self.results)
        self.assertEqual(integrated["actual_permitted_mcd_weight"], 0.0)
        self.assertFalse(integrated["corporate_gate_passes"])

    def test_conditional_satellite_fixture_can_be_feasible_without_bypassing_actual_gate(self) -> None:
        investment = {"satellite_research": [{"mcd_weight": 0.02, "financially_feasible": True}], "mandate_evidence_blockers": []}
        corporate = {"eligibility_status": "eligible", "evidence_status": "complete"}
        integrated = integrate_corporate_and_investment(corporate, investment, known_indirect_mcd_exposure=0.0, mandate_evidence_complete=True)
        scenario = integrated["conditional_satellite_research"][0]
        self.assertTrue(scenario["implementation_approval"])
        self.assertEqual(integrated["actual_permitted_mcd_weight"], 0.05)

    def test_issuer_concentration_violation_is_rejected(self) -> None:
        investment = {"satellite_research": [{"mcd_weight": 0.05, "financially_feasible": True}], "mandate_evidence_blockers": []}
        corporate = {"eligibility_status": "eligible", "evidence_status": "complete"}
        integrated = integrate_corporate_and_investment(corporate, investment, known_indirect_mcd_exposure=0.04, mandate_evidence_complete=True)
        self.assertFalse(integrated["conditional_satellite_research"][0]["issuer_constraint_pass"])
        self.assertFalse(integrated["conditional_satellite_research"][0]["implementation_approval"])

    def test_missing_mandate_evidence_blocks_implementation(self) -> None:
        investment = {"satellite_research": [{"mcd_weight": 0.01, "financially_feasible": True}], "mandate_evidence_blockers": ["liquidity"]}
        corporate = {"eligibility_status": "eligible", "evidence_status": "complete"}
        integrated = integrate_corporate_and_investment(corporate, investment, known_indirect_mcd_exposure=None, mandate_evidence_complete=False)
        scenario = integrated["conditional_satellite_research"][0]
        self.assertFalse(scenario["implementation_approval"])
        self.assertIn("liquidity", scenario["implementation_blockers"])


if __name__ == "__main__":
    unittest.main()
