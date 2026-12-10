"""Explicit cutoff-date controls for the archived MCD market-price response."""

from __future__ import annotations

import json
from datetime import date, datetime, timezone
from pathlib import Path


def archived_unadjusted_close_evidence(path: str | Path, cutoff: date) -> dict[str, float | str]:
    """Return valuation-ready evidence from the archived Yahoo response.

    Yahoo stores the unadjusted close with binary floating-point precision.  The
    valuation convention uses the two-decimal currency amount after selecting
    the exact cutoff-date ``quote.close`` observation.  Later rows and adjusted
    closes are never inputs to this result.
    """

    provider_close = select_unadjusted_close_as_of(path, cutoff)
    return {
        "cutoff_date": cutoff.isoformat(),
        "field": "quote.close",
        "provider_unadjusted_close": provider_close,
        "valuation_price_rounded_usd": round(provider_close, 2),
        "rounding": "Rounded to two decimal USD cents from the archived provider value.",
    }


def select_unadjusted_close_as_of(path: str | Path, cutoff: date) -> float:
    """Return the exact cutoff-date unadjusted close and ignore later rows.

    The archived Yahoo payload can contain a response-boundary observation after
    the requested date.  This function selects only ``quote.close`` on the
    requested calendar date, never ``adjclose`` and never a later observation.
    """
    archive = Path(path)
    if not archive.is_file():
        raise FileNotFoundError(
            f"Archived MCD daily-price response is missing: {archive}. "
            "See data/README.md for exact-archive and reconstructed-data procedures."
        )
    payload = json.loads(archive.read_text(encoding="utf-8"))["chart"]["result"][0]
    closes = payload["indicators"]["quote"][0]["close"]
    matches = [
        float(close)
        for timestamp, close in zip(payload["timestamp"], closes)
        if datetime.fromtimestamp(timestamp, timezone.utc).date() == cutoff and close is not None
    ]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one unadjusted close for {cutoff.isoformat()}, found {len(matches)}.")
    return matches[0]
