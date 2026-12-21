"""Regime gating is an entry-time decision, not a change to exit logic."""
import numpy as np
import pandas as pd
import pytest
from test_control_v2 import run_path


def test_gate_block_consumes_first_touch(tmp_path, monkeypatch):
    dates=pd.bdate_range("2026-02-02",periods=7)
    gate=pd.Series([False,True,True,True,True,True,True],index=dates)
    m,_,t,_=run_path(tmp_path,monkeypatch,dates,[2.5,3.,1.,2.5,.1,0.,0.],
                    ["2026-01-30"],entry_gate=gate)
    assert m["trade_count"]==1
    assert t.loc[0,"signal_date"]==str(dates[3].date())
    audit=pd.read_csv(tmp_path/"gate_signals.csv")
    assert audit.allowed.tolist()==[False,True]


def test_existing_exit_ignores_gate_and_signal_date_controls_fill(tmp_path,monkeypatch):
    dates=pd.to_datetime(["2026-12-31","2027-01-04","2027-01-05","2027-01-06","2027-01-07"])
    gate=pd.Series([True,False,False,False,False],index=dates)
    m,_,t,_=run_path(tmp_path,monkeypatch,dates,[2.5,3.,0.,0.,0.],
                    ["2026-12-31"],entry_gate=gate)
    assert m["trade_count"]==1
    assert t.loc[0,"signal_date"]=="2026-12-31"
    assert t.loc[0,"entry_date"]=="2027-01-04"
    assert t.loc[0,"exit_date"]=="2027-01-06"
    assert t.loc[0,"exit_reason"]=="mean_reversion"


def test_always_block_and_incomplete_gate(tmp_path,monkeypatch):
    dates=pd.bdate_range("2026-02-02",periods=4)
    m,_,_,e=run_path(tmp_path/"blocked",monkeypatch,dates,[2.5,0.,0.,0.],
                    ["2026-01-30"],entry_gate=pd.Series(False,index=dates))
    assert m["trade_count"]==0 and (e.net_equity==1).all() and (e.active_pairs==0).all()
    audit=pd.read_csv(tmp_path/"blocked"/"gate_signals.csv")
    assert audit.allowed.tolist()==[False]
    with pytest.raises(ValueError,match="Entry gate"):
        run_path(tmp_path/"missing",monkeypatch,dates,[2.5,0.,0.,0.],
                 ["2026-01-30"],entry_gate=pd.Series(True,index=dates[:-1]))
    with pytest.raises(ValueError,match="Entry gate"):
        run_path(tmp_path/"nonbool",monkeypatch,dates,[2.5,0.,0.,0.],
                 ["2026-01-30"],entry_gate=pd.Series(1,index=dates))


def test_always_allow_identity(tmp_path,monkeypatch):
    dates=pd.bdate_range("2026-02-02",periods=5)
    args=(monkeypatch,dates,[2.5,0.,0.,0.,0.],["2026-01-30"])
    run_path(tmp_path/"default",*args)
    run_path(tmp_path/"allowed",*args,entry_gate=pd.Series(True,index=dates))
    for n in ("orders.csv","trades.csv","daily_positions.csv","equity_curve.csv","performance_metrics.json"):
        assert (tmp_path/"default"/n).read_bytes()==(tmp_path/"allowed"/n).read_bytes()


def test_circular_bootstrap_preserves_pairing():
    from scripts.run_regime_evaluation import circular_sums,paired_bootstrap
    x=np.array([1.,2.,3.,4.])
    np.testing.assert_allclose(circular_sums(x,3),[6.,9.,8.,7.])
    base=np.array([.01,-.02,.01,.005,-.01,.015,.002])
    same=paired_bootstrap(base,base,3,reps=100)
    assert same["mean_diff_ci95_lo"]==same["mean_diff_ci95_hi"]==0
    assert same["sharpe_diff_ci95_lo"]==same["sharpe_diff_ci95_hi"]==0
    shifted=paired_bootstrap(base,base+.001,3,reps=100)
    assert shifted["mean_diff_ci95_lo"]==pytest.approx(.001)
    assert shifted["mean_diff_ci95_hi"]==pytest.approx(.001)
