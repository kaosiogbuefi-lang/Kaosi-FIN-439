"""Meridian completed-month portfolio analytics.

Attribution: adapted from ``Project 2 Turn In/portfolio.py`` and
``Project 2 Turn In/app_logic.py``.  The original submission is untouched.
Returns are arithmetic monthly averages annualized by multiplying by 12;
volatility is sample monthly standard deviation multiplied by sqrt(12).
"""

from __future__ import annotations

import csv
from itertools import product
from math import sqrt
from pathlib import Path
from statistics import mean, stdev
from typing import Any


CORE = ("BIL", "IEF", "LQD", "VT")
WITH_MCD = (*CORE, "MCD")
RESERVE_ELIGIBLE = {"BIL", "IEF"}
SIMPLIFIED_RETURN_TARGET = 0.065
RESERVE_MINIMUM = 0.03
BENCHMARK_WEIGHTS = {"BIL": 0.0, "IEF": 0.0, "LQD": 0.40, "VT": 0.60}


def load_completed_month_prices(path: str | Path, required: tuple[str, ...] = WITH_MCD) -> tuple[list[str], dict[str, list[float]]]:
    """Load the retained 61-observation dataset and validate completed-month alignment."""

    dataset = Path(path)
    if not dataset.is_file():
        raise FileNotFoundError(
            f"Completed-month price dataset is missing: {dataset}. "
            "See data/README.md for exact-archive and reconstructed-data procedures."
        )
    with dataset.open(newline="", encoding="utf-8-sig") as source:
        rows = list(csv.DictReader(source))
        headers = source.seek(0)  # noqa: F841 - confirms the source is seekable/readable
    if not rows or not rows[0]:
        raise ValueError("Price dataset is empty.")
    if "month" not in rows[0]:
        raise ValueError("Price dataset must include a month column.")
    if any(name not in rows[0] for name in required):
        raise ValueError("Price dataset is missing a required asset column.")
    months = [row["month"] for row in rows]
    if len(months) != 61 or months[0] != "2021-09" or months[-1] != "2026-09":
        raise ValueError("Dataset must contain exactly 61 completed-month observations from 2021-09 through 2026-09.")
    expected = _month_sequence(months[0], len(months))
    if months != expected:
        raise ValueError("Price dataset months are not consecutive.")
    prices = {name: [] for name in required}
    for row_number, row in enumerate(rows, start=2):
        for name in required:
            try:
                value = float(row[name])
            except (TypeError, ValueError) as error:
                raise ValueError(f"Price row {row_number}, {name} is not numeric.") from error
            if value <= 0:
                raise ValueError(f"Price row {row_number}, {name} must be positive.")
            prices[name].append(value)
    return months, prices


def _month_sequence(start: str, count: int) -> list[str]:
    year, month = (int(piece) for piece in start.split("-"))
    output = []
    for _ in range(count):
        output.append(f"{year:04d}-{month:02d}")
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return output


def monthly_returns(prices: dict[str, list[float]]) -> dict[str, list[float]]:
    return {name: [later / earlier - 1 for earlier, later in zip(values, values[1:])] for name, values in prices.items()}


def estimate_statistics(returns: dict[str, list[float]], names: tuple[str, ...]) -> tuple[dict[str, dict[str, float]], list[list[float]], dict[str, dict[str, float]]]:
    """Return annualized arithmetic estimates, sample covariance, and correlations."""

    if any(len(returns[name]) < 2 for name in names):
        raise ValueError("At least two returns are required for statistics.")
    if len({len(returns[name]) for name in names}) != 1:
        raise ValueError("Return series must have equal lengths.")
    sleeves = {name: {"expected_return": mean(returns[name]) * 12, "volatility": stdev(returns[name]) * sqrt(12)} for name in names}
    covariance = [[_sample_covariance(returns[left], returns[right]) * 12 for right in names] for left in names]
    correlations = {
        left: {right: covariance[i][j] / (sleeves[left]["volatility"] * sleeves[right]["volatility"]) for j, right in enumerate(names)}
        for i, left in enumerate(names)
    }
    _validate_covariance(covariance, names)
    return sleeves, covariance, correlations


def _sample_covariance(left: list[float], right: list[float]) -> float:
    left_mean, right_mean = mean(left), mean(right)
    return sum((a - left_mean) * (b - right_mean) for a, b in zip(left, right)) / (len(left) - 1)


