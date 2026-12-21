"""Regression tests for information available when executing next-open orders."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest


ENGINE = Path(__file__).resolve().parents[1] / "scripts" / "run_baseline_backtest.py"
spec = importlib.util.spec_from_file_location("timing_test_engine", ENGINE)
engine = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = engine
spec.loader.exec_module(engine)


@pytest.mark.parametrize("eligible_at_signal,eligible_at_execution,expected_count", [
    (True, True, 1),
    (True, False, 1),
    (False, True, 0),
])
def test_entry_only_uses_known_eligibility(tmp_path, monkeypatch,
                                           eligible_at_signal,
                                           eligible_at_execution, expected_count):
    dates = pd.to_datetime(["2026-02-02", "2026-02-03", "2026-02-04", "2026-02-05"])
    # Divergence at the first close; convergence at the following close.
    close = pd.DataFrame({"A": [100 * np.exp(.025), 100., 100., 100.],
                          "B": [100.] * 4}, index=dates)
    opens = close.copy()
    opens.loc[dates[1], "A"] = close.loc[dates[0], "A"]
    eligibility = pd.DataFrame(True, index=dates, columns=["A", "B"])
    eligibility.loc[dates[0], "A"] = eligible_at_signal
    eligibility.loc[dates[1], "A"] = eligible_at_execution
    pairs = pd.DataFrame([{
        "pair_id": "A__B", "ticker_1": "A", "ticker_2": "B",
        "dependent_ticker": "A", "independent_ticker": "B", "sector": "test",
        "selection_date": pd.Timestamp("2026-01-30"), "alpha": 0.,
        "hedge_ratio": 1., "spread_mean": 0., "spread_std": .01,
        "baseline_fdr_pvalue": .01,
    }])
    monkeypatch.setattr(engine, "load_inputs", lambda *_: (pairs, opens, close, eligibility))
    metrics = engine.run_backtest(results_dir=tmp_path)
    assert metrics["trade_count"] == expected_count
    if expected_count:
        trades = pd.read_csv(tmp_path / "trades.csv")
        assert trades.loc[0, "signal_date"] == "2026-02-02"
        assert trades.loc[0, "entry_date"] == "2026-02-03"
        assert trades.loc[0, "exit_date"] == "2026-02-04"
        assert trades.loc[0, "execution_cost"] > 0
        assert trades.loc[0, "borrow_cost"] > 0
        assert metrics["total_return"] == pytest.approx(trades.loc[0, "net_pnl"])
