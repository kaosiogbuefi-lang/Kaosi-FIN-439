"""Reproducible decision-boundary analysis for the Meridian baseline.

Analyst stress cases do not alter the headline baseline. Each corporate case is
routed through the corporate valuation and integration engines rather than
assigning a decision directly in this module.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from pathlib import Path
from typing import Any

from corporate.fcff_engine import (
    BridgeInputs, EvidenceStatus, ForecastScenario, HistoricalInputs,
    STUB_YEAR_FRACTION, ValuationInputs, calculate_wacc, default_scenarios,
    run_corporate_valuation,
)
from corporate.market_data_controls import select_unadjusted_close_as_of
from integration.eligibility import integrate_corporate_and_investment
from investment.portfolio_engine import (
    CORE, RESERVE_MINIMUM, SIMPLIFIED_RETURN_TARGET, build_investment_results,
    portfolio_metrics, search_lowest_risk_mix,
)


MOS_THRESHOLD = 0.20
PRACTICAL_RETURN_BUFFER = 0.0025


def valuation_reversal_thresholds(intrinsic_value: float, market_price: float, margin_of_safety: float = MOS_THRESHOLD) -> dict[str, float | bool]:
    """Calculate fixed-value price/value thresholds for a required MOS."""
    if intrinsic_value <= 0 or market_price <= 0 or not 0 <= margin_of_safety < 1:
        raise ValueError("Intrinsic value, market price, and margin of safety are invalid.")
    maximum_price = intrinsic_value * (1 - margin_of_safety)
    minimum_value = market_price / (1 - margin_of_safety)
    return {
        "margin_of_safety_requirement": margin_of_safety,
        "maximum_eligible_market_price": maximum_price,
        "minimum_eligible_intrinsic_value": minimum_value,
        "market_price_change_required": maximum_price / market_price - 1,
        "intrinsic_value_change_required": minimum_value / intrinsic_value - 1,
        "holding_other_inputs_constant": True,
    }


def evaluate_corporate_sensitivity(
    label: str,
    rationale: str,
    investment: dict[str, Any],
    historical: HistoricalInputs | None = None,
    inputs: ValuationInputs | None = None,
    bridge: BridgeInputs | None = None,
    evidence: EvidenceStatus | None = None,
    conservative: ForecastScenario | None = None,
    base: ForecastScenario | None = None,
    direct_wacc_shock: float = 0.0,
    stub_cash_flow_multiplier: float = 1.0,
) -> dict[str, Any]:
    """Run one stress through the actual corporate and integration pathways.

    A direct WACC shock changes only the DCF discount rate. It is distinct from
    changing a CAPM input, which recalculates WACC through capital weights.
    """
    historical = historical or HistoricalInputs()
    inputs = inputs or ValuationInputs()
    bridge = bridge or BridgeInputs()
    evidence = evidence or EvidenceStatus()
    default_base, default_conservative, _ = default_scenarios()
    conservative = conservative or default_conservative
    base = base or default_base
    calculated_wacc = calculate_wacc(inputs, historical)["wacc"]
    override = calculated_wacc + direct_wacc_shock if direct_wacc_shock else None
    corporate = run_corporate_valuation(
        historical=historical, inputs=inputs, bridge=bridge, evidence=evidence,
        discount_rate_override=override, stub_cash_flow_multiplier=stub_cash_flow_multiplier,
        scenario_overrides={"conservative": conservative, "base": base},
    )
    integration = integrate_corporate_and_investment(corporate, investment)
    scenario = corporate["scenarios"]["conservative"]
    return {
        "scenario": label,
        "rationale": rationale,
        "wacc": corporate["wacc"]["wacc"],
        "calculated_capm_wacc": calculated_wacc,
        "direct_wacc_shock_basis_points": direct_wacc_shock * 10_000,
        "discount_rate_method": "direct_discount_rate_sensitivity" if direct_wacc_shock else "calculated_capm_market_value_wacc",
        "stub_cash_flow_multiplier": stub_cash_flow_multiplier,
        "discount_periods": [row["discount_period"] for row in scenario["rows"]],
        "conservative_intrinsic_value": scenario["per_share"],
        "base_intrinsic_value": corporate["scenarios"]["base"]["per_share"],
        "margin_of_safety": corporate["margin_of_safety"],
        "terminal_value_contribution": scenario["terminal_value_contribution"],
        "valuation_screen_pass": corporate["margin_of_safety_thresholds"]["20%"],
        "corporate_evidence_gate": corporate["evidence_status"],
        "corporate_eligibility": corporate["eligibility_status"],
        "permitted_mcd_allocation": integration["actual_permitted_mcd_weight"],
        "financial_action": integration["financial_action_recommendation"],
        "system_recommendation": integration["system_approval_recommendation"],
        "implementation_approval": integration["implementation_approval"],
    }


def corporate_robustness(investment: dict[str, Any], validated_baseline: dict[str, Any] | None = None) -> dict[str, Any]:
    """Evaluate analyst stresses around the corrected October 29 DCF."""
    # Load the baseline market price through the same archived-source path as
    # the primary valuation before constructing any robustness cases.
    validated_baseline = validated_baseline or run_corporate_valuation()
    h = HistoricalInputs(**validated_baseline["historical_inputs"])
    inputs, bridge, evidence = ValuationInputs(), BridgeInputs(), EvidenceStatus()
    base, conservative, _ = default_scenarios()
    rows = [evaluate_corporate_sensitivity("Baseline", "Current corrected October 29 convention.", investment, h, inputs, bridge, evidence)]
    cases = [
        ("WACC +50 bp", "Direct 50 bp discount-rate sensitivity; CAPM inputs and capital weights are held constant.", {}, .005, 1.0),
        ("WACC -50 bp", "Direct 50 bp discount-rate sensitivity; CAPM inputs and capital weights are held constant.", {}, -.005, 1.0),
        ("Terminal growth 1.5%", "Lower perpetual-growth stress below the 2.0% conservative baseline.", {"conservative": replace(conservative, terminal_growth=.015), "base": replace(base, terminal_growth=.015)}, 0.0, 1.0),
        ("Operating margin 44%", "One-point analyst-defined downside to the 45% conservative margin.", {"conservative": replace(conservative, operating_margin=.44)}, 0.0, 1.0),
        ("Revenue growth -100 bp", "Uniform five-year downside to conservative revenue growth.", {"conservative": replace(conservative, revenue_growth=tuple(rate - .01 for rate in conservative.revenue_growth))}, 0.0, 1.0),
        ("Stub FCFF estimate 50/63", "Illustrative remaining-FY2026 FCFF estimate at 50/63 of the baseline stub. The valuation date and discount periods remain fixed.", {}, 0.0, 50 / 63),
        ("Stub FCFF estimate 76/63", "Illustrative remaining-FY2026 FCFF estimate at 76/63 of the baseline stub. The valuation date and discount periods remain fixed.", {}, 0.0, 76 / 63),
        ("Debt fair value +$50M", "Half of the $0.1B reporting increment around the $38.3B disclosure.", {"historical": replace(h, debt_fair_value_2026q2=38_350), "bridge": replace(bridge, debt_fair_value=38_350)}, 0.0, 1.0),
        ("PP&E depreciation -$50M", "Half of the $0.1B reporting increment around the $1.6B disclosure.", {"historical": replace(h, ppe_depreciation_2025=1_550)}, 0.0, 1.0),
        ("Shares +2%", "Dilution/staleness sensitivity around the June point-in-time share proxy.", {"historical": replace(h, shares_2026q2=h.shares_2026q2 * 1.02)}, 0.0, 1.0),
        ("All cash treated as excess", "Illustrative bridge alternative. It is not supported by an excess-cash study.", {"bridge": replace(bridge, operating_cash_required=0)}, 0.0, 1.0),
        ("Combined adverse", "Direct WACC +100 bp, 1.5% terminal growth, 44% margin, growth -100 bp, a 50/63 stub-FCFF estimate, +$50M debt, -$50M PP&E depreciation, and +2% shares. Discount periods remain fixed.", {"historical": replace(h, debt_fair_value_2026q2=38_350, ppe_depreciation_2025=1_550, shares_2026q2=h.shares_2026q2 * 1.02), "bridge": replace(bridge, debt_fair_value=38_350), "conservative": replace(conservative, terminal_growth=.015, operating_margin=.44, revenue_growth=tuple(rate - .01 for rate in conservative.revenue_growth)), "base": replace(base, terminal_growth=.015)}, .01, 50 / 63),
    ]
    for label, rationale, changes, shock, multiplier in cases:
        rows.append(evaluate_corporate_sensitivity(label, rationale, investment, changes.get("historical", h), inputs, changes.get("bridge", bridge), evidence, changes.get("conservative", conservative), changes.get("base", base), shock, multiplier))
    baseline = rows[0]
    impacts = sorted(({"scenario": row["scenario"], "absolute_value_change": abs(row["conservative_intrinsic_value"] - baseline["conservative_intrinsic_value"])} for row in rows[1:]), key=lambda item: item["absolute_value_change"], reverse=True)
    return {"baseline": baseline, "sensitivities": rows, "reversal_thresholds": valuation_reversal_thresholds(baseline["conservative_intrinsic_value"], h.market_price_2026_10_29), "largest_value_effects": impacts, "stub_baseline_fraction": STUB_YEAR_FRACTION, "baseline_calculated_wacc": calculate_wacc(inputs, h)["wacc"]}


def _portfolio_scenario(label: str, sleeves: dict[str, dict[str, float]], covariance: list[list[float]], reference_weights: dict[str, float]) -> dict[str, Any]:
    reoptimized = search_lowest_risk_mix(sleeves, covariance, CORE)
    reference = portfolio_metrics(reference_weights, sleeves, covariance, CORE)
    return {"scenario": label, "reference_metrics": reference, "reference_feasible": reference["expected_return"] >= SIMPLIFIED_RETURN_TARGET and reference["reserve_eligible_weight"] >= RESERVE_MINIMUM, "reoptimized": reoptimized}


def _correlation_stress(covariance: list[list[float]], multiplier: float = 1.25) -> list[list[float]]:
    return [[value if i == j else value * multiplier for j, value in enumerate(row)] for i, row in enumerate(covariance)]


def practical_buffer_blends(investment: dict[str, Any], buffer: float = PRACTICAL_RETURN_BUFFER) -> list[dict[str, Any]]:
    """Search the full 0%-100% one-point stress-blend domain."""
    rows = []
    for blend in range(101):
        weights = {name: (1 - blend / 100) * investment["base"]["allocation"]["weights"][name] + blend / 100 * investment["stress"]["allocation"]["weights"][name] for name in CORE}
        full = portfolio_metrics(weights, investment["base"]["sleeves"], investment["base"]["covariance"], CORE)
        trailing = portfolio_metrics(weights, investment["stress"]["sleeves"], investment["stress"]["covariance"], CORE)
        if min(full["expected_return"], trailing["expected_return"]) >= SIMPLIFIED_RETURN_TARGET + buffer and min(full["reserve_eligible_weight"], trailing["reserve_eligible_weight"]) >= RESERVE_MINIMUM:
            rows.append({"stress_blend": blend / 100, "weights": weights, "minimum_return_headroom": min(full["expected_return"], trailing["expected_return"]) - SIMPLIFIED_RETURN_TARGET})
    return rows


def portfolio_robustness(price_path: str | Path, baseline_corporate: dict[str, Any] | None = None) -> dict[str, Any]:
    investment = build_investment_results(price_path)
    allocations = []
    for window in ("base", "stress"):
        allocation = investment[window]["allocation"]
        headroom = allocation["expected_return"] - SIMPLIFIED_RETURN_TARGET
        allocations.append({"window": window, "weights": allocation["weights"], "expected_return": allocation["expected_return"], "volatility": allocation["volatility"], "return_headroom": headroom, "reserve_headroom": allocation["reserve_eligible_weight"] - RESERVE_MINIMUM, "uniform_cost_break_even_basis_points": headroom * 10_000, "individual_return_break_even_changes": {name: None if weight == 0 else -headroom / weight for name, weight in allocation["weights"].items()}})
    base = investment["base"]
    shifted = {name: {**item, "expected_return": item["expected_return"] - .005} for name, item in base["sleeves"].items()}
    severe = {name: {**item, "expected_return": item["expected_return"] - .01} for name, item in base["sleeves"].items()}
    stresses = [_portfolio_scenario("Base allocation under -50 bp uniform return estimates", shifted, base["covariance"], base["allocation"]["weights"]), _portfolio_scenario("Base allocation under -100 bp uniform return estimates", severe, base["covariance"], base["allocation"]["weights"]), _portfolio_scenario("Base allocation with 25% higher off-diagonal covariance", base["sleeves"], _correlation_stress(base["covariance"]), base["allocation"]["weights"])]
    integration = integrate_corporate_and_investment(baseline_corporate or run_corporate_valuation(), investment)
    return {"allocations": allocations, "jointly_feasible_range": investment["jointly_feasible_range"], "practical_buffer": {"analyst_proposed_return_buffer": PRACTICAL_RETURN_BUFFER, "jointly_feasible_with_buffer": practical_buffer_blends(investment), "note": "A 25 bp buffer is an analyst research control, not a mandate requirement.", "search_domain": "0% through 100% stress blend in 1% increments"}, "portfolio_stresses": stresses, "transaction_cost_sensitivity": investment["transaction_cost_sensitivity"], "baseline_instability": {"largest_weight_change": investment["largest_base_stress_weight_change"], "threshold": .25, "triggered": investment["allocation_instability_flag"]}, "satellite_jointly_feasible": [row for row in investment["satellite_research"] if row["financially_feasible"]], "actual_permitted_mcd_weight": integration["actual_permitted_mcd_weight"]}


def build_robustness_analysis(price_path: str | Path, daily_price_path: str | Path) -> dict[str, Any]:
    investment = build_investment_results(price_path)
    baseline_corporate = run_corporate_valuation(market_price_source_path=daily_price_path)
    corporate = corporate_robustness(investment, baseline_corporate)
    portfolio = portfolio_robustness(price_path, baseline_corporate)
    integration = integrate_corporate_and_investment(baseline_corporate, investment)
    selected_close = select_unadjusted_close_as_of(daily_price_path, date(2026, 10, 29))
    stops = [
        {"condition": "25-point allocation instability", "triggered": portfolio["baseline_instability"]["triggered"], "response": "Do not treat a single-window allocation as robust; use joint-window review."},
        {"condition": "20% conservative MOS", "triggered": not baseline_corporate["margin_of_safety_thresholds"]["20%"], "response": "Do not use valuation as satellite support."},
        {"condition": "Corporate evidence incomplete", "triggered": not integration["corporate_gate_passes"], "response": "Keep direct MCD allocation at zero until shares, debt cost, debt value, and bridge scope are verified."},
        {"condition": "Mandate and issuer evidence incomplete", "triggered": not integration["implementation_approval"], "response": "Block implementation until issuer look-through, holdings, NAV, liquidity, turnover, loss rule, and costs are evidenced."},
    ]
    return {"component": "financial_robustness_analysis", "decision_cutoff": "2026-10-29", "market_data_control": {"selected_unadjusted_close": selected_close, "engine_market_price": baseline_corporate["market_price"], "market_price_evidence": baseline_corporate["market_price_evidence"], "post_cutoff_rows_excluded": True}, "corporate": corporate, "portfolio": portfolio, "integration": {"actual_permitted_mcd_weight": integration["actual_permitted_mcd_weight"], "financial_action": integration["financial_action_recommendation"], "system_recommendation": integration["system_approval_recommendation"], "implementation_approval": integration["implementation_approval"]}, "stop_conditions": stops}
