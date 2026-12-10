# Valuation Timing Reconciliation

## Finding

I found that the prior FCFF engine used FY2026 through FY2030 full-year cash flows and discounted them at annual periods 1 through 5 while comparing the output with the October 29, 2026 MCD close. That convention effectively placed the valuation before FY2026 cash flows, even though most FY2026 operating activity had already occurred by the decision date. It therefore mixed a late-2026 market price with an earlier annual cash-flow timeline.

The old model did not explicitly state a valuation date. Its first FY2026 cash flow at period 1 and terminal value at period 5 are consistent with a December 31, 2025 valuation-date convention, not October 29, 2026.

## Evidence available at the cutoff

The latest cutoff-compliant filing is McDonald's June 30, 2026 Form 10-Q, filed August 7, 2026. It reports H1 2026 revenue of $13.616B, operating income of $6.292B, operating cash flow of $5.222B, capital expenditures of $1.516B, and working-capital change of negative $0.215B. It also provides FY2026 capex guidance of $3.7B to $3.9B, a 21% to 23% tax outlook, and mid-to-high-40% operating-margin guidance.

Those interim facts demonstrate that cash flows through June 30 had already occurred. They do not provide a reported October 29 balance sheet, October year-to-date FCFF, Q3 results, or a disclosed Q4 FCFF forecast. I therefore do not use H1 cash flow as if it were a direct FCFF subtotal or invent an unreported October result.

## Selected convention

I retain October 29, 2026 as the decision date and use a remaining-calendar-year stub followed by full fiscal years:

| Cash-flow row | Cash-flow period | FCFF used in present value | Discount period from October 29, 2026 |
|---|---|---:|---:|
| FY2026 | October 30 to December 31, 2026 | Full-year FY2026 analyst FCFF × 63/365 | 63/365 = 0.172603 years |
| FY2027 | Full fiscal year | Full-year analyst FCFF | 1 + 63/365 = 1.172603 years |
| FY2028 | Full fiscal year | Full-year analyst FCFF | 2 + 63/365 = 2.172603 years |
| FY2029 | Full fiscal year | Full-year analyst FCFF | 3 + 63/365 = 3.172603 years |
| FY2030 | Full fiscal year | Full-year analyst FCFF | 4 + 63/365 = 4.172603 years |

For FY2026 only, I time-apportion the **full-year analyst FCFF estimate**. I preserve the full-year FY2026 operating and PP&E roll-forward internally so that the FY2027 depreciation base reflects the whole fiscal-year capex and depreciation assumptions. The first-row FCFF used in present value is only the remaining stub, not full-year FCFF.

This is the best-supported approach with the available information. A more granular quarterly model would require cutoff-compliant Q3 data and a supported Q4 operating and working-capital forecast that are not available in the retained evidence.

## Formulas

For each explicit row, with WACC `r`, annual FCFF `FCFF_y`, and `s = 63/365`:

```text
FY2026 FCFF valued = FCFF_2026 × s
PV(FY2026) = (FCFF_2026 × s) / (1 + r)^s
PV(FYy) = FCFF_y / (1 + r)^(s + y - 2026), for y = 2027 ... 2030
TV_2030 = FCFF_2030 × (1 + g) / (r - g)
PV(TV) = TV_2030 / (1 + r)^(s + 4)
EV = sum(PV explicit FCFF) + PV(TV)
Equity value = EV + excess cash + non-operating assets - debt fair value
```

The terminal value uses full FY2030 FCFF grown into FY2031. It is measured at December 31, 2030 and discounted for 4.172603 years, so it is now consistent with the same October 29 valuation date as the explicit cash flows. Reverse DCF and every WACC/terminal-growth sensitivity call the same timing-aware valuation function.

## Bridge, shares, and WACC

The correction does not make the June 30, 2026 balance-sheet and share data contemporaneous. I retain $822M cash, $38.3B debt fair value, and 707.641531M common shares as the latest filed pre-cutoff proxies. The bridge continues to treat all reported cash as required operating cash, excludes operating lease liabilities because lease cost remains in EBIT/FCFF, and adds no unverified non-operating assets. WACC remains 6.0583% because its inputs are unchanged.

These timing limitations remain decision blockers: the share count is not a fully diluted October 29 count, debt fair value is stale, the 4.05% debt cost is an accounting proxy rather than forward marginal borrowing cost, and the bridge scope remains incomplete.

## Effect on the AI-assisted analyst stress

The 45% to 44% FY2026 operating-margin case remains a separately labeled analyst downside stress. It is not converted into management guidance. The corrected engine applies the 44% margin to the full FY2026 forecast construction but values only 63/365 of its FY2026 FCFF effect as of October 29. Years 2027 through 2030 retain the 45% margin, exactly as in the earlier stress definition. The original Purdue interaction records and their timestamps are unchanged.

## Locked-test status

The pre-existing Locked Changed-Input Record remains unchanged. Its baseline and prediction reference the former annual-timing valuation. This timing correction is ordinary model remediation, not an execution of that test and not a replacement locked prediction.
