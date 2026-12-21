import itertools
import numpy as np
import pandas as pd
from scipy.stats import norm
from scripts.train_regime_models import forward_filter,folds,stress_state


def test_forward_matches_enumerated_state_paths():
    x=np.array([[-.5],[1.2],[.7]])
    start=np.array([.6,.4]);trans=np.array([[.85,.15],[.3,.7]])
    means=np.array([[-1.],[1.]])
    var=np.array([[.7],[1.1]])
    p,ll=forward_filter(x,start,trans,means,var)
    for end in range(len(x)):
        masses=np.zeros(2)
        for path in itertools.product(range(2),repeat=end+1):
            weight=start[path[0]]
            for i,state in enumerate(path):
                weight*=norm.pdf(x[i,0],means[state,0],np.sqrt(var[state,0]))
                if i: weight*=trans[path[i-1],state]
            masses[path[-1]]+=weight
        np.testing.assert_allclose(p[end],masses/masses.sum(),rtol=1e-12)
    assert np.isclose(ll,np.log(masses.sum()))


def test_prefix_and_carry_with_zero_transition_probabilities():
    x=np.array([[0.],[1.],[2.],[3.]])
    args=(np.array([1.,0.]),np.array([[.9,.1],[0.,1.]]),np.array([[0.],[2.]]),np.ones((2,1)))
    full,ll=forward_filter(x,*args)
    left,ll_left=forward_filter(x[:2],*args)
    right,ll_right=forward_filter(x[2:],*args,previous=left[-1])
    np.testing.assert_allclose(full,np.vstack([left,right]),atol=1e-12)
    assert np.isclose(ll,ll_left+ll_right)
    x[2:]+=100
    mutated,_=forward_filter(x,*args)
    np.testing.assert_allclose(mutated[:2],left,atol=1e-12)


def test_folds_disjoint_calendar_and_label_mapping():
    frame=pd.DataFrame({"x":np.arange(26)},index=pd.date_range("2001-01-01",periods=26,freq="YS"))
    output=list(folds(frame))
    assert len(output)==20
    for year,train,val,test in output:
        assert train.index.year.tolist()==list(range(year-6,year-1))
        assert val.index.year.tolist()==[year-1] and test.index.year.tolist()==[year]
    centers=np.array([[0,1,0,0],[-1,0,0,0],[0,0,0,0]])
    state,scores=stress_state(centers)
    assert state==0 and scores[0]==scores[1]
    state,_=stress_state(centers[[2,1,0]])
    assert state==2
