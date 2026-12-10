# Meridian AI Evidence Protocol

## Boundary and purpose

`src/ai/` treats the language model as an untrusted proposer of a narrow FCFF operating scenario. It may propose only `operating_margin` or `revenue_growth_year_1` from an archived, supplied McDonald's filing in the local source registry. It cannot modify WACC, market price, share count, enterprise-to-equity bridge, evidence status, margin-of-safety threshold, portfolio weights, issuer limits, or mandate restrictions.

The historical decision cutoff is October 29, 2026. The validator rejects source records published after that date and requires the proposed excerpt to match the locally archived filing after HTML removal and whitespace normalization.

## Required response fields

The model must return a JSON object with source identifier, exact supporting excerpt, relevant period, affected assumption, current assumption, proposed scenario value and units, rationale, and uncertainty/limitations. A matching excerpt establishes provenance only; it does not establish that the financial interpretation or scenario value is correct.

## Approval and financial path

1. `validate_ai_finding` checks schema, local source existence, publication cutoff, exact excerpt, permitted assumption, current value, unit, numerical bounds, and required explanations.
2. A reviewer must record `approved` or `rejected`, their name, and rationale through `human_review`.
3. Only an approved finding reaches `run_approved_ai_scenario`, which calls `run_corporate_valuation(approved_ai_adjustment=...)`.
4. The FCFF engine retains `base`, `conservative`, and `optimistic` unchanged and adds `ai_validated_conservative`. Its value becomes the traceable decision-scenario value for recalculated MOS and eligibility.
5. The deterministic integration layer reruns using that corporate output. Corporate evidence blockers, the zero-MCD gate, issuer cap, and missing mandate evidence still apply; AI cannot bypass them.

## Purdue API and manual fallback

Preferred access is Purdue GenAI Studio's documented OpenAI-compatible chat-completions endpoint. Set `GENAI_API_KEY` in the process environment (the `.env.example` file is a safe reference template; the current Python module does not auto-load `.env`), then select an authorized model via `GENAI_MODEL`. `request_purdue_analysis` intentionally fails closed when the key is absent.

If API access fails, build the exact prompt with `build_filing_prompt`, paste it into an approved manual interface using only the same supplied filing, and save the exact prompt, pasted response, validator result, and human disposition with `preserve_manual_fallback`. A manual record is not applied until the same validation and approval path succeeds.

`output/ai-development-evidence.json` is explicitly a synthetic test fixture. It is not a successful API call, actual AI research finding, or committee approval.
