"""Record completed investment-component conventions in the input ledger."""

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
        "CORE-ESTIMATOR": {"Existing value": "Arithmetic mean monthly return × 12; sample volatility × sqrt(12); sample covariance × 12", "Source or filing locator": "Capstone/src/investment/portfolio_engine.py; Capstone/research/investment-methodology.md", "Verification status": "Implemented against 60 completed-month returns; arithmetic estimates are historical model outputs, not forecasts"},
        "CORE-OBJECTIVE-PROXY": {"Existing value": "6.5% annual expected-return model target", "Source or filing locator": "Project 2 Turn In/app_logic.py OBJECTIVE; Capstone/src/investment/portfolio_engine.py", "Verification status": "Implemented as a simplified model constraint; explicitly not evidence of CPI + 4% net over rolling five years"},
        "CORE-COST": {"Existing value": "0 bp base overlay; 10/25/50 bp illustrative sensitivities", "Source or filing locator": "Capstone/src/investment/portfolio_engine.py cost_sensitivity; Capstone/research/investment-methodology.md", "Verification status": "Implemented as sensitivity only; verified all-in fund/trading costs remain missing and adjusted prices may embed fund expenses"},
        "MCD-ISSUER-EXPOSURE": {"Existing value": "Direct MCD weight calculated; indirect exposure MISSING", "Source or filing locator": "Capstone/src/integration/eligibility.py; original 8% mandate constraint", "Verification status": "Direct 8% check implemented; unknown look-through exposure blocks implementation approval"},
    }
    for item in rows:
        if item["Input ID"] in updates:
            item.update(updates[item["Input ID"]])
    additions = [{
        "Input ID": "MCD-SATELLITE-HISTORICAL",
        "Financial component": "Investment satellite",
        "Input name": "Conditional MCD satellite analysis",
        "Existing value": "0%; 1%; 2%; 3%; 4%; 5% funded from VT only",
        "Unit": "percent of portfolio",
        "Financial definition": "Research-only fixed satellites evaluated using historical adjusted-return estimates and covariance",
        "Observation period": "2021-09 through 2026-09 prices; 60 monthly returns",
        "As-of date": "Historical decision cutoff 2026-10-29; completed data through 2026-09",
        "Source or filing locator": "Capstone/src/investment/portfolio_engine.py satellite_scenarios; Capstone/research/investment-methodology.md",
        "Calculation or transformation": "Reduce VT by MCD weight; retain BIL/IEF/LQD base weights; calculate historical arithmetic return and volatility",
        "Observed data or analyst assumption": "Historical provider data plus proposed 5% research ceiling",
        "Verification status": "Implemented as conditional research; not a portfolio recommendation or mandate-authorized allocation",
        "Decision impact": "Critical: hypothetical satellite feasibility only",
    }]
    existing = {item["Input ID"] for item in rows}
    rows.extend(item for item in additions if item["Input ID"] not in existing)
    with LEDGER.open("w", newline="", encoding="utf-8") as destination:
        writer = csv.DictWriter(destination, fieldnames=fields, quoting=csv.QUOTE_ALL)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
