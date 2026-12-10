# Independent Audit Remediation

I reviewed the independent audit findings against the active Capstone implementation and corrected the substantiated issues without changing the October 29, 2026 headline baseline.

## Corrected mechanics

| Finding | Correction | Result |
|---|---|---|
| WACC sensitivity moved the risk-free rate | Direct discount-rate overrides now apply exactly +50 bp, -50 bp, and +100 bp while CAPM inputs and capital weights remain constant. | The WACC labels now equal the actual rate used by the DCF. |
| Stub sensitivity changed calendar timing | The valuation date and five discount periods remain at 63/365, 1+63/365 through 4+63/365. Only the valued FY2026 stub FCFF changes. | 50/63 and 76/63 are illustrative cash-flow-estimate cases, not alternate dates. |
| Market-price source was disconnected | The primary default valuation selects archived Yahoo `quote.close` for October 29, excludes later rows, and rounds 257.3800048828125 to $257.38. | The source evidence and valuation input are reconciled offline. |
| Debt-cost precision was unclear | The ledger and WACC reconciliation now distinguish the approximately 4.0533% arithmetic proxy from the engine's rounded 4.05% input. | It remains an accounting-based proxy, not a forward marginal borrowing cost. |
| Robustness decisions were assigned locally | Each corporate sensitivity now flows through the corporate valuation output and `integrate_corporate_and_investment`. | Current gates still produce 0.00% MCD, defer, and revise; a synthetic eligible fixture confirms the result is not predetermined. |
| Practical buffer scan stopped at 19% | The scan now evaluates the full 0% through 100% one-point blend domain. | The current 25 bp-buffer range remains 0% through 7%; joint feasibility remains 0% through 19%. |

## Sensitivity comparison

| Case | Earlier result | Corrected result | Reason for change |
|---|---:|---:|---|
| WACC +50 bp | $206.81, using an approximately 41.31 bp WACC increase | $201.80, using an exact 50 bp WACC increase | The former case changed a CAPM input rather than WACC directly. |
| WACC -50 bp | $266.38, using an approximately 41.31 bp WACC decrease | $274.26, using an exact 50 bp WACC decrease | Same correction. |
| 50/365 stub case | $233.80, with altered timing periods | $233.19, with baseline timing periods fixed | The new case isolates remaining-FY2026 FCFF estimation uncertainty. |
| 76/365 stub case | $233.33, with altered timing periods | $233.93, with baseline timing periods fixed | The new case isolates remaining-FY2026 FCFF estimation uncertainty. |

## Baseline conclusion

The headline baseline remains unchanged: 6.0583% WACC, $303.06 base value, $233.56 conservative value, $329.42 optimistic value, -10.20% conservative MOS, 60% BIL and 40% VT base allocation, 85% BIL and 15% VT stress allocation, 0.00% permitted MCD, defer MCD satellite, and revise.

I take responsibility for keeping the current analysis separate from preserved historical records. The original Purdue interaction records and the superseded locked prediction remain unchanged. The locked prediction is historical evidence tied to the earlier baseline, not validation of this corrected baseline.
