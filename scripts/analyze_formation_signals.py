"""Audit first-touch opportunities before portfolio constraints, for F1."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from config import DATA_DIR
from scripts.run_baseline_backtest import load_inputs,pair_map_for_month,z_score
from scripts.run_opportunity_formation import WINDOWS

ROOT=DATA_DIR/'results'/'opportunity_generation'/'formation_v1'
START=pd.Timestamp('2002-01-31')

def main():
    rows=[]
    for w in WINDOWS:
        pairs,_,close,eligible=load_inputs(ROOT/f'w{w}'/'pairs.parquet'); months=pair_map_for_month(pairs);state={};counts={};hits=set()
        for i,date in enumerate(close.index[:-1]):
            if date<START:continue
            period=close.index[i+1].to_period('M');universe=months.get(period)
            if universe is None:continue
            for _,pair in universe.iterrows():
                key=pair.pair_id;prev,armed=state.get(key,(None,True));armed=armed if prev in (period,period-1) else True;z=z_score(pair,date,close);outcome='invalid_z'
                if np.isfinite(z):
                    if abs(z)<2:armed=True;outcome='inside_entry'
                    elif not armed:outcome='disarmed'
                    elif abs(z)>=4:armed=False;outcome='first_touch_stop_boundary'
                    else:
                        armed=False;outcome='first_touch_valid' if eligible.at[date,pair.dependent_ticker] and eligible.at[date,pair.independent_ticker] else 'first_touch_ineligible'
                state[key]=(period,armed);counts[outcome]=counts.get(outcome,0)+1
                if outcome=='first_touch_valid':hits.add((period,key))
        rows.append({'window':w,'qualified_pair_months':len(pairs),'pair_months_with_valid_touch':len(hits),**counts})
    pd.DataFrame(rows).fillna(0).to_csv(ROOT/'signal_funnel.csv',index=False)
    print(pd.DataFrame(rows).to_string(index=False))
if __name__=='__main__':main()
