"""Ranking tests: cost proxy, tie-breaking and month isolation."""
import numpy as np
import pandas as pd
from scripts.run_opportunity_ranking import economic_proxy,choose_top,score_pool


def test_economic_proxy_formula_and_monotonicity():
    rows=pd.DataFrame({'hedge_ratio':[1.,1.,1.],'half_life':[2.,2.,60.],'spread_std':[.01,.02,.02]})
    scores=economic_proxy(rows)
    assert scores.iloc[0]==(1.5*.01/2-.002-.03*20/252*.5)
    assert scores.iloc[1]>scores.iloc[0] and scores.iloc[1]>scores.iloc[2]


def test_rank_month_isolation_and_stable_ties():
    a=pd.DataFrame({'selection_date':pd.to_datetime(['2020-01-31']*4),'ticker_1':['A','B','C','D'],'ticker_2':['X']*4,'conservative_pvalue':[.01,.1,.1,.9],'half_life':[10.,10.,10.,10.],'spread_std':[.01,.02,.02,.03],'hedge_ratio':[1.]*4,'test_status':['success']*4,'same_issuer':[False]*4})
    b=a.copy();b['selection_date']=pd.Timestamp('2020-02-29');b['spread_std']*=10
    _,alone=score_pool(a);_,combined=score_pool(pd.concat([a,b],ignore_index=True));prefix=combined.loc[combined.selection_date==a.selection_date.iloc[0]]
    pd.testing.assert_frame_equal(alone.reset_index(drop=True),prefix.reset_index(drop=True))
    top=choose_top(combined,'blended_score',3);assert top.groupby('selection_date').size().eq(3).all()
    ties=choose_top(alone,'economic_score',2);assert ties.pair_id.tolist()==['D__X','B__X']
