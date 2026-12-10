# Meridian Validation and AI-Use Record

## Purpose and ownership

I used ChatGPT and Codex to organize requirements, repair and test the Python
application, document evidence, and prepare submission materials. I used
Purdue GenAI Studio to review an archived McDonald's disclosure for a narrow
FCFF operating-assumption scenario. I remain responsible for the analysis,
assumptions, validation judgments, and financial decision. This is educational
research, not investment advice or authorization to trade.

## 1. Data integrity and traceability

The historical decision cutoff is **October 29, 2026**. The corporate model
uses the retained 2025 Form 10-K and Q2 2026 Form 10-Q, both available before
the cutoff, plus archived market and economic evidence. The input ledger is
[`research/input-ledger.csv`](../research/input-ledger.csv), with source
locators, units, observation dates, transformations, and verification status.

Material inputs include FY2025 revenue of $26,885 million, operating income of
$12,393 million, net PP&E of $28,241 million, and approximately $1,600 million
of PP&E depreciation. June 30, 2026 cash is $822 million, debt fair value is
approximately $38,300 million, and the point-in-time share proxy is 707.641531
million. These are reported or derived historical inputs, but the June values
are stale relative to October 29 and the PP&E and debt figures retain their
reported rounding precision.

The valuation uses the unadjusted October 29 MCD close of $257.38. The archived
provider value was 257.3800048828125 and was rounded to cents. Adjusted prices
are used only for returns. The aligned market dataset contains 61 completed
month-end observations from September 2021 through September 2026 and 60
monthly returns for BIL, IEF, LQD, VT, MCD, and SPY. October 2026 is excluded.
SPY is used for beta estimation, not as a Meridian investment sleeve.

The 10-year Treasury proxy is 5.05% for the latest retained observation at or
before the cutoff. The proposed ERP is 3.70%, supported by the retained October
8 Damodaran evidence. Beta is reproduced from monthly MCD and SPY returns.
Historical adjusted prices can be revised retrospectively, and provider
redistribution terms were not retained as permissions. The source-publication
review therefore distinguishes exact reproduction from reconstruction and does
not claim unrestricted redistribution rights.

Supporting evidence includes the [source-integrity audit](../research/source-integrity-audit.md), [corporate source cards](../research/corporate-source-cards.md), [source publication review](../research/source-publication-review.md), and [frozen baseline](../output/frozen-financial-baseline.json).

## 2. Financial and technical validation

The repaired FCFF engine calculates WACC from CAPM and market-value capital
weights rather than hard-coding the prior value. It retains the five-year FCFF
forecast, enterprise-to-equity bridge, reverse DCF, sensitivity analysis,
terminal-growth validation, and known-answer checks. Direct WACC sensitivities
move the discount rate by exactly plus or minus 50 basis points, while the
combined adverse case uses plus 100 basis points. The corrected timing uses a
63/365 FY2026 remaining-period estimate followed by full fiscal-year periods.

The portfolio engine tests annualized returns, sample volatility, covariance
symmetry, allocation reconciliation, transaction-cost overlays of 0, 10, 25,
and 50 basis points, infeasible allocations, and distinct 60-month and trailing
36-month windows. The same candidate satellite allocation must pass both
windows to be jointly feasible. Base and stress weights move by exactly 25
percentage points, so the inclusive stability stop is triggered. The proposed
25 basis-point return buffer is an analyst research control, not an original
mandate requirement.

Two existing known-answer checks illustrate the engine-level validation. The
corporate synthetic DCF answer reproduced **27.4974** per share, and the
investment engine reproduced BIL's annualized return of **3.594271%** from the
retained completed-month prices. These are deterministic development fixtures,
not forecasts or independent market validation.

The base portfolio is 60% BIL and 40% VT, with modeled return 6.91% and
volatility 6.04%. Stress is 85% BIL and 15% VT, with return 6.75% and volatility
1.79%. The 40% LQD and 60% VT benchmark is 6.81% return and 12.29% volatility
in the base window. In the trailing 36-month stress window it is 14.09% return
and 9.45% volatility.

