# Locked Changed-Input Record — LCT-2026-12-09-MCD-MARKET-PRICE-180

**Status:** Prepared and committed before execution; do not edit the prediction after the prediction commit.  
**Prepared (UTC):** 2026-12-09T07:59:17.1481393Z  
**Historical decision cutoff:** 2026-10-29  
**Test type:** Hypothetical counterfactual sensitivity, not a replacement for the observed historical closing price.

## Purpose and selected input

This is Meridian's required end-to-end cross-component test. It asks whether a sufficiently lower MCD market price can improve the valuation margin of safety **without** bypassing the separate evidence and mandate gates that control the permitted portfolio allocation.

| Field | Locked value |
|---|---|
| Input | `HistoricalInputs.market_price_2026_10_29` |
| Original value | $257.38 per MCD share (unadjusted closing price, observed historical input) |
| Changed value | $180.00 per MCD share (hypothetical sensitivity) |
| Units | U.S. dollars per share |
| Financial justification | $180 is below the approximately $182.45 price implied by a 20% margin of safety against the $228.07 baseline conservative value. It is therefore a nontrivial threshold-crossing stress, while remaining a price-only counterfactual. |
| Exclusions | No AI operating-margin adjustment; no new source evidence; no new price/return observations; no change to the completed-month portfolio estimates or transaction-cost treatment. |

The chosen input is material because the engine uses market price both in market-value capital-structure weights for WACC and in the valuation margin-of-safety gate. Its effects therefore flow corporate valuation → corporate eligibility → deterministic integration gate → permitted MCD allocation and both committee recommendations.

## Committed baseline

The baseline snapshot is [`../output/locked-changed-input-baseline-2026-12-09.json`](../output/locked-changed-input-baseline-2026-12-09.json), copied only from previously executed research outputs.

| Baseline output | Value |
|---|---:|
| MCD market price | $257.38/share |
| WACC | 6.0583% |
| Conservative intrinsic value | $228.07/share |
| Margin of safety | -12.85% |
| Corporate eligibility | Insufficient evidence |
| Permitted MCD allocation | 0.00% |
| Financial action | Defer MCD satellite |
| System recommendation | Revise |
| Base core expected return / volatility | 6.91% / 6.04% |
| Stress core expected return / volatility | 6.75% / 1.79% |

The baseline corporate evidence remains provisional: the fully diluted cutoff share count, forward marginal debt cost, cutoff debt fair value, and bridge scope have not been verified. The investment mandate evidence also remains incomplete.

## Pre-run prediction (locked)

This prediction was recorded before running the script. It is **AI-assisted preparation under the instructor-authorized capstone workflow**; the actual locked execution does not call a generative-AI model. The student remains responsible for this prediction and the decision.

1. Reducing the hypothetical market price from $257.38 to $180.00 will lower market capitalization and its WACC equity weight. Because the CAPM cost of equity (6.6680%) is above the after-tax debt-cost proxy (3.1590%), WACC should fall by roughly 15–25 bp, to approximately **5.8%–5.9%**.
2. The lower WACC should increase the conservative FCFF value by roughly **$2–$12/share**, placing conservative intrinsic value in a pre-committed **$230–$240/share** range. FCFF forecast rows are expected to be unchanged because the price-only input does not alter operating drivers.
3. The combination of a lower denominator price and modestly higher intrinsic value should turn margin of safety positive and clear the proposed 20% threshold, estimated at approximately **22%–25%**. This is an estimate, not a calculated result.
4. Corporate eligibility should remain **`insufficient_evidence`** despite the valuation-margin improvement, because the test does not resolve any of the four evidence blockers.
5. The integration layer should still force the actual permitted MCD allocation to **exactly 0.00%**. The hypothetical satellite return/volatility tables should be unchanged because they use completed-month adjusted returns and covariance, not DCF upside or the market-price input.
6. The financial action should remain **defer MCD satellite**, and the system recommendation should remain **revise**, because the corporate evidence and mandate blockers persist.

## Pass/fail criteria

The run passes only if every criterion below is satisfied. A failed prediction is evidence, not a reason to revise this pre-run record.

| Criterion | Pass condition |
|---|---|
| Input traceability | Output records exactly $180.00/share for the named input. |
| WACC direction | WACC is below the 6.0583% committed baseline. |
| Valuation magnitude | Conservative intrinsic value is within $230.00–$240.00/share. |
| Valuation gate | Intrinsic-value-relative margin of safety is at least 20.00%. |
| Evidence gate | Eligibility remains `insufficient_evidence`. |
| Integration gate | Actual permitted MCD allocation is exactly 0.00%. |
| Financial recommendation | Action remains `defer MCD satellite`. |
| System recommendation | Status remains `revise`. |

## Frozen execution instructions

**Script:** [`../src/locked_changed_input_market_price.py`](../src/locked_changed_input_market_price.py)  
**Execution command (do not run until review approval):**

```powershell
python Capstone/src/locked_changed_input_market_price.py --execute-locked --confirmation MCD_MARKET_PRICE_180
```

The command writes only `Capstone/output/locked-changed-input-result-2026-12-09.json`. The script will refuse to run without both explicit execution flags. It recalculates the corporate FCFF output from the price-only counterfactual, then feeds that actual structured corporate output and unchanged completed-month investment data into the integration layer.

### Model assumptions held constant

- Historical cutoff: 2026-10-29; original observed price remains $257.38/share in the ordinary baseline.
- FCFF operating assumptions, debt/cash bridge, share-count proxy, CAPM inputs, tax rate, and evidence status.
- Four-ETF core, 60-month and trailing-36-month completed-month price data, MCD historical adjusted returns/covariance, 0 bp base transaction-cost overlay, and 8% issuer concentration rule.
- Corporate evidence blockers and incomplete mandate evidence; neither AI approval nor the changed price can override them.

## Required post-run completion (intentionally blank before execution)

After authorized execution, append—not replace—the actual outputs, each criterion's result, divergence diagnosis if any, the execution timestamp, and the execution commit hash. Do not alter the prediction above.
