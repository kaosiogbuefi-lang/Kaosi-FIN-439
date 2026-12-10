"""Build auditable, cutoff-limited monthly adjusted-price research files.

This research utility consumes only the retained Yahoo chart JSON responses.  It
does not retrieve data, change the prior-project files, or modify an investment
model.  Yahoo labels monthly observations with the first calendar day of each
month; each is the provider's monthly close observation for that completed
month.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
SYMBOLS = ("BIL", "IEF", "LQD", "VT", "MCD", "SPY")
UNIVERSE = ("BIL", "IEF", "LQD", "VT", "MCD")
START = "2021-09"
END = "2026-09"


def source_path(symbol: str) -> Path:
    return RAW / f"yahoo-{symbol}-monthly-adjusted-2021-09_to_2026-09.json"


def read_series(symbol: str) -> tuple[dict[str, float], str]:
    path = source_path(symbol)
    if not path.is_file():
        raise FileNotFoundError(
            f"Missing required Yahoo monthly archive for {symbol}: {path}. "
            "Do not substitute current, synthetic, or incomplete data. See data/README.md."
        )
    data = json.loads(path.read_text(encoding="utf-8"))
    result = data["chart"]["result"][0]
    timestamps = result["timestamp"]
    prices = result["indicators"]["adjclose"][0]["adjclose"]
    series: dict[str, float] = {}
    for timestamp, price in zip(timestamps, prices):
        if price is None:
            continue
        month = datetime.fromtimestamp(timestamp, timezone.utc).strftime("%Y-%m")
        if START <= month <= END:
            series[month] = float(price)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return series, digest


def population_covariance(x: list[float], y: list[float]) -> float:
    mean_x = sum(x) / len(x)
    mean_y = sum(y) / len(y)
    return sum((a - mean_x) * (b - mean_y) for a, b in zip(x, y)) / len(x)


def population_variance(x: list[float]) -> float:
    mean_x = sum(x) / len(x)
    return sum((a - mean_x) ** 2 for a in x) / len(x)


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    data: dict[str, dict[str, float]] = {}
    hashes: dict[str, str] = {}
    for symbol in SYMBOLS:
        data[symbol], hashes[symbol] = read_series(symbol)

    expected_months = sorted(data[SYMBOLS[0]])
    expected_count = 61
    if len(expected_months) != expected_count:
        raise ValueError(f"Expected {expected_count} months; received {len(expected_months)}")
    if expected_months[0] != START or expected_months[-1] != END:
        raise ValueError(f"Unexpected coverage: {expected_months[0]} through {expected_months[-1]}")
    for symbol in SYMBOLS:
        if sorted(data[symbol]) != expected_months:
            raise ValueError(f"Date coverage does not align for {symbol}")

    def write_prices(path: Path, symbols: tuple[str, ...]) -> None:
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=("month", *symbols))
            writer.writeheader()
            for month in expected_months:
                writer.writerow({"month": month, **{symbol: f"{data[symbol][month]:.8f}" for symbol in symbols}})

    write_prices(PROCESSED / "monthly-adjusted-prices-2021-09_to_2026-09.csv", SYMBOLS)
    write_prices(PROCESSED / "meridian-aligned-monthly-adjusted-prices-2021-09_to_2026-09.csv", UNIVERSE)

    returns: dict[str, dict[str, float]] = {symbol: {} for symbol in SYMBOLS}
    for symbol in SYMBOLS:
        for prior, current in zip(expected_months, expected_months[1:]):
            returns[symbol][current] = data[symbol][current] / data[symbol][prior] - 1

    return_months = expected_months[1:]
    with (PROCESSED / "monthly-adjusted-returns-2021-10_to_2026-09.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=("month", *SYMBOLS))
        writer.writeheader()
        for month in return_months:
            writer.writerow({"month": month, **{symbol: f"{returns[symbol][month]:.12f}" for symbol in SYMBOLS}})

    mcd_returns = [returns["MCD"][month] for month in return_months]
    spy_returns = [returns["SPY"][month] for month in return_months]
    beta = population_covariance(mcd_returns, spy_returns) / population_variance(spy_returns)
    correlation = population_covariance(mcd_returns, spy_returns) / math.sqrt(
        population_variance(mcd_returns) * population_variance(spy_returns)
    )
    results = {
        "coverage_start": START,
        "coverage_end": END,
        "price_observations": len(expected_months),
        "return_observations": len(return_months),
        "beta": beta,
        "r_squared": correlation * correlation,
        "covariance_mcd_spy": population_covariance(mcd_returns, spy_returns),
        "variance_spy": population_variance(spy_returns),
        "raw_sha256": hashes,
    }
    (PROCESSED / "mcd-beta-monthly-results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
