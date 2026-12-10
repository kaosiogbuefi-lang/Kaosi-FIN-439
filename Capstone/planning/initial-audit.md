# FIN 439 Capstone Initial Audit

**Audit date:** 2026-12-03  
**Scope:** read-only review of the authoritative folders `C:\Users\Kaosi\ai-finance\Correct Project 1 Turn In` and `C:\Users\Kaosi\ai-finance\Project 2 Turn In`, plus `C:\Users\Kaosi\ai-finance\FIN43900-Fall2026-main.zip`. Older project copies were not used. No prior submission was edited and no financial data was created, refreshed, or validated in this audit.

## Executive recommendation

Build a **gated MCD satellite-feasibility system around the existing Meridian core portfolio**. It should repair and reuse the MCD FCFF valuation as a corporate-research gate, retain the Project 2 four-ETF portfolio process as the core allocation engine, and assess a *hypothetical* small direct MCD satellite only after an explicit committee universe exception. The default action should remain **no MCD satellite / defer implementation approval** until the repaired valuation, source cards, and original-mandate checks are complete.

This is the strongest option because it creates a genuine, testable causal link: repaired MCD valuation inputs produce an eligible/ineligible security decision; that decision controls whether the investment component may evaluate a bounded MCD sleeve. It does not silently replace Meridian's ETF universe or present an unverified allocation as implementable.

## Authoritative capstone requirements reviewed

Source: `FIN43900-Fall2026-main.zip!/FIN43900-Fall2026-main/projects/capstone-integrated-financial-analysis-system.md` and the linked student checklist/AI Boundary Card.

The eventual submission must be a runnable Python web app, startable by a stranger from its README. It must integrate a corporate component and investment component through at least one material shared input; it must reuse and repair prior work rather than build a third unrelated system. It needs a load-bearing generative-AI call that code cannot perform, an output guard, and a documented challenge/correction. It also needs:

- one GitHub-committed, AI-off prediction and Locked Changed-Input Record before its run;
- one cross-component contradiction or shared-input failure test;
- a two-part recommendation (action with conditions; approve/revise/defer/reject the system for decision use), limits, and reversal triggers;
- AI-use and education/not-investment-advice statements opening the README, memo, every video, and launch-post draft;
- `docs/decision-memo.md`, `docs/validation-and-ai-use.md`, three linked YouTube videos with transcripts, `docs/launch-post.md`, and a manifest that identifies the AI component by file and function.

The capstone page does not state a due date; it says the enforced date is in the Brightspace assignment header. The checklist also requires a cold-run record and visible output with material inputs, as-of date, and decision. No claim below treats a prior project's unfilled `COMMIT-PENDING` entry as a completed locked record.

## Reusable assets

### Corporate-finance work — Project 1

| Exact path | Reusable component | Audit finding |
|---|---|---|
| `C:\Users\Kaosi\ai-finance\Correct Project 1 Turn In\src\mcd_project1_fcff.py` | `project`, `dcf_value`, `weighted_average_cost_of_capital`, `reverse_dcf`, `synthetic_known_answer_check`, and the sensitivity logic in `main` | A linked five-year FCFF/enterprise-to-equity model with error checks, downside sensitivity, reverse DCF, and a synthetic known-answer check. This is the principal corporate engine to extract and repair. |
| `C:\Users\Kaosi\ai-finance\Correct Project 1 Turn In\src\mcd_workbench.py` | `Workbench` | Useful bounded-input/error-handling design reference. It is Tkinter, so it is not directly reusable as the capstone web interface. |
| `C:\Users\Kaosi\ai-finance\Correct Project 1 Turn In\visible-executed-output.txt` | Saved model-output example | Records a historical local run: base value $183.15/share, low/base/high $168.70/$183.15/$198.15, 7.05% WACC, 2.5% terminal growth, and terminal value at 81.3% of EV. These are prior-project records, not freshly validated capstone facts. |
| `C:\Users\Kaosi\ai-finance\Correct Project 1 Turn In\docs\decision-memo.md` and `docs\validation-and-ai-use.md` | Decision framing, limits, source locators, prior tests | Good starting structure for memo/validation records; it explicitly warns that peer methods are not mechanically averaged. |

### Investment-management work — Project 2

