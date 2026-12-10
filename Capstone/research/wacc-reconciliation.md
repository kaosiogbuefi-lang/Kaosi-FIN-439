# MCD WACC Reconciliation — Cutoff 2026-10-29

## Provisional result

The provisional FCFF WACC is **6.0583%** using the documented base inputs below. It repairs the prior unsupported 8.0% cost of equity and 7.05% WACC by making each component, date, and limitation explicit. It is not yet a final valuation-engine input: the share base is a stale point-in-time proxy and the debt cost is an accounting run-rate, not a forward marginal borrowing yield.

## Components

| Component | Value | Date / status | Source and calculation |
|---|---:|---|---|
| Risk-free proxy | 5.05% | 2026-10-28; cutoff-compatible | Archived FRED historical data, ALFRED DGS10 vintage dated 2026-10-29. The last populated observation is 5.05% on 2026-10-28; the archived October 29 vintage is the documented information set. |
| MCD historical beta | 0.4373 | 60 monthly returns through 2026-09 | `research/beta-calculation.md`; covariance of MCD monthly adjusted returns with SPY divided by SPY variance. |
| Implied ERP, base | 3.70% | Start of October 2026 | Damodaran October 2026 post: trailing-cash-yield implied ERP over the 10-year Treasury. Retained raw page: `data/raw/damodaran-blog-october-2026.html`. |
| Implied ERP, sensitivity | 4.20% | Alternative | Proposed sustainable-payout ERP sensitivity. It may be displayed only as a sensitivity until its underlying supporting record is retained. January 2026's 4.23% remains historical evidence, not the new base case. |
| Cost of equity | 6.6680% | Provisional | 5.05% + (0.4372999 × 3.70%). |
| Debt fair-value proxy | $38,300M | 2026-06-30; filed 2026-08-07 | Q2 2026 10-Q, Fair Value Measurements. Level 2, based on quoted market prices; latest retained pre-cutoff disclosure. |
| Market equity proxy | $182,132.777M | Price 2026-10-29; shares 2026-06-30 | $257.38 unadjusted MCD close × 707.641531M latest reported common shares. This is not a fully diluted 10/29 count. |
| Equity / debt weights | 82.6251% / 17.3749% | Mixed-date provisional | E ÷ (E+D) and D ÷ (E+D), using the preceding proxies. |
| Accounting pre-tax debt-cost proxy | 4.05% engine input | H1 2026 | The disclosed arithmetic proxy is approximately 4.0533%: (H1 interest expense $809M × 2) ÷ average book long-term debt [($39,973M + $39,863M) ÷ 2]. The engine deliberately uses the rounded 4.05% proxy, not a precise observed forward rate. |
| Tax rate | 22.0% | Proposed midpoint | Midpoint of the Q2 2026 21%-23% FY guidance. FY2025 actual rate was 21.4%; H1 2026 was 20.7%. |
| After-tax accounting debt-cost proxy | 3.1590% | Provisional | 4.05% × (1 − 22.0%). |

## Calculation

```text
E = $257.38 × 707.641531M = $182,132.777M
D = $38,300M
wE = E / (E + D) = 82.6251%
wD = D / (E + D) = 17.3749%
Ke = 5.05% + (0.4372999 × 3.70%) = 6.6680%
Kd after tax = 4.05% × (1 − 22.0%) = 3.1590%
WACC = (82.6251% × 6.6680%) + (17.3749% × 3.1590%) = 6.0583%
```

Market-value weights are used. The Q2 debt fair value is preferable to book debt for this provisional calculation because management describes it as a Level 2 market-price estimate. The time mismatch is disclosed rather than silently bridged.

## Debt-cost distinction

The 4.05% engine input is the rounded form of an approximately 4.0533% **historical accounting cost-of-debt proxy**. It measures annualized reported interest expense against average book debt and can reflect legacy coupons, hedges, amortization, and book/market differences. It is not evidence of the **forward marginal borrowing cost** a new MCD dollar of debt would bear on 2026-10-29.

Before WACC is promoted from provisional to decision use, obtain either a cutoff-date debt yield / bond-yield estimate, contemporaneous credit spread plus Treasury method, or a management-supported borrowing-rate disclosure. Until then, retain 4.05% as an explicitly labelled proxy and sensitivity-test it.

## Share and price conventions

The $257.38 October 29 close is the unadjusted regular-session close from the retained Yahoo chart response. The $255.595856 adjusted close in the same response is intentionally not used for market capitalization or the valuation comparison. It is used only where adjusted series are appropriate, such as total-return beta.

The 707.641531M share figure is the latest filed actual common-share count as of June 30. It is a point-in-time proxy, not an exact October 29 fully diluted share count. See `research/share-count-reconciliation.md`.

## Enterprise-to-equity bridge

For the FCFF bridge, the latest filed June 30, 2026 cash and equivalents are $822M and book long-term debt is $39,863M. Management's June 30 debt fair value is $38,300M. The future engine must document whether enterprise value includes lease obligations, investments in affiliates, and other non-operating assets before selecting bridge debt and cash. The old $500M operating-cash policy remains unsupported and cannot be silently retained.

## Sensitivity and margin-of-safety policy

The 20% margin-of-safety rule remains a proposed research assumption. Any future eligibility view must show results at **10%, 20%, and 30%**. Separately, the ERP, beta, debt-cost, tax, and debt-value/share-base limitations require WACC sensitivity. The 4.20% ERP is an alternative sensitivity, not a base-case replacement.

## Remaining blockers

1. A cutoff-aligned fully diluted share reconciliation, including awards/options and post-June repurchases.
2. A forward marginal borrowing-cost estimate at or before the decision cutoff.
3. A later pre-cutoff debt-fair-value estimate, if available.
4. A documented debt/lease/non-operating-asset convention for the FCFF enterprise-to-equity bridge.
