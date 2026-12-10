# System Design — Meridian Integrated Financial Decision System

## Purpose and decision question

The system answers two related committee questions without presupposing their outcomes:

1. Should Meridian consider a **direct McDonald's (MCD) satellite** investment, funded only from the equity allocation, under a hypothetical research branch?
2. Is the integrated system reliable enough for decision use: **approve, revise, defer, or reject**?

The base portfolio remains Project 2's BIL, IEF, LQD, and VT core. MCD is not assumed to be authorized for implementation. The application must present a sandbox result separately from the core model and distinguish a model screen from original-mandate implementation approval.

## Components and material data flow

```text
Primary-source cards + validated AI scenario finding
                 -> repaired MCD FCFF valuation
                 -> corporate evidence/eligibility status, MOS, satellite maximum
                 -> MCD satellite feasibility branch (funded from VT only)
                 -> mandate/implementation gates
                 -> committee action + system decision-use verdict

Core BIL/IEF/LQD/VT portfolio engine --------------------------^ (unchanged core baseline)
```

### Material cross-component inputs

| Output from corporate component | Investment use | Rule |
|---|---|---|
| `corporate_status` (`eligible`, `ineligible`, `insufficient_evidence`, `blocked`) | Enables/disables satellite branch | Any status other than `eligible` sets MCD target and maximum weight to exactly 0.0%. |
| Conservative intrinsic value and market price with common as-of date | Computes margin of safety | Margin of safety must meet the proposed research threshold before MCD can be eligible. |
| Validated FCFF scenario/driver values | Determines valuation range/eligibility | No unvalidated AI or unsupported source may populate a driver. |
| `satellite_maximum` | Feasibility allocation bound | Minimum of 0%, proposed 5%, and hard 8% issuer cap after aggregation; 5% is not mandate language. |
| Evidence/missing-data flags | Implementation/system verdict | Missing liquidity, NAV, current holdings, turnover, or loss-policy evidence cannot become a pass. |

## Financial constraints and proposed assumptions

### Mandatory known mandate constraints

- Retain the core BIL/IEF/LQD/VT model universe and its long-only/full-investment logic.
- A direct non-exempt MCD exposure is subject to the original 8% aggregate single-company cap.
- No borrowing, short sales, or derivatives.
- Preserve reserve, liquidity, payout, turnover, horizon, and loss-provision constraints/statuses from the Meridian mandate; unverified items remain blockers.
- Fund any hypothetical MCD satellite by reducing VT only. Do not let the branch manufacture new total portfolio capital or change BIL/IEF/LQD core weights.

### Proposed research assumptions — not mandate requirements

- **5% satellite limit:** initial research ceiling, below the 8% issuer cap. It needs rationale and 0%/5%/8% sensitivity; it is not implementation authority.
- **20% margin of safety:** initial eligibility threshold, calculated from a clearly defined conservative intrinsic value and common-date market price. It needs a definition and threshold sensitivity; it is not an IPS requirement.

If either proposed assumption is absent, unsupported, or fails sensitivity review, the system must disclose that condition rather than promote the satellite.

## Eligibility and decision rules

1. The corporate module validates sources, units, WACC/share consistency, terminal-growth relation, and valuation calculation.
2. It calculates a conservative margin of safety only from common-as-of inputs.
3. It returns `eligible` only when evidence is complete and the active research gate passes; otherwise it returns a non-eligible state.
4. The integration module is the sole writer of the MCD maximum weight. A non-eligible state means 0.0%; no UI control may override it.
5. If eligible, the satellite branch replaces up to the approved sandbox maximum of VT, runs portfolio/mandate checks, and separately reports unresolved implementation blockers.
6. The final recommendation remains data-driven: a satellite action can be consider/defer/reject, while the system verdict can independently approve/revise/defer/reject decision use.

## Load-bearing AI pathway

The AI function receives only bounded, locally archived filing text and produces a proposed structured operating-driver/scenario finding. Required fields are source identifier, exact supporting excerpt, financial period, affected assumption, current assumption, proposed value and units, financial rationale, and uncertainty/limitations. The source registry rejects publication after the October 29, 2026 cutoff.

An accepted result must pass deterministic schema/citation/source-existence/cutoff/period/unit/current-value/bounds checks and a named human approval with rationale. Citation matching is necessary, not sufficient, evidence of financial correctness. Only then can it create one separate `ai_validated_conservative` scenario for permitted revenue-growth or operating-margin assumptions in the FCFF model. The changed scenario flows through intrinsic value, margin-of-safety, corporate eligibility, satellite bound, and committee decision. It cannot replace the original base/conservative/optimistic cases or override evidence, portfolio, issuer, or mandate gates.

Rejected or challenged AI outputs must leave the operating assumption unchanged and be recorded with the independent correction. API failure uses the professor-permitted manual protocol: exact prompt, pasted response, and validation record; it does not reduce the guard standard.

## Required tests

- Corporate ineligible/source-card failure -> exact 0.0% MCD maximum and no satellite recommendation.
- Eligible corporate output -> satellite remains at or below the active 5% research ceiling and hard aggregated 8% issuer cap.
- MCD allocation above issuer cap -> investment gate blocks it even if valuation is eligible.
- Unsupported/invalid AI output -> cannot change a scenario value.
- Accepted/validated AI finding -> documented scenario change flows through valuation and satellite outcome.
- 5% satellite and 20% MOS threshold sensitivities -> clearly labeled proposed-assumption results.

## System boundary

This design will not claim portfolio implementation authority absent committee universe approval and missing mandate evidence. It will not fabricate data, replace the final decision with an AI output, or infer unprovided loss-policy, liquidity, holdings, NAV, or turnover data.
