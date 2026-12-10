# MCD Corporate Source Cards — Cutoff 2026-10-29

## Evidence boundary

Only sources published on or before the approved 2026-10-29 decision cutoff are used below. Raw copies are retained in `Capstone/data/raw/`. All currency amounts are USD millions unless stated otherwise. A filed period may precede the decision cutoff; its publication date is listed so the information set is clear.

## Source inventory

| ID | Source / raw file | Publication date | URL | Use |
|---|---|---|---|---|
| SEC-10K-2025 | `data/raw/mcd-20251231-10k-filed-2026-02-20.html` | 2026-02-24 verified from SEC submission header | https://www.sec.gov/Archives/edgar/data/63908/000006390826000035/mcd-20251231.htm | Audited FY2025 financials, point-in-time shares on 2026-01-31, FY2025 diluted weighted average, capex, D&A, tax, debt fair value, and 2026 outlook. The retained filename's February 20 label is inaccurate; the SEC header and filing signature show February 24. |
| SEC-10Q-2026Q2 | `data/raw/mcd-20260630-10q-filed-2026-08-07.html` | 2026-08-07 | https://www.sec.gov/Archives/edgar/data/63908/000006390826000073/mcd-20260630.htm | Latest filing available before cutoff: June 30 balance sheet, six-month income/cash flow, point-in-time shares, debt fair value, and guidance. |
| ALFRED-DGS10 | `data/raw/alfred-dgs10-vintage-2026-10-29.csv` | Vintage requested: 2026-10-29 | https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=DGS10&vintage_date=2026-10-29 | Dated 10-year Treasury constant-maturity rate record. |
| ERP-DAMODARAN-2026 | `data/raw/damodaran-historical-implied-erp-january-2026.html` | 2026-01-23 | https://aswathdamodaran.blogspot.com/2026/01/ | U.S. implied ERP methodology/value at the start of 2026. |

## Verified observed financial facts

