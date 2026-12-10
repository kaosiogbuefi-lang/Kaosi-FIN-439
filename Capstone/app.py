"""Professional presentation layer for the Meridian financial decision system."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

CAPSTONE = Path(__file__).resolve().parent
sys.path.insert(0, str(CAPSTONE / "src"))

from ai.purdue_client import api_access_status, build_filing_prompt, request_purdue_raw_analysis
from ai.workflow import SOURCE_REGISTRY, human_review, preserve_manual_fallback, run_approved_ai_scenario, run_authorized_analyst_stress_scenario, validate_ai_finding, validate_human_correction
from corporate.fcff_engine import run_corporate_valuation
from integration.eligibility import integrate_corporate_and_investment
from investment.portfolio_engine import build_investment_results
from robustness_analysis import build_robustness_analysis

PRICE_PATH = CAPSTONE / "data" / "processed" / "monthly-adjusted-prices-2021-09_to_2026-09.csv"
CORRECTIVE_RECORD = CAPSTONE / "output" / "ai-corrective-interaction-2026-12-08.json"
AUTHORIZED_CORRECTION_RECORD = CAPSTONE / "output" / "ai-proposal-review-and-correction-2026-12-09.json"


@st.cache_data(show_spinner=False)
def deterministic_results() -> tuple[dict, dict, dict]:
    corporate = run_corporate_valuation()
    investment = build_investment_results(PRICE_PATH)
    return corporate, investment, integrate_corporate_and_investment(corporate, investment)


@st.cache_data(show_spinner=False)
def robustness_results() -> dict:
    """Decision-boundary calculations derived from the same deterministic engines."""
    return build_robustness_analysis(PRICE_PATH, CAPSTONE / "data" / "raw" / "yahoo-MCD-daily-2026-10-29.json")


def usd(value: float | None) -> str:
    return "Not available" if value is None else f"${value:,.2f}"


def pct(value: float | None) -> str:
    return "Not available" if value is None else f"{value:.2%}"


def amount_millions(value: float | None) -> str:
    """Format the corporate engine's USD-millions convention explicitly."""
    return "Not available" if value is None else f"${value:,.0f} million"


def status(value: object) -> str:
    if value is True:
        return "Passed"
    if value is False:
        return "Failed"
    if value is None:
        return "Pending / unavailable"
    return str(value).replace("_", " ").title()


def allocation_table(weights: dict[str, float]) -> pd.DataFrame:
    return pd.DataFrame([{"Asset": asset, "Allocation": pct(weight)} for asset, weight in weights.items()])


def satellite_table(rows: list[dict], after_cost: bool = False) -> pd.DataFrame:
    """Flatten nested satellite weights and display only decision-relevant fields."""
    display = []
    for row in rows:
        feasible = row.get("financially_feasible_after_cost") if after_cost else row.get("financially_feasible")
        expected = row.get("expected_return_after_cost") if after_cost else row.get("expected_return")
        display.append({
            "MCD satellite": pct(row.get("mcd_weight")),
            "Expected annual return": pct(expected),
            "Annualized volatility": pct(row.get("volatility")),
            "Reserve-eligible weight": pct(row.get("reserve_eligible_weight")),
            "Financial feasibility": "Feasible" if feasible else "Not feasible",
        })
    return pd.DataFrame(display)


def satellite_weight_table(rows: list[dict]) -> pd.DataFrame:
    return pd.DataFrame([{"MCD satellite": pct(row.get("mcd_weight")), **{asset: pct(weight) for asset, weight in row.get("weights", {}).items()}} for row in rows])


def joint_satellite_table(rows: list[dict]) -> pd.DataFrame:
    return pd.DataFrame([{
        "MCD satellite": pct(row.get("mcd_weight")),
        "60-month return": pct(row.get("full_60_month_return")),
        "60-month volatility": pct(row.get("full_60_month_volatility")),
        "36-month return": pct(row.get("trailing_36_month_return")),
        "36-month volatility": pct(row.get("trailing_36_month_volatility")),
        "Joint feasibility": "Feasible" if row.get("financially_feasible") else "Not feasible",
    } for row in rows])


def conditional_satellite_table(rows: list[dict]) -> pd.DataFrame:
    display = []
    for row in rows:
        display.append({
            "Starting core weights": "Base 60-month" if row.get("allocation_case") == "base_core_weights" else "Stress 36-month",
            "MCD satellite": pct(row.get("mcd_weight")),
            "60-month return": pct(row.get("full_60_month_return")),
            "36-month return": pct(row.get("trailing_36_month_return")),
            "Joint financial feasibility": "Feasible" if row.get("financially_feasible") else "Not feasible",
            "5% research limit": "Passed" if row.get("proposed_satellite_limit_pass") else "Failed",
            "8% issuer check": "Passed" if row.get("issuer_constraint_pass") else "Failed",
            "Implementation": "Approved" if row.get("implementation_approval") else "Blocked",
        })
    return pd.DataFrame(display)


