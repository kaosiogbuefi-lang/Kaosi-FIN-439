# MCD Historical Equity Beta Calculation

## Result

The provisional MCD equity beta is **0.4373**. It is estimated from **60** aligned monthly simple total returns for MCD and SPY, covering completed months from October 2021 through September 2026. The corresponding simple regression R-squared is **0.1457**.

This is a historical, monthly return beta for the CAPM sensitivity. It is not a vendor beta and does not establish a forward-looking risk forecast.

## Data boundary and source record

Raw provider responses are retained at:

- `Capstone/data/raw/yahoo-MCD-monthly-adjusted-2021-09_to_2026-09.json`
- `Capstone/data/raw/yahoo-SPY-monthly-adjusted-2021-09_to_2026-09.json`

The source URL pattern was `https://query1.finance.yahoo.com/v8/finance/chart/{SYMBOL}?period1=1630454400&period2=1790812800&interval=1mo&events=history&includeAdjustedClose=true`, retrieved on 2026-12-03. The request is limited to September 1, 2021 through October 1, 2026, yielding 61 provider monthly adjusted-close observations labelled 2021-09 through 2026-09. No October 2026 price or post-cutoff return is in the calculation.

Yahoo's `adjclose` field is used so the beta return series reflects the provider's adjustment convention (including its treatment of splits and cash distributions). The monthly data was retrieved after the historical decision cutoff, so it is reproducible but is not an archived, as-known-on-October-29 record. That limitation must remain visible in any decision-use output.

## Method

For each month `t` from 2021-10 through 2026-09:

```text
R_t = AdjustedClose_t / AdjustedClose_(t-1) - 1
beta_MCD = Covariance(R_MCD, R_SPY) / Variance(R_SPY)
```

The calculation uses matching denominator conventions for both covariance and variance. Thus population versus sample denominators do not change beta. An ordinary least-squares regression with an intercept has the same slope. The reported R-squared is the squared Pearson correlation between the two 60-observation return vectors.

| Statistic | Value |
|---|---:|
| Price observations per series | 61 |
| Return observations | 60 |
| Covariance, MCD / SPY returns | 0.0008795104 |
| Variance, SPY returns | 0.0020112293 |
| Beta | 0.4372999 |
| Regression R-squared | 0.1456741 |

The deterministic source-to-output utility is `Capstone/research/build_price_dataset.py`. Its results file is `Capstone/data/processed/mcd-beta-monthly-results.json`.

## Interpretation and limitations

SPY is used only as the broad-market benchmark for beta. It is not part of Meridian's investment universe. The aligned investment dataset contains only BIL, IEF, LQD, VT, and MCD.

The relatively low R-squared means that broad-market monthly returns explain a limited share of MCD's monthly return variation over this lookback. The beta should therefore be sensitivity-tested rather than treated as a precise forecast. It also remains appropriate to test alternative lookbacks and benchmark choices only after recording each separately; they must not overwrite this base calculation.