| Input | Value / unit | Observation date | Publication date | Exact filing section/table | Transformation and capstone use |
|---|---:|---|---|---|---|
| FY2025 total revenue | 26,885 | FY ended 2025-12-31 | 2026-02-24 indicated inside filing | 2025 Form 10-K, Consolidated Statement of Income, “Total revenues” | Direct. Confirms the Project 1 opening revenue. |
| FY2025 operating income / margin | 12,393 / 46.1% | FY ended 2025-12-31 | 2026-02-24 indicated inside filing | 10-K MD&A, “Operating Income,” and Consolidated Statement of Income | Direct. Do **not** substitute Project 1’s analytical gross-margin line for reported operating margin. |
| FY2025 cash and equivalents | 774 | 2025-12-31 | 2026-02-24 indicated inside filing | 10-K, Consolidated Balance Sheet / “Financial Position and Capital Resources” | Direct. Confirms Project 1 opening cash. |
| FY2025 net PP&E | 28,241 | 2025-12-31 | 2026-02-24 indicated inside filing | 10-K, Consolidated Balance Sheet; Property and Equipment note | Direct. Confirms Project 1 opening PP&E. |
| FY2025 inventory | 61 | 2025-12-31 | 2026-02-24 indicated inside filing | 10-K, Consolidated Balance Sheet | Direct. Confirms Project 1 opening inventory. |
| FY2025 long-term debt carrying amount | 39,973 | 2025-12-31 | 2026-02-24 indicated inside filing | 10-K, Consolidated Balance Sheet | Direct. Confirms Project 1 opening debt amount, subject to the stated long-term-debt classification. |
| FY2025 fair value of debt obligations | approximately 38,700 | 2025-12-31 | 2026-02-24 indicated inside filing | 10-K, Financial Instruments and Hedging Activities | The filing's $38.7B presentation is rounded; it is stale relative to cutoff. |
| FY2025 capex | 3,365 | FY ended 2025-12-31 | 2026-02-24 indicated inside filing | 10-K, “Capital Expenditures by Type” / Property and Equipment note | Direct. Project 1’s first forecast-year 3,800 is not a historical fact. |
| FY2025 total D&A / PP&E D&A | 2,199 / approximately 1,600 | FY ended 2025-12-31 | 2026-02-24 indicated inside filing | 10-K, cash flow statement / Property and Equipment note | Total D&A is direct. The PP&E note reports $1.6B, so 1,600M is a rounded proxy, not an exact disclosed figure. The Project 1 numerator 2,199 is total D&A; it should not automatically be divided by PP&E without a stated convention. |
| FY2025 working-capital changes | AR +231; inventory/prepaids/other current assets -140; AP +100 | FY ended 2025-12-31 | 2026-02-24 indicated inside filing | 10-K, Consolidated Statement of Cash Flows | Direct components. A single 0.8% of revenue-change forecast ratio remains an analyst assumption. |
| FY2025 effective tax rate | 21.4% | FY ended 2025-12-31 | 2026-02-24 indicated inside filing | 10-K, Income Taxes rate reconciliation | Direct. |
| 2026 tax guidance | 21%-23% | FY2026 outlook | 2026-08-07 | Q2 10-Q, MD&A “Outlook” | Management guidance. 22% midpoint is a proposed convention, not an observed tax rate. |
| 2026 capex guidance | 3,700-3,900 | FY2026 outlook | 2026-08-07 | Q2 10-Q, MD&A “Outlook” | Management guidance. Existing $3,800 FY2026E capex lies inside the range; later forecast capex values remain assumptions. |
| 2026 operating-margin guidance | mid-to-high 40% | FY2026 outlook | 2026-08-07 | Q2 10-Q, MD&A “Outlook” | Management guidance. Supports a reported operating-margin scenario, not the Project 1 gross-margin/SG&A construction. |
| H1 2026 revenue / operating income | 13,616 / 6,292 | Six months ended 2026-06-30 | 2026-08-07 | Q2 10-Q, Condensed Consolidated Statement of Income | Direct interim observed data. |
| H1 2026 cash from operations / capex / working-capital change | 5,222 / 1,516 / -215 | Six months ended 2026-06-30 | 2026-08-07 | Q2 10-Q, Condensed Consolidated Statement of Cash Flows | Direct interim observed data. |
| Q2 2026 cash / long-term debt carrying amount | 822 / 39,863 | 2026-06-30 | 2026-08-07 | Q2 10-Q, Condensed Consolidated Balance Sheet | Direct. Use this latest pre-cutoff filed balance sheet for bridge research, not as a substitute for a 10/29 market observation. |
| Q2 2026 debt fair value | approximately 38,300 | 2026-06-30 | 2026-08-07 | Q2 10-Q, Fair Value Measurements | The filing reports approximately $38.3B and a $39.9B carrying amount. The 38,300M model input is a rounded proxy, not an exact disclosed dollar figure. |
| H1 2026 interest expense | 809 | Six months ended 2026-06-30 | 2026-08-07 | Q2 10-Q, Condensed Consolidated Statement of Income | Direct. It supports a disclosed run-rate proxy only; it is not a quoted marginal borrowing yield. |

## Shares and share-based compensation facts

| Input | Value / unit | Observation date | Publication date | Exact source | Meaning |
|---|---:|---|---|---|---|
| Point-in-time common shares outstanding | 710,398,642 shares | 2026-01-31 | 2026-02-24 indicated inside filing | 2025 10-K cover page | Actual shares outstanding at the stated date. |
| Point-in-time common shares outstanding | 707,641,531 shares | 2026-06-30 | 2026-08-07 | Q2 2026 10-Q cover page | Latest filed point-in-time share count available before cutoff. |
| FY2025 weighted-average basic / diluted shares | 713.4 / 716.4 million | FY ended 2025-12-31 | 2026-02-24 indicated inside filing | 10-K, Per Common Share Information | Period-average EPS denominators; diluted includes 3.0m treasury-stock-method share-compensation effect. |
| H1 2026 weighted-average basic / diluted shares | 709.9 / 712.3 million | Six months ended 2026-06-30 | 2026-08-07 | Q2 10-Q, Per Common Share Information | Period-average EPS denominators; diluted includes 2.4m treasury-stock-method effect. |

## Market/WACC source status

- **Risk-free rate:** the retained ALFRED vintage shows 5.05% for 2026-10-28. This is the last populated observation before the 2026-10-29 cutoff in the downloaded vintage file. It is a 10-year constant-maturity Treasury rate, used as the proposed nominal USD risk-free proxy.
- **Equity risk premium:** Damodaran’s January 23, 2026 update reports a U.S. implied ERP of 4.23% using the U.S. Treasury-bond rate. This is a dated annual estimate available before the cutoff, but it is not an October 29 ERP; its staleness is a limitation.
- **Company beta:** no cutoff-compliant MCD beta source with methodology/lookback was located or retained. Do not insert an unsourced beta.
- **MCD close on 2026-10-29:** no cutoff-compliant archived primary market-data record was located or retained. Do not accept a post-cutoff dynamic historical-price webpage as evidence. Needed manual retrieval target: NYSE historical quote record for MCD on 2026-10-29, or a licensed point-in-time vendor export with timestamp/field definition.