| Exact path | Reusable component | Audit finding |
|---|---|---|
| `C:\Users\Kaosi\ai-finance\Project 2 Turn In\app.py` | Streamlit layout and display functions `show_portfolio`, `show_recommendation` | Best direct web-app base. It already surfaces model versus original-mandate distinctions. |
| `C:\Users\Kaosi\ai-finance\Project 2 Turn In\app_logic.py` | `validate_price_csv`, `dgs10_vintage_status`, `build_project2_results`, `recommendation`, `constraint_safe_range`, `original_mandate_status` | Strong reusable application/service layer: validates supplied price data, runs base/stress cases, labels implementation blockers, and computes jointly feasible endpoints. |
| `C:\Users\Kaosi\ai-finance\Project 2 Turn In\portfolio.py` | `estimate_from_csv`, `covariance_matrix`, `search_lowest_risk_mix`, `portfolio_return`, `portfolio_volatility` | Reusable transparent allocation/risk engine. The grid-search method is understandable and easy to regression-test. |
| `C:\Users\Kaosi\ai-finance\Project 2 Turn In\prices.csv` | Preserved 2021-11 through 2026-10 monthly adjusted-price dataset for BIL/IEF/LQD/VT | Reproducible supplied data only. Its final October row was downloaded on 2026-10-22 before month end and must not be relabeled as completed month-end data. |
| `C:\Users\Kaosi\ai-finance\Project 2 Turn In\changed_input_test.py` and `output\changed-input-output.md` | Prior changed-objective example | Useful design reference only; the capstone needs its own precommitted record, not a recycled record. |

## Original investment mandate and universe boundary

The primary mandate evidence is `C:\Users\Kaosi\ai-finance\lab-13-portfolio-mandate-defense.md`, supported by `C:\Users\Kaosi\ai-finance\mandate.py` and the Project 2 documentation.

| Mandate element | Verified wording/interpretation | Capstone consequence |
|---|---|---|
| Objective | CPI + 4% net of costs over rolling five-year periods | Project 2's 6.5% estimated-return target is only a simplified proxy; it cannot be treated as mandate compliance. |
| Horizon/process | Seven-year reserve horizon; annual rebalancing | Any satellite proposal needs an annual-rebalancing/turnover treatment. |
| Liquidity/spending | Quarterly $0.75m payouts, one year of reserve in cash or daily-liquid government securities; at least 90% redeemable within five business days | MCD inclusion needs portfolio value, cash-flow, and liquidity evidence before an implementation recommendation. |
| Restrictions | Long-only; no borrowing, short sales, or derivatives; maximum 8% exposure to a single non-exempt company, aggregated across that issuer; annual turnover limit 25% absent approval | A direct MCD position would be a non-exempt single-company exposure and must be capped at 8% *after aggregation*; it may also create turnover. |
| Benchmark | 60% global equity / 40% U.S. investment-grade bonds | A comparison benchmark, not a requirement to replicate it. |
| Risk policy | "calendar-year loss greater than 10%" lacks measure and response | Must remain an unresolved CIO question, not be silently encoded. |

The Project 2 **model universe** is exactly BIL, IEF, LQD, and VT. The original mandate does not establish that these four funds are the only permitted securities, but the submitted app supplies no MCD data, MCD liquidity/fundamental evidence, issuer aggregation, portfolio NAV, or turnover baseline. Therefore, adding MCD to the executable optimizer without explicit committee approval and new sourced inputs would be an unauthorized model expansion. A capstone may evaluate it in a clearly labeled feasibility/sandbox branch; it must not call that branch an implementable Meridian allocation.

## Major weaknesses to repair

### Project 1 financial/data weaknesses

1. **Discount-rate evidence is insufficient.** `mcd_project1_fcff.py` hard-codes `cost_of_equity = 0.080`; the 7.05% WACC output follows from it. No CAPM/risk-free-rate/beta/equity-risk-premium source card or as-of convention appears in the engine. `pre_tax_cost_of_debt = 1548.0 / 39973.0` also needs a filing-derived numerator/denominator definition and whether it is a forward cost of debt.
2. **Share count needs one supported convention.** The engine fixes `shares_diluted = 712.3` without an in-file source/date or reconciliation to basic shares, diluted EPS denominator, treasury-stock method, or subsequent repurchases. The professor specifically identified inconsistent share counts; the capstone must use one dated diluted-share convention throughout the DCF, market-capitalization/WACC, and per-share bridge.
3. **Forecast drivers are largely hard-coded judgments.** Growth, margin, SG&A ratio, capex, working-capital ratio, debt repayment, buybacks, and minimum cash lack individual source/rationale/as-of cards. The model is internally tied but source traceability is not adequate for decision use.
4. **Cash/debt bridge and operating forecast need policy reconciliation.** The projection accumulates cash while the DCF bridge uses opening debt and only opening excess cash. That can be defensible in FCFF, but only if debt/cash financing policy and the treatment of forecast excess cash are explicitly defined and consistently applied.
5. **Peer evidence is not reconciled enough for decision weight.** The documents correctly label P/E and EV/EBITDA as qualified cross-checks; their small peer set, QSR discontinued operations, and inconsistent EBITDA definitions mean they should remain non-load-bearing until issuer-level normalization is documented.
6. **Prior validation is useful but incomplete.** Known-answer, articulation, monotonicity, and a one-way growth test are recorded. Missing high-priority checks include source-to-input reconciliation, share/WACC consistency, terminal-value concentration threshold, negative/edge-case forecast handling, and independent regression fixtures. The Project 1 locked record has unfilled timestamp/commit/output placeholders.

