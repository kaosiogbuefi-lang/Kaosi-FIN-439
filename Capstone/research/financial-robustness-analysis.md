# Financial Robustness Analysis

## Purpose and boundary

I tested the corrected October 29, 2026 FCFF valuation and the completed-month portfolio model for sensitivity to material uncertainty. The scenarios are analyst stress tests, not probability forecasts, new financial assumptions, or changes to the frozen baseline.

## Corporate stresses

The largest isolated valuation effects are WACC, terminal growth, and revenue growth. The baseline conservative value is $233.56 per share with a negative 10.20% margin of safety. A 50-basis-point lower WACC produces $266.38 per share, still below the 20% margin-of-safety screen. The adverse combined scenario produces $143.31 per share.

The $1.6B PP&E depreciation and $38.3B debt fair-value disclosures have only one-decimal-billion reporting precision. I therefore tested a $50M reporting-precision range without recasting those values as more precise filed facts. The share-count and capital-cost uncertainties have a much larger practical effect than those two precision ranges.

At the current market price of $257.38, a 20% margin of safety requires conservative intrinsic value of $321.73. At the current conservative value, the maximum eligible price is $186.85. Passing that valuation condition would still not clear the corporate evidence gate or authorize MCD.

## Portfolio safety margins

The 60-month core allocation has 41.5 basis points of modeled return headroom over the 6.5% simplified target. The trailing-36-month allocation has only 24.8 basis points. The reserve cushions are larger, at 57 and 82 percentage points, respectively, because both allocations use substantial BIL weight.

The baseline allocation becomes infeasible after a uniform 50-basis-point reduction in estimated asset returns, although reoptimization finds a higher-volatility 55% BIL / 45% VT allocation. The original base-to-stress movement is exactly 25 percentage points, which triggers the inclusive instability rule. A proposed 25-basis-point research buffer leaves only the base through 7% stress-blend region jointly feasible. This buffer is not an original mandate requirement.

MCD conditional scenarios can be mathematically feasible across both windows at selected weights, but they remain research-only. The actual MCD allocation remains 0.00% because corporate evidence and mandate evidence are incomplete and issuer look-through is unknown.

## Required response

The financial action remains to defer the MCD satellite. The system recommendation remains revise. I would continue evidence collection and robustness monitoring, but I would not recommend implementation or pilot approval while the documented stop conditions remain active.

The reproducible scenario values are in `output/financial-robustness-analysis.json` and `output/financial-robustness-analysis.md`.
