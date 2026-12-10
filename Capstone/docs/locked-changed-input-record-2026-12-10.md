# Locked Changed-Input Record: Risk-Free Rate

**Status:** Executed after the prediction was locked. No result was written back into the prediction.

**Execution timestamp (UTC):** 2026-12-10T17:29:08.009647+00:00

**Prediction commit:** `41e3a21a2b4e9a31ce3ed0163335d67ec8adb5e5`

**Historical decision cutoff:** 2026-10-29

**Execution script:** `src/locked_changed_input_risk_free_rate.py`

**Machine-readable evidence:** `output/locked-changed-input-result-2026-12-10.json`

## Locked input

| Field | Value |
|---|---|
| Input | `ValuationInputs.risk_free_rate` |
| Original value | 5.05% (0.0505) |
| Changed value | 4.50% (0.0450) |
| Units | Decimal annual rate |
| Other independent inputs | Held constant |

The original prediction is preserved verbatim in
`docs/locked-changed-input-prediction-2026-12-10.md`. The previous historical
market-price prediction is preserved in the historical GitHub commit
[`b0849a049fab1672e79c68a5c49e5c554589c670`](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/b0849a049fab1672e79c68a5c49e5c554589c670/Capstone/docs/locked-changed-input-record.md).

## Execution boundary

The corporate FCFF engine was executed for both the baseline and changed
inputs. The completed-month investment result from
`output/investment-analysis-2026-10-29.json` was held constant because portfolio
returns and covariance do not consume the corporate risk-free rate. The actual
corporate-to-investment integration function was executed for both corporate
outputs. A fresh portfolio rebuild was not claimed because the Codex
interpreter did not have the manually verified Python 3.14 environment and
dependencies available.

Execution used Python 3.15.0 at `C:\Users\Kaosi\AppData\Local\Python\pythoncore-3.15-64\python.exe`.

## Baseline versus changed input

| Output | Baseline | Changed input | Difference |
|---|---:|---:|---:|
| Cost of equity | 6.668010% | 6.118010% | -55.000 bp |
| WACC | 6.058322% | 5.603884% | -45.444 bp |
| Conservative intrinsic value per share | $233.5619 | $270.0797 | +$36.5179 |
| Margin of safety | -10.1978% | 4.7022% | +14.9000 pp |
| MCD eligibility | `insufficient_evidence` | `insufficient_evidence` | Unchanged |
| Permitted MCD allocation | 0.00% | 0.00% | Unchanged |
| Financial action | Defer MCD satellite | Defer MCD satellite | Unchanged |
| System recommendation | Revise | Revise | Unchanged |

## Prediction assessment

The prediction is **supported** by the executed results.

- The predicted WACC decrease occurred. The actual changed WACC was 5.603884%, consistent with the approximately 5.60% estimate.
- Conservative intrinsic value increased to $270.0797, within the locked $265 to $280 range.
- Margin of safety improved from -10.1978% to 4.7022%, but remained below the required 20% threshold.
- MCD eligibility remained `insufficient_evidence`, with a permitted allocation of exactly 0.00%.
- The financial action remained `defer MCD satellite` and the system recommendation remained `revise`.

The numerical change follows the model mechanics. The 55 bp risk-free-rate reduction lowers CAPM cost of equity by 55 bp. Because equity represents approximately 82.6251% of market-value capital, the resulting WACC reduction is approximately 45.444 bp. The lower discount rate increases the present value of explicit FCFF and terminal value, but does not clear the independent corporate evidence blockers or incomplete mandate evidence.

## Baseline preservation

The frozen baseline file was not modified. The ordinary baseline remains the
published October 29, 2026 baseline. No Project 1 or Project 2 files were
modified, and no Git commit or push was made for this execution.

## Relevant automated tests

Executed with the available Python interpreter:

- Corporate FCFF and related integration tests: 13 passed, 0 failed.
- Investment and integration tests: 14 passed, 0 failed.

These are ordinary development tests, not a replacement for the manually
verified full runtime test transcript.