def compact_table(rows: list[dict]) -> None:
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)


def developer_audit(content: object) -> None:
    """Raw JSON is deliberately confined to this professor-facing developer record."""
    with st.expander("Developer audit — raw structured record", expanded=False):
        st.json(content)


def load_proposal() -> dict | None:
    if not CORRECTIVE_RECORD.exists():
        return None
    record = json.loads(CORRECTIVE_RECORD.read_text(encoding="utf-8"))
    return record.get("proposal") if record.get("validation", {}).get("valid") else None


def load_authorized_correction() -> dict | None:
    if not AUTHORIZED_CORRECTION_RECORD.exists():
        return None
    record = json.loads(AUTHORIZED_CORRECTION_RECORD.read_text(encoding="utf-8"))
    if record.get("correction_validation", {}).get("valid") and record.get("authorization", {}).get("status") == "user_authorized_analyst_stress":
        return record
    return None


def init_state() -> None:
    st.session_state.setdefault("proposal", load_proposal())
    st.session_state.setdefault("proposal_origin", "preserved corrective Purdue interaction")
    correction = load_authorized_correction()
    st.session_state.setdefault("authorized_correction", correction)
    st.session_state.setdefault("review", correction.get("original_ai_proposal_disposition") if correction else None)


def reset_review() -> None:
    st.session_state["proposal"] = load_proposal()
    st.session_state["proposal_origin"] = "preserved corrective Purdue interaction"
    correction = load_authorized_correction()
    st.session_state["authorized_correction"] = correction
    st.session_state["review"] = correction.get("original_ai_proposal_disposition") if correction else None


def filing_prompt() -> str:
    """The fixed, cutoff-compliant prompt used for a new guided review request."""
    excerpt = "The Company expects 2026 operating margin percent to be in the mid-to-high 40% range."
    return build_filing_prompt(
        f'Exact filing excerpt: "{excerpt}"', "SEC-10Q-2026Q2",
        {"operating_margin": 0.45, "operating_margin_year_1": 0.45, "revenue_growth_year_1": 0.03},
    )


def save_ai_record(record: dict, prefix: str) -> Path:
    path = CAPSTONE / "output" / f"{prefix}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
    path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return path


def active_results(corporate: dict, investment: dict, integration: dict) -> tuple[dict, dict, dict, dict]:
    proposal = st.session_state.get("proposal")
    validation = validate_ai_finding(proposal) if proposal else {"valid": False, "status": "not_available", "errors": ["No AI proposal available."]}
    review = st.session_state.get("review") or {"approved": False, "status": "pending_human_review", "reason": "No human disposition recorded."}
    correction = st.session_state.get("authorized_correction")
    if correction:
        adjusted = run_authorized_analyst_stress_scenario(correction["correction_validation"], correction["authorization"], investment)
    else:
        adjusted = run_approved_ai_scenario(validation, review, investment)
    return validation, review, adjusted, {
        "corporate": adjusted["corporate"] if adjusted["applied"] else corporate,
        "integration": adjusted["integration"] if adjusted["applied"] else integration,
    }