def _validate_covariance(covariance: list[list[float]], names: tuple[str, ...]) -> None:
    if len(covariance) != len(names) or any(len(row) != len(names) for row in covariance):
        raise ValueError("Covariance matrix has an invalid shape.")
    for i in range(len(names)):
        if covariance[i][i] < -1e-15:
            raise ValueError("Covariance diagonal cannot be negative.")
        for j in range(len(names)):
            if abs(covariance[i][j] - covariance[j][i]) > 1e-12:
                raise ValueError("Covariance matrix must be symmetric.")


def portfolio_metrics(weights: dict[str, float], sleeves: dict[str, dict[str, float]], covariance: list[list[float]], names: tuple[str, ...]) -> dict[str, float]:
    _validate_weights(weights, names)
    expected_return = sum(weights[name] * sleeves[name]["expected_return"] for name in names)
    variance = sum(weights[left] * weights[right] * covariance[i][j] for i, left in enumerate(names) for j, right in enumerate(names))
    if variance < -1e-12:
        raise ValueError("Portfolio variance cannot be negative.")
    return {
        "expected_return": expected_return,
        "volatility": sqrt(max(0.0, variance)),
        "reserve_eligible_weight": sum(weights.get(name, 0.0) for name in RESERVE_ELIGIBLE),
    }


def _validate_weights(weights: dict[str, float], names: tuple[str, ...]) -> None:
    if set(weights) != set(names):
        raise ValueError("Weights must contain every asset exactly once.")
    if any(weight < -1e-12 for weight in weights.values()):
        raise ValueError("Weights must be long-only.")
    if abs(sum(weights.values()) - 1.0) > 1e-10:
        raise ValueError("Weights must sum to 100%.")


def search_lowest_risk_mix(sleeves: dict[str, dict[str, float]], covariance: list[list[float]], names: tuple[str, ...], objective: float = SIMPLIFIED_RETURN_TARGET, reserve_minimum: float = RESERVE_MINIMUM, step: float = 0.05) -> dict[str, Any] | None:
    """Long-only exhaustive grid search adapted from Project 2."""

    if step <= 0 or abs(round(1 / step) * step - 1) > 1e-12:
        raise ValueError("Step must divide 100% exactly.")
    units = round(1 / step)
    best = None
    for prefix in product(range(units + 1), repeat=len(names) - 1):
        final_unit = units - sum(prefix)
        if final_unit < 0:
            continue
        weights = {name: unit * step for name, unit in zip(names, (*prefix, final_unit))}
        metrics = portfolio_metrics(weights, sleeves, covariance, names)
        if metrics["expected_return"] < objective or metrics["reserve_eligible_weight"] < reserve_minimum:
            continue
        result = {"weights": weights, **metrics}
        if best is None or result["volatility"] < best["volatility"] - 1e-15:
            best = result
    return best


def _evaluate_core_window(returns: dict[str, list[float]], last_36: bool) -> dict[str, Any]:
    selected = {name: values[-36:] if last_36 else values for name, values in returns.items() if name in CORE}
    sleeves, covariance, correlations = estimate_statistics(selected, CORE)
    allocation = search_lowest_risk_mix(sleeves, covariance, CORE)
    benchmark = portfolio_metrics(BENCHMARK_WEIGHTS, sleeves, covariance, CORE)
    return {"sleeves": sleeves, "covariance": covariance, "correlations": correlations, "allocation": allocation, "benchmark": {"weights": BENCHMARK_WEIGHTS, **benchmark}, "returns_observations": len(next(iter(selected.values())))}


def apply_annual_cost(sleeves: dict[str, dict[str, float]], annual_cost: float) -> dict[str, dict[str, float]]:
    """Apply an illustrative cost overlay once to gross historical returns."""

    if annual_cost < 0:
        raise ValueError("Annual cost must be nonnegative.")
    return {name: {**values, "expected_return": values["expected_return"] - annual_cost} for name, values in sleeves.items()}


def cost_sensitivity(base: dict[str, Any], stress: dict[str, Any]) -> list[dict[str, Any]]:
    """Show 0/10/25/50 bp illustrative overlays without claiming verified costs."""

    rows = []
    for basis_points in (0, 10, 25, 50):
        cost = basis_points / 10_000
        base_sleeves = apply_annual_cost(base["sleeves"], cost)
        stress_sleeves = apply_annual_cost(stress["sleeves"], cost)
        base_allocation = search_lowest_risk_mix(base_sleeves, base["covariance"], CORE)
        stress_allocation = search_lowest_risk_mix(stress_sleeves, stress["covariance"], CORE)
        rows.append({
            "cost_basis_points": basis_points,
            "base_allocation": base_allocation,
            "stress_allocation": stress_allocation,
            "note": "Illustrative overlay only; adjusted-price returns may already include fund expenses and trading costs are unverified.",
        })
    return rows


