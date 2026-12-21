import numpy as np
import pandas as pd
from scripts.run_economic_tradability import first_event,match_economic,block_bootstrap


def test_event_first_touch_next_open_and_costs():
    z=np.full(24,1.)
    z[0]=2.5;z[1]=.4
    opens=np.ones((24,2));closes=opens.copy()
    opens[2,0]=.9
    result=first_event(z,opens,closes,np.ones(24,dtype=bool),3,1.)
    assert result["entry_offset"]==1 and result["exit_offset"]==2
    assert result["reason"]=="mean_reversion"
    assert np.isclose(result["gross"],.05)
    assert result["net_2x_cost"]<result["net"]<result["gross"]


def test_event_over_stop_disarms_and_zero_opportunity():
    z=np.full(24,2.5);z[0]=4.1
    prices=np.ones((24,2))
    no=first_event(z,prices,prices,np.ones(24,dtype=bool),3,1.)
    assert no["status"]=="no_entry" and no["net"]==0
    prices[23,0]=np.nan
    assert first_event(z,prices,prices,np.ones(24,dtype=bool),3,1.)["status"]=="unavailable"


def test_match_caliper_month_sector_and_no_reuse():
    d=pd.Timestamp("2020-01-31")
    f=pd.DataFrame(dict(selection_date=[d]*5,sector=["S","S","S","S","T"],pair_id=["a","b","c","d","e"],
        baseline_qualified=[True,True,False,False,False],passes_fdr=[True,True,False,False,False],
        economic_proxy=[.01,.01,.011,.02,.01]))
    assert match_economic(f)==[(0,2)]
    diffs=pd.DataFrame({"month":pd.period_range("2020-01",periods=24,freq="M"),"delta":[.01]*24})
    assert np.allclose(block_bootstrap(diffs),[.01,.01])
