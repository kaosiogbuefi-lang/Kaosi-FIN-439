# Meridian Integrated Financial Decision System
## Decision Memo

### AI use, ownership, and purpose

I used ChatGPT and Codex to organize requirements, repair and test code, document evidence, and draft presentation materials. I used Purdue GenAI Studio to review archived McDonald's disclosures for FCFF assumptions. I remain responsible for the analysis, assumptions, and decision. This project is educational and research-only, not investment advice or trading authorization.

### Recommendation and decision setting

I recommend continued research only. The financial action is **defer the MCD satellite** and the system recommendation is **revise**. No MCD purchase, pilot allocation, or rebalancing should be authorized because corporate evidence, mandate evidence, issuer look-through, and allocation stability remain unresolved.

The Meridian investment committee is the decision-maker. The question is whether a direct McDonald's satellite should be considered alongside the four-ETF core. The historical cutoff is October 29, 2026, and the original horizon is seven years. I propose January 31, 2027 for reconsideration using a separately documented evidence set.

### Corporate valuation

The corrected FCFF model calculates CAPM-based WACC of **6.0583%** using a 5.05% risk-free rate, 0.4373 beta, 3.70% proposed ERP, 4.05% accounting debt-cost proxy, 22% tax, and market-value capital weights. The unadjusted MCD close is **$257.38**. Intrinsic values are **$303.06 base**, **$233.56 conservative**, and **$329.42 optimistic** per share. Conservative margin of safety is **-10.20%**, below the provisional 20% threshold. Terminal value is approximately **85.59%** of conservative enterprise value, so WACC, terminal growth, and forecast assumptions are material risks.

The model values a 63/365 remaining-FY2026 stub followed by full fiscal-year periods. The conservative case uses slower growth, 45% operating margin, higher capex and working-capital investment, and 2% terminal growth. These are analyst scenarios, not reported forecasts.

### Portfolio and integration

Using 60 completed monthly returns, the core remains BIL, IEF, LQD, and VT. The base allocation is **60% BIL and 40% VT**, with modeled return **6.91%** and volatility **6.04%**. Stress is **85% BIL and 15% VT**, with return **6.75%** and volatility **1.79%**. The 40% LQD and 60% VT benchmark is 6.81% return and 12.29% volatility in the base window. In the trailing 36-month stress window, it is **14.09% return and 9.45% volatility**, as shown in the investment output. These estimates do not establish compliance with the original CPI plus 4% rolling-five-year objective.

Base-to-stress movement is **25 percentage points**, triggering the inclusive stability stop. Reconsideration requires the same allocation to pass both estimation windows after transaction costs, movement below 25 percentage points, and the proposed 25 basis-point return buffer. The buffer is an analyst control, not a mandate fact.

Valuation cannot authorize the satellite. Provisional corporate evidence forces actual permitted MCD allocation to **0.00%**. Hypothetical VT-funded cases are research only. The original mandate's **8% aggregate issuer constraint** is distinct from the proposed **5% satellite ceiling**, which is only a research assumption. Unknown look-through exposure prevents testing the 8% constraint.

### AI and cross-component validation

The initial AI proposal raised first-year margin from 45% to 46% from qualitative guidance and was rejected as a filing-supported forecast. The corrective proposal passed technical validation but still treated an exact 44% value as financially supported. I retained 44% only as an analyst-defined first-year downside stress, with later years unchanged.

The December 10 locked test changed risk-free rate from 5.05% to 4.50%. WACC moved to 5.6039%, conservative value to $270.08, and margin of safety to 4.70%, while eligibility, 0% allocation, and both recommendations were unchanged. The prediction was supported. The executed contradiction test also passed: an evidence-failed corporate result forced exactly 0% MCD through integration. See the [locked record](locked-changed-input-record-2026-12-10.md) and [results](../output/locked-changed-input-result-2026-12-10.json).

### Limitations and committee ask

Share count and debt fair value are June proxies, not verified October 29 fully diluted and fair-value observations. Debt cost is accounting-based, not forward marginal borrowing cost. Bridge scope, leases, non-operating assets, issuer data, NAV, holdings, liquidity, turnover, costs, and original mandate terms remain incomplete.

I ask the committee to reconsider on January 31 only after verified cutoff shares, debt value and borrowing cost, an evidence-supported bridge, complete mandate and issuer data, and stable two-window allocation results. Reversal triggers are conservative value of at least **$321.73** at fixed $257.38, or price no higher than **$186.85** at fixed $233.56. A future price change must also recalculate WACC. Until then, research may continue but implementation remains prohibited.

Supporting evidence: [frozen baseline](../output/frozen-financial-baseline.json), [corporate valuation](../output/corporate-valuation-2026-10-29.json), [investment analysis](../output/investment-analysis-2026-10-29.json), [committee framework](../research/committee-decision-framework.md), and [AI correction evidence](../output/ai-proposal-review-and-correction-2026-12-09.md).