def executive_page(investment: dict, active: dict, robustness: dict) -> None:
    corporate, gate = active["corporate"], active["integration"]
    st.header("Executive Overview")
    st.subheader("Decision question")
    st.write("Should Meridian consider a direct McDonald’s satellite position, and is the integrated system sufficiently evidenced for decision use?")
    st.info("The BIL, IEF, LQD, and VT core remains the starting point. McDonald’s is a hypothetical research branch—not an authorized implementation.")
    a, b, c = st.columns(3)
    a.metric("Conservative intrinsic value", usd(corporate["conservative_intrinsic_value"]))
    b.metric("Market price at cutoff", usd(corporate["market_price"]))
    c.metric("Margin of safety", pct(corporate["margin_of_safety"]))
    st.subheader("Current decision view")
    st.error("Financial action: " + gate["financial_action_recommendation"]["action"])
    st.write(gate["financial_action_recommendation"]["reason"])
    st.warning("System approval: " + gate["system_approval_recommendation"]["status"])
    st.write(gate["system_approval_recommendation"]["reason"])
    a, b, c = st.columns(3)
    a.metric("Permitted MCD weight", pct(gate["actual_permitted_mcd_weight"]))
    b.metric("Base core volatility", pct(investment["base"]["allocation"]["volatility"]))
    c.metric("Stress core volatility", pct(investment["stress"]["allocation"]["volatility"]))
    st.subheader("Why this matters")
    st.write("Valuation, corporate evidence, and mandate checks each act as gates. A favorable hypothetical allocation cannot override unsupported financial evidence or unresolved portfolio restrictions.")
    st.subheader("Financial robustness")
    thresholds = robustness["corporate"]["reversal_thresholds"]
    baseline = robustness["corporate"]["baseline"]
    a, b, c = st.columns(3)
    a.metric("20% MOS maximum price", usd(thresholds["maximum_eligible_market_price"]), pct(thresholds["market_price_change_required"]))
    b.metric("Required conservative value", usd(thresholds["minimum_eligible_intrinsic_value"]), pct(thresholds["intrinsic_value_change_required"]))
    c.metric("Allocation stability", "Triggered" if robustness["portfolio"]["baseline_instability"]["triggered"] else "Within rule", pct(robustness["portfolio"]["baseline_instability"]["largest_weight_change"]))
    st.caption("The 20% margin-of-safety requirement and the 25 percentage-point stability rule are analyst research controls, not original mandate facts.")
    sensitivity_rows = []
    for item in robustness["corporate"]["largest_value_effects"][:4]:
        scenario = next(row for row in robustness["corporate"]["sensitivities"] if row["scenario"] == item["scenario"])
        sensitivity_rows.append({"Stress case": scenario["scenario"], "Conservative value": usd(scenario["conservative_intrinsic_value"]), "Margin of safety": pct(scenario["margin_of_safety"]), "Valuation screen": "Passed" if scenario["valuation_screen_pass"] else "Failed"})
    st.dataframe(pd.DataFrame(sensitivity_rows), width="stretch", hide_index=True)
    st.write("No illustrated sensitivity clears the 20% valuation screen, and corporate evidence remains incomplete in every case. The permitted MCD allocation therefore remains 0.00%.")
    with st.expander("Decision-gate details", expanded=False):
        compact_table([
            {"Check": "Corporate eligibility", "Outcome": status(corporate["eligibility_status"])},
            {"Check": "Corporate evidence", "Outcome": status(corporate["evidence_status"])},
            {"Check": "Implementation approval", "Outcome": "Passed" if gate["implementation_approval"] else "Blocked"},
        ])
        st.write("The system blocks a live MCD allocation whenever corporate evidence or mandate evidence is incomplete.")


