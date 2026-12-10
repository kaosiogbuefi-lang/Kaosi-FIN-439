"""Run one corrective, human-review-pending follow-up against the same Purdue model."""

from __future__ import annotations

from html import unescape
import json
from pathlib import Path
import re
import sys
from typing import Any


CAPSTONE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CAPSTONE / "src"))

from ai.purdue_client import build_filing_prompt, request_purdue_raw_analysis  # noqa: E402
from ai.workflow import SOURCE_REGISTRY, validate_ai_finding  # noqa: E402


SOURCE_ID = "SEC-10Q-2026Q2"
EXCERPT = "The Company expects 2026 operating margin percent to be in the mid-to-high 40% range."


def _source_has_excerpt(path: Path) -> bool:
    text = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", path.read_text(encoding="utf-8")))).strip()
    return EXCERPT in text


def main() -> None:
    source = SOURCE_REGISTRY[SOURCE_ID]
    if not _source_has_excerpt(CAPSTONE / source["path"]):
        raise RuntimeError("Corrective request stopped: archived source evidence did not match.")
    correction = (
        "Your prior response was rejected. Correct these errors: current_assumption and proposed_value MUST be JSON numbers, "
        "not quoted strings; operating margin units MUST be percent_of_revenue; and include directly_supported_facts and "
        "analyst_scenario_assumption as distinct fields. The filing's 2026 guidance is a directly supported fact only. "
        "If you propose a margin adjustment, use operating_margin_year_1 only, explicitly call its proposed numeric value an analyst "
        "scenario assumption, and do not change forecast years two through five. Do not infer an exact midpoint from qualitative guidance."
    )
    prompt = correction + "\n\n" + build_filing_prompt(
        f'Exact filing excerpt: "{EXCERPT}"',
        SOURCE_ID,
        {"operating_margin": 0.45, "operating_margin_year_1": 0.45, "revenue_growth_year_1": 0.03},
    )
    record: dict[str, Any] = {
        "classification": "actual_purdue_ai_corrective_interaction_human_review_pending",
        "prior_record": "output/ai-actual-interaction-2026-12-08.json",
        "source_evidence": {"source_id": SOURCE_ID, **source, "exact_excerpts": [EXCERPT]},
        "prompt_exact": prompt,
        "human_approval": {"status": "pending_user_review", "note": "No AI finding is applied automatically."},
    }
    try:
        raw = request_purdue_raw_analysis(prompt)
        record.update(raw)
        body = json.loads(raw["raw_response"])
        record["model_identifier"] = body.get("model", raw["requested_model"])
        content = body["choices"][0]["message"]["content"]
        record["response_content_exact"] = content
        try:
            proposal = json.loads(content)
            record["proposal"] = proposal
            record["validation"] = validate_ai_finding(proposal)
        except (json.JSONDecodeError, KeyError, IndexError, TypeError) as exc:
            record["validation"] = {"valid": False, "status": "rejected", "errors": [f"Response could not be parsed as required JSON: {type(exc).__name__}: {exc}"], "finding": None}
    except Exception as exc:
        record["execution_failure"] = {"type": type(exc).__name__, "message": str(exc)}
    output = CAPSTONE / "output" / "ai-corrective-interaction-2026-12-08.json"
    output.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