## Forecast-evidence classification

The existing FY2026E $3.8B capex assumption is bounded by management’s $3.7B-$3.9B guidance. The existing growth path, analytical gross margin, SG&A ratio, FY2027-FY2030 capex, debt repayment, buybacks, minimum operating cash, terminal growth, and cost of equity remain analyst assumptions—not verified observed facts. They require a scenario rationale and sensitivity testing before controlling corporate eligibility.

## Market-data update — retrieved 2026-12-03

The following research evidence supersedes the earlier “missing” market-input status but does not eliminate point-in-time limitations. Raw source responses are retained under `data/raw/` and all series are bounded by the October 29 decision cutoff.

| Input | Value / unit | Observation date | Publication / retrieval date | Source / locator | Transformation and limitation |
|---|---:|---|---|---|---|
| MCD unadjusted close | $257.38 per share | 2026-10-29 | Retrieved 2026-12-03 | `data/raw/yahoo-MCD-daily-2026-10-29.json`; Yahoo chart endpoint. Corroboration: https://finance.yahoo.com/quote/MCD/history/?period1=1792972800&period2=1793836800, https://stockanalysis.com/stocks/mcd/history/, https://chartexchange.com/symbol/nyse-mcd/historical/ | Use the response’s unadjusted `close` field 257.380004, rounded to $257.38, for market capitalization and valuation comparison. The 255.595856 adjusted close is not used there. Retrieval is after cutoff. |
| DGS10 risk-free proxy | 5.05% | 2026-10-28 | ALFRED vintage 2026-10-29 | `data/raw/alfred-dgs10-vintage-2026-10-29.csv`; https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=DGS10&vintage_date=2026-10-29 | Last populated observation in archived FRED historical data. The retained October 29 vintage supports 5.05% as the last demonstrably available observation. |
| U.S. implied ERP, base | 3.70% | Start of October 2026 | 2026-10-08 | `data/raw/damodaran-blog-october-2026.html`; https://aswathdamodaran.blogspot.com/2026/10/ | Article reports a 3.70% implied ERP over the 10-year Treasury using the trailing cash-yield approach. This is the provisional base ERP. |
| U.S. implied ERP, alternative | 4.20% | Not yet retained | Proposed sensitivity | No retained supporting source record | Do not present as independently verified. Use only as a labelled sustainable-payout sensitivity when underlying evidence is added. |
| MCD beta | 0.4373 | 60 returns, 2021-10 through 2026-09 | Retrieved 2026-12-03 | Monthly MCD and SPY raw Yahoo JSON files; `research/beta-calculation.md` | Covariance of MCD adjusted monthly returns with SPY divided by variance of SPY returns. R-squared 0.1457; historical method, not a forward forecast. |
| Completed-month price dataset | 61 prices, 60 returns | 2021-09 through 2026-09 | Retrieved 2026-12-03 | Raw Yahoo files for BIL, IEF, LQD, VT, MCD, SPY; `data/processed/monthly-adjusted-prices-2021-09_to_2026-09.csv` | Adjusted close supports total-return series. SPY is beta benchmark only; it is excluded from Meridian’s investment universe. No October observation or post-cutoff return is included. |

## Updated WACC evidence status

The provisional WACC calculation is now documented in `research/wacc-reconciliation.md`. It uses the 3.70% base ERP, 0.4373 historical beta, latest reported 707.641531M common-share count as a **stale point-in-time proxy**, $38.3B June debt fair value, 22% proposed tax midpoint, and 4.05% historical accounting debt-cost proxy. It remains unsuitable for final decision use until forward marginal debt cost and cutoff-aligned fully diluted shares are resolved.

## Valuation-date timing evidence

The October 29, 2026 close establishes the decision date, while the latest filed interim operating information is the June 30, 2026 Form 10-Q. That filing reports H1 figures and annual guidance, but it does not report an October 29 balance sheet, October year-to-date FCFF, or a Q4 FCFF forecast. The engine therefore uses a disclosed 63/365 analyst time apportionment of FY2026 FCFF for the remaining October 30 through December 31 period. It does not represent that stub as a new reported financial fact. See `research/valuation-timing-reconciliation.md` for the formula and limitations.
