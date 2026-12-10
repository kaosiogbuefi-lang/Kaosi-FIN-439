# Human Correction Protocol

Use this only when a reviewer corrects a technically valid AI proposal that is not financially justified as a filing-supported forecast.

Required record: reviewer, rationale, exact directly supported filing fact, explicit `analyst_defined_stress_scenario: true`, affected permitted FCFF driver, proposed numeric value, and units. The record must state that the value is an analyst stress scenario—not management guidance or a filing-derived forecast.

`validate_human_correction` prepares the record but never applies it by itself. Application requires a separate explicit authorization with `status: user_authorized_analyst_stress` and `actor: user` through `run_authorized_analyst_stress_scenario`.

This guarded path is distinct from approving an AI proposal as a filing-supported forecast. It must preserve the original AI interaction and its technical validation, record the rejection of any unsupported filing-supported claim, retain the baseline valuation, and label the recalculated output as an AI-assisted, user-authorized analyst stress scenario. The path cannot clear corporate evidence blockers, mandate restrictions, or portfolio constraints.
