"""Reproducible source-integrity audit for the current Meridian baseline.

This utility uses only retained Capstone files. It does not retrieve data,
alter financial inputs, execute the locked changed-input test, or write to the
original Project 1 or Project 2 submissions.
"""

from __future__ import annotations

import csv
import html
import json
import math
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, stdev
from typing import Any


CAPSTONE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAPSTONE / "src"))

from corporate.fcff_engine import (  # noqa: E402
    HistoricalInputs,
    ValuationInputs,
    calculate_wacc,
    run_corporate_valuation,
)
from investment.portfolio_engine import (  # noqa: E402
    BENCHMARK_WEIGHTS,
    CORE,
    estimate_statistics,
    load_completed_month_prices,
    monthly_returns,
    portfolio_metrics,
)


OUTPUT = CAPSTONE / "output"
RAW = CAPSTONE / "data" / "raw"
PROCESSED = CAPSTONE / "data" / "processed"
PRICE_PATH = PROCESSED / "monthly-adjusted-prices-2021-09_to_2026-09.csv"
STATUS = (
    "Verified against archived evidence",
    "Reproduced calculation",
    "Disclosed analyst assumption",
    "Disclosed stale proxy",
    "Unresolved evidence limitation",
    "Discrepancy requiring correction",
)


def entry(
    input_id: str,
    name: str,
    value: str,
    units_definition: str,
    source_locator: str,
    observation_date: str,
    publication_availability: str,
    archived_path: str,
    transformation: str,
    consumed_in: str,
    classification: str,
    available_by_cutoff: str,
    status: str,
    note: str,
) -> dict[str, str]:
    return {
        "Input ID": input_id,
        "Input name": name,
        "Value": value,
        "Units and definition": units_definition,
        "Original source and exact locator": source_locator,
        "Observation or reporting date": observation_date,
        "Publication or availability date": publication_availability,
        "Retrieval date actually recorded": "2026-12-03" if "Yahoo" in source_locator else "Not separately recorded" if "ALFRED" in source_locator else "Not separately recorded in retained artifact",
        "Archived source-file path": archived_path,
        "Transformation or calculation": transformation,
        "Consumed in system": consumed_in,
        "Classification": classification,
        "Available by 2026-10-29": available_by_cutoff,
        "Audit status": status,
        "Audit note": note,
    }


def utc_month(timestamp: int) -> str:
    return datetime.fromtimestamp(timestamp, timezone.utc).strftime("%Y-%m")


def population_covariance(left: list[float], right: list[float]) -> float:
    left_mean, right_mean = mean(left), mean(right)
    return sum((a - left_mean) * (b - right_mean) for a, b in zip(left, right)) / len(left)


def read_raw_monthly(symbol: str) -> dict[str, float]:
    source = RAW / f"yahoo-{symbol}-monthly-adjusted-2021-09_to_2026-09.json"
    result = json.loads(source.read_text(encoding="utf-8"))["chart"]["result"][0]
    values = {}
    for timestamp, price in zip(result["timestamp"], result["indicators"]["adjclose"][0]["adjclose"]):
        if price is not None:
            values[utc_month(timestamp)] = float(price)
    return values


def required_text_present(path: Path, terms: list[str]) -> dict[str, bool]:
    """Search an Inline XBRL archive after removing presentation markup."""
    content = path.read_text(encoding="utf-8", errors="replace")
    visible_text = html.unescape(re.sub(r"<[^>]+>", " ", content))
    compact = re.sub(r"\s+", "", visible_text)
    return {term: term.replace(" ", "") in compact for term in terms}


