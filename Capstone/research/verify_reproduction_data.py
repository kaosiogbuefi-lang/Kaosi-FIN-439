"""Validate Meridian source and processed data without retrieving market data.

Archived mode checks the retained data bundle against frozen checksums.
Reconstructed mode checks the same required structure and calculations but does
not claim equality with the retained historical archive.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any


CAPSTONE = Path(__file__).resolve().parents[1]
MONTHLY_SYMBOLS = ("BIL", "IEF", "LQD", "VT", "MCD", "SPY")
ALIGNED_SYMBOLS = ("BIL", "IEF", "LQD", "VT", "MCD")
START_MONTH = "2021-09"
END_MONTH = "2026-09"
CUTOFF = date(2026, 10, 29)
RETURN_TOLERANCE = 1e-9
BETA_TOLERANCE = 1e-10


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def expected_months() -> list[str]:
    months: list[str] = []
    year, month = 2021, 9
    while (year, month) <= (2026, 9):
        months.append(f"{year:04d}-{month:02d}")
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return months


def finite_number(value: Any) -> float:
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("value is not finite")
    return number


def csv_rows(path: Path, errors: list[str], label: str) -> list[dict[str, str]]:
    if not path.is_file():
        errors.append(f"Missing {label}: {path.relative_to(path.parents[2])}")
        return []
    with path.open(newline="", encoding="utf-8-sig") as source:
        rows = list(csv.DictReader(source))
    if not rows:
        errors.append(f"{label} is empty.")
    return rows


def validate_month_sequence(months: list[str], expected: list[str], errors: list[str], label: str) -> None:
    if len(months) != len(set(months)):
        errors.append(f"{label} contains duplicate month observations.")
    if months != expected:
        errors.append(f"{label} must contain consecutive completed months from {expected[0]} through {expected[-1]}.")


def validate_monthly_raw(capstone: Path, errors: list[str]) -> dict[str, list[float]]:
    raw = capstone / "data" / "raw"
    expected = expected_months()
    prices: dict[str, list[float]] = {}
    for symbol in MONTHLY_SYMBOLS:
        path = raw / f"yahoo-{symbol}-monthly-adjusted-2021-09_to_2026-09.json"
        if not path.is_file():
            errors.append(f"Missing raw monthly archive: data/raw/{path.name}")
            continue
        try:
            result = json.loads(path.read_text(encoding="utf-8"))["chart"]["result"][0]
            timestamps = result["timestamp"]
            values = result["indicators"]["adjclose"][0]["adjclose"]
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as error:
            errors.append(f"Raw monthly archive for {symbol} has an invalid Yahoo chart structure: {error}")
            continue
        if len(timestamps) != len(values):
            errors.append(f"Raw monthly archive for {symbol} has unequal timestamp and adjusted-close lengths.")
            continue
        month_values: dict[str, float] = {}
        duplicate_month = False
        for timestamp, value in zip(timestamps, values):
            month = datetime.fromtimestamp(timestamp, timezone.utc).strftime("%Y-%m")
            if month < START_MONTH or month > END_MONTH:
                continue
            if month in month_values:
                duplicate_month = True
                continue
            try:
                number = finite_number(value)
                if number <= 0:
                    raise ValueError("adjusted close must be positive")
            except (TypeError, ValueError) as error:
                errors.append(f"Raw monthly archive for {symbol} has an invalid adjusted close for {month}: {error}")
                continue
            month_values[month] = number
        if duplicate_month:
            errors.append(f"Raw monthly archive for {symbol} contains duplicate completed-month observations.")
        months = sorted(month_values)
        validate_month_sequence(months, expected, errors, f"Raw monthly archive for {symbol}")
        if months == expected:
            prices[symbol] = [month_values[month] for month in expected]
    return prices


def validate_daily_mcd_close(capstone: Path, errors: list[str]) -> float | None:
    path = capstone / "data" / "raw" / "yahoo-MCD-daily-2026-10-29.json"
    if not path.is_file():
        errors.append(f"Missing raw MCD daily archive: data/raw/{path.name}")
        return None
    try:
        result = json.loads(path.read_text(encoding="utf-8"))["chart"]["result"][0]
        timestamps = result["timestamp"]
        closes = result["indicators"]["quote"][0]["close"]
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as error:
        errors.append(f"Raw MCD daily archive has an invalid Yahoo chart structure: {error}")
        return None
    if len(timestamps) != len(closes):
        errors.append("Raw MCD daily archive has unequal timestamp and unadjusted-close lengths.")
        return None
    matches: list[float] = []
    for timestamp, close in zip(timestamps, closes):
        observation_date = datetime.fromtimestamp(timestamp, timezone.utc).date()
        if observation_date == CUTOFF:
            try:
                number = finite_number(close)
                if number <= 0:
                    raise ValueError("unadjusted close must be positive")
                matches.append(number)
            except (TypeError, ValueError) as error:
                errors.append(f"MCD October 29 unadjusted close is invalid: {error}")
    if len(matches) != 1:
        errors.append(f"Raw MCD daily archive must contain exactly one October 29, 2026 unadjusted close; found {len(matches)}.")
        return None
    return matches[0]


def validate_alfred(capstone: Path, errors: list[str]) -> None:
    path = capstone / "data" / "raw" / "alfred-dgs10-vintage-2026-10-29.csv"
    rows = csv_rows(path, errors, "ALFRED DGS10 archive")
    if not rows:
        return
    date_column, value_column = "observation_date", "DGS10_20261029"
    if any(column not in rows[0] for column in (date_column, value_column)):
        errors.append("ALFRED DGS10 archive has unexpected columns.")
        return
    observations: list[tuple[date, float]] = []
    for row in rows:
        try:
            observed = date.fromisoformat(row[date_column])
        except (TypeError, ValueError):
            errors.append("ALFRED DGS10 archive contains an invalid observation date.")
            continue
        if row[value_column] in ("", "."):
            continue
        try:
            observations.append((observed, finite_number(row[value_column])))
        except (TypeError, ValueError):
            errors.append(f"ALFRED DGS10 archive has an invalid value on {observed.isoformat()}.")
    eligible = [(observed, value) for observed, value in observations if observed <= CUTOFF]
    if not eligible:
        errors.append("ALFRED DGS10 archive has no populated observation available by the cutoff.")
        return
    latest_date, latest_value = max(eligible)
    if latest_date != date(2026, 10, 28) or not math.isclose(latest_value, 5.05, abs_tol=1e-12):
        errors.append("ALFRED DGS10 archive does not reproduce the selected October 28, 2026 5.05% observation.")


def validate_processed_data(capstone: Path, raw_prices: dict[str, list[float]], errors: list[str]) -> None:
    processed = capstone / "data" / "processed"
    expected = expected_months()
    full_path = processed / "monthly-adjusted-prices-2021-09_to_2026-09.csv"
    aligned_path = processed / "meridian-aligned-monthly-adjusted-prices-2021-09_to_2026-09.csv"
    return_path = processed / "monthly-adjusted-returns-2021-10_to_2026-09.csv"
    beta_path = processed / "mcd-beta-monthly-results.json"
    full_rows = csv_rows(full_path, errors, "processed full price dataset")
    aligned_rows = csv_rows(aligned_path, errors, "processed aligned price dataset")
    return_rows = csv_rows(return_path, errors, "processed return dataset")
    if not beta_path.is_file():
        errors.append(f"Missing processed beta artifact: {beta_path.relative_to(capstone)}")
    if full_rows:
        validate_processed_price_rows(full_rows, MONTHLY_SYMBOLS, expected, errors, "Processed full price dataset")
    if aligned_rows:
        validate_processed_price_rows(aligned_rows, ALIGNED_SYMBOLS, expected, errors, "Processed aligned price dataset")
    if return_rows:
        validate_return_rows(return_rows, errors)
    if full_rows and return_rows:
        reconcile_returns(full_rows, return_rows, errors)
    if raw_prices and full_rows:
        reconcile_raw_and_processed_prices(raw_prices, full_rows, errors)
    if return_rows and beta_path.is_file():
        reconcile_beta(return_rows, beta_path, errors)


def validate_processed_price_rows(rows: list[dict[str, str]], symbols: tuple[str, ...], expected: list[str], errors: list[str], label: str) -> None:
    required = ("month", *symbols)
    if any(column not in rows[0] for column in required):
        errors.append(f"{label} is missing a required column.")
        return
    validate_month_sequence([row["month"] for row in rows], expected, errors, label)
    for row_number, row in enumerate(rows, start=2):
        for symbol in symbols:
            try:
                value = finite_number(row[symbol])
                if value <= 0:
                    raise ValueError("price must be positive")
            except (KeyError, TypeError, ValueError) as error:
                errors.append(f"{label} has invalid {symbol} price at row {row_number}: {error}")


def validate_return_rows(rows: list[dict[str, str]], errors: list[str]) -> None:
    required = ("month", *MONTHLY_SYMBOLS)
    if any(column not in rows[0] for column in required):
        errors.append("Processed return dataset is missing a required column.")
        return
    validate_month_sequence([row["month"] for row in rows], expected_months()[1:], errors, "Processed return dataset")
    for row_number, row in enumerate(rows, start=2):
        for symbol in MONTHLY_SYMBOLS:
            try:
                finite_number(row[symbol])
            except (KeyError, TypeError, ValueError) as error:
                errors.append(f"Processed return dataset has invalid {symbol} return at row {row_number}: {error}")


def reconcile_returns(price_rows: list[dict[str, str]], return_rows: list[dict[str, str]], errors: list[str]) -> None:
    if len(price_rows) != len(return_rows) + 1:
        errors.append("Processed returns do not have exactly one fewer row than processed prices.")
        return
    for previous, current, returned in zip(price_rows, price_rows[1:], return_rows):
        if current["month"] != returned["month"]:
            errors.append("Processed return dates do not align with processed price dates.")
            return
        for symbol in MONTHLY_SYMBOLS:
            try:
                expected = finite_number(current[symbol]) / finite_number(previous[symbol]) - 1
                actual = finite_number(returned[symbol])
            except (KeyError, TypeError, ValueError):
                continue
            if not math.isclose(actual, expected, abs_tol=RETURN_TOLERANCE):
                errors.append(f"Processed {symbol} return for {returned['month']} does not reconcile to processed prices.")
                return


def reconcile_raw_and_processed_prices(raw_prices: dict[str, list[float]], rows: list[dict[str, str]], errors: list[str]) -> None:
    if len(rows) != len(expected_months()):
        return
    for index, row in enumerate(rows):
        for symbol, values in raw_prices.items():
            try:
                processed = finite_number(row[symbol])
            except (KeyError, TypeError, ValueError):
                continue
            if not math.isclose(processed, values[index], abs_tol=1e-8):
                errors.append(f"Processed {symbol} price for {row['month']} does not reconcile to the raw archive.")
                return


def population_covariance(left: list[float], right: list[float]) -> float:
    left_mean, right_mean = sum(left) / len(left), sum(right) / len(right)
    return sum((a - left_mean) * (b - right_mean) for a, b in zip(left, right)) / len(left)


def reconcile_beta(return_rows: list[dict[str, str]], path: Path, errors: list[str]) -> None:
    try:
        result = json.loads(path.read_text(encoding="utf-8"))
        mcd = [finite_number(row["MCD"]) for row in return_rows]
        spy = [finite_number(row["SPY"]) for row in return_rows]
        calculated = population_covariance(mcd, spy) / population_covariance(spy, spy)
        recorded = finite_number(result["beta"])
    except (KeyError, TypeError, ValueError, ZeroDivisionError, json.JSONDecodeError) as error:
        errors.append(f"Processed beta artifact is invalid: {error}")
        return
    if not math.isclose(calculated, recorded, abs_tol=BETA_TOLERANCE):
        errors.append("Processed beta does not reconcile to the underlying MCD and SPY returns.")


def validate_archived_hashes(capstone: Path, errors: list[str]) -> None:
    record_path = capstone / "output" / "baseline-file-checksums.json"
    if not record_path.is_file():
        errors.append("Missing output/baseline-file-checksums.json for exact-archive verification.")
        return
    record = json.loads(record_path.read_text(encoding="utf-8"))
    for entry in record.get("files", []):
        relative = Path(entry["path"])
        if not str(relative).startswith("data/"):
            continue
        path = capstone / relative
        if not path.is_file():
            errors.append(f"Checksum-covered data file is missing: {relative}")
        elif sha256(path) != entry["sha256"]:
            errors.append(f"Checksum mismatch: {relative}. This is not the exact retained archive bundle.")


def validate_bundle(capstone: Path, mode: str) -> dict[str, Any]:
    errors: list[str] = []
    raw_prices = validate_monthly_raw(capstone, errors)
    selected_close = validate_daily_mcd_close(capstone, errors)
    validate_alfred(capstone, errors)
    validate_processed_data(capstone, raw_prices, errors)
    if mode == "archived":
        validate_archived_hashes(capstone, errors)
    return {"mode": mode, "valid": not errors, "decision_cutoff": CUTOFF.isoformat(), "selected_mcd_unadjusted_close": selected_close, "errors": errors}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("archived", "reconstructed"), required=True)
    args = parser.parse_args()
    result = validate_bundle(CAPSTONE, args.mode)
    print(json.dumps(result, indent=2))
    if not result["valid"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

