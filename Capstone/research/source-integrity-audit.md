# Financial Source Integrity and Traceability Audit

I audited the current post-timing-correction Meridian baseline from the retained Capstone artifacts. I did not retrieve new market data, change financial assumptions, execute the locked changed-input test, or alter prior project submissions.

## Coverage and status

I audited **34** material inputs or source-bound controls.

| Audit status | Count |
|---|---:|
| Verified against archived evidence | 9 |
| Reproduced calculation | 11 |
| Disclosed analyst assumption | 4 |
| Disclosed stale proxy | 5 |
| Unresolved evidence limitation | 2 |
| Discrepancy requiring correction | 3 |

## Confirmed corporate and market inputs

| Input | Reconciled value | Evidence/result |
|---|---:|---|
| FY2025 revenue | $26,885M | Retained 2025 10-K |
| FY2025 operating income / margin | $12,393M / 46.0963% | Margin reproduced from the filing values |
| FY2025 net PP&E / PP&E depreciation | $28,241M / approximately $1,600M | Retained 2025 10-K reports $1.6B; rate 5.6655% uses a rounded proxy |
| June 30 cash / debt fair value / debt carrying value | $822M / approximately $38,300M / $39,863M | Retained Q2 2026 10-Q reports $38.3B fair value; stale pre-cutoff proxies |
| June 30 shares / H1 diluted weighted average | 707.641531M / 712.3M | Point-in-time shares are used; diluted weighted average is not substituted |
| MCD unadjusted close | $257.38 | Raw Yahoo `quote.close` value rounds from 257.3800048828125 |
| Risk-free proxy / ERP / beta | 5.05% / 3.70% / 0.4372999 | ALFRED October 28 vintage observation; Damodaran October 8 article; 60-return reproduction |
| CAPM cost of equity / debt-cost proxy / WACC | 6.6680% / 4.0533% / 6.0583% | Independently reproduced from retained inputs |
| Corrected conservative MOS | -10.1978% | Reproduced from $233.561871 corrected conservative value and $257.38 price |

## Reproduced base-window portfolio statistics

The following are arithmetic annualized returns and sample annualized volatility from 60 completed monthly returns. The covariance matrix is retained in `output/source-integrity-audit.json` with asset order BIL, IEF, LQD, VT.

| Asset | Annualized return | Annualized volatility |
|---|---:|---:|
| BIL | 3.5943% | 0.5068% |
| IEF | -1.7887% | 7.6538% |
| LQD | -0.8060% | 9.7884% |
| VT | 11.8952% | 14.9172% |

The 60/40 VT/LQD benchmark reproduces to 6.8147% expected return and 12.2915% volatility.

## Market-data and point-in-time checks

- ALFRED vintage: the retained file is labelled `DGS10_20261029`; its latest populated observation at or before the cutoff is October 28, 2026 at 5.05%.
- Monthly raw data: 61 aligned observations, 60 returns, 2021-09 through 2026-09; all six raw series have unique matching month labels.
- Reproduction: raw adjusted closes match processed price data = True; reconstructed returns match the processed values within the twelve-decimal file-serialization tolerance = True.
- October 2026 is excluded from the monthly dataset. The headline portfolio uses only completed monthly observations through September 2026.
- Yahoo adjusted closes are appropriate for the total-return estimates but were retrieved after the cutoff and can be retrospectively revised. The unadjusted October 29 close is used for valuation and market capitalization, not the adjusted close.

## Investment and mandate traceability

The BIL, IEF, LQD, and VT universe, 60% VT/40% LQD benchmark, 3% BIL+IEF reserve screen, 6.5% simplified return target, long-only/full-investment rule, and five-percentage-point grid are reused from Project 2. The original mandate objective is CPI + 4% net of costs over rolling five-year periods; the historical arithmetic-return screen does not establish that objective. The seven-year horizon, annual rebalancing, quarterly payouts, liquidity, derivatives, issuer look-through, turnover, loss provision, NAV, and current holdings remain unverified.

The 0%-5% MCD satellite grid, 10%/20%/30% MOS checks, 25-percentage-point instability flag, and 0/10/25/50 bp cost overlays are research controls. They are not treated as original mandate requirements. The original 8% single-company exposure rule is preserved as a gate, but look-through exposure remains unknown, so implementation approval stays blocked.

## Discrepancies requiring correction or approval

The FY2025 10-K filing date is verified as February 24, 2026 from the SEC submission header. The retained filename's February 20 label is inaccurate and is now documented as a filename-only archive label. The filing predates the cutoff, so this correction does not affect current financial outputs.

The retained filings present PP&E depreciation as $1.6B and June debt fair value as $38.3B. The engine uses 1,600M and 38,300M as rounded numerical proxies. This is appropriate as a disclosed approximation, but it does not justify million-level precision. I do not recommend changing either financial input without a more precise permitted source. A decision-grade version should source those values more precisely and re-run the valuation sensitivity.

The raw daily Yahoo response retained for the October 29 MCD price also contains an October 30, 2026 row. The engine selects only the first row, October 29, so this does not alter the current price, WACC, margin of safety, corporate eligibility, or portfolio output. I recommend documenting the extra row and retaining explicit date selection in every future reader. I do not recommend changing the financial baseline.

## Source, licensing, and privacy limitations

The repository has source archives, but it does not retain provider license or redistribution terms for Yahoo, FRED/ALFRED, Damodaran, or SEC materials. I do not infer permission to redistribute raw copies. Before public submission, source URLs and minimal derived datasets are safer than assuming the raw archives may be redistributed; any provider-specific terms should be checked separately.

The audit found no credential-pattern matches in the scanned Capstone files after excluding the non-secret `.env.example` placeholder. The SEC archives contain public issuer and officer information. The primary reproducibility limitation is historical-data revision: Yahoo adjusted prices and public pages were retrieved after the decision cutoff, so they reproduce the retained dataset but do not prove the data was available exactly as stored on October 29.

## Current baseline conclusion

The current financial baseline is computationally reproducible from its retained artifacts and transparent about the main assumptions. It is not decision-ready for implementation: the fully diluted cutoff share count, forward marginal debt cost, cutoff-date debt value, bridge scope, raw-data licensing/point-in-time limitations, and multiple mandate requirements remain unresolved. The system's evidence gate appropriately keeps the permitted MCD allocation at 0.00% and the system recommendation at revise.
