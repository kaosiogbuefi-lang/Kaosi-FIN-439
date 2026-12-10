"""Validation and approval workflow for filing-grounded AI operating scenarios.

The model is an untrusted proposer.  Citation matching confirms only that an
excerpt is present in an archived source; it does not establish financial
correctness.  A named human reviewer must approve a valid proposal before it
can enter the separate AI scenario in the FCFF engine.
"""

from __future__ import annotations

from datetime import date
from html import unescape
import json
import math
from pathlib import Path
import re
from typing import Any


CAPSTONE = Path(__file__).resolve().parents[2]
CUTOFF_DATE = date(2026, 10, 29)

SOURCE_REGISTRY: dict[str, dict[str, str]] = {
    "SEC-10K-2025": {
        "path": "data/raw/mcd-20251231-10k-filed-2026-02-20.html",
        "publication_date": "2026-02-20",
        "financial_period": "year ended 2025-12-31",
        "description": "McDonald's 2025 Form 10-K filed February 20, 2026",
    },
    "SEC-10Q-2026Q2": {
        "path": "data/raw/mcd-20260630-10q-filed-2026-08-07.html",
        "publication_date": "2026-08-07",
        "financial_period": "quarter and six months ended 2026-06-30",
        "description": "McDonald's Q2 2026 Form 10-Q filed August 7, 2026",
    },
}

# These are deliberately narrow.  Capital costs, bridge inputs, market price,
# eligibility rules, portfolio constraints, and mandate requirements cannot be
# proposed by this AI path.
PERMITTED_ASSUMPTIONS: dict[str, dict[str, Any]] = {
    "operating_margin": {"units": "percent_of_revenue", "minimum": 0.35, "maximum": 0.55},
    "operating_margin_year_1": {"units": "percent_of_revenue", "minimum": 0.35, "maximum": 0.55},
    "revenue_growth_year_1": {"units": "percent", "minimum": -0.10, "maximum": 0.10},
}

REQUIRED_FIELDS = (
    "source_id",
    "supporting_excerpt",
    "financial_period",
    "affected_assumption",
    "current_assumption",
    "proposed_value",
    "units",
    "financial_rationale",
    "uncertainty_limitations",
    "directly_supported_facts",
    "analyst_scenario_assumption",
)


def _normalized_source_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8")
    no_tags = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", unescape(no_tags)).strip()


def _expected_current_value(affected_assumption: str) -> float:
    from corporate.fcff_engine import default_scenarios

    conservative = next(s for s in default_scenarios() if s.name == "conservative")
    if affected_assumption in {"operating_margin", "operating_margin_year_1"}:
        return conservative.operating_margin
    if affected_assumption == "revenue_growth_year_1":
        return conservative.revenue_growth[0]
    raise ValueError(f"No current-value mapping for {affected_assumption}")