def corporate_page(original: dict, active: dict, adjusted: dict) -> None:
    corporate = active["corporate"]
    timing = corporate["valuation_timing"]
    st.header("Corporate Valuation")
    st.write("Five-year FCFF valuation of McDonald’s measured from the October 29, 2026 decision date. The conservative case informs eligibility; it is not a price target or investment recommendation.")
    rows = [{"Scenario": key.title(), "Value per share": value["per_share"], "Enterprise value": value["enterprise_value"], "Terminal-value contribution": value["terminal_value_contribution"]} for key, value in corporate["scenarios"].items()]
    table = pd.DataFrame(rows).set_index("Scenario")
    st.bar_chart(table[["Value per share"]].rename(columns={"Value per share": "Intrinsic value per share (USD)"}))
    display = table.copy()
    display["Value per share"] = display["Value per share"].map(usd)
    display["Enterprise value"] = display["Enterprise value"].map(usd)
    display["Terminal-value contribution"] = display["Terminal-value contribution"].map(pct)
    st.dataframe(display.reset_index(), width="stretch", hide_index=True)
    scenario = st.selectbox("Forecast scenario to examine", list(corporate["scenarios"]), format_func=str.title)
    chosen = corporate["scenarios"][scenario]
    forecast = pd.DataFrame(chosen["rows"])
    st.subheader(f"{scenario.title()} FCFF forecast")
    chart_columns = [name for name in ("revenue", "full_year_fcff", "fcff") if name in forecast.columns]
    if chart_columns:
        st.line_chart(forecast.set_index(forecast.columns[0])[chart_columns].rename(columns={"revenue": "Revenue (USD millions)", "full_year_fcff": "Full-year FCFF estimate (USD millions)", "fcff": "Future FCFF valued (USD millions)"}))
    st.caption(f"The FY2026 row values only the remaining {timing['stub_days']}-day period after the decision date ({timing['stub_year_fraction']:.2%} of the full-year analyst FCFF estimate). FY2027 through FY2030 are full-year cash flows. Amounts are USD millions.")
    forecast_display = pd.DataFrame({
        "Cash-flow period": forecast["cash_flow_period"], "Year": forecast["year"], "Revenue": forecast["revenue"].map(amount_millions),
        "Operating margin": forecast["operating_margin"].map(pct),
        "Operating income": forecast["operating_income"].map(amount_millions),
        "NOPAT": forecast["nopat"].map(amount_millions),
        "D&A": forecast["depreciation"].map(amount_millions),
        "Capital expenditures": forecast["capex"].map(amount_millions),
        "Working-capital investment": forecast["nwc_investment"].map(amount_millions),
        "Full-year FCFF estimate": forecast["full_year_fcff"].map(amount_millions),
        "FCFF valued after decision date": forecast["fcff"].map(amount_millions),
        "Discount period": forecast["discount_period"].map(lambda value: f"{value:.3f} years"),
    })
    st.dataframe(forecast_display, width="stretch", hide_index=True)
    a, b, c = st.columns(3)
    a.metric("WACC", pct(corporate["wacc"].get("wacc")))
    b.metric("Terminal growth", pct(chosen.get("terminal_growth")))
    c.metric("Implied market-price downside", pct(corporate.get("implied_market_price_downside")))
    evidence = corporate.get("market_price_evidence")
    if evidence:
        st.caption(f"Valuation price evidence: archived October 29 unadjusted close {usd(evidence['provider_unadjusted_close'])}, rounded to {usd(evidence['valuation_price_rounded_usd'])}. Adjusted prices and later observations are excluded from valuation.")
    st.subheader("What the result means")
    st.write("A negative margin of safety means the conservative intrinsic value is below the October 29, 2026 market price, so the system does not treat valuation as support for a satellite allocation.")
    if adjusted["applied"]:
        scenario_label = "Selected AI-assisted analyst downside stress" if adjusted.get("adjustment", {}).get("scenario_classification") else "Approved research scenario"
        st.success(f"{scenario_label} shown. Original conservative value: {usd(original['conservative_intrinsic_value'])}; adjusted value: {usd(corporate['conservative_intrinsic_value'])}.")
    else:
        st.caption("No human-approved AI scenario is applied; results are the original deterministic valuation.")
    with st.expander("Valuation details and sensitivity analysis", expanded=False):
        st.markdown("#### WACC build-up")
        wacc = corporate["wacc"]
        compact_table([
            {"Component": "Market value of equity", "Value": amount_millions(wacc["market_equity"])},
            {"Component": "Debt fair-value proxy", "Value": amount_millions(wacc["debt_fair_value"])},
            {"Component": "Equity weight", "Value": pct(wacc["equity_weight"])},
            {"Component": "Debt weight", "Value": pct(wacc["debt_weight"])},
            {"Component": "Cost of equity", "Value": pct(wacc["cost_of_equity"])},
            {"Component": "After-tax debt cost", "Value": pct(wacc["after_tax_debt_cost"])},
            {"Component": "Calculated WACC", "Value": pct(wacc["wacc"])},
        ])
        st.markdown("#### Enterprise-to-equity bridge")
        bridge = chosen["bridge"]
        compact_table([
            {"Bridge item": "Enterprise value", "Value": amount_millions(chosen["enterprise_value"])},
            {"Bridge item": "Debt fair-value proxy", "Value": amount_millions(bridge["debt_fair_value"])},
            {"Bridge item": "Excess cash", "Value": amount_millions(bridge["excess_cash"])},
            {"Bridge item": "Non-operating assets", "Value": amount_millions(bridge["non_operating_assets"])},
            {"Bridge item": "Equity value", "Value": amount_millions(bridge["equity_value"])},
            {"Bridge item": "Share-count proxy", "Value": f"{chosen['shares_proxy']:,.3f} million shares"},
        ])
        st.caption("Operating lease liabilities are excluded from debt because lease costs remain in EBIT and FCFF; deducting them would double count the lease economics.")
        st.caption(f"Terminal value is measured at FY2030 year end and discounted {chosen['rows'][-1]['discount_period']:.3f} years from {timing['valuation_date']}. The bridge uses the latest filed June 30, 2026 debt, cash, and share-count proxies; it is not an October 29 balance sheet.")
        st.markdown("#### Reverse DCF")
        st.write("Uniform change in the base-case revenue-growth path required to match the observed market price: " + pct(corporate["reverse_dcf_uniform_growth_shift"]) + ".")
        sensitivity = corporate["sensitivity"]
        st.markdown("#### WACC and terminal-growth sensitivity — value per share")
        wacc_rows = []
        for wacc_label, growths in sensitivity["wacc_terminal_growth_per_share"].items():
            wacc_rows.append({"WACC": wacc_label, **{f"Terminal growth {growth}": usd(value) for growth, value in growths.items()}})
        compact_table(wacc_rows)
        st.markdown("#### Operating-margin and share-count sensitivity — value per share")
        compact_table([
            {"Variable": "Operating margin", "Change": key, "Value per share": usd(value)} for key, value in sensitivity["operating_margin_per_share"].items()
        ] + [
            {"Variable": "Share-count proxy", "Change": key, "Value per share": usd(value)} for key, value in sensitivity["share_count_proxy_per_share"].items()
        ])
        st.markdown("#### Debt-cost sensitivity")
        compact_table([{"Pre-tax debt-cost change": key, "Calculated WACC": pct(value["wacc"]), "Value per share": usd(value["per_share"])} for key, value in sensitivity["pre_tax_debt_cost"].items()])


