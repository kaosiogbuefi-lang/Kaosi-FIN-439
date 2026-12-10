# Meridian Integrated Financial Decision System

## AI use and ownership

I used generative AI as a documented aid while developing, testing, and documenting this system. I take responsibility for the analysis, assumptions, evidence limitations, and any financial decision.

## Project overview

Meridian helps an investment committee evaluate whether a hypothetical McDonald’s (MCD) satellite investment should be considered alongside a four-ETF core portfolio. It uses October 29, 2026 as the historical decision cutoff and is designed for a seven-year investment horizon. The result is research-only and does not authorize implementation.

The current system recommendation is **revise**, with the financial action **defer MCD satellite** and a permitted MCD allocation of **0.00%**. This is an educational analysis, not investment advice.

## Installation and setup

From a fresh clone:

```powershell
git clone https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439.git
cd Kaosi-FIN-439
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r Capstone/requirements.txt
```

The verified runtime is Python 3.14.10, Streamlit 1.66.0, pandas 3.0.6, and NumPy 2.5.4. The exact versions are pinned in [`requirements.txt`](requirements.txt).

Prepare data before launching. Read [`data/README.md`](data/README.md) and validate an approved local bundle:

```powershell
python Capstone/research/verify_reproduction_data.py --mode archived
```

For newly acquired historical data, use the documented reconstruction process:

```powershell
python Capstone/research/build_price_dataset.py
python Capstone/research/verify_reproduction_data.py --mode reconstructed
```

The deterministic application works without an API key. Live Purdue GenAI Studio review is optional. If enabled, set `GENAI_API_KEY` only in the process environment. Never place credentials in source files. See [`.env.example`](.env.example) and [`docs/ai-protocol.md`](docs/ai-protocol.md).

## Launching and using the application

```powershell
python -m streamlit run Capstone/app.py
```

Use the sidebar to move through six pages:

1. **Executive Overview**: the decision question, current action, recommendation, and blocking conditions.
2. **Corporate Valuation**: FCFF scenarios, WACC, bridge, reverse DCF, and valuation outputs.
3. **Portfolio Analysis**: core and stress allocations, benchmarks, costs, estimation windows, and hypothetical satellite feasibility.
4. **AI Scenario Review**: source evidence, validation, preserved AI records, manual fallback, and human approval controls.
5. **Integrated Decision**: the corporate evidence gate, portfolio restrictions, and separate financial-action and system-approval results.
6. **Validation and Sources**: lineage, assumptions, limitations, checksums, and audit evidence.

Start with Executive Overview, then inspect the corporate and portfolio pages. Treat Integrated Decision as the implementation gate. A hypothetical satellite scenario is not a permitted allocation unless every corporate, portfolio, mandate, evidence, and concentration restriction passes.

## Repository structure

```text
Capstone/
  app.py                         Streamlit interface
  src/                           Corporate, investment, integration, and AI modules
  data/                          Local raw/processed evidence and data guide
  research/                      Source cards, assumptions, audits, and scripts
  tests/                         Ordinary development and AppTest tests
  output/                        Executed outputs, validation records, and checksums
  docs/                          AI and locked-test protocols
  planning/                      Requirements and design records
```

## Data sources and reproduction

The system uses SEC EDGAR filings, the October 29, 2026 ALFRED DGS10 vintage, Damodaran’s October 2026 ERP discussion, and historical Yahoo price responses. Source locators and definitions are in [`research/input-ledger.csv`](research/input-ledger.csv) and [`research/corporate-source-cards.md`](research/corporate-source-cards.md).

Exact archived reproduction requires the retained evidence bundle and matching checksums. Reconstruction uses newly retrieved historical observations and validates dates, fields, coverage, prices, returns, beta, and cutoff rules, but must not be described as identical without checksum confirmation. The detailed acquisition, validation, and redistribution guidance is in [`data/README.md`](data/README.md) and [`research/source-publication-review.md`](research/source-publication-review.md).

## Known limitations

Material limitations include stale June share-count and debt-fair-value proxies, a rounded accounting debt-cost proxy, high terminal-value dependence, unresolved mandate and issuer-look-through evidence, and estimation-window and transaction-cost sensitivity. The inclusive 25-percentage-point stability stop is currently triggered. These issues explain why an attractive base valuation does not independently authorize MCD investment. Supporting detail is in [`research/source-integrity-audit.md`](research/source-integrity-audit.md), [`research/financial-robustness-analysis.md`](research/financial-robustness-analysis.md), and [`research/committee-decision-framework.md`](research/committee-decision-framework.md).

## Testing and supporting documentation

Run ordinary development validation with:

```powershell
python Capstone/src/run_development_validation.py
```

The manually verified working terminal run passed 53 tests with zero failures, errors, or skips in 8.586 seconds. Detailed evidence is in [`output/runtime-test-results-final-2026-12-10.txt`](output/runtime-test-results-final-2026-12-10.txt) and [`output/runtime-verification-2026-12-10.md`](output/runtime-verification-2026-12-10.md). The December 10 locked changed-input validation is complete and documented in [`docs/locked-changed-input-record-2026-12-10.md`](docs/locked-changed-input-record-2026-12-10.md).

The frozen baseline and checksums are [`output/frozen-financial-baseline.json`](output/frozen-financial-baseline.json) and [`output/baseline-file-checksums.json`](output/baseline-file-checksums.json). The final submission inventory, including video links and transcripts, is [`docs/submission-manifest.md`](docs/submission-manifest.md). The decision memo, validation and AI-use record, and launch post are [`docs/decision-memo.md`](docs/decision-memo.md), [`docs/validation-and-ai-use.md`](docs/validation-and-ai-use.md), and [`docs/launch-post.md`](docs/launch-post.md).

> **Educational use only.** This application is a course capstone and not investment advice or a substitute for professional financial, legal, or accounting judgment.
