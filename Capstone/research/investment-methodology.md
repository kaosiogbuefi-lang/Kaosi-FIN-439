# Investment Component Methodology

## Attribution and data boundary

The Capstone investment component adapts Project 2's long-only grid search, reserve constraint, completed-month estimation, stress-window comparison, and benchmark logic. It uses `data/processed/monthly-adjusted-prices-2021-09_to_2026-09.csv`: 61 Yahoo adjusted-close observations and 60 monthly returns through September 2026. October 2026 is excluded.

## Estimation method

- Annualized expected return = arithmetic mean monthly simple return × 12.
- Annualized volatility = sample monthly standard deviation × square root of 12.
- Annualized covariance = sample monthly covariance × 12.
- Base window uses all 60 returns. Stress window uses the trailing 36 returns.
- The simplified 6.5% annual return target is a Project 2 model control. It does **not** prove Meridian's original CPI + 4% net rolling-five-year objective.

The 60% VT / 40% LQD portfolio is a comparison benchmark. It is not assumed to satisfy the model's 3% BIL+IEF reserve rule.

## Costs and mandate limits

The executed base case uses a 0 bp cost overlay because all-in fund and trading costs are not independently verified, and adjusted-price returns can already reflect fund expenses. The output reports 0/10/25/50 bp illustrative overlays, each explicitly labelled as non-verified sensitivity rather than an implementation result.

The component calculates long-only/full-investment weights and the 3% BIL+IEF reserve condition. It cannot verify current NAV, holdings, fund look-through issuer exposure, liquidity/redemption terms, turnover, derivatives, payout schedule, or the undefined loss-policy rule. Those remain implementation blockers.

## MCD satellite research branch

MCD weights of 0%-5% are tested by reducing VT only. Historical adjusted MCD returns and covariance are used for portfolio statistics; DCF upside is never substituted for expected annual return. The 5% ceiling is a proposed research limit, not an original mandate rule.

The integration layer reads the actual corporate JSON output. A non-eligible or evidence-incomplete corporate result sets permitted MCD weight to exactly 0.0%. Conditional scenarios remain inspectable but cannot bypass the actual gate. The direct and known indirect MCD exposure must not exceed the 8% issuer cap; unknown look-through exposure blocks implementation approval.