def portfolio_page(investment: dict) -> None:
    st.header("Portfolio Analysis")
    st.write("The core universe is BIL, IEF, LQD, and VT. MCD is not in the core allocation; it is analyzed only as a separately gated research satellite.")
    window = st.radio("Estimation window", ["base", "stress"], horizontal=True, format_func=lambda key: "Base allocation" if key == "base" else "Stress allocation")
    block = investment[window]
    model_allocation = block["allocation"]
    allocation = pd.DataFrame.from_dict(model_allocation["weights"], orient="index", columns=["Allocation (%)"]) * 100
    st.subheader(f"{window.title()} core allocation")
    st.bar_chart(allocation)
    a, b, c = st.columns(3)
    a.metric("Expected annual return", pct(model_allocation["expected_return"]))
    b.metric("Annualized volatility", pct(model_allocation["volatility"]))
    c.metric("Base transaction-cost overlay", "0 bp")
    st.caption("Chart values are portfolio percentages.")
    st.dataframe(allocation_table(model_allocation["weights"]), width="stretch", hide_index=True)
    st.subheader("Benchmark comparison")
    benchmark = block["benchmark"]
    benchmark_table = pd.DataFrame({
        "Measure": ["Expected annual return", "Annualized volatility", "Reserve-eligible weight"],
        "Core allocation": [pct(model_allocation["expected_return"]), pct(model_allocation["volatility"]), pct(model_allocation["reserve_eligible_weight"])],
        "Benchmark": [pct(benchmark["expected_return"]), pct(benchmark["volatility"]), pct(benchmark["reserve_eligible_weight"])],
    })
    st.dataframe(benchmark_table, width="stretch", hide_index=True)
    st.subheader("Stability and feasibility")
    st.write("An allocation movement of exactly 25 percentage points or more is unstable. For any selected cost overlay, joint feasibility requires passing both estimation windows; a single-window pass is not sufficient.")
    st.metric("Largest base-to-stress movement", pct(investment["largest_base_stress_weight_change"]), "Instability flagged" if investment["allocation_instability_flag"] else "Within instability rule")
    st.subheader("Hypothetical MCD satellite research")
    st.caption("Conditional 0%–5% outcomes funded only from VT. These do not authorize implementation.")
    satellite = investment.get("satellite_research_by_window", {})
    st.info("Each identical satellite allocation is now evaluated with both MCD-inclusive windows: all 60 completed returns and the most-recent 36 completed returns. Only a pass in both is labelled jointly feasible.")
    for case_name, case in satellite.get("allocation_cases", {}).items():
        label = "Base 60-month core starting weights" if case_name == "base_core_weights" else "Stress 36-month core starting weights"
        with st.expander(label, expanded=False):
            st.markdown("##### Joint feasibility across both estimation windows")
            st.dataframe(joint_satellite_table(case["joint_0bp"]), width="stretch", hide_index=True)
            st.markdown("##### Allocation weights")
            st.dataframe(satellite_weight_table(case["full_60_month"]), width="stretch", hide_index=True)
            st.markdown("##### Cross-window detail (not a joint-feasibility label)")
            first, second = st.columns(2)
            with first:
                st.write("Full 60-month estimate")
                st.dataframe(satellite_table(case["full_60_month"]), width="stretch", hide_index=True)
            with second:
                st.write("Trailing 36-month estimate")
                st.dataframe(satellite_table(case["trailing_36_month"]), width="stretch", hide_index=True)
            st.caption("At 0% MCD, the row using matching weights and estimation window exactly reproduces that core allocation's return and volatility. The other zero-weight row is a deliberate cross-window evaluation of the same weights.")
    with st.expander("Satellite results after modeled transaction-cost overlays", expanded=False):
        st.write("Cost overlays are illustrative because verified all-in transaction costs are unavailable. A scenario must remain feasible after the same overlay in both windows; it remains research-only.")
        for case_name, case in satellite.get("allocation_cases", {}).items():
            label = "Base 60-month core starting weights" if case_name == "base_core_weights" else "Stress 36-month core starting weights"
            st.markdown(f"#### {label}")
            for basis_points, result in case["joint_cost_overlays"].items():
                st.write(f"{basis_points} basis-point overlay")
                st.dataframe(joint_satellite_table(result), width="stretch", hide_index=True)
    with st.expander("Allocation range and transaction-cost analysis", expanded=False):
        range_result = investment.get("jointly_feasible_range")
        if range_result:
            st.write("Each endpoint meets the simplified 6.5% model target and reserve rule in both core windows, using a 1% blend grid.")
            compact_table([
                {"Endpoint": "Lower", "Stress-window blend": pct(range_result["lower"]["stress_blend"]), **{asset: pct(weight) for asset, weight in range_result["lower"]["weights"].items()}},
                {"Endpoint": "Upper", "Stress-window blend": pct(range_result["upper"]["stress_blend"]), **{asset: pct(weight) for asset, weight in range_result["upper"]["weights"].items()}},
            ])
        st.markdown("#### Core allocation after illustrative cost overlays")
        cost_rows = []
        for item in investment["transaction_cost_sensitivity"]:
            for key in ("base_allocation", "stress_allocation"):
                result = item[key]
                cost_rows.append({"Cost overlay": f"{item['cost_basis_points']} bp", "Core-weight case": "Base 60-month core case" if key.startswith("base") else "Stress 36-month core case", "Expected annual return": pct(result["expected_return"]), "Annualized volatility": pct(result["volatility"]), "Reserve-eligible weight": pct(result["reserve_eligible_weight"]), **{asset: pct(weight) for asset, weight in result["weights"].items()}})
        compact_table(cost_rows)


