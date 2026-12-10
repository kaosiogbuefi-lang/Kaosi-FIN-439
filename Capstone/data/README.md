# Meridian Data Acquisition and Reproduction

This directory separates exact historical reproduction from reconstructed research data. The decision cutoff is October 29, 2026. No workflow may replace a required historical observation with current, synthetic, partial-month, or otherwise unverified data.

## Three permitted modes

### 1. Exact historical reproduction

Exact reproduction requires the original retained archives that produced the frozen baseline. They remain local because Yahoo Finance, FRED/ALFRED, and Damodaran redistribution rights are unresolved. The expected local structure is:

```text
data/
  raw/
    yahoo-BIL-monthly-adjusted-2021-09_to_2026-09.json
    yahoo-IEF-monthly-adjusted-2021-09_to_2026-09.json
    yahoo-LQD-monthly-adjusted-2021-09_to_2026-09.json
    yahoo-MCD-monthly-adjusted-2021-09_to_2026-09.json
    yahoo-SPY-monthly-adjusted-2021-09_to_2026-09.json
    yahoo-VT-monthly-adjusted-2021-09_to_2026-09.json
    yahoo-MCD-daily-2026-10-29.json
    alfred-dgs10-vintage-2026-10-29.csv
    damodaran-blog-october-2026.html
    mcd-20251231-10k-filed-2026-02-20.html
    mcd-20260630-10q-filed-2026-08-07.html
  processed/
    monthly-adjusted-prices-2021-09_to_2026-09.csv
    meridian-aligned-monthly-adjusted-prices-2021-09_to_2026-09.csv
    monthly-adjusted-returns-2021-10_to_2026-09.csv
    mcd-beta-monthly-results.json
```

Obtain this evidence only through an approved course-submission mechanism. Then run:

```powershell
python Capstone/research/verify_reproduction_data.py --mode archived
```

This compares local file hashes with `output/baseline-file-checksums.json` and verifies the completed-month dataset structure. A passing result supports reproduction of the frozen baseline, not permission to republish the archives.

### 2. Reconstruction from newly retrieved data

Reconstruction is useful for transparency and development, but it is not identical to historical reproduction unless its files are independently matched against the original checksums. The following source definitions must be retained:

| Need | Required source and definition | Required window / cutoff rule |
|---|---|---|
| MCD valuation price | Yahoo historical response, `quote.close`, not adjusted close; corroboration URL: <https://finance.yahoo.com/quote/MCD/history/?period1=1792972800&period2=1793836800> | Select exactly October 29, 2026. Exclude October 30 and later rows. Round 257.3800048828125 to $257.38 only after selection. |
| Monthly portfolio and beta data | Yahoo chart-style adjusted closes for BIL, IEF, LQD, VT, MCD, and SPY | 61 completed month-end observations from September 2021 through September 2026, yielding 60 returns from October 2021 through September 2026. SPY supports beta only, not the Meridian universe. |
| Risk-free rate | ALFRED DGS10 vintage: <https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=DGS10&vintage_date=2026-10-29> | Use the last populated observation available in that vintage, October 28, 2026 at 5.05%. |
| Equity risk premium | Damodaran October 2026 post: <https://aswathdamodaran.blogspot.com/2026/10/> | Use the published 3.70% trailing-cash-yield ERP as the documented base methodology input. |
| Corporate facts | McDonald’s 2025 Form 10-K and 2026 Q2 Form 10-Q, accession links in `research/corporate-source-cards.md` | Use only filings published on or before October 29, 2026. |

Do not automate Yahoo collection or circumvent provider controls. Obtain data through authorized access, save it under the exact filenames above, and record its retrieval date and terms. Once the six monthly Yahoo files are present, rebuild deterministic processed files with:

```powershell
python Capstone/research/build_price_dataset.py
python Capstone/research/verify_reproduction_data.py --mode reconstructed
```

The builder validates aligned 61-month coverage, rejects missing monthly observations, and writes the three price/return artifacts plus beta results. The reconstruction validator checks filenames, required columns, dates, positivity, and the exact completed-month window. It does not claim checksum equality.

The current application is intentionally baseline-bound. `app.py` consumes the processed completed-month price file for portfolio analysis, while the corporate engine uses the archived cutoff-linked MCD price and frozen WACC inputs recorded in its historical configuration. Rebuilding processed prices does not silently replace the corporate beta, risk-free rate, market-price evidence, or frozen valuation inputs. A reconstructed bundle therefore supports structural and portfolio research only; it is not a recalculated equivalent of the frozen corporate baseline. A future recalculated baseline would require an explicit, separately documented model change.

### 3. Synthetic development testing

Synthetic values are permitted only inside test fixtures. They support known-answer, invalid-input, gate, and UI tests. They must never replace archived or reconstructed data in the valuation, investment recommendation, frozen baseline, or official changed-input validation.

## Missing or invalid data

The corporate market-price loader, portfolio loader, and price-dataset builder produce explicit errors that point to this file. Stop and correct the data bundle if any of the following occurs:

- A required archive or processed file is missing.
- The monthly series is not exactly September 2021 through September 2026, with 61 consecutive months.
- A required asset column is missing, nonnumeric, or nonpositive.
- The MCD daily response does not contain exactly one October 29, 2026 unadjusted close.
- An archived-bundle checksum does not match the freeze record.

## Publication restrictions

`research/source-publication-review.md` records the current provider assessment. Until permissions are resolved, publish code, analyst-authored documentation, source URLs, transformations, source definitions, and checksums. Keep the raw Yahoo, ALFRED, and Damodaran archives, and the Yahoo-derived processed data, outside a public repository. SEC accession URLs may be published and are preferable to copied filing HTML.

This separation means a public clone can inspect the system and run synthetic tests but cannot reproduce the exact historical baseline without the approved evidence bundle. That limitation is intentional and must remain disclosed.
