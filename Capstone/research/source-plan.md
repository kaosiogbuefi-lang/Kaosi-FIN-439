# Financial Input Source and Verification Plan

## Ledger conventions

`input-ledger.csv` distinguishes **historical** values copied from prior coursework, **unverified** values whose source-to-input link has not been independently checked for the capstone, **missing** data, and **proposed** research assumptions. A historical value is not a capstone-verified value merely because it is present in prior code or documentation.

## Proposed financial conventions (pending approval and evidence)

### Decision as-of date — propose 2026-10-29

Use **2026-10-29** as the initial capstone decision cutoff because Project 2 identifies an ALFRED DGS10 vintage available on that date. This is a planning convention, not evidence that every needed input exists as of that date. All market prices, share data, WACC components, financial-statement periods, and completed monthly portfolio observations must be no later than the cutoff and carry their own observation date. If a required source cannot be aligned, the system should return `insufficient_evidence`, rather than mix the prior 2026-09-23 MCD price with later inputs silently.

### WACC methodology — propose a documented market-value FCFF WACC

For an enterprise-value FCFF DCF, calculate a single dated WACC as:

`E / (D + E) × cost of equity + D / (D + E) × pre-tax cost of debt × (1 − normalized tax rate)`.

- **E:** common-date market price times one common fully diluted share count.
- **D:** interest-bearing debt defined from the latest permitted filing; state whether lease liabilities and short-term borrowings are included.
- **Cost of equity:** CAPM using a dated risk-free rate, a documented beta source/lookback convention, and a dated, disclosed equity-risk-premium convention.
- **Cost of debt:** a clearly defined, dated marginal borrowing-rate proxy or a documented interest-expense/average-debt proxy; do not call the latter a market yield.
- **Tax rate:** a documented normalized cash/effective tax convention used consistently in NOPAT and the after-tax debt adjustment; show sensitivity rather than imply precision.

This repairs the prior engine's unsupported 8.0% cost of equity and 1,548/39,973 debt-rate shortcut without assigning new values before sources are reviewed.

### Share-count convention — propose fully diluted shares outstanding at the decision date

Use one **fully diluted shares outstanding as of the decision date** convention in both market capitalization for WACC and the per-share equity-value denominator. Start with the latest filed shares outstanding as of a stated date, add incremental dilution from options/awards using an explicitly documented treasury-stock or filing-supported method, and reconcile it to the latest diluted-EPS weighted-average count as a reasonableness check. Do not use a period-average diluted EPS count as the valuation-date share count without an explicit reconciliation.

The old 712.3 million value remains historical/unverified until this reconciliation exists.

### Margin of safety — propose 20% against conservative per-share intrinsic value

Define margin of safety as:

`(conservative intrinsic value per share − common-date market price per share) / conservative intrinsic value per share`.

For the initial research gate, conservative intrinsic value should be the low/defensive FCFF scenario defined in a sourced scenario table, not an average of incomparable valuation methods. The proposed gate is **MOS >= 20%**. It must be displayed as a research assumption and tested at alternative thresholds; it is neither a Meridian mandate rule nor an automatic purchase instruction.

## Primary-source plan by input group

| Input group | Primary source to obtain/retain | Verification method | Current disposition |
|---|---|---|---|
| MCD historical financial statements, debt, cash, shares, stock compensation | MCD annual Form 10-K and latest Form 10-Q filed on/before the approved cutoff; SEC filing HTML/XBRL locators | Tie every ledger value to filing line/table, units, period, and definition; reconcile balance sheet; preserve source card | Prior projects cite 2025 10-K and Q2 2026 10-Q, but mappings are not retained in the engine |
| MCD market close and return history | Permitted point-in-time market-data source with date/time/adjusted-close conventions; preserve raw response/metadata | Confirm date, split/dividend handling, ticker, units, and alignment with cutoff; do not use an undated screenshot | Missing capstone evidence; prior $238.32 is historical only |
| WACC components | Treasury/risk-free source, beta source with lookback, ERP methodology source, filing debt/interest data, tax-rate support | Record source, observation date, convention, calculation, and sensitivity; independently recompute WACC | Missing / unsupported in Project 1 |
| MCD operating drivers | Primary filing/earnings release/management guidance excerpts on revenue, units, margins, capex and capital allocation | Human source card identifies claim, period, units, and allowed driver; calculations preserve provenance | Existing forecast constants are analyst assumptions only |
| AI scenario input | Supplied/archived primary excerpt plus AI prompt/output trace | Validate JSON/schema, excerpt quote, locator, period, unit and driver mapping; human accepts/modifies/rejects; run scenario-flow test | Missing; no in-app AI component exists in prior work |
| BIL/IEF/LQD/VT completed monthly prices | Permitted raw historical-price downloads with retrieval metadata through the cutoff | Validate ticker set, chronological consecutive completed observations, positivity, adjusted-price definition, and checksum; exclude incomplete current month | Prior source has a partial 2026-10 row and no archived raw response |
| MCD satellite covariance/returns | Same compatible price-data methodology as core funds | Common frequency/return definition/window; validate alignment and correlation/covariance properties | Missing |
| DGS10 monitor | ALFRED vintage response available by cutoff, retained as raw evidence | Match observation date/value/vintage and record availability date | Prior project embeds 4.99% for 2026-10-27 available 2026-10-29, but retained response is absent |
| Meridian current holdings, NAV, payouts, existing MCD exposure | Committee/CIO-approved records | Calculate reserve dollars/coverage, turnover and issuer aggregation; document access constraints | Missing; blocks implementation approval |
| Fund liquidity/derivatives/issuer look-through | Official fund prospectus/fact sheet/holdings disclosures at applicable dates | Verify five-day liquidity, instrument/derivatives status, and relevant issuer exposure | Missing in Project 2 |
| Mandate loss provision and satellite authority | Written CIO/committee clarification | Record exact measure, period, breach response, and authority for sandbox/implementation | Missing; cannot be inferred |

## Ten highest-priority research or independent-verification items

1. **MCD fully diluted shares outstanding at the decision date** — it controls both market capitalization/WACC and per-share value.
2. **MCD WACC components and conventions** — risk-free rate, beta, ERP, debt definition/cost, tax rate, and capital structure must replace unsupported prior inputs.
3. **Common-date MCD market price** — required for WACC equity value and the margin-of-safety gate.
4. **MCD historical debt, cash, and bridge definitions** — avoid an unsupported or double-counted enterprise-to-equity bridge.
5. **Sourced MCD operating-driver evidence** — growth, margins, capex, working capital, debt policy, and capital allocation need explicit source/rationale cards.
6. **Completed BIL/IEF/LQD/VT monthly price history** — the old final October observation is known partial and cannot support a current decision.
7. **Compatible completed MCD return history and covariance** — the satellite branch cannot calculate feasibility without it.
8. **Meridian current NAV, current holdings, and existing MCD exposure** — necessary for payout coverage, turnover, and the 8% issuer aggregation.
9. **CIO definition and breach response for the 10% calendar-year loss provision** — unresolved mandate constraint prevents implementation approval.
10. **Committee authority plus liquidity/instrument evidence for a direct MCD satellite** — establishes whether sandbox results can ever become an implementation recommendation and whether 90% five-day liquidity/no-derivatives restrictions can be assessed.

## Verification order

Resolve decision date and authority first; then source corporate financials/market data and WACC/share conventions; then obtain completed core/satellite price data; finally resolve mandate/holdings/liquidity inputs. Until then, the planned application should show evidence gaps and block a positive satellite implementation conclusion.

