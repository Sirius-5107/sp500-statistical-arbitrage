"""Regression tests for explicit formation windows and causal fit boundaries."""
import numpy as np
import pandas as pd
from scripts.generate_candidates import generate_sector_candidates
from scripts.test_cointegration import test_pair as fit_pair


def test_overlap_requirement_changes_with_formation_window():
    rng=np.random.default_rng(2026)
    idx=pd.bdate_range('2020-01-01',periods=126)
    a=rng.normal(0,.01,len(idx)); b=a+rng.normal(0,.001,len(idx))
    returns=pd.DataFrame({'A':a,'B':b},index=idx)
    args=(idx[-1],'Test',['A','B'],returns,{'A':'x','B':'x'},{'A':'1','B':'2'})
    assert len(generate_sector_candidates(*args,minimum_pair_observations=100))==1
    assert not generate_sector_candidates(*args,minimum_pair_observations=200)


def test_formation_fit_respects_window_and_future_perturbation():
    rng=np.random.default_rng(5107)
    idx=pd.bdate_range('2020-01-01',periods=550)
    walk=4+np.cumsum(rng.normal(0,.01,len(idx)))
    close=pd.DataFrame({'A':np.exp(walk+rng.normal(0,.01,len(idx))),'B':np.exp(walk)},index=idx)
    date=idx[510]
    candidate=pd.Series({'selection_date':date,'ticker_1':'A','ticker_2':'B','sector':'Test','same_sub_industry':True,'return_correlation':.9})
    fit=fit_pair(candidate,close,formation_window=126,minimum_pair_observations=100)
    assert fit['test_status']=='success' and fit['formation_observations']==127
    altered=close.copy();altered.loc[altered.index>date,'A']*=100
    perturbed=fit_pair(candidate,altered,formation_window=126,minimum_pair_observations=100)
    assert fit==perturbed
    long_fit=fit_pair(candidate,close,formation_window=504,minimum_pair_observations=400)
    assert long_fit['test_status']=='success' and long_fit['formation_observations']==505
