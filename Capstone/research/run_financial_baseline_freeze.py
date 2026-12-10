"""Regenerate a deterministic, checksum-backed Meridian financial baseline record.

This script deliberately reads preserved AI records but makes no network or API call.
It does not run the locked changed-input test and does not modify its prediction.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


CAPSTONE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAPSTONE / "src"))

from ai.workflow import run_authorized_analyst_stress_scenario  # noqa: E402


def read_json(relative_path: str) -> dict[str, Any]:
    return json.loads((CAPSTONE / relative_path).read_text(encoding="utf-8"))


def checksum(relative_path: Path, category: str) -> dict[str, Any]:
    payload = relative_path.read_bytes()
    return {
        "path": relative_path.relative_to(CAPSTONE).as_posix(),
        "category": category,
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
    }


def check(label: str, actual: Any, expected: Any, tolerance: float | None = None) -> dict[str, Any]:
    if tolerance is None:
        passed = actual == expected
    else:
        passed = abs(float(actual) - float(expected)) <= tolerance
    return {"item": label, "actual": actual, "expected": expected, "tolerance": tolerance, "pass": passed}


def main() -> None:
    generated_at = datetime.now(timezone.utc).isoformat()
    corporate = read_json("output/corporate-valuation-2026-10-29.json")
    investment = read_json("output/investment-analysis-2026-10-29.json")
    integration = read_json("output/integration-analysis-2026-10-29.json")
    robustness = read_json("output/financial-robustness-analysis.json")
    correction_record = read_json("output/ai-proposal-review-and-correction-2026-12-09.json")
    ai_stress = run_authorized_analyst_stress_scenario(
        correction_record["correction_validation"], correction_record["authorization"], investment
    )

    conservative = corporate["scenarios"]["conservative"]
    base = corporate["scenarios"]["base"]
    optimistic = corporate["scenarios"]["optimistic"]
    base_allocation = investment["base"]["allocation"]
    stress_allocation = investment["stress"]["allocation"]

    checks = [
        check("Historical decision cutoff", corporate["decision_cutoff"], "2026-10-29"),
        check("MCD unadjusted market price", corporate["market_price"], 257.38, 0.00001),
        check("WACC", corporate["wacc"]["wacc"], 0.060583, 0.00001),
        check("Base intrinsic value per share", base["per_share"], 303.06, 0.01),
        check("Conservative intrinsic value per share", conservative["per_share"], 233.56, 0.01),
        check("Optimistic intrinsic value per share", optimistic["per_share"], 329.42, 0.01),
        check("Conservative margin of safety", corporate["margin_of_safety"], -0.1020, 0.0001),
        check("Conservative terminal-value contribution", conservative["terminal_value_contribution"], 0.8559, 0.0001),
        check("Required margin of safety", corporate["margin_of_safety_thresholds"].get("20%"), False),
        check("Corporate evidence status", corporate["evidence_status"], "provisional_with_blockers"),
        check("Corporate eligibility", corporate["eligibility_status"], "insufficient_evidence"),
        check("Permitted MCD allocation", integration["actual_permitted_mcd_weight"], 0.0, 0.0),
        check("Base portfolio weights", base_allocation["weights"], {"BIL": 0.6000000000000001, "IEF": 0.0, "LQD": 0.0, "VT": 0.4}),
        check("Stress portfolio weights", stress_allocation["weights"], {"BIL": 0.8500000000000001, "IEF": 0.0, "LQD": 0.0, "VT": 0.15000000000000002}),
        check("Estimation-window movement", investment["largest_base_stress_weight_change"], 0.25, 0.0),
        check("Inclusive stability stop", investment["allocation_instability_flag"], True),
        check("Financial action", integration["financial_action_recommendation"]["action"], "defer MCD satellite"),
        check("System recommendation", integration["system_approval_recommendation"]["status"], "revise"),
    ]

    material_files: list[tuple[Path, str]] = [
        (CAPSTONE / "src/corporate/fcff_engine.py", "corporate calculation code"),
        (CAPSTONE / "src/corporate/market_data_controls.py", "market cutoff control"),
        (CAPSTONE / "src/corporate/run_corporate_valuation.py", "corporate output entry point"),
        (CAPSTONE / "src/investment/portfolio_engine.py", "investment calculation code"),
        (CAPSTONE / "src/investment/run_investment_integration.py", "investment and integration output entry point"),
        (CAPSTONE / "src/integration/eligibility.py", "integration gate code"),
        (CAPSTONE / "src/robustness_analysis.py", "robustness calculation code"),
        (CAPSTONE / "research/run_financial_robustness_analysis.py", "robustness output entry point"),
        (CAPSTONE / "research/build_price_dataset.py", "processed market-data transformation"),
        (CAPSTONE / "research/verify_reproduction_data.py", "publication-safe data-bundle validator"),
        (CAPSTONE / "data/README.md", "data acquisition and reproduction instructions"),
        (CAPSTONE / "src/ai/workflow.py", "AI scenario guard and offline correction pathway"),
        (CAPSTONE / "requirements.txt", "runtime dependency specification"),
        (CAPSTONE / "data/processed/monthly-adjusted-prices-2021-09_to_2026-09.csv", "processed price dataset"),
        (CAPSTONE / "data/processed/meridian-aligned-monthly-adjusted-prices-2021-09_to_2026-09.csv", "processed Meridian universe price dataset"),
        (CAPSTONE / "data/processed/monthly-adjusted-returns-2021-10_to_2026-09.csv", "processed return dataset"),
        (CAPSTONE / "data/processed/mcd-beta-monthly-results.json", "processed beta calculation"),
        (CAPSTONE / "research/input-ledger.csv", "material-input ledger"),
        (CAPSTONE / "research/corporate-source-cards.md", "corporate source cards"),
        (CAPSTONE / "research/corporate-forecast-assumptions.md", "corporate forecast assumptions"),
        (CAPSTONE / "research/wacc-reconciliation.md", "WACC method and sources"),
        (CAPSTONE / "research/share-count-reconciliation.md", "share-count method and limitations"),
        (CAPSTONE / "research/committee-decision-framework.md", "committee decision framework"),
        (CAPSTONE / "research/independent-audit-remediation.md", "audit-remediation record"),
        (CAPSTONE / "research/source-publication-review.md", "source-publication review"),
        (CAPSTONE / "output/ai-proposal-review-and-correction-2026-12-09.json", "preserved AI correction record"),
    ]
    for path in sorted((CAPSTONE / "data/raw").glob("yahoo-*-monthly-adjusted-2021-09_to_2026-09.json")):
        material_files.append((path, "raw completed-month market-data archive"))
    for filename, category in [
        ("yahoo-MCD-daily-2026-10-29.json", "raw MCD valuation-price archive"),
        ("alfred-dgs10-vintage-2026-10-29.csv", "raw risk-free-rate archive"),
        ("damodaran-blog-october-2026.html", "raw ERP evidence archive"),
        ("mcd-20251231-10k-filed-2026-02-20.html", "raw SEC 10-K archive"),
        ("mcd-20260630-10q-filed-2026-08-07.html", "raw SEC 10-Q archive"),
    ]:
        candidate = CAPSTONE / "data/raw" / filename
        if candidate.exists():
            material_files.append((candidate, category))

    checksums = [checksum(path, category) for path, category in material_files if path.exists()]
    checksum_record = {
        "generated_at_utc": generated_at,
        "scope": "Files listed below are the material local code, processed data, source archives, assumptions, and AI correction record used to reproduce the frozen baseline. Credentials, virtual environments, caches, and unlisted historical comparison records are excluded.",
        "files": checksums,
    }

    freeze = {
        "record_type": "Meridian financial baseline freeze",
        "generated_at_utc": generated_at,
        "historical_decision_cutoff": corporate["decision_cutoff"],
        "baseline_consistency_checks": checks,
        "all_expected_checks_pass": all(item["pass"] for item in checks),
        "material_financial_configuration": {
            "market_price_usd_per_share": corporate["market_price"],
            "wacc": corporate["wacc"],
            "valuation_timing": corporate["valuation_timing"],
            "margin_of_safety_thresholds": corporate["margin_of_safety_thresholds"],
            "bridge_policy": corporate["bridge_policy"],
            "data_observation_windows": investment["data_coverage"],
            "transaction_cost_treatment": investment["transaction_cost_treatment"],
        },
        "corporate_valuation_outputs": {
            "base": base,
            "conservative": conservative,
            "optimistic": optimistic,
            "market_price": corporate["market_price"],
            "margin_of_safety": corporate["margin_of_safety"],
            "implied_market_price_downside": corporate["implied_market_price_downside"],
            "reverse_dcf_uniform_growth_shift": corporate["reverse_dcf_uniform_growth_shift"],
            "evidence_status": corporate["evidence_status"],
            "evidence_blockers": corporate["evidence_blockers"],
            "eligibility_status": corporate["eligibility_status"],
            "eligibility_reasons": corporate["eligibility_reasons"],
        },
        "portfolio_outputs": {
            "base": investment["base"],
            "stress": investment["stress"],
            "jointly_feasible_range": investment["jointly_feasible_range"],
            "largest_base_stress_weight_change": investment["largest_base_stress_weight_change"],
            "allocation_instability_flag": investment["allocation_instability_flag"],
            "mandate_evidence_blockers": investment["mandate_evidence_blockers"],
        },
        "integration_outputs": integration,
        "ai_scenario_status": {
            "original_proposal": correction_record["original_ai_proposal_disposition"],
            "correction": correction_record["correction"],
            "authorization": correction_record["authorization"],
            "current_offline_recalculation": ai_stress,
            "api_required_for_baseline_generation": False,
        },
        "triggered_stop_conditions": robustness["stop_conditions"],
        "financial_action": integration["financial_action_recommendation"],
        "system_recommendation": integration["system_approval_recommendation"],
        "committee_authorization_boundaries": {
            "current_action": "Continued research only.",
            "prohibited": "No implementation or pilot MCD allocation authorization.",
            "basis": "The corporate evidence gate, 20% valuation screen, inclusive allocation-instability stop, and mandate/issuer evidence gate remain unresolved or triggered.",
        },
        "remaining_evidence_limitations": {
            "corporate": corporate["evidence_blockers"],
            "mandate": investment["mandate_evidence_blockers"],
            "market_data": "Yahoo adjusted-price data were retrieved after the cutoff and may reflect vendor revisions; only completed months through 2026-09 feed return analysis.",
        },
        "reproducible_entry_points": [
            "python Capstone/src/corporate/run_corporate_valuation.py",
            "python Capstone/src/investment/run_investment_integration.py",
            "python Capstone/research/run_financial_robustness_analysis.py",
            "python Capstone/research/run_source_integrity_audit.py",
            "python Capstone/research/run_financial_baseline_freeze.py",
        ],
        "source_and_processed_data_references": [entry["path"] for entry in checksums],
        "checksum_record": "output/baseline-file-checksums.json",
        "locked_prediction_notice": "The preserved locked changed-input prediction references the prior pre-timing-correction baseline. It is not this corrected baseline and is not a completed locked validation.",
    }

    output = CAPSTONE / "output"
    output.mkdir(exist_ok=True)
    (output / "baseline-file-checksums.json").write_text(json.dumps(checksum_record, indent=2) + "\n", encoding="utf-8")
    (output / "frozen-financial-baseline.json").write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Financial Baseline Freeze",
        "",
        f"**Generated (UTC):** {generated_at}  ",
        f"**Historical decision cutoff:** {corporate['decision_cutoff']}  ",
        "**Purpose:** This records the current corrected-timing baseline before any future locked changed-input test. It makes no Git commit and executes no locked test.",
        "",
        "## Current decision state",
        "",
        f"- MCD unadjusted close: ${corporate['market_price']:,.2f}.",
        f"- WACC: {corporate['wacc']['wacc']:.4%}.",
        f"- Base, conservative, and optimistic intrinsic values: ${base['per_share']:,.2f}, ${conservative['per_share']:,.2f}, and ${optimistic['per_share']:,.2f} per share.",
        f"- Conservative margin of safety: {corporate['margin_of_safety']:.2%}. The proposed 20% screen fails.",
        f"- Conservative terminal-value contribution: {conservative['terminal_value_contribution']:.2%} of enterprise value.",
        f"- Corporate evidence status: {corporate['evidence_status']}; eligibility: {corporate['eligibility_status']}.",
        f"- Actual permitted MCD allocation: {integration['actual_permitted_mcd_weight']:.2%}.",
        f"- Financial action: {integration['financial_action_recommendation']['action']}. System recommendation: {integration['system_approval_recommendation']['status']}.",
        "",
        "## Portfolio and stop conditions",
        "",
        f"- Base allocation: BIL {base_allocation['weights']['BIL']:.0%}, VT {base_allocation['weights']['VT']:.0%}; return {base_allocation['expected_return']:.2%}; volatility {base_allocation['volatility']:.2%}.",
        f"- Stress allocation: BIL {stress_allocation['weights']['BIL']:.0%}, VT {stress_allocation['weights']['VT']:.0%}; return {stress_allocation['expected_return']:.2%}; volatility {stress_allocation['volatility']:.2%}.",
        f"- Largest allocation movement: {investment['largest_base_stress_weight_change']:.0%}. The inclusive 25-point stability rule is triggered.",
        *[f"- {'Triggered' if item['triggered'] else 'Not triggered'}: {item['condition']}. {item['response']}" for item in robustness['stop_conditions']],
        "",
        "## AI-assisted analyst downside scenario",
        "",
        "I preserved the original Purdue interactions and rejection record. The selected 45% to 44% first-year operating-margin case remains an analyst-defined downside stress, not a filing-supported forecast.",
        f"- Offline recalculation applied: {'Yes' if ai_stress['applied'] else 'No'}. It remains subject to the same corporate and investment gates.",
        "",
        "## Reproduction and boundaries",
        "",
        "- The checksum record covers the listed local code, source archives, processed datasets, assumptions, and correction record. It excludes credentials, virtual environments, caches, and unrelated historical artifacts.",
        "- Baseline generation is deterministic and does not require a generative-AI API connection. Saved AI evidence remains readable without an API key.",
        "- The seven-year investment horizon is distinct from the analyst-proposed monitoring and review schedule. The 25 bp return buffer remains an analyst research control, not a mandate requirement.",
        "- The prior locked prediction is preserved unchanged. It references the prior pre-timing-correction baseline and is neither this baseline nor a completed locked validation.",
        "- Continued research may proceed, but no implementation or pilot MCD allocation is authorized under this baseline.",
    ]
    research = CAPSTONE / "research"
    (research / "financial-baseline-freeze.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print((output / "frozen-financial-baseline.json").resolve())
    print((research / "financial-baseline-freeze.md").resolve())
    print((output / "baseline-file-checksums.json").resolve())


if __name__ == "__main__":
    main()
