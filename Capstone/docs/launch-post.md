# Meridian Integrated Financial Decision System

## AI use and ownership

I used ChatGPT and Codex to help organize requirements, inspect code, repair implementation issues, write tests, and prepare documentation. I used Purdue GenAI Studio to review archived McDonald’s disclosures for evidence that could challenge a material FCFF assumption. I remain responsible for the analysis, the financial interpretation, and the decision presented here. This project is an educational research system, not investment advice.

## The decision

The Meridian investment committee must decide whether it should consider a direct McDonald’s (MCD) satellite investment alongside its existing four-ETF core, and whether the integrated analysis is reliable enough for decision use. The historical decision cutoff is October 29, 2026, and the intended investment horizon is seven years. The system evaluates research feasibility, not an authorized trade.

The current recommendation is two-part: defer the MCD satellite and revise the system before implementation. Continued research may proceed, but no pilot or portfolio allocation is authorized while corporate evidence, mandate evidence, and allocation stability remain unresolved.

## What the application does

The Streamlit application presents six pages for an investment committee: Executive Overview, Corporate Valuation, Portfolio Analysis, AI Scenario Review, Integrated Decision, and Validation and Sources. It connects archived evidence to a repaired five-year FCFF model, a four-ETF portfolio engine, a gated MCD satellite analysis, and a deterministic integration layer.

The data flow is:

`source evidence -> corporate valuation -> eligibility gate -> portfolio analysis -> integrated decision`

The MCD satellite is explicitly hypothetical. It is evaluated only after the corporate gate, evidence checks, portfolio constraints, issuer concentration rules, and stability checks. A failed gate enforces an exact zero permitted MCD allocation. Users can inspect conditional scenarios without turning them into executable recommendations.

## Financial findings

At the cutoff, MCD’s unadjusted closing price was $257.38. The reproducible CAPM-based WACC is 6.0583%. The corrected valuation produces a base intrinsic value of $303.06 per share, a conservative value of $233.56, and an optimistic value of $329.42. The conservative margin of safety is negative 10.20%, so the proposed 20% screen is not met. The base case is more attractive than the conservative case, but valuation alone cannot overcome insufficient evidence.

The core portfolio is 60% BIL and 40% VT, with modeled return of 6.91% and volatility of 6.04%. The stress portfolio is 85% BIL and 15% VT, with modeled return of 6.75% and volatility of 1.79%. The trailing stress-window benchmark was 14.09% return and 9.45% volatility. Allocation movement between estimation windows is exactly 25 percentage points, which triggers the inclusive stability stop. A proposed 25 basis point return buffer is an analyst research control, not an original mandate requirement. The original Meridian objective of CPI plus 4% net over a rolling five-year period remains unverified.

The original mandate’s aggregate issuer constraint is 8%. The provisional 5% MCD ceiling is a separate research assumption, not an established mandate rule. Because look-through exposure, holdings, liquidity, turnover, and other mandate evidence remain incomplete, the permitted MCD allocation is 0.00%.

## AI-assisted scenario analysis

The AI workflow is implemented in `src/ai/workflow.py`. It validates source identifiers, excerpts, cutoff dates, units, numerical bounds, and permitted assumptions before a finding can be reviewed. Human review is required before any scenario can be applied, and the base case is preserved.

The initial Purdue interaction proposed increasing the 45% first-year operating margin to 46%. It was rejected because the response contained technical schema and unit errors. A corrective response proposed a numeric 44% first-year margin with later years unchanged. It passed technical validation, but the cited management guidance did not support treating exactly 44% as a filing-supported forecast. I therefore retained 44% only as an analyst-defined downside stress scenario. It is traceable, separate from management guidance, and cannot bypass the corporate evidence gate.

## Validation and limitations

The final manual runtime test executed 53 tests with zero failures, errors, or skips in 8.586 seconds using Python 3.14.10, Streamlit 1.66.0, pandas 3.0.6, and NumPy 2.5.4. The locked risk-free-rate test changed 5.05% to 4.50%; WACC fell to 5.6039%, conservative value rose to $270.08, and margin of safety improved to 4.70%, while eligibility and the zero MCD allocation remained unchanged. This confirms the predicted direction and decision effect, not investment success.

Important limitations include stale June debt and share-count proxies, an accounting-based debt-cost estimate, high terminal-value dependence, unresolved lease and bridge evidence, incomplete mandate and issuer look-through evidence, and restrictions on redistributing some source archives. Exact historical reproduction may require retained local archives; a clean-user run has not been demonstrated.

## Committee request

I recommend continued research only. Reconsideration should occur at the proposed January 31, 2027 review after current filings, mandate evidence, issuer look-through exposure, liquidity and turnover evidence, and a stable cross-window allocation are documented. The committee should require the stability movement to fall below the inclusive 25-point stop and should evaluate the proposed return buffer before authorizing any MCD implementation.

Supporting evidence is available in the [decision memo](decision-memo.md), [validation and AI-use record](validation-and-ai-use.md), [frozen baseline](../output/frozen-financial-baseline.json), and [locked changed-input record](locked-changed-input-record-2026-12-10.md).
