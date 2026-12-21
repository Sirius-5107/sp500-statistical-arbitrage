"""Download and validate a separate SPY market series for regime research."""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yfinance as yf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config import DATA_DIR, CLOSE_PANEL_FILE


def main() -> None:
    output = DATA_DIR / "benchmark" / "spy.parquet"
    if output.exists():
        raise FileExistsError(f"Benchmark snapshot already exists: {output}")
    # A year before the stock panel begins permits trailing features to warm up.
    start, end = "1999-01-01", "2026-07-14"
    raw = yf.download("SPY", start=start, end=end, auto_adjust=True, progress=False)
    if raw.empty:
        raise RuntimeError("No SPY data returned")
    if isinstance(raw.columns, pd.MultiIndex):
        raw = raw.xs("SPY", axis=1, level=-1)
    close = raw["Close"].rename("close").to_frame()
    close.index = pd.DatetimeIndex(close.index).tz_localize(None).normalize()
    close.index.name = "date"
    close = close.sort_index()
    if close.index.has_duplicates or close.close.isna().any() or (close.close <= 0).any():
        raise ValueError("Invalid or duplicate SPY closing prices")
    calendar = pd.read_parquet(CLOSE_PANEL_FILE).index
    missing = calendar.difference(close.index)
    if len(missing):
        raise ValueError(f"SPY missing {len(missing)} stock-panel sessions: {missing[:10].tolist()}")
    output.parent.mkdir(parents=True, exist_ok=True)
    close.to_parquet(output)
    with output.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    metadata = {
        "symbol": "SPY", "source": "Yahoo Finance via yfinance", "auto_adjust": True,
        "requested_start": start, "requested_end_exclusive": end,
        "downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
        "yfinance_version": yf.__version__, "observations": len(close),
        "first_date": str(close.index.min().date()), "last_date": str(close.index.max().date()),
        "missing_panel_sessions": len(missing), "sha256": digest,
    }
    output.with_suffix(".json").write_text(json.dumps(metadata, indent=2))
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
