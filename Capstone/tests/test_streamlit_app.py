"""Streamlit UI smoke tests using only synthetic, in-memory review states.

These tests never call Purdue, write an AI record, or approve either preserved
actual interaction.  The approved state is a local AppTest fixture proving the
interface can render the already-guarded separate-scenario path.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

try:
    from streamlit.testing.v1 import AppTest
except ModuleNotFoundError:  # A pure financial-engine interpreter is allowed.
    AppTest = None


APP = ROOT / "app.py"
SYNTHETIC_PROPOSAL = {
    "source_id": "SEC-10Q-2026Q2",
    "supporting_excerpt": "The Company expects 2026 operating margin percent to be in the mid-to-high 40% range.",
    "financial_period": "2026",
    "affected_assumption": "operating_margin_year_1",
    "current_assumption": 0.45,
    "proposed_value": 0.44,
    "units": "percent_of_revenue",
    "financial_rationale": "Synthetic UI fixture; it is not a filing-supported financial conclusion.",
    "uncertainty_limitations": "Synthetic UI fixture used only to exercise the guarded review display.",
    "directly_supported_facts": "The Company expects 2026 operating margin percent to be in the mid-to-high 40% range.",
    "analyst_scenario_assumption": "A year-one-only analyst stress scenario, not management guidance.",
}


@unittest.skipUnless(AppTest is not None, "Streamlit AppTest is unavailable in this interpreter.")
class StreamlitAppTests(unittest.TestCase):
    def make_app(self, proposal=None, review=None):
        app = AppTest.from_file(str(APP))
        if proposal is not None:
            app.session_state["proposal"] = proposal
            app.session_state["proposal_origin"] = "synthetic AppTest fixture"
        if review is not None:
            app.session_state["review"] = review
        app.run(timeout=30)
        self.assertEqual(len(app.exception), 0, [element.value for element in app.exception])
        return app

    def select_page(self, app, page: str) -> None:
        app.radio[0].set_value(page).run(timeout=30)
        self.assertEqual(len(app.exception), 0, f"{page}: {[element.value for element in app.exception]}")

    def test_all_six_navigation_pages_render(self) -> None:
        app = self.make_app()
        for page in (
            "Executive Overview",
            "Corporate Valuation",
            "Portfolio Analysis",
            "AI Scenario Review",
            "Integrated Decision",
            "Validation and Sources",
        ):
            self.select_page(app, page)

    def test_ai_review_synthetic_pending_rejected_corrected_and_approved_states(self) -> None:
        cases = {
            "pending": {"approved": False, "status": "pending_human_review", "reason": "Synthetic pending review."},
            "rejected": {"approved": False, "status": "rejected_by_human", "reason": "Synthetic rejection."},
            "corrected": {"approved": False, "status": "prepared_not_applied", "reason": "Synthetic correction record; no scenario applied."},
            "approved": {"approved": True, "status": "approved_by_human", "human_decision": {"status": "approved", "reviewer": "Synthetic AppTest", "rationale": "Tests rendering only."}},
        }
        for name, review in cases.items():
            with self.subTest(name=name):
                app = self.make_app(SYNTHETIC_PROPOSAL, review)
                self.select_page(app, "AI Scenario Review")


if __name__ == "__main__":
    unittest.main()
