"""Gated MCD satellite integration for Meridian.

This layer consumes structured corporate output. It never converts DCF upside
into a portfolio expected return and does not authorize implementation.
"""

from __future__ import annotations

from typing import Any


ISSUER_LIMIT = 0.08
PROPOSED_SATELLITE_LIMIT = 0.05


def integrate_corporate_and_investment(
    corporate: dict[str, Any],
    investment: dict[str, Any],
    known_indirect_mcd_exposure: float | None = None,
    mandate_evidence_complete: bool = False,
) -> dict[str, Any]:
    """Return actual permitted MCD allocation and separate conditional research results."""

    corporate_eligible = corporate.get("eligibility_status") == "eligible"
    evidence_complete = corporate.get("evidence_status") == "complete"
    corporate_gate_passes = corporate_eligible and evidence_complete
    actual_permitted_weight = PROPOSED_SATELLITE_LIMIT if corporate_gate_passes else 0.0
    reasons = []
    if not corporate_eligible:
        reasons.append(f"Corporate eligibility is {corporate.get('eligibility_status', 'missing')}; MCD is forced to 0.0%.")
    if not evidence_complete:
        reasons.append("Corporate evidence is incomplete/provisional; MCD is forced to 0.0%.")

    conditional = []
    for item in investment.get("satellite_research", []):
        mcd_weight = item["mcd_weight"]
        direct_issuer_pass = mcd_weight <= ISSUER_LIMIT + 1e-12
        total_exposure = None if known_indirect_mcd_exposure is None else mcd_weight + known_indirect_mcd_exposure
        issuer_pass = direct_issuer_pass and (total_exposure is None or total_exposure <= ISSUER_LIMIT + 1e-12)
        implementation_blockers = list(investment.get("mandate_evidence_blockers", []))
        if known_indirect_mcd_exposure is None:
            implementation_blockers.append("indirect MCD exposure is unknown; 8% issuer aggregation cannot be verified")
        if not mandate_evidence_complete:
            implementation_blockers.append("mandate evidence is incomplete; hypothetical scenario is not executable")
        conditional.append({
            **item,
            "proposed_satellite_limit_pass": mcd_weight <= PROPOSED_SATELLITE_LIMIT + 1e-12,
            "issuer_limit": ISSUER_LIMIT,
            "aggregate_issuer_exposure": total_exposure,
            "issuer_constraint_pass": issuer_pass,
            "implementation_approval": bool(item.get("financially_feasible") and issuer_pass and not implementation_blockers),
            "implementation_blockers": implementation_blockers,
        })

    if actual_permitted_weight == 0.0:
        financial_action = {
            "action": "defer MCD satellite",
            "reason": "The deterministic corporate gate permits no MCD allocation; conditional scenarios are research-only.",
        }
    else:
        financial_action = {
            "action": "consider conditional MCD satellite",
            "reason": "Corporate gate passed. Any implementation still requires issuer and mandate-evidence clearance.",
        }

    system_approval = {
        "status": "revise" if reasons or not mandate_evidence_complete else "approve_for_conditional_review",
        "reason": "; ".join(reasons) if reasons else "Corporate and mandate evidence gates passed for conditional review.",
    }
    return {
        "component": "corporate_to_investment_integration",
        "corporate_gate_passes": corporate_gate_passes,
        "actual_permitted_mcd_weight": actual_permitted_weight,
        "conditional_satellite_research": conditional,
        "financial_action_recommendation": financial_action,
        "system_approval_recommendation": system_approval,
        "implementation_approval": False if not mandate_evidence_complete else any(item["implementation_approval"] for item in conditional if item["mcd_weight"] == actual_permitted_weight),
    }
