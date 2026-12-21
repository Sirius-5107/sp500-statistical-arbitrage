"""Features must be observable at the decision close."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_regime_features import construct_features


def fixture():
    rng = np.random.default_rng(13)
    dates = pd.bdate_range("2020-01-01", periods=110)
    prices = pd.DataFrame(100 * np.exp(rng.normal(0, .01, (110, 105)).cumsum(axis=0)), index=dates)
    eligible = pd.DataFrame(True, index=dates, columns=prices.columns)
    eligible.iloc[80, :2] = False
    spy = pd.Series(100 * np.exp(rng.normal(0, .01, 110).cumsum()), index=dates)
    return prices, eligible, spy


def test_features_do_not_change_when_future_data_changes():
    close, eligible, spy = fixture()
    baseline = construct_features(close, eligible, spy)
    cutoff = close.index[80]
    close.loc[close.index > cutoff] *= 5
    eligible.loc[eligible.index > cutoff] = False
    spy.loc[spy.index > cutoff] *= 3
    revised = construct_features(close, eligible, spy)
    pd.testing.assert_frame_equal(baseline.loc[:cutoff], revised.loc[:cutoff])


def test_correlation_matches_direct_pairwise_average():
    close, eligible, spy = fixture()
    features = construct_features(close, eligible, spy)
    date = close.index[80]
    window = np.log(close).diff().iloc[21:81].loc[:, eligible.loc[date]]
    corr = window.corr().to_numpy()
    expected = corr[np.triu_indices(len(corr), 1)].mean()
    assert np.isclose(features.loc[date, "correlation_60"], expected, atol=1e-12)
    assert features.loc[date, "correlation_stock_count"] == 103
