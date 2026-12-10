# Financial Robustness Analysis

I tested analyst-defined stresses around the corrected October 29, 2026 valuation. These are sensitivities, not probability forecasts and not changes to the frozen baseline.

## Corporate decision boundary

- Conservative value: $233.56 per share.
- Current market price: $257.38 per share.
- 20% MOS maximum eligible price: $186.85, a -27.40% change from the current price.
- Required conservative value at the current price: $321.72, a 37.75% increase.

| Sensitivity | Discount rate | Conservative value | MOS | TV contribution | Valuation screen | Evidence gate | Permitted MCD |
|---|---:|---:|---:|---:|---|---|---:|
| Baseline | 6.0583% | $233.56 | -10.20% | 85.59% | Fail | provisional_with_blockers | 0% |
| WACC +50 bp | 6.5583% | $201.80 | -27.54% | 83.99% | Fail | provisional_with_blockers | 0% |
| WACC -50 bp | 5.5583% | $274.26 | 6.15% | 87.22% | Fail | provisional_with_blockers | 0% |
| Terminal growth 1.5% | 6.0583% | $205.48 | -25.26% | 84.03% | Fail | provisional_with_blockers | 0% |
| Operating margin 44% | 6.0583% | $225.88 | -13.95% | 85.60% | Fail | provisional_with_blockers | 0% |
| Revenue growth -100 bp | 6.0583% | $217.91 | -18.11% | 85.36% | Fail | provisional_with_blockers | 0% |
| Stub FCFF estimate 50/63 | 6.0583% | $233.19 | -10.37% | 85.70% | Fail | provisional_with_blockers | 0% |
| Stub FCFF estimate 76/63 | 6.0583% | $233.93 | -10.02% | 85.48% | Fail | provisional_with_blockers | 0% |
| Debt fair value +$50M | 6.0577% | $233.54 | -10.21% | 85.59% | Fail | provisional_with_blockers | 0% |
| PP&E depreciation -$50M | 6.0583% | $231.79 | -11.04% | 85.59% | Fail | provisional_with_blockers | 0% |
| Shares +2% | 6.0682% | $228.29 | -12.74% | 85.55% | Fail | provisional_with_blockers | 0% |
| All cash treated as excess | 6.0583% | $234.72 | -9.65% | 85.59% | Fail | provisional_with_blockers | 0% |
| Combined adverse | 7.0676% | $136.77 | -88.19% | 80.81% | Fail | provisional_with_blockers | 0% |

The WACC cases are direct discount-rate sensitivities. They hold CAPM inputs and capital weights constant, so the displayed 50 bp and 100 bp shocks equal the discount-rate movements used in valuation. The remaining-FY2026 cases vary only the valued stub FCFF estimate; their October 29 valuation date and all discount periods remain unchanged.

## Sensitivity correction record

| Case | Earlier indirect CAPM-input result | Corrected direct discount-rate result |
|---|---:|---:|
| WACC +50 bp | $206.81 per share at an approximately 41.31 bp WACC increase | $201.80 per share at an exact 50 bp WACC increase |
| WACC -50 bp | $266.38 per share at an approximately 41.31 bp WACC decrease | $274.26 per share at an exact 50 bp WACC decrease |

## Portfolio robustness

| Window | Return headroom | Reserve headroom | Cost break-even | Volatility |
|---|---:|---:|---:|---:|
| base | 0.41% | 57.00% | 41.5 bp | 6.04% |
| stress | 0.25% | 82.00% | 24.8 bp | 1.79% |

The base-to-stress allocation movement is 25%; the inclusive 25% model threshold is triggered. The actual MCD allocation remains 0%.

## Current recommendation

- Financial action: defer MCD satellite.
- System recommendation: revise.
- Research can continue, but no implementation is authorized because the corporate and mandate gates remain blocked.
