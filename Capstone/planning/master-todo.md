# Meridian Integrated Financial Decision System — Master To-Do

**Planning status:** architecture, repaired engines, app, ordinary development validation, and the pre-execution Locked Changed-Input Record are complete. The official locked execution and its post-run result remain pending review.

## Mandatory development work

- [x] Create a capstone-owned Streamlit application and README-only launch path. A cold README-only run remains pending.
- [x] Extract the reusable Project 1 FCFF logic into `src/corporate/`; retain attribution and do not import or alter the former submission in place.
- [x] Execute the repaired corporate FCFF module against the 2026-10-29 evidence boundary and retain structured research-only outputs under `output/`.
- [x] Correct the FCFF valuation-date mismatch with an October 29, 2026 remaining-year stub, matching fractional discount periods, and timing-aware terminal value; retain before-and-after evidence without changing the locked test record.
- [ ] Implement source-card validation for every material DCF input: value, unit, period, as-of date, primary locator, convention, and reviewer status.
- [ ] Repair WACC, diluted-share, forecast-driver, and enterprise-to-equity bridge conventions before permitting a valuation decision.
- [x] Extract Project 2's validated portfolio functions into `src/investment/`; retain BIL, IEF, LQD, and VT as the core model universe.
- [x] Implement the separate MCD satellite sandbox funded from the equity allocation; it is non-implementable by default and does not alter core weights.
- [x] Implement `src/integration/eligibility.py` so failed corporate/evidence status forces both MCD target and maximum MCD weight to 0.0%.
- [ ] Add the proposed 5.0% satellite ceiling and 20.0% margin-of-safety gate as editable, labeled research assumptions—not Meridian requirements—and add sensitivity views.
- [ ] Preserve the original 8% aggregated non-exempt issuer constraint as a hard mandate constraint when/if MCD is evaluated.
- [x] Implement the direct/known-indirect 8% issuer gate; unknown look-through exposure explicitly blocks implementation approval.
- [x] Surface original-mandate blockers separately from model-screen results; never call a sandbox allocation implementation approval.
- [x] Build the two-part committee output: action/conditions and system decision-use status (approve, revise, defer, or reject), with limits and reversal triggers.

## Mandatory AI work

- [x] Prefer Purdue GenAI Studio API and document the manual fallback protocol; live access remains blocked pending `GENAI_API_KEY` and an authorized model.
- [x] Implement `src/ai/workflow.py` bounded structured finding and `src/ai/purdue_client.py` adapter for supplied filing excerpts only.
- [x] Validate AI schema, excerpt/source locator, cutoff date, unit, numerical bounds, current driver, and permitted driver mapping in deterministic code.
- [x] Allow only a valid, human-approved finding to create traceable `ai_validated_conservative`; preserve base cases and flow the scenario through valuation, eligibility, and satellite gate. Development demonstration is synthetic only.
- [x] Demonstrate the resulting flow through valuation, eligibility, and satellite decision using a clearly labeled synthetic fixture; actual AI interaction remains pending live API/manual access and human review.
- [x] Preserve actual Purdue interactions, the user-authorized rejection of the unsupported filing-forecast interpretation, and a separately labelled analyst downside-stress correction with before-and-after evidence.

## Mandatory validation work

- [ ] Create deterministic fixtures for Project 1 known answer, valuation monotonicity, invalid terminal-growth rejection, accounting ties, WACC/share reconciliation, and source-card completeness.
- [x] Add ordinary corporate-engine tests for the known answer, WACC calculation, valuation monotonicity, invalid terminal growth, bridge reconciliation/lease double-count prevention, and missing-evidence status.
- [x] Create ordinary development checks for Project 2 price-file-backed return/volatility, core constraints, base/stress behavior, MCD satellite zero-weight reconciliation, cross-window estimation consistency, joint feasibility, and transaction-cost treatment.
- [x] Add ordinary development tests for completed-month return/volatility known answers, covariance validity, core weight/constraint reconciliation, transaction-cost overlay, infeasibility, corporate zero gate, conditional satellite fixture, issuer limit, and missing mandate evidence.
- [x] Test the shared-input contradiction: corporate `ineligible` or evidence failure must yield exactly 0.0% MCD, with no positive satellite recommendation.
- [x] Test the issuer-cap contradiction: an otherwise eligible MCD scenario above 8% aggregated issuer exposure is blocked.
- [x] Test 5% ceiling and 20% margin-of-safety sensitivity; report them as proposed assumptions.
- [x] Test AI guard failures and approval behavior with explicitly synthetic fixtures: malformed schema, unsupported citation, post-cutoff source, incorrect unit, out-of-bounds value, rejected review, and accepted scenario recalculation.
- [x] Prepare the capstone-specific pre-execution prediction, baseline snapshot, pass/fail criteria, and guarded script for one Locked Changed-Input Record. Prediction commit is made before the run; actual before/after results remain intentionally blank pending approval.
- [ ] Perform a cold README-only run and record first failure/resolution or none.

