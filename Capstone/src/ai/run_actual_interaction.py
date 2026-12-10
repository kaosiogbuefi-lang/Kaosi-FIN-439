"""Execute one real, human-review-pending Purdue filing analysis and preserve it."""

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
EXCERPTS = [
    "Operating margin is defined as operating income as a percent of total revenues.",
    "The Company expects 2026 operating margin percent to be in the mid-to-high 40% range.",
]


def _normalized_text(path: Path) -> str:
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", path.read_text(encoding="utf-8")))).strip()


def main() -> None:
    source = SOURCE_REGISTRY[SOURCE_ID]
    source_path = CAPSTONE / source["path"]
    text = _normalized_text(source_path)
    if not all(excerpt in text for excerpt in EXCERPTS):
        raise RuntimeError("Configured source evidence did not match the archived disclosure; no API request was made.")
    evidence = "\n\n".join(f'Exact filing excerpt: "{excerpt}"' for excerpt in EXCERPTS)
    prompt = build_filing_prompt(
        evidence,
        SOURCE_ID,
        {"operating_margin": 0.45, "revenue_growth_year_1": 0.03},
    )
    record: dict[str, Any] = {
        "classification": "actual_purdue_ai_interaction_human_review_pending",
        "source_evidence": {"source_id": SOURCE_ID, **source, "exact_excerpts": EXCERPTS},
        "prompt_exact": prompt,
        "human_approval": {"status": "pending_user_review", "note": "No AI finding is applied automatically."},
    }
    try:
        raw = request_purdue_raw_analysis(prompt)
        record.update(raw)
        parsed_body = json.loads(raw["raw_response"])
        record["model_identifier"] = parsed_body.get("model", raw["requested_model"])
        content = parsed_body["choices"][0]["message"]["content"]
        record["response_content_exact"] = content
        try:
            proposal = json.loads(content)
            record["proposal"] = proposal
            record["validation"] = validate_ai_finding(proposal)
        except (json.JSONDecodeError, KeyError, IndexError, TypeError) as exc:
            record["validation"] = {
                "valid": False,
                "status": "rejected",
                "errors": [f"Response could not be parsed as the required JSON proposal: {type(exc).__name__}: {exc}"],
                "finding": None,
            }
    except Exception as exc:  # Preserve genuine connectivity/service failures for review.
        record["execution_failure"] = {"type": type(exc).__name__, "message": str(exc)}
    output = CAPSTONE / "output" / "ai-actual-interaction-2026-12-08.json"
    output.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
