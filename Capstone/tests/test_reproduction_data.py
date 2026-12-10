"""Focused tests for publication-safe data-bundle validation."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "research" / "verify_reproduction_data.py"
SPEC = importlib.util.spec_from_file_location("verify_reproduction_data", MODULE_PATH)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = validator
SPEC.loader.exec_module(validator)


class ReproductionDataTests(unittest.TestCase):
    def test_retained_bundle_validates_in_archived_mode(self) -> None:
        result = validator.validate_bundle(ROOT, "archived")
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(result["selected_mcd_unadjusted_close"], 257.3800048828125)

    def test_processed_return_reconciliation_rejects_inconsistent_return(self) -> None:
        errors: list[str] = []
        prices = [
            {"month": "2021-09", "MCD": "100", "SPY": "100", "BIL": "100", "IEF": "100", "LQD": "100", "VT": "100"},
            {"month": "2021-10", "MCD": "110", "SPY": "105", "BIL": "100", "IEF": "100", "LQD": "100", "VT": "100"},
        ]
        returns = [{"month": "2021-10", "MCD": "0.05", "SPY": "0.05", "BIL": "0", "IEF": "0", "LQD": "0", "VT": "0"}]
        validator.reconcile_returns(prices, returns, errors)
        self.assertTrue(any("MCD return" in error for error in errors))

    def test_daily_mcd_close_rejects_duplicate_cutoff_observations(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            raw = root / "data" / "raw"
            raw.mkdir(parents=True)
            timestamp = int(datetime(2026, 10, 29, 16, tzinfo=timezone.utc).timestamp())
            payload = {"chart": {"result": [{"timestamp": [timestamp, timestamp], "indicators": {"quote": [{"close": [257.38, 257.38]}]}}]}}
            (raw / "yahoo-MCD-daily-2026-10-29.json").write_text(json.dumps(payload), encoding="utf-8")
            errors: list[str] = []
            self.assertIsNone(validator.validate_daily_mcd_close(root, errors))
            self.assertTrue(any("exactly one" in error for error in errors))

    def test_beta_reconciliation_rejects_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "mcd-beta-monthly-results.json"
            artifact.write_text(json.dumps({"beta": 0.0}), encoding="utf-8")
            returns = [
                {"MCD": "0.01", "SPY": "0.01"},
                {"MCD": "0.04", "SPY": "0.02"},
                {"MCD": "0.02", "SPY": "0.03"},
            ]
            errors: list[str] = []
            validator.reconcile_beta(returns, artifact, errors)
            self.assertTrue(any("beta does not reconcile" in error for error in errors))


if __name__ == "__main__":
    unittest.main()