def ai_page(investment: dict, validation: dict, review: dict, adjusted: dict, active: dict) -> None:
    st.header("AI Scenario Review")
    st.write("The model interprets only archived, cutoff-compliant disclosures. It may propose a scenario, but it cannot change valuation until source, excerpt, publication date, units, numerical bounds, and permitted assumption checks pass—and a human explicitly approves it.")
    proposal = st.session_state.get("proposal")
    authorized_correction = st.session_state.get("authorized_correction")
    if proposal:
        st.subheader("Proposal in plain English")
        st.write("**Affected assumption:** " + str(proposal.get("affected_assumption", "Not supplied")).replace("_", " ").title())
        st.write("**Current assumption:** " + str(proposal.get("current_assumption", "Not supplied")))
        proposed = proposal.get("proposed_value")
        units = proposal.get("units", "")
        st.write("**Suggested research adjustment:** " + (pct(proposed) if units in {"percent", "percent_of_revenue"} else str(proposed)))
        st.write("**Filing-supported fact:** " + str(proposal.get("directly_supported_facts", "Not supplied")))
        st.write("**Analyst scenario interpretation:** " + str(proposal.get("analyst_scenario_assumption", "Not supplied")))
        st.write("**Financial rationale:** " + str(proposal.get("financial_rationale", "Not supplied")))
        st.write("**Uncertainty:** " + str(proposal.get("uncertainty_limitations", "Not supplied")))
        if validation.get("valid"):
            st.success("Technical checks passed. Citation matching remains necessary but not sufficient financial evidence.")
        else:
            st.error("Technical checks failed; this proposal cannot be applied.")
            st.write("; ".join(validation.get("errors", [])))
    else:
        st.warning("No AI proposal is available for review.")
    st.subheader("Human decision")
    st.write("Approval produces a separate, traceable research scenario. It cannot clear corporate evidence blockers, portfolio constraints, issuer concentration checks, or unresolved mandate requirements.")
    if authorized_correction:
        st.warning("Original AI proposal disposition: rejected as a filing-supported forecast. Its technical validation remains preserved, but it is not approved as management guidance.")
        st.success("A separate AI-assisted analyst downside stress scenario is active: year-one margin 45.00% to 44.00%; years two through five are unchanged.")
    reviewer = st.text_input("Reviewer name", key="reviewer")
    rationale = st.text_area("Decision rationale", key="review_rationale", placeholder="Explain why this proposal is accepted or rejected.")
    disposition_options = ["Keep pending", "Reject proposal"] if authorized_correction else ["Keep pending", "Reject proposal", "Approve separate research scenario"]
    disposition = st.radio("Disposition", disposition_options, horizontal=True)
    if st.button("Record human decision", type="primary"):
        if disposition == "Keep pending":
            st.session_state["review"] = {"approved": False, "status": "pending_human_review", "reason": "Reviewer kept the proposal pending."}
        else:
            decision_status = "approved" if disposition.startswith("Approve") else "rejected"
            st.session_state["review"] = human_review(validation, {"status": decision_status, "reviewer": reviewer, "rationale": rationale})
        st.rerun()
    st.info("Recorded status: " + review["status"])
    if adjusted["applied"]:
        label = "selected analyst stress scenario" if authorized_correction else "approved research scenario"
        st.success("A separate " + label + " is calculated. Conservative value: " + usd(active["corporate"]["conservative_intrinsic_value"]))
    else:
        st.caption("The original valuation remains active until a valid proposal receives explicit human approval.")
    st.subheader("Optional live or manual evidence review")
    st.caption("A new request is optional. The exact prompt and response are preserved, then subjected to the same validation and human-review gates.")
    api = api_access_status()
    with st.expander("Request or paste a new AI proposal", expanded=False):
        if st.button("Request live filing analysis", disabled=not api["credentials_available"]):
            prompt = filing_prompt()
            record = {"classification": "live_streamlit_ai_interaction_human_review_pending", "prompt_exact": prompt, "source_id": "SEC-10Q-2026Q2"}
            try:
                raw = request_purdue_raw_analysis(prompt)
                record.update(raw)
                body = json.loads(raw["raw_response"])
                record["model_identifier"] = body.get("model", raw["requested_model"])
                record["response_content_exact"] = body["choices"][0]["message"]["content"]
                record["proposal"] = json.loads(record["response_content_exact"])
                record["validation"] = validate_ai_finding(record["proposal"])
            except Exception as exc:
                record["execution_failure"] = {"type": type(exc).__name__, "message": str(exc)}
            saved = save_ai_record(record, "ai-live-interaction")
            st.session_state["proposal"] = record.get("proposal")
            st.session_state["proposal_origin"] = str(saved.relative_to(CAPSTONE))
            st.success("Interaction preserved. Review the resulting proposal before recording a human disposition.")
            st.rerun()
        manual_response = st.text_area("Manual fallback: paste the complete AI JSON response", height=140)
        if st.button("Preserve and validate manual fallback"):
            prompt = filing_prompt()
            try:
                manual_proposal = json.loads(manual_response)
                manual_validation = validate_ai_finding(manual_proposal)
            except json.JSONDecodeError as exc:
                manual_proposal = None
                manual_validation = {"valid": False, "status": "rejected", "errors": [f"Invalid JSON: {exc}"], "finding": None}
            destination = CAPSTONE / "output" / f"ai-manual-fallback-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
            preserve_manual_fallback(prompt, manual_response, manual_validation, {"status": "pending_user_review", "reviewer": "", "rationale": ""}, destination)
            st.session_state["proposal"] = manual_proposal
            st.session_state["proposal_origin"] = str(destination.relative_to(CAPSTONE))
            st.success("Manual response preserved and sent through deterministic validation.")
            st.rerun()
    st.subheader("Document a human correction")
    st.caption("This distinguishes a filing-supported fact from an analyst-defined stress scenario. It validates a record only; it does not apply a correction.")
    with st.form("correction_form"):
        correction = {"reviewer": st.text_input("Correction reviewer"), "rationale": st.text_area("Correction rationale"), "directly_supported_fact": st.text_area("Directly supported filing fact"), "analyst_defined_stress_scenario": st.checkbox("This is an analyst-defined stress scenario"), "affected_assumption": st.selectbox("Affected assumption", ["operating_margin_year_1", "operating_margin", "revenue_growth_year_1"]), "proposed_value": st.number_input("Proposed numeric value", value=0.0, format="%.4f"), "units": st.selectbox("Units", ["percent_of_revenue", "percent"])}
        submitted = st.form_submit_button("Validate correction record")
    if submitted:
        correction_result = validate_human_correction(correction)
        st.success("Correction record is structurally valid and remains unapplied.") if correction_result.get("valid") else st.error("Correction record needs revision.")
        compact_table([{"Validation outcome": "Passed" if correction_result.get("valid") else "Failed", "Status": status(correction_result.get("status")), "Details": "; ".join(correction_result.get("errors", [])) or "Correction record is structurally valid and remains unapplied."}])
    st.caption("Live Purdue access: " + ("configured" if api["credentials_available"] else "unavailable—set GENAI_API_KEY before requesting new analysis."))
    with st.expander("AI evidence and validation details", expanded=False):
        source = SOURCE_REGISTRY.get(proposal.get("source_id") if proposal else "", {})
        compact_table([
            {"Check": "Source is in archived registry", "Outcome": "Passed" if source else "Failed"},
            {"Check": "Schema and evidence checks", "Outcome": "Passed" if validation.get("valid") else "Failed"},
            {"Check": "Human disposition", "Outcome": status(review.get("status"))},
            {"Check": "Separate scenario recalculation", "Outcome": "Applied" if adjusted["applied"] else "Not applied"},
        ])
        if source:
            compact_table([{"Source": source["description"], "Financial period": source["financial_period"], "Publication date": source["publication_date"], "Archived file": source["path"]}])


