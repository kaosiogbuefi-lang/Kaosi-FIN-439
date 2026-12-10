# Open Questions and Blockers

## Financial evidence

| Question | Why it blocks or limits work | Required answer/evidence | Status |
|---|---|---|---|
| What is the capstone as-of date? | Governs valuation, price, WACC, and portfolio evidence alignment | Stated date and data-cutoff policy | Open |
| Which primary MCD filings/market sources may be archived? | Needed for source cards and repaired DCF inputs | Permitted source list/locators and archival plan | Open |
| What share-count convention is approved? | Controls WACC market cap and per-share DCF | Dated diluted-share source and reconciliation | Open |
| What WACC methodology/source conventions will be used? | Professor flagged unsupported WACC | Risk-free rate, beta, ERP, debt cost, tax, capital structure, dates | Open |
| How should debt/cash and financing policy be handled in FCFF bridge? | Avoids double count/inconsistent enterprise-to-equity result | Explicit policy and evidence | Open |
| What constitutes the conservative valuation used for margin of safety? | Needed to define the 20% research gate | Method/case selection and formula | Open |

## Mandate and satellite authority

| Question | Why it matters | Interim system behavior | Status |
|---|---|---|---|
| Is MCD authorized only as a research sandbox, or may it ever be recommended for implementation? | Determines whether a satellite can advance past feasibility | Sandbox only; no implementation claim | Open |
| Is the proposed 5% ceiling acceptable for research sensitivity? | It is below but not derived from the 8% issuer cap | Treat as editable research assumption | Open |
| Is the proposed 20% MOS threshold acceptable for research sensitivity? | It is not an IPS term | Treat as editable research assumption | Open |
| What portfolio NAV and current holdings define payout coverage/turnover? | Cannot calculate $750k payout reserve or 25% turnover | Block implementation approval | Open |
| Are there existing MCD exposures elsewhere to aggregate with the satellite? | 8% cap applies at issuer level | Assume unknown; block implementation approval | Open |
| What are MCD liquidity/redemption/implementation details? | Needed for 90% five-business-day liquidity and trading feasibility | Block implementation approval | Open |
| What does the 10% calendar-year loss provision measure and what happens at breach? | Original mandate leaves it undefined | `Requires CIO clarification` | Open |

## Data, technical, and API access

| Question | Why it matters | Interim system behavior | Status |
|---|---|---|---|
| Are current completed price histories available with raw evidence? | Project 2 default final month is partial and historical | Preserve as historical fixture only | Open |
| How will MCD return/covariance data be sourced point-in-time? | Satellite feasibility needs compatible return data | Do not calculate investable allocation without sourced data | Open |
| Is Purdue GenAI Studio API access/credential available? | Determines API versus documented manual protocol | Design both bounded paths; no live call yet | Open |
| What prompt/data handling restrictions apply? | Filing excerpts and source artifacts need safe, reproducible processing | Submit only permitted excerpts; log prompt/output | Open |
| What repository location and dependency policy apply? | Needed before implementation/cold run | Capstone remains isolated; no commit yet | Open |
| What is the Brightspace due date and exact submission setup? | Assignment page says it controls enforced date | Record when provided; do not infer | Open |

## Recommended resolution order

1. Confirm sandbox/implementation authority and the capstone as-of date.
2. Define WACC, share-count, and conservative-MOS conventions.
3. Obtain mandate/NAV/holdings/loss-policy answers.
4. Confirm permitted data/API access.
5. Only then collect evidence and implement the repaired engines.

