# Source Publication Review

I completed this publication-readiness review on December 10, 2026. It identifies publication risk and a reproducible alternative for each retained source archive. It is not legal advice and does not create a license that a provider has not granted.

## Publication principle

The application code, analyst-authored documentation, deterministic calculations, schemas, tests, and checksums can be published. Raw third-party market-data archives should remain local unless the applicable provider terms clearly permit redistribution. A public repository can remain reproducible by identifying the source URL, observation and retrieval dates, field definitions, deterministic transformations, checksums of the local research copy, and a script or manual retrieval procedure that obtains data directly from its provider.

The historical decision cutoff remains October 29, 2026. Source access dates below refer to the retained archive where recorded; the provider-terms review date is December 10, 2026.

## Source-by-source assessment

| Source | Retained material and original locator | Access / retrieval record | Publication assessment | Attribution and reproduction approach |
|---|---|---|---|---|
| Yahoo Finance | `data/raw/yahoo-*-monthly-adjusted-2021-09_to_2026-09.json` and `data/raw/yahoo-MCD-daily-2026-10-29.json`; historical-price corroboration: <https://finance.yahoo.com/quote/MCD/history/?period1=1792972800&period2=1793836800> | Archived data files record retrieval on December 3, 2026. | Do **not** publish raw JSON or derived price/return CSVs by default. Yahoo’s terms governing API or data access do not establish a redistribution right for these archives. Public availability is not redistribution permission. | Retain the archived copies locally, publish the tickers, completed-month window, field convention and transformation method, and require a reproducer to obtain appropriately authorized price data directly. A licensed vendor export may replace this source if documented. |
| FRED and ALFRED | `data/raw/alfred-dgs10-vintage-2026-10-29.csv`; <https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=DGS10&vintage_date=2026-10-29> | The file is retained locally; its source card identifies an October 29, 2026 ALFRED vintage. | Do **not** publish the raw archive until the copyright status of DGS10 and any applicable original-source terms are confirmed. FRED permits certain educational use with attribution, but its terms reserve rights and require attention to each series’ copyright status. | Cite “U.S. Treasury, 10-Year Treasury Constant Maturity Rate, retrieved via ALFRED/FRED,” preserve the vintage date and selected October 28 observation, and direct a reproducer to obtain the vintage from ALFRED. Retain the local checksum only in the public reproducibility record. |
| SEC EDGAR | `data/raw/mcd-20251231-10k-filed-2026-02-20.html`; `data/raw/mcd-20260630-10q-filed-2026-08-07.html`; official accession locators in `research/corporate-source-cards.md` | 10-K filed February 24, 2026; 10-Q filed August 7, 2026. The raw files were retained December 3, 2026. | SEC states that government-created SEC content and EDGAR public filing content are free to access and reuse. Publication of filing copies is therefore the lowest-risk raw-archive case, but the repository should preserve the issuer, form type, accession URL, filing date and SEC attribution. | Prefer publication by SEC accession URL or a retrieval script rather than duplicating multi-megabyte filing HTML. If filing copies are included for a course archive, preserve the accession metadata and do not imply SEC endorsement. Respect SEC access-rate guidance when retrieving. |
| Damodaran | `data/raw/damodaran-blog-october-2026.html` and `data/raw/damodaran-historical-implied-erp-january-2026.html`; <https://aswathdamodaran.blogspot.com/2026/10/> | October article published October 8, 2026; local archival retrieval recorded December 3, 2026. | No explicit redistribution license for the archived blog HTML or underlying data was established in this review. Do **not** publish the raw HTML by default. This also avoids accidentally redistributing any third-party material linked from the site. | Publish a short analyst-authored statement of the 3.70% ERP input, method label, publication date, source URL and transformation. Direct a reproducer to the original post and retain the archived HTML locally with its checksum. |

## Provider references reviewed

- Yahoo Finance API terms: <https://legal.yahoo.com/us/en/yahoo/terms/product-atos/apitnc/index.html>
- FRED legal notices and terms: <https://fred.stlouisfed.org/legal/> and <https://fred.stlouisfed.org/legal/terms/>
- SEC EDGAR reuse and access guidance: <https://www.sec.gov/about/webmaster-frequently-asked-questions> and <https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data>
- Damodaran’s data and research site: <https://pages.stern.nyu.edu/~adamodar/New_Home_Page/data.html> and the October 2026 post above.

## Recommended public-repository structure

Publish:

- Source code, tests, application, requirements, analyst-authored research, assumptions, source locators and transformation scripts.
- Compact, analyst-authored output summaries and the frozen baseline record, provided it contains no restricted raw observations or credentials.
- File names, source URLs, dates, field definitions and SHA-256 hashes for locally retained archives.

Retain locally only pending permission clarification:

- All Yahoo raw JSON and Yahoo-derived processed price/return datasets.
- The ALFRED CSV and the retained Damodaran HTML.
- Any copied third-party web page or vendor export whose terms do not expressly permit repository redistribution.

Use a `data/raw/README` or equivalent acquisition guide in the future publication copy to explain how a reviewer can retrieve permitted source data directly, validate the expected SHA-256 values where the provider’s revisions allow it, and rebuild the processed datasets. Do not represent retrospective adjusted-price downloads as point-in-time vendor snapshots.

## Remaining restrictions and course-submission issue

The course may require evidence files, while public GitHub publication can be broader than a course submission. The safest split is a private course-submission archive containing the retained evidence only if course handling and provider terms permit it, and a public repository containing code, documentation, locators, checksums and acquisition instructions. Written clarification is still needed for Yahoo redistribution, FRED/ALFRED series status, and Damodaran archive redistribution before those raw files or derived datasets are published.

## Privacy and security

The reviewed source archives are financial and public-company materials, not personal-account exports. Credentials must remain only in the process environment or excluded local configuration. This review does not authorize publication of `.env` files, virtual environments, Python caches, or raw AI credentials.
