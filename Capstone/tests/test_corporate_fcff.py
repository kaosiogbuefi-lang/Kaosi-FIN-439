"""Ordinary unit tests for the repaired Capstone corporate FCFF engine."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from corporate.fcff_engine import (  # noqa: E402
    BridgeInputs,
    EvidenceStatus,
    ForecastScenario,
    HistoricalInputs,
    ValuationInputs,
    calculate_wacc,
    default_scenarios,
    project_fcff,
    reverse_dcf_uniform_growth_shift,
    run_corporate_valuation,
    synthetic_known_answer_check,
    synthetic_timing_known_answer_check,
    value_scenario,
)
from integration.eligibility import integrate_corporate_and_investment  # noqa: E402
from investment.portfolio_engine import build_investment_results  # noqa: E402


class CorporateFcffTests(unittest.TestCase):
    def setUp(self) -> None:
        self.historical = HistoricalInputs()
        self.inputs = ValuationInputs()
        self.bridge = BridgeInputs()
        self.base = default_scenarios()[0]

    def test_known_answer(self) -> None:
        self.assertAlmostEqual(synthetic_known_answer_check(), 27.4974, places=4)

    def test_timing_known_answer(self) -> None:
        self.assertAlmostEqual(synthetic_timing_known_answer_check(), 1001.1357187078718, places=8)

    def test_pre_valuation_2026_cash_flow_is_excluded_from_value(self) -> None:
        row = project_fcff(self.historical, self.base)[0]
        self.assertAlmostEqual(row["cash_flow_fraction"], 63 / 365, places=12)
        self.assertAlmostEqual(row["fcff"], row["full_year_fcff"] * 63 / 365, places=10)
        self.assertLess(row["fcff"], row["full_year_fcff"])
        self.assertEqual(row["cash_flow_period"], "FY2026 remaining stub (Oct. 30-Dec. 31)")

    def test_fractional_discount_periods_and_terminal_timing_are_consistent(self) -> None:
        wacc = calculate_wacc(self.inputs, self.historical)["wacc"]
        result = value_scenario(self.historical, self.base, wacc, self.bridge)
        rows = result["rows"]
        self.assertAlmostEqual(rows[0]["discount_period"], 63 / 365, places=12)
        self.assertAlmostEqual(rows[-1]["discount_period"], 4 + 63 / 365, places=12)
        manual_terminal = rows[-1]["full_year_fcff"] * (1 + self.base.terminal_growth) / (wacc - self.base.terminal_growth)
        self.assertAlmostEqual(result["terminal_value"], manual_terminal, places=8)
        self.assertAlmostEqual(result["pv_terminal"], manual_terminal / (1 + wacc) ** rows[-1]["discount_period"], places=8)

    def test_wacc_is_calculated_from_components(self) -> None:
        detail = calculate_wacc(self.inputs, self.historical)
        expected_cost_of_equity = 0.0505 + 0.4372999355894422 * 0.037
        self.assertAlmostEqual(detail["cost_of_equity"], expected_cost_of_equity, places=12)
        self.assertAlmostEqual(detail["wacc"], 0.060583224204889236, places=12)

    def test_higher_wacc_lowers_value_and_higher_terminal_growth_raises_value(self) -> None:
        base_wacc = calculate_wacc(self.inputs, self.historical)["wacc"]
        base_value = value_scenario(self.historical, self.base, base_wacc, self.bridge)["per_share"]
        higher_wacc = value_scenario(self.historical, self.base, base_wacc + 0.005, self.bridge)["per_share"]
        higher_terminal = ForecastScenario(
            name="higher_terminal",
            revenue_growth=self.base.revenue_growth,
            operating_margin=self.base.operating_margin,
            capex=self.base.capex,
            nwc_investment_pct_of_revenue_change=self.base.nwc_investment_pct_of_revenue_change,
            terminal_growth=0.030,
            rationale="test",
        )
        higher_terminal_value = value_scenario(self.historical, higher_terminal, base_wacc, self.bridge)["per_share"]
        self.assertLess(higher_wacc, base_value)
        self.assertGreater(higher_terminal_value, base_value)

    def test_invalid_terminal_growth_is_rejected(self) -> None:
        wacc = calculate_wacc(self.inputs, self.historical)["wacc"]
        invalid = ForecastScenario(
            name="invalid",
            revenue_growth=self.base.revenue_growth,
            operating_margin=self.base.operating_margin,
            capex=self.base.capex,
            nwc_investment_pct_of_revenue_change=self.base.nwc_investment_pct_of_revenue_change,
            terminal_growth=wacc,
            rationale="test",
        )
        with self.assertRaisesRegex(ValueError, "Terminal growth"):
            value_scenario(self.historical, invalid, wacc, self.bridge)

    def test_invalid_wacc_component_is_rejected(self) -> None:
        invalid = ValuationInputs(beta=-0.1)
        with self.assertRaisesRegex(ValueError, "Beta"):
            calculate_wacc(invalid, self.historical)

    def test_bridge_reconciliation_and_lease_policy(self) -> None:
        wacc = calculate_wacc(self.inputs, self.historical)["wacc"]
        value = value_scenario(self.historical, self.base, wacc, self.bridge)
        self.assertAlmostEqual(value["bridge"]["reconciliation_gap"], 0.0, places=10)
        double_counting = BridgeInputs(lease_liabilities_included_in_debt=True)
        with self.assertRaisesRegex(ValueError, "Lease liabilities"):
            value_scenario(self.historical, self.base, wacc, double_counting)

    def test_missing_evidence_blocks_eligibility(self) -> None:
        result = run_corporate_valuation(evidence=EvidenceStatus())
        self.assertEqual(result["evidence_status"], "provisional_with_blockers")
        self.assertEqual(result["eligibility_status"], "insufficient_evidence")
        self.assertFalse(result["decision_grade"])
        self.assertGreater(len(result["evidence_blockers"]), 0)

    def test_margin_of_safety_and_market_price_downside_known_answer(self) -> None:
        result = run_corporate_valuation()
        self.assertAlmostEqual(result["margin_of_safety"], (result["conservative_intrinsic_value"] - result["market_price"]) / result["conservative_intrinsic_value"], places=12)
        self.assertAlmostEqual(result["implied_market_price_downside"], (result["conservative_intrinsic_value"] - result["market_price"]) / result["market_price"], places=12)

    def test_reverse_dcf_uses_corrected_timing_convention(self) -> None:
        wacc = calculate_wacc(self.inputs, self.historical)["wacc"]
        shift = reverse_dcf_uniform_growth_shift(self.historical.market_price_2026_10_29, self.historical, self.base, wacc, self.bridge)
        self.assertIsNotNone(shift)
        shifted = ForecastScenario(
            name="reverse_check",
            revenue_growth=tuple(rate + shift for rate in self.base.revenue_growth),
            operating_margin=self.base.operating_margin,
            capex=self.base.capex,
            nwc_investment_pct_of_revenue_change=self.base.nwc_investment_pct_of_revenue_change,
            terminal_growth=self.base.terminal_growth,
            rationale="test",
        )
        self.assertAlmostEqual(value_scenario(self.historical, shifted, wacc, self.bridge)["per_share"], self.historical.market_price_2026_10_29, places=6)

    def test_corrected_corporate_output_keeps_portfolio_inputs_and_gate_intact(self) -> None:
        price_path = ROOT / "data" / "processed" / "monthly-adjusted-prices-2021-09_to_2026-09.csv"
        before = build_investment_results(price_path)
        corporate = run_corporate_valuation()
        integration = integrate_corporate_and_investment(corporate, before)
        after = build_investment_results(price_path)
        self.assertEqual(before, after)
        self.assertEqual(corporate["eligibility_status"], "insufficient_evidence")
        self.assertEqual(integration["actual_permitted_mcd_weight"], 0.0)


if __name__ == "__main__":
    unittest.main()
