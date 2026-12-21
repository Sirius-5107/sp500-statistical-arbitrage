"""Compare original and timing-corrected engines on identical reconstructed inputs."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from run_timing_only_backtest import load_inputs, run_backtest
from config import BASELINE_PAIRS_FILE, CLOSE_PANEL_FILE, OPEN_PANEL_FILE, ELIGIBILITY_PANEL_FILE


def file_hash(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def load_original(path: Path):
    spec = importlib.util.spec_from_file_location("original_frozen_engine", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Cannot import original engine: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    # Both engines must read the same research data/configuration.
    module.load_inputs = load_inputs
    return module


def check_outputs(folder: Path, metrics: dict) -> dict:
    equity = pd.read_csv(folder / "equity_curve.csv")
    trades = pd.read_csv(folder / "trades.csv")
    positions = pd.read_csv(folder / "daily_positions.csv")
    stacked = positions.melt(id_vars=["date", "pair_id"], value_vars=["ticker_a", "ticker_b"])
    finite_equity = bool(np.isfinite(equity.net_equity).all())
    checks = {
        "equity_finite": finite_equity,
        "entries_after_signals": bool((pd.to_datetime(trades.entry_date) > pd.to_datetime(trades.signal_date)).all()),
        "exits_after_signals": bool((pd.to_datetime(trades.exit_date) > pd.to_datetime(trades.exit_signal_date)).all()),
        "max_five_pairs": bool(equity.active_pairs.max() <= 5),
        "no_overlapping_securities": not bool(stacked.duplicated(["date", "value"]).any()),
        "trade_pnl_equity_difference": float(trades.net_pnl.sum() - (equity.net_equity.iloc[-1] - 1.0)),
        "open_positions_at_end": int(metrics["positions_open_at_dataset_end"]),
    }
    return checks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-engine", type=Path, required=True)
    parser.add_argument("--results-dir", type=Path, required=True)
    args = parser.parse_args()
    results = args.results_dir.resolve()
    if results.exists():
        raise FileExistsError(f"Choose a new results folder: {results}")
    results.mkdir(parents=True)
    original_path = args.original_engine.resolve()
    original = load_original(original_path)
    old = original.run_backtest(BASELINE_PAIRS_FILE, results / "original", "RECONSTRUCTED ORIGINAL ENGINE")
    new = run_backtest(BASELINE_PAIRS_FILE, results / "corrected", "RECONSTRUCTED TIMING-CORRECTED ENGINE")
    original_checks = check_outputs(results / "original", old)
    corrected_checks = check_outputs(results / "corrected", new)
    rows = []
    for key in old:
        a, b = old[key], new.get(key)
        delta = b - a if isinstance(a, (int, float)) and isinstance(b, (int, float)) else None
        rows.append({"metric": key, "original": a, "corrected": b, "difference": delta})
    pd.DataFrame(rows).to_csv(results / "comparison.csv", index=False)
    manifest = {
        "original_engine_sha256": file_hash(original_path),
        "corrected_engine_sha256": file_hash(Path(__file__).with_name("run_timing_only_backtest.py")),
        "input_sha256": {p.name: file_hash(p) for p in (BASELINE_PAIRS_FILE, OPEN_PANEL_FILE, CLOSE_PANEL_FILE, ELIGIBILITY_PANEL_FILE)},
        "original_checks": original_checks,
        "corrected_checks": corrected_checks,
    }
    (results / "comparison_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(pd.DataFrame(rows).to_string(index=False))
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