## Evidence/data work (after approval to collect)

- [x] Inventory prior-project financial inputs in `research/input-ledger.csv`; label historical, unverified, missing, and proposed values without collecting new data.
- [x] Create `research/source-plan.md` with proposed conventions, source hierarchy, verification methods, and research priorities.
- [x] Collect and retain pre-cutoff MCD filing, ERP, and Treasury source records; document verified corporate facts, WACC/share reconciliations, and unresolved cutoff-market inputs.
- [ ] Define the capstone as-of date and primary-source hierarchy.
- [x] Archive permitted raw source evidence and metadata under `data/raw/`; create source cards in `research/` without fabricating unavailable fields.
- [ ] Obtain/verify the financial, market, portfolio-NAV/current-holdings, liquidity, turnover, and issuer-aggregation inputs needed to assess a satellite.
- [x] Preserve the Project 2 partial-month data as historical evidence; do not relabel it as completed current data. A separate aligned dataset now uses only completed months through 2026-09.
- [x] Record data provenance, retrieval date, units, transformation, and point-in-time limitations for the retained corporate sources and completed-month price dataset.
- [x] Audit 34 material inputs against retained source files and reproducible transformations; record source-boundary, filing-date, precision, licensing, privacy, and mandate-evidence limitations in `research/source-integrity-audit.md` and `output/source-reconciliation.csv`.
- [x] Run reproducible corporate and portfolio robustness analysis, quantify decision boundaries, and record the committee stop conditions without changing the frozen baseline.
- [x] Regenerate the corrected baseline, verify its decision-state consistency, and create a checksum-backed financial-baseline freeze record without running the locked changed-input test.
- [x] Review source-publication restrictions, publication inventory, runtime reproducibility, and repository cleanliness without synchronizing the publication repository.
- [x] Pin runtime dependencies to the manually verified Streamlit environment and record the command set required for a full runtime and AppTest verification.
- [x] Manually execute the full ordinary development suite in the working VS Code Streamlit terminal: 49 passed, 0 failed, 0 errors, 0 skipped; preserve the terminal transcript and runtime versions.
- [x] Preserve the final post-remediation manual runtime transcript: 53 tests passed, 0 failed, 0 errors, 0 skipped in 8.586 seconds.
- [x] Simplify the operational README, document baseline-bound reconstruction behavior, and add publication-safe data validation and remediation guidance.
- [x] Remediate the independent audit findings: exact direct-WACC sensitivity, fixed-timing stub-FCFF sensitivity, archived market-price source linkage, dynamic integration routing, and full-domain practical-buffer search.

## Mandatory documentation and submission work

- [x] Write README with reproducible setup/run steps, architecture, sources/as-of boundary, limitations, AI statement, and education/not-investment-advice statement; document the public-data limitation explicitly.
- [ ] Complete `docs/decision-memo.md` with action, conditions, system decision-use verdict, limits, and reversal triggers.
- [ ] Complete `docs/validation-and-ai-use.md` with sources/as-of boundary, tests/results, AI dispositions, and the complete Locked Changed-Input Record.
- [ ] Produce visible executed output containing material inputs, as-of date, and decision.
- [ ] Draft `docs/launch-post.md` at about 800 words with the required opening statements.
- [ ] Prepare the required manifest with stable repository/video links and the AI file/function pointer.
- [ ] Record three YouTube videos within capstone limits: AI/build (<=6 min), technical overview (<=10 min), and committee presentation that opens with the running app (<=8 min); attach/link corrected transcripts.
- [ ] Attach the same required Markdown files to Brightspace and verify repository/video access while logged out.

## Optional enhancements (not substitutes for required evidence)

- [ ] Add a source-to-claim evidence-graph export using the Week 15 `capstone_audit.py` column design.
- [ ] Add a compact scenario comparison chart.
- [ ] Add a deterministic data-file checksum and data-dictionary view.
- [ ] Add a second completed-window robustness test after the required tests pass.

## Sequencing / next gate

1. Approve evidence plan and unresolved assumptions.
2. Create capstone source/data contracts and fixtures.
3. Repair/reuse engines and write tests.
4. Add gated integration and AI pathway.
5. Run validation, then prepare and execute the committed changed-input record.
6. Freeze documentation, visible output, videos, manifest, cold run, and submission checks.
