"""Targeted ordinary tests for Meridian's decision-boundary analysis."""

from __future__ import annotations

import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from corporate.market_data_controls import select_unadjusted_close_as_of  # noqa: E402
from corporate.fcff_engine import EvidenceStatus, HistoricalInputs, run_corporate_valuation  # noqa: E402
from investment.portfolio_engine import CORE  # noqa: E402
from robustness_analysis import (  # noqa: E402
    MOS_THRESHOLD, build_robustness_analysis, evaluate_corporate_sensitivity,
    practical_buffer_blends, valuation_reversal_thresholds,
)


PRICE_PATH = ROOT / "data" / "processed" / "monthly-adjusted-prices-2021-09_to_2026-09.csv"
DAILY_PATH = ROOT / "data" / "raw" / "yahoo-MCD-daily-2026-10-29.json"


class RobustnessAnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = build_robustness_analysis(PRICE_PATH, DAILY_PATH)

    def test_post_cutoff_daily_observation_cannot_contaminate_cutoff_price(self) -> None:
        close = select_unadjusted_close_as_of(DAILY_PATH, date(2026, 10, 29))
        self.assertAlmostEqual(close, 257.3800048828125, places=12)
        self.assertNotAlmostEqual(close, 258.1199951171875, places=12)
        self.assertAlmostEqual(self.result["market_data_control"]["engine_market_price"], 257.38, places=2)
        evidence = self.result["market_data_control"]["market_price_evidence"]
        self.assertEqual(evidence["field"], "quote.close")
        self.assertAlmostEqual(evidence["provider_unadjusted_close"], close, places=12)
        self.assertEqual(evidence["valuation_price_rounded_usd"], 257.38)

    def test_primary_valuation_uses_archived_cutoff_close(self) -> None:
        corporate = run_corporate_valuation()
        self.assertEqual(corporate["market_price"], 257.38)
        self.assertEqual(corporate["historical_inputs"]["market_price_2026_10_29"], 257.38)
        self.assertEqual(corporate["market_price_evidence"]["cutoff_date"], "2026-10-29")
        sensitivity = run_corporate_valuation(historical=HistoricalInputs(market_price_2026_10_29=250.0))
        self.assertEqual(sensitivity["market_price"], 250.0)
        self.assertIsNone(sensitivity["market_price_evidence"])

    def test_direct_wacc_shocks_match_their_labels(self) -> None:
        rows = {row["scenario"]: row for row in self.result["corporate"]["sensitivities"]}
        baseline = rows["Baseline"]
        self.assertAlmostEqual(rows["WACC +50 bp"]["wacc"] - baseline["wacc"], .005, places=12)
        self.assertAlmostEqual(rows["WACC -50 bp"]["wacc"] - baseline["wacc"], -.005, places=12)
        self.assertEqual(rows["WACC +50 bp"]["direct_wacc_shock_basis_points"], 50.0)
        self.assertEqual(rows["WACC -50 bp"]["direct_wacc_shock_basis_points"], -50.0)
        self.assertAlmostEqual(rows["Combined adverse"]["wacc"] - rows["Combined adverse"]["calculated_capm_wacc"], .01, places=12)

    def test_stub_cash_flow_sensitivity_keeps_discount_periods_fixed(self) -> None:
        rows = {row["scenario"]: row for row in self.result["corporate"]["sensitivities"]}
        baseline_periods = rows["Baseline"]["discount_periods"]
        self.assertEqual(rows["Stub FCFF estimate 50/63"]["discount_periods"], baseline_periods)
        self.assertEqual(rows["Stub FCFF estimate 76/63"]["discount_periods"], baseline_periods)
        self.assertNotEqual(rows["Stub FCFF estimate 50/63"]["conservative_intrinsic_value"], rows["Baseline"]["conservative_intrinsic_value"])

    def test_reversal_threshold_math(self) -> None:
        thresholds = valuation_reversal_thresholds(233.5618710431568, 257.38)
        self.assertAlmostEqual(thresholds["maximum_eligible_market_price"], 233.5618710431568 * (1 - MOS_THRESHOLD), places=10)
        self.assertAlmostEqual(thresholds["minimum_eligible_intrinsic_value"], 257.38 / (1 - MOS_THRESHOLD), places=10)

    def test_portfolio_headroom_and_adverse_infeasibility(self) -> None:
        base = next(row for row in self.result["portfolio"]["allocations"] if row["window"] == "base")
        self.assertGreater(base["return_headroom"], 0)
        self.assertGreater(base["reserve_headroom"], 0)
        adverse = self.result["portfolio"]["portfolio_stresses"][0]
        self.assertFalse(adverse["reference_feasible"])
        self.assertIsNotNone(adverse["reoptimized"])

    def test_stability_threshold_and_gate_remain_binding(self) -> None:
        self.assertTrue(self.result["portfolio"]["baseline_instability"]["triggered"])
        self.assertEqual(self.result["portfolio"]["baseline_instability"]["largest_weight_change"], 0.25)
        self.assertEqual(self.result["integration"]["actual_permitted_mcd_weight"], 0.0)
        self.assertEqual(self.result["integration"]["financial_action"]["action"], "defer MCD satellite")
        self.assertEqual(self.result["integration"]["system_recommendation"]["status"], "revise")

    def test_actual_integration_not_predetermined_by_robustness_module(self) -> None:
        investment = self.result["_test_investment"] if "_test_investment" in self.result else None
        if investment is None:
            from investment.portfolio_engine import build_investment_results
            investment = build_investment_results(PRICE_PATH)
        complete = EvidenceStatus(True, True, True, True, ())
        attractive = evaluate_corporate_sensitivity(
            "Synthetic eligible fixture", "Synthetic test fixture only.", investment,
            historical=HistoricalInputs(market_price_2026_10_29=100.0), evidence=complete,
        )
        self.assertEqual(attractive["corporate_eligibility"], "eligible")
        self.assertEqual(attractive["permitted_mcd_allocation"], .05)
        self.assertEqual(attractive["financial_action"]["action"], "consider conditional MCD satellite")

    def test_practical_buffer_search_reaches_full_domain(self) -> None:
        sleeves = {name: {"expected_return": .10, "reserve_eligible": name in {"BIL", "IEF"}} for name in CORE}
        covariance = [[.0001 if i == j else 0.0 for j in range(len(CORE))] for i in range(len(CORE))]
        fake = {
            "base": {"allocation": {"weights": {"BIL": 1.0, "IEF": 0.0, "LQD": 0.0, "VT": 0.0}}, "sleeves": sleeves, "covariance": covariance},
            "stress": {"allocation": {"weights": {"BIL": 0.0, "IEF": 1.0, "LQD": 0.0, "VT": 0.0}}, "sleeves": sleeves, "covariance": covariance},
        }
        rows = practical_buffer_blends(fake)
        self.assertEqual(rows[-1]["stress_blend"], 1.0)


if __name__ == "__main__":
    unittest.main()
