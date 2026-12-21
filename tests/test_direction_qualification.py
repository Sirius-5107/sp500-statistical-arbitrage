"""Tests of direction selection and causal fixed-orientation spread fitting."""
import numpy as np
import pandas as pd
from scripts.run_opportunity_direction import direction_pvalues,fit_fixed


def test_direction_pvalue_correction_and_missing_values():
    s=pd.DataFrame({'pvalue_1_on_2':[.01,.2,.7,np.nan],'pvalue_2_on_1':[.04,.005,.9,.04]})
    np.testing.assert_allclose(direction_pvalues(s,'maximum'),[.04,.2,.9,np.nan],equal_nan=True)
    np.testing.assert_allclose(direction_pvalues(s,'fixed_ticker1'),[.01,.2,.7,np.nan],equal_nan=True)
    np.testing.assert_allclose(direction_pvalues(s,'adjusted_min'),[.02,.01,1.,np.nan],equal_nan=True)


def test_fixed_direction_ignores_directional_pvalue_and_future():
    rng=np.random.default_rng(123);idx=pd.bdate_range('2020-01-01',periods=270);walk=4+np.cumsum(rng.normal(0,.01,len(idx)))
    prices=pd.DataFrame({'A':np.exp(2*walk+rng.normal(0,.005,len(idx))),'B':np.exp(walk)},index=idx)
    row=pd.Series({'selection_date':idx[252],'ticker_1':'A','ticker_2':'B','formation_observations':253,'pvalue_1_on_2':.04,'pvalue_2_on_1':.001,'statistic_1_on_2':-3.3})
    fit=fit_fixed(row,prices);assert fit['dependent_ticker']=='A' and fit['independent_ticker']=='B';assert abs(fit['hedge_ratio']-2)<.05
    modified=prices.copy();modified.loc[modified.index>row.selection_date,'A']*=100
    assert fit_fixed(row,modified)==fit
