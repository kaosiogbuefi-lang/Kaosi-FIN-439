# Meridian Integrated Financial Decision System

## AI use and ownership

I used generative AI as a documented aid while developing, testing, and documenting this system. I take responsibility for the analysis, assumptions, evidence limitations, and any financial decision. This is educational research, not investment advice.

## Project overview

Meridian helps an investment committee evaluate whether a hypothetical McDonald's (MCD) satellite investment should be considered alongside a four-ETF core portfolio. The historical decision cutoff is October 29, 2026 and the intended horizon is seven years. The result is research-only and does not authorize implementation.

The current recommendation is **revise**, with the financial action **defer MCD satellite** and a permitted MCD allocation of **0.00%**. An attractive base valuation does not override unresolved evidence and mandate gates.

## Installation and setup

From a fresh clone:

```powershell
git clone https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439.git
cd Kaosi-FIN-439
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r Capstone/requirements.txt
```

The verified runtime is Python 3.14.10 with Streamlit 1.66.0, pandas 3.0.6, and NumPy 2.5.4. The deterministic application runs without an API key. Purdue GenAI Studio access is optional. If enabled, set `GENAI_API_KEY` only in the process environment. Never place credentials in source files.

Before launching, read [`data/README.md`](data/README.md) and validate the available historical bundle:

```powershell
python Capstone/research/verify_reproduction_data.py --mode archived
```

The exact archived baseline requires the retained local evidence bundle and matching checksums. Historical reconstruction is documented separately and must not be described as identical without checksum confirmation.

## Launching and using the application

```powershell
python -m streamlit run Capstone/app.py
```

Use the sidebar to move through six pages:

1. **Executive Overview** explains the question, current action, recommendation, and blockers.
2. **Corporate Valuation** presents FCFF scenarios, WACC, the bridge, reverse DCF, and sensitivities.
3. **Portfolio Analysis** presents core and stress allocations, benchmarks, costs, estimation windows, and hypothetical MCD feasibility.
4. **AI Scenario Review** presents source evidence, validation, preserved AI records, fallback controls, and human approval controls.
5. **Integrated Decision** presents the corporate gate, portfolio restrictions, and separate financial-action and system recommendations.
6. **Validation and Sources** presents lineage, assumptions, limitations, checksums, and audit evidence.

Start with Executive Overview, then inspect the corporate and portfolio results. Treat Integrated Decision as the implementation gate. A hypothetical satellite scenario is not a permitted allocation unless every evidence, mandate, concentration, and stability restriction passes.

## Repository structure

```text
Capstone/
  app.py                         Streamlit interface
  src/                           Corporate, investment, integration, and AI modules
  data/                          Runtime data and acquisition guide
  research/                      Source cards, assumptions, audits, and reproduction guide
  tests/                         Ordinary development and AppTest tests
  output/                        Executed outputs, validation records, and checksums
  docs/                          Decision, AI-use, launch, and locked-test records
```

## Data sources and reproduction

The system uses SEC EDGAR filings, the October 29, 2026 ALFRED DGS10 vintage, Damodaran's October 2026 ERP discussion, and historical Yahoo price responses. Definitions and source locators are in [`research/input-ledger.csv`](research/input-ledger.csv), [`research/corporate-source-cards.md`](research/corporate-source-cards.md), and [`data/README.md`](data/README.md). Redistribution limits and reconstruction procedures are in [`research/source-publication-review.md`](research/source-publication-review.md).

## Known limitations

Material limitations include stale June share-count and debt-fair-value proxies, a rounded accounting debt-cost proxy, high terminal-value dependence, unresolved mandate and issuer look-through evidence, and estimation-window and transaction-cost sensitivity. The inclusive 25-percentage-point stability stop is triggered. Supporting detail is in [`research/source-integrity-audit.md`](research/source-integrity-audit.md), [`research/financial-robustness-analysis.md`](research/financial-robustness-analysis.md), and [`research/committee-decision-framework.md`](research/committee-decision-framework.md).

## Testing and supporting documentation

Run ordinary development validation with:

```powershell
python Capstone/src/run_development_validation.py
```

The manually verified working terminal run passed 53 tests with zero failures, errors, or skips in 8.586 seconds. The transcript is [`output/runtime-test-results-final-2026-12-10.txt`](output/runtime-test-results-final-2026-12-10.txt), and runtime details are in [`output/runtime-verification-2026-12-10.md`](output/runtime-verification-2026-12-10.md).

The frozen baseline and checksums are [`output/frozen-financial-baseline.json`](output/frozen-financial-baseline.json) and [`output/baseline-file-checksums.json`](output/baseline-file-checksums.json). The final decision memo is [`docs/decision-memo.md`](docs/decision-memo.md), the validation and AI-use record is [`docs/validation-and-ai-use.md`](docs/validation-and-ai-use.md), and the launch post is [`docs/launch-post.md`](docs/launch-post.md). The completed December 10 locked-test record is [`docs/locked-changed-input-record-2026-12-10.md`](docs/locked-changed-input-record-2026-12-10.md), with its [prediction](docs/locked-changed-input-prediction-2026-12-10.md), [execution script](src/locked_changed_input_risk_free_rate.py), and [machine-readable result](output/locked-changed-input-result-2026-12-10.json).

> **Educational use only.** This application is a course capstone and not investment advice or a substitute for professional financial, legal, or accounting judgment.
