"""Synthetic trading paths for the unconditional-control rules."""
import numpy as np
import pandas as pd
import pytest

from test_entry_timing import engine


def run_path(tmp_path, monkeypatch, dates, z, selections, missing_open=(), missing_close=(), **kwargs):
    dates = pd.to_datetime(dates)
    close = pd.DataFrame({"A": 100 * np.exp(np.array(z) * .01), "B": 100.}, index=dates)
    opens = close.copy()
    for i in missing_open:
        opens.iloc[i, 0] = np.nan
    for i in missing_close:
        close.iloc[i, 0] = np.nan
    eligibility = pd.DataFrame(True, index=dates, columns=["A", "B"])
    pairs = pd.DataFrame([{"pair_id": "A__B", "ticker_1": "A", "ticker_2": "B",
                           "dependent_ticker": "A", "independent_ticker": "B", "sector": "test",
                           "selection_date": pd.Timestamp(d), "alpha": 0., "hedge_ratio": 1.,
                           "spread_mean": 0., "spread_std": .01, "baseline_fdr_pvalue": .01}
                          for d in selections])
    monkeypatch.setattr(engine, "load_inputs", lambda *_: (pairs, opens, close, eligibility))
    metrics = engine.run_backtest(results_dir=tmp_path, **kwargs)
    orders = pd.read_csv(tmp_path / "orders.csv") if metrics["trade_count"] else None
    trades = pd.read_csv(tmp_path / "trades.csv") if metrics["trade_count"] else None
    equity = pd.read_csv(tmp_path / "equity_curve.csv")
    return metrics, orders, trades, equity


def test_jump_over_stop_needs_reset(tmp_path, monkeypatch):
    dates = pd.bdate_range("2026-02-02", periods=7)
    m, _, t, _ = run_path(tmp_path, monkeypatch, dates, [1.8, 4.8, 3.8, 1.8, 2.5, 0., 0.], ["2026-01-30"])
    assert m["trade_count"] == 1
    assert t.loc[0, "signal_date"] == str(dates[4].date())


def test_blocked_state_survives_refresh(tmp_path, monkeypatch):
    dates = ["2026-02-26", "2026-02-27", "2026-03-02", "2026-03-03", "2026-03-04", "2026-03-05", "2026-03-06"]
    m, _, t, _ = run_path(tmp_path, monkeypatch, dates, [4.8, 3.8, 3.5, 1.8, 2.5, 0., 0.], ["2026-01-30", "2026-02-27"])
    assert m["trade_count"] == 1
    assert t.loc[0, "signal_date"] == "2026-03-04"


def test_first_selection_close_can_signal(tmp_path, monkeypatch):
    dates = ["2026-01-30", "2026-02-02", "2026-02-03", "2026-02-04"]
    m, _, t, e = run_path(tmp_path, monkeypatch, dates, [2.5, 0., 0., 0.], ["2026-01-30"])
    assert m["trade_count"] == 1
    assert t.loc[0, "entry_date"] == "2026-02-02"
    assert e.iloc[0].net_equity == 1
    assert m["total_return"] == pytest.approx(t.loc[0, "net_pnl"])


def test_missing_prices_keep_marks_and_latch_exit(tmp_path, monkeypatch):
    dates = pd.bdate_range("2026-02-02", periods=6)
    m, o, t, e = run_path(tmp_path, monkeypatch, dates, [2.5, 3., 0., 4.8, 0., 0.], ["2026-01-30"], missing_open=(2, 3), missing_close=(2,))
    assert m["trade_count"] == 1
    assert t.loc[0, "exit_reason"] == "data_failure"
    assert t.loc[0, "exit_signal_date"] == str(dates[2].date())
    assert t.loc[0, "exit_date"] == str(dates[4].date())
    assert e.stale_close_marks.sum() == 1
    assert e.stale_open_marks.sum() == 2
    assert np.isfinite(e.net_equity).all()
    assert np.isfinite(t.borrow_cost).all()
    assert len(o) == 4
    assert m["total_return"] == pytest.approx(t.loc[0, "net_pnl"])


def test_missed_open_consumes_touch(tmp_path, monkeypatch):
    dates = pd.bdate_range("2026-02-02", periods=7)
    m, _, t, _ = run_path(tmp_path, monkeypatch, dates, [2.5, 3., 3., 1.8, 2.5, 0., 0.], ["2026-01-30"], missing_open=(1,))
    assert m["trade_count"] == 1
    assert t.loc[0, "signal_date"] == str(dates[4].date())


def test_lower_entry_threshold_and_reset(tmp_path, monkeypatch):
    dates = pd.bdate_range("2026-02-02", periods=8)
    m, _, t, _ = run_path(tmp_path, monkeypatch, dates,
                          [4.8, 1.8, 1.4, 1.6, 0., 0., 0., 0.],
                          ["2026-01-30"], entry_threshold=1.5)
    assert m["trade_count"] == 1
    assert t.loc[0, "signal_date"] == str(dates[3].date())


def test_expiry_disabled_retains_open_position_but_never_enters_unqualified(tmp_path, monkeypatch):
    dates = ["2026-02-25", "2026-02-26", "2026-02-27", "2026-03-02", "2026-03-03", "2026-03-04", "2026-03-05", "2026-03-06"]
    z = [2.5, 2.5, 2.5, 1.7, 0., 0., 2.5, 0.]
    _, _, on, _ = run_path(tmp_path / "on", monkeypatch, dates, z, ["2026-01-30"])
    m, _, off, _ = run_path(tmp_path / "off", monkeypatch, dates, z, ["2026-01-30"], expire_on_qualification_loss=False)
    assert on.loc[0,"exit_reason"] == "qualification_expiry"
    assert on.loc[0,"exit_date"] == "2026-03-02"
    assert off.loc[0,"exit_reason"] == "mean_reversion"
    assert off.loc[0,"exit_date"] == "2026-03-04"
    assert m["trade_count"] == 1


def test_expiry_disabled_still_stops(tmp_path, monkeypatch):
    dates = ["2026-02-25", "2026-02-26", "2026-02-27", "2026-03-02", "2026-03-03", "2026-03-04"]
    m, _, t, _ = run_path(tmp_path, monkeypatch, dates, [2.5,2.5,2.5,4.5,4.5,0.], ["2026-01-30"], expire_on_qualification_loss=False)
    assert m["trade_count"] == 1
    assert t.loc[0,"exit_reason"] == "stop_loss"
    assert t.loc[0,"exit_date"] == "2026-03-03"


def test_cash_reference_cannot_submit_pretest_signal(tmp_path, monkeypatch):
    dates=pd.bdate_range("2026-02-02",periods=6)
    m, _, t, e=run_path(tmp_path,monkeypatch,dates,[2.5,1.,2.5,0.,0.,0.],
                       ["2026-01-30"],evaluation_start=dates[0],first_signal_date=dates[1])
    assert m["trade_count"]==1
    assert t.loc[0,"signal_date"]==str(dates[2].date())
    assert t.loc[0,"entry_date"]==str(dates[3].date())
    assert e.iloc[0].net_equity==1 and e.iloc[0].active_pairs==0