The executed cross-component contradiction test passed: an evidence-failed
corporate output forced the integrated permitted MCD allocation to exactly
0.00%. This establishes that the evidence gate is load-bearing. It does not
establish that the unresolved corporate or mandate inputs are decision-grade.

The [final runtime transcript](../output/runtime-test-results-final-2026-12-10.txt)
reports **53 tests passed, zero failures,
errors, or skips, in 8.586 seconds**. It includes six Streamlit navigation-page
smoke tests and synthetic pending, rejected, corrected, and approved AI-review
states without a live API request. The relevant locked-test development checks
were 13 corporate and related integration tests plus 14 investment and
integration tests, for **27 passed and zero failed**. These tests establish
implemented behavior and reproducibility from retained files. They do not prove
future market returns, resolve missing mandate evidence, or convert analyst
assumptions into reported facts.

## 3. December 10 locked changed-input record

The immutable prediction is [`locked-changed-input-prediction-2026-12-10.md`](locked-changed-input-prediction-2026-12-10.md), committed before execution in GitHub commit [`41e3a21a2b4e9a31ce3ed0163335d67ec8adb5e5`](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/commit/41e3a21a2b4e9a31ce3ed0163335d67ec8adb5e5).

The changed input was `ValuationInputs.risk_free_rate`, from **5.05%** to a
hypothetical **4.50%**, expressed as a decimal annual rate. The test executed
on December 10, 2026 at 17:29:08 UTC. The corporate FCFF engine was run for
baseline and changed inputs. The completed-month investment output was held
constant because portfolio returns and covariance do not consume the corporate
risk-free rate, and the actual integration function was run for both outputs.

| Output | Baseline | Changed input | Actual change |
|---|---:|---:|---:|
| Cost of equity | 6.6680% | 6.1180% | -55.000 bp |
| WACC | 6.0583% | 5.6039% | -45.444 bp |
| Conservative value/share | $233.5619 | $270.0797 | +$36.5179 |
| Margin of safety | -10.1978% | 4.7022% | +14.9000 pp |
| Eligibility | insufficient_evidence | insufficient_evidence | Unchanged |
| Permitted MCD allocation | 0.00% | 0.00% | Unchanged |
| Financial action | Defer MCD satellite | Defer MCD satellite | Unchanged |
| System recommendation | Revise | Revise | Unchanged |

The prediction expected a WACC near 5.60%, value between $265 and $280,
improved but sub-20% margin of safety, zero allocation, and unchanged
recommendations. The prediction was supported. The complete [human-readable
record](locked-changed-input-record-2026-12-10.md), [execution script](../src/locked_changed_input_risk_free_rate.py), and [machine-readable result](../output/locked-changed-input-result-2026-12-10.json) preserve the evidence.

## 4. AI use and validation

| Interaction | Evidence and disposition |
|---|---|
| Purdue GenAI Studio, `gpt-oss:120b`, December 8, 2026 20:14:41 UTC, OpenAI-compatible Purdue endpoint | The prompt supplied only the archived Q2 filing excerpt and required structured JSON. The model proposed 46% from a 45% conservative margin. The citation existed, but the validator rejected the response because numeric fields were strings and units were `percent` rather than `percent_of_revenue`. It was rejected and not applied. |
| Purdue GenAI Studio, `gpt-oss:120b`, December 8, 2026 21:43:41 UTC, same endpoint | The corrective prompt required numeric fields, correct units, separate directly supported facts, and a year-one-only analyst scenario. The response proposed 44% and passed deterministic schema, source, cutoff, excerpt, unit, and bound checks. Technical validation did not establish that qualitative mid-to-high-40% guidance supports an exact 44% forecast. It was therefore not accepted as filing-supported; 44% was retained separately as an analyst-defined downside stress. |
| ChatGPT and Codex | Used for requirements interpretation, code repair, test organization, source documentation, interface work, and memo drafting. The available project records do not identify a ChatGPT model version or Codex model name, so I do not claim one. |

