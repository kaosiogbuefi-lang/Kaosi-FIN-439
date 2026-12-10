# FIN 439 Capstone Submission Manifest

## Project and ownership

Meridian Integrated Financial Decision System evaluates whether a direct McDonald's satellite investment should be considered alongside Meridian's four-ETF core. The historical decision cutoff is October 29, 2026. I used ChatGPT and Codex for development, testing, and documentation, and Purdue GenAI Studio plus Google Gemini for documented disclosure analysis. I remain responsible for the analysis and decision. This is educational work, not investment advice.

## Required application and documents

| Deliverable | Repository link |
|---|---|
| README and launch instructions | [Capstone README](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/README.md) |
| Streamlit application | [app.py](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/app.py) |
| Final decision memo | [decision-memo.md](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/docs/decision-memo.md) |
| Validation and AI-use record | [validation-and-ai-use.md](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/docs/validation-and-ai-use.md) |
| Launch post | [launch-post.md](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/docs/launch-post.md) |
| Locked changed-input record | [locked-changed-input-record-2026-12-10.md](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/docs/locked-changed-input-record-2026-12-10.md) |
| Frozen baseline | [frozen-financial-baseline.json](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/output/frozen-financial-baseline.json) |
| Final 53-test transcript | [runtime-test-results-final-2026-12-10.txt](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/output/runtime-test-results-final-2026-12-10.txt) |
| Locked-test executed result | [locked-changed-input-result-2026-12-10.json](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/output/locked-changed-input-result-2026-12-10.json) |
| Corporate executed output | [corporate-valuation-2026-10-29.json](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/output/corporate-valuation-2026-10-29.json) |
| Investment executed output | [investment-analysis-2026-10-29.json](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/output/investment-analysis-2026-10-29.json) |
| Integration executed output | [integration-analysis-2026-10-29.json](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/output/integration-analysis-2026-10-29.json) |

## Video submissions

Video access and visibility were not independently verified. Durations below are transcript coverage endpoints, not confirmed YouTube metadata. The caption files preserve their supplied spoken content and timestamps; ambiguous numerical readings are not silently corrected.

| Video | Title and link | Duration evidence | Useful transcript references |
|---|---|---|---|
| 1 | Building with AI: [YouTube](https://youtu.be/KKoBvqZj218) | Transcript ends at about 06:14. This exceeds the six-minute limit and must be reviewed before submission. | 00:00–01:45 project problem and build; 02:00–03:45 Purdue interaction and 44% stress; 04:07–05:45 Gemini comparison and guards; 05:45–06:14 recommendation. [Transcript](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/docs/transcript-video-1.txt) |
| 2 | Technical Walkthrough: [YouTube](https://youtu.be/OsjVBXakXR4) | Transcript ends at about 08:55. YouTube duration was not independently verified. | 00:00–01:30 architecture; 01:50–03:20 corporate engine; 03:25–04:45 portfolio and stability; 04:45–08:55 AI workflow, tests, and limitations. [Transcript](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/docs/transcript-video-2.txt) |
| 3 | Investment Committee Presentation: [YouTube](https://youtu.be/q6byTb8IbgU) | Transcript ends at about 06:00. YouTube duration was not independently verified. | 00:00–01:10 decision and valuation; 02:10–03:20 portfolio; 03:45–05:00 integration and locked test; 05:00–06:00 committee ask. [Transcript](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/docs/transcript-video-3.txt) |

## Generative AI component

The load-bearing AI implementation is [`src/ai/workflow.py`](https://github.com/kaosiogbuefi-lang/Kaosi-FIN-439/blob/main/Capstone/src/ai/workflow.py). The primary functions are `validate_ai_finding`, `human_review`, `run_approved_ai_scenario`, and `run_authorized_analyst_stress_scenario`. The workflow validates source evidence, cutoff dates, excerpts, units, bounds, and human disposition before a separate scenario can flow into FCFF, eligibility, and integration. The base case and evidence gates cannot be overridden by AI.

## Final financial decision

The frozen baseline reports MCD market price $257.38, WACC 6.0583%, base intrinsic value $303.06, conservative intrinsic value $233.56, optimistic intrinsic value $329.42, conservative margin of safety negative 10.20%, base portfolio 60% BIL and 40% VT, stress portfolio 85% BIL and 15% VT, and permitted MCD allocation 0.00%. The financial action is defer MCD satellite and the system recommendation is revise. The committee request is continued research only, with no implementation or pilot allocation authorization while evidence and stability stops remain unresolved.

## Evidence and remaining blockers

The local transcript files were present on December 10, 2026. Their SHA-256 hashes are recorded locally with the supplied files; GitHub preserves their bytes but not local filesystem creation timestamps. The final runtime test transcript records 53 passed tests with zero failures, errors, or skips in 8.586 seconds. Clean-user runtime checks and independent YouTube visibility checks remain outside this record. Video 1's transcript duration exceeds the six-minute requirement, and Video 2's transcript also extends beyond six minutes; these are submission review items rather than altered evidence.
