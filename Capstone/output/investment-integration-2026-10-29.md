# Meridian Investment and Integration Output

**Status:** completed-month historical research; not an executable recommendation.

## Core allocations

- Base: BIL 60.0%, IEF 0.0%, LQD 0.0%, VT 40.0%; expected return 6.91%; volatility 6.04%.
- Stress: BIL 85.0%, IEF 0.0%, LQD 0.0%, VT 15.0%; expected return 6.75%; volatility 1.79%.
- Benchmark (60% VT / 40% LQD, base window): expected return 6.81%; volatility 12.29%; reserve weight 0.0%.
- Largest base-to-stress weight movement: 25.0%; instability flag: True.
- Jointly feasible base-to-stress blend range: 0% to 19% stress blend.

## Transaction-cost treatment

- Base results use a 0 bp overlay. Costs are unverified and adjusted-price returns may already embed fund expenses.
- 0 bp overlay: base feasible; stress feasible.
- 10 bp overlay: base feasible; stress feasible.
- 25 bp overlay: base feasible; stress feasible.
- 50 bp overlay: base feasible; stress feasible.

## Hypothetical MCD research scenarios

Each candidate uses identical weights in both the full 60-month and trailing-36-month MCD-inclusive estimates. `Jointly feasible` means it passes the simplified return and reserve screen in both windows at the 0 bp base overlay; it is still not executable.

| Starting core weights | MCD | 60-month return | 36-month return | Jointly feasible | Direct issuer check |
|---|---:|---:|---:|---:|---:|
| Base 60-month | 0% | 6.91% | 10.72% | True | True |
| Base 60-month | 1% | 6.83% | 10.51% | True | True |
| Base 60-month | 2% | 6.74% | 10.30% | True | True |
| Base 60-month | 3% | 6.65% | 10.09% | True | True |
| Base 60-month | 4% | 6.56% | 9.88% | True | True |
| Base 60-month | 5% | 6.47% | 9.68% | False | True |
| Stress 36-month | 0% | 4.84% | 6.75% | False | True |
| Stress 36-month | 1% | 4.75% | 6.54% | False | True |
| Stress 36-month | 2% | 4.66% | 6.33% | False | True |
| Stress 36-month | 3% | 4.57% | 6.12% | False | True |
| Stress 36-month | 4% | 4.48% | 5.91% | False | True |
| Stress 36-month | 5% | 4.40% | 5.70% | False | True |

## Actual gate

- Actual permitted MCD weight: 0.0%
- Financial action: defer MCD satellite — The deterministic corporate gate permits no MCD allocation; conditional scenarios are research-only.
- System approval: revise — Corporate eligibility is insufficient_evidence; MCD is forced to 0.0%.; Corporate evidence is incomplete/provisional; MCD is forced to 0.0%.
- Look-through MCD exposure, NAV, current holdings, liquidity, turnover, and other mandate evidence are missing; a direct issuer pass is not implementation approval.