def validate_ai_finding(
    finding: Any,
    source_registry: dict[str, dict[str, str]] | None = None,
) -> dict[str, Any]:
    """Deterministically validate an untrusted AI proposal for human review."""

    registry = source_registry or SOURCE_REGISTRY
    errors: list[str] = []
    if not isinstance(finding, dict):
        return {"valid": False, "status": "rejected", "errors": ["AI response must be a JSON object."], "finding": None}
    missing = [field for field in REQUIRED_FIELDS if field not in finding]
    if missing:
        errors.append(f"Missing required fields: {', '.join(missing)}.")
    if errors:
        return {"valid": False, "status": "rejected", "errors": errors, "finding": finding}

    source = registry.get(str(finding["source_id"]))
    if source is None:
        errors.append("Source identifier is not in the cutoff-compliant source registry.")
    else:
        source_path = CAPSTONE / source["path"]
        if not source_path.is_file():
            errors.append("Archived source file does not exist locally.")
        try:
            if date.fromisoformat(source["publication_date"]) > CUTOFF_DATE:
                errors.append("Source publication date is after the 2026-10-29 decision cutoff.")
        except ValueError:
            errors.append("Source registry publication date is invalid.")
        if source_path.is_file() and isinstance(finding["supporting_excerpt"], str):
            excerpt = re.sub(r"\s+", " ", unescape(finding["supporting_excerpt"])).strip()
            if not excerpt or excerpt not in _normalized_source_text(source_path):
                errors.append("Supporting excerpt does not exactly match the archived source after normalized whitespace.")
        else:
            errors.append("Supporting excerpt must be a non-empty string.")

    affected = finding["affected_assumption"]
    rule = PERMITTED_ASSUMPTIONS.get(affected) if isinstance(affected, str) else None
    if rule is None:
        errors.append("Affected assumption is not a permitted operating driver.")
    else:
        if finding["units"] != rule["units"]:
            errors.append(f"Units must be {rule['units']} for {affected}.")
        for label in ("current_assumption", "proposed_value"):
            value = finding[label]
            if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
                errors.append(f"{label} must be a finite number.")
        numeric_values = all(
            isinstance(finding[label], (int, float))
            and not isinstance(finding[label], bool)
            and math.isfinite(finding[label])
            for label in ("current_assumption", "proposed_value")
        )
        if numeric_values:
            proposed = float(finding["proposed_value"])
            if not rule["minimum"] <= proposed <= rule["maximum"]:
                errors.append(f"Proposed value is outside permitted bounds [{rule['minimum']}, {rule['maximum']}].")
            expected = _expected_current_value(affected)
            if not math.isclose(float(finding["current_assumption"]), expected, rel_tol=0.0, abs_tol=1e-12):
                errors.append("Current assumption does not match the preserved conservative scenario value.")
            if math.isclose(proposed, expected, rel_tol=0.0, abs_tol=1e-12):
                errors.append("Proposed value must differ from the current assumption.")

    for field in ("financial_period", "financial_rationale", "uncertainty_limitations", "directly_supported_facts", "analyst_scenario_assumption"):
        if not isinstance(finding[field], str) or not finding[field].strip():
            errors.append(f"{field} must be a non-empty string.")
    return {
        "valid": not errors,
        "status": "validated_for_human_review" if not errors else "rejected",
        "errors": errors,
        "finding": finding,
        "validation_note": "Citation matching is necessary but not sufficient evidence of financial correctness; human approval is required.",
    }


def human_review(validated: dict[str, Any], decision: dict[str, str]) -> dict[str, Any]:
    """Apply a recorded human disposition without giving the model approval power."""

    status = decision.get("status")
    reviewer = decision.get("reviewer")
    rationale = decision.get("rationale")
    if status not in {"approved", "rejected"} or not reviewer or not rationale:
        return {"approved": False, "status": "rejected", "reason": "Human decision needs approved/rejected status, reviewer, and rationale."}
    if not validated.get("valid"):
        return {"approved": False, "status": "rejected", "reason": "Invalid AI output cannot be approved.", "human_decision": decision}
    if status != "approved":
        return {"approved": False, "status": "rejected_by_human", "reason": rationale, "human_decision": decision}
    return {"approved": True, "status": "approved_by_human", "human_decision": decision}


