"""Apply the 2026-12-03 market-research updates to the input ledger."""

from __future__ import annotations

import csv
from pathlib import Path


LEDGER = Path(__file__).with_name("input-ledger.csv")


def row(value: str, **changes: str) -> dict[str, str]:
    return {"Input ID": value, **changes}


def main() -> None:
    with LEDGER.open(newline="", encoding="utf-8-sig") as file:
        fields = csv.DictReader(file).fieldnames
        assert fields
        rows = list(csv.DictReader(LEDGER.open(newline="", encoding="utf-8-sig")))

    updates = {
        "MCD-SHARES": row("MCD-SHARES", **{
            "Input name": "Latest reported point-in-time shares proxy", "Existing value": "707.641531",
            "Unit": "million shares", "Financial definition": "Latest reported common shares outstanding used as a provisional market-capitalization base; not a fully diluted 2026-10-29 share count",
            "Observation period": "2026-06-30", "As-of date": "2026-08-07 filing",
            "Source or filing locator": "MCD Q2 2026 Form 10-Q cover page; https://www.sec.gov/Archives/edgar/data/63908/000006390826000073/mcd-20260630.htm",
            "Calculation or transformation": "Direct filing value. Do not add H1 weighted-average diluted shares; later dilution and repurchases are unresolved.",
            "Observed data or analyst assumption": "Observed historical fact used as a provisional proxy",
            "Verification status": "Verified filing fact; provisional/stale for cutoff and not a fully diluted count",
            "Decision impact": "Critical: WACC weights and value per share"}),
        "MCD-MKT-PRICE": row("MCD-MKT-PRICE", **{
            "Input name": "MCD unadjusted closing price", "Existing value": "257.38", "Unit": "USD per share",
            "Financial definition": "Unadjusted regular-session close used for valuation comparison and market capitalization, not dividend-adjusted close",
            "Observation period": "2026-10-29 trading date", "As-of date": "2026-10-29; retrieved 2026-12-03",
            "Source or filing locator": "Yahoo chart response retained at data/raw/yahoo-MCD-daily-2026-10-29.json; corroboration URLs: https://finance.yahoo.com/quote/MCD/history/?period1=1792972800&period2=1793836800 ; https://stockanalysis.com/stocks/mcd/history/ ; https://chartexchange.com/symbol/nyse-mcd/historical/",
            "Calculation or transformation": "Direct close field = 257.380004; rounded to $257.38. Adjusted close in same response is 255.595856 and is intentionally not used for valuation market cap.",
            "Observed data or analyst assumption": "Observed market fact",
            "Verification status": "Verified from retained Yahoo response; secondary-source corroboration noted; post-cutoff retrieval time remains a point-in-time archive limitation",
            "Decision impact": "Critical: market capitalization, MOS, eligibility"}),
        "MCD-WACC-BETA": row("MCD-WACC-BETA", **{
            "Input name": "MCD historical equity beta", "Existing value": "0.4373", "Unit": "dimensionless",
            "Financial definition": "Slope of monthly MCD adjusted total returns on monthly SPY adjusted total returns",
            "Observation period": "60 monthly returns, 2021-10 through 2026-09", "As-of date": "Retrieved 2026-12-03; observations end 2026-09",
            "Source or filing locator": "data/raw/yahoo-*-monthly-adjusted-2021-09_to_2026-09.json; calculation documented in research/beta-calculation.md",
            "Calculation or transformation": "Population covariance(MCD, SPY) / population variance(SPY); same beta results with sample denominators",
            "Observed data or analyst assumption": "Derived market input",
            "Verification status": "Verified calculation from retained cutoff-limited raw data; provider retrieval after cutoff is a reproducibility limitation",
            "Decision impact": "Critical: cost of equity and WACC"}),
        "MCD-WACC-ERP": row("MCD-WACC-ERP", **{
            "Input name": "U.S. implied equity risk premium", "Existing value": "3.70% base; 4.20% alternative sensitivity; 4.23% January historical", "Unit": "percent",
            "Financial definition": "Damodaran implied U.S. ERP, with October trailing-cash-yield base and sustainable-payout sensitivity",
            "Observation period": "Start of October 2026", "As-of date": "2026-10-08 article",
            "Source or filing locator": "Damodaran October 2026 post, retained as data/raw/damodaran-blog-october-2026.html; https://aswathdamodaran.blogspot.com/2026/10/",
            "Calculation or transformation": "Base CAPM uses 3.70%; preserve January 4.23% as historical evidence and test 4.20% only with supporting methodology evidence",
            "Observed data or analyst assumption": "Observed research-source input",
            "Verification status": "Verified 3.70% statement from retained article; 4.20% is an approved sensitivity proposal pending retained supporting evidence",
            "Decision impact": "Critical: cost of equity and WACC"}),
        "MCD-WACC-COE": row("MCD-WACC-COE", **{
            "Input name": "Provisional CAPM cost of equity", "Existing value": "6.6680%", "Unit": "percent",
            "Financial definition": "5.05% nominal USD risk-free proxy plus 0.4373 historical beta times 3.70% base ERP",
            "Observation period": "Cutoff methodology", "As-of date": "2026-10-29 cutoff",
            "Source or filing locator": "Capstone research/wacc-reconciliation.md; DGS10 ALFRED vintage; Damodaran October 2026 post; beta-calculation.md",
            "Calculation or transformation": "5.05% + (0.43729994 × 3.70%) = 6.6680%",
            "Observed data or analyst assumption": "Calculated from sourced inputs and proposed ERP convention",
            "Verification status": "Provisional: ERP selection and historical-beta method must remain visible sensitivities",
            "Decision impact": "Critical: WACC and DCF"}),
        "MCD-WACC": row("MCD-WACC", **{
            "Input name": "Provisional WACC", "Existing value": "6.0583%", "Unit": "percent",
            "Financial definition": "Market-value FCFF WACC using provisional share proxy, June debt fair value, accounting debt-cost proxy, and base ERP",
            "Observation period": "2026-10-29 valuation convention; debt/share observations earlier", "As-of date": "2026-10-29 cutoff",
            "Source or filing locator": "Capstone research/wacc-reconciliation.md",
            "Calculation or transformation": "82.6251% × 6.6680% + 17.3749% × 4.05% × (1 − 22.0%) = 6.0583%",
            "Observed data or analyst assumption": "Calculated from observed facts plus disclosed provisional conventions",
            "Verification status": "Provisional only: not a final valuation input until dilution/staleness and forward marginal debt cost are resolved",
            "Decision impact": "Critical: DCF, MOS, eligibility"}),
        "MCD-RETURNS": row("MCD-RETURNS", **{
            "Input name": "MCD return history and covariance", "Existing value": "61 prices / 60 monthly total returns, 2021-09 through 2026-09", "Unit": "monthly adjusted total-return series",
            "Financial definition": "Compatible completed-month MCD history aligned with BIL/IEF/LQD/VT; SPY separately supports beta",
            "Observation period": "2021-09 through 2026-09", "As-of date": "Retrieved 2026-12-03; observations end 2026-09",
            "Source or filing locator": "data/processed/monthly-adjusted-prices-2021-09_to_2026-09.csv and monthly-adjusted-returns-2021-10_to_2026-09.csv; raw Yahoo JSON retained",
            "Calculation or transformation": "Monthly simple return = current adjusted close / prior adjusted close − 1",
            "Observed data or analyst assumption": "Observed provider data transformed deterministically",
            "Verification status": "Verified coverage/alignment from retained raw data; retrieval after cutoff and vendor adjustment methodology are limitations",
            "Decision impact": "Critical: satellite feasibility"}),
        "CORE-PRICES": row("CORE-PRICES", **{
            "Input name": "Completed-month adjusted-close price history", "Existing value": "61 monthly prices / 60 returns, 2021-09 through 2026-09", "Unit": "USD per share adjusted close",
            "Financial definition": "Historical prices for BIL/IEF/LQD/VT, aligned with MCD; excludes October 2026",
            "Observation period": "2021-09 through 2026-09", "As-of date": "Retrieved 2026-12-03; observations end 2026-09",
            "Source or filing locator": "data/raw/yahoo-BIL|IEF|LQD|VT-monthly-adjusted-2021-09_to_2026-09.json; data/processed/meridian-aligned-monthly-adjusted-prices-2021-09_to_2026-09.csv",
            "Calculation or transformation": "Monthly observations labelled by Yahoo as first day of month; adjusted close used for total-return series",
            "Observed data or analyst assumption": "Observed provider data transformed deterministically",
            "Verification status": "Verified common date coverage; provider retrieval after cutoff and Yahoo adjustment method are limitations",
            "Decision impact": "Critical: core estimates and satellite comparability"}),
    }
    for existing in rows:
        if existing["Input ID"] in updates:
            existing.update(updates[existing["Input ID"]])
    additions = [
        row("MCD-WACC-DEBT-FV", **{"Financial component":"Corporate FCFF / WACC","Input name":"Debt fair-value proxy","Existing value":"38300","Unit":"USD millions","Financial definition":"Level 2 fair value of debt obligations used as provisional market value of debt","Observation period":"2026-06-30","As-of date":"2026-08-07 filing","Source or filing locator":"MCD Q2 2026 Form 10-Q, Fair Value Measurements; https://www.sec.gov/Archives/edgar/data/63908/000006390826000073/mcd-20260630.htm","Calculation or transformation":"Direct management disclosure; replaces book debt only for the WACC weight calculation","Observed data or analyst assumption":"Observed filing fact","Verification status":"Verified but stale by four months at cutoff; no later pre-cutoff fair-value disclosure retained","Decision impact":"Critical: capital-structure weights and WACC"}),
        row("MCD-WACC-EQUITY-MV", **{"Financial component":"Corporate FCFF / WACC","Input name":"Provisional market value of equity","Existing value":"182132.777","Unit":"USD millions","Financial definition":"Unadjusted close times latest reported point-in-time share proxy","Observation period":"Price 2026-10-29; shares 2026-06-30","As-of date":"2026-10-29 valuation convention","Source or filing locator":"MCD-MKT-PRICE and MCD-SHARES ledger entries","Calculation or transformation":"$257.38 × 707.641531M shares = $182,132.777M","Observed data or analyst assumption":"Calculated from observed price and provisional share proxy","Verification status":"Provisional; not a final fully diluted market capitalization","Decision impact":"Critical: market-value WACC weight"}),
        row("MCD-WACC-WEIGHT-E", **{"Financial component":"Corporate FCFF / WACC","Input name":"Market-value equity weight","Existing value":"82.6251%","Unit":"percent","Financial definition":"Equity market value divided by equity market value plus debt fair value","Observation period":"Mixed-date provisional inputs","As-of date":"2026-10-29 valuation convention","Source or filing locator":"MCD-WACC-EQUITY-MV and MCD-WACC-DEBT-FV ledger entries","Calculation or transformation":"182,132.777 ÷ (182,132.777 + 38,300) = 82.6251%","Observed data or analyst assumption":"Calculated","Verification status":"Provisional due to stale share/debt inputs","Decision impact":"Critical: WACC"}),
        row("MCD-WACC-WEIGHT-D", **{"Financial component":"Corporate FCFF / WACC","Input name":"Market-value debt weight","Existing value":"17.3749%","Unit":"percent","Financial definition":"Debt fair value divided by equity market value plus debt fair value","Observation period":"Mixed-date provisional inputs","As-of date":"2026-10-29 valuation convention","Source or filing locator":"MCD-WACC-EQUITY-MV and MCD-WACC-DEBT-FV ledger entries","Calculation or transformation":"38,300 ÷ (182,132.777 + 38,300) = 17.3749%","Observed data or analyst assumption":"Calculated","Verification status":"Provisional due to stale share/debt inputs","Decision impact":"Critical: WACC"}),
    ]
    existing_ids = {item["Input ID"] for item in rows}
    rows.extend(item for item in additions if item["Input ID"] not in existing_ids)
    with LEDGER.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields, quoting=csv.QUOTE_ALL)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
