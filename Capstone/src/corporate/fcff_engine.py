"""Evidence-aware FCFF valuation adapted from Project 1's MCD DCF engine.

Attribution: adapted from ``Correct Project 1 Turn In/src/mcd_project1_fcff.py``.
The Capstone version preserves the five-year FCFF DCF, enterprise-to-equity
bridge, reverse DCF, sensitivity analysis, known-answer check, and invalid
terminal-growth rejection. It does not modify the original submission.

All money values are USD millions unless stated otherwise.  This component is
research-only: its current source inputs include stated provisional limitations.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path
from typing import Any


YEARS = (2026, 2027, 2028, 2029, 2030)
VALUATION_DATE = date(2026, 10, 29)
FIRST_FUTURE_CASH_FLOW_DATE = date(2026, 12, 31)
STUB_DAYS = (FIRST_FUTURE_CASH_FLOW_DATE - VALUATION_DATE).days
STUB_YEAR_FRACTION = STUB_DAYS / 365.0


def valuation_timing_convention() -> dict[str, Any]:
    """Return the disclosed October 29, 2026 valuation-date convention.

    The latest available filing is the June 30 Form 10-Q.  It does not provide
    a reported October 29 balance sheet or a reported Q4 FCFF forecast.  The
    first cash-flow row therefore represents only the remaining calendar-year
    fraction of the FY2026 analyst FCFF forecast.  FY2027-FY2030 remain full
    fiscal-year analyst forecasts.  Full-year FY2026 operating amounts are
    retained internally for the PP&E roll-forward into FY2027, but the portion
    attributable to the period before the valuation date is not valued.
    """

    return {
        "valuation_date": VALUATION_DATE.isoformat(),
        "first_future_cash_flow_date": FIRST_FUTURE_CASH_FLOW_DATE.isoformat(),
        "stub_days": STUB_DAYS,
        "stub_year_fraction": STUB_YEAR_FRACTION,
        "convention": "remaining_calendar_year_stub_then_full_fiscal_years",
        "description": (
            "FY2026 FCFF is multiplied by the 63/365 remaining-calendar-year fraction and discounted "
            "for 63/365 years. FY2027-FY2030 full-year FCFF is discounted at 1+63/365 through 4+63/365 years."
        ),
        "limitation": (
            "No cutoff-compliant reported October 29 operating or balance-sheet data and no disclosed Q4 FCFF forecast "
            "are available; the FY2026 stub is a time-apportioned analyst estimate, not reported interim FCFF."
        ),
    }


@dataclass(frozen=True)
class HistoricalInputs:
    """Observed financial facts available no later than the decision cutoff."""

    revenue_2025: float = 26_885.0
    operating_income_2025: float = 12_393.0
    net_ppe_2025: float = 28_241.0
    ppe_depreciation_2025: float = 1_600.0
    cash_2026q2: float = 822.0
    debt_fair_value_2026q2: float = 38_300.0
    debt_carrying_2026q2: float = 39_863.0
    shares_2026q2: float = 707.641531
    market_price_2026_10_29: float = 257.38
    tax_rate_guidance_midpoint: float = 0.22


@dataclass(frozen=True)
class ValuationInputs:
    """CAPM/WACC components; values are calculated, never hard-coded as WACC."""

    risk_free_rate: float = 0.0505
    beta: float = 0.4372999355894422
    equity_risk_premium: float = 0.0370
    accounting_pre_tax_debt_cost: float = 0.0405
    tax_rate: float = 0.22


@dataclass(frozen=True)
class BridgeInputs:
    """Enterprise-value-to-equity-value convention.

    Operating lease liabilities are excluded from debt because lease costs stay
    in reported operating expenses/EBIT and FCFF is not adjusted to an
    ownership-equivalent basis.  Deducting them would double count leases.
    """

    debt_fair_value: float = 38_300.0
    cash_and_equivalents: float = 822.0
    operating_cash_required: float = 822.0
    operating_lease_liabilities: float = 0.0
    non_operating_assets: float = 0.0
    lease_liabilities_included_in_debt: bool = False
    notes: tuple[str, ...] = (
        "All reported cash is treated as operating cash because no supported excess-cash policy is available.",
        "Operating lease liabilities are excluded to avoid double counting lease costs included in EBIT.",
        "No verified non-operating asset value is added.",
    )


@dataclass(frozen=True)
class ForecastScenario:
    """Explicit analyst assumptions, separate from historical financial facts."""

    name: str
    revenue_growth: tuple[float, float, float, float, float]
    operating_margin: float
    capex: tuple[float, float, float, float, float]
    nwc_investment_pct_of_revenue_change: float
    terminal_growth: float
    rationale: str
    operating_margin_by_year: tuple[float, float, float, float, float] | None = None


@dataclass(frozen=True)
class EvidenceStatus:
    """Evidence gates that prevent this research valuation being decision-grade."""

    fully_diluted_cutoff_share_count_verified: bool = False
    forward_marginal_debt_cost_verified: bool = False
    cutoff_debt_fair_value_verified: bool = False
    bridge_scope_verified: bool = False
    notes: tuple[str, ...] = (
        "707.641531M is a June 30 point-in-time common-share proxy, not an exact October 29 fully diluted share count.",
        "4.05% is a historical accounting cost-of-debt proxy, not a forward marginal borrowing cost.",
        "$38.3B debt fair value is from June 30 and is stale relative to the October 29 decision date.",
        "Lease and non-operating-asset bridge scope remains an explicit research limitation.",
    )

    @property
    def complete(self) -> bool:
        return (
            self.fully_diluted_cutoff_share_count_verified
            and self.forward_marginal_debt_cost_verified
            and self.cutoff_debt_fair_value_verified
            and self.bridge_scope_verified
        )


def default_scenarios() -> tuple[ForecastScenario, ...]:
    """Return documented base, conservative, and optimistic operating cases."""

    return (
        ForecastScenario(
            name="base",
            revenue_growth=(0.040, 0.040, 0.035, 0.030, 0.025),
            operating_margin=0.461,
            capex=(3_800.0, 4_000.0, 3_900.0, 3_800.0, 3_700.0),
            nwc_investment_pct_of_revenue_change=0.008,
            terminal_growth=0.025,
            rationale=(
                "Revenue path retains Project 1's explicit growth curve as an analyst base case. "
                "46.1% operating margin equals FY2025 reported operating margin and is consistent "
                "with management's mid-to-high-40% FY2026 outlook. FY2026 capex of $3.8B is the "
                "midpoint of $3.7B-$3.9B guidance; later capex and 0.8% working-capital investment "
                "remain analyst assumptions."
            ),
        ),
        ForecastScenario(
            name="conservative",
            revenue_growth=(0.030, 0.025, 0.020, 0.020, 0.020),
            operating_margin=0.450,
            capex=(3_900.0, 4_100.0, 4_000.0, 3_900.0, 3_800.0),
            nwc_investment_pct_of_revenue_change=0.010,
            terminal_growth=0.020,
            rationale=(
                "The conservative value comes from lower operating drivers—not an arbitrary share-price "
                "haircut: slower growth, a 45.0% operating margin below FY2025 and within the low end "
                "of 'mid-to-high 40s' guidance, higher capex, higher working-capital investment, and "
                "a lower 2.0% terminal-growth rate."
            ),
        ),
        ForecastScenario(
            name="optimistic",
            revenue_growth=(0.050, 0.045, 0.040, 0.035, 0.030),
            operating_margin=0.470,
            capex=(3_700.0, 3_800.0, 3_700.0, 3_600.0, 3_500.0),
            nwc_investment_pct_of_revenue_change=0.006,
            terminal_growth=0.025,
            rationale=(
                "Optimistic case uses stronger growth, a 47.0% operating margin consistent with the "
                "high end of management's range, and lower but still material capex/working-capital "
                "requirements. These are analyst scenarios, not management forecasts."
            ),
        ),
    )


def apply_approved_operating_adjustment(
    scenario: ForecastScenario,
    affected_assumption: str,
    proposed_value: float,
    scenario_name: str = "ai_validated_conservative",
) -> ForecastScenario:
    """Return a separately named scenario with one approved operating change.

    This deliberately accepts only the bounded operating drivers exposed to the
    AI review workflow.  It never changes WACC, the equity bridge, market price,
    evidence gates, or the original scenario object.
    """

    if affected_assumption == "operating_margin":
        return ForecastScenario(
            name=scenario_name,
            revenue_growth=scenario.revenue_growth,
            operating_margin=proposed_value,
            capex=scenario.capex,
            nwc_investment_pct_of_revenue_change=scenario.nwc_investment_pct_of_revenue_change,
            terminal_growth=scenario.terminal_growth,
            rationale=f"Human-approved AI research scenario: operating margin changed from {scenario.operating_margin:.2%} to {proposed_value:.2%}. {scenario.rationale}",
        )
    if affected_assumption == "operating_margin_year_1":
        original_margins = scenario.operating_margin_by_year or (scenario.operating_margin,) * len(YEARS)
        return ForecastScenario(
            name=scenario_name,
            revenue_growth=scenario.revenue_growth,
            operating_margin=scenario.operating_margin,
            capex=scenario.capex,
            nwc_investment_pct_of_revenue_change=scenario.nwc_investment_pct_of_revenue_change,
            terminal_growth=scenario.terminal_growth,
            operating_margin_by_year=(proposed_value, *original_margins[1:]),
            rationale=f"Human-approved AI research scenario: only FY{YEARS[0]} operating margin changed from {original_margins[0]:.2%} to {proposed_value:.2%}; later years are unchanged. {scenario.rationale}",
        )
    if affected_assumption == "revenue_growth_year_1":
        return ForecastScenario(
            name=scenario_name,
            revenue_growth=(proposed_value, *scenario.revenue_growth[1:]),
            operating_margin=scenario.operating_margin,
            capex=scenario.capex,
            nwc_investment_pct_of_revenue_change=scenario.nwc_investment_pct_of_revenue_change,
            terminal_growth=scenario.terminal_growth,
            rationale=f"Human-approved AI research scenario: year-one revenue growth changed from {scenario.revenue_growth[0]:.2%} to {proposed_value:.2%}. {scenario.rationale}",
        )
    raise ValueError(f"Unsupported approved operating adjustment: {affected_assumption}")


def calculate_wacc(inputs: ValuationInputs, historical: HistoricalInputs) -> dict[str, float]:
    """Calculate CAPM cost of equity and market-value WACC from individual inputs."""

    _validate_rate(inputs.risk_free_rate, "risk-free rate")
    _validate_rate(inputs.equity_risk_premium, "equity risk premium")
    _validate_rate(inputs.accounting_pre_tax_debt_cost, "pre-tax debt cost")
    _validate_rate(inputs.tax_rate, "tax rate")
    if inputs.beta < 0:
        raise ValueError("Beta must be non-negative.")
    if historical.market_price_2026_10_29 <= 0 or historical.shares_2026q2 <= 0 or historical.debt_fair_value_2026q2 <= 0:
        raise ValueError("Market price, shares, and debt fair value must be positive.")
    market_equity = historical.market_price_2026_10_29 * historical.shares_2026q2
    total_capital = market_equity + historical.debt_fair_value_2026q2
    equity_weight = market_equity / total_capital
    debt_weight = historical.debt_fair_value_2026q2 / total_capital
    cost_of_equity = inputs.risk_free_rate + inputs.beta * inputs.equity_risk_premium
    after_tax_debt_cost = inputs.accounting_pre_tax_debt_cost * (1.0 - inputs.tax_rate)
    wacc = equity_weight * cost_of_equity + debt_weight * after_tax_debt_cost
    return {
        "market_equity": market_equity,
        "debt_fair_value": historical.debt_fair_value_2026q2,
        "equity_weight": equity_weight,
        "debt_weight": debt_weight,
        "cost_of_equity": cost_of_equity,
        "after_tax_debt_cost": after_tax_debt_cost,
        "wacc": wacc,
    }


def _validate_rate(value: float, label: str) -> None:
    if not 0 <= value < 1:
        raise ValueError(f"{label.title()} must be between 0% and 100%.")


def _validate_scenario(scenario: ForecastScenario, wacc: float) -> None:
    if len(scenario.revenue_growth) != len(YEARS) or len(scenario.capex) != len(YEARS):
        raise ValueError("Each scenario needs exactly five annual growth and capex values.")
    if any(rate <= -1 for rate in scenario.revenue_growth):
        raise ValueError("Annual revenue growth must be above -100%.")
    if not 0 < scenario.operating_margin < 1:
        raise ValueError("Operating margin must be between 0% and 100%.")
    if scenario.operating_margin_by_year is not None:
        if len(scenario.operating_margin_by_year) != len(YEARS) or any(not 0 < margin < 1 for margin in scenario.operating_margin_by_year):
            raise ValueError("Year-specific operating margins must contain five values between 0% and 100%.")
    if scenario.nwc_investment_pct_of_revenue_change < 0:
        raise ValueError("Working-capital investment rate cannot be negative.")
    if scenario.terminal_growth >= wacc:
        raise ValueError("Terminal growth must be less than WACC.")
    if scenario.terminal_growth < -1:
        raise ValueError("Terminal growth must exceed -100%.")


def project_fcff(historical: HistoricalInputs, scenario: ForecastScenario) -> list[dict[str, float]]:
    """Project five fiscal years and value only cash flows after the valuation date."""

    depreciation_rate = historical.ppe_depreciation_2025 / historical.net_ppe_2025
    prior_revenue = historical.revenue_2025
    prior_ppe = historical.net_ppe_2025
    rows: list[dict[str, float]] = []
    margins = scenario.operating_margin_by_year or (scenario.operating_margin,) * len(YEARS)
    for year_index, (year, growth, capex, margin) in enumerate(zip(YEARS, scenario.revenue_growth, scenario.capex, margins)):
        revenue = prior_revenue * (1.0 + growth)
        operating_income = revenue * margin
        depreciation = prior_ppe * depreciation_rate
        nwc_investment = (revenue - prior_revenue) * scenario.nwc_investment_pct_of_revenue_change
        nopat = operating_income * (1.0 - historical.tax_rate_guidance_midpoint)
        full_year_fcff = nopat + depreciation - capex - nwc_investment
        cash_flow_fraction = STUB_YEAR_FRACTION if year_index == 0 else 1.0
        fcff = full_year_fcff * cash_flow_fraction
        discount_period = STUB_YEAR_FRACTION + year_index
        ending_ppe = prior_ppe + capex - depreciation
        if ending_ppe <= 0:
            raise ValueError(f"FY{year} PP&E becomes non-positive.")
        rows.append({
            "year": year,
            "revenue": revenue,
            "operating_margin": margin,
            "operating_income": operating_income,
            "nopat": nopat,
            "depreciation": depreciation,
            "capex": capex,
            "nwc_investment": nwc_investment,
            "full_year_fcff": full_year_fcff,
            "fcff": fcff,
            "cash_flow_fraction": cash_flow_fraction,
            "discount_period": discount_period,
            "cash_flow_period": "FY2026 remaining stub (Oct. 30-Dec. 31)" if year_index == 0 else f"FY{year} full year",
            "beginning_ppe": prior_ppe,
            "ending_ppe": ending_ppe,
            "ppe_rollforward_gap": ending_ppe - (prior_ppe + capex - depreciation),
        })
        prior_revenue, prior_ppe = revenue, ending_ppe
    return rows


def value_scenario(
    historical: HistoricalInputs,
    scenario: ForecastScenario,
    wacc: float,
    bridge: BridgeInputs,
    stub_cash_flow_multiplier: float = 1.0,
) -> dict[str, Any]:
    """Value an FCFF operating scenario and reconcile the equity bridge."""

    _validate_rate(wacc, "WACC")
    _validate_scenario(scenario, wacc)
    if bridge.lease_liabilities_included_in_debt:
        raise ValueError("Lease liabilities cannot be deducted while lease costs remain in EBIT/FCFF.")
    if bridge.operating_cash_required > bridge.cash_and_equivalents:
        raise ValueError("Required operating cash cannot exceed reported cash.")
    if bridge.debt_fair_value <= 0 or bridge.operating_lease_liabilities < 0 or bridge.non_operating_assets < 0:
        raise ValueError("Bridge inputs contain an invalid negative or zero value.")
    if stub_cash_flow_multiplier <= 0:
        raise ValueError("Stub cash-flow multiplier must be positive.")

    rows = project_fcff(historical, scenario)
    if stub_cash_flow_multiplier != 1.0:
        # This is a cash-flow-estimate sensitivity, not a timing sensitivity.
        # The valuation date and all discount periods remain unchanged.
        rows[0] = {
            **rows[0],
            "fcff": rows[0]["fcff"] * stub_cash_flow_multiplier,
            "stub_cash_flow_multiplier": stub_cash_flow_multiplier,
        }
    pv_explicit = sum(row["fcff"] / (1.0 + wacc) ** row["discount_period"] for row in rows)
    terminal_value = rows[-1]["full_year_fcff"] * (1.0 + scenario.terminal_growth) / (wacc - scenario.terminal_growth)
    pv_terminal = terminal_value / (1.0 + wacc) ** rows[-1]["discount_period"]
    enterprise_value = pv_explicit + pv_terminal
    excess_cash = bridge.cash_and_equivalents - bridge.operating_cash_required
    equity_value = enterprise_value + excess_cash + bridge.non_operating_assets - bridge.debt_fair_value
    per_share = equity_value / historical.shares_2026q2
    bridge_reconciliation = equity_value - (
        enterprise_value + excess_cash + bridge.non_operating_assets - bridge.debt_fair_value
    )
    return {
        "scenario": scenario.name,
        "valuation_timing": valuation_timing_convention(),
        "stub_cash_flow_multiplier": stub_cash_flow_multiplier,
        "rows": rows,
        "wacc": wacc,
        "terminal_growth": scenario.terminal_growth,
        "pv_explicit": pv_explicit,
        "terminal_value": terminal_value,
        "pv_terminal": pv_terminal,
        "enterprise_value": enterprise_value,
        "terminal_value_contribution": pv_terminal / enterprise_value,
        "bridge": {
            "debt_fair_value": bridge.debt_fair_value,
            "reported_cash": bridge.cash_and_equivalents,
            "required_operating_cash": bridge.operating_cash_required,
            "excess_cash": excess_cash,
            "operating_lease_liabilities_deducted": 0.0,
            "non_operating_assets": bridge.non_operating_assets,
            "equity_value": equity_value,
            "reconciliation_gap": bridge_reconciliation,
        },
        "shares_proxy": historical.shares_2026q2,
        "per_share": per_share,
    }


def reverse_dcf_uniform_growth_shift(
    target_price: float,
    historical: HistoricalInputs,
    scenario: ForecastScenario,
    wacc: float,
    bridge: BridgeInputs,
    lower_shift: float = -0.10,
    upper_shift: float = 0.15,
) -> float | None:
    """Find the uniform five-year growth shift that matches a target price."""

    if target_price <= 0:
        raise ValueError("Target price must be positive.")

    def gap(shift: float) -> float:
        shifted = ForecastScenario(
            name="reverse_dcf",
            revenue_growth=tuple(rate + shift for rate in scenario.revenue_growth),
            operating_margin=scenario.operating_margin,
            capex=scenario.capex,
            nwc_investment_pct_of_revenue_change=scenario.nwc_investment_pct_of_revenue_change,
            terminal_growth=scenario.terminal_growth,
            rationale="Reverse DCF numerical scenario.",
        )
        return value_scenario(historical, shifted, wacc, bridge)["per_share"] - target_price

    low_gap, high_gap = gap(lower_shift), gap(upper_shift)
    if low_gap * high_gap > 0:
        return None
    for _ in range(100):
        midpoint = (lower_shift + upper_shift) / 2
        middle_gap = gap(midpoint)
        if abs(middle_gap) < 1e-8:
            return midpoint
        if low_gap * middle_gap <= 0:
            upper_shift = midpoint
        else:
            lower_shift, low_gap = midpoint, middle_gap
    return (lower_shift + upper_shift) / 2


def sensitivity_analysis(
    historical: HistoricalInputs,
    inputs: ValuationInputs,
    bridge: BridgeInputs,
    base_scenario: ForecastScenario,
) -> dict[str, Any]:
    """Return requested WACC, terminal-growth, margin, share, and debt-cost sensitivities."""

    base_wacc = calculate_wacc(inputs, historical)["wacc"]
    wacc_terminal: dict[str, dict[str, float | None]] = {}
    for wacc in (base_wacc - 0.005, base_wacc, base_wacc + 0.005):
        row: dict[str, float | None] = {}
        for terminal_growth in (0.020, 0.025, 0.030):
            if terminal_growth >= wacc:
                row[f"{terminal_growth:.1%}"] = None
            else:
                changed = _replace_scenario(base_scenario, terminal_growth=terminal_growth)
                row[f"{terminal_growth:.1%}"] = value_scenario(historical, changed, wacc, bridge)["per_share"]
        wacc_terminal[f"{wacc:.4%}"] = row

    margin_values = {}
    for margin in (0.450, base_scenario.operating_margin, 0.470):
        changed = _replace_scenario(base_scenario, operating_margin=margin)
        margin_values[f"{margin:.1%}"] = value_scenario(historical, changed, base_wacc, bridge)["per_share"]

    share_values = {}
    for shift in (-0.02, 0.0, 0.02):
        changed_historical = _replace_historical(historical, shares_2026q2=historical.shares_2026q2 * (1.0 + shift))
        changed_wacc = calculate_wacc(inputs, changed_historical)["wacc"]
        share_values[f"{shift:+.0%}"] = value_scenario(changed_historical, base_scenario, changed_wacc, bridge)["per_share"]

    debt_cost_values = {}
    for shift in (-0.01, 0.0, 0.01):
        changed_inputs = _replace_inputs(inputs, accounting_pre_tax_debt_cost=inputs.accounting_pre_tax_debt_cost + shift)
        changed_wacc = calculate_wacc(changed_inputs, historical)["wacc"]
        debt_cost_values[f"{shift:+.0%}"] = {
            "wacc": changed_wacc,
            "per_share": value_scenario(historical, base_scenario, changed_wacc, bridge)["per_share"],
        }
    return {
        "wacc_terminal_growth_per_share": wacc_terminal,
        "operating_margin_per_share": margin_values,
        "share_count_proxy_per_share": share_values,
        "pre_tax_debt_cost": debt_cost_values,
    }


def _replace_scenario(scenario: ForecastScenario, **changes: Any) -> ForecastScenario:
    values = asdict(scenario)
    values.update(changes)
    return ForecastScenario(**values)


def _replace_historical(historical: HistoricalInputs, **changes: Any) -> HistoricalInputs:
    values = asdict(historical)
    values.update(changes)
    return HistoricalInputs(**values)


def _replace_inputs(inputs: ValuationInputs, **changes: Any) -> ValuationInputs:
    values = asdict(inputs)
    values.update(changes)
    return ValuationInputs(**values)


def synthetic_known_answer_check() -> float:
    """Independent DCF reconciliation retained from Project 1."""

    fcff, rates, rate, growth = 100.0, (0.08, 0.06, 0.05, 0.04, 0.03), 0.10, 0.03
    explicit = 0.0
    for index, annual_growth in enumerate(rates, start=1):
        fcff *= 1.0 + annual_growth
        explicit += fcff / (1.0 + rate) ** index
    terminal = fcff * (1.0 + growth) / (rate - growth)
    enterprise = explicit + terminal / (1.0 + rate) ** 5
    value_per_share = (enterprise + 50.0 - 300.0) / 50.0
    if abs(value_per_share - 27.4974) > 0.0001:
        raise ValueError("Synthetic DCF reconciliation failed.")
    return value_per_share


def synthetic_timing_known_answer_check() -> float:
    """Independent two-period stub-timing reconciliation used by development tests."""

    wacc, terminal_growth, stub_fraction = 0.10, 0.0, 0.5
    stub_fcff, full_year_fcff = 50.0, 100.0
    final_period = 1.0 + stub_fraction
    explicit = stub_fcff / (1.0 + wacc) ** stub_fraction + full_year_fcff / (1.0 + wacc) ** final_period
    terminal = full_year_fcff * (1.0 + terminal_growth) / (wacc - terminal_growth)
    enterprise = explicit + terminal / (1.0 + wacc) ** final_period
    expected = 1001.1357187078718
    if abs(enterprise - expected) > 0.0001:
        raise ValueError("Synthetic timing reconciliation failed.")
    return enterprise


def run_corporate_valuation(
    historical: HistoricalInputs | None = None,
    inputs: ValuationInputs | None = None,
    bridge: BridgeInputs | None = None,
    evidence: EvidenceStatus | None = None,
    approved_ai_adjustment: dict[str, Any] | None = None,
    discount_rate_override: float | None = None,
    stub_cash_flow_multiplier: float = 1.0,
    market_price_source_path: str | Path | None = None,
    scenario_overrides: dict[str, ForecastScenario] | None = None,
) -> dict[str, Any]:
    """Produce structured corporate outputs for the future investment component."""

    using_default_historical = historical is None
    historical = historical or HistoricalInputs()
    inputs = inputs or ValuationInputs()
    bridge = bridge or BridgeInputs()
    evidence = evidence or EvidenceStatus()
    market_price_evidence = None
    if using_default_historical:
        from corporate.market_data_controls import archived_unadjusted_close_evidence

        source_path = Path(market_price_source_path) if market_price_source_path else Path(__file__).resolve().parents[2] / "data" / "raw" / "yahoo-MCD-daily-2026-10-29.json"
        market_price_evidence = archived_unadjusted_close_evidence(source_path, VALUATION_DATE)
        historical = _replace_historical(historical, market_price_2026_10_29=float(market_price_evidence["valuation_price_rounded_usd"]))
    wacc_detail = calculate_wacc(inputs, historical)
    calculated_wacc = wacc_detail["wacc"]
    if discount_rate_override is not None:
        _validate_rate(discount_rate_override, "WACC override")
        wacc_detail = {
            **wacc_detail,
            "calculated_wacc": calculated_wacc,
            "wacc": discount_rate_override,
            "wacc_method": "direct_discount_rate_sensitivity",
            "wacc_override_basis_points": (discount_rate_override - calculated_wacc) * 10_000,
        }
    else:
        wacc_detail = {**wacc_detail, "wacc_method": "calculated_capm_market_value_wacc"}
    scenario_definitions = {scenario.name: scenario for scenario in default_scenarios()}
    if scenario_overrides:
        unknown = set(scenario_overrides) - set(scenario_definitions)
        if unknown:
            raise ValueError(f"Unknown scenario override(s): {sorted(unknown)}")
        scenario_definitions.update(scenario_overrides)
    scenarios = {name: value_scenario(historical, scenario, wacc_detail["wacc"], bridge, stub_cash_flow_multiplier) for name, scenario in scenario_definitions.items()}
    decision_scenario = "conservative"
    ai_scenario_trace = None
    if approved_ai_adjustment is not None:
        target = approved_ai_adjustment.get("target_scenario", "conservative")
        if target != "conservative":
            raise ValueError("AI adjustments may target only the separate conservative decision scenario.")
        adjusted = apply_approved_operating_adjustment(
            scenario_definitions[target],
            approved_ai_adjustment["affected_assumption"],
            float(approved_ai_adjustment["proposed_value"]),
        )
        scenarios[adjusted.name] = value_scenario(historical, adjusted, wacc_detail["wacc"], bridge, stub_cash_flow_multiplier)
        decision_scenario = adjusted.name
        ai_scenario_trace = {
            "status": "human_approved_applied",
            "target_scenario": target,
            "decision_scenario": decision_scenario,
            "affected_assumption": approved_ai_adjustment["affected_assumption"],
            "prior_value": approved_ai_adjustment["current_assumption"],
            "applied_value": approved_ai_adjustment["proposed_value"],
            "units": approved_ai_adjustment["units"],
            "source_id": approved_ai_adjustment.get("source_id"),
            "human_approval": approved_ai_adjustment.get("human_approval"),
        }
    conservative_value = scenarios[decision_scenario]["per_share"]
    market_price = historical.market_price_2026_10_29
    # Margin of safety is intrinsic-value-relative.  The market-price-relative
    # figure is separately reported as implied downside/upside and is not MOS.
    margin_of_safety = (conservative_value - market_price) / conservative_value
    implied_market_price_downside = (conservative_value - market_price) / market_price
    threshold_results = {f"{threshold:.0%}": margin_of_safety >= threshold for threshold in (0.10, 0.20, 0.30)}
    reverse_shift = reverse_dcf_uniform_growth_shift(market_price, historical, default_scenarios()[0], wacc_detail["wacc"], bridge)
    reasons = list(evidence.notes)
    if margin_of_safety < 0.10:
        reasons.append("Conservative intrinsic value does not meet even the proposed 10% margin-of-safety threshold.")
    eligibility_status = "eligible" if evidence.complete and threshold_results["20%"] else "insufficient_evidence"
    if evidence.complete and not threshold_results["20%"]:
        eligibility_status = "ineligible"
    return {
        "component": "corporate_fcff",
        "decision_cutoff": "2026-10-29",
        "valuation_timing": valuation_timing_convention(),
        "decision_grade": False,
        "evidence_status": "complete" if evidence.complete else "provisional_with_blockers",
        "evidence_blockers": list(evidence.notes),
        "historical_inputs": asdict(historical),
        "market_price_evidence": market_price_evidence,
        "wacc": wacc_detail,
        "bridge_policy": asdict(bridge),
        "scenarios": scenarios,
        "decision_scenario": decision_scenario,
        "ai_scenario_trace": ai_scenario_trace,
        "market_price": market_price,
        "conservative_intrinsic_value": conservative_value,
        "margin_of_safety": margin_of_safety,
        "implied_market_price_downside": implied_market_price_downside,
        "margin_of_safety_thresholds": threshold_results,
        "eligibility_status": eligibility_status,
        "eligibility_reasons": reasons,
        "reverse_dcf_uniform_growth_shift": reverse_shift,
        "sensitivity": sensitivity_analysis(historical, inputs, bridge, default_scenarios()[0]),
        "known_answer_per_share": synthetic_known_answer_check(),
        "timing_known_answer_enterprise_value": synthetic_timing_known_answer_check(),
    }