def validate_human_correction(correction: dict[str, Any]) -> dict[str, Any]:
    """Validate a separately disclosed analyst-defined stress-scenario correction."""
    required = ("reviewer", "rationale", "directly_supported_fact", "analyst_defined_stress_scenario", "affected_assumption", "current_assumption", "proposed_value", "units")
    missing = [field for field in required if not correction.get(field)]
    if correction.get("analyst_defined_stress_scenario") is not True:
        missing.append("analyst_defined_stress_scenario must be true")
    if correction.get("affected_assumption") not in PERMITTED_ASSUMPTIONS:
        missing.append("affected_assumption must be a permitted operating driver")
    rule = PERMITTED_ASSUMPTIONS.get(correction.get("affected_assumption"), {})
    for field in ("current_assumption", "proposed_value"):
        value = correction.get(field)
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            missing.append(f"{field} must be numeric")
    if isinstance(correction.get("proposed_value"), (int, float)) and not isinstance(correction.get("proposed_value"), bool):
        if not rule.get("minimum", float("inf")) <= correction["proposed_value"] <= rule.get("maximum", float("-inf")):
            missing.append("proposed_value is outside the permitted bound")
    if correction.get("units") != rule.get("units"):
        missing.append(f"units must be {rule.get('units')}")
    return {"valid": not missing, "status": "prepared_not_applied" if not missing else "incomplete", "errors": missing, "correction": correction}


def run_authorized_analyst_stress_scenario(
    correction_validation: dict[str, Any],
    authorization: dict[str, Any],
    investment: dict[str, Any],
) -> dict[str, Any]:
    """Apply only a validated, user-authorized analyst stress scenario.

    This path is deliberately separate from AI proposal approval: its value is
    not represented as a filing-supported forecast.  It reuses the same FCFF
    engine and deterministic integration gates as every other scenario.
    """
    if not correction_validation.get("valid"):
        return {"applied": False, "reason": "Analyst correction record is invalid.", "corporate": None, "integration": None}
    if authorization.get("status") != "user_authorized_analyst_stress" or authorization.get("actor") != "user":
        return {"applied": False, "reason": "No explicit user authorization for analyst stress scenario.", "corporate": None, "integration": None}
    correction = correction_validation["correction"]
    if correction.get("analyst_defined_stress_scenario") is not True:
        return {"applied": False, "reason": "Correction is not explicitly labelled an analyst-defined stress scenario.", "corporate": None, "integration": None}
    from corporate.fcff_engine import run_corporate_valuation
    from integration.eligibility import integrate_corporate_and_investment

    adjustment = {
        "affected_assumption": correction["affected_assumption"],
        "current_assumption": correction["current_assumption"],
        "proposed_value": correction["proposed_value"],
        "units": correction["units"],
        "target_scenario": "conservative",
        "source_id": correction.get("source_id"),
        "human_approval": authorization,
        "scenario_classification": "user_authorized_ai_assisted_analyst_downside_stress",
    }
    corporate = run_corporate_valuation(approved_ai_adjustment=adjustment)
    integration = integrate_corporate_and_investment(corporate, investment)
    return {"applied": True, "adjustment": adjustment, "corporate": corporate, "integration": integration}


def run_approved_ai_scenario(
    validated: dict[str, Any],
    review: dict[str, Any],
    investment: dict[str, Any],
) -> dict[str, Any]:
    """Revalue only a human-approved scenario, then rerun deterministic gating."""

    if not validated.get("valid") or not review.get("approved"):
        return {"applied": False, "reason": review.get("reason", "No valid human-approved AI finding."), "corporate": None, "integration": None}
    from corporate.fcff_engine import run_corporate_valuation
    from integration.eligibility import integrate_corporate_and_investment

    finding = validated["finding"]
    adjustment = {
        **finding,
        "target_scenario": "conservative",
        "human_approval": review["human_decision"],
    }
    corporate = run_corporate_valuation(approved_ai_adjustment=adjustment)
    integration = integrate_corporate_and_investment(corporate, investment)
    return {"applied": True, "adjustment": adjustment, "corporate": corporate, "integration": integration}


def preserve_manual_fallback(
    prompt: str,
    pasted_response: str,
    validation: dict[str, Any],
    human_decision: dict[str, str],
    destination: Path,
) -> Path:
    """Save exact manual-fallback materials; no parsing or approval is implied."""

    record = {
        "protocol": "manual_fallback",
        "prompt_exact": prompt,
        "pasted_ai_response_exact": pasted_response,
        "validation": validation,
        "human_decision": human_decision,
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return destination