### Project 2 financial/technical weaknesses

1. **The app admits it does not verify most original mandate requirements.** `original_mandate_status` properly labels the five-year real-return objective, payouts, liquidity terms, issuer look-through, turnover, derivatives, and loss provision as unverified or unresolved. These are implementation blockers, not cosmetic disclosures.
2. **The 6.5% target is not tied to CPI + 4% net of costs.** It should stay visibly labeled as a screen/scenario assumption unless CPI data, expected-return methodology, and net-cost treatment are established.
3. **The price data has a known partial-month issue.** `prices.csv` preserves October 2026 despite a 2026-10-22 download date. The app's non-destructive exclusion sensitivity is good, but the capstone must source completed observations and preserve raw-download evidence/as-of metadata before using results for a current decision.
4. **Return estimates and optimizer are fragile.** Arithmetic-mean monthly returns annualized by 12, only 59/58 observations, and a 5-point exhaustive grid can make allocation changes discontinuous. The app identifies instability but needs test fixtures for tie-breaking, covariance validity/positive semidefiniteness, cost double-counting, and out-of-sample or rolling-window evidence.
5. **Point-in-time evidence is not archived.** `DGS10_VERIFIED_RECORDS` embeds values and a URL, while the documentation says the ALFRED response was not retained. Future use must archive permitted raw source evidence or clearly stop.
6. **No load-bearing in-app generative-AI component exists.** Prior AI assistance and disclosures are not an AI call inside the system. The capstone must add one with a deterministic guard and a recorded correction.
7. **Submission/reproducibility controls remain incomplete.** Project 2's locked record contains `COMMIT-PENDING`, and the cold-run record is a blank instruction. It is not evidence that the capstone requirements have been met.

### Shared technical repair priorities

- Move reusable computation into a capstone-owned, side-effect-free package; do not import the old submissions in place.
- Use a common dated `SourceCard`/input schema (value, unit, period, as-of date, URL/filing locator, extraction convention, validation status).
- Make every decision state explicit: `eligible`, `ineligible`, `insufficient_evidence`, or `blocked`; do not convert missing evidence into a numeric default.
- Add deterministic unit/integration tests and saved fixtures before a new changed-input record.
- Build the app in Streamlit (from Project 2) and expose a single evidence graph from sourced input to calculation, test, decision, and reversal trigger.

## Three defensible integration designs

| Option | Material link and decision | Financial soundness | Complexity / validation | Tradeoff |
|---|---|---|---|---|
| 1. **Gated MCD satellite feasibility sandbox (recommended)** | Repaired DCF produces valuation gap, evidence status, and `MCD_eligible` flag. Only an eligible flag permits a hypothetical 0-8% MCD sleeve, funded from VT, to enter a separate portfolio-feasibility analysis. | High if it retains the core universe by default, applies issuer aggregation/turnover/liquidity gates, and labels the branch non-implementable until committee approval. | Moderate-high. Test corporate gate to investment zero-weight enforcement, shared-input failure, and portfolio constraints. | Requires new MCD return, liquidity, issuer, and turnover evidence; cannot recommend implementation while mandate gaps remain. |
| 2. **Valuation-conditioned equity-risk scenario monitor** | DCF downside/upside and reverse-DCF growth hurdle select a named equity stress scenario; the Project 2 engine compares core allocations under that scenario and reports whether the committee should retain/pilot/defer. | Medium. MCD is not a material proxy for VT without a transparent mapping, so it must be framed as a research signal, not a forecast of VT returns. | Moderate. Easier to keep the universe unchanged; mapping and causal relevance require strong challenge tests. | Lowest mandate risk but weakens the economic link; a one-company DCF may be insufficiently material to a global ETF. |
| 3. **MCD research gate plus mandate-compliance dashboard** | Corporate output (valuation status, source completeness, downside trigger) feeds the investment component as a committee research/watchlist priority, while the investment component controls approval status for any portfolio decision. | Medium-high as governance, but lower analytical integration because allocation stays unchanged. | Low-moderate. Very auditable shared status and contradiction test. | Safest implementation but risks appearing like two dashboards joined by a status flag rather than a meaningful allocation analysis. |

## Recommended architecture

### Decision flow

