"""Execute the Capstone corporate valuation and write reproducible research outputs."""

from __future__ import annotations

import json
import sys
from pathlib import Path


CAPSTONE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CAPSTONE / "src"))

from corporate.fcff_engine import run_corporate_valuation  # noqa: E402


def fmt_currency(value: float) -> str:
    return f"${value:,.2f}"


def main() -> None:
    result = run_corporate_valuation()
    output = CAPSTONE / "output"
    output.mkdir(parents=True, exist_ok=True)
    (output / "corporate-valuation-2026-10-29.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    scenarios = result["scenarios"]
    discount_periods = ", ".join(f"{row['discount_period']:.6f}" for row in scenarios["base"]["rows"])
    lines = [
        "# Meridian Corporate Valuation Output",
        "",
        "**Decision cutoff:** 2026-10-29  ",
        "**Status:** Research-only; not decision-grade.",
        "",
        "## Headline results",
        "",
        f"- WACC: {result['wacc']['wacc']:.4%}",
        f"- Base intrinsic value: {fmt_currency(scenarios['base']['per_share'])} per share",
        f"- Conservative intrinsic value: {fmt_currency(scenarios['conservative']['per_share'])} per share",
        f"- Optimistic intrinsic value: {fmt_currency(scenarios['optimistic']['per_share'])} per share",
        f"- Unadjusted market price: {fmt_currency(result['market_price'])}",
        f"- Conservative margin of safety: {result['margin_of_safety']:.2%}",
        f"- Implied market-price downside/upside: {result['implied_market_price_downside']:.2%}",
        f"- Eligibility status: `{result['eligibility_status']}`",
        "",
        "## Valuation timing",
        "",
        f"- Valuation date: {result['valuation_timing']['valuation_date']}",
        f"- FY2026 remaining stub: {result['valuation_timing']['stub_days']} days ({result['valuation_timing']['stub_year_fraction']:.4%} of the full-year analyst FCFF estimate).",
        f"- Discount periods: {discount_periods} years for FY2026 through FY2030 cash flows.",
        f"- Terminal value date: FY2030 year end; terminal present value uses the FY2030 {scenarios['base']['rows'][-1]['discount_period']:.6f}-year period.",
        "",
        "## Scenario valuation",
        "",
        "| Scenario | Per share | Enterprise value ($M) | Terminal-value contribution |",
        "|---|---:|---:|---:|",
    ]
    for name in ("base", "conservative", "optimistic"):
        value = scenarios[name]
        lines.append(f"| {name.title()} | {fmt_currency(value['per_share'])} | {value['enterprise_value']:,.1f} | {value['terminal_value_contribution']:.1%} |")
    lines.extend([
        "",
        "## Margin-of-safety thresholds",
        "",
        *[f"- Proposed {threshold}: {'Pass' if passed else 'Fail'}" for threshold, passed in result["margin_of_safety_thresholds"].items()],
        "",
        "## Reverse DCF",
        "",
        "The uniform annual shift to all five base-case revenue growth rates needed to match the market price is "
        + ("not bracketed." if result["reverse_dcf_uniform_growth_shift"] is None else f"{result['reverse_dcf_uniform_growth_shift']:+.2%}."),
        "",
        "## Evidence blockers",
        "",
        *[f"- {blocker}" for blocker in result["evidence_blockers"]],
        "",
        "See `corporate-valuation-2026-10-29.json` for forecast rows, bridge, timing fields, and requested sensitivities.",
    ])
    (output / "corporate-valuation-2026-10-29.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print((output / "corporate-valuation-2026-10-29.json").resolve())
    print((output / "corporate-valuation-2026-10-29.md").resolve())


if __name__ == "__main__":
    main()
