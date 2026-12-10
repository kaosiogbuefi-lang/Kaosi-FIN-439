"""Record completed corporate-engine conventions in the Capstone input ledger."""

from __future__ import annotations

import csv
from pathlib import Path


LEDGER = Path(__file__).with_name("input-ledger.csv")


def main() -> None:
    with LEDGER.open(newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)
        fields = reader.fieldnames
        assert fields
        rows = list(reader)
    updates = {
        "MCD-FCST-GROWTH": {
            "Existing value": "Base: 4.0%; 4.0%; 3.5%; 3.0%; 2.5%; conservative and optimistic paths documented",
            "Source or filing locator": "Capstone/research/corporate-forecast-assumptions.md; Capstone/src/corporate/fcff_engine.py default_scenarios",
            "Calculation or transformation": "Applied sequentially to FY2025 revenue in five-year FCFF scenarios",
            "Observed data or analyst assumption": "Analyst scenario assumption; FY2026 outlook informs reasonableness but does not verify forecast growth",
            "Verification status": "Implemented and labelled as analyst scenarios; requires future scenario review",
        },
        "MCD-FCST-GM": {
            "Existing value": "RETIRED FROM CAPSTONE ENGINE",
            "Financial definition": "Legacy analytical gross-profit ratio; not used in repaired FCFF engine",
            "Source or filing locator": "Correct Project 1 Turn In/src/mcd_project1_fcff.py; remediation documented in Capstone/research/corporate-forecast-assumptions.md",
            "Verification status": "Retired because gross-profit/SG&A construction was not supported by a reconciled operating-margin method",
            "Decision impact": "None in repaired engine; retained only as prior-project audit trail",
        },
        "MCD-FCST-SGA": {
            "Existing value": "RETIRED FROM CAPSTONE ENGINE",
            "Financial definition": "Legacy SG&A-to-gross-profit ratio; not used in repaired FCFF engine",
            "Source or filing locator": "Correct Project 1 Turn In/src/mcd_project1_fcff.py; remediation documented in Capstone/research/corporate-forecast-assumptions.md",
            "Verification status": "Retired because it was not a sourced operating-margin method",
            "Decision impact": "None in repaired engine; retained only as prior-project audit trail",
        },
        "MCD-FCST-DEP": {
            "Existing value": "1600.0 / 28241.0 (5.666%)",
            "Financial definition": "PP&E depreciation divided by beginning net PP&E, applied to beginning PP&E each forecast year",
            "Source or filing locator": "MCD 2025 Form 10-K, Property and Equipment note; Capstone/research/corporate-forecast-assumptions.md",
            "Calculation or transformation": "PP&E-only depreciation 1,600 ÷ net PP&E 28,241; ending PP&E = beginning PP&E + capex − depreciation",
            "Verification status": "Implemented with internally consistent PP&E base; future useful-life changes remain a forecast sensitivity",
        },
        "MCD-FCST-CAPEX": {
            "Existing value": "Base: 3800; 4000; 3900; 3800; 3700; conservative and optimistic paths documented",
            "Source or filing locator": "MCD Q2 2026 Form 10-Q MD&A Outlook for FY2026; Capstone/research/corporate-forecast-assumptions.md",
            "Calculation or transformation": "FY2026 base is $3.8B midpoint of $3.7B-$3.9B guidance; later years are analyst scenario inputs",
            "Verification status": "FY2026 base supported by guidance; later years explicitly analyst assumptions",
        },
        "MCD-FCST-ONWC": {
            "Existing value": "Base 0.8%; conservative 1.0%; optimistic 0.6% of revenue change",
            "Source or filing locator": "Capstone/research/corporate-forecast-assumptions.md; Capstone/src/corporate/fcff_engine.py default_scenarios",
            "Calculation or transformation": "Revenue change × scenario NWC investment rate; deducted from FCFF",
            "Verification status": "Implemented analyst sensitivity, not a verified historical MCD ratio",
        },
        "MCD-BRIDGE-MIN-CASH": {
            "Existing value": "822.0 treated as required operating cash; excess cash = 0.0",
            "Financial definition": "All latest filed cash is treated as operating until a source-supported excess-cash policy is available",
            "Source or filing locator": "MCD Q2 2026 Form 10-Q balance sheet; Capstone/research/corporate-forecast-assumptions.md",
            "Calculation or transformation": "Excess cash = 822 − 822 = 0; prior unsupported $500 minimum is retired",
            "Verification status": "Implemented conservative bridge convention; excess-cash classification remains unresolved",
        },
        "MCD-TERM-G": {
            "Existing value": "Base 2.5%; conservative 2.0%; optimistic 2.5%",
            "Source or filing locator": "Capstone/research/corporate-forecast-assumptions.md; Capstone/src/corporate/fcff_engine.py default_scenarios",
            "Calculation or transformation": "Gordon-growth terminal value; engine rejects terminal growth ≥ WACC",
            "Verification status": "Implemented analyst scenario assumptions with sensitivity; not observed financial facts",
        },
        "MCD-MOS-THRESHOLD": {
            "Existing value": "10%; 20%; 30% proposed eligibility sensitivities",
            "Financial definition": "Margin of safety = (conservative intrinsic value − market price) ÷ conservative intrinsic value. Market-price-relative downside is reported separately.",
            "Source or filing locator": "Capstone/src/corporate/fcff_engine.py; Capstone/output/corporate-valuation-2026-10-29.json",
            "Calculation or transformation": "Current corrected-timing conservative output: MOS approximately −10.20%; implied market-price downside approximately −9.25%. The prior −12.85% MOS and −11.39% downside belong only to preserved pre-timing historical records.",
            "Verification status": "Formula corrected and regression-tested; thresholds remain proposed research assumptions, not mandate rules.",
        },
    }
    for item in rows:
        if item["Input ID"] in updates:
            item.update(updates[item["Input ID"]])
    if not any(item["Input ID"] == "MCD-FCST-OP-MARGIN" for item in rows):
        rows.append({
            "Input ID": "MCD-FCST-OP-MARGIN",
            "Financial component": "Corporate FCFF",
            "Input name": "Operating-margin scenarios",
            "Existing value": "Base 46.1%; conservative 45.0%; optimistic 47.0%",
            "Unit": "percent of revenue",
            "Financial definition": "EBIT divided by revenue used to calculate NOPAT and FCFF",
            "Observation period": "FY2026E-FY2030E",
            "As-of date": "2026-10-29 historical decision cutoff",
            "Source or filing locator": "FY2025 reported margin and Q2 2026 outlook in SEC filings; Capstone/research/corporate-forecast-assumptions.md",
            "Calculation or transformation": "Operating income = forecast revenue × scenario operating margin",
            "Observed data or analyst assumption": "Base anchored to FY2025 46.1%; scenarios are analyst assumptions informed by management's mid-to-high-40% outlook",
            "Verification status": "Implemented with operating-margin sensitivity; not a management forecast",
            "Decision impact": "Critical: NOPAT, FCFF, intrinsic value, margin of safety",
        })
    with LEDGER.open("w", newline="", encoding="utf-8") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields, quoting=csv.QUOTE_ALL)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