```text
Sourced corporate inputs -> repaired FCFF / valuation tests -> MCD eligibility gate
                                                    | fail / incomplete
                                                    v
                                       enforced MCD weight = 0; defer satellite
                                                    |
                                                  pass
                                                    v
Core Meridian portfolio engine -> constrained MCD-satellite sandbox -> mandate/implementation gates
                                                    |
                                                    v
                        two-part committee output: action + approve/revise/defer/reject decision-use
```

### Proposed capstone-owned structure (not yet created)

- `Capstone/app.py`: Streamlit UI and evidence/decision tabs.
- `Capstone/src/corporate/`: repaired FCFF engine, source-card schema, DCF tests.
- `Capstone/src/investment/`: copied-and-attributed portfolio calculations, expanded mandate checks, price-data validation.
- `Capstone/src/integration/eligibility.py`: the only place allowed to translate corporate output into a satellite bound; default bound is zero.
- `Capstone/src/ai/`: load-bearing retrieval/extraction/challenge function and JSON/schema/source-citation guard.
- `Capstone/data/raw/` and `Capstone/data/processed/`: dated, permitted data artifacts with checksums/metadata; no fabricated market observations.
- `Capstone/tests/`: known answers, source-card checks, shared-input contradiction test, and capstone-specific changed-input preparation.
- `Capstone/docs/`: final required capstone records (created later, not copied as completed evidence).

### Required gates and cross-component test

1. **Corporate gate:** reject/hold `MCD_eligible` if WACC/share/source cards are missing, terminal growth is invalid, valuation confidence is insufficient, or conservative valuation does not support the defined margin-of-safety rule.
2. **Investment gate:** even if eligible, reject implementation if issuer aggregation exceeds 8%, turnover exceeds 25% without approval, liquidity/payout data are unavailable, or the original loss-policy definition remains unresolved.
3. **Cross-component test:** deliberately supply a corporate output of `ineligible` (for example, a source-card/WACC validation failure). The integration layer must force MCD maximum weight to exactly 0 and the portfolio page must show no satellite recommendation. A positive MCD allocation under that condition is a test failure.
4. **Second useful contradiction:** an otherwise attractive DCF result with an MCD position above the aggregated 8% issuer cap must be blocked by the investment component. This proves neither component overrides the other.

### Load-bearing AI design (for later approval/implementation)

Use Purdue GenAI Studio's API, or the documented manual fallback if the API fails, to convert *user-supplied or locally archived filing excerpts* into a structured proposed driver/evidence card: claim, period, unit, source locator, confidence, and cited excerpt. Code cannot reliably interpret prose disclosures into an analyst-readable driver card; the output is therefore load-bearing only for drafting candidate source cards, not for calculating numbers.

Guard it by requiring valid JSON schema, a source locator and verbatim supporting excerpt from the supplied material, units/period fields, and deterministic comparison against the human-verified input card. An uncited, mismatched, out-of-period, or unsupported AI claim becomes `rejected` and cannot populate a model input. Preserve one case where the AI output is challenged/corrected in `docs/validation-and-ai-use.md`.

## Proposed evaluation of the system itself

At first working run, the system recommendation should be **defer for decision use** unless all repaired primary-source inputs and original-mandate evidence are available. The action recommendation should be **retain the existing core-process pilot posture and do not add MCD** until the corporate eligibility and implementation gates pass. This is an honest decision state, not a failed capstone: it directly reflects evidence limits and reversal triggers.

Reversal triggers include a supported valuation margin of safety, refreshed current filings/market data, validated WACC and diluted shares, documented MCD return/liquidity/issuer data, approved satellite universe, and resolution of the Meridian loss definition plus payout/liquidity/turnover checks.

## Unresolved questions requiring user/committee direction

1. Is a direct MCD satellite permitted as a **sandbox only**, or has the Meridian committee authorized expansion beyond the Project 2 four-ETF model universe for an eventual implementation recommendation?
2. What exact margin-of-safety rule, valuation confidence standard, and maximum satellite size should control `MCD_eligible`? The 8% issuer cap is an upper constraint, not a recommendation.
3. What is the exact definition, measurement basis, and breach response for the mandate's 10% calendar-year loss provision?
4. What current/as-of date should govern the capstone, and which primary sources may be archived in `Capstone/data/raw/`? No data has been refreshed during this audit.
5. What is the portfolio NAV/current holdings baseline for translating $750,000 quarterly payouts, reserve coverage, and turnover into testable constraints?
6. Will Purdue GenAI Studio API credentials/access be available, or should the project plan for the assignment's documented manual AI protocol?

## Audit boundary

This document is planning evidence, not a completed validation record. All previously reported figures are attributed to the existing project files and require re-source/re-test before being used in the capstone. No Git commit was made.