def allocation_instability_flag(largest_weight_change: float) -> bool:
    """Flag a 25 percentage-point move inclusively, per Meridian's model rule."""
    return largest_weight_change >= 0.25


def jointly_feasible_range(base: dict[str, Any], stress: dict[str, Any]) -> dict[str, Any] | None:
    """Find blend endpoints that meet simplified constraints in both return windows."""

    if base["allocation"] is None or stress["allocation"] is None:
        return None
    candidates = []
    for unit in range(101):
        blend = unit / 100
        weights = {name: (1 - blend) * base["allocation"]["weights"][name] + blend * stress["allocation"]["weights"][name] for name in CORE}
        base_metrics = portfolio_metrics(weights, base["sleeves"], base["covariance"], CORE)
        stress_metrics = portfolio_metrics(weights, stress["sleeves"], stress["covariance"], CORE)
        if all(metrics["expected_return"] >= SIMPLIFIED_RETURN_TARGET and metrics["reserve_eligible_weight"] >= RESERVE_MINIMUM for metrics in (base_metrics, stress_metrics)):
            candidates.append({"stress_blend": blend, "weights": weights})
    if not candidates:
        return None
    return {"lower": candidates[0], "upper": candidates[-1], "method": "1% blend grid; every reported endpoint meets the simplified return and reserve constraints in both windows."}


def satellite_scenarios(
    base_core_weights: dict[str, float],
    window_returns: dict[str, list[float]],
    annual_cost: float = 0.0,
) -> list[dict[str, Any]]:
    """Evaluate 0%-5% MCD satellites using one explicitly supplied return window.

    MCD is funded solely from VT.  The cost is an annual portfolio overlay and
    is applied once through sleeve expected returns; covariance is unchanged.
    """

    sleeves, covariance, _ = estimate_statistics(window_returns, WITH_MCD)
    cost_adjusted_sleeves = apply_annual_cost(sleeves, annual_cost)
    scenarios = []
    for percentage in range(6):
        satellite_weight = percentage / 100
        vt_weight = base_core_weights["VT"] - satellite_weight
        if vt_weight < -1e-12:
            scenarios.append({"mcd_weight": satellite_weight, "financially_feasible": False, "reason": "MCD must be funded exclusively by reducing VT."})
            continue
        weights = {**base_core_weights, "VT": max(0.0, vt_weight), "MCD": satellite_weight}
        metrics = portfolio_metrics(weights, cost_adjusted_sleeves, covariance, WITH_MCD)
        scenarios.append({
            "mcd_weight": satellite_weight,
            "annual_cost": annual_cost,
            "financially_feasible": metrics["expected_return"] >= SIMPLIFIED_RETURN_TARGET and metrics["reserve_eligible_weight"] >= RESERVE_MINIMUM,
            "weights": weights,
            **metrics,
            "research_note": "Historical MCD adjusted returns/covariance only; DCF value is not converted to expected return.",
        })
    return scenarios


