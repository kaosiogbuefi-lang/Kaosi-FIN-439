# Valuation Timing Correction

I corrected the FCFF valuation date from an implicit December 31, 2025-style annual convention to an October 29, 2026 convention. This change does not add new information or alter the operating, WACC, bridge, portfolio, evidence, or mandate assumptions.

## Convention

The first cash flow is the remaining 63-day FY2026 stub, from October 30 through December 31, 2026. It is 0.172603 of the full-year FY2026 analyst FCFF estimate and is discounted for the same 0.172603 years. FY2027 through FY2030 are full fiscal-year FCFF forecasts discounted at 1.172603, 2.172603, 3.172603, and 4.172603 years, respectively. Terminal value is measured at December 31, 2030 and discounted for 4.172603 years.

The June 30 cash, debt fair-value, and common-share figures remain the latest filed pre-cutoff proxies. I have not represented them as October 29 facts. The latest filing provides H1 results but not a reported October 29 operating position or a disclosed Q4 FCFF forecast, so the FY2026 stub is a disclosed analyst time apportionment rather than an observed interim cash flow.

## Before and after

| Measure | Previous annual-timing baseline | Corrected October 29 convention | Why it changed or remained unchanged |
|---|---:|---:|---|
| Forecast periods | FY2026-FY2030 full-year FCFF | FY2026 remaining stub plus FY2027-FY2030 full years | Cash flows before October 29 are excluded from value. |
| Discounting exponents | 1.000000 to 5.000000 | 0.172603 to 4.172603 | Each payment is discounted from October 29 to its fiscal year-end. |
| Conservative explicit PV | $33,733.4M | $29,345.2M | The first row includes only the remaining FY2026 cash flow, while later rows have shorter discount periods. |
| Conservative terminal PV | $165,956.6M | $174,232.9M | Terminal cash flow is still based on full FY2030 FCFF, but is discounted from December 31, 2030 to October 29, 2026. |
| Terminal value / enterprise value | 83.11% | 85.59% | Timing changes the relative present values, not terminal-growth or WACC assumptions. |
| Conservative enterprise value | $199,689.9M | $203,578.1M | Result of the revised explicit and terminal present values. |
| Conservative equity value | $161,389.9M | $165,278.1M | The debt, cash, lease, and non-operating-asset bridge is unchanged. |
| Conservative value per share | $228.07 | $233.56 | Enterprise value changes; the June 30 common-share proxy is unchanged. |
| Base value per share | $294.74 | $303.06 | Same timing convention applied consistently. |
| Optimistic value per share | $320.29 | $329.42 | Same timing convention applied consistently. |
| Reverse DCF uniform growth shift | -2.10% | -2.48% | The target is unchanged, but the valuation function now discounts from October 29. |
| Margin of safety | -12.85% | -10.20% | The market price remains $257.38; intrinsic value changes under the corrected timing. |
| Corporate eligibility | insufficient_evidence | insufficient_evidence | Evidence blockers remain unresolved. |
| Permitted MCD allocation | 0.00% | 0.00% | The deterministic evidence gate remains binding. |
| Financial action | defer MCD satellite | defer MCD satellite | No change while the corporate gate blocks MCD. |
| System recommendation | revise | revise | No change while corporate and mandate evidence are incomplete. |

## AI-assisted analyst downside stress

The original Purdue interactions, raw responses, rejection record, and timestamps are preserved without change. The 45% to 44% first-year operating-margin case remains an analyst-defined downside stress, not management guidance or a filing-supported forecast. Under the corrected timing convention, only the remaining FY2026 portion of its full-year FCFF effect is valued as a stub; FY2027-FY2030 are unchanged by the year-one margin change.

| Measure | Previous stress output | Corrected stress output |
|---|---:|---:|
| FY2026 full-year FCFF | $7,195.7M | $7,195.7M |
| FY2026 remaining-stub FCFF | Not separately reported | $1,242.0M |
| Intrinsic value per share | $227.78 | $233.51 |
| Margin of safety | -13.00% | -10.22% |
| Corporate eligibility | insufficient_evidence | insufficient_evidence |
| Permitted MCD allocation | 0.00% | 0.00% |

## Preserved locked-test history

The existing Locked Changed-Input Record and its pre-run prediction remain unchanged. They reference the previous annual-timing financial baseline and must not be treated as a replacement prediction for this corrected baseline. No locked changed-input execution occurred in this correction.