def decision_page(active: dict) -> None:
    corporate, gate = active["corporate"], active["integration"]
    st.header("Integrated Decision")
    st.write("This page separates conditional research from the financial action the system currently permits.")
    left, right = st.columns(2)
    with left:
        st.subheader("Actual permitted action")
        st.metric("Permitted MCD allocation", pct(gate["actual_permitted_mcd_weight"]))
        st.error(gate["financial_action_recommendation"]["action"])
        st.write(gate["financial_action_recommendation"]["reason"])
    with right:
        st.subheader("System reliability decision")
        st.warning(gate["system_approval_recommendation"]["status"])
        st.write(gate["system_approval_recommendation"]["reason"])
    st.subheader("Why implementation is gated")
    for reason in corporate["eligibility_reasons"]:
        st.write("• " + reason)
    st.subheader("Conditional satellite research")
    st.dataframe(conditional_satellite_table(gate.get("conditional_satellite_research", [])), width="stretch", hide_index=True)
    st.caption("Hypothetical outcomes never override corporate evidence, issuer concentration, portfolio constraints, or missing mandate evidence.")
    with st.expander("Integration-check details", expanded=False):
        compact_table([
            {"Check": "Corporate gate", "Outcome": "Passed" if gate["corporate_gate_passes"] else "Blocked"},
            {"Check": "Mandate evidence", "Outcome": "Complete" if gate["implementation_approval"] else "Incomplete / blocked"},
            {"Check": "Actual permitted MCD allocation", "Outcome": pct(gate["actual_permitted_mcd_weight"])},
        ])


