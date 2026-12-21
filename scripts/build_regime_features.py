"""Construct close-observable market features without fitting any model."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import DATA_DIR, CLOSE_PANEL_FILE, ELIGIBILITY_PANEL_FILE

MIN_STOCKS = 100
RETURN_WINDOW = 20
CORRELATION_WINDOW = 60
TRADING_DAYS = 252


def construct_features(close: pd.DataFrame, eligible: pd.DataFrame, spy_close: pd.Series) -> pd.DataFrame:
    if not close.index.equals(eligible.index) or not close.columns.equals(eligible.columns):
        raise ValueError("Stock close and eligibility panels do not align")
    if eligible.isna().any().any():
        raise ValueError("Missing eligibility values")
    for index in (close.index, spy_close.index):
        if not index.is_monotonic_increasing or index.has_duplicates:
            raise ValueError("Input dates must be unique and sorted")
    if not close.index.isin(spy_close.index).all() or not np.isfinite(spy_close).all() or (spy_close <= 0).any():
        raise ValueError("Invalid or missing SPY prices")

    spy_returns = np.log(spy_close).diff()
    market_return = spy_returns.rolling(RETURN_WINDOW).sum().reindex(close.index)
    volatility = (spy_returns.rolling(RETURN_WINDOW).std(ddof=1) * np.sqrt(TRADING_DAYS)).reindex(close.index)
    stock_returns = np.log(close.where(close > 0)).diff().to_numpy(dtype=float)
    eligible_array = eligible.to_numpy(dtype=bool)
    daily_dispersion = np.full(len(close), np.nan)
    correlation = np.full(len(close), np.nan)
    dispersion_counts = np.zeros(len(close), dtype=int)
    correlation_counts = np.zeros(len(close), dtype=int)

    for i in range(len(close)):
        # Only today's eligible stocks and today's known returns.
        mask = eligible_array[i] & np.isfinite(stock_returns[i])
        dispersion_counts[i] = mask.sum()
        if mask.sum() >= MIN_STOCKS:
            daily_dispersion[i] = stock_returns[i, mask].std(ddof=1)

        if i + 1 < CORRELATION_WINDOW:
            continue
        window = stock_returns[i + 1 - CORRELATION_WINDOW:i + 1]
        valid = eligible_array[i] & np.isfinite(window).all(axis=0)
        window = window[:, valid]
        deviation = window.std(axis=0, ddof=1)
        variable = deviation > 1e-12
        n = int(variable.sum())
        correlation_counts[i] = n
        if n < MIN_STOCKS:
            continue
        standardized = (window[:, variable] - window[:, variable].mean(axis=0)) / deviation[variable]
        # Sum of squared column sums gives all pairwise dot products.
        # Subtract the n self-correlations and divide by ordered distinct pairs.
        all_correlations = np.square(standardized.sum(axis=1)).sum() / (CORRELATION_WINDOW - 1)
        correlation[i] = (all_correlations - n) / (n * (n - 1))

    features = pd.DataFrame({
        "return_20": market_return,
        "volatility_20": volatility,
        "correlation_60": correlation,
        "dispersion_20": pd.Series(daily_dispersion, index=close.index).rolling(RETURN_WINDOW).mean(),
        "dispersion_stock_count": dispersion_counts,
        "correlation_stock_count": correlation_counts,
    }, index=close.index)
    return features


def main() -> None:
    benchmark = DATA_DIR / "benchmark" / "spy.parquet"
    output = DATA_DIR / "research" / "regime_features.parquet"
    features = construct_features(pd.read_parquet(CLOSE_PANEL_FILE), pd.read_parquet(ELIGIBILITY_PANEL_FILE), pd.read_parquet(benchmark)["close"])
    columns = ["return_20", "volatility_20", "correlation_60", "dispersion_20"]
    complete = features[columns].notna().all(axis=1)
    features.to_parquet(output)
    paths = [CLOSE_PANEL_FILE, ELIGIBILITY_PANEL_FILE, benchmark, output, Path(__file__)]
    hashes = {}
    for path in paths:
        with path.open("rb") as handle:
            hashes[path.name] = hashlib.file_digest(handle, "sha256").hexdigest()
    meta = {"rows": len(features), "complete_rows": int(complete.sum()),
            "first_complete": str(features.index[complete].min().date()),
            "last_complete": str(features.index[complete].max().date()),
            "missing_from_2001": int((~complete.loc["2001-01-01":]).sum()),
            "input_and_output_sha256": hashes}
    output.with_suffix(".json").write_text(json.dumps(meta, indent=2))
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
