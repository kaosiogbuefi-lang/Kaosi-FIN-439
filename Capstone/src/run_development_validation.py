"""Run ordinary development tests and preserve a dated execution record."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys


CAPSTONE = Path(__file__).resolve().parents[1]
command = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
result = subprocess.run(command, cwd=CAPSTONE, capture_output=True, text=True, check=False)
timestamp = datetime.now(timezone.utc)
output_path = CAPSTONE / "output" / f"ordinary-development-validation-{timestamp.date().isoformat()}.json"
record = {
    "classification": "ordinary_development_validation_not_locked_changed_input_test",
    "timestamp_utc": timestamp.isoformat(),
    "command": command,
    "exit_code": result.returncode,
    "stdout": result.stdout,
    "stderr": result.stderr,
}
output_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
summary = next((line.strip() for line in (result.stdout + "\n" + result.stderr).splitlines() if line.strip().startswith("Ran ")), "Test-count summary unavailable")
status = "PASSED" if result.returncode == 0 else "FAILED"
print(f"Ordinary development validation {status}: {summary}")
print(f"Saved validation record: {output_path}")
if result.returncode != 0:
    print(result.stdout, end="")
    print(result.stderr, end="", file=sys.stderr)
raise SystemExit(result.returncode)
