import numpy as np
import pandas as pd
import pytest
from test_control_v2 import run_path
from test_entry_timing import engine


def test_doubled_cost_is_real_rerun(tmp_path,monkeypatch):
    dates=pd.bdate_range("2026-02-02",periods=6)
    args=(monkeypatch,dates,[2.5,2.6,0.,2.5,0.,0.],["2026-01-30"])
    m1,_,t1,_=run_path(tmp_path/"base",*args)
    m2,_,t2,_=run_path(tmp_path/"double",*args,cost_multiplier=2)
    assert t2.iloc[0].execution_cost==pytest.approx(2*t1.iloc[0].execution_cost)
    assert t2.iloc[0].borrow_cost==pytest.approx(2*t1.iloc[0].borrow_cost)
    assert m2["total_return"]<m1["total_return"]


def test_compact_simulation_matches_written_metrics(tmp_path,monkeypatch):
    dates=pd.bdate_range("2026-02-02",periods=5)
    gate=pd.Series(True,index=dates)
    m,_,_,e=run_path(tmp_path/"full",monkeypatch,dates,[2.5,0.,0.,0.,0.],["2026-01-30"],entry_gate=gate,quiet=True)
    compact=engine.run_backtest(results_dir=tmp_path/"compact",entry_gate=gate,write_ledgers=False,quiet=True)
    assert {k:compact[k] for k in m}==m
    assert compact["mean_daily_net"]==pytest.approx(e.net_equity.pct_change().dropna().mean())
    assert not (tmp_path/"compact").exists()


def test_placebo_offsets_nonzero_fold_counts_and_deterministic():
    from scripts.run_regime_robustness import shifted_gates,N_PLACEBO
    dates=pd.to_datetime(["2020-01-02","2020-01-03","2020-01-06","2021-01-04","2021-01-05","2021-01-06"])
    frame=pd.DataFrame({"test_year":dates.year,"volatility_allow":[True,False,True,False,False,True],
                        "kmeans_allow":[False,True,True,True,True,True],
                        "hmm_allow":[False,False,True,True,False,True]},index=dates)
    a=list(shifted_gates(frame));b=list(shifted_gates(frame))
    assert len(a)==3*N_PLACEBO
    for (model,rep,values,offsets),(model2,rep2,values2,offsets2) in zip(a,b):
        assert (model,rep,offsets)==(model2,rep2,offsets2)
        np.testing.assert_array_equal(values,values2)
        for year in (2020,2021):
            at=frame.test_year.eq(year).to_numpy()
            shift=offsets[f"year_{year}"]
            assert 0<shift<at.sum()
            np.testing.assert_array_equal(values[at],np.roll(frame[model+"_allow"].to_numpy()[at],shift))