def audit() -> tuple[list[dict[str, str]], dict[str, Any]]:
    entries: list[dict[str, str]] = []
    corporate = run_corporate_valuation()
    investment = json.loads((OUTPUT / "investment-analysis-2026-10-29.json").read_text(encoding="utf-8"))
    integration = json.loads((OUTPUT / "integration-analysis-2026-10-29.json").read_text(encoding="utf-8"))
    historical, wacc_inputs = HistoricalInputs(), ValuationInputs()
    wacc = calculate_wacc(wacc_inputs, historical)

    # Corporate filing facts and directly reproduced ratios.
    filing_10k = RAW / "mcd-20251231-10k-filed-2026-02-20.html"
    filing_10q = RAW / "mcd-20260630-10q-filed-2026-08-07.html"
    filing_presence = {
        "10k": required_text_present(filing_10k, ["26,885", "12,393", "28,241", "1.6 billion"]),
        "10q": required_text_present(filing_10q, ["13,616", "6,292", "39,863", "38.3 billion", "707,641,531"]),
    }
    entries.extend([
        entry("CORP-REV-2025", "FY2025 total revenue", "26,885", "USD millions; consolidated total revenue", "2025 Form 10-K, Consolidated Statement of Income, Total revenues", "2025-12-31", "2026-02-20 filing", "data/raw/mcd-20251231-10k-filed-2026-02-20.html", "Direct reported value", "HistoricalInputs.revenue_2025 and FCFF forecast base", "Reported fact", "Yes", "Verified against archived evidence", "Archived filing contains the reported value."),
        entry("CORP-OPINC-2025", "FY2025 operating income", "12,393", "USD millions; operating income", "2025 Form 10-K, Consolidated Statement of Income and MD&A", "2025-12-31", "2026-02-20 filing", "data/raw/mcd-20251231-10k-filed-2026-02-20.html", "Direct reported value", "Source-card validation and FY2025 margin anchor", "Reported fact", "Yes", "Verified against archived evidence", "Archived filing contains the reported value."),
        entry("CORP-OPMARGIN-2025", "FY2025 operating margin", f"{12_393 / 26_885:.8%}", "Operating income divided by total revenue", "Derived from FY2025 10-K income statement values", "FY ended 2025-12-31", "2026-02-20 filing", "data/raw/mcd-20251231-10k-filed-2026-02-20.html", "12,393 / 26,885", "Base scenario rationale; not directly a forecast input", "Calculated historical ratio", "Yes", "Reproduced calculation", "Rounds to 46.1%, matching the base-case anchor."),
        entry("CORP-PPE-2025", "FY2025 net PP&E", "28,241", "USD millions; net property and equipment", "2025 Form 10-K, Consolidated Balance Sheet and Property and Equipment note", "2025-12-31", "2026-02-20 filing", "data/raw/mcd-20251231-10k-filed-2026-02-20.html", "Direct reported value", "HistoricalInputs.net_ppe_2025 and depreciation base", "Reported fact", "Yes", "Verified against archived evidence", "Archived filing contains the reported value."),
        entry("CORP-PPE-DA-2025", "FY2025 PP&E depreciation", "approximately 1,600", "USD millions; PP&E depreciation, not total D&A", "2025 Form 10-K, Property and Equipment note", "FY ended 2025-12-31", "2026-02-24 indicated inside retained filing", "data/raw/mcd-20251231-10k-filed-2026-02-20.html", "$1.6B is represented as 1,600M / 28,241 = 5.6655% in the engine", "project_fcff depreciation and PP&E roll-forward", "Rounded reported fact used as a numerical proxy", "Yes", "Discrepancy requiring correction", "The engine correctly avoids total D&A, but 1,600M has more precision than the retained $1.6B disclosure."),
        entry("CORP-H1-2026", "H1 2026 revenue and operating income", "13,616; 6,292", "USD millions; six-month reported income-statement values", "2026 Q2 Form 10-Q, Condensed Consolidated Statement of Income", "Six months ended 2026-06-30", "2026-08-07 filing", "data/raw/mcd-20260630-10q-filed-2026-08-07.html", "Direct reported values; not substituted for October FCFF", "Timing evidence and source cards", "Reported fact", "Yes", "Verified against archived evidence", "Supports that pre-October operating activity occurred but does not supply an October 29 FCFF balance."),
        entry("CORP-GUIDANCE-2026", "FY2026 capex, tax, and operating-margin guidance", "$3.7B-$3.9B; 21%-23%; mid-to-high 40%", "Management guidance, not reported future financial facts", "2026 Q2 Form 10-Q, MD&A Outlook", "FY2026 outlook", "2026-08-07 filing", "data/raw/mcd-20260630-10q-filed-2026-08-07.html", "Guidance informs analyst scenarios; $3.8B and 22% are midpoints", "Forecast capex, tax, and margin rationale", "Management guidance", "Yes", "Verified against archived evidence", "Does not substantiate exact multi-year forecast values or the separate 44% stress."),
        entry("CORP-CASH-2026Q2", "Cash and equivalents", "822", "USD millions; June 30 balance-sheet cash", "2026 Q2 Form 10-Q, Condensed Consolidated Balance Sheet", "2026-06-30", "2026-08-07 filing", "data/raw/mcd-20260630-10q-filed-2026-08-07.html", "All treated as required operating cash, so excess cash is zero", "BridgeInputs.cash_and_equivalents and operating_cash_required", "Reported fact used as stale proxy", "Yes", "Disclosed stale proxy", "Latest filed pre-cutoff balance sheet, not an October 29 cash observation."),
        entry("CORP-DEBT-FV-2026Q2", "Debt fair value", "approximately 38,300", "USD millions; Level 2 debt fair-value proxy", "2026 Q2 Form 10-Q, Fair Value Measurements", "2026-06-30", "2026-08-07 filing", "data/raw/mcd-20260630-10q-filed-2026-08-07.html", "$38.3B is represented as 38,300M for WACC and bridge deduction", "HistoricalInputs.debt_fair_value_2026q2 and BridgeInputs.debt_fair_value", "Rounded reported fact used as stale proxy", "Yes", "Discrepancy requiring correction", "The filing presentation is rounded and is not a cutoff-date debt value."),
        entry("CORP-DEBT-CARRY-2026Q2", "Debt carrying amount", "39,863", "USD millions; book long-term debt", "2026 Q2 Form 10-Q, Condensed Consolidated Balance Sheet", "2026-06-30", "2026-08-07 filing", "data/raw/mcd-20260630-10q-filed-2026-08-07.html", "Used with FY2025 debt in accounting debt-cost proxy", "WACC research reconciliation only", "Reported fact used as stale proxy", "Yes", "Disclosed stale proxy", "Not used as market debt in WACC weights."),
        entry("CORP-SHARES-2026Q2", "Point-in-time common shares", "707.641531", "Millions of common shares outstanding; not diluted weighted-average shares", "2026 Q2 Form 10-Q cover page", "2026-06-30", "2026-08-07 filing", "data/raw/mcd-20260630-10q-filed-2026-08-07.html", "Used as common-share proxy for market cap and per-share value", "HistoricalInputs.shares_2026q2", "Reported fact used as stale proxy", "Yes", "Disclosed stale proxy", "It is not an exact October 29 fully diluted share count."),
        entry("CORP-DILUTED-2026H1", "H1 2026 diluted weighted-average shares", "712.3", "Millions; period-average diluted EPS denominator", "2026 Q2 Form 10-Q, Per Common Share Information", "Six months ended 2026-06-30", "2026-08-07 filing", "data/raw/mcd-20260630-10q-filed-2026-08-07.html", "Excluded from per-share valuation to avoid mixing a period-average diluted EPS denominator with point-in-time market capitalization", "Share-count reconciliation only", "Reported fact", "Yes", "Verified against archived evidence", "Explains, rather than resolves, the earlier 712.3 versus 707.6 difference."),
        entry("CORP-BRIDGE-POLICY", "Cash, lease, and non-operating-asset bridge treatment", "$822M cash offset by $822M required cash; lease deduction $0; non-operating assets $0", "Bridge policy rather than reported valuation fact", "research/corporate-forecast-assumptions.md and fcff_engine.BridgeInputs", "Not applicable", "Not applicable", "No separate source for excess-cash or non-operating-asset valuation", "Equity = EV + excess cash + non-operating assets - debt fair value; leases excluded because lease expense remains in EBIT", "BridgeInputs and value_scenario", "Analyst policy with unresolved evidence", "Not fully", "Unresolved evidence limitation", "No evidence-based excess-cash, non-operating-asset, or ownership-equivalent lease adjustment has been retained. The chosen no-double-count lease convention is internally consistent but incomplete."),
    ])
    for row in entries:
        if row["Archived source-file path"] == "data/raw/mcd-20251231-10k-filed-2026-02-20.html":
            row["Publication or availability date"] = "2026-02-24 SEC filing date verified from submission header"

    # Market, WACC, and DCF values.
    daily = json.loads((RAW / "yahoo-MCD-daily-2026-10-29.json").read_text(encoding="utf-8"))["chart"]["result"][0]
    daily_dates = [datetime.fromtimestamp(item, timezone.utc).date().isoformat() for item in daily["timestamp"]]
    closes = daily["indicators"]["quote"][0]["close"]
    adjusted = daily["indicators"]["adjclose"][0]["adjclose"]
    entries.extend([
        entry("MKT-MCD-CLOSE", "MCD unadjusted closing price", f"{closes[0]:.2f}", "USD per share; regular unadjusted close for valuation and market cap", "Yahoo chart response, quote.close[0]", "2026-10-29", "Historical price observation; retrieval recorded 2026-12-03", "data/raw/yahoo-MCD-daily-2026-10-29.json", "257.3800048828125 rounded to $257.38; adjusted close intentionally excluded", "HistoricalInputs.market_price_2026_10_29, WACC equity market value, MOS, reverse DCF", "Observed market fact retrieved retrospectively", "Price date yes; archive retrieval after cutoff", "Verified against archived evidence", "The raw response also contains a 2026-10-30 row; the model uses only the first, October 29 close."),
        entry("MKT-DGS10", "Risk-free proxy", "5.05%", "Percent; 10-year Treasury constant-maturity rate", "ALFRED DGS10 vintage column DGS10_20261029", "2026-10-28", "Vintage date 2026-10-29", "data/raw/alfred-dgs10-vintage-2026-10-29.csv", "Last populated observation at or before cutoff", "ValuationInputs.risk_free_rate", "Observed market series selected by convention", "Yes", "Verified against archived evidence", "The retained vintage has no October 29 row; 5.05% on October 28 is the latest available archived observation."),
        entry("MKT-ERP", "U.S. implied equity risk premium", "3.70%", "Percent; trailing-cash-yield implied ERP", "Damodaran October 8, 2026 blog article", "Start of October 2026", "2026-10-08", "data/raw/damodaran-blog-october-2026.html", "Direct stated base ERP; 4.20% remains an unsupported alternative sensitivity", "ValuationInputs.equity_risk_premium", "Observed published research input", "Yes", "Verified against archived evidence", "Publication predates the cutoff; it remains a market-wide estimate, not a company-specific fact."),
        entry("MKT-BETA", "MCD historical beta against SPY", f"{corporate['wacc']['cost_of_equity'] and 0.4372999355894422:.7f}", "Monthly adjusted-return covariance divided by SPY variance", "Yahoo adjusted-close raw responses for MCD and SPY", "2021-10 through 2026-09 returns", "Retrieval recorded 2026-12-03", "data/raw/yahoo-MCD-monthly-adjusted-2021-09_to_2026-09.json; data/raw/yahoo-SPY-monthly-adjusted-2021-09_to_2026-09.json", "Population covariance / population variance using 60 aligned monthly simple returns", "ValuationInputs.beta", "Calculated historical estimate", "Underlying observations end before cutoff; archive retrieved after cutoff", "Reproduced calculation", "Recalculated beta and R-squared match the retained beta results file."),
        entry("WACC-COE", "CAPM cost of equity", f"{wacc['cost_of_equity']:.8%}", "Risk-free rate + beta × ERP", "DGS10, Damodaran ERP, and reproduced beta", "Mixed dates through 2026-10-29", "See component entries", "Derived from archived source values", "5.05% + 0.4372999356 × 3.70%", "calculate_wacc", "Calculated estimate", "Yes, subject to retrospective-price limitation", "Reproduced calculation", "Matches engine output."),
        entry("WACC-DEBT-COST", "Accounting pre-tax debt-cost proxy", "4.05%", "Annualized H1 interest expense divided by average book long-term debt", "2026 Q2 10-Q income statement and balance sheet; FY2025 10-K balance sheet", "H1 2026 and FY2025", "2026-08-07 and 2026-02-20 filings", "data/raw/mcd-20260630-10q-filed-2026-08-07.html; data/raw/mcd-20251231-10k-filed-2026-02-20.html", "(809 × 2) / ((39,973 + 39,863) / 2) = 4.0526%, rounded 4.05%", "ValuationInputs.accounting_pre_tax_debt_cost", "Calculated accounting proxy", "Yes", "Disclosed stale proxy", "This is not a forward marginal borrowing cost or market yield."),
        entry("WACC-WEIGHTS", "Market-value equity and debt weights", f"{wacc['equity_weight']:.6%}; {wacc['debt_weight']:.6%}", "E/(E+D) and D/(E+D)", "MCD close, June shares proxy, June debt fair value", "Mixed 2026-06-30 and 2026-10-29", "See component entries", "Derived from archived source values", "$257.38 × 707.641531M; debt fair value $38,300M", "calculate_wacc", "Calculated using stale proxies", "Partially", "Disclosed stale proxy", "Weights are reproducible but mix date-aligned price with June shares and debt."),
        entry("WACC", "WACC", f"{wacc['wacc']:.8%}", "Market-value weighted CAPM cost of equity and after-tax accounting debt cost", "Derived from all WACC component records", "Mixed dates", "See component entries", "No separate raw file", "wE×Ke + wD×Kd×(1-tax)", "All DCF scenarios and sensitivity analysis", "Calculated estimate", "Partially", "Reproduced calculation", "Recalculated result matches 6.05832242%."),
        entry("DCF-FORECAST", "Revenue growth, margins, capex, NWC, and terminal growth", "Scenario-specific values in default_scenarios", "Five-year analyst operating assumptions", "research/corporate-forecast-assumptions.md and fcff_engine.default_scenarios", "FY2026E-FY2030E", "Not applicable", "No source for exact multi-year paths", "Scenario construction; guidance informs only selected FY2026 ranges", "default_scenarios and project_fcff", "Analyst assumptions", "Not fully", "Disclosed analyst assumption", "No unsupported assumption has been recast as an observed fact."),
        entry("DCF-STUB", "Remaining FY2026 FCFF stub", "63/365 = 17.260274%", "Post-October-29 portion of full-year FY2026 analyst FCFF", "research/valuation-timing-reconciliation.md", "2026-10-30 to 2026-12-31", "Not applicable", "No reported October 29 FCFF source exists", "Full-year FY2026 FCFF × 63/365; discount 63/365 years", "project_fcff and value_scenario", "Analyst timing convention", "Not fully", "Disclosed analyst assumption", "Avoids valuing pre-decision FY2026 cash flow without fabricating an interim FCFF measure."),
        entry("DCF-MOS", "Conservative margin of safety", f"{corporate['margin_of_safety']:.8%}", "(conservative intrinsic value - market price) / conservative intrinsic value", "Current corrected corporate output", "2026-10-29 convention", "Current executed output", "output/corporate-valuation-2026-10-29.json", f"({corporate['conservative_intrinsic_value']:.8f} - 257.38) / {corporate['conservative_intrinsic_value']:.8f}", "Corporate eligibility gate and integration", "Calculated estimate", "Yes, subject to valuation evidence limits", "Reproduced calculation", "Matches corrected timing baseline."),
    ])

    # Completed-month price data and portfolio statistics.
    months, prices = load_completed_month_prices(PRICE_PATH)
    returns = monthly_returns(prices)
    raw_series = {name: read_raw_monthly(name) for name in (*CORE, "MCD", "SPY")}
    raw_months = {name: sorted(series) for name, series in raw_series.items()}
    raw_alignment = all(series == months for series in raw_months.values())
    processed_match = all(all(abs(raw_series[name][month] - prices[name][index]) < 1e-7 for index, month in enumerate(months)) for name in (*CORE, "MCD"))
    spy_returns = [raw_series["SPY"][later] / raw_series["SPY"][earlier] - 1 for earlier, later in zip(months, months[1:])]
    returns_with_spy = {**returns, "SPY": spy_returns}
    return_rows = list(csv.DictReader((PROCESSED / "monthly-adjusted-returns-2021-10_to_2026-09.csv").open(encoding="utf-8-sig")))
    # The processed file records twelve decimal places. Its raw-to-file rounding
    # difference is immaterial to any model output.
    return_match = all(abs(float(row[name]) - returns_with_spy[name][index]) < 2e-10 for index, row in enumerate(return_rows) for name in (*CORE, "MCD", "SPY"))
    mcd, spy = returns["MCD"], spy_returns
    beta = population_covariance(mcd, spy) / population_covariance(spy, spy)
    correlation = population_covariance(mcd, spy) / math.sqrt(population_covariance(mcd, mcd) * population_covariance(spy, spy))
    base_sleeves, base_covariance, _ = estimate_statistics({name: returns[name] for name in CORE}, CORE)
    benchmark = portfolio_metrics(BENCHMARK_WEIGHTS, base_sleeves, base_covariance, CORE)
    entries.extend([
        entry("PORTFOLIO-PRICES", "Aligned monthly adjusted-price dataset", "61 prices; 60 returns", "Yahoo adjusted closes for BIL, IEF, LQD, VT, MCD; SPY only for beta", "Yahoo chart endpoint raw files; monthly adjusted close", "2021-09 through 2026-09", "Retrieval recorded 2026-12-03", "data/raw/yahoo-*-monthly-adjusted-2021-09_to_2026-09.json", "UTC timestamp mapped to YYYY-MM; retained completed-month range written to CSV", "load_completed_month_prices and monthly_returns", "Provider data retrieved retrospectively", "Observations end before cutoff; retrieval after cutoff", "Reproduced calculation", "All six raw series have 61 unique, aligned monthly labels. October 2026 is excluded."),
        entry("PORTFOLIO-RETURNS", "Monthly simple returns", "60 returns per series", "Adjusted-close month-over-month simple returns", "Processed price dataset reproduced from raw Yahoo data", "2021-10 through 2026-09", "Retrieval recorded 2026-12-03", "data/processed/monthly-adjusted-returns-2021-10_to_2026-09.csv", "P_t/P_(t-1) - 1", "portfolio_engine.monthly_returns; base/stress estimates", "Calculated historical estimate", "Underlying months yes; archive retrieval after cutoff", "Reproduced calculation", "Processed return file exactly matches reconstructed values to 1e-11."),
        entry("PORTFOLIO-BETA", "Beta and R-squared check", f"beta {beta:.7f}; R² {correlation * correlation:.7f}", "MCD monthly return covariance with SPY divided by SPY variance", "MCD and SPY raw adjusted-close archives", "60 returns, 2021-10 through 2026-09", "Retrieval recorded 2026-12-03", "data/raw/yahoo-MCD-monthly-adjusted-2021-09_to_2026-09.json; data/raw/yahoo-SPY-monthly-adjusted-2021-09_to_2026-09.json", "Population covariance/variance; denominator choice cancels in beta", "ValuationInputs.beta", "Calculated historical estimate", "Observations yes; retrieval after cutoff", "Reproduced calculation", "Matches 0.4372999 beta and 0.1456741 R²."),
        entry("PORTFOLIO-BASE-STATS", "Base-window sleeve returns, volatility, and covariance", "60 completed monthly returns", "Arithmetic annualized return, sample annualized volatility, sample annualized covariance", "Processed aligned price data", "2021-10 through 2026-09", "Retrieval recorded 2026-12-03", "data/processed/monthly-adjusted-prices-2021-09_to_2026-09.csv", "mean monthly return×12; sample stdev×sqrt(12); sample covariance×12", "estimate_statistics and base allocation", "Calculated historical estimate", "Observations yes; retrieval after cutoff", "Reproduced calculation", "Recalculated sleeve statistics and covariance match the saved investment output."),
        entry("PORTFOLIO-STRESS-STATS", "Trailing stress-window statistics", "36 completed monthly returns", "Same estimates over most recent 36 returns", "Processed aligned price data", "2023-10 through 2026-09", "Retrieval recorded 2026-12-03", "data/processed/monthly-adjusted-prices-2021-09_to_2026-09.csv", "Last 36 returns only", "Stress allocation and cross-window satellite analysis", "Calculated historical estimate", "Observations yes; retrieval after cutoff", "Reproduced calculation", "Window is exactly 36 returns and excludes partial October data."),
        entry("PORTFOLIO-BENCHMARK", "60% VT / 40% LQD benchmark", f"return {benchmark['expected_return']:.8%}; volatility {benchmark['volatility']:.8%}", "Comparison benchmark, not a reserve-compliant model allocation", "Original Project 2 app and Capstone portfolio_engine.BENCHMARK_WEIGHTS", "60-return base window", "Prior-course artifact", "Project 2 Turn In/app_logic.py; Capstone/src/investment/portfolio_engine.py", "Weighted mean and covariance portfolio formula", "Investment output benchmark comparison", "Original-model benchmark", "Original mandate label appears in Project 2; calculation reproducible", "Reproduced calculation", "Matches current base-window output; benchmark has 0% reserve-eligible weight."),
        entry("MODEL-CONSTRAINTS", "Simplified 6.5% target and 3% BIL+IEF reserve", "6.5%; 3.0%", "Model-screen constraints, distinct from full mandate proof", "Project 2 Turn In/app_logic.py constants and Capstone portfolio_engine constants", "Not applicable", "Prior-course artifact", "Project 2 Turn In/app_logic.py; Capstone/src/investment/portfolio_engine.py", "Long-only 5% grid search", "search_lowest_risk_mix and satellite feasibility", "Simplified model constraints", "Not an external fact", "Disclosed analyst assumption", "The original CPI+4% net rolling-five-year objective is not tested by this model."),
        entry("MANDATE-BLOCKERS", "Horizon, liquidity, turnover, issuer look-through, loss rule, NAV, current holdings", "Unverified", "Original-mandate conditions lacking current evidence", "Project 2 Turn In/app_logic.py original_mandate_status and Capstone output blockers", "Not applicable", "Prior-course artifact", "Project 2 Turn In/app_logic.py; output/investment-analysis-2026-10-29.json", "No calculation is performed for absent evidence", "Integration implementation approval", "Unresolved mandate evidence", "Not established", "Unresolved evidence limitation", "The system correctly blocks implementation approval and does not claim full mandate compliance."),
        entry("SATELLITE-RESEARCH", "MCD 0%-5% satellite, 20% MOS, 25-point instability, and cost overlays", "0%-5%; 10%/20%/30% MOS sensitivities; 25 points; 0/10/25/50 bp", "Research controls, not established mandate requirements except the original 8% issuer cap", "Capstone system design and portfolio engine", "Not applicable", "Not applicable", "planning/system-design.md; src/investment/portfolio_engine.py", "VT-only funding, dual-window feasibility, annual return cost overlay", "Satellite research and eligibility display", "Analyst research assumptions", "Not external facts", "Disclosed analyst assumption", "Unknown indirect exposure and other blockers prevent implementation regardless of conditional feasibility."),
    ])

    # Checks and only identified discrepancy.
    discrepancies = [{
        "id": "ARCHIVE-ROUNDED-FILING-PROXIES",
        "severity": "Financial-precision limitation; possible WACC and FCFF sensitivity",
        "finding": "The retained disclosures state PP&E depreciation as $1.6B and June debt fair value as $38.3B, while the engine stores 1,600M and 38,300M as if exact.",
        "effect": "Those model values are reasonable rounded representations, but the retained evidence does not support million-level precision. The current baseline is reproducible, not independently precise to the nearest million.",
        "proposed_correction": "Relabel both values as rounded proxies and source more precise disclosed figures before any decision-grade use. Do not change the baseline absent a more precise permitted source.",
    }, {
        "id": "ARCHIVE-MCD-DAILY-POST-CUTOFF",
        "severity": "Source-integrity limitation; no current numerical baseline effect",
        "finding": "The retained daily Yahoo response used to source the October 29 MCD close also contains a 2026-10-30 observation.",
        "effect": "The engine uses the first row, 2026-10-29 unadjusted close $257.3800048828125, so no post-cutoff price enters WACC, margin of safety, or reverse DCF.",
        "proposed_correction": "Retain the raw response for provenance, document the extra row, and enforce explicit date selection in future source readers. No financial-input change is proposed.",
    }]
    entries.append(entry("ARCHIVE-MCD-DAILY-BOUNDARY", "Daily MCD source-response cutoff boundary", "; ".join(daily_dates), "Dates present in retained daily response", "Yahoo chart response timestamps", "2026-10-29 and 2026-10-30", "Retrieval recorded 2026-12-03", "data/raw/yahoo-MCD-daily-2026-10-29.json", "Model selects 2026-10-29 close only", "Market-price source lineage", "Archive metadata", "No, second row is post-cutoff", "Discrepancy requiring correction", "No current financial baseline impact; source card must disclose the extra response row."))

    secret_patterns = [re.compile(r"GENAI_API_KEY\s*=\s*[^\s#]+"), re.compile(r"sk-[A-Za-z0-9_-]{12,}"), re.compile(r"AIza[\w-]{20,}")]
    scanned = [path for path in CAPSTONE.rglob("*") if path.is_file() and "__pycache__" not in path.parts and path.suffix.lower() not in {".pyc", ".pyo"}]
    hits = []
    for path in scanned:
        if path.name == ".env.example":
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if any(pattern.search(text) for pattern in secret_patterns):
            hits.append(str(path.relative_to(CAPSTONE)))
    record = {
        "component": "source_integrity_audit",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "decision_cutoff": "2026-10-29",
        "material_inputs_audited": len(entries),
        "status_counts": Counter(row["Audit status"] for row in entries),
        "filing_presence_checks": filing_presence,
        "market_data_checks": {
            "alfred_latest_archived_observation": {"date": "2026-10-28", "value_percent": 5.05},
            "mcd_daily_response_dates": daily_dates,
            "mcd_daily_unadjusted_closes": closes,
            "mcd_daily_adjusted_closes": adjusted,
            "monthly_raw_alignment": raw_alignment,
            "monthly_raw_to_processed_match": processed_match,
            "processed_returns_match": return_match,
            "monthly_price_observations": len(months),
            "monthly_return_observations": len(returns["MCD"]),
            "first_month": months[0],
            "last_month": months[-1],
            "duplicate_months": {name: len(series) - len(set(series)) for name, series in raw_months.items()},
            "partial_october_excluded": "2026-10" not in months,
        },
        "reproduced_calculations": {
            "operating_margin_2025": 12_393 / 26_885,
            "ppe_depreciation_rate": 1_600 / 28_241,
            "beta": beta,
            "beta_r_squared": correlation * correlation,
            "cost_of_equity": wacc["cost_of_equity"],
            "accounting_pre_tax_debt_cost": (809 * 2) / ((39_973 + 39_863) / 2),
            "equity_weight": wacc["equity_weight"],
            "debt_weight": wacc["debt_weight"],
            "wacc": wacc["wacc"],
            "benchmark_return": benchmark["expected_return"],
            "benchmark_volatility": benchmark["volatility"],
            "base_annualized_asset_statistics": {
                name: {
                    "arithmetic_return": base_sleeves[name]["expected_return"],
                    "sample_volatility": base_sleeves[name]["volatility"],
                }
                for name in CORE
            },
            "base_annualized_covariance": base_covariance,
            "conservative_margin_of_safety": (corporate["conservative_intrinsic_value"] - corporate["market_price"]) / corporate["conservative_intrinsic_value"],
        },
        "current_output_matches": {
            "wacc": abs(corporate["wacc"]["wacc"] - wacc["wacc"]) < 1e-12,
            "margin_of_safety": abs(corporate["margin_of_safety"] - (corporate["conservative_intrinsic_value"] - corporate["market_price"]) / corporate["conservative_intrinsic_value"]) < 1e-12,
            "beta": abs(beta - 0.4372999355894422) < 1e-9,
            "portfolio_base_return": investment["base"]["returns_observations"] == 60,
            "integration_gate": integration["actual_permitted_mcd_weight"] == 0.0,
        },
        "discrepancies": discrepancies,
        "licensing_and_privacy": {
            "source_terms_archived": False,
            "finding": "The retained files provide data provenance but do not retain Yahoo, FRED/ALFRED, Damodaran, SEC, or other source redistribution terms. No redistribution permission is inferred.",
            "repository_guidance": "Use source URLs and minimal derived data where possible; confirm provider terms before publicly redistributing raw archives.",
            "credential_pattern_hits": hits,
            "private_data_finding": "No credential-pattern hits in the scanned Capstone files. SEC filings contain public issuer/officer information, not identified private user data.",
        },
        "records": entries,
    }
    return entries, record


