"""Minimal Purdue GenAI Studio adapter. It never stores credentials."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any
from urllib.request import Request, urlopen


Purdue_ENDPOINT = "https://genai.rcac.purdue.edu/api/chat/completions"


def api_access_status() -> dict[str, Any]:
    """Report configuration state without exposing a credential."""
    return {
        "preferred_route": "Purdue GenAI Studio OpenAI-compatible API",
        "endpoint": Purdue_ENDPOINT,
        "credentials_available": bool(os.getenv("GENAI_API_KEY")),
        "model": os.getenv("GENAI_MODEL", "gpt-oss:120b"),
        "backend": os.getenv("GENAI_BACKEND", "vllm"),
    }


def build_filing_prompt(source_text: str, source_id: str, current_assumptions: dict[str, float]) -> str:
    """Create the exact constrained prompt used by the API or manual fallback."""
    schema = {
        "source_id": source_id,
        "supporting_excerpt": "exact excerpt copied from supplied source",
        "financial_period": "period stated in source",
        "affected_assumption": "operating_margin, operating_margin_year_1, or revenue_growth_year_1",
        "current_assumption": 0.0,
        "proposed_value": 0.0,
        "units": "percent_of_revenue or percent",
        "financial_rationale": "brief evidence-linked rationale",
        "uncertainty_limitations": "brief limitations",
        "directly_supported_facts": "facts directly stated in the filing only",
        "analyst_scenario_assumption": "clearly label the proposed value as an analyst scenario assumption",
    }
    return (
        "You are a constrained financial-disclosure analyst. Use only the supplied archived filing text. "
        "Do not use outside knowledge or information after 2026-10-29. Return one JSON object and no markdown. "
        "You may propose only operating_margin, operating_margin_year_1, or revenue_growth_year_1. "
        "Use JSON numbers (not strings) for current_assumption and proposed_value. Quote an exact supporting excerpt. "
        "A proposal is not an approval or a statement of financial correctness.\n"
        f"Current conservative assumptions: {json.dumps(current_assumptions, sort_keys=True)}\n"
        f"Required JSON shape: {json.dumps(schema, sort_keys=True)}\n"
        f"Source identifier: {source_id}\nSupplied filing text:\n{source_text}"
    )


def request_purdue_raw_analysis(prompt: str, timeout_seconds: int = 120) -> dict[str, Any]:
    """Call Purdue and return the unmodified service response plus non-secret metadata."""
    key = os.getenv("GENAI_API_KEY")
    if not key:
        raise RuntimeError("GENAI_API_KEY is not set. Use the documented manual fallback or supply Purdue credentials.")
    model = os.getenv("GENAI_MODEL", "gpt-oss:120b")
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "response_format": {"type": "json_object"},
    }
    request = Request(
        Purdue_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=timeout_seconds) as response:  # nosec B310: fixed documented HTTPS endpoint
        raw_response = response.read().decode("utf-8")
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "endpoint": Purdue_ENDPOINT,
        "requested_model": model,
        "raw_response": raw_response,
    }


def request_purdue_analysis(prompt: str, timeout_seconds: int = 120) -> dict[str, Any]:
    """Call Purdue and parse the model's required JSON-object content."""
    raw = request_purdue_raw_analysis(prompt, timeout_seconds)
    body = json.loads(raw["raw_response"])
    content = body["choices"][0]["message"]["content"]
    return json.loads(content)