The exact prompts, raw responses, model identifiers, timestamps, validation
results, and pending human dispositions are preserved in the [initial record](../output/ai-actual-interaction-2026-12-08.json) and [corrective record](../output/ai-corrective-interaction-2026-12-08.json). The [December 9 correction evidence](../output/ai-proposal-review-and-correction-2026-12-09.md) summarizes the rejected filing interpretation and selected analyst stress. The AI workflow is implemented in [`src/ai/workflow.py`](../src/ai/workflow.py), especially `validate_ai_finding`, `human_review`, and `run_approved_ai_scenario`. A validated and explicitly approved scenario would call `run_corporate_valuation` through the separate AI scenario path and then rerun integration. The guards prevent AI from changing WACC, market price, evidence status, portfolio constraints, issuer limits, or mandate restrictions. No finding is automatically approved.

### Independent Google Gemini comparison

Google Gemini was accessed December 10, 2026 and given the same archived
McDonald's Q2 2026 operating-margin disclosure. The specific model version was
not recorded. The supplied conversation does not preserve the exact comparison
prompt text separately, so I do not reconstruct it. The response was:

> Based solely on the provided Q2 2026 Form 10-Q excerpt, the reported fact is limited to management’s qualitative expectation that the 2026 operating margin percent will be in the "mid-to-high 40% range." All specific point estimates—such as 44%, 45%, or 46%—are analyst assumptions, not reported figures.
>
> ### 1. Does the disclosure justify changing the operating margin to exactly 46%?
>
> No. The excerpt provides a qualitative band ("mid-to-high 40% range") rather than a point estimate or midpoint. Adjusting the model to exactly 46% introduces an unsupported analyst assumption of precision that is not stated in the filing. Furthermore, increasing the margin from 45% to 46% would make the valuation less conservative without specific quantitative backing from the text.
>
> ### 2. Does it support exactly 44% as a management-backed forecast?
>
> No. While 44% falls numerically within the broad 40%–49% decade, management did not provide 44% as a point forecast, nor did they define the exact numerical boundaries of "mid-to-high." Treating 44% as a "management-backed forecast" misattributes a specific analyst assumption to management.
>
> ### 3. How to incorporate this qualitative guidance into a conservative valuation
>
> To maintain analytical rigor while keeping reported facts distinct from modeling assumptions:
>
> * **Retain or bound the point estimate as an explicit assumption:** Keep the 45% operating margin (or select a lower bound within what you reasonably define as the lower end of "mid-to-high 40s," such as 45%–46%) and document it explicitly as an *analyst assumption* situated at the conservative end of management's qualitative range.
> * **Run sensitivity analysis:** Because the filing provides a range rather than a single figure, evaluate how your Free Cash Flow to the Firm (FCFF) output changes across a plausible spectrum of that qualitative band (e.g., testing 45% as a conservative base case against 47% or 48% as upside cases) rather than relying on a single point estimate.
> * **Check for definitional alignment:** Ensure your FCFF model's definition of operating margin (such as GAAP operating income divided by total revenue versus an adjusted metric) aligns with how management defines "operating margin percent" in the filing, without assuming unstated adjustments.

This comparison supports rejecting both the original unsupported 46% interpretation
and the corrective unsupported interpretation of 44% as management-backed. It is
consistent with retaining 44% only as an analyst-defined downside stress, with
later forecast years unchanged.

## 5. Reflection and limitations

AI helped structure a useful filing review and exposed schema and unit errors
that deterministic validation caught. Its weakness was financial interpretation:
an exact number was inferred from qualitative guidance. Citation matching was
necessary but not sufficient, so I kept human review and scenario separation.
The Google Gemini comparison provides an independent AI perspective supporting
the rejection of unsupported point estimates and the analyst-only treatment of
the 44% downside stress.

The pinned runtime is Python 3.14.10 with Streamlit 1.66.0, pandas 3.0.6, and
NumPy 2.5.4. The final run was manually executed in the working VS Code
terminal, not independently by Codex. The frozen baseline and SHA-256 manifest
are preserved in `output/`. Portable setup and launch commands are in the
[README](../README.md). Clean-user reproduction has not been demonstrated.

The recommendation remains research only because diluted shares, forward debt
cost, cutoff debt value, bridge scope, issuer look-through, NAV, holdings,
liquidity, turnover, transaction costs, original mandate terms, and source
redistribution permissions remain unresolved. These limitations appropriately
keep MCD at 0.00% and the system status at revise.