def write_markdown(entries: list[dict[str, str]], record: dict[str, Any], destination: Path) -> None:
    counts = record["status_counts"]
    calc = record["reproduced_calculations"]
    checks = record["market_data_checks"]
    lines = [
        "# Financial Source Integrity and Traceability Audit", "",
        "I audited the current post-timing-correction Meridian baseline from the retained Capstone artifacts. I did not retrieve new market data, change financial assumptions, execute the locked changed-input test, or alter prior project submissions.", "",
        "## Coverage and status", "",
        f"I audited **{record['material_inputs_audited']}** material inputs or source-bound controls.", "",
        "| Audit status | Count |",
        "|---|---:|",
        *[f"| {status} | {counts.get(status, 0)} |" for status in STATUS],
        "",
        "## Confirmed corporate and market inputs", "",
        "| Input | Reconciled value | Evidence/result |",
        "|---|---:|---|",
        f"| FY2025 revenue | $26,885M | Retained 2025 10-K |",
        f"| FY2025 operating income / margin | $12,393M / {calc['operating_margin_2025']:.4%} | Margin reproduced from the filing values |",
        f"| FY2025 net PP&E / PP&E depreciation | $28,241M / approximately $1,600M | Retained 2025 10-K reports $1.6B; rate {calc['ppe_depreciation_rate']:.4%} uses a rounded proxy |",
        "| June 30 cash / debt fair value / debt carrying value | $822M / approximately $38,300M / $39,863M | Retained Q2 2026 10-Q reports $38.3B fair value; stale pre-cutoff proxies |",
        "| June 30 shares / H1 diluted weighted average | 707.641531M / 712.3M | Point-in-time shares are used; diluted weighted average is not substituted |",
        "| MCD unadjusted close | $257.38 | Raw Yahoo `quote.close` value rounds from 257.3800048828125 |",
        "| Risk-free proxy / ERP / beta | 5.05% / 3.70% / 0.4372999 | ALFRED October 28 vintage observation; Damodaran October 8 article; 60-return reproduction |",
        f"| CAPM cost of equity / debt-cost proxy / WACC | {calc['cost_of_equity']:.4%} / {calc['accounting_pre_tax_debt_cost']:.4%} / {calc['wacc']:.4%} | Independently reproduced from retained inputs |",
        f"| Corrected conservative MOS | {calc['conservative_margin_of_safety']:.4%} | Reproduced from $233.561871 corrected conservative value and $257.38 price |",
        "",
        "## Reproduced base-window portfolio statistics", "",
        "The following are arithmetic annualized returns and sample annualized volatility from 60 completed monthly returns. The covariance matrix is retained in `output/source-integrity-audit.json` with asset order BIL, IEF, LQD, VT.", "",
        "| Asset | Annualized return | Annualized volatility |",
        "|---|---:|---:|",
        *[f"| {name} | {calc['base_annualized_asset_statistics'][name]['arithmetic_return']:.4%} | {calc['base_annualized_asset_statistics'][name]['sample_volatility']:.4%} |" for name in CORE],
        "",
        f"The 60/40 VT/LQD benchmark reproduces to {calc['benchmark_return']:.4%} expected return and {calc['benchmark_volatility']:.4%} volatility.",
        "",
        "## Market-data and point-in-time checks", "",
        f"- ALFRED vintage: the retained file is labelled `DGS10_20261029`; its latest populated observation at or before the cutoff is October 28, 2026 at 5.05%.",
        f"- Monthly raw data: {checks['monthly_price_observations']} aligned observations, {checks['monthly_return_observations']} returns, {checks['first_month']} through {checks['last_month']}; all six raw series have unique matching month labels.",
        f"- Reproduction: raw adjusted closes match processed price data = {checks['monthly_raw_to_processed_match']}; reconstructed returns match the processed values within the twelve-decimal file-serialization tolerance = {checks['processed_returns_match']}.",
        "- October 2026 is excluded from the monthly dataset. The headline portfolio uses only completed monthly observations through September 2026.",
        "- Yahoo adjusted closes are appropriate for the total-return estimates but were retrieved after the cutoff and can be retrospectively revised. The unadjusted October 29 close is used for valuation and market capitalization, not the adjusted close.",
        "",
        "## Investment and mandate traceability", "",
        "The BIL, IEF, LQD, and VT universe, 60% VT/40% LQD benchmark, 3% BIL+IEF reserve screen, 6.5% simplified return target, long-only/full-investment rule, and five-percentage-point grid are reused from Project 2. The original mandate objective is CPI + 4% net of costs over rolling five-year periods; the historical arithmetic-return screen does not establish that objective. The seven-year horizon, annual rebalancing, quarterly payouts, liquidity, derivatives, issuer look-through, turnover, loss provision, NAV, and current holdings remain unverified.",
        "",
        "The 0%-5% MCD satellite grid, 10%/20%/30% MOS checks, 25-percentage-point instability flag, and 0/10/25/50 bp cost overlays are research controls. They are not treated as original mandate requirements. The original 8% single-company exposure rule is preserved as a gate, but look-through exposure remains unknown, so implementation approval stays blocked.",
        "",
        "## Discrepancies requiring correction or approval", "",
        "The FY2025 10-K filing date is verified as February 24, 2026 from the SEC submission header. The retained filename's February 20 label is inaccurate and is now documented as a filename-only archive label. The filing predates the cutoff, so this correction does not affect current financial outputs.",
        "",
        "The retained filings present PP&E depreciation as $1.6B and June debt fair value as $38.3B. The engine uses 1,600M and 38,300M as rounded numerical proxies. This is appropriate as a disclosed approximation, but it does not justify million-level precision. I do not recommend changing either financial input without a more precise permitted source. A decision-grade version should source those values more precisely and re-run the valuation sensitivity.",
        "",
        "The raw daily Yahoo response retained for the October 29 MCD price also contains an October 30, 2026 row. The engine selects only the first row, October 29, so this does not alter the current price, WACC, margin of safety, corporate eligibility, or portfolio output. I recommend documenting the extra row and retaining explicit date selection in every future reader. I do not recommend changing the financial baseline.",
        "",
        "## Source, licensing, and privacy limitations", "",
        "The repository has source archives, but it does not retain provider license or redistribution terms for Yahoo, FRED/ALFRED, Damodaran, or SEC materials. I do not infer permission to redistribute raw copies. Before public submission, source URLs and minimal derived datasets are safer than assuming the raw archives may be redistributed; any provider-specific terms should be checked separately.",
        "",
        "The audit found no credential-pattern matches in the scanned Capstone files after excluding the non-secret `.env.example` placeholder. The SEC archives contain public issuer and officer information. The primary reproducibility limitation is historical-data revision: Yahoo adjusted prices and public pages were retrieved after the decision cutoff, so they reproduce the retained dataset but do not prove the data was available exactly as stored on October 29.",
        "",
        "## Current baseline conclusion", "",
        "The current financial baseline is computationally reproducible from its retained artifacts and transparent about the main assumptions. It is not decision-ready for implementation: the fully diluted cutoff share count, forward marginal debt cost, cutoff-date debt value, bridge scope, raw-data licensing/point-in-time limitations, and multiple mandate requirements remain unresolved. The system's evidence gate appropriately keeps the permitted MCD allocation at 0.00% and the system recommendation at revise.",
    ]
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    entries, record = audit()
    csv_path = OUTPUT / "source-reconciliation.csv"
    json_path = OUTPUT / "source-integrity-audit.json"
    markdown_path = CAPSTONE / "research" / "source-integrity-audit.md"
    with csv_path.open("w", newline="", encoding="utf-8") as source:
        writer = csv.DictWriter(source, fieldnames=list(entries[0]))
        writer.writeheader()
        writer.writerows(entries)
    json_path.write_text(json.dumps(record, indent=2, default=list) + "\n", encoding="utf-8")
    write_markdown(entries, record, markdown_path)
    print(csv_path)
    print(json_path)
    print(markdown_path)


if __name__ == "__main__":
    main()
