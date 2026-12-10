# Corporate Forecast Assumptions — MCD FCFF

## Boundary and attribution

This Capstone module adapts the five-year FCFF framework from Project 1 while preserving the prior project untouched. It uses only financial information published on or before the October 29, 2026 historical decision cutoff. All forecast items below are explicitly analyst scenarios unless described as historical facts or management guidance.

## Historical inputs and conventions

| Input | Treatment | Evidence |
|---|---|---|
| Revenue / operating income | FY2025 $26.885B / $12.393B, producing 46.1% reported operating margin | 2025 Form 10-K; the retained filing's internal signature date is 2026-02-24, although its filename has a conflicting 2026-02-20 label. |
| Depreciation | $1.600B PP&E depreciation ÷ $28.241B FY2025 net PP&E = 5.666% of beginning net PP&E | 2025 Form 10-K property-and-equipment disclosure. This replaces Project 1’s inconsistent use of total D&A ($2.199B) over net PP&E. |
| Capex | FY2026 management guidance is $3.7B-$3.9B | Q2 2026 Form 10-Q, filed 2026-08-07. |
| Tax | 22.0% midpoint of FY2026 21%-23% tax guidance | Q2 2026 Form 10-Q. It is a proposal for the forecast, not an observed future tax rate. |
| WACC | Calculated CAPM: risk-free rate + beta × ERP, market-value capital structure, and after-tax accounting debt-cost proxy | `research/wacc-reconciliation.md`; calculated in code, not stored as a hard-coded WACC. |

## Forecast scenarios

| Driver | Base | Conservative | Optimistic | Rationale |
|---|---|---|---|---|
| Revenue growth, FY2026–30 | 4.0%, 4.0%, 3.5%, 3.0%, 2.5% | 3.0%, 2.5%, 2.0%, 2.0%, 2.0% | 5.0%, 4.5%, 4.0%, 3.5%, 3.0% | Base retains Project 1’s explicit path as an analyst case. Conservative and optimistic cases change operating drivers rather than applying a terminal price haircut. |
| Operating margin | 46.1% | 45.0% | 47.0% | 46.1% is FY2025 reported operating margin; management’s FY2026 outlook is mid-to-high 40s. 45% reflects pressure within that stated range; 47% is the high-end scenario. |
| Capex, FY2026–30 ($M) | 3,800; 4,000; 3,900; 3,800; 3,700 | 3,900; 4,100; 4,000; 3,900; 3,800 | 3,700; 3,800; 3,700; 3,600; 3,500 | $3.8B base FY2026 is the guidance midpoint. Later years are analyst paths, deliberately shown as assumptions. |
| NWC investment as % of revenue change | 0.8% | 1.0% | 0.6% | Simplified analyst cash-investment convention retained from Project 1 and sensitivity-tested; it is not represented as a reported MCD metric. |
| Terminal growth | 2.5% | 2.0% | 2.5% | Long-run analyst assumptions subject to WACC/terminal-growth validity checks and sensitivity. |

## Enterprise-to-equity bridge policy

The FCFF forecast begins with EBIT including reported lease expense. Therefore operating lease liabilities are not deducted as debt in the bridge; doing both would double count lease economics. The bridge deducts only the June 30 debt fair-value proxy ($38.3B), treats all $822M reported cash as operating cash until an evidence-based excess-cash policy exists, and adds no non-operating assets because none have been verified.

This policy is financially consistent but incomplete. It is not a claim that MCD has no lease obligations or non-operating assets. It preserves the unresolved bridge scope as an evidence blocker rather than inventing values.

## Valuation-date timing convention

The valuation date is October 29, 2026, not the start of FY2026. The model therefore values only the remaining 63/365 of the FY2026 full-year analyst FCFF estimate, paid at December 31, 2026 and discounted for 63/365 years. FY2027-FY2030 remain full-year analyst FCFF estimates, discounted for 1.172603 through 4.172603 years. Terminal value uses full FY2030 FCFF grown into FY2031, measured at December 31, 2030, and discounted for 4.172603 years.

The June 30 Form 10-Q reports H1 operating and cash-flow facts but does not provide a reported October 29 operating position or a Q4 FCFF forecast. The FY2026 remaining-period FCFF is therefore a disclosed time-apportioned analyst estimate, not observed interim FCFF. Full-year FY2026 operating values remain in the PP&E roll-forward so FY2027 depreciation reflects the entire fiscal-year capex/depreciation assumption.

## Decision-use restrictions

The model labels 707.641531M shares, $38.3B debt fair value, 4.05% accounting debt cost, and the 22% tax midpoint as provisional. The output cannot become decision-grade until the share-dilution, forward-debt-cost, cutoff debt-value, and bridge-scope issues are independently resolved.
