# Assessment of the Initial Actual Purdue Proposal

**Preserved interaction:** `ai-actual-interaction-2026-12-08.json` (unchanged).

## Technical shortcomings

- `current_assumption` and `proposed_value` were JSON strings rather than numerical values.
- The proposal used `percent` instead of the required `percent_of_revenue` unit.
- It did not separate directly supported filing facts from the analyst scenario assumption.
- It did not limit a filing-based FY2026 observation to a year-one forecast treatment.

The deterministic validator therefore rejected the response. It was not applied.

## Financial shortcomings

The cited 10-Q directly supports only management's qualitative full-year 2026 operating-margin range. It does not identify 46% as a midpoint, predict a five-year operating-margin path, or authorize changing a valuation scenario. A 46% FY2026 margin can be considered only as a clearly labeled analyst scenario assumption after human review; years two through five require separate assumptions and remain unchanged in the corrective request.