def validation_page(corporate: dict, investment: dict, active: dict, validation: dict, review: dict) -> None:
    st.header("Validation and Sources")
    st.write("This is an academic research system, not investment advice. It is not decision-grade while material evidence and mandate requirements remain unresolved.")
    a, b = st.columns(2)
    with a:
        st.subheader("Corporate evidence blockers")
        for item in corporate["evidence_blockers"]:
            st.write("• " + item)
    with b:
        st.subheader("Portfolio and mandate blockers")
        for item in investment.get("mandate_evidence_blockers", []):
            st.write("• " + item)
    st.subheader("Source records")
    st.write("The input ledger, corporate source cards, WACC and share-count reconciliations are retained in the Capstone research folder. Professor-facing technical evidence remains available below without interrupting the decision workflow.")
    st.subheader("Validation status")
    compact_table([
        {"Area": "Corporate valuation evidence", "Status": status(corporate["evidence_status"]), "Meaning": "Share count, debt cost, debt value, and bridge scope remain provisional."},
        {"Area": "Corporate eligibility", "Status": status(active["corporate"]["eligibility_status"]), "Meaning": "An ineligible or insufficient-evidence result forces MCD to 0%."},
        {"Area": "AI proposal", "Status": "Passed technical checks" if validation.get("valid") else "Pending or failed", "Meaning": "Human approval remains required and does not remove other gates."},
        {"Area": "Portfolio mandate evidence", "Status": "Incomplete", "Meaning": "Missing look-through exposure, NAV, holdings, liquidity, turnover, loss provision, and verified costs block implementation."},
    ])
    developer_audit({"corporate": corporate, "investment": investment, "integration": active["integration"], "ai_validation": validation, "human_review": review, "source_registry": SOURCE_REGISTRY})


def main() -> None:
    st.set_page_config(page_title="Meridian Integrated Financial Decision System", page_icon="◈", layout="wide")
    init_state()
    st.title("Meridian Integrated Financial Decision System")
    st.info("Educational financial-analysis system—not investment advice. Generative AI is an untrusted, human-reviewed scenario proposer; it cannot authorize an investment decision.")
    st.caption("Historical decision cutoff: October 29, 2026. All financial evidence and disclosures must be cutoff-compliant.")
    with st.sidebar:
        st.header("Meridian")
        page = st.radio("Navigate", ["Executive Overview", "Corporate Valuation", "Portfolio Analysis", "AI Scenario Review", "Integrated Decision", "Validation and Sources"])
        st.divider()
        st.caption("Reset affects only the displayed AI review state; it does not alter saved evidence or financial engines.")
        if st.button("Reset AI review", width="stretch"):
            reset_review()
            st.rerun()
        st.caption("Four-ETF core: BIL • IEF • LQD • VT")
    corporate, investment, integration = deterministic_results()
    robustness = robustness_results()
    validation, review, adjusted, active = active_results(corporate, investment, integration)
    if page == "Executive Overview":
        executive_page(investment, active, robustness)
    elif page == "Corporate Valuation":
        corporate_page(corporate, active, adjusted)
    elif page == "Portfolio Analysis":
        portfolio_page(investment)
    elif page == "AI Scenario Review":
        ai_page(investment, validation, review, adjusted, active)
    elif page == "Integrated Decision":
        decision_page(active)
    else:
        validation_page(corporate, investment, active, validation, review)


if __name__ == "__main__":
    main()
