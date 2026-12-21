import numpy as np
import pandas as pd

from scripts.run_opportunity_correlation import select_pure
from scripts.analyze_spread_persistence import frozen_path, first_passage, match_pairs, measures


def test_correlation_selection_ignores_pvalues_and_future_prices():
    dates = pd.date_range("2020-01-01", periods=270, freq="B")
    x = np.linspace(3,4,len(dates))
    close = pd.DataFrame({"A":np.exp(x+.02*np.sin(np.arange(len(dates)))),
                          "B":np.exp(x),"C":np.exp(x+.03*np.cos(np.arange(len(dates))))},index=dates)
    rows = pd.DataFrame({"selection_date":[dates[252]]*2,"ticker_1":["A","A"],
                         "ticker_2":["B","C"],"sector":["S","S"],"return_correlation":[.9,.8],
                         "formation_observations":[253]*2,"same_issuer":[False]*2,
                         "conservative_pvalue":[.99,.001]})
    before = select_pure(rows,close,k=1)
    assert before.pair_id.tolist()==["A__B"]
    rows["conservative_pvalue"]=[.00001,.99]
    close.iloc[253:]*=5
    pd.testing.assert_frame_equal(before,select_pure(rows,close,k=1))


def test_frozen_path_and_first_passage():
    dates=pd.date_range("2020-01-01",periods=5)
    close=pd.DataFrame({"A":np.exp([2.5,3.,-.8,4.2,0.]),"B":np.ones(5)},index=dates)
    row=pd.Series(dict(selection_date=dates[0],dependent_ticker="A",independent_ticker="B",
                       alpha=0.,hedge_ratio=1.,spread_mean=0.,spread_std=1.))
    z=frozen_path(row,close,4)
    assert np.allclose(z,[2.5,3.,-.8,4.2,0.])
    assert first_passage(z)=="converged"
    assert first_passage(np.array([-2.5,-4.1,0.]))=="stop"
    assert first_passage(np.array([2.5,3.,2.]))=="neither"
    assert first_passage(np.array([1.,0.]))=="not_initially_dislocated"
    assert measures(z,2)["first_passage"]=="converged"
    assert frozen_path(row,close,5) is None
    close.iloc[2,0]=np.nan
    assert frozen_path(row,close,4) is None


def test_matching_deterministic_no_reuse_and_same_sector():
    d=pd.Timestamp("2020-01-01")
    c=pd.DataFrame({"selection_date":[d]*2,"sector":["S"]*2,"pair_id":["a","b"],"return_correlation":[.8,.8]})
    r=pd.DataFrame({"selection_date":[d]*3,"sector":["S","S","T"],"pair_id":["y","x","z"],"return_correlation":[.8,.8,.8]})
    matches=match_pairs(c,r)
    assert [(a.pair_id,b.pair_id) for a,b in matches]==[("a","x"),("b","y")]