def _joint_satellite_rows(full_window: list[dict[str, Any]], trailing_window: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Pair the same candidate allocation across both estimation windows."""

    paired = []
    for full, trailing in zip(full_window, trailing_window):
        if full["mcd_weight"] != trailing["mcd_weight"]:
            raise ValueError("Satellite windows must contain the same MCD weight grid.")
        paired.append({
            "mcd_weight": full["mcd_weight"],
            "weights": full.get("weights", trailing.get("weights", {})),
            "full_60_month_return": full.get("expected_return"),
            "full_60_month_volatility": full.get("volatility"),
            "full_60_month_feasible": full.get("financially_feasible", False),
            "trailing_36_month_return": trailing.get("expected_return"),
            "trailing_36_month_volatility": trailing.get("volatility"),
            "trailing_36_month_feasible": trailing.get("financially_feasible", False),
            "financially_feasible": bool(full.get("financially_feasible")) and bool(trailing.get("financially_feasible")),
            "research_note": "Joint feasibility requires the same VT-funded MCD allocation to pass the simplified return and reserve rules in both the 60-month and trailing-36-month estimates.",
        })
    return paired


def satellite_feasibility_by_window(base: dict[str, Any], stress: dict[str, Any], returns: dict[str, list[float]]) -> dict[str, Any]:
    """Evaluate identical MCD candidates separately and jointly across windows.

    Two core-weight starting points are retained for research: the 60-month
    base allocation and trailing-36-month stress allocation.  Each candidate
    is measured with both MCD-inclusive statistics.  The returned joint result
    is the only satellite result that may be called jointly feasible.
    """

    full_returns = {name: values for name, values in returns.items()}
    trailing_returns = {name: values[-36:] for name, values in returns.items()}
    cases = {
        "base_core_weights": base["allocation"]["weights"],
        "stress_core_weights": stress["allocation"]["weights"],
    }
    result: dict[str, Any] = {
        "window_definitions": {
            "full_60_month": "All 60 completed monthly returns, 2021-10 through 2026-09.",
            "trailing_36_month": "Most recent 36 completed monthly returns, 2023-10 through 2026-09.",
        },
        "allocation_cases": {},
        "joint_research": [],
        "zero_weight_reconciliation": [],
    }
    core_by_case = {"base_core_weights": base, "stress_core_weights": stress}
    for case_name, weights in cases.items():
        full_rows = satellite_scenarios(weights, full_returns)
        trailing_rows = satellite_scenarios(weights, trailing_returns)
        joint_rows = _joint_satellite_rows(full_rows, trailing_rows)
        cost_overlays = {}
        for basis_points in (0, 10, 25, 50):
            annual_cost = basis_points / 10_000
            full_cost = satellite_scenarios(weights, full_returns, annual_cost)
            trailing_cost = satellite_scenarios(weights, trailing_returns, annual_cost)
            cost_overlays[str(basis_points)] = _joint_satellite_rows(full_cost, trailing_cost)
        result["allocation_cases"][case_name] = {
            "starting_core_weights": weights,
            "full_60_month": full_rows,
            "trailing_36_month": trailing_rows,
            "joint_0bp": joint_rows,
            "joint_cost_overlays": cost_overlays,
        }
        result["joint_research"].extend([{**row, "allocation_case": case_name} for row in joint_rows])
        core = core_by_case[case_name]
        matching_window = "full_60_month" if case_name == "base_core_weights" else "trailing_36_month"
        matching_row = full_rows[0] if matching_window == "full_60_month" else trailing_rows[0]
        reference = core["allocation"]
        result["zero_weight_reconciliation"].append({
            "allocation_case": case_name,
            "matching_window": matching_window,
            "core_expected_return": reference["expected_return"],
            "satellite_expected_return": matching_row["expected_return"],
            "core_volatility": reference["volatility"],
            "satellite_volatility": matching_row["volatility"],
            "return_difference": matching_row["expected_return"] - reference["expected_return"],
            "volatility_difference": matching_row["volatility"] - reference["volatility"],
            "reconciles": abs(matching_row["expected_return"] - reference["expected_return"]) < 1e-12 and abs(matching_row["volatility"] - reference["volatility"]) < 1e-12,
        })
    return result


def build_investment_results(price_path: str | Path) -> dict[str, Any]:
    """Compute the completed-month core analytics and conditional MCD satellite table."""

    months, prices = load_completed_month_prices(price_path)
    returns = monthly_returns(prices)
    base = _evaluate_core_window(returns, last_36=False)
    stress = _evaluate_core_window(returns, last_36=True)
    if base["allocation"] is None or stress["allocation"] is None:
        raise ValueError("Core allocation is infeasible under the simplified model constraints.")
    largest_change = max(abs(base["allocation"]["weights"][name] - stress["allocation"]["weights"][name]) for name in CORE)
    satellite_by_window = satellite_feasibility_by_window(base, stress, returns)
    return {
        "component": "investment_portfolio",
        "data_coverage": {"first_month": months[0], "last_month": months[-1], "price_observations": len(months), "return_observations": len(next(iter(returns.values()))), "adjustment_convention": "Yahoo adjusted close; provider adjustment method retained as a limitation."},
        "simplified_model_target": SIMPLIFIED_RETURN_TARGET,
        "original_mandate_objective": "CPI + 4% net of costs over rolling five-year periods; not tested by this historical arithmetic-return model.",
        "annualization": "Arithmetic mean monthly return × 12; sample monthly standard deviation × sqrt(12).",
        "transaction_cost_treatment": "0 bp base overlay. No cost is deducted because verified all-in fund/trading costs are unavailable and adjusted-price returns may already embed fund expenses. Cost sensitivity remains required before implementation.",
        "base": base,
        "stress": stress,
        "jointly_feasible_range": jointly_feasible_range(base, stress),
        "largest_base_stress_weight_change": largest_change,
        "allocation_instability_flag": allocation_instability_flag(largest_change),
        "transaction_cost_sensitivity": cost_sensitivity(base, stress),
        "satellite_research_by_window": satellite_by_window,
        "satellite_research": satellite_by_window["joint_research"],
        "mandate_evidence_blockers": ["look-through issuer exposure", "portfolio NAV", "current holdings", "liquidity/redemption terms", "turnover/trade data", "loss-provision definition", "verified transaction costs"],
    }
